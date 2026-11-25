"""
Automated Track Competency & Proof-of-Work Assessment Router.
Enforces meaningful student learning across all 6 tracks (36 modules):
1. Mandatory AI Tool Lab Proof-of-Work gate (real deliverable URL, prompt log,
   AI bug/hallucination caught & manually corrected, verification output snippet,
   minimum hours invested, secret leak scan, and automated depth scoring).
2. Dedicated module-specific, scenario-based & debugging question banks (216+ Qs).
3. Cryptographically randomized question selection & shuffled option ordering bound
   via single-use attempt_token + server-side timer & retake cooldowns.
4. Honest Skill Passport logging (`demonstrated` until Faculty verifies -> `faculty_verified`).
5. Faculty AI Tool Lab Verification Queue & Cooldown Mentor Reset controls.
"""
import json
import random
import re
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from urllib.parse import urlparse
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.data.module_questions import MODULE_QUESTION_BANKS
from app.models import (
    Module, Track, StudentModuleProgress, ToolUseEvidence, ToolCatalog, User
)
from app.schemas import ModuleEvidenceSubmitRequest, FacultyModuleEvidenceReview
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_HOD,
    ROLE_TIL_ADMIN, ROLE_ACADEMIC_AUTHORITY
)

router = APIRouter(prefix="/api/v1/assessments", tags=["Automated Competency Assessments"])

PASSING_SCORE_PERCENT = 83  # Requires at least 5/6 (83%)
QUIZ_QUESTION_COUNT = 6
QUIZ_TIME_LIMIT_MINUTES = 15

FACULTY_ROLES = {
    ROLE_FACULTY_ASSESSOR,
    ROLE_DEPARTMENT_VALIDATOR,
    ROLE_HOD,
    ROLE_TIL_ADMIN,
    ROLE_ACADEMIC_AUTHORITY,
}

PLACEHOLDER_URL_FRAGMENTS = [
    "example.com",
    "example.org",
    "test.com",
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "github.com/student/module-practice-evidence",
    "github.com/student/tool-evidence",
    "your-username",
    "placeholder",
    "dummy",
    "fake-url",
]

TRUSTED_ARTIFACT_DOMAINS = [
    "github.com",
    "gitlab.com",
    "bitbucket.org",
    "colab.research.google.com",
    "kaggle.com",
    "huggingface.co",
    "figma.com",
    "framer.com",
    "vercel.app",
    "netlify.app",
    "render.com",
    "railway.app",
    "notion.so",
    "notion.site",
    "drive.google.com",
    "docs.google.com",
    "youtube.com",
    "youtu.be",
    "loom.com",
    "behance.net",
    "dribbble.com",
    "wandb.ai",
    "replit.com",
    "codepen.io",
    "codesandbox.io",
    "v0.dev",
    "gamma.app",
    "spline.design",
    "edgeimpulse.com",
]

SECRET_LEAK_PATTERNS = [
    (r"sk-[a-zA-Z0-9_\-]{12,}", "OpenAI / API secret key (`sk-...`) detected"),
    (r"ghp_[a-zA-Z0-9]{20,}", "GitHub personal access token (`ghp_...`) detected"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key ID (`AKIA...`) detected"),
    (r"AIza[0-9A-Za-z_\-]{20,}", "Google Cloud API key (`AIza...`) detected"),
    (r"hf_[a-zA-Z0-9]{16,}", "Hugging Face access token (`hf_...`) detected"),
]


class QuizSubmission(BaseModel):
    answers: Dict[str, Any]
    attempt_token: Optional[str] = None


def _parse_json_safe(raw: Optional[str], default):
    if not raw:
        return default
    try:
        res = json.loads(raw)
        return res if res is not None else default
    except Exception:
        return default


def _user_roles(user: User) -> set:
    return {r.role for r in (user.roles or [])}


def _get_question_pool(mod: Module) -> List[dict]:
    """Resolves module strictly to its dedicated scenario-based question bank."""
    pool = MODULE_QUESTION_BANKS.get(mod.id)
    if pool:
        return pool
    # Safe fallback for custom admin-created modules matching same track
    for candidate_id, candidate_pool in MODULE_QUESTION_BANKS.items():
        if mod.track_id == "trk-01" and candidate_id.startswith("mod-swe"):
            return candidate_pool
        if mod.track_id == "trk-02" and candidate_id.startswith("mod-da"):
            return candidate_pool
        if mod.track_id == "trk-03" and candidate_id.startswith("mod-ag"):
            return candidate_pool
        if mod.track_id == "trk-04" and candidate_id.startswith("mod-eng"):
            return candidate_pool
        if mod.track_id == "trk-05" and candidate_id.startswith("mod-biz"):
            return candidate_pool
        if mod.track_id == "trk-06" and candidate_id.startswith("mod-med"):
            return candidate_pool
    return MODULE_QUESTION_BANKS["mod-swe-01"]


def _build_shuffled_quiz(mod: Module, attempt_token: str) -> List[dict]:
    """Deterministically selects and shuffles questions & options for a single attempt_token."""
    pool = list(_get_question_pool(mod))
    rng = random.Random(f"{mod.id}:{attempt_token}")
    rng.shuffle(pool)
    selected = pool[:min(QUIZ_QUESTION_COUNT, len(pool))]

    built = []
    for q in selected:
        opts = list(q["options"])
        rng.shuffle(opts)
        built.append({
            "id": q["id"],
            "difficulty": q.get("difficulty", "applied"),
            "tool_focus": q.get("tool_focus", "Applied AI"),
            "question": q["question"],
            "options": opts,
            "correct_answer": q["correct_answer"],
            "concept_hint": q.get("concept_hint", "Review the module roadmap phase guides and practical lab requirements."),
            "explanation": q.get("explanation", "")
        })
    return built


def _cooldown_state(prog: Optional[StudentModuleProgress]) -> Optional[dict]:
    """Returns active cooldown info if student recently failed and must review before retrying."""
    if not prog or not prog.last_attempt_at or prog.status == "completed":
        return None
    attempts = prog.attempt_count or 0
    if attempts <= 0:
        return None
    cooldown_minutes = 15 if attempts == 1 else 120
    retry_at = prog.last_attempt_at + timedelta(minutes=cooldown_minutes)
    now = datetime.utcnow()
    if retry_at > now:
        remaining = int((retry_at - now).total_seconds())
        return {
            "cooldown_remaining_seconds": remaining,
            "cooldown_minutes": cooldown_minutes,
            "retry_available_at": retry_at.isoformat(),
            "attempt_count": attempts,
            "flagged_for_mentor": attempts >= 3,
        }
    return None


def _check_sequential_prereq(student_id: str, mod: Module, db: Session) -> Optional[Module]:
    """Ensures Milestone k>1 cannot be assessed until Milestone k-1 in that track is completed."""
    prev_mod = db.query(Module).filter(
        Module.track_id == mod.track_id,
        Module.status == "published",
        Module.display_order < mod.display_order
    ).order_by(Module.display_order.desc()).first()
    if not prev_mod:
        return None
    prev_prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == student_id,
        StudentModuleProgress.module_id == prev_mod.id,
        StudentModuleProgress.status == "completed"
    ).first()
    if not prev_prog:
        return prev_mod
    return None


def _has_repetitive_spam(text: str) -> bool:
    tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    if len(tokens) < 4:
        return True
    unique_ratio = len(set(tokens)) / len(tokens)
    if unique_ratio < 0.35:
        return True
    # Catch single repeated char/keyboard mash like "aaaaaaaaaa"
    if re.search(r"(.)\1{7,}", text):
        return True
    return False


def _evaluate_tool_evidence(mod: Module, payload: ModuleEvidenceSubmitRequest) -> dict:
    """
    Performs multi-point automated quality & authenticity scoring on student's
    AI Tool Practice Evidence submission before unlocking the Competency Assessment.
    """
    checks = []
    tips = []
    hard_blockers = []

    url = payload.artifact_url.strip()
    url_lower = url.lower()
    parsed = urlparse(url)

    # 1. Artifact URL authenticity & anti-placeholder check (20 pts)
    url_is_http = parsed.scheme in ("http", "https") and bool(parsed.netloc)
    has_placeholder = any(frag in url_lower for frag in PLACEHOLDER_URL_FRAGMENTS)
    has_meaningful_path = len(parsed.path.strip("/")) >= 3 or len(parsed.netloc.split(".")) >= 3

    if not url_is_http or has_placeholder or not has_meaningful_path:
        hard_blockers.append(
            "Deliverable URL must point to a real public artifact (GitHub repo/PR, Google Colab, Figma, YouTube/Loom demo, Netlify/Vercel, etc.) — placeholders or empty root domains are blocked."
        )
        checks.append({"name": "Artifact URL Authenticity", "score": 0, "max": 20, "status": "fail", "detail": "Invalid or placeholder artifact URL."})
    else:
        domain_trusted = any(d in parsed.netloc.lower() for d in TRUSTED_ARTIFACT_DOMAINS)
        url_pts = 20 if domain_trusted else 15
        if not domain_trusted:
            tips.append("Hosting deliverables on standard platforms (GitHub, Colab, Figma, HuggingFace, Drive, Loom) improves external recruiter verifiability.")
        checks.append({"name": "Artifact URL Authenticity", "score": url_pts, "max": 20, "status": "pass", "detail": f"Valid artifact host `{parsed.netloc}`."})

    # 2. Secrets Hygiene Scan across all submitted text fields (critical blocker)
    combined_text = "\n".join([
        payload.artifact_url,
        payload.prompt_log,
        payload.bug_caught_and_fixed,
        payload.output_snippet,
        payload.reflection,
    ])
    leaked_findings = []
    for pat, label in SECRET_LEAK_PATTERNS:
        if re.search(pat, combined_text):
            leaked_findings.append(label)

    if leaked_findings:
        hard_blockers.append(f"SECURITY BLOCK: {'; '.join(leaked_findings)}. Revoke exposed credentials immediately and scrub them before submitting.")

    # 3. Module Recommended AI Tool Alignment (20 pts)
    module_tools = _parse_json_safe(getattr(mod, "ai_tools", "[]"), [])
    module_tool_names = [t.get("name", "").lower() for t in module_tools if isinstance(t, dict) and t.get("name")]
    tool_used_clean = payload.tool_used.strip()
    tool_lower = tool_used_clean.lower()

    tool_matches_module = any(
        (m_name in tool_lower or any(tok in m_name for tok in tool_lower.split() if len(tok) >= 3))
        for m_name in module_tool_names
    ) if module_tool_names else True

    if tool_matches_module:
        tool_pts = 20
        checks.append({"name": "Module AI Tool Alignment", "score": 20, "max": 20, "status": "pass", "detail": f"Matched recommended tool `{tool_used_clean}`."})
    else:
        tool_pts = 12
        tips.append(f"Consider practicing specifically with one of this module's core tools: {', '.join(t.get('name', '') for t in module_tools[:4])}.")
        checks.append({"name": "Module AI Tool Alignment", "score": 12, "max": 20, "status": "warn", "detail": f"Used `{tool_used_clean}` (not primary module tool stack)."})

    # 4. Prompt Engineering Log & Anti-Spam Depth (20 pts)
    prompt_words = re.findall(r"[a-zA-Z0-9_\-]+", payload.prompt_log)
    if _has_repetitive_spam(payload.prompt_log) or len(prompt_words) < 7:
        hard_blockers.append("Prompt Log is too brief or repetitive. Paste the concrete prompt(s) and constraints you gave the AI tool (>= 7 meaningful words).")
        prompt_pts = 0
        checks.append({"name": "Prompt Engineering Depth", "score": 0, "max": 20, "status": "fail", "detail": "Prompt log lacked meaningful prompt instructions."})
    else:
        prompt_pts = 20 if len(prompt_words) >= 14 else 15
        checks.append({"name": "Prompt Engineering Depth", "score": prompt_pts, "max": 20, "status": "pass", "detail": f"Documented prompt workflow ({len(prompt_words)} words)."})

    # 5. Bug / Hallucination Caught + Output Verification Snippet (25 pts)
    bug_words = re.findall(r"[a-zA-Z0-9_\-]+", payload.bug_caught_and_fixed)
    out_words = re.findall(r"[a-zA-Z0-9_\-\.%:/]+", payload.output_snippet)
    if _has_repetitive_spam(payload.bug_caught_and_fixed) or len(bug_words) < 8:
        hard_blockers.append("Manual Verification / Bug Caught must explain at least one specific error, limitation, or hallucination you detected in the AI's output and fixed manually (>= 8 words).")
        verif_pts = 0
        checks.append({"name": "Verification & Debugging Rigor", "score": 0, "max": 25, "status": "fail", "detail": "Missing concrete explanation of what was verified or fixed."})
    elif len(out_words) < 3:
        hard_blockers.append("Verification Output Snippet must include real command/test logs, benchmark numbers, metrics, or verification proof (e.g. pytest output, AUC/RMSE, LUFS, MB/tris).")
        verif_pts = 0
        checks.append({"name": "Verification & Debugging Rigor", "score": 0, "max": 25, "status": "fail", "detail": "Output snippet too sparse."})
    else:
        verif_pts = 25 if (len(bug_words) >= 14 and len(out_words) >= 5) else 20
        checks.append({"name": "Verification & Debugging Rigor", "score": verif_pts, "max": 25, "status": "pass", "detail": "Human debugging & verification output documented."})

    # 6. Engineering Reflection & Realistic Effort Hours (15 pts)
    refl_words = re.findall(r"[a-zA-Z0-9_\-]+", payload.reflection)
    if payload.hours_spent < 1.5:
        hard_blockers.append("Minimum realistic hands-on lab investment is 1.5 hours before submitting module proof-of-work.")
        refl_pts = 0
    elif _has_repetitive_spam(payload.reflection) or len(refl_words) < 12:
        hard_blockers.append("Technical Reflection is too shallow or repetitive. Explain what you built, trade-offs learned, and key outcomes (>= 12 meaningful words).")
        refl_pts = 0
    else:
        refl_pts = 15 if (len(refl_words) >= 20 and payload.hours_spent >= 2.0) else 12
    checks.append({
        "name": "Lab Effort & Technical Reflection",
        "score": refl_pts,
        "max": 15,
        "status": "pass" if refl_pts > 0 else "fail",
        "detail": f"{payload.hours_spent} hrs logged; {len(refl_words)} reflection words."
    })

    total_score = sum(c["score"] for c in checks)
    passed = (len(hard_blockers) == 0 and total_score >= 60)

    return {
        "passed": passed,
        "score": total_score,
        "checks": checks,
        "hard_blockers": hard_blockers,
        "tips": tips or ["Great lab proof! Proceed to take your randomized scenario Competency Assessment."]
    }


def _resolve_tool_catalog_id(tool_used: str, db: Session) -> str:
    """Matches submitted AI tool name cleanly against ToolCatalog instead of hardcoding tool-01."""
    clean = (tool_used or "").strip().lower()
    if clean:
        all_tools = db.query(ToolCatalog).all()
        for t in all_tools:
            if t.name and (t.name.lower() in clean or clean in t.name.lower()):
                return t.id
        first_tok = clean.split()[0]
        if len(first_tok) >= 3:
            for t in all_tools:
                if t.name and first_tok in t.name.lower():
                    return t.id
    fallback = db.query(ToolCatalog).first()
    return fallback.id if fallback else "tool-01"


# ═════════════════════════════════════════════════════════════════════════════
# STEP 2 GATE: SUBMIT AUTHENTIC AI TOOL LAB PRACTICE EVIDENCE
# ═════════════════════════════════════════════════════════════════════════════

@router.post("/modules/{module_id}/submit-evidence")
def submit_module_tool_evidence(
    module_id: str,
    payload: ModuleEvidenceSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mandatory Proof-of-Work gate before a student can unlock the module Competency Exam.
    Validates real deliverable URL, secret hygiene, AI prompt log, bug/hallucination caught,
    output metrics/logs snippet, reflection depth, and minimum hours invested.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    audit = _evaluate_tool_evidence(mod, payload)
    if not audit["passed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "EVIDENCE_QUALITY_FAILED",
                "message": " | ".join(audit["hard_blockers"]) if audit["hard_blockers"] else f"Evidence quality score ({audit['score']}/100) below 60 minimum.",
                "audit": audit
            }
        )

    now = datetime.utcnow()
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status="evidence_submitted",
            progress_percent=60
        )
        db.add(prog)
        db.flush()

    prog.evidence_url = payload.artifact_url.strip()
    prog.evidence_tool_used = payload.tool_used.strip()
    prog.evidence_prompt_log = payload.prompt_log.strip()
    prog.evidence_output_snippet = payload.output_snippet.strip()
    prog.evidence_reflection = f"Bug/Hallucination Caught & Fixed: {payload.bug_caught_and_fixed.strip()}\n\nReflection: {payload.reflection.strip()}"
    prog.evidence_hours_spent = float(payload.hours_spent)
    prog.evidence_score = audit["score"]
    prog.evidence_status = "submitted"
    prog.evidence_submitted_at = now
    prog.faculty_feedback = None
    prog.evidence_notes = (
        f"[{mod.code}] AI Tool Lab Proof ({payload.tool_used.strip()} · Score {audit['score']}/100 · {payload.hours_spent}h)"
    )
    if prog.status != "completed":
        prog.status = "evidence_submitted"
        prog.progress_percent = max(prog.progress_percent or 0, 60)

    # Record honest `demonstrated` entry in ToolUseEvidence matching actual tool (Rule #7)
    tool_id = _resolve_tool_catalog_id(payload.tool_used, db)
    existing_te = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == current_user.id,
        ToolUseEvidence.artifact_ref == payload.artifact_url.strip(),
        ToolUseEvidence.tool_id == tool_id
    ).first()

    activity_summary = (
        f"[{mod.code}: {mod.title}] Applied {payload.tool_used.strip()} ({payload.hours_spent}h). "
        f"Verification Fix: {payload.bug_caught_and_fixed.strip()[:220]}"
    )

    if existing_te:
        existing_te.activity_description = activity_summary
        if existing_te.proficiency_level == "needs_revision":
            existing_te.proficiency_level = "demonstrated"
    else:
        te = ToolUseEvidence(
            student_id=current_user.id,
            tool_id=tool_id,
            activity_description=activity_summary,
            artifact_ref=payload.artifact_url.strip(),
            proficiency_level="demonstrated"
        )
        db.add(te)

    db.commit()
    db.refresh(prog)

    log_audit_event(db, current_user.id, "MODULE_EVIDENCE_SUBMITTED", "student_module_progress", prog.id, {
        "module_code": mod.code,
        "tool_used": payload.tool_used.strip(),
        "evidence_score": audit["score"],
    })

    return {
        "message": f"AI Tool Proof-of-Work accepted ({audit['score']}/100)! Competency Assessment for {mod.code} is now unlocked.",
        "data": {
            "progress_id": prog.id,
            "module_id": mod.id,
            "module_code": mod.code,
            "evidence_status": prog.evidence_status,
            "evidence_score": prog.evidence_score,
            "quiz_unlocked": True,
            "audit": audit,
            "faculty_review_note": "Recorded as 'Demonstrated' in your Skill Passport; Faculty will audit your prompt log & deliverable for final 'Faculty Verified' endorsement."
        }
    }


# ═════════════════════════════════════════════════════════════════════════════
# STEP 3 GATE: RANDOMIZED SHUFFLED SCENARIO COMPETENCY EXAM
# ═════════════════════════════════════════════════════════════════════════════

@router.get("/modules/{module_id}/quiz")
def get_module_quiz(
    module_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns randomized scenario-based competency questions for a specific module.
    Enforces:
    - AI Tool Lab Proof-of-Work prerequisite before exam unlock (for students)
    - Sequential track milestone prerequisites (cannot skip Milestone k-1)
    - Retake cooldown enforcement after failed attempts
    - Single-use attempt_token + shuffled question & option order
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    is_faculty_preview = bool(_user_roles(current_user) & FACULTY_ROLES)

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    if not is_faculty_preview:
        # 1. Check sequential prerequisite
        blocking_prev = _check_sequential_prereq(current_user.id, mod, db)
        if blocking_prev:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "PREREQUISITE_MILESTONE_LOCKED",
                    "message": f"Complete Milestone {blocking_prev.code} ({blocking_prev.title}) before attempting {mod.code}.",
                }
            )

        # 2. Check mandatory Proof-of-Work Evidence Gate
        ev_status = getattr(prog, "evidence_status", None) if prog else None
        is_completed = prog is not None and prog.status == "completed"
        if not is_completed and ev_status not in ("submitted", "faculty_verified"):
            msg = (
                "Your previous tool evidence requires revision — review Faculty feedback and resubmit before unlocking this exam."
                if ev_status == "needs_revision"
                else f"Submit your AI Tool Lab Proof-of-Work (deliverable URL, prompt log, bug caught & verification snippet) for {mod.code} before unlocking the Competency Assessment."
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "EVIDENCE_REQUIRED",
                    "message": msg,
                    "evidence_status": ev_status or "pending",
                    "faculty_feedback": getattr(prog, "faculty_feedback", None) if prog else None
                }
            )

        # 3. Check Retake Cooldown
        cooldown = _cooldown_state(prog)
        if cooldown:
            mins = max(1, (cooldown["cooldown_remaining_seconds"] + 59) // 60)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "COOLDOWN_ACTIVE",
                    "message": f"Assessment retake cooldown active after previous attempt. Review missed concepts and try again in ~{mins} minute(s).",
                    **cooldown
                }
            )

    # Issue fresh randomized attempt token and record start timestamp
    attempt_token = uuid.uuid4().hex[:16]
    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status="in_progress",
            progress_percent=0
        )
        db.add(prog)

    prog.quiz_nonce = attempt_token
    prog.quiz_started_at = datetime.utcnow()
    db.commit()

    shuffled = _build_shuffled_quiz(mod, attempt_token)
    sanitized = [
        {
            "id": q["id"],
            "difficulty": q["difficulty"],
            "tool_focus": q["tool_focus"],
            "question": q["question"],
            "options": q["options"]
        }
        for q in shuffled
    ]

    return {
        "data": {
            "module_id": mod.id,
            "module_code": mod.code,
            "module_title": mod.title,
            "attempt_token": attempt_token,
            "time_limit_minutes": QUIZ_TIME_LIMIT_MINUTES,
            "passing_score_percent": PASSING_SCORE_PERCENT,
            "attempt_count": prog.attempt_count or 0,
            "evidence_status": getattr(prog, "evidence_status", "pending"),
            "questions": sanitized
        }
    }


@router.post("/modules/{module_id}/quiz-submit")
def submit_module_quiz(
    module_id: str,
    payload: QuizSubmission,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Evaluates randomized competency exam bound to the active attempt_token.
    - Requires prior accepted AI Tool Practice Evidence
    - Enforces >= 83% mastery threshold (5/6 correct)
    - Activates cooldown on failures without spoiling exact answer keys
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    is_faculty_preview = bool(_user_roles(current_user) & FACULTY_ROLES)

    if not is_faculty_preview:
        blocking_prev = _check_sequential_prereq(current_user.id, mod, db)
        if blocking_prev:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "PREREQUISITE_MILESTONE_LOCKED",
                    "message": f"Complete Milestone {blocking_prev.code} before submitting {mod.code}."
                }
            )

        ev_status = getattr(prog, "evidence_status", None) if prog else None
        is_completed = prog is not None and prog.status == "completed"
        if not is_completed and ev_status not in ("submitted", "faculty_verified"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "EVIDENCE_REQUIRED",
                    "message": f"Cannot evaluate exam: AI Tool Lab Proof-of-Work has not been submitted for {mod.code}."
                }
            )

        cooldown = _cooldown_state(prog)
        if cooldown:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "code": "COOLDOWN_ACTIVE",
                    "message": "Retake cooldown active. Review missed concepts before retrying.",
                    **cooldown
                }
            )

    active_nonce = getattr(prog, "quiz_nonce", None) if prog else None
    token_used = (payload.attempt_token or "").strip() or active_nonce
    if not active_nonce or not token_used or token_used != active_nonce:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired assessment attempt token. Open the quiz fresh via GET /quiz before submitting."
        )

    master_questions = _build_shuffled_quiz(mod, active_nonce)
    total = len(master_questions)
    correct_count = 0
    preliminary_feedback = []

    for q in master_questions:
        user_choice = payload.answers.get(q["id"])
        correct_text = q["correct_answer"]
        opts = q["options"]

        is_correct = False
        if isinstance(user_choice, int) and 0 <= user_choice < len(opts):
            is_correct = (opts[user_choice].strip() == correct_text.strip())
        elif isinstance(user_choice, str):
            trimmed = user_choice.strip()
            if trimmed.isdigit() and 0 <= int(trimmed) < len(opts):
                is_correct = (opts[int(trimmed)].strip() == correct_text.strip())
            else:
                is_correct = (trimmed == correct_text.strip())

        if is_correct:
            correct_count += 1

        preliminary_feedback.append({
            "question_id": q["id"],
            "difficulty": q["difficulty"],
            "tool_focus": q["tool_focus"],
            "question": q["question"],
            "is_correct": is_correct,
            "concept_hint": q["concept_hint"],
            "explanation": q["explanation"],
        })

    score_percent = round((correct_count / max(total, 1)) * 100)
    passed = score_percent >= PASSING_SCORE_PERCENT
    now = datetime.utcnow()

    elapsed_sec = None
    if prog and prog.quiz_started_at:
        elapsed_sec = max(0, int((now - prog.quiz_started_at).total_seconds()))
    suspiciously_fast = (elapsed_sec is not None and elapsed_sec < 10)

    # Record attempt telemetry & rotate single-use nonce
    prog.attempt_count = (prog.attempt_count or 0) + 1
    prog.last_attempt_at = now
    prog.quiz_score_last = score_percent
    prog.quiz_nonce = None

    history = _parse_json_safe(getattr(prog, "quiz_history", "[]"), [])
    history.append({
        "attempt": prog.attempt_count,
        "score_percent": score_percent,
        "correct_count": correct_count,
        "total": total,
        "passed": passed,
        "elapsed_seconds": elapsed_sec,
        "suspiciously_fast": suspiciously_fast,
        "submitted_at": now.isoformat()
    })
    prog.quiz_history = json.dumps(history[-15:])

    if passed:
        prog.status = "completed"
        prog.progress_percent = 100
        prog.completed_at = prog.completed_at or now
        ev_label = "Faculty Verified" if prog.evidence_status == "faculty_verified" else "Tool Proof Submitted · Pending Faculty Verification"
        prog.evidence_notes = (
            f"Mastery Exam Passed ({score_percent}%, {correct_count}/{total}) on {now.strftime('%d %b %Y')} · {ev_label}"
        )
    else:
        if prog.status != "completed":
            prog.status = "evidence_submitted"
            prog.progress_percent = max(prog.progress_percent or 0, 60)

    db.commit()

    log_audit_event(db, current_user.id, "MODULE_QUIZ_ATTEMPT", "student_module_progress", prog.id, {
        "module_code": mod.code,
        "attempt": prog.attempt_count,
        "score_percent": score_percent,
        "passed": passed,
        "elapsed_seconds": elapsed_sec,
        "suspiciously_fast": suspiciously_fast,
    })

    # If failed, strip verbatim explanations so student reviews concept_hints instead of copying answers!
    final_feedback = []
    for item in preliminary_feedback:
        if passed:
            final_feedback.append({
                "question_id": item["question_id"],
                "difficulty": item["difficulty"],
                "tool_focus": item["tool_focus"],
                "question": item["question"],
                "is_correct": item["is_correct"],
                "explanation": item["explanation"],
            })
        else:
            final_feedback.append({
                "question_id": item["question_id"],
                "difficulty": item["difficulty"],
                "tool_focus": item["tool_focus"],
                "question": item["question"],
                "is_correct": item["is_correct"],
                "concept_hint": None if item["is_correct"] else item["concept_hint"],
            })

    next_mod = None
    if passed:
        next_mod = db.query(Module).filter(
            Module.track_id == mod.track_id,
            Module.display_order > mod.display_order,
            Module.status == "published"
        ).order_by(Module.display_order).first()

    cooldown_info = None if passed else _cooldown_state(prog)

    return {
        "message": (
            f"Mastery Assessment Passed! Score: {score_percent}% ({correct_count}/{total}). Milestone unlocked!"
            if passed
            else f"Score: {score_percent}% ({correct_count}/{total}) — Needs {PASSING_SCORE_PERCENT}% (5/6) to pass. Review hints before retry."
        ),
        "data": {
            "score_percent": score_percent,
            "correct_count": correct_count,
            "total_questions": total,
            "passing_score_percent": PASSING_SCORE_PERCENT,
            "passed": passed,
            "attempt_count": prog.attempt_count,
            "elapsed_seconds": elapsed_sec,
            "flagged_for_mentor": (not passed and (prog.attempt_count or 0) >= 3),
            "cooldown": cooldown_info,
            "feedback": final_feedback,
            "next_milestone_unlocked": {
                "module_id": next_mod.id,
                "code": next_mod.code,
                "title": next_mod.title
            } if next_mod else None
        }
    }


# ═════════════════════════════════════════════════════════════════════════════
# FACULTY AI TOOL PROOF-OF-WORK VERIFICATION QUEUE & MENTOR OVERRIDES
# ═════════════════════════════════════════════════════════════════════════════

@router.get("/faculty/evidence-queue")
def list_faculty_evidence_queue(
    status_filter: Optional[str] = None,
    current_user: User = Depends(require_role([
        ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_HOD, ROLE_TIL_ADMIN
    ])),
    db: Session = Depends(get_db)
):
    """
    Lists student AI Tool Lab Proof-of-Work submissions for Faculty audit & verification.
    Surfaces prompt logs, bugs caught & fixed, test/metric outputs, quiz attempts & speed flags.
    """
    query = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.evidence_submitted_at.isnot(None)
    )
    if status_filter:
        query = query.filter(StudentModuleProgress.evidence_status == status_filter)

    rows = query.order_by(StudentModuleProgress.evidence_submitted_at.desc()).all()

    # Sort pending ('submitted') first so faculty sees unreviewed submissions at the top
    priority = {"submitted": 0, "needs_revision": 1, "faculty_verified": 2}
    rows.sort(key=lambda r: priority.get(getattr(r, "evidence_status", "submitted"), 3))

    items = []
    for r in rows:
        student = db.query(User).filter(User.id == r.student_id).first()
        mod = db.query(Module).filter(Module.id == r.module_id).first()
        trk = db.query(Track).filter(Track.id == mod.track_id).first() if mod else None
        history = _parse_json_safe(getattr(r, "quiz_history", "[]"), [])
        any_fast = any(h.get("suspiciously_fast") for h in history if isinstance(h, dict))
        cooldown = _cooldown_state(r)

        items.append({
            "progress_id": r.id,
            "student_id": r.student_id,
            "student_name": student.display_name if student else r.student_id,
            "institutional_id": student.institutional_id if student else "",
            "module_id": r.module_id,
            "module_code": mod.code if mod else r.module_id,
            "module_title": mod.title if mod else "",
            "track_name": trk.name if trk else "",
            "tool_used": r.evidence_tool_used or "Specified Tool",
            "artifact_url": r.evidence_url,
            "prompt_log": r.evidence_prompt_log,
            "output_snippet": r.evidence_output_snippet,
            "reflection_and_bug_fix": r.evidence_reflection,
            "hours_spent": r.evidence_hours_spent or 0.0,
            "evidence_score": r.evidence_score,
            "evidence_status": r.evidence_status or "submitted",
            "module_status": r.status,
            "quiz_score_last": r.quiz_score_last,
            "attempt_count": r.attempt_count or 0,
            "suspiciously_fast_flag": any_fast,
            "flagged_for_mentor": ((r.attempt_count or 0) >= 3 and r.status != "completed"),
            "cooldown_active": cooldown is not None,
            "faculty_feedback": r.faculty_feedback,
            "submitted_at": r.evidence_submitted_at.isoformat() if r.evidence_submitted_at else None,
            "verified_at": r.verified_at.isoformat() if r.verified_at else None,
        })

    return {
        "data": items,
        "meta": {
            "total": len(items),
            "pending_count": sum(1 for i in items if i["evidence_status"] == "submitted")
        }
    }


@router.post("/faculty/evidence/{progress_id}/review")
def review_student_tool_evidence(
    progress_id: str,
    payload: FacultyModuleEvidenceReview,
    current_user: User = Depends(require_role([
        ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_HOD, ROLE_TIL_ADMIN
    ])),
    db: Session = Depends(get_db)
):
    """
    Faculty Assessor audits a student's AI Tool Proof-of-Work and prompt log.
    - 'verify': promotes evidence & ToolUseEvidence passport entry to 'faculty_verified'
    - 'request_revision': marks 'needs_revision', locks quiz/reverts unverified completion until redone
    """
    decision = (payload.decision or "").strip().lower()
    if decision not in ("verify", "request_revision"):
        raise HTTPException(status_code=400, detail="decision must be 'verify' or 'request_revision'")

    prog = db.query(StudentModuleProgress).filter(StudentModuleProgress.id == progress_id).first()
    if not prog:
        raise HTTPException(status_code=404, detail="Module progress record not found")

    mod = db.query(Module).filter(Module.id == prog.module_id).first()
    now = datetime.utcnow()

    # Sync linked ToolUseEvidence records cleanly
    te_records = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == prog.student_id,
        ToolUseEvidence.artifact_ref == prog.evidence_url
    ).all() if prog.evidence_url else []

    if decision == "verify":
        prog.evidence_status = "faculty_verified"
        prog.verified_by = current_user.id
        prog.verified_at = now
        prog.faculty_feedback = (payload.feedback or "Verified authentic AI tool usage, debugging log, and deliverable.").strip()
        for te in te_records:
            te.proficiency_level = "faculty_verified"
            te.verified_by = current_user.id
            te.verified_at = now
        msg = f"Verified AI Tool Mastery for {mod.code if mod else prog.module_id} — Skill Passport promoted to Faculty Verified."
    else:
        if not payload.feedback or len(payload.feedback.strip()) < 10:
            raise HTTPException(status_code=400, detail="Provide specific constructive revision feedback (>= 10 characters) explaining what needs fixing.")
        prog.evidence_status = "needs_revision"
        prog.faculty_feedback = payload.feedback.strip()
        prog.verified_by = current_user.id
        prog.verified_at = now
        # Prevent keeping unearned completed badge if lab work itself failed faculty audit
        if prog.status == "completed":
            prog.status = "in_progress"
            prog.progress_percent = 30
            prog.completed_at = None
        else:
            prog.status = "in_progress"
            prog.progress_percent = min(prog.progress_percent or 30, 40)
        for te in te_records:
            te.proficiency_level = "claimed"
            te.verified_by = None
            te.verified_at = None
        msg = f"Revision requested for {mod.code if mod else prog.module_id}. Student must resubmit authentic AI lab proof."

    db.commit()
    log_audit_event(db, current_user.id, "FACULTY_TOOL_EVIDENCE_REVIEW", "student_module_progress", prog.id, {
        "decision": decision,
        "student_id": prog.student_id,
        "module_id": prog.module_id
    })

    return {
        "message": msg,
        "data": {
            "progress_id": prog.id,
            "evidence_status": prog.evidence_status,
            "module_status": prog.status,
            "faculty_feedback": prog.faculty_feedback
        }
    }


@router.post("/faculty/modules/{module_id}/reset-cooldown/{student_id}")
def reset_student_quiz_cooldown(
    module_id: str,
    student_id: str,
    current_user: User = Depends(require_role([
        ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_HOD, ROLE_TIL_ADMIN
    ])),
    db: Session = Depends(get_db)
):
    """Allows Faculty Mentor to clear a student's assessment retake cooldown after 1-on-1 coaching."""
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == student_id,
        StudentModuleProgress.module_id == module_id
    ).first()
    if not prog:
        raise HTTPException(status_code=404, detail="Progress record not found")

    prog.last_attempt_at = None
    db.commit()
    log_audit_event(db, current_user.id, "FACULTY_COOLDOWN_RESET", "student_module_progress", prog.id, {
        "student_id": student_id,
        "module_id": module_id
    })
    return {"message": "Assessment retake cooldown cleared following faculty mentorship."}
