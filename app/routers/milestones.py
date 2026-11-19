"""
Milestones Router.
Cohort milestone calendar and student milestone tracking.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Milestone, StudentProject, Submission, Cohort, User
from app.security import get_current_user

router = APIRouter(prefix="/api/v1/milestones", tags=["Milestones"])

@router.get("")
def list_cohort_milestones(
    cohort_id: str = None,
    db: Session = Depends(get_db)
):
    """Returns the four semester milestones for the cohort."""
    if not cohort_id:
        cohort = db.query(Cohort).filter(Cohort.status == "active").first()
        cohort_id = cohort.id if cohort else None

    milestones = db.query(Milestone).filter(Milestone.cohort_id == cohort_id).order_by(Milestone.number).all()
    results = [
        {
            "id": m.id,
            "number": m.number,
            "title": m.title,
            "due_at": m.due_at.isoformat(),
            "requirements_summary": m.requirements_summary,
            "rubric_version": m.rubric_version
        }
        for m in milestones
    ]
    return {"data": results}

@router.get("/project/{project_id}")
def get_project_milestone_progress(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns milestone status, deadlines, and submissions for a student project."""
    project = db.query(StudentProject).filter(StudentProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # AUTH-01: Check ownership or faculty/admin access
    user_roles = [r.role for r in current_user.roles]
    is_staff = any(r in ["FACULTY_ASSESSOR", "DEPARTMENT_VALIDATOR", "TIL_ADMIN", "HUB_COORDINATOR"] for r in user_roles)
    if project.student_id != current_user.id and not is_staff:
        raise HTTPException(status_code=403, detail="Forbidden: Cannot view another student's project milestones.")

    milestones = db.query(Milestone).filter(Milestone.cohort_id == project.cohort_id).order_by(Milestone.number).all()
    results = []
    completed_count = 0

    for m in milestones:
        sub = db.query(Submission).filter(
            Submission.student_project_id == project.id,
            Submission.milestone_id == m.id
        ).order_by(Submission.attempt_number.desc()).first()

        is_completed = sub is not None
        if is_completed:
            completed_count += 1

        results.append({
            "milestone_id": m.id,
            "number": m.number,
            "title": m.title,
            "due_at": m.due_at.isoformat(),
            "requirements_summary": m.requirements_summary,
            "is_submitted": is_completed,
            "latest_submission": {
                "id": sub.id,
                "attempt_number": sub.attempt_number,
                "status": sub.status,
                "submitted_at": sub.submitted_at.isoformat()
            } if sub else None
        })

    return {
        "data": {
            "project_id": project.id,
            "completed_milestones": completed_count,
            "total_milestones": len(milestones),
            "progress_percent": round((completed_count / len(milestones)) * 100, 1) if milestones else 0,
            "milestones": results
        }
    }
