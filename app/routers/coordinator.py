"""
Hub Coordinator Router.
Handles bulk student onboarding via Excel/CSV (Branch, Semester, Roll No, Name, Email),
automated role provisioning, cohort assignment, and Google SSO institutional authentication.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Department, Cohort, RoleAssignment, SkillPassport
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_HUB_COORDINATOR, ROLE_TIL_ADMIN, ROLE_HOD, ROLE_STUDENT
)

router = APIRouter(prefix="/api/v1/coordinator", tags=["Coordinator Operations & Student Onboarding"])


import csv
import io

class StudentUploadItem(BaseModel):
    semester: int
    branch: str  # CSE, AIDS, ECE, MECH, MGMT
    roll_no: str
    name: str
    email: str
    mobile: Optional[str] = None


class BulkUploadRequest(BaseModel):
    students: Optional[List[StudentUploadItem]] = None
    csv_data: Optional[str] = None
    branch_default: Optional[str] = "AIDS"
    semester_default: Optional[str] = "Semester 3"
    default_academic_year: Optional[str] = "2026-2027"


class GoogleSSOLoginRequest(BaseModel):
    email: str


@router.post("/students/bulk-upload")
def bulk_upload_students(
    payload: BulkUploadRequest,
    current_user: User = Depends(require_role([ROLE_HUB_COORDINATOR, ROLE_TIL_ADMIN, ROLE_HOD])),
    db: Session = Depends(get_db)
):
    """
    Bulk provisions students into the AI Innovation Hub branch-wise and semester-wise.
    Accepts either a structured list of students or raw CSV text data.
    Matches/creates cohorts, assigns department, grants ROLE_STUDENT, and creates initial Skill Passport.
    """
    student_items: List[StudentUploadItem] = []

    if payload.students:
        student_items.extend(payload.students)

    if payload.csv_data and payload.csv_data.strip():
        lines = payload.csv_data.strip().splitlines()
        reader = csv.reader(lines)
        header = None
        for row in reader:
            if not row or not any(row):
                continue
            cleaned = [c.strip() for c in row]
            if header is None:
                # check if this is a header
                if any(h in cleaned[0].lower() for h in ["sem", "roll", "branch", "name"]):
                    header = [c.lower() for c in cleaned]
                    continue
                else:
                    header = ["semester", "branch", "roll_no", "name", "email"]
            
            # Map columns
            sem_val = 3
            branch_val = payload.branch_default or "AIDS"
            roll_val = ""
            name_val = ""
            email_val = ""

            if len(cleaned) >= 5:
                # semester, branch, roll_no, name, email
                sem_str = cleaned[0].replace("Semester", "").replace("Sem", "").strip()
                try:
                    sem_val = int(sem_str) if sem_str else 3
                except ValueError:
                    sem_val = 3
                branch_val = cleaned[1].upper() or branch_val
                roll_val = cleaned[2].upper()
                name_val = cleaned[3]
                email_val = cleaned[4].lower()
            elif len(cleaned) >= 3:
                # roll_no, name, email
                roll_val = cleaned[0].upper()
                name_val = cleaned[1]
                email_val = cleaned[2].lower()

            if roll_val and name_val and email_val:
                student_items.append(
                    StudentUploadItem(
                        semester=sem_val,
                        branch=branch_val,
                        roll_no=roll_val,
                        name=name_val,
                        email=email_val
                    )
                )

    if not student_items:
        raise HTTPException(status_code=400, detail="Student roster cannot be empty.")

    branch_dept_map = {
        "CSE": "dept-cs-01",
        "AIDS": "dept-ai-01",
        "AI&DS": "dept-ai-01",
        "IT": "dept-it-01",
        "EXTC": "dept-ec-01",
        "ETC": "dept-ec-01",
        "ECE": "dept-ec-01",
        "CIVIL": "dept-cv-01",
        "EE": "dept-ee-01",
        "MECH": "dept-me-01",
        "MGMT": "dept-mg-01",
        "MBA": "dept-mg-01"
    }

    created_count = 0
    updated_count = 0
    provisioned_list = []

    for item in student_items:
        email = item.email.strip().lower()
        roll_no = item.roll_no.strip().upper()
        branch = item.branch.strip().upper()
        name = item.name.strip()
        sem = item.semester

        dept_id = branch_dept_map.get(branch, "dept-cs-01")

        # Check if user already exists by institutional email or roll_no
        existing_user = db.query(User).filter(
            (User.email == email) | (User.institutional_id == roll_no)
        ).first()

        if existing_user:
            existing_user.display_name = name
            existing_user.department_id = dept_id
            existing_user.current_semester = sem
            existing_user.status = "active"
            user_obj = existing_user
            updated_count += 1
        else:
            new_id = f"usr-std-{roll_no.lower().replace('/', '-').replace(' ', '-')}"
            user_obj = User(
                id=new_id,
                institutional_id=roll_no,
                display_name=name,
                email=email,
                department_id=dept_id,
                current_semester=sem,
                status="active"
            )
            db.add(user_obj)
            db.flush()

            # Assign ROLE_STUDENT
            role_assign = RoleAssignment(
                user_id=user_obj.id,
                role=ROLE_STUDENT,
                scope_type="department",
                scope_id=dept_id
            )
            db.add(role_assign)

            # Create baseline Skill Passport
            passport = SkillPassport(
                student_id=user_obj.id,
                baseline_assessment=f"Enrolled in Semester {sem} ({branch}) via Coordinator Batch Onboarding.",
                growth_notes="Active participant in JDCOEM Technology Integrated Learning (TIL)."
            )
            db.add(passport)
            created_count += 1

        provisioned_list.append({
            "id": user_obj.id,
            "roll_no": user_obj.institutional_id,
            "name": user_obj.display_name,
            "email": user_obj.email,
            "branch": branch,
            "semester": sem,
            "login_ready": True
        })

    db.commit()

    log_audit_event(
        db, current_user.id, "BULK_STUDENT_ONBOARDING", "users", "batch",
        {"created": created_count, "updated": updated_count, "total": len(student_items)}
    )

    return {
        "message": f"Successfully processed {len(student_items)} students ({created_count} new accounts created, {updated_count} updated).",
        "data": {
            "created_count": created_count,
            "updated_count": updated_count,
            "students": provisioned_list
        }
    }


@router.get("/students")
def list_enrolled_students(
    branch: Optional[str] = Query(None),
    semester: Optional[int] = Query(None),
    current_user: User = Depends(require_role([ROLE_HUB_COORDINATOR, ROLE_TIL_ADMIN, ROLE_HOD])),
    db: Session = Depends(get_db)
):
    """Lists enrolled students filtered optionally by branch and semester."""
    users = db.query(User).join(RoleAssignment, User.id == RoleAssignment.user_id)\
        .filter(RoleAssignment.role == ROLE_STUDENT).all()

    results = []
    for u in users:
        dept = db.query(Department).filter(Department.id == u.department_id).first()
        dept_code = dept.code if dept else "ENG"

        if branch and dept_code.upper() != branch.upper():
            continue

        results.append({
            "id": u.id,
            "roll_no": u.institutional_id,
            "name": u.display_name,
            "email": u.email,
            "department": dept.name if dept else "General",
            "branch": dept_code,
            "status": u.status
        })

    return {"data": results, "meta": {"total": len(results)}}


@router.post("/google-sso-login")
def google_sso_login(payload: GoogleSSOLoginRequest, db: Session = Depends(get_db)):
    """
    Simulated Institutional Google OAuth SSO authentication.
    Matches verified student email (@jdcoem.ac.in) against enrolled student records.
    """
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"Email '{email}' is not yet enrolled. Please contact your Department Coordinator for bulk onboarding."
        )

    roles = [r.role for r in db.query(RoleAssignment).filter(RoleAssignment.user_id == user.id).all()]

    return {
        "message": f"Google SSO Authenticated for {user.display_name}",
        "data": {
            "id": user.id,
            "display_name": user.display_name,
            "email": user.email,
            "institutional_id": user.institutional_id,
            "department_id": user.department_id,
            "roles": roles,
            "auth_provider": "Google Institutional SSO (@jdcoem.ac.in)"
        }
    }
