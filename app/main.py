"""
Main Application Entry Point for AI Innovation Hub.
Integrates all routers, mounts static assets and secure uploads,
and provides the unified responsive web application.
"""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.seed_data import seed_database
from app.routers import (
    auth, tracks, tools, foundation, projects, student_projects,
    milestones, submissions, reviews, hackathons, passports,
    learning_plans, club, operations, integrations, support,
    coordinator, hod, assessments, portfolio, analytics, verification
)

# Initialize database schema and seed data
Base.metadata.create_all(bind=engine)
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

@app.get("/")
def serve_home_ui(request: Request):
    """Serves the unified, mobile-first responsive web UI for all roles."""
    return templates.TemplateResponse("index.html", {"request": request, "app_name": settings.APP_NAME})

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "moodle_mock": settings.MOODLE_MOCK_ENABLED,
        "ai_mock": settings.AI_PROVIDER_MOCK_ENABLED
    }
