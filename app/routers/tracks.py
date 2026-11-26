"""
Tracks & Modules Router.
Implements the 6 centrally curated, published, versioned learning tracks.
Modules are structured from absolute beginner to industry-ready, completely
decoupled from academic semesters (browseable and actionable in any order).
Includes administrative interfaces for TIL Admin / Academic Authorities to manage
tracks and modules, and self-paced student progress tracking.
"""
import json
from datetime import datetime, timedelta
import re
from typing import Optional, List
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.data.module_roadmaps import MODULE_ROADMAPS
from app.models import (
    Track, Module, User, StudentModuleProgress, ToolUseEvidence,
    StudentTrackSelection, Cohort
)
from app.schemas import ModuleCreate, ModuleUpdate, ModuleProgressUpdate, ChecklistStepUpdate
from app.security import (
    get_current_user, require_role,
    ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR, ROLE_ACADEMIC_AUTHORITY,
    ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR
)

router = APIRouter(prefix="/api/v1/tracks", tags=["Learning Tracks & Modules"])


class TrackEnrollRequest(BaseModel):
    track_id: str
    cohort_id: Optional[str] = None


def _resolve_roadmap(m: Module) -> dict:
    """Loads comprehensive 4-phase learning roadmap from DB override or curated data store."""
    raw = getattr(m, "roadmap_json", None)
    if raw and raw.strip() not in ("", "{}", "null"):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and parsed.get("phases"):
                return parsed
        except Exception:
            pass
    return MODULE_ROADMAPS.get(m.id, {})


def _parse_json_safe(raw: Optional[str], default):
    if not raw:
        return default
    try:
        val = json.loads(raw)
        return val if val is not None else default
    except Exception:
        return default


def _compute_cooldown_info(prog: Optional[StudentModuleProgress]) -> tuple[int, Optional[str]]:
    """Computes remaining retake cooldown seconds after failed quiz attempt."""
    if not prog or not prog.last_attempt_at or prog.status == "completed":
        return 0, None
    attempts = prog.attempt_count or 0
    if attempts <= 0:
        return 0, None
    cooldown_minutes = 15 if attempts == 1 else 120
    retry_at = prog.last_attempt_at + timedelta(minutes=cooldown_minutes)
    now = datetime.utcnow()
    if retry_at > now:
        remaining = int((retry_at - now).total_seconds())
        return remaining, retry_at.isoformat()
    return 0, None


def _module_dict(m: Module) -> dict:
    """Serialize a Module ORM object including stage, semester mapping, duration, curated resources, role skills, AI tools, and 4-phase roadmap."""
    resource_links = _parse_json_safe(getattr(m, "resource_links", None), [])
    curated_courses = _parse_json_safe(getattr(m, "curated_courses", None), [])
    role_skills = _parse_json_safe(getattr(m, "role_skills", None), [])
    ai_tools = _parse_json_safe(getattr(m, "ai_tools", None), [])

    target_sem = getattr(m, "target_semester", None)
    if not target_sem and m.display_order:
        target_sem = m.display_order + 1
    elif not target_sem:
        target_sem = 2
    sem_label = getattr(m, "semester_label", None) or f"Semester {target_sem}"

    return {
        "id": m.id,
        "track_id": m.track_id,
        "code": m.code,
        "title": m.title,
        "description": m.description,
        "stage": getattr(m, "stage", "Beginner") or "Beginner",
        "target_semester": target_sem,
        "semester_label": sem_label,
        "prerequisites": getattr(m, "prerequisites", "None — Open to all semesters and skill levels") or "None — Open to all semesters and skill levels",
        "estimated_duration": getattr(m, "estimated_duration", "8-12 Hours (Self-paced)") or "8-12 Hours (Self-paced)",
        "learning_outcomes": m.learning_outcomes,
        "exercise_instructions": m.exercise_instructions,
        "evidence_requirements": m.evidence_requirements,
        "resource_links": resource_links,
        "curated_courses": curated_courses,
        "role_skills": role_skills,
        "ai_tools": ai_tools,
        "roadmap": _resolve_roadmap(m),
        "display_order": m.display_order,
        "version": m.version,
        "status": m.status
    }


def _track_dict(t: Track, modules: list = None) -> dict:
    """Serialize a Track ORM object including target roles, certifications, AI tools stack, and modules."""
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

    from app.data.all_tracks_comprehensive_curriculum import TRACK_AI_TOOLS_STACKS
    ai_tools_stack = TRACK_AI_TOOLS_STACKS.get(t.id, [])

    res = {
        "id": t.id,
        "name": t.name,
        "code": t.code,
        "description": t.description,
        "version": t.version,
        "status": t.status,
        "target_roles": target_roles,
        "certifications": certifications,
        "ai_tools_stack": ai_tools_stack,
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
    Returns student's self-paced progress across all modules including
    roadmap phase checklist, AI tool evidence gate status, and quiz cooldown state.
    """
    records = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id
    ).all()

    progress_map = {}
    for r in records:
        ev_status = getattr(r, "evidence_status", None) or ("submitted" if r.evidence_url else "pending")
        cooldown_sec, retry_at = _compute_cooldown_info(r)
        progress_map[r.module_id] = {
            "status": r.status,
            "progress_percent": r.progress_percent,
            "evidence_url": r.evidence_url,
            "evidence_notes": r.evidence_notes,
            "evidence_tool_used": getattr(r, "evidence_tool_used", None),
            "evidence_score": getattr(r, "evidence_score", None),
            "evidence_status": ev_status,
            "evidence_hours_spent": getattr(r, "evidence_hours_spent", 0.0) or 0.0,
            "checklist_state": _parse_json_safe(getattr(r, "checklist_state", None), {}),
            "attempt_count": getattr(r, "attempt_count", 0) or 0,
            "quiz_score_last": getattr(r, "quiz_score_last", None),
            "cooldown_remaining_seconds": cooldown_sec,
            "retry_available_at": retry_at,
            "faculty_feedback": getattr(r, "faculty_feedback", None),
            "quiz_unlocked": ev_status in ("submitted", "faculty_verified") or r.status == "completed",
            "completed_at": r.completed_at.isoformat() if r.completed_at else None
        }
    return {"data": progress_map, "meta": {"total": len(records)}}


def _compute_track_journey(student_id: str, track_id: str, db: Session) -> dict:
    """Computes assessment-gated milestone roadmap with comprehensive 4-phase curriculum & tool evidence state."""
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        return {"has_active_track": False, "track": None, "milestones": []}

    modules = db.query(Module).filter(
        Module.track_id == track.id,
        Module.status == "published"
    ).order_by(Module.display_order).all()

    progress_records = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == student_id,
        StudentModuleProgress.module_id.in_([m.id for m in modules])
    ).all()
    progress_by_mod = {p.module_id: p for p in progress_records}

    milestones = []
    completed_count = 0
    previous_completed = True  # Milestone 1 is always unlocked

    for idx, mod in enumerate(modules, start=1):
        prog = progress_by_mod.get(mod.id)
        is_completed = (prog is not None and prog.status == "completed")

        score_percent = None
        if is_completed:
            completed_count += 1
            if getattr(prog, "quiz_score_last", None) is not None:
                score_percent = prog.quiz_score_last
            elif prog and prog.evidence_notes and "%" in prog.evidence_notes:
                try:
                    match = re.search(r"(\d+)%", prog.evidence_notes)
                    score_percent = int(match.group(1)) if match else 100
                except Exception:
                    score_percent = 100
            else:
                score_percent = 100
            m_status = "completed"
            is_unlocked = True
        elif previous_completed:
            m_status = "active"
            is_unlocked = True
        else:
            m_status = "locked"
            is_unlocked = False

        previous_completed = is_completed

        ai_tools = _parse_json_safe(mod.ai_tools, [])
        curated_courses = _parse_json_safe(mod.curated_courses, [])
        role_skills = _parse_json_safe(getattr(mod, "role_skills", None), [])

        ev_status = "pending"
        if prog:
            ev_status = getattr(prog, "evidence_status", None) or ("submitted" if prog.evidence_url else "pending")
        cooldown_sec, retry_at = _compute_cooldown_info(prog)
        quiz_unlocked = bool(is_unlocked and (ev_status in ("submitted", "faculty_verified") or is_completed))

        target_sem = getattr(mod, "target_semester", None) or (idx + 1)
        sem_label = getattr(mod, "semester_label", None) or f"Semester {target_sem}"

        milestones.append({
            "milestone_number": idx,
            "module_id": mod.id,
            "code": mod.code,
            "title": mod.title,
            "description": mod.description,
            "stage": getattr(mod, "stage", "Beginner") or "Beginner",
            "target_semester": target_sem,
            "semester_label": sem_label,
            "estimated_duration": getattr(mod, "estimated_duration", "8-12 Hours (Self-paced)"),
            "prerequisites": getattr(mod, "prerequisites", "None"),
            "learning_outcomes": mod.learning_outcomes,
            "exercise_instructions": mod.exercise_instructions,
            "evidence_requirements": mod.evidence_requirements,
            "ai_tools": ai_tools,
            "curated_courses": curated_courses,
            "role_skills": role_skills,
            "roadmap": _resolve_roadmap(mod),
            "status": m_status,
            "module_progress_percent": prog.progress_percent if prog else 0,
            "checklist_state": _parse_json_safe(getattr(prog, "checklist_state", None), {}) if prog else {},
            "evidence_status": ev_status,
            "evidence_score": getattr(prog, "evidence_score", None) if prog else None,
            "evidence_tool_used": getattr(prog, "evidence_tool_used", None) if prog else None,
            "evidence_url": prog.evidence_url if prog else None,
            "evidence_hours_spent": getattr(prog, "evidence_hours_spent", 0.0) if prog else 0.0,
            "faculty_feedback": getattr(prog, "faculty_feedback", None) if prog else None,
            "attempt_count": getattr(prog, "attempt_count", 0) if prog else 0,
            "quiz_score_last": getattr(prog, "quiz_score_last", None) if prog else None,
            "cooldown_remaining_seconds": cooldown_sec,
            "retry_available_at": retry_at,
            "quiz_unlocked": quiz_unlocked,
            "is_unlocked": is_unlocked,
            "score_percent": score_percent,
            "completed_at": prog.completed_at.isoformat() if (prog and prog.completed_at) else None
        })

    total_count = len(modules)
    progress_percent = round((completed_count / max(total_count, 1)) * 100, 1)

    active_num = 1
    for m in milestones:
        if m["status"] == "active":
            active_num = m["milestone_number"]
            break
        elif m["status"] == "completed":
            active_num = min(m["milestone_number"] + 1, total_count)

    track_enrich = _track_dict(track)

    return {
        "has_active_track": True,
        "track": track_enrich,
        "progress_summary": {
            "completed_milestones": completed_count,
            "total_milestones": total_count,
            "progress_percent": progress_percent,
            "current_milestone_number": active_num,
            "is_track_completed": (completed_count == total_count and total_count > 0),
            "status": "Completed" if (completed_count == total_count and total_count > 0) else ("In Progress" if completed_count > 0 else "Ready to Begin")
        },
        "milestones": milestones
    }


@router.get("/my-journey")
def get_my_track_journey(
    track_id: Optional[str] = Query(None, description="Optional track ID to inspect or preview"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns student's active track roadmap with 6 assessment-gated milestones,
    completion states, unlocking gates, and overall track progress.
    """
    target_track_id = track_id

    if not target_track_id:
        active_sel = db.query(StudentTrackSelection).filter(
            StudentTrackSelection.student_id == current_user.id,
            StudentTrackSelection.status == "active"
        ).order_by(StudentTrackSelection.selected_at.desc()).first()

        if active_sel:
            target_track_id = active_sel.track_id
        else:
            if current_user.id == "usr-std-01":
                target_track_id = "trk-01"
            else:
                return {
                    "data": {
                        "has_active_track": False,
                        "track": None,
                        "progress_summary": None,
                        "milestones": []
                    }
                }

    journey = _compute_track_journey(current_user.id, target_track_id, db)
    return {"data": journey}


@router.post("/enroll")
def enroll_in_track(
    payload: TrackEnrollRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Enrolls the student in one of the 6 fixed tracks, launches their sequential
    milestone roadmap, and unlocks Milestone 1.
    """
    track = db.query(Track).filter(Track.id == payload.track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    cohort = None
    if payload.cohort_id:
        cohort = db.query(Cohort).filter(Cohort.id == payload.cohort_id).first()
    if not cohort:
        cohort = db.query(Cohort).filter(Cohort.status == "active").first()
    cohort_id = cohort.id if cohort else "cohort-sem3-pilot"

    # Mark prior active selection as superseded
    db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id,
        StudentTrackSelection.cohort_id == cohort_id,
        StudentTrackSelection.status == "active"
    ).update({"status": "superseded"})

    selection = StudentTrackSelection(
        student_id=current_user.id,
        cohort_id=cohort_id,
        track_id=payload.track_id,
        status="active"
    )
    db.add(selection)
    db.commit()

    journey = _compute_track_journey(current_user.id, payload.track_id, db)
    return {
        "message": f"Successfully enrolled in {track.name}. Your milestone journey is live!",
        "data": journey
    }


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
# SELF-PACED STUDENT PROGRESS & GUIDED CHECKLIST (Rigor-Gated)
# ═════════════════════════════════════════════════════════════════════════════

@router.post("/modules/{module_id}/checklist")
def update_module_checklist(
    module_id: str,
    payload: ChecklistStepUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Saves completion state of interactive roadmap learning phases (phase_1 .. phase_4).
    Advances module preparation progress smoothly up to 40%; does not bypass lab evidence or exam.
    """
    valid_phases = {"phase_1", "phase_2", "phase_3", "phase_4"}
    if payload.phase_key not in valid_phases:
        raise HTTPException(status_code=400, detail=f"phase_key must be one of {sorted(valid_phases)}")

    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status="in_progress",
            progress_percent=0,
            checklist_state="{}"
        )
        db.add(prog)
        db.flush()

    checklist = _parse_json_safe(getattr(prog, "checklist_state", None), {})
    checklist[payload.phase_key] = bool(payload.completed)
    prog.checklist_state = json.dumps(checklist)

    done_phases = sum(1 for k in valid_phases if checklist.get(k) is True)
    phase_pct = done_phases * 10  # Max 40% from study/lab checklist steps
    if prog.status not in ("completed", "evidence_submitted"):
        prog.status = "in_progress"
        prog.progress_percent = max(phase_pct, 5 if done_phases > 0 else 0)
    elif prog.status == "evidence_submitted":
        prog.progress_percent = max(prog.progress_percent or 60, 60)

    db.commit()
    db.refresh(prog)

    return {
        "message": f"Updated study roadmap checklist ({done_phases}/4 phases checked).",
        "data": {
            "module_id": module_id,
            "checklist_state": checklist,
            "done_phases": done_phases,
            "progress_percent": prog.progress_percent,
            "status": prog.status
        }
    }


@router.post("/modules/{module_id}/progress")
def record_module_progress(
    module_id: str,
    payload: ModuleProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Records student self-paced progress (`in_progress`).
    Enforces assessment-gated mastery: students CANNOT self-mark a module `completed`
    directly without submitting verified AI Tool Lab Evidence and passing the module exam.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    user_roles = [r.role for r in current_user.roles]
    is_faculty_or_admin = any(r in (ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN) for r in user_roles)

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()

    if payload.status == "completed" and not is_faculty_or_admin:
        already_passed = (prog is not None and prog.status == "completed")
        if not already_passed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Direct completion bypass is disabled. To complete a module, finish the 4-phase guided lab, "
                    "submit authentic AI Tool Practice Evidence (unlocks exam), and score >= 83% on the module Competency Assessment."
                )
            )

    now = datetime.utcnow()
    target_pct = payload.progress_percent if payload.progress_percent is not None else 25
    if not is_faculty_or_admin and payload.status != "completed":
        target_pct = min(target_pct, 40)

    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status=payload.status,
            progress_percent=target_pct,
            evidence_url=payload.evidence_url,
            evidence_notes=payload.evidence_notes,
            completed_at=now if payload.status == "completed" else None
        )
        db.add(prog)
    else:
        if prog.status != "completed":
            prog.status = payload.status
            prog.progress_percent = max(prog.progress_percent or 0, target_pct)
        if payload.evidence_url:
            prog.evidence_url = payload.evidence_url
        if payload.evidence_notes:
            prog.evidence_notes = payload.evidence_notes
        if payload.status == "completed" and not prog.completed_at:
            prog.completed_at = now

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
