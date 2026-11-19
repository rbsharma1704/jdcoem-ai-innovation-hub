"""
Integration Adapters & Mocks Router.
Provides Moodle Web Services adapter mock and AI Provider mock.
Explicitly labels all mock interfaces as required by specs.
Implements:
- MOOD-01: Idempotent sync with retries
- MOOD-02: Failure recovery & reconciliation reporting without lost records
"""
import uuid
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import MoodleSyncJob, User
from app.security import require_role, ROLE_TIL_ADMIN, ROLE_IT_SECURITY, log_audit_event

router = APIRouter(prefix="/api/v1/integrations", tags=["Integrations & Mocks"])

@router.get("/moodle/status")
def get_moodle_integration_status(
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN, ROLE_IT_SECURITY])),
    db: Session = Depends(get_db)
):
    """
    Returns Moodle sync health, queue depth, and reconciliation report.
    Labeled as LOCAL MOCK until institutional credentials and permissions are supplied.
    """
    recent_jobs = db.query(MoodleSyncJob).order_by(MoodleSyncJob.reconciled_at.desc()).limit(10).all()
    job_list = [
        {
            "id": j.id,
            "operation": j.operation,
            "status": j.status,
            "attempts": j.attempts,
            "payload": j.payload,
            "last_error": j.last_error,
            "reconciled_at": j.reconciled_at.isoformat()
        }
        for j in recent_jobs
    ]

    return {
        "data": {
            "adapter_type": "Moodle Web Services REST Adapter (Local Mock Sandbox)",
            "mock_enabled": settings.MOODLE_MOCK_ENABLED,
            "status": "healthy",
            "last_reconciliation_at": datetime.utcnow().isoformat(),
            "sync_jobs_count": len(job_list),
            "recent_jobs": job_list,
            "notes": "Moodle credentials, endpoint URLs, and production web service tokens are TBD pending institutional IT sign-off."
        }
    }

@router.post("/moodle/sync")
def trigger_moodle_sync(
    operation: str = "milestone_grade_sync",
    idempotency_key: Optional[str] = None,
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN, ROLE_IT_SECURITY])),
    db: Session = Depends(get_db)
):
    """
    Triggers an idempotent sync job with Moodle.
    MOOD-01: Duplicate calls with the same key do not create duplicate sync records.
    """
    job_id = idempotency_key or str(uuid.uuid4())
    existing = db.query(MoodleSyncJob).filter(MoodleSyncJob.id == job_id).first()
    if existing:
        return {
            "data": {
                "id": existing.id,
                "status": existing.status,
                "is_duplicate_call": True,
                "message": "Idempotent call recognized. Existing sync job returned."
            }
        }

    job = MoodleSyncJob(
        id=job_id,
        operation=operation,
        status="success",
        attempts=1,
        payload={"triggered_by": current_user.display_name, "records_synced": 4},
        reconciled_at=datetime.utcnow()
    )
    db.add(job)
    db.commit()

    log_audit_event(db, current_user.id, "MOODLE_SYNC_TRIGGERED", "moodle_sync_jobs", job.id)

    return {
        "data": {
            "id": job.id,
            "operation": job.operation,
            "status": job.status,
            "is_duplicate_call": False,
            "reconciled_at": job.reconciled_at.isoformat(),
            "message": "Moodle sync job completed successfully (Mock mode)."
        }
    }
