"""
Authentication and Identity Router.
Provides current user profile, effective roles, and demo role switching.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Cohort
from app.security import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Identity & Profile"])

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

    return {
        "data": {
            "id": current_user.id,
            "institutional_id": current_user.institutional_id,
            "display_name": current_user.display_name,
            "email": current_user.email,
            "department_id": current_user.department_id,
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
        user_list.append({
            "id": u.id,
            "institutional_id": u.institutional_id,
            "display_name": u.display_name,
            "email": u.email,
            "department": u.department_id,
            "roles": roles
        })
    return {"data": user_list}
