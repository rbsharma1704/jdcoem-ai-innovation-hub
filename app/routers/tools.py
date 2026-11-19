"""
Curated AI Tool Library Router.
Maintains curated catalog of 87 AI tools grouped by learning track,
subtopics, course outcomes, and learning resources.
"""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ToolCatalog

router = APIRouter(prefix="/api/v1/tools", tags=["AI Tool Library"])


def _tool_dict(t: ToolCatalog) -> dict:
    """Serialize a ToolCatalog ORM object including learning_resources."""
    resources = []
    if hasattr(t, "learning_resources") and t.learning_resources:
        try:
            resources = json.loads(t.learning_resources)
        except Exception:
            resources = []
    return {
        "id": t.id,
        "name": t.name,
        "category": t.category,
        "description": t.description,
        "access_tier": t.access_tier,
        "license_status": t.license_status,
        "privacy_review_status": t.privacy_review_status,
        "suggested_practice": t.suggested_practice,
        "documentation_url": t.documentation_url,
        "track_id": getattr(t, "track_id", None),
        "track_name": getattr(t, "track_name", None),
        "subtopic": getattr(t, "subtopic", None),
        "course_outcomes": getattr(t, "course_outcomes", None),
        "learning_resources": resources
    }


@router.get("")
def list_tools(
    category: Optional[str] = Query(None, description="Filter by category: Code, Data, Creative, Agent, Research, Business, Audio, Engineering"),
    track_id: Optional[str] = Query(None, description="Filter by track ID (e.g. trk-01, trk-02, trk-foundation)"),
    subtopic: Optional[str] = Query(None, description="Filter by subtopic name"),
    tier: Optional[str] = Query(None, description="Filter by tier: Free, Freemium, Academic License"),
    search: Optional[str] = Query(None, description="Search tool name, description, or subtopic"),
    db: Session = Depends(get_db)
):
    """Returns curated AI Tool Library with category, track grouping, subtopic, and course outcomes."""
    query = db.query(ToolCatalog).filter(ToolCatalog.status == "published")
    
    if track_id:
        query = query.filter(ToolCatalog.track_id == track_id)
    if subtopic:
        query = query.filter(ToolCatalog.subtopic.ilike(f"%{subtopic}%"))
    if category:
        query = query.filter(ToolCatalog.category.ilike(f"%{category}%"))
    if tier:
        query = query.filter(ToolCatalog.access_tier.ilike(f"%{tier}%"))
    if search:
        query = query.filter(
            (ToolCatalog.name.ilike(f"%{search}%")) |
            (ToolCatalog.description.ilike(f"%{search}%")) |
            (ToolCatalog.subtopic.ilike(f"%{search}%")) |
            (ToolCatalog.track_name.ilike(f"%{search}%"))
        )

    tools = query.all()
    results = [_tool_dict(t) for t in tools]
    return {"data": results, "meta": {"total": len(results)}}


@router.get("/{tool_id}")
def get_tool_detail(tool_id: str, db: Session = Depends(get_db)):
    """Returns detailed guidance, suggested practice, subtopic, course outcomes, and resources for a tool."""
    tool = db.query(ToolCatalog).filter(ToolCatalog.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return {"data": _tool_dict(tool)}
