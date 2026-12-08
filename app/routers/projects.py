"""
Central Project Bank Router.
Handles project kit discovery, drafting, departmental validation, and publishing workflow.
Draft -> Departmental Validation -> Published -> Archived.
"""
import json
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ProjectKit, User, Track, Specialization
from app.schemas import ProjectKitCreate, ProjectKitValidate, ProjectKitOut
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_PROJECT_EDITOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_TIL_ADMIN,
    ROLE_FACULTY_ASSESSOR, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD
)

router = APIRouter(prefix="/api/v1/projects", tags=["Project Bank"])

def _parse_scope(raw: Optional[str]) -> list:
    if not raw:
        return ["ALL"]
    try:
        val = json.loads(raw)
        return val if isinstance(val, list) else ["ALL"]
    except Exception:
        return ["ALL"]


@router.get("")
def list_projects(
    domain: Optional[str] = Query(None, description="Filter by domain: Software, Data, Automation, Engineering, Business, Creative"),
    difficulty: Optional[int] = Query(None, description="Filter by difficulty level: 1 to 5"),
    track_id: Optional[str] = Query(None, description="Filter by track ID"),
    specialization_id: Optional[str] = Query(None, description="Filter by specialization ID"),
    branch: Optional[str] = Query(None, description="Filter by branch code e.g. EXTC, CIVIL, EE, MECH"),
    search: Optional[str] = Query(None, description="Search keyword in title, problem, or beneficiary"),
    status_filter: Optional[str] = Query("published", alias="status", description="Status: published, pending_validation, draft"),
    db: Session = Depends(get_db)
):
    """Returns projects from the Central Project Bank with track, specialization, and branch filtering."""
    query = db.query(ProjectKit)
    
    if status_filter:
        query = query.filter(ProjectKit.status == status_filter)
    if domain:
        query = query.filter(ProjectKit.domain.ilike(f"%{domain}%"))
    if difficulty:
        query = query.filter(ProjectKit.difficulty_level == difficulty)
    if track_id:
        query = query.filter(ProjectKit.track_id == track_id)
    if specialization_id:
        query = query.filter(ProjectKit.specialization_id == specialization_id)
    if search:
        query = query.filter(
            (ProjectKit.title.ilike(f"%{search}%")) |
            (ProjectKit.problem_statement.ilike(f"%{search}%")) |
            (ProjectKit.beneficiary.ilike(f"%{search}%"))
        )

    kits = query.all()
    if branch:
        b_norm = branch.strip().upper()
        if b_norm in ("ETC", "ECE"):
            b_norm = "EXTC"
        kits = [
            k for k in kits
            if b_norm in [s.upper() for s in _parse_scope(getattr(k, "branch_scope", None))]
            or "ALL" in [s.upper() for s in _parse_scope(getattr(k, "branch_scope", None))]
        ]

    specs_map = {s.id: s.name for s in db.query(Specialization).all()}
    tracks_map = {t.id: t.name for t in db.query(Track).all()}

    results = [
        {
            "id": k.id,
            "track_id": k.track_id,
            "track_name": tracks_map.get(k.track_id, "General"),
            "specialization_id": getattr(k, "specialization_id", None),
            "specialization_name": specs_map.get(getattr(k, "specialization_id", None)),
            "branch_scope": _parse_scope(getattr(k, "branch_scope", None)),
            "title": k.title,
            "domain": k.domain,
            "beneficiary": k.beneficiary,
            "problem_statement": k.problem_statement,
            "success_metric": k.success_metric,
            "difficulty_level": k.difficulty_level,
            "estimated_hours": k.estimated_hours,
            "source_url": k.source_url,
            "license": k.license,
            "recommended_tools": k.recommended_tools,
            "track_modules": getattr(k, "track_modules", "") or "",
            "track_tools": getattr(k, "track_tools", "") or "",
            "rubric_version": k.rubric_version,
            "status": k.status,
            "approved_by": k.approved_by,
            "approved_at": k.approved_at.isoformat() if k.approved_at else None
        }
        for k in kits
    ]
    return {"data": results, "meta": {"total": len(results)}}

@router.get("/{project_id}")
def get_project_detail(project_id: str, db: Session = Depends(get_db)):
    """Returns comprehensive project kit details including rubric, milestones, and rights."""
    kit = db.query(ProjectKit).filter(ProjectKit.id == project_id).first()
    if not kit:
        raise HTTPException(status_code=404, detail="Project kit not found")

    return {
        "data": {
            "id": kit.id,
            "track_id": kit.track_id,
            "title": kit.title,
            "domain": kit.domain,
            "beneficiary": kit.beneficiary,
            "problem_statement": kit.problem_statement,
            "success_metric": kit.success_metric,
            "difficulty_level": kit.difficulty_level,
            "estimated_hours": kit.estimated_hours,
            "source_url": kit.source_url,
            "license": kit.license,
            "recommended_tools": kit.recommended_tools,
            "rubric_version": kit.rubric_version,
            "status": kit.status,
            "created_by": kit.created_by,
            "approved_by": kit.approved_by,
            "approved_at": kit.approved_at.isoformat() if kit.approved_at else None,
            "validation_comments": kit.validation_comments
        }
    }

@router.post("", status_code=status.HTTP_201_CREATED)
def draft_project_kit(
    payload: ProjectKitCreate,
    current_user: User = Depends(require_role([
        ROLE_PROJECT_EDITOR, ROLE_FACULTY_ASSESSOR, ROLE_DEPARTMENT_VALIDATOR,
        ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_TIL_ADMIN
    ])),
    db: Session = Depends(get_db)
):
    """
    Drafts a new project kit lead.
    Starts in 'pending_validation' status. Cannot be published without Departmental Validation.
    """
    kit = ProjectKit(
        track_id=payload.track_id,
        specialization_id=payload.specialization_id,
        branch_scope=json.dumps(payload.branch_scope or ["ALL"]),
        title=payload.title,
        domain=payload.domain,
        beneficiary=payload.beneficiary,
        problem_statement=payload.problem_statement,
        success_metric=payload.success_metric,
        difficulty_level=payload.difficulty_level,
        estimated_hours=payload.estimated_hours,
        source_url=payload.source_url,
        license=payload.license or "MIT / Academic Free",
        recommended_tools=payload.recommended_tools,
        rubric_version=1,
        status="pending_validation",
        created_by=current_user.id
    )
    db.add(kit)
    db.commit()

    log_audit_event(db, current_user.id, "PROJECT_KIT_DRAFTED", "project_kits", kit.id, {"title": kit.title})
    return {"data": {"id": kit.id, "status": kit.status, "message": "Project kit drafted and submitted for departmental validation."}}

@router.post("/{project_id}/validate")
def validate_project_kit(
    project_id: str,
    payload: ProjectKitValidate,
    current_user: User = Depends(require_role([ROLE_DEPARTMENT_VALIDATOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """Department validator validates or requests revision on a project kit."""
    kit = db.query(ProjectKit).filter(ProjectKit.id == project_id).first()
    if not kit:
        raise HTTPException(status_code=404, detail="Project kit not found")

    if payload.decision == "approved":
        kit.status = "published"
        kit.approved_by = current_user.id
        kit.approved_at = datetime.utcnow()
        kit.validation_comments = payload.validation_comments or "Validated by Department Subject Expert."
    else:
        kit.status = "draft"
        kit.validation_comments = payload.validation_comments or "Needs revision."

    db.commit()
    log_audit_event(db, current_user.id, "PROJECT_KIT_VALIDATED", "project_kits", kit.id, {"decision": payload.decision})
    return {"data": {"id": kit.id, "status": kit.status, "message": f"Project kit {payload.decision}."}}
