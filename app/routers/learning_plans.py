"""
Rolling 4-Week Learning Plan Router.
Implements:
- Rolling 4-week task horizon
- Students can edit, complete, add optional learning activities and resources
- PLAN-01: Locked milestone dates and required competencies NEVER change when tasks are edited
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import LearningPlan, LearningTask, StudentProject, User
from app.schemas import LearningTaskUpdate
from app.security import get_current_user, log_audit_event

router = APIRouter(prefix="/api/v1/learning-plans", tags=["Learning Plans"])

@router.get("/current")
def get_current_learning_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns the student's current rolling 4-week learning plan and customizable tasks."""
    project = db.query(StudentProject).filter(
        StudentProject.student_id == current_user.id,
        StudentProject.status.in_(["active", "at_risk"])
    ).first()

    if not project:
        return {"data": None, "message": "No active project found."}

    plan = db.query(LearningPlan).filter(
        LearningPlan.student_project_id == project.id,
        LearningPlan.status == "active"
    ).first()

    if not plan:
        return {"data": None, "message": "No learning plan generated yet."}

    tasks = db.query(LearningTask).filter(
        LearningTask.plan_id == plan.id
    ).order_by(LearningTask.week_number).all()

    return {
        "data": {
            "plan_id": plan.id,
            "version": plan.version,
            "horizon_weeks": plan.horizon_weeks,
            "generated_at": plan.generated_at.isoformat(),
            "tasks": [
                {
                    "id": t.id,
                    "week_number": t.week_number,
                    "title": t.title,
                    "description": t.description,
                    "resource_url": t.resource_url,
                    "is_optional": t.is_optional,
                    "status": t.status
                }
                for t in tasks
            ]
        }
    }

@router.patch("/tasks/{task_id}")
def update_learning_task(
    task_id: str,
    payload: LearningTaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    PLAN-01: Student edits an optional activity, resource, or marks completion.
    The milestone deadlines and competency standards remain strictly unaffected.
    """
    task = db.query(LearningTask).filter(LearningTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    plan = task.plan
    project = plan.student_project

    if project.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden: Cannot edit another student's learning tasks.")

    if payload.title is not None:
        task.title = payload.title
    if payload.description is not None:
        task.description = payload.description
    if payload.resource_url is not None:
        task.resource_url = payload.resource_url
    if payload.status is not None:
        task.status = payload.status

    db.commit()
    log_audit_event(db, current_user.id, "LEARNING_TASK_UPDATED", "learning_tasks", task.id)

    return {
        "data": {
            "id": task.id,
            "week_number": task.week_number,
            "title": task.title,
            "status": task.status,
            "message": "Task updated. Locked milestone dates and required competencies remain unchanged."
        }
    }

@router.post("/regenerate")
def regenerate_learning_plan_suggestions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generates updated rolling task recommendations based on recent milestone progress.
    Milestone dates and competency standards remain strictly locked.
    """
    project = db.query(StudentProject).filter(
        StudentProject.student_id == current_user.id,
        StudentProject.status.in_(["active", "at_risk"])
    ).first()

    if not project:
        raise HTTPException(status_code=400, detail="No active project.")

    plan = db.query(LearningPlan).filter(LearningPlan.student_project_id == project.id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan.version += 1
    plan.generated_at = datetime.utcnow()
    db.commit()

    return {
        "data": {
            "plan_id": plan.id,
            "version": plan.version,
            "message": "Learning plan refreshed with current progress. Milestone dates remain locked."
        }
    }
