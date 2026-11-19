"""
Student Club Console Router.
Provides operational task management for Club Members:
- Project Bank lead sourcing
- Peer technical support
- Event coordination & rosters
- Handover documentation
STRICT POLICY: Club members have zero access to student grades, private submissions, or confidential assessment notes.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ClubTask, User
from app.schemas import ClubTaskCreate
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR
)

router = APIRouter(prefix="/api/v1/club", tags=["Student Club Console"])

@router.get("/tasks")
def list_club_tasks(
    team: Optional[str] = Query(None, description="Filter by team: project_bank, technical_support, student_support, events"),
    current_user: User = Depends(require_role([ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR])),
    db: Session = Depends(get_db)
):
    """
    Returns non-sensitive operational task board for student club.
    Does not contain any private student grades or submissions.
    """
    query = db.query(ClubTask)
    if team:
        query = query.filter(ClubTask.team == team)
    tasks = query.all()

    results = []
    for t in tasks:
        assignee = db.query(User).filter(User.id == t.assigned_to).first() if t.assigned_to else None
        results.append({
            "id": t.id,
            "team": t.team,
            "title": t.title,
            "description": t.description,
            "status": t.status,
            "assigned_to": assignee.display_name if assignee else "Unassigned",
            "created_at": t.created_at.isoformat()
        })

    return {"data": results, "meta": {"total": len(results)}}

@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_club_task(
    payload: ClubTaskCreate,
    current_user: User = Depends(require_role([ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """Creates a new operational task for the student club."""
    task = ClubTask(
        team=payload.team,
        title=payload.title,
        description=payload.description,
        status="todo",
        assigned_to=current_user.id
    )
    db.add(task)
    db.commit()

    log_audit_event(db, current_user.id, "CLUB_TASK_CREATED", "club_tasks", task.id, {"team": task.team})
    return {"data": {"id": task.id, "status": task.status, "message": "Task added to club board."}}

@router.patch("/tasks/{task_id}")
def update_club_task_status(
    task_id: str,
    status_update: str = Query(..., pattern="^(todo|in_progress|completed)$"),
    current_user: User = Depends(require_role([ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """Updates operational task status on the club board."""
    task = db.query(ClubTask).filter(ClubTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = status_update
    db.commit()

    log_audit_event(db, current_user.id, "CLUB_TASK_UPDATED", "club_tasks", task.id, {"status": status_update})
    return {"data": {"id": task.id, "status": task.status, "message": "Club task updated."}}
