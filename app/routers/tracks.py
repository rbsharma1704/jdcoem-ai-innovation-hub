"""
Tracks & Modules Router.
Implements the 6 centrally curated, published, versioned learning tracks.
Modules are ordered and browseable in any order.
Official pathways cannot be edited by students or routine faculty.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Track, Module, User
from app.security import get_current_user, require_role, ROLE_TIL_ADMIN

router = APIRouter(prefix="/api/v1/tracks", tags=["Learning Tracks & Modules"])

@router.get("")
def list_tracks(db: Session = Depends(get_db)):
    """Returns the six centrally curated, published learning tracks."""
    tracks = db.query(Track).filter(Track.status == "published").all()
    results = []
    for t in tracks:
        modules = db.query(Module).filter(
            Module.track_id == t.id,
            Module.status == "published"
        ).order_by(Module.display_order).all()

        results.append({
            "id": t.id,
            "name": t.name,
            "code": t.code,
            "description": t.description,
            "version": t.version,
            "status": t.status,
            "module_count": len(modules),
            "modules": [
                {
                    "id": m.id,
                    "code": m.code,
                    "title": m.title,
                    "description": m.description,
                    "learning_outcomes": m.learning_outcomes,
                    "exercise_instructions": m.exercise_instructions,
                    "evidence_requirements": m.evidence_requirements,
                    "display_order": m.display_order,
                    "version": m.version,
                    "status": m.status
                }
                for m in modules
            ]
        })
    return {"data": results, "meta": {"total": len(results)}}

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
        "data": {
            "id": track.id,
            "name": track.name,
            "code": track.code,
            "description": track.description,
            "version": track.version,
            "status": track.status,
            "modules": [
                {
                    "id": m.id,
                    "code": m.code,
                    "title": m.title,
                    "description": m.description,
                    "learning_outcomes": m.learning_outcomes,
                    "exercise_instructions": m.exercise_instructions,
                    "evidence_requirements": m.evidence_requirements,
                    "display_order": m.display_order,
                    "version": m.version,
                    "status": m.status
                }
                for m in modules
            ]
        }
    }

@router.post("")
def create_track(
    current_user: User = Depends(require_role([ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Enforces change control rule #1: Only TIL Platform Administrator can publish/version tracks.
    Routine editing or dynamic student generation of official pathways is blocked.
    """
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Official learning tracks are centrally fixed (exactly six tracks) and cannot be dynamically modified."
    )
