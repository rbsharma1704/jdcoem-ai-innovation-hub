"""
Faculty Review Queue, Competency Sign-Off & Appeals Router.
Implements:
- Flagged case review and 5–10% random audit sampling
- Authorized human faculty sign-off for verified competency (AI cannot auto-certify)
- 14-calendar-day resubmission window for 'needs_improvement'
- Student appeals workflow
"""
import random
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import (
    ReviewCase, Submission, StudentProject, CompetencyDecision,
    ResubmissionWindow, Appeal, User, Cohort
)
from app.schemas import CompetencyDecisionCreate, AppealCreate, AppealResolve
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_TIL_ADMIN,
    ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD
)

router = APIRouter(prefix="/api/v1", tags=["Faculty Review & Competencies"])

@router.get("/reviews")
def list_review_queue(
    current_user: User = Depends(require_role([
        ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_TIL_ADMIN
    ])),
    db: Session = Depends(get_db)
):
    """
    Returns active review queue for faculty assessors.
    AUTH-02: Strictly forbidden for Club Members and regular students.
    """
    cases = db.query(ReviewCase).filter(ReviewCase.status.in_(["open", "in_review"])).all()
    results = []
    for c in cases:
        project = db.query(StudentProject).filter(StudentProject.id == c.student_project_id).first()
        sub = db.query(Submission).filter(Submission.id == c.submission_id).first()
        student = project.student if project else None

        results.append({
            "case_id": c.id,
            "trigger_type": c.trigger_type,
            "status": c.status,
            "opened_at": c.opened_at.isoformat(),
            "student_project": {
                "id": project.id,
                "title": project.title,
                "student_name": student.display_name if student else "Unknown",
                "institutional_id": student.institutional_id if student else "Unknown"
            } if project else None,
            "submission": {
                "id": sub.id,
                "milestone_id": sub.milestone_id,
                "attempt_number": sub.attempt_number,
                "summary": sub.summary,
                "objective_score": sub.assessment_run.objective_score if sub.assessment_run else None,
                "flag_reason": sub.assessment_run.flag_reason if sub.assessment_run else None
            } if sub else None
        })
    return {"data": results, "meta": {"total": len(results)}}

@router.post("/competency-decisions", status_code=status.HTTP_201_CREATED)
def record_competency_decision(
    project_id: str,
    payload: CompetencyDecisionCreate,
    current_user: User = Depends(require_role([ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Authorized faculty records final competency decision.
    Valid choices: 'competent', 'needs_improvement', 'faculty_review_required'.
    If 'needs_improvement', automatically opens a 14-calendar-day resubmission window.
    """
    project = db.query(StudentProject).filter(StudentProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found")

    decision = CompetencyDecision(
        student_project_id=project.id,
        student_id=project.student_id,
        competency_statement=payload.competency_statement,
        decision=payload.decision,
        decided_by=current_user.id,
        rubric_version=payload.rubric_version,
        evidence_snapshot=payload.evidence_snapshot,
        decided_at=datetime.utcnow()
    )
    db.add(decision)
    db.flush()

    resubmission_info = None
    if payload.decision == "needs_improvement":
        # ASMT-04: Open one 14-calendar-day improvement window
        latest_sub = db.query(Submission).filter(
            Submission.student_project_id == project.id
        ).order_by(Submission.submitted_at.desc()).first()

        now = datetime.utcnow()
        closes_at = now + timedelta(days=settings.RESUBMISSION_WINDOW_DAYS)
        window = ResubmissionWindow(
            student_project_id=project.id,
            submission_id=latest_sub.id if latest_sub else "initial-window",
            opened_at=now,
            closes_at=closes_at,
            status="active"
        )
        db.add(window)
        resubmission_info = {
            "window_id": window.id,
            "days_allowed": settings.RESUBMISSION_WINDOW_DAYS,
            "closes_at": closes_at.isoformat()
        }

    # Resolve any associated open review cases for this project
    db.query(ReviewCase).filter(
        ReviewCase.student_project_id == project.id,
        ReviewCase.status == "open"
    ).update({"status": "resolved", "resolved_at": datetime.utcnow()})

    db.commit()

    log_audit_event(db, current_user.id, "COMPETENCY_DECISION_RECORDED", "competency_decisions", decision.id, {
        "decision": payload.decision,
        "student_id": project.student_id,
        "resubmission_window_days": settings.RESUBMISSION_WINDOW_DAYS if payload.decision == "needs_improvement" else None
    })

    return {
        "data": {
            "id": decision.id,
            "decision": decision.decision,
            "competency_statement": decision.competency_statement,
            "decided_by": current_user.display_name,
            "decided_at": decision.decided_at.isoformat(),
            "resubmission_window": resubmission_info
        }
    }

@router.post("/reviews/sample-audit")
def trigger_audit_sampling(
    cohort_id: str,
    sample_percent: Optional[int] = None,
    current_user: User = Depends(require_role([ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    ASMT-05: Samples 5–10% of otherwise satisfactory submissions for faculty audit verification.
    """
    pct = sample_percent or settings.AUDIT_SAMPLING_PERCENT
    eligible_projects = db.query(StudentProject).filter(
        StudentProject.cohort_id == cohort_id,
        StudentProject.status == "active"
    ).all()

    if not eligible_projects:
        return {"data": {"sampled_count": 0, "message": "No eligible projects for cohort."}}

    sample_size = max(1, int(len(eligible_projects) * (pct / 100.0)))
    sampled = random.sample(eligible_projects, min(sample_size, len(eligible_projects)))

    created_cases = []
    for p in sampled:
        latest_sub = db.query(Submission).filter(
            Submission.student_project_id == p.id
        ).order_by(Submission.submitted_at.desc()).first()
        
        if latest_sub:
            case = ReviewCase(
                student_project_id=p.id,
                submission_id=latest_sub.id,
                trigger_type="audit_sample",
                status="open",
                opened_at=datetime.utcnow()
            )
            db.add(case)
            created_cases.append(case)

    db.commit()

    log_audit_event(db, current_user.id, "AUDIT_SAMPLING_TRIGGERED", "review_cases", f"batch-{cohort_id}", {
        "sample_percent": pct,
        "sampled_count": len(created_cases),
        "total_eligible": len(eligible_projects)
    })

    return {
        "data": {
            "sampled_count": len(created_cases),
            "sample_percent": pct,
            "total_eligible": len(eligible_projects),
            "message": f"Successfully queued {len(created_cases)} audit sample reviews."
        }
    }

@router.post("/appeals", status_code=status.HTTP_201_CREATED)
def submit_appeal(
    payload: AppealCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Student submits an appeal on a competency decision."""
    decision = db.query(CompetencyDecision).filter(CompetencyDecision.id == payload.decision_id).first()
    if not decision:
        raise HTTPException(status_code=404, detail="Competency decision not found")

    if decision.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden: Cannot appeal another student's decision.")

    appeal = Appeal(
        decision_id=decision.id,
        student_id=current_user.id,
        reason=payload.reason,
        status="pending"
    )
    db.add(appeal)
    db.commit()

    log_audit_event(db, current_user.id, "APPEAL_SUBMITTED", "appeals", appeal.id)
    return {"data": {"id": appeal.id, "status": appeal.status, "message": "Appeal submitted for faculty review."}}

@router.post("/appeals/{appeal_id}/resolve")
def resolve_appeal(
    appeal_id: str,
    payload: AppealResolve,
    current_user: User = Depends(require_role([ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """Faculty or Academic Authority resolves a student appeal."""
    appeal = db.query(Appeal).filter(Appeal.id == appeal_id).first()
    if not appeal:
        raise HTTPException(status_code=404, detail="Appeal not found")

    appeal.status = payload.status
    appeal.resolution = payload.resolution
    appeal.reviewer_id = current_user.id
    appeal.resolved_at = datetime.utcnow()
    db.commit()

    log_audit_event(db, current_user.id, "APPEAL_RESOLVED", "appeals", appeal.id, {"status": payload.status})
    return {"data": {"id": appeal.id, "status": appeal.status, "message": f"Appeal {payload.status}."}}
