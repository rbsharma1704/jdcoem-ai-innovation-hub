"""
AI Foundation & Primary Track Selection Router.
Implements Rule #2: Common self-paced AI foundation completed at semester start
before selecting primary track.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import FoundationAttempt, StudentTrackSelection, Cohort, Track, User
from app.schemas import FoundationSubmit, TrackSelect
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_STUDENT, ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN
)

router = APIRouter(prefix="/api/v1", tags=["Foundation & Primary Track"])

@router.get("/foundation/status")
def get_foundation_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns foundation completion status and current primary track for the student."""
    cohort = db.query(Cohort).filter(Cohort.status == "active").first()
    if not cohort:
        return {"data": {"has_completed_foundation": False, "primary_track": None}}

    attempt = db.query(FoundationAttempt).filter(
        FoundationAttempt.student_id == current_user.id,
        FoundationAttempt.cohort_id == cohort.id
    ).first()

    track_sel = db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id,
        StudentTrackSelection.cohort_id == cohort.id,
        StudentTrackSelection.status == "active"
    ).first()

    track_info = None
    if track_sel:
        t = db.query(Track).filter(Track.id == track_sel.track_id).first()
        if t:
            track_info = {"id": t.id, "name": t.name, "code": t.code}

    return {
        "data": {
            "has_completed_foundation": bool(attempt and attempt.status in ["submitted", "verified"]),
            "foundation_status": attempt.status if attempt else "not_started",
            "foundation_submitted_at": attempt.verified_at.isoformat() if attempt and attempt.verified_at else None,
            "primary_track": track_info
        }
    }

@router.post("/foundation/submit")
def submit_foundation_evidence(
    payload: FoundationSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submits practical evidence for common self-paced AI foundation."""
    cohort = db.query(Cohort).filter(Cohort.id == payload.cohort_id).first()
    if not cohort:
        raise HTTPException(status_code=404, detail="Cohort not found")

    existing = db.query(FoundationAttempt).filter(
        FoundationAttempt.student_id == current_user.id,
        FoundationAttempt.cohort_id == payload.cohort_id
    ).first()

    if existing:
        existing.evidence_summary = payload.evidence_summary
        existing.evidence_url = payload.evidence_url
        existing.status = "verified" # Auto-verified for baseline in pilot
        existing.verified_at = datetime.utcnow()
        db.commit()
        return {"data": {"id": existing.id, "status": existing.status, "message": "Foundation evidence updated."}}

    attempt = FoundationAttempt(
        student_id=current_user.id,
        cohort_id=payload.cohort_id,
        evidence_summary=payload.evidence_summary,
        evidence_url=payload.evidence_url,
        status="verified",
        verified_at=datetime.utcnow()
    )
    db.add(attempt)
    db.commit()

    log_audit_event(db, current_user.id, "FOUNDATION_SUBMITTED", "foundation_attempts", attempt.id)
    return {"data": {"id": attempt.id, "status": attempt.status, "message": "Foundation completed successfully."}}

@router.post("/tracks/select-primary")
def select_primary_track(
    payload: TrackSelect,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Selects primary track for active semester. Requires foundation completion."""
    # Check foundation
    foundation = db.query(FoundationAttempt).filter(
        FoundationAttempt.student_id == current_user.id,
        FoundationAttempt.cohort_id == payload.cohort_id
    ).first()

    if not foundation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Foundation First rule: You must complete the common AI Foundation before selecting a primary track."
        )

    track = db.query(Track).filter(Track.id == payload.track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    # Mark any prior active selection as superseded (preserving historical achievements)
    db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id,
        StudentTrackSelection.cohort_id == payload.cohort_id,
        StudentTrackSelection.status == "active"
    ).update({"status": "superseded"})

    selection = StudentTrackSelection(
        student_id=current_user.id,
        cohort_id=payload.cohort_id,
        track_id=payload.track_id,
        status="active"
    )
    db.add(selection)
    db.commit()

    log_audit_event(db, current_user.id, "PRIMARY_TRACK_SELECTED", "student_track_selections", selection.id, {"track": track.name})
    return {
        "data": {
            "id": selection.id,
            "track_id": track.id,
            "track_name": track.name,
            "message": f"Successfully enrolled in {track.name} as primary track."
        }
    }
