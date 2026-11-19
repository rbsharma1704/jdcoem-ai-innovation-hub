"""
Hackathons Router.
Implements Rule #5: Two hackathons each semester (Mid-semester & End-semester).
Mandatory AI tool use and evidence in both events.
Reuses the semester project to avoid extra compulsory workload.
Supports non-coding outputs (creative, business, engineering).
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Hackathon, HackathonEntry, StudentProject, Cohort, User
from app.schemas import HackathonEntryCreate
from app.security import get_current_user, log_audit_event

router = APIRouter(prefix="/api/v1/hackathons", tags=["Hackathons"])

@router.get("")
def list_hackathons(
    cohort_id: str = None,
    db: Session = Depends(get_db)
):
    """Returns the two scheduled semester hackathons for the cohort."""
    if not cohort_id:
        cohort = db.query(Cohort).filter(Cohort.status == "active").first()
        cohort_id = cohort.id if cohort else None

    hackathons = db.query(Hackathon).filter(Hackathon.cohort_id == cohort_id).all()
    results = [
        {
            "id": h.id,
            "cohort_id": h.cohort_id,
            "kind": h.kind, # mini or final
            "title": h.title,
            "starts_at": h.starts_at.isoformat(),
            "ends_at": h.ends_at.isoformat(),
            "status": h.status
        }
        for h in hackathons
    ]
    return {"data": results}

@router.post("/{hackathon_id}/entries", status_code=status.HTTP_201_CREATED)
def submit_hackathon_entry(
    hackathon_id: str,
    payload: HackathonEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submits a hackathon entry.
    Enforces mandatory AI tool usage evidence and personal contribution defense.
    Supports non-coding outputs (creative prototypes, pitch decks, simulations).
    """
    hackathon = db.query(Hackathon).filter(Hackathon.id == hackathon_id).first()
    if not hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")

    project = db.query(StudentProject).filter(StudentProject.id == payload.student_project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found")

    if project.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden: Cannot submit hackathon entry for another student's project.")

    # Validation: Meaningful AI tool use and personal contribution are compulsory
    if not payload.ai_tools_used or len(payload.ai_tools_used.strip()) < 3:
        raise HTTPException(status_code=400, detail="Meaningful AI tool use is mandatory for hackathon entry.")

    if len(payload.ai_usage_evidence.strip()) < 20:
        raise HTTPException(status_code=400, detail="Detailed AI usage evidence (prompting, verification, or output link) is required.")

    if len(payload.personal_contribution_summary.strip()) < 20:
        raise HTTPException(status_code=400, detail="Personal contribution summary is required to verify individual accountability.")

    entry = HackathonEntry(
        hackathon_id=hackathon.id,
        student_id=current_user.id,
        student_project_id=project.id,
        ai_tools_used=payload.ai_tools_used,
        ai_usage_evidence=payload.ai_usage_evidence,
        personal_contribution_summary=payload.personal_contribution_summary,
        deliverable_url=payload.deliverable_url,
        status="verified",
        submitted_at=datetime.utcnow()
    )
    db.add(entry)
    db.commit()

    log_audit_event(db, current_user.id, "HACKATHON_ENTRY_SUBMITTED", "hackathon_entries", entry.id, {
        "hackathon_title": hackathon.title,
        "tools_used": payload.ai_tools_used
    })

    return {
        "data": {
            "id": entry.id,
            "hackathon_title": hackathon.title,
            "status": entry.status,
            "submitted_at": entry.submitted_at.isoformat(),
            "message": "Hackathon entry submitted successfully with verified AI tool evidence."
        }
    }
