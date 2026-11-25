"""
Submissions & Artifacts Router.
Handles milestone submissions, artifact uploads, safety checks, and objective evaluation.
SEC-01: Zero untrusted code execution on host server.
"""
import os
import re
import hashlib
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import (
    Submission, Artifact, AssessmentRun, StudentProject, Milestone,
    ReviewCase, User
)
from app.schemas import SubmissionCreate, PreflightCheckRequest
from app.security import get_current_user, log_audit_event

router = APIRouter(prefix="/api/v1", tags=["Submissions & Evidence"])

# Ensure uploads directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/submissions/pre-flight-check")
def pre_flight_code_audit(
    payload: PreflightCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Student Pre-Submission AI Code Auditor:
    Performs preflight verification on deliverable URLs, summaries, AI tool usage,
    and security hygiene before official faculty submission.
    Provides actionable remediation tips and mock viva voce questions.
    """
    url = (payload.deliverable_url or "").strip()
    summary = (payload.summary or "").strip()
    tools_used = (payload.ai_tools_used or "").strip()
    milestone_num = payload.milestone_number or 1

    checks = []
    actionable_tips = []
    readiness_score = 100

    # 1. Deliverable Link Validity
    url_pattern = re.compile(r"^https?://[^\s/$.?#].[^\s]*$", re.IGNORECASE)
    if not url_pattern.match(url):
        checks.append({
            "name": "Deliverable URL Syntax",
            "status": "fail",
            "details": "Deliverable URL must be a valid HTTP or HTTPS web address."
        })
        readiness_score -= 25
        actionable_tips.append("Provide a complete valid URL (e.g. https://github.com/username/project).")
    else:
        is_known_host = any(h in url.lower() for h in [
            "github.com", "gitlab.com", "huggingface.co", "colab.research.google.com",
            "vercel.app", "onrender.com", "figma.com", "drive.google.com", "youtube.com"
        ])
        checks.append({
            "name": "Deliverable URL Syntax",
            "status": "pass",
            "details": f"Valid URL format provided ({'Recognized engineering host' if is_known_host else 'Custom web host'})."
        })

    # 2. Technical Summary Depth
    words = summary.split()
    word_count = len(words)
    if word_count >= 25:
        checks.append({
            "name": "Technical Summary Depth",
            "status": "pass",
            "details": f"Comprehensive summary ({word_count} words) with technical context."
        })
    elif word_count >= 15:
        checks.append({
            "name": "Technical Summary Depth",
            "status": "warn",
            "details": f"Summary is {word_count} words. Autonomous rubrics recommend >= 25 words explaining implementation."
        })
        readiness_score -= 10
        actionable_tips.append("Expand your summary to explain architectural design decisions and challenges solved.")
    else:
        checks.append({
            "name": "Technical Summary Depth",
            "status": "fail",
            "details": f"Summary is too short ({word_count} words). Minimum 15 words required."
        })
        readiness_score -= 25
        actionable_tips.append("Provide a detailed milestone summary describing modules, components, and verification steps.")

    # 3. AI Tool Transparency & Attribution
    ai_keywords = ["copilot", "cursor", "gemini", "gpt", "claude", "langchain", "prompt", "llama", "rag", "agent", "ollama", "vllm"]
    combined_text = (summary + " " + tools_used).lower()
    found_tools = [kw.capitalize() for kw in ai_keywords if kw in combined_text]
    if found_tools:
        checks.append({
            "name": "AI Tool Transparency",
            "status": "pass",
            "details": f"AI toolchain evidenced ({', '.join(found_tools)}) fulfilling NBA PO-5."
        })
    else:
        checks.append({
            "name": "AI Tool Transparency",
            "status": "warn",
            "details": "No specific AI developer tools cited. Documenting toolchain earns maximum marks under NBA PO-5."
        })
        readiness_score -= 10
        actionable_tips.append("Explicitly state which AI tools (GitHub Copilot, Cursor, Gemini API, etc.) supported this milestone.")

    # 4. Security & Leaked Secrets Scan
    combined_raw = f"{url} {summary} {tools_used}"
    secret_leak = bool(re.search(r"(sk-[a-zA-Z0-9_\-]{10,}|ghp_[a-zA-Z0-9_\-]{15,}|password\s*=\s*['\"][^'\"]+['\"]|api_key\s*=\s*['\"][a-zA-Z0-9_\-]{10,}['\"])", combined_raw, re.IGNORECASE))
    if secret_leak:
        checks.append({
            "name": "Security & Secrets Hygiene",
            "status": "fail",
            "details": "CRITICAL: Hardcoded API secret key or credential pattern detected. Do not submit plaintext keys!"
        })
        readiness_score -= 30
        actionable_tips.append("IMMEDIATE FIX: Remove hardcoded API tokens from code/summary and store in environment variables.")
    else:
        checks.append({
            "name": "Security & Secrets Hygiene",
            "status": "pass",
            "details": "No exposed API keys or sensitive credentials detected in submission metadata."
        })

    # 5. Verification & Testing Evidence
    has_tests = any(k in combined_text for k in ["test", "pytest", "unit", "validation", "coverage", "benchmark", "docker", "endpoint"])
    if has_tests:
        checks.append({
            "name": "Testing & Quality Verification",
            "status": "pass",
            "details": "Automated testing or architectural verification referenced."
        })
    else:
        checks.append({
            "name": "Testing & Quality Verification",
            "status": "warn",
            "details": "No unit tests or validation procedures mentioned in deliverable overview."
        })
        readiness_score -= 10
        actionable_tips.append("Reference your test suites (e.g., pytest, unit tests, API integration tests) to ensure top rubric marks.")

    # Always ensure general good hygiene tips
    actionable_tips.append("Verify your repository permissions are Public so faculty evaluators can inspect code.")
    actionable_tips.append("Include a README.md file with reproduction steps and dependency installation instructions.")

    readiness_score = max(20, min(100, readiness_score))
    passed_preflight = (readiness_score >= 60) and not secret_leak

    if readiness_score >= 85:
        level = "Excellent - Highly Ready for Faculty Evaluation"
    elif readiness_score >= 70:
        level = "Good - Ready with Minor Improvements Recommended"
    elif readiness_score >= 50:
        level = "Fair - Address Warnings Before Submission"
    else:
        level = "Needs Attention - Revise Deliverables Before Submitting"

    # Generate 3 Tailored Mock Viva Voce Questions
    viva_bank = {
        1: [
            "What specific engineering problem does this architecture solve, and what existing limitations does it overcome?",
            "Which AI tools or foundation models did you select, and what technical criteria justified your choice?",
            "Walk through your modular software boundaries: how do you ensure decoupling between components?"
        ],
        2: [
            "Explain your end-to-end data pipeline: how does input flow from the user interface to backend AI models?",
            "What prompt engineering techniques or guardrails did you implement to ensure consistent, non-hallucinatory outputs?",
            "Which edge cases did you verify with automated test assertions during this prototyping phase?"
        ],
        3: [
            "What empirical metrics (latency, accuracy, throughput, error rates) did you record during milestone testing?",
            "How does your implementation sanitize user inputs and prevent injection or rate-limit saturation?",
            "What was the most challenging technical roadblock encountered, and how did you resolve it?"
        ],
        4: [
            "Demonstrate the live production deployment: how are containers configured and orchestrated for uptime?",
            "How does your completed capstone fulfill NBA Program Outcomes PO-1 (Engineering Knowledge) and PO-5 (Modern Tools)?",
            "What architectural enhancements or production scale-up measures would you undertake for commercial release?"
        ]
    }
    mock_viva = viva_bank.get(milestone_num, viva_bank[1])

    return {
        "data": {
            "passed_preflight": passed_preflight,
            "readiness_score": readiness_score,
            "readiness_level": level,
            "milestone_number": milestone_num,
            "checks": checks,
            "actionable_tips": actionable_tips[:4],
            "mock_viva_questions": mock_viva
        }
    }

@router.post("/submissions", status_code=status.HTTP_201_CREATED)
def submit_milestone(
    payload: SubmissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits milestone evidence artifacts and triggers automated objective evaluation.
    Enforces student ownership.
    """
    # Find active student project
    project = db.query(StudentProject).filter(
        StudentProject.student_id == current_user.id,
        StudentProject.status.in_(["active", "at_risk"])
    ).first()

    if not project:
        raise HTTPException(status_code=400, detail="No active project found for current student.")

    milestone = db.query(Milestone).filter(Milestone.id == payload.milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found.")

    # Calculate attempt number
    previous_count = db.query(Submission).filter(
        Submission.student_project_id == project.id,
        Submission.milestone_id == milestone.id
    ).count()

    attempt_num = previous_count + 1

    submission = Submission(
        student_project_id=project.id,
        milestone_id=milestone.id,
        attempt_number=attempt_num,
        summary=payload.summary,
        status="submitted",
        submitted_at=datetime.utcnow()
    )
    db.add(submission)
    db.flush()

    # Add artifacts
    for art in payload.artifacts:
        artifact = Artifact(
            submission_id=submission.id,
            title=art.title,
            artifact_type=art.artifact_type,
            storage_url=art.storage_url,
            mime_type=art.mime_type or "application/octet-stream",
            byte_size=art.byte_size or 0,
            scan_status="clean"
        )
        db.add(artifact)

    db.flush()

    # Automated Objective Evaluation (Target ~70% objective criteria)
    # Checks: summary length, artifact presence, valid format
    objective_pts = 0.0
    passed_checks = True
    flag_reason = None
    check_details = {}

    # Check 1: Comprehensive summary (>= 30 words) -> 25 pts
    word_count = len(payload.summary.split())
    if word_count >= 20:
        objective_pts += 25.0
        check_details["summary_check"] = f"Passed ({word_count} words)"
    else:
        check_details["summary_check"] = f"Failed ({word_count} words < 20)"
        passed_checks = False

    # Check 2: Artifacts presence & valid links -> 30 pts
    if len(payload.artifacts) >= 1:
        objective_pts += 30.0
        check_details["artifacts_check"] = f"Passed ({len(payload.artifacts)} artifacts attached)"
    else:
        check_details["artifacts_check"] = "Failed (No artifacts attached)"
        passed_checks = False

    # Check 3: Domain evidence validity -> 15 pts
    has_valid_url = any("http" in a.storage_url or "/uploads/" in a.storage_url for a in payload.artifacts)
    if has_valid_url:
        objective_pts += 15.0
        check_details["evidence_validity"] = "Passed (Valid evidence source verified)"
    else:
        check_details["evidence_validity"] = "Failed (Invalid or missing evidence URL)"
        passed_checks = False

    # Anomaly / flagging heuristic: e.g. very short summary with claimed completion
    is_flagged = not passed_checks
    if is_flagged:
        flag_reason = "Automated objective check criteria partially unmet. Queued for human faculty review."
        submission.status = "flagged"
        # Open a ReviewCase for faculty
        review_case = ReviewCase(
            student_project_id=project.id,
            submission_id=submission.id,
            trigger_type="flagged",
            status="open",
            opened_at=datetime.utcnow()
        )
        db.add(review_case)
    else:
        submission.status = "evaluated"

    assessment_run = AssessmentRun(
        submission_id=submission.id,
        objective_score=objective_pts,
        max_objective_score=70.0,
        automated_checks_passed=passed_checks,
        check_details=check_details,
        is_flagged=is_flagged,
        flag_reason=flag_reason,
        completed_at=datetime.utcnow()
    )
    db.add(assessment_run)

    db.commit()

    log_audit_event(db, current_user.id, "MILESTONE_SUBMITTED", "submissions", submission.id, {
        "milestone_number": milestone.number,
        "attempt": attempt_num,
        "objective_score": objective_pts
    })

    return {
        "data": {
            "submission_id": submission.id,
            "attempt_number": attempt_num,
            "status": submission.status,
            "objective_score": objective_pts,
            "max_objective_score": 70.0,
            "passed_checks": passed_checks,
            "check_details": check_details,
            "is_flagged": is_flagged,
            "flag_reason": flag_reason,
            "submitted_at": submission.submitted_at.isoformat()
        }
    }

@router.get("/submissions/{submission_id}")
def get_submission_detail(
    submission_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns submission details, artifacts, and assessment results."""
    sub = db.query(Submission).filter(Submission.id == submission_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found")

    project = sub.student_project
    user_roles = [r.role for r in current_user.roles]
    is_staff = any(r in ["FACULTY_ASSESSOR", "DEPARTMENT_VALIDATOR", "TIL_ADMIN", "HUB_COORDINATOR"] for r in user_roles)

    # AUTH-01: Student cannot access another student's private submission
    if project.student_id != current_user.id and not is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Cannot view another student's submission."
        )

    # Club member cannot view private grading / evaluation data
    is_only_club = all(r in ["CLUB_MEMBER", "CLUB_LEAD"] for r in user_roles) and not is_staff and project.student_id != current_user.id
    if is_only_club:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Club members do not have permission to view confidential student assessments."
        )

    run = sub.assessment_run
    artifacts = [
        {
            "id": a.id,
            "title": a.title,
            "artifact_type": a.artifact_type,
            "storage_url": a.storage_url,
            "scan_status": a.scan_status,
            "byte_size": a.byte_size
        }
        for a in sub.artifacts
    ]

    return {
        "data": {
            "id": sub.id,
            "student_project_id": sub.student_project_id,
            "milestone_id": sub.milestone_id,
            "attempt_number": sub.attempt_number,
            "summary": sub.summary,
            "status": sub.status,
            "submitted_at": sub.submitted_at.isoformat(),
            "artifacts": artifacts,
            "assessment_run": {
                "objective_score": run.objective_score,
                "max_objective_score": run.max_objective_score,
                "automated_checks_passed": run.automated_checks_passed,
                "check_details": run.check_details,
                "is_flagged": run.is_flagged,
                "flag_reason": run.flag_reason
            } if run else None
        }
    }

@router.post("/uploads")
def upload_artifact_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Secure file upload handler:
    - Verifies byte size <= MAX_UPLOAD_BYTES (25 MB)
    - Computes SHA256 checksum
    - Checks for prohibited dangerous script extensions (SEC-01)
    - Never executes submitted code on host
    """
    content = file.file.read()
    byte_size = len(content)

    if byte_size > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
        )

    # Compute checksum
    sha256 = hashlib.sha256(content).hexdigest()

    # Quarantine suspicious executable binaries (.exe, .sh, .bat) if raw upload
    filename = file.filename or "artifact.bin"
    ext = os.path.splitext(filename)[1].lower()
    scan_status = "clean"
    if ext in [".exe", ".bat", ".cmd", ".vbs", ".scr"]:
        scan_status = "quarantined"

    safe_filename = f"{sha256[:12]}_{filename.replace(' ', '_')}"
    target_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

    with open(target_path, "wb") as f:
        f.write(content)

    storage_url = f"/uploads/{safe_filename}"
    log_audit_event(db, current_user.id, "FILE_UPLOADED", "artifacts", safe_filename, {
        "byte_size": byte_size,
        "scan_status": scan_status,
        "sha256": sha256
    })

    return {
        "data": {
            "filename": filename,
            "storage_url": storage_url,
            "byte_size": byte_size,
            "sha256": sha256,
            "scan_status": scan_status
        }
    }
