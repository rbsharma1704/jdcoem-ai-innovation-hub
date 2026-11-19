"""
Curated AI Tool Library Router.
Maintains curated pilot catalog of 20–25 AI tools across categories.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ToolCatalog

router = APIRouter(prefix="/api/v1/tools", tags=["AI Tool Library"])

@router.get("")
def list_tools(
    category: Optional[str] = Query(None, description="Filter by category: Code, Data, Creative, Agent, Research, Business"),
    tier: Optional[str] = Query(None, description="Filter by tier: Free, Freemium, Academic License"),
    search: Optional[str] = Query(None, description="Search tool name or description"),
    db: Session = Depends(get_db)
):
    """Returns curated AI Tool Library with category and access status."""
    query = db.query(ToolCatalog).filter(ToolCatalog.status == "published")
    
    if category:
        query = query.filter(ToolCatalog.category.ilike(f"%{category}%"))
    if tier:
        query = query.filter(ToolCatalog.access_tier.ilike(f"%{tier}%"))
    if search:
        query = query.filter(
            (ToolCatalog.name.ilike(f"%{search}%")) |
            (ToolCatalog.description.ilike(f"%{search}%"))
        )

    tools = query.all()
    results = [
        {
            "id": t.id,
            "name": t.name,
            "category": t.category,
            "description": t.description,
            "access_tier": t.access_tier,
            "license_status": t.license_status,
            "privacy_review_status": t.privacy_review_status,
            "suggested_practice": t.suggested_practice,
            "documentation_url": t.documentation_url
        }
        for t in tools
    ]
    return {"data": results, "meta": {"total": len(results)}}

@router.get("/{tool_id}")
def get_tool_detail(tool_id: str, db: Session = Depends(get_db)):
    """Returns detailed guidance, suggested practice, and privacy status for a tool."""
    tool = db.query(ToolCatalog).filter(ToolCatalog.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return {
        "data": {
            "id": tool.id,
            "name": tool.name,
            "category": tool.category,
            "description": tool.description,
            "access_tier": tool.access_tier,
            "license_status": tool.license_status,
            "privacy_review_status": tool.privacy_review_status,
            "suggested_practice": tool.suggested_practice,
            "documentation_url": tool.documentation_url
        }
    }
