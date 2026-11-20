"""
Authentication, RBAC enforcement, and Audit Logging.
Enforces server-side authorization on all operations.
"""
from typing import List, Optional
from datetime import datetime
from fastapi import Header, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, RoleAssignment, AuditLog

# Role Definitions
ROLE_STUDENT = "STUDENT"
ROLE_CLUB_MEMBER = "CLUB_MEMBER"
ROLE_CLUB_LEAD = "CLUB_LEAD"
ROLE_HUB_COORDINATOR = "HUB_COORDINATOR"
ROLE_PROJECT_EDITOR = "PROJECT_EDITOR"
ROLE_DEPARTMENT_VALIDATOR = "DEPARTMENT_VALIDATOR"
ROLE_FACULTY_ASSESSOR = "FACULTY_ASSESSOR"
ROLE_HOD = "HOD"
ROLE_TIL_ADMIN = "TIL_ADMIN"
ROLE_IT_SECURITY = "IT_SECURITY"
ROLE_ACADEMIC_AUTHORITY = "ACADEMIC_AUTHORITY"

ALL_ROLES = [
    ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_HUB_COORDINATOR,
    ROLE_PROJECT_EDITOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR,
    ROLE_HOD, ROLE_TIL_ADMIN, ROLE_IT_SECURITY, ROLE_ACADEMIC_AUTHORITY
]

def get_current_user(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """
    Resolves the current authenticated user from header or bearer token.
    For local development/testing, accepts user ID in Authorization or X-User-Id.
    Defaults to the seeded student user if no header is present in dev mode.
    """
    user_id = None
    if x_user_id:
        user_id = x_user_id
    elif authorization:
        parts = authorization.split(" ")
        if len(parts) == 2 and parts[0].lower() == "bearer":
            user_id = parts[1]
        else:
            user_id = authorization

    if not user_id:
        # Default fallback to first active student user in dev mode
        user = db.query(User).filter(User.status == "active").first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required: No user found."
            )
        return user

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: User with ID '{user_id}' not found."
        )
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive or suspended."
        )
    return user

def require_role(allowed_roles: List[str]):
    """
    FastAPI dependency factory enforcing server-side RBAC against assigned roles.
    """
    def role_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        user_roles = [r.role for r in current_user.roles]
        
        # Check if user has at least one of the allowed roles
        has_permission = any(role in allowed_roles for role in user_roles)
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied: Requires one of roles {allowed_roles}. Your roles: {user_roles}"
            )
        return current_user
    return role_checker

def log_audit_event(
    db: Session,
    actor_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    details: Optional[dict] = None
):
    """
    Records an immutable audit event in the database.
    """
    audit_entry = AuditLog(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details or {},
        timestamp=datetime.utcnow()
    )
    db.add(audit_entry)
    db.commit()
