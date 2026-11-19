"""
Student Project Selection & Lifecycle Router.
Enforces:
- One mandatory individual project per student per semester
- Semester 8 has no mandatory Hub project (internship only)
- Semester minimum difficulty level (Sem 3->1, 4->2, 5->3, 6->4, 7->5)
- Selection cutoff lock (post-cutoff switch requires approved exception)
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    StudentProject, ProjectKit, Cohort, ProjectSwitchRequest,
    LearningPlan, LearningTask, User
)
from app.schemas import StudentProjectSelect, ProjectSwitchCreate, ProjectSwitchDecision
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_STUDENT, ROLE_FACULTY_ASSESSOR, ROLE_HUB_COORDINATOR, ROLE_TIL_ADMIN
)

router = APIRouter(prefix="/api/v1/student-projects", tags=["Student Projects"])

@router.get("/current")
def get_my_current_project(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns the student's active mandatory project, linked kit, and status."""
    project = db.query(StudentProject).filter(
        StudentProject.student_id == current_user.id,
        StudentProject.mandatory == True,
        StudentProject.status.in_(["active", "at_risk"])
    ).first()

    if not project:
        return {"data": None, "message": "No active project selected for current cohort."}

    kit = project.project_kit
    return {
        "data": {
            "id": project.id,
            "title": project.title,
            "mandatory": project.mandatory,
            "difficulty_level": project.difficulty_level,
            "status": project.status,
            "selected_at": project.selected_at.isoformat(),
            "missed_milestones_count": project.missed_milestones_count,
            "project_kit": {
                "id": kit.id,
                "title": kit.title,
                "domain": kit.domain,
                "beneficiary": kit.beneficiary,
                "problem_statement": kit.problem_statement,
                "success_metric": kit.success_metric,
                "difficulty_level": kit.difficulty_level,
                "recommended_tools": kit.recommended_tools,
                "source_url": kit.source_url,
                "license": kit.license
            } if kit else None
        }
    }

@router.post("", status_code=status.HTTP_201_CREATED)
def select_project(
    payload: StudentProjectSelect,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Selects one mandatory individual project for active cohort.
    Enforces non-negotiable rules:
    - 409 Conflict if student already has an active mandatory project in this cohort
    - Semester 8 is exempt (no mandatory Hub project)
    - Enforces semester minimum difficulty level (e.g. Sem 4 requires level >= 2)
    """
    cohort = db.query(Cohort).filter(Cohort.id == payload.cohort_id).first()
    if not cohort:
        raise HTTPException(status_code=404, detail="Cohort not found")

    # SEM-01: Semester 8 check
    if cohort.semester_number == 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Semester 8 is internship-only. No mandatory Hub project is required or permitted."
        )

    # PROJ-02: Check duplicate mandatory project in same cohort
    existing = db.query(StudentProject).filter(
        StudentProject.student_id == current_user.id,
        StudentProject.cohort_id == payload.cohort_id,
        StudentProject.mandatory == True,
        StudentProject.status.in_(["active", "at_risk"])
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student already has an active mandatory project in this cohort. Only one mandatory project is allowed."
        )

    kit = db.query(ProjectKit).filter(ProjectKit.id == payload.project_kit_id).first()
    if not kit:
        raise HTTPException(status_code=404, detail="Project kit not found")

    # Difficulty level enforcement
    if kit.difficulty_level < cohort.min_difficulty_level:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Difficulty Level Mismatch: Selected project is Level {kit.difficulty_level}, but Semester {cohort.semester_number} requires minimum Level {cohort.min_difficulty_level}."
        )

    project = StudentProject(
        student_id=current_user.id,
        cohort_id=payload.cohort_id,
        project_kit_id=kit.id,
        title=kit.title,
        mandatory=payload.mandatory,
        difficulty_level=kit.difficulty_level,
        status="active",
        selected_at=datetime.utcnow()
    )
    db.add(project)
    db.flush()

    # Generate initial rolling 4-week learning plan
    plan = LearningPlan(
        student_project_id=project.id,
        version=1,
        horizon_weeks=4,
        status="active"
    )
    db.add(plan)
    db.flush()

    # Add initial rolling tasks
    initial_tasks = [
        (1, "Literature & Requirements Review", "Analyze project kit beneficiary needs, review source license, and define test metrics.", kit.source_url),
        (2, "AI Tool Setup & Prompting Baseline", f"Set up recommended tools ({kit.recommended_tools}) and perform initial exploratory prototyping.", None),
        (3, "Core Logic Architecture & Scaffolding", "Implement functional skeleton with modular interfaces and mock inputs.", None),
        (4, "Milestone 1 Demonstration Preparation", "Assemble requirements document, plan, and initial proof-of-concept evidence.", None),
    ]
    for week, title, desc, url in initial_tasks:
        task = LearningTask(
            plan_id=plan.id,
            week_number=week,
            title=title,
            description=desc,
            resource_url=url,
            is_optional=True,
            status="pending"
        )
        db.add(task)

    db.commit()

    log_audit_event(db, current_user.id, "PROJECT_SELECTED", "student_projects", project.id, {"kit_title": kit.title})

    return {
        "data": {
            "id": project.id,
            "status": project.status,
            "title": project.title,
            "difficulty_level": project.difficulty_level,
            "selected_at": project.selected_at.isoformat()
        }
    }

@router.post("/{project_id}/switch-requests")
def request_project_switch(
    project_id: str,
    payload: ProjectSwitchCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Requests a project switch.
    Enforces cutoff window: If after cohort selection cutoff date, requires approved exception.
    """
    project = db.query(StudentProject).filter(StudentProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Student project not found")

    if project.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot request switch for another student's project.")

    cohort = db.query(Cohort).filter(Cohort.id == project.cohort_id).first()
    now = datetime.utcnow()
    is_post_cutoff = now > cohort.selection_cutoff_date

    # PROJ-04: Post-cutoff without authorized exception
    if is_post_cutoff and not project.approved_exception_id:
        # Check if they are filing an exception request
        req = ProjectSwitchRequest(
            student_project_id=project.id,
            target_project_kit_id=payload.target_project_kit_id,
            reason=payload.reason,
            is_post_cutoff=True,
            status="pending"
        )
        db.add(req)
        db.commit()
        return {
            "data": {
                "id": req.id,
                "status": "pending_faculty_exception",
                "message": "Selection window has closed. Your switch request has been routed to Faculty for infeasibility exception review."
            }
        }

    # Within cutoff window: allow switch directly
    target_kit = db.query(ProjectKit).filter(ProjectKit.id == payload.target_project_kit_id).first()
    if not target_kit:
        raise HTTPException(status_code=404, detail="Target project kit not found")

    project.project_kit_id = target_kit.id
    project.title = target_kit.title
    project.difficulty_level = target_kit.difficulty_level
    db.commit()

    log_audit_event(db, current_user.id, "PROJECT_SWITCHED", "student_projects", project.id, {"new_kit": target_kit.title})

    return {
        "data": {
            "id": project.id,
            "title": project.title,
            "status": project.status,
            "message": "Project switched successfully within selection window."
        }
    }

@router.post("/switch-requests/{request_id}/decision")
def decide_project_switch(
    request_id: str,
    payload: ProjectSwitchDecision,
    current_user: User = Depends(require_role([ROLE_FACULTY_ASSESSOR, ROLE_HUB_COORDINATOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """Faculty or Coordinator decides post-cutoff project switch exception."""
    req = db.query(ProjectSwitchRequest).filter(ProjectSwitchRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Switch request not found")

    req.status = payload.decision
    req.decided_by = current_user.id
    req.decided_at = datetime.utcnow()
    req.decision_notes = payload.decision_notes

    if payload.decision == "approved":
        project = db.query(StudentProject).filter(StudentProject.id == req.student_project_id).first()
        target_kit = db.query(ProjectKit).filter(ProjectKit.id == req.target_project_kit_id).first()
        if project and target_kit:
            project.project_kit_id = target_kit.id
            project.title = target_kit.title
            project.difficulty_level = target_kit.difficulty_level
            project.approved_exception_id = req.id

    db.commit()
    log_audit_event(db, current_user.id, "PROJECT_SWITCH_DECISION", "project_switch_requests", req.id, {"decision": payload.decision})
    return {"data": {"id": req.id, "status": req.status, "message": f"Switch request {payload.decision}."}}
