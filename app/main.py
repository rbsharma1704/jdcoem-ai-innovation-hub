"""
Main Application Entry Point for AI Innovation Hub.
Integrates all routers, mounts static assets and secure uploads,
and provides the unified responsive web application.
"""
import os
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers.portfolio import render_public_portfolio_page, render_public_resume_page
from app.database import engine, Base, get_db, ensure_schema_columns
from sqlalchemy.orm import Session
from app.seed_data import seed_database
from app.routers import (
    auth, tracks, tools, foundation, projects, student_projects,
    milestones, submissions, reviews, hackathons, passports,
    learning_plans, club, operations, integrations, support,
    coordinator, hod, assessments, portfolio, analytics, verification,
    architecture
)

# Initialize database schema and seed data
Base.metadata.create_all(bind=engine)
ensure_schema_columns()
try:
    seed_database()
except Exception as e:
    print(f"Seed note: {e}")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Student-driven, AI-enabled, project-based learning platform conforming to the 19 November 2026 Change Control specifications."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
os.makedirs("app/static/css", exist_ok=True)
os.makedirs("app/static/js", exist_ok=True)
os.makedirs("app/templates", exist_ok=True)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

templates = Jinja2Templates(directory="app/templates")

# Register all modular routers
app.include_router(auth.router)
app.include_router(tracks.router)
app.include_router(tools.router)
app.include_router(foundation.router)
app.include_router(projects.router)
app.include_router(student_projects.router)
app.include_router(milestones.router)
app.include_router(submissions.router)
app.include_router(reviews.router)
app.include_router(hackathons.router)
app.include_router(passports.router)
app.include_router(learning_plans.router)
app.include_router(club.router)
app.include_router(operations.router)
app.include_router(integrations.router)
app.include_router(support.router)
app.include_router(coordinator.router)
app.include_router(hod.router)
app.include_router(assessments.router)
app.include_router(portfolio.router)
app.include_router(analytics.router)
app.include_router(verification.router)
app.include_router(architecture.router)

@app.get("/")
def serve_home_ui(request: Request):
    """Serves the unified, mobile-first responsive web UI for all roles."""
    import os
    try:
        js_m = int(os.path.getmtime("app/static/js/app.js"))
        css_m = int(os.path.getmtime("app/static/css/styles.css"))
        asset_version = f"4.4.{max(js_m, css_m)}"
    except Exception:
        asset_version = "4.4"
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "app_name": settings.APP_NAME, "asset_version": asset_version},
    )

@app.get("/portfolio/{user_id}", response_class=HTMLResponse)
def serve_public_student_portfolio(user_id: str, db: Session = Depends(get_db)):
    """Serves the publicly shareable, verifiable student talent portfolio."""
    return render_public_portfolio_page(user_id, db)

@app.get("/portfolio/{user_id}/resume", response_class=HTMLResponse)
def serve_public_student_resume(user_id: str, db: Session = Depends(get_db)):
    """Serves the printable Harvard ATS-format resume for the student."""
    return render_public_resume_page(user_id, db)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "moodle_mock": settings.MOODLE_MOCK_ENABLED,
        "ai_mock": settings.AI_PROVIDER_MOCK_ENABLED
    }
