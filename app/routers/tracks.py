"""
Tracks & Modules Router.
Implements the 6 centrally curated, published, versioned learning tracks.
Modules are structured from absolute beginner to industry-ready, completely
decoupled from academic semesters (browseable and actionable in any order).
Includes administrative interfaces for TIL Admin / Academic Authorities to manage
tracks and modules, and self-paced student progress tracking.
"""
import json
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Track, Module, User, StudentModuleProgress, ToolUseEvidence
from app.schemas import ModuleCreate, ModuleUpdate, ModuleProgressUpdate
from app.security import (
    get_current_user, require_role,
    ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR, ROLE_ACADEMIC_AUTHORITY, ROLE_DEPARTMENT_VALIDATOR
)

router = APIRouter(prefix="/api/v1/tracks", tags=["Learning Tracks & Modules"])


def _module_dict(m: Module) -> dict:
    """Serialize a Module ORM object including stage, prerequisites, duration, curated resources, role skills, and AI tools."""
    resource_links = []
    if hasattr(m, "resource_links") and m.resource_links:
        try:
            resource_links = json.loads(m.resource_links)
        except Exception:
            resource_links = []

    curated_courses = []
    if hasattr(m, "curated_courses") and m.curated_courses:
        try:
            curated_courses = json.loads(m.curated_courses)
        except Exception:
            curated_courses = []

    role_skills = []
    if hasattr(m, "role_skills") and m.role_skills:
        try:
            role_skills = json.loads(m.role_skills)
        except Exception:
            role_skills = []

    ai_tools = []
    if hasattr(m, "ai_tools") and m.ai_tools:
        try:
            ai_tools = json.loads(m.ai_tools)
        except Exception:
            ai_tools = []

    return {
        "id": m.id,
        "track_id": m.track_id,
        "code": m.code,
        "title": m.title,
        "description": m.description,
        "stage": getattr(m, "stage", "Beginner") or "Beginner",
        "prerequisites": getattr(m, "prerequisites", "None — Open to all semesters and skill levels") or "None — Open to all semesters and skill levels",
        "estimated_duration": getattr(m, "estimated_duration", "8-12 Hours (Self-paced)") or "8-12 Hours (Self-paced)",
        "learning_outcomes": m.learning_outcomes,
        "exercise_instructions": m.exercise_instructions,
        "evidence_requirements": m.evidence_requirements,
        "resource_links": resource_links,
        "curated_courses": curated_courses,
        "role_skills": role_skills,
        "ai_tools": ai_tools,
        "display_order": m.display_order,
        "version": m.version,
        "status": m.status
    }


def _track_dict(t: Track, modules: list = None) -> dict:
    """Serialize a Track ORM object including target roles, certifications, and modules."""
    target_roles = []
    if hasattr(t, "target_roles") and t.target_roles:
        try:
            target_roles = json.loads(t.target_roles)
        except Exception:
            target_roles = []

    certifications = []
    if hasattr(t, "certifications") and t.certifications:
        try:
            certifications = json.loads(t.certifications)
        except Exception:
            certifications = []

    res = {
        "id": t.id,
        "name": t.name,
        "code": t.code,
        "description": t.description,
        "version": t.version,
        "status": t.status,
        "target_roles": target_roles,
        "certifications": certifications,
    }
    if modules is not None:
        res["module_count"] = len(modules)
        res["modules"] = [_module_dict(m) for m in modules]
    return res


@router.get("")
def list_tracks(db: Session = Depends(get_db)):
    """Returns the six centrally curated, published learning tracks with comprehensive modules, industry roles, and certifications."""
    tracks = db.query(Track).filter(Track.status == "published").all()
    results = []
    for t in tracks:
        modules = db.query(Module).filter(
            Module.track_id == t.id,
            Module.status == "published"
        ).order_by(Module.display_order).all()

        results.append(_track_dict(t, modules))
    return {"data": results, "meta": {"total": len(results)}}


@router.get("/modules/my-progress")
def get_my_module_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns student's self-paced progress across all modules.
    Independent of semester registration.
    """
    records = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id
    ).all()

    progress_map = {
        r.module_id: {
            "status": r.status,
            "progress_percent": r.progress_percent,
            "evidence_url": r.evidence_url,
            "evidence_notes": r.evidence_notes,
            "completed_at": r.completed_at.isoformat() if r.completed_at else None
        }
        for r in records
    }
    return {"data": progress_map, "meta": {"total": len(records)}}


@router.get("/{track_id}")
def get_track_detail(track_id: str, db: Session = Depends(get_db)):
    """Returns details for a specific track and all its modules."""
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    modules = db.query(Module).filter(
        Module.track_id == track.id
    ).order_by(Module.display_order).all()

    return {
        "data": _track_dict(track, modules)
    }


@router.post("")
def create_track(
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Enforces change control rule #1: Official learning tracks are centrally fixed
    (exactly six tracks) and cannot be dynamically modified or created.
    """
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Official learning tracks are centrally fixed (exactly six tracks) and cannot be dynamically modified."
    )


# ═════════════════════════════════════════════════════════════════════════════
# ADMINISTRATIVE INTERFACE (Manage & Update Centrally Defined Tracks & Modules)
# ═════════════════════════════════════════════════════════════════════════════

@router.post("/{track_id}/modules")
def add_module_to_track(
    track_id: str,
    payload: ModuleCreate,
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR, ROLE_ACADEMIC_AUTHORITY])),
    db: Session = Depends(get_db)
):
    """
    Administrative endpoint: Adds a new module to a centrally defined track.
    Restricted to TIL Admin, Hub Coordinator, and Academic Authority.
    """
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    # Check for duplicate module code in track
    existing = db.query(Module).filter(Module.track_id == track_id, Module.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Module with code {payload.code} already exists in track.")

    new_mod = Module(
        track_id=track_id,
        code=payload.code,
        title=payload.title,
        description=payload.description,
        stage=payload.stage or "Beginner",
        prerequisites=payload.prerequisites or "None — Open to all semesters and skill levels",
        estimated_duration=payload.estimated_duration or "8-12 Hours (Self-paced)",
        learning_outcomes=payload.learning_outcomes,
        exercise_instructions=payload.exercise_instructions,
        evidence_requirements=payload.evidence_requirements,
        resource_links=json.dumps(payload.resource_links or []),
        curated_courses=json.dumps(payload.curated_courses or []),
        role_skills=json.dumps(payload.role_skills or []),
        ai_tools=json.dumps(payload.ai_tools or []),
        display_order=payload.display_order or 1,
        version=1,
        status="published"
    )
    db.add(new_mod)
    db.commit()
    db.refresh(new_mod)

    return {"message": "Module successfully added to track", "data": _module_dict(new_mod)}


@router.put("/modules/{module_id}")
def update_module(
    module_id: str,
    payload: ModuleUpdate,
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR, ROLE_ACADEMIC_AUTHORITY, ROLE_DEPARTMENT_VALIDATOR])),
    db: Session = Depends(get_db)
):
    """
    Administrative endpoint: Updates an existing module's syllabus, prerequisites, duration, or resources.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    if payload.title is not None: mod.title = payload.title
    if payload.description is not None: mod.description = payload.description
    if payload.stage is not None: mod.stage = payload.stage
    if payload.prerequisites is not None: mod.prerequisites = payload.prerequisites
    if payload.estimated_duration is not None: mod.estimated_duration = payload.estimated_duration
    if payload.learning_outcomes is not None: mod.learning_outcomes = payload.learning_outcomes
    if payload.exercise_instructions is not None: mod.exercise_instructions = payload.exercise_instructions
    if payload.evidence_requirements is not None: mod.evidence_requirements = payload.evidence_requirements
    if payload.resource_links is not None: mod.resource_links = json.dumps(payload.resource_links)
    if payload.curated_courses is not None: mod.curated_courses = json.dumps(payload.curated_courses)
    if payload.role_skills is not None: mod.role_skills = json.dumps(payload.role_skills)
    if payload.ai_tools is not None: mod.ai_tools = json.dumps(payload.ai_tools)
    if payload.display_order is not None: mod.display_order = payload.display_order
    if payload.status is not None: mod.status = payload.status

    mod.version += 1
    db.commit()
    db.refresh(mod)

    return {"message": "Module updated successfully", "data": _module_dict(mod)}


@router.delete("/modules/{module_id}")
def delete_module(
    module_id: str,
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Administrative endpoint: Archives or deletes a module from a track.
    Restricted to TIL Admin.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    mod.status = "archived"
    db.commit()
    return {"message": f"Module {mod.code} successfully archived."}


@router.put("/{track_id}")
def update_track_metadata(
    track_id: str,
    payload: dict,
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN, ROLE_ACADEMIC_AUTHORITY])),
    db: Session = Depends(get_db)
):
    """
    Administrative endpoint: Updates track description, target roles, certifications, or version.
    Track code and identity remain centrally fixed.
    """
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    if "description" in payload:
        track.description = payload["description"]
    if "version" in payload:
        track.version = payload["version"]
    if "target_roles" in payload:
        track.target_roles = json.dumps(payload["target_roles"]) if isinstance(payload["target_roles"], list) else payload["target_roles"]
    if "certifications" in payload:
        track.certifications = json.dumps(payload["certifications"]) if isinstance(payload["certifications"], list) else payload["certifications"]

    db.commit()
    return {"message": "Track metadata updated successfully", "data": _track_dict(track)}


# ═════════════════════════════════════════════════════════════════════════════
# SELF-PACED STUDENT PROGRESS (Decoupled from Semesters)
# ═════════════════════════════════════════════════════════════════════════════

@router.post("/modules/{module_id}/progress")
def record_module_progress(
    module_id: str,
    payload: ModuleProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Records student self-paced completion or evidence for any track module.
    Accessible to any enrolled student regardless of semester.
    Updates the student's Skill Passport.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    now = datetime.utcnow()
    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status=payload.status,
            progress_percent=payload.progress_percent,
            evidence_url=payload.evidence_url,
            evidence_notes=payload.evidence_notes,
            completed_at=now if payload.status == "completed" else None
        )
        db.add(prog)
    else:
        prog.status = payload.status
        prog.progress_percent = payload.progress_percent
        if payload.evidence_url: prog.evidence_url = payload.evidence_url
        if payload.evidence_notes: prog.evidence_notes = payload.evidence_notes
        if payload.status == "completed" and not prog.completed_at:
            prog.completed_at = now

    # Also log to ToolUseEvidence / Passport if evidence_url provided
    if payload.evidence_url:
        evidence = ToolUseEvidence(
            student_id=current_user.id,
            tool_id="tool-01",  # Reference tool
            activity_description=f"[{mod.code}: {mod.title}] {payload.evidence_notes or 'Self-paced practical module completion'}",
            artifact_ref=payload.evidence_url,
            proficiency_level="demonstrated"
        )
        db.add(evidence)

    db.commit()
    db.refresh(prog)

    return {
        "message": f"Progress for [{mod.code}] updated to {prog.status}",
        "data": {
            "module_id": prog.module_id,
            "status": prog.status,
            "progress_percent": prog.progress_percent,
            "completed_at": prog.completed_at.isoformat() if prog.completed_at else None
        }
    }
