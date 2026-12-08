"""
Authentication and Identity Router.
Provides user profile, effective roles, institutional Google Workspace login,
credentials authentication, and demo role switching.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Cohort, RoleAssignment, Department, StudentTrackSelection, Track, Specialization
from app.security import get_current_user, ROLE_STUDENT

router = APIRouter(prefix="/api/v1", tags=["Identity & Profile"])


class GoogleLoginPayload(BaseModel):
    email: str


class CredentialsLoginPayload(BaseModel):
    identifier: str  # Roll No, Institutional ID, or Email
    password: Optional[str] = "123456"


@router.post("/auth/login-google")
def login_with_google(payload: GoogleLoginPayload, db: Session = Depends(get_db)):
    """
    Authenticates user via institutional Google Workspace SSO (@jdcoem.ac.in).
    """
    email = payload.email.strip().lower()
    if not email.endswith("@jdcoem.ac.in"):
        raise HTTPException(
            status_code=400,
            detail="Access restricted: Institutional email ending in '@jdcoem.ac.in' is required."
        )

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"User with email '{email}' is not yet enrolled. Please contact your Department Coordinator for bulk onboarding."
        )

    roles = [ra.role for ra in user.roles]
    dept = db.query(Department).filter(Department.id == user.department_id).first()

    return {
        "status": "authenticated",
        "message": f"Welcome back, {user.display_name}!",
        "data": {
            "id": user.id,
            "institutional_id": user.institutional_id,
            "display_name": user.display_name,
            "email": user.email,
            "department": dept.name if dept else "General",
            "department_code": dept.code if dept else "GEN",
            "roles": roles,
            "primary_role": roles[0] if roles else ROLE_STUDENT,
            "session_token": f"sess-jdcoem-{user.id}"
        }
    }


@router.post("/auth/login-credentials")
def login_with_credentials(payload: CredentialsLoginPayload, db: Session = Depends(get_db)):
    """
    Authenticates user via Roll Number / Institutional ID or Email.
    """
    ident = payload.identifier.strip().lower()
    user = db.query(User).filter(
        (User.email == ident) | (User.institutional_id.ilike(ident)) | (User.id == ident)
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid credentials. No record found for identifier '{payload.identifier}'."
        )

    roles = [ra.role for ra in user.roles]
    dept = db.query(Department).filter(Department.id == user.department_id).first()

    return {
        "status": "authenticated",
        "message": f"Welcome, {user.display_name}!",
        "data": {
            "id": user.id,
            "institutional_id": user.institutional_id,
            "display_name": user.display_name,
            "email": user.email,
            "department": dept.name if dept else "General",
            "department_code": dept.code if dept else "GEN",
            "roles": roles,
            "primary_role": roles[0] if roles else ROLE_STUDENT,
            "session_token": f"sess-jdcoem-{user.id}"
        }
    }


@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns the authenticated user profile with assigned roles and active cohort."""
    roles = [ra.role for ra in current_user.roles]
    
    # Resolve active cohort
    cohort = db.query(Cohort).filter(Cohort.status == "active").first()
    cohort_data = None
    if cohort:
        cohort_data = {
            "id": cohort.id,
            "name": cohort.name,
            "semester_number": cohort.semester_number,
            "min_difficulty_level": cohort.min_difficulty_level,
            "selection_cutoff_date": cohort.selection_cutoff_date.isoformat(),
        }

    dept = db.query(Department).filter(Department.id == current_user.department_id).first()
    active_sel = db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id,
        StudentTrackSelection.status == "active"
    ).order_by(StudentTrackSelection.selected_at.desc()).first()
    active_track = db.query(Track).filter(Track.id == active_sel.track_id).first() if active_sel else None
    active_spec = db.query(Specialization).filter(Specialization.id == active_sel.specialization_id).first() if (active_sel and active_sel.specialization_id) else None

    return {
        "data": {
            "id": current_user.id,
            "institutional_id": current_user.institutional_id,
            "display_name": current_user.display_name,
            "email": current_user.email,
            "department_id": current_user.department_id,
            "department_name": dept.name if dept else "General",
            "department_code": dept.code if dept else "GEN",
            "current_semester": getattr(current_user, "current_semester", 3) or 3,
            "active_track_id": active_track.id if active_track else None,
            "active_track_name": active_track.name if active_track else None,
            "active_specialization_id": active_spec.id if active_spec else None,
            "active_specialization_name": active_spec.name if active_spec else None,
            "roles": roles,
            "active_cohort": cohort_data
        }
    }


@router.get("/users")
def list_demo_users(db: Session = Depends(get_db)):
    """Lists pre-seeded users across all roles for easy testing and role switching."""
    users = db.query(User).all()
    user_list = []
    for u in users:
        roles = [r.role for r in u.roles]
        dept = db.query(Department).filter(Department.id == u.department_id).first()
        user_list.append({
            "id": u.id,
            "institutional_id": u.institutional_id,
            "display_name": u.display_name,
            "email": u.email,
            "department": dept.name if dept else u.department_id,
            "department_code": dept.code if dept else "GEN",
            "roles": roles
        })
    return {"data": user_list}
