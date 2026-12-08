"""
Tracks & Modules Router.
Implements the 6 centrally curated, published, versioned learning tracks.
Modules are structured from absolute beginner to industry-ready, completely
decoupled from academic semesters (browseable and actionable in any order).
Includes administrative interfaces for TIL Admin / Academic Authorities to manage
tracks and modules, and self-paced student progress tracking.
"""
import json
import random
from datetime import datetime, timedelta
import re
from typing import Optional, List
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.data.module_roadmaps import MODULE_ROADMAPS
from app.data.roadmap_and_exam_enrichment import enrich_module_roadmap, get_enriched_tools_for_module
from app.data.tracks123_rigorous_courses import get_lesson_quiz_questions
from app.data.v43_curriculum_spec import MODULE_CHOICE_SLOTS, FREE_PARITY_MAP
from app.models import (
    Track, Specialization, Module, User, Department, StudentModuleProgress, ToolUseEvidence,
    StudentTrackSelection, Cohort, ModuleToolEvidence, CampusProxyKey, BlackoutWindow
)
from app.schemas import (
    ModuleCreate, ModuleUpdate, ModuleProgressUpdate, ChecklistStepUpdate, SpecializationSelectRequest,
    ChoiceSlotSelectionRequest, HintLadderRequest, OnboardingPledgeSubmit, LessonQuizSubmitRequest
)
from app.security import (
    get_current_user, require_role,
    ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR, ROLE_ACADEMIC_AUTHORITY,
    ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR
)

router = APIRouter(prefix="/api/v1/tracks", tags=["Learning Tracks & Modules"])


class TrackEnrollRequest(BaseModel):
    track_id: str
    specialization_id: Optional[str] = None
    cohort_id: Optional[str] = None


COMPUTING_TRACK_IDS = ("trk-01", "trk-02", "trk-03")


def _normalize_branch_code(branch_code: Optional[str]) -> Optional[str]:
    if not branch_code:
        return None
    b = branch_code.strip().upper()
    if b in ("ETC", "ECE"):
        return "EXTC"
    return b


def resolve_default_specialization(
    track_id: str,
    branch_code: Optional[str],
    db: Session
) -> Optional[Specialization]:
    """Resolves the smart branch-matched or default Sem 5-7 specialization for a track."""
    specs = db.query(Specialization).filter(
        Specialization.track_id == track_id,
        Specialization.status == "published"
    ).order_by(Specialization.display_order).all()
    if not specs:
        return None

    norm_branch = _normalize_branch_code(branch_code)
    if norm_branch:
        # Prefer explicit branch-specific match before generic ["ALL"]
        for sp in specs:
            scope = [s.upper() for s in _parse_json_safe(sp.branch_scope, [])]
            if norm_branch in scope and (scope[0] == norm_branch or len(scope) <= 3):
                return sp

    for sp in specs:
        if sp.is_default:
            return sp
    return specs[0]


def get_common_core_modules(track_id: str, db: Session) -> List[Module]:
    """Returns Sem 2-4 Common Core modules for a track (shared across Tracks 1-3 and Track 4 branches)."""
    if track_id in COMPUTING_TRACK_IDS:
        mods = db.query(Module).filter(
            Module.common_group == "COMPUTING_COMMON",
            Module.status == "published"
        ).order_by(Module.display_order).all()
        if mods:
            return mods
    elif track_id == "trk-04":
        mods = db.query(Module).filter(
            Module.common_group == "CORE_ENG_COMMON",
            Module.status == "published"
        ).order_by(Module.display_order).all()
        if mods:
            return mods

    return db.query(Module).filter(
        Module.track_id == track_id,
        Module.specialization_id.is_(None),
        Module.id != "mod-onboard-00",
        Module.status == "published"
    ).order_by(Module.display_order).all()


def get_pathway_modules(
    track_id: str,
    specialization_id: Optional[str],
    db: Session,
    branch_code: Optional[str] = None
) -> List[Module]:
    """
    Resolves the complete 6-module Sem 2-7 pathway:
    - Sem 2-4: Common Core modules
    - Sem 5-7: Selected (or smart-default) Specialization modules
    """
    common_mods = get_common_core_modules(track_id, db)

    spec_obj = None
    if specialization_id:
        spec_obj = db.query(Specialization).filter(
            Specialization.id == specialization_id,
            Specialization.track_id == track_id,
            Specialization.status == "published"
        ).first()
    if not spec_obj:
        spec_obj = resolve_default_specialization(track_id, branch_code, db)

    spec_mods = []
    if spec_obj:
        spec_mods = db.query(Module).filter(
            Module.track_id == track_id,
            Module.specialization_id == spec_obj.id,
            Module.status == "published"
        ).order_by(Module.display_order).all()

    return common_mods + spec_mods


def _resolve_roadmap(m: Module, track_id: Optional[str] = None) -> dict:
    """Loads comprehensive learning roadmap from DB override or curated store, enriched with goals, checkpoints, case study & tool examples."""
    base = None
    raw = getattr(m, "roadmap_json", None)
    if raw and raw.strip() not in ("", "{}", "null"):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and parsed.get("phases"):
                base = parsed
        except Exception:
            pass
    if base is None:
        base = MODULE_ROADMAPS.get(m.id, {})
    ai_tools = _parse_json_safe(m.ai_tools, [])
    resource_links = _parse_json_safe(m.resource_links, [])
    curated_courses = _parse_json_safe(m.curated_courses, [])
    effective_track_id = track_id or m.track_id
    return enrich_module_roadmap(
        m.id, m.code, m.title, effective_track_id, ai_tools, resource_links, curated_courses, base,
        target_semester=getattr(m, "target_semester", 2) or 2,
    )


def _compute_tool_gate_summary(student_id: str, mod: Module, db: Session, prog: Optional[StudentModuleProgress] = None) -> dict:
    """Computes N-of-N per-tool & choice-slot equivalence proof-of-work progress for a student and module."""
    ai_tools = get_enriched_tools_for_module(mod.id, _parse_json_safe(mod.ai_tools, []))
    choice_slots = MODULE_CHOICE_SLOTS.get(mod.id, [])
    selected_slots = _parse_json_safe(getattr(prog, "selected_choice_slots_json", "{}"), {}) if prog else {}

    rows = db.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == student_id,
        ModuleToolEvidence.module_id == mod.id
    ).all()
    by_name = {r.tool_name.strip().lower(): r for r in rows if r.tool_name}

    # Build slot-aware required tool roles (collapsing choice_slot options into 1 equivalence slot)
    slot_by_option = {}
    for sl in choice_slots:
        for opt in sl.get("options", []):
            slot_by_option[opt["tool"].strip().lower()] = sl

    seen_slots = set()
    required_roles = []
    for t in ai_tools:
        tname = (t.get("name") or "").strip()
        if not tname:
            continue
        sl = slot_by_option.get(tname.lower())
        if sl:
            if sl["slot_id"] in seen_slots:
                continue
            seen_slots.add(sl["slot_id"])
            preferred = selected_slots.get(sl["slot_id"]) or sl["options"][0]["tool"]
            option_names = [o["tool"] for o in sl["options"]]
            required_roles.append({"display": preferred, "accept_names": option_names, "slot_id": sl["slot_id"]})
        else:
            required_roles.append({"display": tname, "accept_names": [tname], "slot_id": None})

    per_tool = []
    submitted_tools = []
    verified_tools = []
    needs_revision_tools = []
    missing_tools = []

    for role in required_roles:
        display_name = role["display"]
        matched_row = None
        for cand in role["accept_names"]:
            if cand.lower() in by_name:
                matched_row = by_name[cand.lower()]
                break
            parity = FREE_PARITY_MAP.get(cand.lower())
            if parity and parity.lower() in by_name:
                matched_row = by_name[parity.lower()]
                break

        st = matched_row.status if matched_row else "pending"
        sc = matched_row.evidence_score if matched_row else None
        accepted = matched_row is not None and st in ("submitted", "faculty_verified") and (sc or 0) >= 60
        if st == "needs_revision":
            needs_revision_tools.append(display_name)
        elif accepted:
            submitted_tools.append(display_name)
            if st == "faculty_verified":
                verified_tools.append(display_name)
        else:
            missing_tools.append(display_name)

        per_tool.append({
            "evidence_id": matched_row.id if matched_row else None,
            "tool_name": matched_row.tool_name if matched_row else display_name,
            "slot_id": role["slot_id"],
            "status": st,
            "evidence_score": sc,
            "artifact_url": matched_row.artifact_url if matched_row else None,
            "hours_spent": matched_row.hours_spent if matched_row else 0.0,
            "faculty_feedback": matched_row.faculty_feedback if matched_row else None,
            "submitted_at": matched_row.submitted_at.isoformat() if (matched_row and matched_row.submitted_at) else None,
        })

    req_count = len(required_roles)
    if req_count == 0:
        all_done = any(r.status in ("submitted", "faculty_verified") for r in rows) and not any(r.status == "needs_revision" for r in rows)
    else:
        all_done = (len(missing_tools) == 0 and len(needs_revision_tools) == 0 and len(submitted_tools) >= req_count)

    if needs_revision_tools:
        agg_status = "needs_revision"
    elif all_done and req_count > 0 and len(verified_tools) >= req_count:
        agg_status = "faculty_verified"
    elif all_done:
        agg_status = "submitted"
    elif submitted_tools:
        agg_status = "in_progress_partial"
    else:
        agg_status = getattr(prog, "evidence_status", None) or "pending"

    return {
        "required_tools_count": req_count,
        "submitted_tools_count": len(submitted_tools),
        "verified_tools_count": len(verified_tools),
        "missing_tools": missing_tools,
        "needs_revision_tools": needs_revision_tools,
        "submitted_tools": submitted_tools,
        "all_tools_submitted": all_done,
        "aggregate_evidence_status": agg_status,
        "per_tool_statuses": per_tool,
    }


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


def _module_dict(m: Module, track_id: Optional[str] = None) -> dict:
    """Serialize a Module ORM object including specialization, common_group, semester mapping, resources, role skills, AI tools, and 4-phase roadmap."""
    resource_links = _parse_json_safe(getattr(m, "resource_links", None), [])
    curated_courses = _parse_json_safe(getattr(m, "curated_courses", None), [])
    role_skills = _parse_json_safe(getattr(m, "role_skills", None), [])
    ai_tools = get_enriched_tools_for_module(m.id, _parse_json_safe(getattr(m, "ai_tools", None), []))
    branch_scope = _parse_json_safe(getattr(m, "branch_scope", None), ["ALL"])

    target_sem = getattr(m, "target_semester", None)
    if not target_sem and m.display_order:
        target_sem = m.display_order + 1
    elif not target_sem:
        target_sem = 2
    sem_label = getattr(m, "semester_label", None) or f"Semester {target_sem}"
    spec_id = getattr(m, "specialization_id", None)
    common_group = getattr(m, "common_group", None)

    return {
        "id": m.id,
        "track_id": m.track_id,
        "specialization_id": spec_id,
        "common_group": common_group,
        "is_common_core": spec_id is None and target_sem <= 4,
        "branch_scope": branch_scope,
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
        "roadmap": _resolve_roadmap(m, track_id=track_id),
        "display_order": m.display_order,
        "version": m.version,
        "status": m.status
    }


def _specialization_dict(sp: Specialization, modules: list = None, branch_code: Optional[str] = None) -> dict:
    """Serialize a Sem 5-7 Specialization with its roles, certifications, AI tools, and modules."""
    scope = _parse_json_safe(sp.branch_scope, ["ALL"])
    norm_b = _normalize_branch_code(branch_code)
    recommended = bool(norm_b and any(s.upper() == norm_b for s in scope) and (scope[0].upper() == norm_b or len(scope) <= 3))

    res = {
        "id": sp.id,
        "track_id": sp.track_id,
        "code": sp.code,
        "name": sp.name,
        "description": sp.description,
        "branch_scope": scope,
        "is_default": bool(sp.is_default),
        "recommended_for_branch": recommended,
        "target_roles": _parse_json_safe(sp.target_roles, []),
        "certifications": _parse_json_safe(sp.certifications, []),
        "ai_tools_stack": _parse_json_safe(sp.ai_tools_stack, []),
        "display_order": sp.display_order,
        "status": sp.status,
    }
    if modules is not None:
        res["modules"] = [_module_dict(m, track_id=sp.track_id) for m in modules]
        res["module_count"] = len(modules)
    return res


def _track_dict(
    t: Track,
    modules: list = None,
    db: Session = None,
    branch_code: Optional[str] = None,
    active_spec_id: Optional[str] = None
) -> dict:
    """Serialize a Track ORM object including common Sem 2-4 core, Sem 5-7 specializations, roles, certifications, and AI tools."""
    target_roles = _parse_json_safe(getattr(t, "target_roles", "[]"), [])
    certifications = _parse_json_safe(getattr(t, "certifications", "[]"), [])

    from app.data.all_tracks_comprehensive_curriculum import TRACK_AI_TOOLS_STACKS
    ai_tools_stack = TRACK_AI_TOOLS_STACKS.get(t.id, [])

    common_group = (
        "COMPUTING_COMMON" if t.id in COMPUTING_TRACK_IDS
        else ("CORE_ENG_COMMON" if t.id == "trk-04" else None)
    )
    common_core_summary = (
        "Common Sem 2–4 Core shared across Tracks 1, 2 & 3 (100% progress carry-over)"
        if t.id in COMPUTING_TRACK_IDS
        else (
            "Common Sem 2–4 Core Engineering (Civil · Electrical · Mechanical), then branch specializations at Sem 5"
            if t.id == "trk-04"
            else "Continuous Sem 2–7 Pathway"
        )
    )

    res = {
        "id": t.id,
        "name": t.name,
        "code": t.code,
        "description": t.description,
        "version": t.version,
        "status": t.status,
        "common_group": common_group,
        "common_core_summary": common_core_summary,
        "target_roles": target_roles,
        "certifications": certifications,
        "ai_tools_stack": ai_tools_stack,
    }

    if db is not None:
        common_mods = get_common_core_modules(t.id, db)
        res["common_core_modules"] = [_module_dict(m, track_id=t.id) for m in common_mods]

        specs = db.query(Specialization).filter(
            Specialization.track_id == t.id,
            Specialization.status == "published"
        ).order_by(Specialization.display_order).all()

        specs_out = []
        for sp in specs:
            sp_mods = db.query(Module).filter(
                Module.track_id == t.id,
                Module.specialization_id == sp.id,
                Module.status == "published"
            ).order_by(Module.display_order).all()
            specs_out.append(_specialization_dict(sp, sp_mods, branch_code=branch_code))
        res["specializations"] = specs_out

        # Resolve active/default specialization metadata override if chosen
        chosen_spec = None
        if active_spec_id:
            chosen_spec = next((s for s in specs_out if s["id"] == active_spec_id), None)
        if not chosen_spec and specs_out:
            chosen_spec = next((s for s in specs_out if s.get("recommended_for_branch")), None) or next((s for s in specs_out if s.get("is_default")), specs_out[0])
        res["active_specialization"] = chosen_spec

    if modules is not None:
        res["module_count"] = len(modules)
        res["modules"] = [_module_dict(m, track_id=sp.track_id) for m in modules]
    return res


@router.get("")
def list_tracks(
    branch: Optional[str] = Query(None, description="Optional branch code e.g. EXTC, CIVIL, EE, MECH"),
    specialization_id: Optional[str] = Query(None, description="Optional specialization ID to preview"),
    db: Session = Depends(get_db)
):
    """Returns the six centrally curated, published learning tracks with Sem 2-4 Common Core and Sem 5-7 Specializations."""
    tracks = db.query(Track).filter(Track.status == "published").all()
    results = []
    for t in tracks:
        modules = get_pathway_modules(t.id, specialization_id, db, branch_code=branch)
        results.append(_track_dict(t, modules, db=db, branch_code=branch, active_spec_id=specialization_id))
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
    mods_by_id = {
        m.id: m for m in db.query(Module).filter(Module.id.in_([r.module_id for r in records])).all()
    } if records else {}
    for r in records:
        mod = mods_by_id.get(r.module_id)
        gate = _compute_tool_gate_summary(current_user.id, mod, db, r) if mod else None
        ev_status = gate["aggregate_evidence_status"] if gate else (getattr(r, "evidence_status", None) or "pending")
        all_tools_done = gate["all_tools_submitted"] if gate else (ev_status in ("submitted", "faculty_verified"))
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
            "tool_evidence_progress": gate,
            "checklist_state": _parse_json_safe(getattr(r, "checklist_state", None), {}),
            "attempt_count": getattr(r, "attempt_count", 0) or 0,
            "quiz_score_last": getattr(r, "quiz_score_last", None),
            "cooldown_remaining_seconds": cooldown_sec,
            "retry_available_at": retry_at,
            "faculty_feedback": getattr(r, "faculty_feedback", None),
            "gold_status": getattr(r, "gold_status", "not_started") or "not_started",
            "warm_up_completed": bool(getattr(r, "warm_up_completed", False)),
            "coach_state": getattr(r, "coach_state", "draft") or "draft",
            "selected_choice_slots": _parse_json_safe(getattr(r, "selected_choice_slots_json", "{}"), {}),
            "quiz_unlocked": bool(all_tools_done or r.status == "completed"),
            "completed_at": r.completed_at.isoformat() if r.completed_at else None
        }
    return {"data": progress_map, "meta": {"total": len(records)}}


def _get_student_branch_code(student: User, db: Session) -> Optional[str]:
    if not student or not student.department_id:
        return None
    dept = db.query(Department).filter(Department.id == student.department_id).first()
    return _normalize_branch_code(dept.code) if dept else None


def _compute_track_journey(
    student_id: str,
    track_id: str,
    db: Session,
    specialization_id: Optional[str] = None
) -> dict:
    """Computes assessment-gated milestone roadmap combining Sem 2-4 Common Core and Sem 5-7 Specialization."""
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        return {"has_active_track": False, "track": None, "milestones": []}

    student = db.query(User).filter(User.id == student_id).first()
    branch_code = _get_student_branch_code(student, db)
    student_semester = getattr(student, "current_semester", 3) or 3

    resolved_spec = None
    if specialization_id:
        resolved_spec = db.query(Specialization).filter(
            Specialization.id == specialization_id,
            Specialization.track_id == track.id,
            Specialization.status == "published"
        ).first()
    if not resolved_spec:
        resolved_spec = resolve_default_specialization(track.id, branch_code, db)

    active_spec_id = resolved_spec.id if resolved_spec else None
    modules = get_pathway_modules(track.id, active_spec_id, db, branch_code=branch_code)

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

        ai_tools = get_enriched_tools_for_module(mod.id, _parse_json_safe(mod.ai_tools, []))
        curated_courses = _parse_json_safe(mod.curated_courses, [])
        role_skills = _parse_json_safe(getattr(mod, "role_skills", None), [])

        gate = _compute_tool_gate_summary(student_id, mod, db, prog)
        ev_status = gate["aggregate_evidence_status"]
        cooldown_sec, retry_at = _compute_cooldown_info(prog)
        quiz_unlocked = bool(is_unlocked and (gate["all_tools_submitted"] or is_completed))

        target_sem = getattr(mod, "target_semester", None) or (idx + 1)
        sem_label = getattr(mod, "semester_label", None) or f"Semester {target_sem}"
        is_common_core = (getattr(mod, "specialization_id", None) is None and target_sem <= 4)

        milestones.append({
            "milestone_number": idx,
            "module_id": mod.id,
            "code": mod.code,
            "title": mod.title,
            "description": mod.description,
            "stage": getattr(mod, "stage", "Beginner") or "Beginner",
            "target_semester": target_sem,
            "semester_label": sem_label,
            "specialization_id": getattr(mod, "specialization_id", None),
            "common_group": getattr(mod, "common_group", None),
            "is_common_core": is_common_core,
            "estimated_duration": getattr(mod, "estimated_duration", "8-12 Hours (Self-paced)"),
            "prerequisites": getattr(mod, "prerequisites", "None"),
            "learning_outcomes": mod.learning_outcomes,
            "exercise_instructions": mod.exercise_instructions,
            "evidence_requirements": mod.evidence_requirements,
            "ai_tools": ai_tools,
            "curated_courses": curated_courses,
            "role_skills": role_skills,
            "roadmap": _resolve_roadmap(mod, track_id=track.id),
            "status": m_status,
            "module_progress_percent": prog.progress_percent if prog else 0,
            "checklist_state": _parse_json_safe(getattr(prog, "checklist_state", None), {}) if prog else {},
            "evidence_status": ev_status,
            "evidence_score": getattr(prog, "evidence_score", None) if prog else None,
            "evidence_tool_used": getattr(prog, "evidence_tool_used", None) if prog else None,
            "evidence_url": prog.evidence_url if prog else None,
            "evidence_hours_spent": getattr(prog, "evidence_hours_spent", 0.0) if prog else 0.0,
            "tool_evidence_progress": gate,
            "gold_status": getattr(prog, "gold_status", "not_started") if prog else "not_started",
            "warm_up_completed": bool(getattr(prog, "warm_up_completed", False)) if prog else False,
            "coach_state": getattr(prog, "coach_state", "draft") if prog else "draft",
            "selected_choice_slots": _parse_json_safe(getattr(prog, "selected_choice_slots_json", "{}"), {}) if prog else {},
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

    track_enrich = _track_dict(track, db=db, branch_code=branch_code, active_spec_id=active_spec_id)

    return {
        "has_active_track": True,
        "student_branch": branch_code,
        "student_semester": student_semester,
        "track": track_enrich,
        "active_specialization": track_enrich.get("active_specialization"),
        "available_specializations": track_enrich.get("specializations", []),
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
    specialization_id: Optional[str] = Query(None, description="Optional specialization ID to inspect or preview"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns student's active track roadmap with 6 assessment-gated milestones
    (Sem 2-4 Common Core + Sem 5-7 Specialization).
    """
    target_track_id = track_id
    target_spec_id = specialization_id

    if not target_track_id:
        active_sel = db.query(StudentTrackSelection).filter(
            StudentTrackSelection.student_id == current_user.id,
            StudentTrackSelection.status == "active"
        ).order_by(StudentTrackSelection.selected_at.desc()).first()

        if active_sel:
            target_track_id = active_sel.track_id
            if not target_spec_id:
                target_spec_id = getattr(active_sel, "specialization_id", None)
        else:
            branch_code = _get_student_branch_code(current_user, db)
            if current_user.id == "usr-std-01":
                target_track_id = "trk-01"
            elif branch_code in ("CIVIL", "EE", "MECH"):
                target_track_id = "trk-04"
            elif branch_code == "EXTC":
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

    journey = _compute_track_journey(current_user.id, target_track_id, db, specialization_id=target_spec_id)
    return {"data": journey}


@router.post("/enroll")
def enroll_in_track(
    payload: TrackEnrollRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Enrolls the student in one of the 6 fixed tracks (and optional Sem 5-7 specialization),
    launches their sequential milestone roadmap, and unlocks Milestone 1.
    """
    track = db.query(Track).filter(Track.id == payload.track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    branch_code = _get_student_branch_code(current_user, db)
    spec_obj = None
    if payload.specialization_id:
        spec_obj = db.query(Specialization).filter(
            Specialization.id == payload.specialization_id,
            Specialization.track_id == payload.track_id,
            Specialization.status == "published"
        ).first()
        if not spec_obj:
            raise HTTPException(status_code=404, detail="Specialization not found for the selected track")
    else:
        spec_obj = resolve_default_specialization(payload.track_id, branch_code, db)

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
        specialization_id=spec_obj.id if spec_obj else None,
        status="active"
    )
    db.add(selection)
    db.commit()

    journey = _compute_track_journey(
        current_user.id, payload.track_id, db,
        specialization_id=spec_obj.id if spec_obj else None
    )
    spec_msg = f" (Specialization: {spec_obj.name})" if spec_obj else ""
    return {
        "message": f"Successfully enrolled in {track.name}{spec_msg}. Your Sem 2–7 roadmap is live!",
        "data": journey
    }


@router.post("/select-specialization")
def select_specialization(
    payload: SpecializationSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Selects or switches a student's Sem 5-7 specialization (preserving 100% of Sem 2-4 Common Core progress).
    No branch restriction is enforced; smart branch matching only provides UI recommendations.
    """
    spec_obj = db.query(Specialization).filter(
        Specialization.id == payload.specialization_id,
        Specialization.status == "published"
    ).first()
    if not spec_obj:
        raise HTTPException(status_code=404, detail="Specialization not found")

    if payload.track_id and payload.track_id != spec_obj.track_id:
        raise HTTPException(status_code=400, detail="Specialization does not belong to specified track")

    target_track_id = spec_obj.track_id
    cohort = None
    if payload.cohort_id:
        cohort = db.query(Cohort).filter(Cohort.id == payload.cohort_id).first()
    if not cohort:
        cohort = db.query(Cohort).filter(Cohort.status == "active").first()
    cohort_id = cohort.id if cohort else "cohort-sem3-pilot"

    db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id,
        StudentTrackSelection.cohort_id == cohort_id,
        StudentTrackSelection.status == "active"
    ).update({"status": "superseded"})

    db.add(StudentTrackSelection(
        student_id=current_user.id,
        cohort_id=cohort_id,
        track_id=target_track_id,
        specialization_id=spec_obj.id,
        status="active"
    ))
    db.commit()

    journey = _compute_track_journey(current_user.id, target_track_id, db, specialization_id=spec_obj.id)
    return {
        "message": f"Specialization set to {spec_obj.name}. All Sem 2–4 Common Core progress is preserved!",
        "data": journey
    }


@router.get("/{track_id}/specializations")
def list_track_specializations(
    track_id: str,
    branch: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Lists Sem 5-7 specializations under a track, including modules, roles, certifications, and tools."""
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    specs = db.query(Specialization).filter(
        Specialization.track_id == track_id,
        Specialization.status == "published"
    ).order_by(Specialization.display_order).all()

    out = []
    for sp in specs:
        mods = db.query(Module).filter(
            Module.track_id == track_id,
            Module.specialization_id == sp.id,
            Module.status == "published"
        ).order_by(Module.display_order).all()
        out.append(_specialization_dict(sp, mods, branch_code=branch))
    return {"data": out, "meta": {"total": len(out)}}


@router.get("/{track_id}")
def get_track_detail(
    track_id: str,
    specialization_id: Optional[str] = Query(None),
    branch: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Returns details for a specific track including Common Core (Sem 2-4) and Sem 5-7 Specializations."""
    track = db.query(Track).filter(Track.id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    modules = get_pathway_modules(track.id, specialization_id, db, branch_code=branch)
    return {
        "data": _track_dict(track, modules, db=db, branch_code=branch, active_spec_id=specialization_id)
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

    target_sem = payload.target_semester or ((payload.display_order or 1) + 1)
    new_mod = Module(
        track_id=track_id,
        specialization_id=payload.specialization_id,
        common_group=payload.common_group,
        branch_scope=json.dumps(payload.branch_scope or ["ALL"]),
        code=payload.code,
        title=payload.title,
        description=payload.description,
        stage=payload.stage or "Beginner",
        target_semester=target_sem,
        semester_label=payload.semester_label or f"Semester {target_sem}",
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
    if payload.specialization_id is not None: mod.specialization_id = payload.specialization_id
    if payload.common_group is not None: mod.common_group = payload.common_group
    if payload.branch_scope is not None: mod.branch_scope = json.dumps(payload.branch_scope)
    if payload.stage is not None: mod.stage = payload.stage
    if payload.target_semester is not None: mod.target_semester = payload.target_semester
    if payload.semester_label is not None: mod.semester_label = payload.semester_label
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
    is_checkpoint = bool(re.fullmatch(r"(cp_\d+|ex_lesson_\d+_\d+|p_\d+_tc_\d+|p_\d+_eval|practical_\d+)", payload.phase_key))
    if payload.phase_key not in valid_phases and not is_checkpoint:
        raise HTTPException(
            status_code=400,
            detail=f"phase_key must be one of {sorted(valid_phases)}, cp_<n>, ex_lesson_<n>_<m>, p_<n>_tc_<m>, or p_<n>_eval",
        )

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
    done_practicals = sum(1 for k, v in checklist.items() if v is True and (k.startswith("p_") or k.startswith("cp_")))
    phase_pct = max(done_phases * 10, min(40, round(done_practicals * 1.5)))  # Max 40% from study/practical checklist steps
    if prog.status not in ("completed", "evidence_submitted"):
        prog.status = "in_progress"
        prog.progress_percent = max(phase_pct, 5 if (done_phases > 0 or done_practicals > 0) else 0)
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


@router.get("/onboarding/ai-000")
def get_onboarding_ai_000(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns the Universal Pre-Sem 2 Onboarding Module AI-000 and student's completion/pledge status."""
    from app.seed_data import seed_v43_foundations
    seed_v43_foundations(db)
    mod = db.query(Module).filter(Module.id == "mod-onboard-00").first()
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == "mod-onboard-00"
    ).first()
    checklist = _parse_json_safe(getattr(prog, "checklist_state", "{}"), {}) if prog else {}
    return {
        "data": {
            "module": _module_dict(mod) if mod else None,
            "completed": bool(prog and prog.status == "completed"),
            "pledge_accepted": bool(checklist.get("integrity_pledge") and checklist.get("privacy_notice")),
            "quiz_score_last": prog.quiz_score_last if prog else None,
            "lessons": [
                {
                    "id": "ai000_l1",
                    "title": "Lesson 1 (20 min): Why AI Lies Confidently & How to Prompt Right",
                    "duration": "20 min",
                    "plain_summary": "LLMs do NOT 'know' facts — they guess the next plausible word like a fast autocomplete. That means AI can invent fake Python functions, wrong formulas, or fake court cases with 100% confidence (Hallucination).",
                    "analogy": "Samjho Asaan Bhasha Mein: Treat AI like an over-enthusiastic junior intern. Always give [Role + Input + Output Rules + Edge Case Check], then verify every fact yourself.",
                    "try_it_prompt": "Role: Senior Reviewer.\nTask: Check this snippet for edge cases (empty list, negative price, None value).\nRules: Output a 3-row table [Bug | Fix | Test Case]. Do NOT rewrite unrelated code.",
                    "key_takeaways": [
                        "Green Zone: Brainstorming, debugging hints, writing test cases, plain-English explanations.",
                        "Red Zone: Pasting unedited AI answers into exams/submissions or blaming AI for bugs you didn't test.",
                    ],
                    "video_url": "https://www.youtube.com/watch?v=QKqcAa9iOSQ",
                    "video_title": "Watch: How to Use Google AI Studio (First Prompt Walkthrough, 12m)",
                },
                {
                    "id": "ai000_l2",
                    "title": "Lesson 2 (20 min): Never Leak Passwords or Aadhaar (DPDP Privacy Rule)",
                    "duration": "20 min",
                    "plain_summary": "Under India's DPDP Act & basic cyber hygiene, NEVER paste real names, phone numbers, Aadhaar/PAN, college roll lists, or sk-/ghp_ API keys into public chatbots. Always replace real data with fake placeholders first.",
                    "analogy": "Samjho Asaan Bhasha Mein: Replace 'Aarav Sharma | +91-9876543210 | sk-live-987x' with '<USER_1> | <PHONE> | <API_KEY>' BEFORE hitting Send!",
                    "try_it_prompt": "# Redaction Drill — Replace before pasting into ChatGPT/Gemini:\nBad:  student = {'name': 'Priya Patel', 'aadhaar': '4123-5566-7788', 'api_key': 'ghp_Abc123RealSecret'}\nGood: student = {'name': '<STUDENT_A>', 'aadhaar': '<REDACTED_ID>', 'api_key': '<ENV_VAR_TOKEN>'}",
                    "key_takeaways": [
                        "Always keep secrets inside `.env` (never committed to GitHub or screenshots).",
                        "Never upload internal college marksheets, patient forms, or real customer CSVs to public free tools.",
                    ],
                },
                {
                    "id": "ai000_l3",
                    "title": "Lesson 3 (20 min): Zero-Install Cloud Labs & Passing Your First Proof",
                    "duration": "20 min",
                    "plain_summary": "Every module in this hub works even on a 4GB RAM laptop or college lab PC via Google Colab or GitHub Codespaces. When submitting proof, save 4 simple things: working link + prompt used + 1 mistake caught + real screenshot/output.",
                    "analogy": "Samjho Asaan Bhasha Mein: Click 'Open Google Colab' or 'GitHub Codespaces', run the starter file, catch 1 AI mistake, and share the link ('Anyone with link can view').",
                    "try_it_prompt": "# 30-Second Public Link Checklist:\n1. Google Colab / Drive -> Click Share -> 'Anyone with the link (Viewer)'.\n2. GitHub Repo -> Make repo Public so faculty and recruiters can open your link.\n3. Always run Check Before Submitting before clicking Submit!",
                    "key_takeaways": [
                        "If stuck for >10 minutes, click 'Stuck? 3-Step Hint' inside any lesson instead of copying random answers.",
                        "Pass score is 90% on this short AI-000 check (unlimited retries!) to unlock your Track.",
                    ],
                },
            ],
        }
    }


@router.post("/onboarding/ai-000/pledge")
def submit_ai_000_pledge(
    payload: OnboardingPledgeSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Records student acknowledgment of the DPDP Privacy Notice and Academic Integrity Pledge."""
    if not payload.privacy_notice_accepted or not payload.integrity_pledge_accepted:
        raise HTTPException(status_code=400, detail="Both Privacy Notice and Academic Integrity Pledge must be accepted.")
    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == "mod-onboard-00"
    ).first()
    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id="mod-onboard-00",
            status="in_progress",
            progress_percent=50,
            checklist_state="{}",
        )
        db.add(prog)
        db.flush()
    cl = _parse_json_safe(prog.checklist_state, {})
    cl["privacy_notice"] = True
    cl["integrity_pledge"] = True
    cl["preferred_language"] = payload.preferred_language
    prog.checklist_state = json.dumps(cl)
    prog.evidence_status = "submitted"
    db.commit()
    return {"message": "Privacy Notice & Academic Integrity Pledge recorded. AI-000 Onboarding Quiz unlocked (>=90% to pass).", "data": {"quiz_unlocked": True}}


@router.post("/modules/{module_id}/choice-slot")
def select_module_choice_slot(
    module_id: str,
    payload: ChoiceSlotSelectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Persists a student's selected tool inside a track-flavored equivalence_class choice_slot."""
    slots = MODULE_CHOICE_SLOTS.get(module_id, [])
    target_slot = next((s for s in slots if s["slot_id"] == payload.slot_id), None)
    if not target_slot:
        raise HTTPException(status_code=404, detail="Choice slot not found on this module")
    valid_tools = [o["tool"] for o in target_slot["options"]]
    if payload.chosen_tool not in valid_tools:
        raise HTTPException(status_code=400, detail=f"chosen_tool must be one of {valid_tools}")

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id
    ).first()
    if not prog:
        prog = StudentModuleProgress(student_id=current_user.id, module_id=module_id, status="in_progress")
        db.add(prog)
        db.flush()
    sel = _parse_json_safe(getattr(prog, "selected_choice_slots_json", "{}"), {})
    sel[payload.slot_id] = payload.chosen_tool
    prog.selected_choice_slots_json = json.dumps(sel)
    db.commit()
    return {"message": f"Selected '{payload.chosen_tool}' for {target_slot['slot_name']}.", "data": {"selected_choice_slots": sel}}


@router.get("/me/campus-proxy")
def get_my_campus_proxy_key(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns student's campus-managed CampusProxy virtual API key (no personal credit cards required)."""
    key_row = db.query(CampusProxyKey).filter(CampusProxyKey.student_id == current_user.id).first()
    if not key_row:
        key_row = CampusProxyKey(
            student_id=current_user.id,
            virtual_key_masked=f"cpk-jdcoem-{current_user.id[-4:]}-****",
            provider_route="gemini-free / groq / campus-ollama",
            token_budget=250000,
            tokens_used=0,
            is_active=True,
        )
        db.add(key_row)
        db.commit()
        db.refresh(key_row)
    return {
        "data": {
            "virtual_key_masked": key_row.virtual_key_masked,
            "provider_route": key_row.provider_route,
            "token_budget": key_row.token_budget,
            "tokens_used": key_row.tokens_used,
            "remaining_tokens": max(0, key_row.token_budget - key_row.tokens_used),
            "is_active": bool(key_row.is_active),
        }
    }


@router.post("/modules/{module_id}/hint-ladder")
def get_socratic_hint_ladder(
    module_id: str,
    payload: HintLadderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """3-Step Hint Ladder Socratic AI Tutor: guides students progressively without giving away final answers."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    rm = _resolve_roadmap(mod)
    lessons = rm.get("guided_course", {}).get("lessons", [])
    lesson = next((l for l in lessons if l.get("id") == payload.lesson_id), lessons[0] if lessons else {})
    tl = (lesson.get("integrated_tools") or [{}])[0] if lesson else {}
    tname = tl.get("tool_name") or lesson.get("title") or mod.title
    pitfall = (
        tl.get("pitfall_to_avoid")
        or lesson.get("part_b_lab", {}).get("pitfall_to_avoid")
        or rm.get("case_study", {}).get("pitfalls_resolved")
        or "Check boundary conditions, unit conversions, and schema validation."
    )
    zero_opt = tl.get("zero_install_option") or ""
    worked = (tl.get("worked_example") or "")[:180].strip()
    hints = {
        1: f"Hint 1 — Understand Simply ({tname}): Read the task goal first: what 1 input or edge case fails right now in {lesson.get('title', mod.title)}? {(zero_opt if zero_opt else 'If local install feels heavy, use Google Colab or GitHub Codespaces.')}",
        2: f"Hint 2 — Avoid the Classic Trap: Watch out for this specific mistake -> {pitfall}. Try testing 1 invalid/empty/negative input before accepting AI output.",
        3: f"Hint 3 — Exact Next Step: Copy & run this starter pattern inside {tname}: `{worked or 'Inspect the starter file, run baseline once, fix 1 edge case, and save a screenshot/link.'}` — then test with Check Before Submitting!",
    }
    return {
        "data": {
            "module_code": mod.code,
            "lesson_id": payload.lesson_id,
            "step": payload.step,
            "hint": hints.get(payload.step, hints[1]),
            "next_step": min(3, payload.step + 1) if payload.step < 3 else None,
        }
    }


@router.post("/switch-preview")
def preview_cross_track_switch(
    target_track_id: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Evaluates Cross-Track Switching Matrix & Test-Out Catch-Up Lane (max 2 catch-up modules/semester)."""
    sel = db.query(StudentTrackSelection).filter(StudentTrackSelection.student_id == current_user.id).first()
    source_track_id = sel.track_id if sel else "trk-01"
    target_track = db.query(Track).filter(Track.id == target_track_id).first()
    if not target_track:
        raise HTTPException(status_code=404, detail="Target track not found")

    same_computing = source_track_id in COMPUTING_TRACK_IDS and target_track_id in COMPUTING_TRACK_IDS
    same_eng = source_track_id == "trk-04" and target_track_id == "trk-04"
    if same_computing or same_eng:
        carry_pct = 100
        catch_up_modules = []
        route = "Direct 100% Sem 2-4 Common Core Carry-Over"
    else:
        carry_pct = 40
        target_mods = get_common_core_modules(target_track_id, db)
        completed_ids = {
            r.module_id for r in db.query(StudentModuleProgress).filter(
                StudentModuleProgress.student_id == current_user.id,
                StudentModuleProgress.status == "completed"
            ).all()
        }
        missing = [m for m in target_mods if m.id not in completed_ids]
        catch_up_modules = [{"module_id": m.id, "code": m.code, "title": m.title} for m in missing[:2]]
        route = "Test-Out Catch-Up Lane (Module Exam + 1 Capstone PoW; max 2 catch-up modules/sem)"

    sem = getattr(current_user, "current_semester", 3) or 3
    return {
        "data": {
            "source_track_id": source_track_id,
            "target_track_id": target_track_id,
            "target_track_name": target_track.name,
            "unrestricted_switch_allowed": sem <= 4,
            "requires_academic_office_approval": sem >= 5,
            "ai_000_carries_over": True,
            "common_core_carry_over_percent": carry_pct,
            "catch_up_route": route,
            "catch_up_modules": catch_up_modules,
        }
    }


@router.get("/modules/{module_id}/lessons/{lesson_id}/quiz")
def get_lesson_mastery_quiz(
    module_id: str,
    lesson_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Returns the 5-question server-graded mastery quiz for a specific lesson (options shuffled, answers stripped)."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    sel = db.query(StudentTrackSelection).filter(StudentTrackSelection.student_id == current_user.id).first()
    effective_track_id = sel.track_id if (sel and getattr(mod, "common_group", None)) else mod.track_id
    rm = _resolve_roadmap(mod, track_id=effective_track_id)
    lessons = rm.get("guided_course", {}).get("lessons", [])
    lesson = next((l for l in lessons if l.get("id") == lesson_id), None)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    raw_qs = get_lesson_quiz_questions(mod.id, mod.code, mod.title, effective_track_id, lesson)
    public_qs = []
    for q in raw_qs:
        opts = list(q["options"])
        random.shuffle(opts)
        public_qs.append({
            "id": q["id"],
            "question": q["question"],
            "options": opts,
        })

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id,
    ).first()
    cl = _parse_json_safe(getattr(prog, "checklist_state", None), {}) if prog else {}
    prev = (cl.get("lesson_quizzes") or {}).get(lesson_id)

    total_marks = len(public_qs) * 4
    passing_marks = round(total_marks * 0.8)
    return {
        "data": {
            "module_id": mod.id,
            "module_code": mod.code,
            "lesson_id": lesson_id,
            "lesson_title": lesson.get("title", ""),
            "passing_score_percent": 80,
            "marks_per_question": 4,
            "total_marks": total_marks,
            "passing_marks": passing_marks,
            "question_count": len(public_qs),
            "questions": public_qs,
            "previous_result": prev,
        }
    }


@router.post("/modules/{module_id}/lessons/{lesson_id}/quiz-submit")
def submit_lesson_mastery_quiz(
    module_id: str,
    lesson_id: str,
    payload: LessonQuizSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Grades a per-lesson mastery quiz server-side, persists pass state in checklist_state, and returns explanations."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")
    sel = db.query(StudentTrackSelection).filter(StudentTrackSelection.student_id == current_user.id).first()
    effective_track_id = sel.track_id if (sel and getattr(mod, "common_group", None)) else mod.track_id
    rm = _resolve_roadmap(mod, track_id=effective_track_id)
    lessons = rm.get("guided_course", {}).get("lessons", [])
    lesson = next((l for l in lessons if l.get("id") == lesson_id), None)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    raw_qs = get_lesson_quiz_questions(mod.id, mod.code, mod.title, effective_track_id, lesson)
    total = len(raw_qs)
    correct_count = 0
    results = []
    for q in raw_qs:
        selected = (payload.answers or {}).get(q["id"], "")
        is_ok = (selected == q["correct_answer"])
        if is_ok:
            correct_count += 1
        results.append({
            "id": q["id"],
            "question": q["question"],
            "selected_answer": selected,
            "correct_answer": q["correct_answer"],
            "is_correct": is_ok,
            "explanation": q["explanation"],
        })

    score_percent = round((correct_count / max(total, 1)) * 100)
    passed = score_percent >= 80

    prog = db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == current_user.id,
        StudentModuleProgress.module_id == module_id,
    ).first()
    if not prog:
        prog = StudentModuleProgress(
            student_id=current_user.id,
            module_id=module_id,
            status="in_progress",
            progress_percent=0,
            checklist_state="{}",
        )
        db.add(prog)
        db.flush()

    cl = _parse_json_safe(getattr(prog, "checklist_state", None), {})
    lq_map = dict(cl.get("lesson_quizzes") or {})
    prev_entry = lq_map.get(lesson_id) or {}
    attempts = int(prev_entry.get("attempts", 0)) + 1
    best_score = max(int(prev_entry.get("score_percent", 0)), score_percent)
    was_passed = bool(prev_entry.get("passed")) or passed

    total_marks = total * 4
    earned_marks = correct_count * 4
    best_marks = round((best_score * total_marks) / 100)
    lq_map[lesson_id] = {
        "passed": was_passed,
        "score_percent": best_score,
        "last_score_percent": score_percent,
        "earned_marks": earned_marks,
        "best_marks": best_marks,
        "total_marks": total_marks,
        "passing_marks": round(total_marks * 0.8),
        "marks_per_question": 4,
        "correct_count": correct_count,
        "total": total,
        "attempts": attempts,
    }
    cl["lesson_quizzes"] = lq_map

    if passed:
        cp_id = (lesson.get("hands_on_checkpoint") or {}).get("id")
        if cp_id:
            cl[cp_id] = True

    prog.checklist_state = json.dumps(cl)
    if prog.status == "not_started":
        prog.status = "in_progress"
    if (prog.progress_percent or 0) < 35 and passed:
        done_cps = sum(1 for l in lessons if cl.get((l.get("hands_on_checkpoint") or {}).get("id", "")))
        prog.progress_percent = min(50, round((done_cps / max(len(lessons), 1)) * 50))
    db.commit()

    return {
        "data": {
            "module_id": module_id,
            "lesson_id": lesson_id,
            "passed": passed,
            "score_percent": score_percent,
            "earned_marks": earned_marks,
            "best_marks": best_marks,
            "total_marks": total_marks,
            "passing_marks": round(total_marks * 0.8),
            "marks_per_question": 4,
            "correct_count": correct_count,
            "total": total,
            "passing_score_percent": 80,
            "attempts": attempts,
            "results": results,
            "checklist_state": cl,
        }
    }
