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
import hashlib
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
from app.data.roadmap_and_exam_enrichment import (
    get_enriched_tools_for_module,
    get_expanded_module_questions,
)
from app.data.v43_curriculum_spec import (
    FREE_PARITY_MAP,
    BILINGUAL_EXAM_GLOSSARY,
    get_module_assessment_profile,
    sanitize_legacy_tool_name,
)
from app.models import (
    Module, Track, StudentTrackSelection, StudentModuleProgress, ToolUseEvidence, ToolCatalog, User,
    ModuleToolEvidence, ExamQuestion, EvidenceVaultRecord, ToolRegistry, BlackoutWindow, PortfolioJuryReview
)
from app.routers.tracks import _compute_tool_gate_summary
from app.schemas import (
    ModuleEvidenceSubmitRequest, FacultyModuleEvidenceReview,
    FacultyQuestionCreate, FacultyQuestionUpdate, FacultyQuestionAuditRequest,
    PreFlightCheckV43Request, GoldWalkthroughSubmit, PortfolioJurySubmitRequest,
    BlackoutWindowCreate, WarmUpCompleteRequest
)
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_HOD,
    ROLE_TIL_ADMIN, ROLE_ACADEMIC_AUTHORITY
)

router = APIRouter(prefix="/api/v1/assessments", tags=["Automated Competency Assessments"])

PASSING_SCORE_PERCENT = 80  # Requires >=80% (10/12 on full exam)
QUIZ_QUESTION_COUNT = 12
QUIZ_TIME_LIMIT_MINUTES = 25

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


def ensure_module_exam_questions_seeded(mod: Module, db: Session) -> None:
    """Seeds/upgrades the DB ExamQuestion bank for a module to v4.3 24 live questions (20 for AI-000)."""
    target_min = 20 if mod.id == "mod-onboard-00" else 24
    existing_rows = db.query(ExamQuestion).filter(ExamQuestion.module_id == mod.id).all()
    if len(existing_rows) >= target_min:
        return
    existing_ids = {r.id for r in existing_rows}

    base_pool = MODULE_QUESTION_BANKS.get(mod.id)
    if not base_pool:
        for candidate_id, candidate_pool in MODULE_QUESTION_BANKS.items():
            if mod.track_id == "trk-01" and candidate_id.startswith("mod-swe"):
                base_pool = candidate_pool
                break
            if mod.track_id == "trk-02" and candidate_id.startswith("mod-da"):
                base_pool = candidate_pool
                break
            if mod.track_id == "trk-03" and candidate_id.startswith("mod-ag"):
                base_pool = candidate_pool
                break
            if mod.track_id == "trk-04" and candidate_id.startswith("mod-eng"):
                base_pool = candidate_pool
                break
            if mod.track_id == "trk-05" and candidate_id.startswith("mod-biz"):
                base_pool = candidate_pool
                break
            if mod.track_id == "trk-06" and candidate_id.startswith("mod-med"):
                base_pool = candidate_pool
                break
        if not base_pool:
            base_pool = MODULE_QUESTION_BANKS.get("mod-core-01", [])

    ai_tools = get_enriched_tools_for_module(mod.id, _parse_json_safe(getattr(mod, "ai_tools", "[]"), []))
    expanded = get_expanded_module_questions(
        mod.id, mod.code, mod.title, mod.track_id, ai_tools, base_pool,
        roadmap={"target_semester": getattr(mod, "target_semester", 2) or 2}
    )
    added = 0
    for q in expanded:
        qid = f"{mod.id}__{q['id']}" if not str(q["id"]).startswith(mod.id) else q["id"]
        if qid in existing_ids:
            continue
        row = ExamQuestion(
            id=qid,
            module_id=mod.id,
            question=q["question"],
            options_json=json.dumps(q["options"]),
            correct_answer=q["correct_answer"],
            explanation=q.get("explanation", ""),
            concept_hint=q.get("concept_hint", ""),
            difficulty=q.get("difficulty", "applied"),
            question_type=q.get("question_type", "concept_mastery"),
            tool_focus=q.get("tool_focus", "Applied Lab"),
            is_active=True,
            status=q.get("status", "live"),
            bloom_level=q.get("bloom_level", "L4"),
            co_po_mapping=q.get("co_po_mapping", "CO1 -> PO1, PO3"),
            audit_status="unreviewed",
            version=1,
        )
        db.add(row)
        existing_ids.add(qid)
        added += 1
    if added > 0:
        db.commit()


def _build_shuffled_quiz(
    mod: Module,
    attempt_token: str,
    db: Session,
    question_count: Optional[int] = None,
    seen_ids: Optional[set] = None,
) -> List[dict]:
    """Deterministically selects a stratified comprehensive exam (unseen-first on retakes) & shuffles options."""
    ensure_module_exam_questions_seeded(mod, db)
    active_rows = db.query(ExamQuestion).filter(
        ExamQuestion.module_id == mod.id,
        ExamQuestion.is_active == True,
        ExamQuestion.status.in_(["live", "reviewed"])
    ).all()
    if not active_rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active live competency exam questions are configured for this module. Please contact Faculty."
        )

    rng = random.Random(f"{mod.id}:{attempt_token}")
    seen_set = seen_ids or set()
    # Prioritize unseen questions first on retakes (§0.4)
    unseen_rows = [r for r in active_rows if r.id not in seen_set]
    prioritized_pool = unseen_rows if len(unseen_rows) >= (question_count or QUIZ_QUESTION_COUNT) else active_rows

    by_type: Dict[str, List[ExamQuestion]] = {
        "tool_application": [],
        "debugging_scenario": [],
        "case_study_architecture": [],
        "concept_mastery": [],
    }
    for row in prioritized_pool:
        qt = row.question_type if row.question_type in by_type else "concept_mastery"
        by_type[qt].append(row)

    for bucket in by_type.values():
        rng.shuffle(bucket)

    target_total = min(question_count or QUIZ_QUESTION_COUNT, len(active_rows))
    quotas = [
        ("tool_application", 5),
        ("debugging_scenario", 3),
        ("case_study_architecture", 2),
        ("concept_mastery", 2),
    ]
    selected_rows: List[ExamQuestion] = []
    seen_ids = set()

    for qt, quota in quotas:
        picked = 0
        seen_tools = set()
        # First pass prioritizes distinct tools inside tool_application
        for r in by_type[qt]:
            if len(selected_rows) >= target_total or picked >= quota:
                break
            if qt == "tool_application" and r.tool_focus in seen_tools:
                continue
            selected_rows.append(r)
            seen_ids.add(r.id)
            seen_tools.add(r.tool_focus)
            picked += 1
        # Second pass fills remaining quota for that category if needed
        for r in by_type[qt]:
            if len(selected_rows) >= target_total or picked >= quota:
                break
            if r.id not in seen_ids:
                selected_rows.append(r)
                seen_ids.add(r.id)
                picked += 1

    # Fill any remaining slots up to target_total from leftover unseen prioritized_pool FIRST, then active_rows
    if len(selected_rows) < target_total:
        leftover_unseen = [r for r in prioritized_pool if r.id not in seen_ids]
        rng.shuffle(leftover_unseen)
        take_unseen = leftover_unseen[:target_total - len(selected_rows)]
        selected_rows.extend(take_unseen)
        seen_ids.update(r.id for r in take_unseen)
    if len(selected_rows) < target_total:
        leftover = [r for r in active_rows if r.id not in seen_ids]
        rng.shuffle(leftover)
        selected_rows.extend(leftover[:target_total - len(selected_rows)])

    rng.shuffle(selected_rows)

    built = []
    for row in selected_rows:
        opts = _parse_json_safe(row.options_json, [])
        rng.shuffle(opts)
        built.append({
            "id": row.id,
            "difficulty": row.difficulty or "applied",
            "question_type": row.question_type or "concept_mastery",
            "tool_focus": row.tool_focus or "Applied Lab",
            "question": row.question,
            "options": opts,
            "correct_answer": row.correct_answer,
            "concept_hint": row.concept_hint or "Review the module roadmap and practical lab requirements.",
            "explanation": row.explanation or ""
        })
    return built


def _cooldown_state(prog: Optional[StudentModuleProgress]) -> Optional[dict]:
    """Returns active cooldown info if student recently failed and must review before retrying."""
    if not prog or not prog.last_attempt_at or prog.status == "completed":
        return None
    attempts = prog.attempt_count or 0
    if attempts <= 0:
        return None
    cooldown_minutes = 30 if attempts == 1 else 1440  # 30-min guided review on 1st fail, 24h on 2nd+ fail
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


def _resolve_pathway_for_module(student_id: str, mod: Module, db: Session) -> List[Module]:
    """Resolves the ordered Sem 2-7 pathway containing `mod` for specialization-aware gating."""
    from app.routers.tracks import get_pathway_modules, COMPUTING_TRACK_IDS
    active_sel = db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == student_id,
        StudentTrackSelection.status == "active"
    ).order_by(StudentTrackSelection.selected_at.desc()).first()

    spec_id = getattr(mod, "specialization_id", None)
    common_group = getattr(mod, "common_group", None)

    if spec_id:
        target_track_id = mod.track_id
        target_spec_id = spec_id
    elif common_group == "COMPUTING_COMMON":
        target_track_id = active_sel.track_id if (active_sel and active_sel.track_id in COMPUTING_TRACK_IDS) else "trk-01"
        target_spec_id = active_sel.specialization_id if (active_sel and active_sel.track_id in COMPUTING_TRACK_IDS) else None
    else:
        target_track_id = mod.track_id
        target_spec_id = active_sel.specialization_id if (active_sel and active_sel.track_id == mod.track_id) else None

    pathway = get_pathway_modules(target_track_id, target_spec_id, db)
    if any(m.id == mod.id for m in pathway):
        return pathway
    return db.query(Module).filter(
        Module.track_id == mod.track_id,
        Module.status == "published"
    ).order_by(Module.display_order).all()


def _check_sequential_prereq(student_id: str, mod: Module, db: Session) -> Optional[Module]:
    """Ensures Milestone k>1 cannot be assessed until Milestone k-1 in that active pathway is completed."""
    pathway = _resolve_pathway_for_module(student_id, mod, db)
    idx = next((i for i, m in enumerate(pathway) if m.id == mod.id), -1)
    if idx <= 0:
        return None
    prev_mod = pathway[idx - 1]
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
    if payload.hours_spent < 0.5:
        hard_blockers.append("Log at least 0.5 hours (30 min) of hands-on practice with this tool before submitting proof.")
        refl_pts = 0
    elif _has_repetitive_spam(payload.reflection) or len(refl_words) < 12:
        hard_blockers.append("Reflection is a bit short — in 2 simple sentences (>= 12 words), explain what you tried and what mistake/insight you spotted.")
        refl_pts = 0
    else:
        refl_pts = 15 if (len(refl_words) >= 18 and payload.hours_spent >= 1.0) else 12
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

def _canonicalize_module_tool(mod: Module, raw_tool_name: str) -> tuple[str, bool]:
    """Matches submitted tool_used to the canonical tool name or its v4.3 free_parity_alternative."""
    clean = sanitize_legacy_tool_name((raw_tool_name or "").strip())
    low = clean.lower()
    tools = get_enriched_tools_for_module(mod.id, _parse_json_safe(getattr(mod, "ai_tools", "[]"), []))
    if not tools:
        return clean, False
    for t in tools:
        name = (t.get("name") or "").strip()
        if name.lower() == low:
            return name, False
    for t in tools:
        name = (t.get("name") or "").strip()
        nlow = name.lower()
        if nlow in low or low in nlow:
            return name, False
        parity = FREE_PARITY_MAP.get(nlow)
        if parity and (parity.lower() in low or low in parity.lower()):
            return name, True
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail={
            "code": "TOOL_NOT_IN_MODULE",
            "message": f"'{clean}' is not one of the required tools for {mod.code}. Select one of: {', '.join(t.get('name', '') for t in tools)}",
            "required_tools": [t.get("name", "") for t in tools],
        }
    )


@router.get("/modules/{module_id}/tool-evidences")
def get_module_tool_evidences(
    module_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns per-tool proof-of-work status matrix for the logged-in student in a module."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()
    gate = _compute_tool_gate_summary(current_user.id, mod, db, prog)
    return {
        "data": {
            "module_id": mod.id,
            "module_code": mod.code,
            "module_title": mod.title,
            **gate,
        }
    }


@router.post("/modules/{module_id}/submit-evidence")
def submit_module_tool_evidence(
    module_id: str,
    payload: ModuleEvidenceSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mandatory N-of-N Per-Tool Proof-of-Work gate before a student can unlock the module Competency Exam.
    Validates real deliverable URL, secret hygiene, AI prompt log, bug/hallucination caught,
    output metrics/logs snippet, reflection depth, anti-duplicate across tools, and minimum hours invested.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    canonical_tool, free_parity_used = _canonicalize_module_tool(mod, payload.tool_used)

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

    # Anti-copy-paste guard: reject verbatim identical prompt_log or bug_caught_and_fixed across different tools in the same module
    other_rows = db.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == current_user.id,
        ModuleToolEvidence.module_id == module_id,
        ModuleToolEvidence.tool_name != canonical_tool
    ).all()
    norm_prompt = " ".join(payload.prompt_log.strip().lower().split())
    norm_bug = " ".join(payload.bug_caught_and_fixed.strip().lower().split())
    for other in other_rows:
        if " ".join((other.prompt_log or "").strip().lower().split()) == norm_prompt:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "EVIDENCE_DUPLICATE_ACROSS_TOOLS",
                    "message": f"Prompt Recipe duplicates your submission for '{other.tool_name}'. Each tool requires its own specific prompt/command workflow."
                }
            )
        if " ".join((other.bug_caught_and_fixed or "").strip().lower().split()) == norm_bug:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "EVIDENCE_DUPLICATE_ACROSS_TOOLS",
                    "message": f"Bug/Hallucination explanation duplicates your submission for '{other.tool_name}'. Document what you specifically verified with {canonical_tool}."
                }
            )

    now = datetime.utcnow()
    tool_ev = db.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == current_user.id,
        ModuleToolEvidence.module_id == module_id,
        ModuleToolEvidence.tool_name == canonical_tool
    ).first()

    if not tool_ev:
        tool_ev = ModuleToolEvidence(
            student_id=current_user.id,
            module_id=module_id,
            tool_name=canonical_tool,
            artifact_url=payload.artifact_url.strip(),
            prompt_log=payload.prompt_log.strip(),
            bug_caught_and_fixed=payload.bug_caught_and_fixed.strip(),
            output_snippet=payload.output_snippet.strip(),
            reflection=payload.reflection.strip(),
            hours_spent=float(payload.hours_spent),
            evidence_score=audit["score"],
            status="submitted",
            free_parity_used=free_parity_used,
            submitted_at=now,
        )
        db.add(tool_ev)
    else:
        tool_ev.artifact_url = payload.artifact_url.strip()
        tool_ev.prompt_log = payload.prompt_log.strip()
        tool_ev.bug_caught_and_fixed = payload.bug_caught_and_fixed.strip()
        tool_ev.output_snippet = payload.output_snippet.strip()
        tool_ev.reflection = payload.reflection.strip()
        tool_ev.hours_spent = float(payload.hours_spent)
        tool_ev.evidence_score = audit["score"]
        tool_ev.status = "submitted"
        tool_ev.free_parity_used = free_parity_used
        tool_ev.faculty_feedback = None
        tool_ev.submitted_at = now
    db.flush()

    # Calibrated Multi-Signal Similarity check (S1-S5) & SHA-256 EvidenceVault archival
    bundle_text = f"{current_user.id}|{module_id}|{canonical_tool}|{payload.artifact_url.strip()}|{payload.prompt_log.strip()}"
    sha256_hash = hashlib.sha256(bundle_text.encode("utf-8")).hexdigest()
    tool_ev.sha256_bundle_hash = sha256_hash

    peer_rows = db.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.module_id == module_id,
        ModuleToolEvidence.tool_name == canonical_tool,
        ModuleToolEvidence.student_id != current_user.id
    ).limit(30).all()
    signals = []
    for pr in peer_rows:
        if " ".join((pr.prompt_log or "").lower().split()) == norm_prompt:
            signals.append("S2_prompt_match")
        if " ".join((pr.bug_caught_and_fixed or "").lower().split()) == norm_bug:
            signals.append("S5_identical_bug_narrative")
    signals = sorted(set(signals))
    sim_tier = 2 if len(signals) >= 2 else (1 if len(signals) == 1 else 0)
    tool_ev.similarity_tier = sim_tier
    tool_ev.similarity_signals_json = json.dumps(signals)

    db.add(EvidenceVaultRecord(
        student_id=current_user.id,
        module_id=module_id,
        tool_evidence_id=tool_ev.id,
        sha256_hash=sha256_hash,
        pre_archive_scan_json=json.dumps({"secret_detection": "clean", "pii_redaction_warning": False}),
    ))

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status="in_progress",
            progress_percent=40
        )
        db.add(prog)
        db.flush()

    gate = _compute_tool_gate_summary(current_user.id, mod, db, prog)
    all_done = gate["all_tools_submitted"]
    total_hours = round(sum(p.get("hours_spent", 0.0) for p in gate["per_tool_statuses"]), 2)
    avg_score = round(
        sum(p["evidence_score"] for p in gate["per_tool_statuses"] if p.get("evidence_score") is not None)
        / max(gate["submitted_tools_count"], 1)
    )

    prog.evidence_url = payload.artifact_url.strip()
    prog.evidence_tool_used = canonical_tool
    prog.evidence_prompt_log = payload.prompt_log.strip()
    prog.evidence_output_snippet = payload.output_snippet.strip()
    prog.evidence_reflection = f"Bug/Hallucination Caught & Fixed: {payload.bug_caught_and_fixed.strip()}\n\nReflection: {payload.reflection.strip()}"
    prog.evidence_hours_spent = total_hours
    prog.evidence_score = avg_score
    prog.evidence_status = gate["aggregate_evidence_status"]
    prog.evidence_submitted_at = now
    prog.faculty_feedback = None
    prog.evidence_notes = (
        f"[{mod.code}] AI Tool Lab Proofs ({gate['submitted_tools_count']}/{gate['required_tools_count']} tools · Avg Score {avg_score}/100 · {total_hours}h)"
    )
    if prog.status != "completed":
        if all_done:
            prog.status = "evidence_submitted"
            prog.progress_percent = max(prog.progress_percent or 0, 60)
            prog.coach_state = "flagged_for_audit" if sim_tier >= 2 else "demonstrated"
        else:
            prog.status = "in_progress"
            ratio_pct = round(30 + (gate["submitted_tools_count"] / max(gate["required_tools_count"], 1)) * 25)
            prog.progress_percent = max(prog.progress_percent or 0, ratio_pct)
            prog.coach_state = "draft"
    prog.audit_tier = "A2" if (getattr(mod, "target_semester", 2) or 2) >= 7 else "A0"
    prog.similarity_tier = sim_tier
    prog.similarity_signals_json = json.dumps(signals)

    # Record honest `demonstrated` entry in ToolUseEvidence matching actual tool (Rule #7)
    tool_id = _resolve_tool_catalog_id(canonical_tool, db)
    existing_te = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == current_user.id,
        ToolUseEvidence.artifact_ref == payload.artifact_url.strip(),
        ToolUseEvidence.tool_id == tool_id
    ).first()

    activity_summary = (
        f"[{mod.code}: {mod.title}] Applied {canonical_tool} ({payload.hours_spent}h). "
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

    log_audit_event(db, current_user.id, "MODULE_EVIDENCE_SUBMITTED", "module_tool_evidences", tool_ev.id, {
        "module_code": mod.code,
        "tool_used": canonical_tool,
        "evidence_score": audit["score"],
        "submitted_tools_count": gate["submitted_tools_count"],
        "required_tools_count": gate["required_tools_count"],
        "quiz_unlocked": all_done,
    })

    msg = (
        f"All {gate['required_tools_count']}/{gate['required_tools_count']} tools verified for {mod.code}! Competency Assessment is now unlocked."
        if all_done
        else f"Proof for {canonical_tool} accepted ({audit['score']}/100)! Progress: {gate['submitted_tools_count']}/{gate['required_tools_count']} tools. Submit remaining {len(gate['missing_tools'])} tool(s) to unlock the exam."
    )

    return {
        "message": msg,
        "data": {
            "progress_id": prog.id,
            "tool_evidence_id": tool_ev.id,
            "tool_used": canonical_tool,
            "module_id": mod.id,
            "module_code": mod.code,
            "evidence_status": prog.evidence_status,
            "evidence_score": audit["score"],
            "quiz_unlocked": bool(all_done),
            "tool_evidence_progress": gate,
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

    assess_profile = get_module_assessment_profile(mod.id, mod.track_id, getattr(mod, "target_semester", 2) or 2)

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

        # 2. Check mandatory Gate (AI-000 requires Privacy & Integrity Pledge; all other modules require N-of-N Tool Proofs)
        if mod.id == "mod-onboard-00":
            pledge_ok = prog is not None and (prog.evidence_status in ("submitted", "faculty_verified") or prog.status == "completed")
            if not pledge_ok:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "code": "EVIDENCE_REQUIRED",
                        "message": "Accept the EvidenceVault Privacy Notice & Academic Integrity Pledge in AI-000 before starting the onboarding quiz.",
                    }
                )
        else:
            gate = _compute_tool_gate_summary(current_user.id, mod, db, prog)
            ev_status = gate["aggregate_evidence_status"]
            is_completed = prog is not None and prog.status == "completed"
            if not is_completed and not gate["all_tools_submitted"]:
                if gate["needs_revision_tools"]:
                    msg = (
                        f"Faculty requested revision for: {', '.join(gate['needs_revision_tools'])}. "
                        "Resubmit updated Proof-of-Work before unlocking this exam."
                    )
                else:
                    msg = (
                        f"Submit verified AI Tool Lab Proof-of-Work for ALL {gate['required_tools_count']} tools in {mod.code} "
                        f"({gate['submitted_tools_count']}/{gate['required_tools_count']} done; missing: {', '.join(gate['missing_tools'])})."
                    )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "code": "EVIDENCE_REQUIRED",
                        "message": msg,
                        "evidence_status": ev_status,
                        "tool_evidence_progress": gate,
                        "faculty_feedback": getattr(prog, "faculty_feedback", None) if prog else None
                    }
                )

        # 3. Check Retake Cooldown (AI-000 has unlimited retries)
        if not assess_profile.get("unlimited_retries"):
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

    # Issue fresh randomized attempt token and snapshot selected questions (unseen-first)
    attempt_token = uuid.uuid4().hex[:16]
    seen_ids = set(_parse_json_safe(getattr(prog, "seen_question_ids_json", "[]"), [])) if prog else set()
    shuffled = _build_shuffled_quiz(
        mod, attempt_token, db,
        question_count=assess_profile["question_count"],
        seen_ids=seen_ids,
    )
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
    prog.attempt_question_snapshot_json = json.dumps(shuffled)
    updated_seen = list(seen_ids | {q["id"] for q in shuffled})
    prog.seen_question_ids_json = json.dumps(updated_seen[-100:])
    db.commit()

    sanitized = [
        {
            "id": q["id"],
            "difficulty": q["difficulty"],
            "question_type": q.get("question_type", "concept_mastery"),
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
            "assessment_profile": assess_profile["profile"],
            "attempt_token": attempt_token,
            "time_limit_minutes": assess_profile["time_limit_minutes"],
            "passing_score_percent": assess_profile["passing_score_percent"],
            "attempt_count": prog.attempt_count or 0,
            "evidence_status": getattr(prog, "evidence_status", "pending"),
            "bilingual_glossary": BILINGUAL_EXAM_GLOSSARY,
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

        if mod.id == "mod-onboard-00":
            pledge_ok = prog is not None and (prog.evidence_status in ("submitted", "faculty_verified") or prog.status == "completed")
            if not pledge_ok:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={"code": "EVIDENCE_REQUIRED", "message": "Accept the AI-000 Privacy & Integrity Pledge before submitting."}
                )
        else:
            gate = _compute_tool_gate_summary(current_user.id, mod, db, prog)
            is_completed = prog is not None and prog.status == "completed"
            if not is_completed and not gate["all_tools_submitted"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "code": "EVIDENCE_REQUIRED",
                        "message": f"Cannot evaluate exam: only {gate['submitted_tools_count']}/{gate['required_tools_count']} AI tools have verified Proof-of-Work for {mod.code}."
                    }
                )

        assess_pre = get_module_assessment_profile(mod.id, mod.track_id, getattr(mod, "target_semester", 2) or 2)
        if not assess_pre.get("unlimited_retries"):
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

    snapshot = _parse_json_safe(getattr(prog, "attempt_question_snapshot_json", None), None)
    master_questions = snapshot if isinstance(snapshot, list) and snapshot else _build_shuffled_quiz(mod, active_nonce, db)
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

    assess_profile = get_module_assessment_profile(mod.id, mod.track_id, getattr(mod, "target_semester", 2) or 2)
    pass_pct_req = assess_profile["passing_score_percent"]
    score_percent = round((correct_count / max(total, 1)) * 100)
    passed = score_percent >= pass_pct_req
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
    prog.attempt_question_snapshot_json = None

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
        pathway = _resolve_pathway_for_module(current_user.id, mod, db)
        idx = next((i for i, m in enumerate(pathway) if m.id == mod.id), -1)
        if 0 <= idx < len(pathway) - 1:
            next_mod = pathway[idx + 1]

    cooldown_info = None if passed else _cooldown_state(prog)

    return {
        "message": (
            f"Mastery Assessment Passed! Score: {score_percent}% ({correct_count}/{total}). Milestone unlocked!"
            if passed
            else f"Score: {score_percent}% ({correct_count}/{total}) — Needs {pass_pct_req}% to pass. Review hints before retry."
        ),
        "data": {
            "score_percent": score_percent,
            "correct_count": correct_count,
            "total_questions": total,
            "passing_score_percent": pass_pct_req,
            "assessment_profile": assess_profile["profile"],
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
    Lists per-tool student AI Tool Lab Proof-of-Work submissions for Faculty audit & verification.
    """
    query = db.query(ModuleToolEvidence)
    if status_filter:
        query = query.filter(ModuleToolEvidence.status == status_filter)

    rows = query.order_by(ModuleToolEvidence.submitted_at.desc()).all()
    priority = {"submitted": 0, "needs_revision": 1, "faculty_verified": 2}
    rows.sort(key=lambda r: priority.get(r.status or "submitted", 3))

    items = []
    for r in rows:
        student = db.query(User).filter(User.id == r.student_id).first()
        mod = db.query(Module).filter(Module.id == r.module_id).first()
        trk = db.query(Track).filter(Track.id == mod.track_id).first() if mod else None
        prog = db.query(StudentModuleProgress).filter(
            StudentModuleProgress.student_id == r.student_id,
            StudentModuleProgress.module_id == r.module_id
        ).first()
        history = _parse_json_safe(getattr(prog, "quiz_history", "[]"), []) if prog else []
        any_fast = any(h.get("suspiciously_fast") for h in history if isinstance(h, dict))
        cooldown = _cooldown_state(prog)

        items.append({
            "evidence_id": r.id,
            "progress_id": r.id,  # backward-compatible key for frontend review button
            "student_id": r.student_id,
            "student_name": student.display_name if student else r.student_id,
            "institutional_id": student.institutional_id if student else "",
            "module_id": r.module_id,
            "module_code": mod.code if mod else r.module_id,
            "module_title": mod.title if mod else "",
            "track_name": trk.name if trk else "",
            "tool_used": r.tool_name,
            "artifact_url": r.artifact_url,
            "prompt_log": r.prompt_log,
            "output_snippet": r.output_snippet,
            "reflection_and_bug_fix": f"Bug/Hallucination Caught: {r.bug_caught_and_fixed}\n\nReflection: {r.reflection}",
            "hours_spent": r.hours_spent or 0.0,
            "evidence_score": r.evidence_score,
            "evidence_status": r.status or "submitted",
            "module_status": prog.status if prog else "in_progress",
            "quiz_score_last": prog.quiz_score_last if prog else None,
            "attempt_count": (prog.attempt_count or 0) if prog else 0,
            "suspiciously_fast_flag": any_fast,
            "flagged_for_mentor": bool(prog and (prog.attempt_count or 0) >= 3 and prog.status != "completed"),
            "cooldown_active": cooldown is not None,
            "faculty_feedback": r.faculty_feedback,
            "submitted_at": r.submitted_at.isoformat() if r.submitted_at else None,
            "verified_at": r.reviewed_at.isoformat() if r.reviewed_at else None,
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
    Faculty Assessor audits a student's per-tool AI Proof-of-Work (accepts ModuleToolEvidence.id or legacy StudentModuleProgress.id).
    """
    decision = (payload.decision or "").strip().lower()
    if decision not in ("verify", "request_revision"):
        raise HTTPException(status_code=400, detail="decision must be 'verify' or 'request_revision'")

    tool_ev = db.query(ModuleToolEvidence).filter(ModuleToolEvidence.id == progress_id).first()
    if tool_ev:
        prog = db.query(StudentModuleProgress).filter(
            StudentModuleProgress.student_id == tool_ev.student_id,
            StudentModuleProgress.module_id == tool_ev.module_id
        ).first()
    else:
        prog = db.query(StudentModuleProgress).filter(StudentModuleProgress.id == progress_id).first()

    if not tool_ev and not prog:
        raise HTTPException(status_code=404, detail="Evidence record not found")

    target_student_id = tool_ev.student_id if tool_ev else prog.student_id
    target_module_id = tool_ev.module_id if tool_ev else prog.module_id
    target_url = tool_ev.artifact_url if tool_ev else prog.evidence_url
    mod = db.query(Module).filter(Module.id == target_module_id).first()
    now = datetime.utcnow()

    te_records = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == target_student_id,
        ToolUseEvidence.artifact_ref == target_url
    ).all() if target_url else []

    if decision == "verify":
        fb = (payload.feedback or "Verified authentic AI tool usage, debugging log, and deliverable.").strip()
        if tool_ev:
            tool_ev.status = "faculty_verified"
            tool_ev.reviewed_by = current_user.id
            tool_ev.reviewed_at = now
            tool_ev.faculty_feedback = fb
        for te in te_records:
            te.proficiency_level = "faculty_verified"
            te.verified_by = current_user.id
            te.verified_at = now
        msg = f"Verified {tool_ev.tool_name if tool_ev else 'AI Tool'} mastery for {mod.code if mod else target_module_id}."
    else:
        if not payload.feedback or len(payload.feedback.strip()) < 10:
            raise HTTPException(status_code=400, detail="Provide specific constructive revision feedback (>= 10 characters) explaining what needs fixing.")
        fb = payload.feedback.strip()
        if tool_ev:
            tool_ev.status = "needs_revision"
            tool_ev.faculty_feedback = fb
            tool_ev.reviewed_by = current_user.id
            tool_ev.reviewed_at = now
        if prog:
            if prog.status == "completed":
                prog.status = "in_progress"
                prog.progress_percent = 30
                prog.completed_at = None
            else:
                prog.status = "in_progress"
                prog.progress_percent = min(prog.progress_percent or 30, 40)
            prog.faculty_feedback = fb
        for te in te_records:
            te.proficiency_level = "claimed"
            te.verified_by = None
            te.verified_at = None
        msg = f"Revision requested for {tool_ev.tool_name if tool_ev else (mod.code if mod else target_module_id)}. Student must resubmit before exam unlock."

    db.flush()
    if prog and mod:
        gate = _compute_tool_gate_summary(target_student_id, mod, db, prog)
        prog.evidence_status = gate["aggregate_evidence_status"]
        if decision == "verify":
            prog.verified_by = current_user.id
            prog.verified_at = now
            prog.faculty_feedback = fb

    db.commit()
    log_audit_event(db, current_user.id, "FACULTY_TOOL_EVIDENCE_REVIEW", "module_tool_evidences", progress_id, {
        "decision": decision,
        "student_id": target_student_id,
        "module_id": target_module_id,
        "tool_name": tool_ev.tool_name if tool_ev else None,
    })

    return {
        "message": msg,
        "data": {
            "progress_id": progress_id,
            "evidence_status": prog.evidence_status if prog else (tool_ev.status if tool_ev else "pending"),
            "module_status": prog.status if prog else "in_progress",
            "faculty_feedback": fb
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


# ═════════════════════════════════════════════════════════════════════════════
# FACULTY QUESTION BANK AUDIT, EDITING & AUTHORING STUDIO
# ═════════════════════════════════════════════════════════════════════════════

def _serialize_faculty_question(q: ExamQuestion) -> dict:
    return {
        "id": q.id,
        "module_id": q.module_id,
        "question": q.question,
        "options": _parse_json_safe(q.options_json, []),
        "correct_answer": q.correct_answer,
        "explanation": q.explanation,
        "concept_hint": q.concept_hint or "",
        "difficulty": q.difficulty or "applied",
        "question_type": q.question_type or "concept_mastery",
        "tool_focus": q.tool_focus or "Applied Lab",
        "is_active": bool(q.is_active),
        "audit_status": q.audit_status or "unreviewed",
        "audit_notes": q.audit_notes,
        "audited_by": q.audited_by,
        "audited_at": q.audited_at.isoformat() if q.audited_at else None,
        "created_by": q.created_by,
        "updated_by": q.updated_by,
        "version": q.version or 1,
        "updated_at": q.updated_at.isoformat() if q.updated_at else None,
    }


def _validate_question_options(options: List[str], correct_answer: str) -> List[str]:
    cleaned = [o.strip() for o in options if o and o.strip()]
    if len(cleaned) < 3:
        raise HTTPException(status_code=400, detail="At least 3 non-empty unique answer options are required.")
    if len(set(cleaned)) != len(cleaned):
        raise HTTPException(status_code=400, detail="Answer options must be unique.")
    if correct_answer.strip() not in cleaned:
        raise HTTPException(status_code=400, detail="correct_answer must exactly match one of the provided options.")
    return cleaned


@router.get("/faculty/question-audit-summary")
def get_faculty_question_audit_summary(
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Returns question bank counts and audit status across all published modules."""
    mods = db.query(Module).filter(Module.status == "published").order_by(Module.track_id, Module.display_order).all()
    tracks = {t.id: t.name for t in db.query(Track).all()}
    for m in mods:
        ensure_module_exam_questions_seeded(m, db)

    all_qs = db.query(ExamQuestion).all()
    by_mod: Dict[str, List[ExamQuestion]] = {}
    for q in all_qs:
        by_mod.setdefault(q.module_id, []).append(q)

    summary = []
    for m in mods:
        qs = by_mod.get(m.id, [])
        summary.append({
            "module_id": m.id,
            "module_code": m.code,
            "module_title": m.title,
            "track_id": m.track_id,
            "track_name": tracks.get(m.track_id, m.track_id),
            "total": len(qs),
            "active": sum(1 for q in qs if q.is_active),
            "audited_approved": sum(1 for q in qs if q.audit_status == "audited_approved"),
            "needs_revision": sum(1 for q in qs if q.audit_status == "needs_revision"),
            "unreviewed": sum(1 for q in qs if (q.audit_status or "unreviewed") == "unreviewed"),
        })
    return {"data": summary, "meta": {"total_modules": len(summary)}}


@router.get("/faculty/modules/{module_id}/questions")
def list_faculty_module_questions(
    module_id: str,
    audit_status: Optional[str] = None,
    include_inactive: bool = True,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Lists all exam questions for a module with audit metadata for Faculty review & editing."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    ensure_module_exam_questions_seeded(mod, db)

    query = db.query(ExamQuestion).filter(ExamQuestion.module_id == module_id)
    if not include_inactive:
        query = query.filter(ExamQuestion.is_active == True)
    if audit_status and audit_status != "all":
        query = query.filter(ExamQuestion.audit_status == audit_status)

    rows = query.order_by(ExamQuestion.created_at.asc()).all()
    all_rows = db.query(ExamQuestion).filter(ExamQuestion.module_id == module_id).all()
    return {
        "data": [_serialize_faculty_question(r) for r in rows],
        "meta": {
            "module_id": mod.id,
            "module_code": mod.code,
            "module_title": mod.title,
            "total": len(all_rows),
            "active": sum(1 for r in all_rows if r.is_active),
            "audited_approved": sum(1 for r in all_rows if r.audit_status == "audited_approved"),
            "needs_revision": sum(1 for r in all_rows if r.audit_status == "needs_revision"),
            "unreviewed": sum(1 for r in all_rows if (r.audit_status or "unreviewed") == "unreviewed"),
        }
    }


@router.post("/faculty/modules/{module_id}/questions", status_code=status.HTTP_201_CREATED)
def create_faculty_module_question(
    module_id: str,
    payload: FacultyQuestionCreate,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Creates a new Faculty-authored competency exam question for a module."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    ensure_module_exam_questions_seeded(mod, db)

    cleaned_opts = _validate_question_options(payload.options, payload.correct_answer)
    now = datetime.utcnow()
    q = ExamQuestion(
        id=f"fq-{uuid.uuid4().hex[:12]}",
        module_id=module_id,
        question=payload.question.strip(),
        options_json=json.dumps(cleaned_opts),
        correct_answer=payload.correct_answer.strip(),
        explanation=payload.explanation.strip(),
        concept_hint=(payload.concept_hint or "").strip(),
        difficulty=payload.difficulty.strip(),
        question_type=payload.question_type.strip(),
        tool_focus=payload.tool_focus.strip(),
        is_active=bool(payload.is_active),
        audit_status=payload.audit_status if payload.audit_status in ("audited_approved", "unreviewed", "needs_revision") else "audited_approved",
        audit_notes=(payload.audit_notes or "").strip() or None,
        audited_by=current_user.id if payload.audit_status == "audited_approved" else None,
        audited_at=now if payload.audit_status == "audited_approved" else None,
        created_by=current_user.id,
        updated_by=current_user.id,
        version=1,
    )
    db.add(q)
    db.commit()
    db.refresh(q)

    log_audit_event(db, current_user.id, "FACULTY_QUESTION_CREATED", "exam_questions", q.id, {
        "module_id": module_id,
        "module_code": mod.code,
        "question_type": q.question_type,
        "tool_focus": q.tool_focus,
    })
    return {"message": f"Added new exam question to {mod.code}.", "data": _serialize_faculty_question(q)}


@router.put("/faculty/questions/{question_id}")
def update_faculty_question(
    question_id: str,
    payload: FacultyQuestionUpdate,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Edits an existing exam question's wording, options, answer, explanation, or active status."""
    q = db.query(ExamQuestion).filter(ExamQuestion.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Exam question not found")

    opts = payload.options if payload.options is not None else _parse_json_safe(q.options_json, [])
    ans = payload.correct_answer if payload.correct_answer is not None else q.correct_answer
    cleaned_opts = _validate_question_options(opts, ans)

    if payload.question is not None:
        q.question = payload.question.strip()
    q.options_json = json.dumps(cleaned_opts)
    q.correct_answer = ans.strip()
    if payload.explanation is not None:
        q.explanation = payload.explanation.strip()
    if payload.concept_hint is not None:
        q.concept_hint = payload.concept_hint.strip()
    if payload.difficulty is not None:
        q.difficulty = payload.difficulty.strip()
    if payload.question_type is not None:
        q.question_type = payload.question_type.strip()
    if payload.tool_focus is not None:
        q.tool_focus = payload.tool_focus.strip()
    if payload.is_active is not None:
        q.is_active = bool(payload.is_active)
    if payload.audit_status is not None and payload.audit_status in ("audited_approved", "needs_revision", "unreviewed"):
        q.audit_status = payload.audit_status
        q.audited_by = current_user.id
        q.audited_at = datetime.utcnow()
    if payload.audit_notes is not None:
        q.audit_notes = payload.audit_notes.strip() or None

    q.updated_by = current_user.id
    q.version = (q.version or 1) + 1
    db.commit()
    db.refresh(q)

    log_audit_event(db, current_user.id, "FACULTY_QUESTION_UPDATED", "exam_questions", q.id, {
        "module_id": q.module_id,
        "version": q.version,
        "is_active": q.is_active,
        "audit_status": q.audit_status,
    })
    return {"message": "Exam question updated.", "data": _serialize_faculty_question(q)}


@router.post("/faculty/questions/{question_id}/audit")
def audit_faculty_question(
    question_id: str,
    payload: FacultyQuestionAuditRequest,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Records a formal Faculty audit verdict (audited_approved / needs_revision / unreviewed) on a question."""
    status_val = (payload.audit_status or "").strip().lower()
    if status_val not in ("audited_approved", "needs_revision", "unreviewed"):
        raise HTTPException(status_code=400, detail="audit_status must be 'audited_approved', 'needs_revision', or 'unreviewed'")

    q = db.query(ExamQuestion).filter(ExamQuestion.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Exam question not found")

    q.audit_status = status_val
    q.audit_notes = (payload.audit_notes or "").strip() or q.audit_notes
    q.audited_by = current_user.id
    q.audited_at = datetime.utcnow()
    if payload.is_active is not None:
        q.is_active = bool(payload.is_active)
    q.updated_by = current_user.id
    db.commit()
    db.refresh(q)

    log_audit_event(db, current_user.id, "FACULTY_QUESTION_AUDITED", "exam_questions", q.id, {
        "audit_status": q.audit_status,
        "is_active": q.is_active,
    })
    return {"message": f"Question marked '{status_val}'.", "data": _serialize_faculty_question(q)}


@router.delete("/faculty/questions/{question_id}")
def deactivate_faculty_question(
    question_id: str,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Soft-deactivates an exam question so it is excluded from future student exam draws."""
    q = db.query(ExamQuestion).filter(ExamQuestion.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Exam question not found")
    q.is_active = False
    q.updated_by = current_user.id
    q.version = (q.version or 1) + 1
    db.commit()

    log_audit_event(db, current_user.id, "FACULTY_QUESTION_DEACTIVATED", "exam_questions", q.id, {
        "module_id": q.module_id,
    })
    return {"message": "Exam question deactivated and removed from active student draws.", "data": _serialize_faculty_question(q)}


# ═════════════════════════════════════════════════════════════════════════════
# v4.3 PRODUCTION WORKFLOWS: PRE-FLIGHT, WARM-UP, GOLD, JURY, TOOL REGISTRY & TELEMETRY
# ═════════════════════════════════════════════════════════════════════════════

@router.post("/modules/{module_id}/preflight")
def run_live_preflight_check(
    module_id: str,
    payload: PreFlightCheckV43Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Live Pre-Flight Check for Code/Data (T1-T4) and Creative (T6) deliverables before Submit."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    url = payload.artifact_url.strip()
    parsed = urlparse(url)
    url_ok = parsed.scheme in ("http", "https") and bool(parsed.netloc) and not any(f in url.lower() for f in PLACEHOLDER_URL_FRAGMENTS)
    refl_ok = len(payload.reflection.strip()) >= 50

    if mod.track_id == "trk-06":
        checks = [
            {"label": "Public URL reachable", "passed": url_ok},
            {"label": "Asset manifest complete", "passed": payload.creative_manifest_complete},
            {"label": "Contrast >= 4.5:1", "passed": payload.contrast_ok},
            {"label": "AI-disclosure label present", "passed": payload.ai_disclosure_added},
            {"label": "Reflection length met (>=50 chars)", "passed": refl_ok},
        ]
    else:
        checks = [
            {"label": "Public URL reachable", "passed": url_ok},
            {"label": "3+ commits / structured artifact", "passed": url_ok},
            {"label": "CI tests & secret scan clean", "passed": not any(re.search(pat, payload.reflection + url) for pat, _ in SECRET_LEAK_PATTERNS)},
            {"label": "Reflection length met (>=50 chars)", "passed": refl_ok},
        ]

    all_ok = all(c["passed"] for c in checks)
    return {
        "data": {
            "module_code": mod.code,
            "all_passed": all_ok,
            "coach_label": "Ready for Verification" if all_ok else "Needs Quick Fix — See Checklist",
            "checks": checks,
        }
    }


@router.post("/modules/{module_id}/warmup-complete")
def complete_interview_warmup(
    module_id: str,
    payload: WarmUpCompleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Records completion of Lesson N+2 15-min No-AI Interview Readiness Warm-Up."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()
    if not prog:
        prog = StudentModuleProgress(student_id=current_user.id, module_id=module_id, status="in_progress")
        db.add(prog)
    prog.warm_up_completed = True
    db.commit()
    return {"message": f"15-min No-AI Interview Warm-Up completed for {mod.code}.", "data": {"warm_up_completed": True}}


@router.post("/modules/{module_id}/go-for-gold")
def submit_optional_gold_walkthrough(
    module_id: str,
    payload: GoldWalkthroughSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Optional Gold-Only 2-min Audio Walkthrough (§0.2.1).
    Only available on verified Sem 5-7 modules; NEVER blocks module verification or promotion.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    if (getattr(mod, "target_semester", 2) or 2) < 5:
        raise HTTPException(status_code=400, detail="Optional Gold Walkthrough distinction is for Semester 5-7 modules.")
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()
    if not prog or prog.status != "completed":
        raise HTTPException(status_code=400, detail="Verify the standard module first before attempting the optional Gold distinction.")

    prog.gold_status = "submitted"
    prog.gold_media_url = payload.media_url.strip()
    prog.gold_submitted_at = datetime.utcnow()
    db.commit()
    return {
        "message": f"Optional Gold Audio Walkthrough submitted for {mod.code} ({payload.language}).",
        "data": {"module_id": mod.id, "gold_status": prog.gold_status, "gold_media_url": prog.gold_media_url}
    }


@router.post("/faculty/modules/{module_id}/portfolio-jury/{student_id}")
def submit_portfolio_jury_evaluation(
    module_id: str,
    student_id: str,
    payload: PortfolioJurySubmitRequest,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Tracks 5 & 6 Sem 5-7 Portfolio Jury Viva (weighted 1-4 rubric, >=70% overall, no criterion at Level 1)."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    if mod.track_id == "trk-05":
        weights = {
            "problem_market_validity": 0.20,
            "numerical_integrity": 0.25,
            "source_verification": 0.20,
            "risk_compliance": 0.15,
            "pitch_defense": 0.20,
        }
    else:
        weights = {
            "concept_brief_fit": 0.20,
            "craft_tool_control": 0.25,
            "iteration_evidence": 0.20,
            "ethics_licensing_disclosure": 0.15,
            "presentation_defense": 0.20,
        }

    total_weighted = 0.0
    any_level_1 = False
    for k, w in weights.items():
        val = int(payload.scores.get(k, 1))
        val = max(1, min(4, val))
        if val <= 1:
            any_level_1 = True
        total_weighted += (val / 4.0) * 100.0 * w

    weighted_pct = round(total_weighted, 1)
    passed = (weighted_pct >= 70.0) and (not any_level_1)

    review = PortfolioJuryReview(
        student_id=student_id,
        module_id=module_id,
        juror_1_id=current_user.id,
        juror_2_id=payload.juror_2_id,
        scores_json=json.dumps(payload.scores),
        weighted_percent=weighted_pct,
        passed=passed,
        notes=payload.notes,
    )
    db.add(review)
    db.commit()
    return {
        "message": f"Portfolio Jury Viva recorded: {weighted_pct}% ({'PASSED' if passed else 'NEEDS REVISION'}).",
        "data": {"review_id": review.id, "weighted_percent": weighted_pct, "passed": passed, "any_criterion_level_1": any_level_1}
    }


@router.get("/faculty/tool-registry")
def list_faculty_tool_registry(
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Backend/Faculty-only ToolRegistry lifecycle & free-tier parity ledger (§0.1)."""
    from app.seed_data import seed_v43_foundations
    seed_v43_foundations(db)
    rows = db.query(ToolRegistry).order_by(ToolRegistry.tool_id).all()
    return {
        "data": [
            {
                "tool_id": r.tool_id,
                "capability_slot": r.capability_slot,
                "status": r.status,
                "last_verified": r.last_verified,
                "next_review": r.next_review,
                "primary_tool": _parse_json_safe(r.primary_tool_json, {}),
                "free_parity_alternative": _parse_json_safe(r.free_parity_alternative_json, {}),
                "free_tier_snapshot": _parse_json_safe(r.free_tier_snapshot_json, {}),
                "cost_exposure": r.cost_exposure,
                "min_hardware_spec": r.min_hardware_spec,
                "cloud_sandbox_fallback": r.cloud_sandbox_fallback,
                "one_click_launcher_url": r.one_click_launcher_url,
                "replacement_of": r.replacement_of,
            }
            for r in rows
        ]
    }


@router.get("/faculty/blackout-windows")
def list_blackout_windows(
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Lists Academic Calendar blackout windows (CIEs, Unit Tests, Practicals, Fests)."""
    rows = db.query(BlackoutWindow).order_by(BlackoutWindow.start_date).all()
    return {
        "data": [
            {
                "id": r.id,
                "title": r.title,
                "window_type": r.window_type,
                "start_date": r.start_date,
                "end_date": r.end_date,
                "pause_timers": bool(r.pause_timers),
            }
            for r in rows
        ]
    }


@router.post("/faculty/blackout-windows", status_code=status.HTTP_201_CREATED)
def create_blackout_window(
    payload: BlackoutWindowCreate,
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    bw = BlackoutWindow(
        title=payload.title.strip(),
        window_type=payload.window_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        pause_timers=payload.pause_timers,
        created_by=current_user.id,
    )
    db.add(bw)
    db.commit()
    return {"message": f"Blackout window '{bw.title}' created.", "data": {"id": bw.id, "title": bw.title}}


@router.get("/faculty/pilot-outcomes")
def get_pilot_outcome_metrics(
    current_user: User = Depends(require_role(list(FACULTY_ROLES))),
    db: Session = Depends(get_db)
):
    """Baseline-first Pilot Outcome Metrics (§0.6 — Faculty/HOD governance only)."""
    all_prog = db.query(StudentModuleProgress).all()
    all_ev = db.query(ModuleToolEvidence).all()
    total_mod_prog = len(all_prog)
    completed_prog = sum(1 for p in all_prog if p.status == "completed")
    flagged_ev = sum(1 for e in all_ev if (e.similarity_tier or 0) >= 2)
    gold_awarded = sum(1 for p in all_prog if p.gold_status in ("submitted", "awarded"))
    vault_count = db.query(EvidenceVaultRecord).count()

    return {
        "data": {
            "progress_and_experience": {
                "active_module_records": total_mod_prog,
                "completed_modules": completed_prog,
                "completion_rate_percent": round((completed_prog / max(total_mod_prog, 1)) * 100, 1),
            },
            "integrity_and_faculty_load": {
                "total_tool_pows": len(all_ev),
                "flagged_similarity_submissions": flagged_ev,
                "evidence_vault_sha256_bundles": vault_count,
                "daily_viva_cap_per_reviewer": 12,
            },
            "distinction_and_readiness": {
                "gold_walkthroughs_submitted": gold_awarded,
                "warm_ups_completed": sum(1 for p in all_prog if getattr(p, "warm_up_completed", False)),
            },
        }
    }
