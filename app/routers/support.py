"""
Support Ticketing & Help Desk Router.
Handles peer support triage, technical issues, and faculty escalations.
"""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SupportTicket, User
from app.schemas import SupportTicketCreate
from app.security import get_current_user, log_audit_event

router = APIRouter(prefix="/api/v1/support", tags=["Support & Help Desk"])

@router.get("")
def list_support_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Returns support tickets. Students see their own; staff see assigned queue."""
    user_roles = [r.role for r in current_user.roles]
    is_staff = any(r in ["FACULTY_ASSESSOR", "CLUB_MEMBER", "CLUB_LEAD", "TIL_ADMIN", "HUB_COORDINATOR"] for r in user_roles)

    query = db.query(SupportTicket)
    if not is_staff:
        query = query.filter(SupportTicket.student_id == current_user.id)

    tickets = query.order_by(SupportTicket.created_at.desc()).all()
    results = [
        {
            "id": t.id,
            "student_id": t.student_id,
            "category": t.category,
            "subject": t.subject,
            "message": t.message,
            "status": t.status,
            "assigned_team": t.assigned_team,
            "resolution": t.resolution,
            "created_at": t.created_at.isoformat()
        }
        for t in tickets
    ]
    return {"data": results, "meta": {"total": len(results)}}

@router.post("", status_code=status.HTTP_201_CREATED)
def create_support_ticket(
    payload: SupportTicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Creates a new help desk support ticket."""
    ticket = SupportTicket(
        student_id=current_user.id,
        category=payload.category,
        subject=payload.subject,
        message=payload.message,
        status="open",
        assigned_team="student_support" if payload.category in ["technical", "access"] else "academic_faculty"
    )
    db.add(ticket)
    db.commit()

    log_audit_event(db, current_user.id, "SUPPORT_TICKET_CREATED", "support_tickets", ticket.id, {"category": ticket.category})
    return {"data": {"id": ticket.id, "status": ticket.status, "message": "Support ticket created and routed to support team."}}

@router.patch("/{ticket_id}/resolve")
def resolve_support_ticket(
    ticket_id: str,
    resolution: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Resolves a support ticket."""
    ticket = db.query(SupportTicket).filter(SupportTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Support ticket not found")

    ticket.status = "resolved"
    ticket.resolution = resolution
    db.commit()

    log_audit_event(db, current_user.id, "SUPPORT_TICKET_RESOLVED", "support_tickets", ticket.id)
    return {"data": {"id": ticket.id, "status": ticket.status, "message": "Ticket resolved."}}
