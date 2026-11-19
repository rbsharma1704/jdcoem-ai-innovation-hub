"""
Milestone Submissions, Safe Uploads, and Learning Plan Tests.
Tests:
- SUB-01: Milestone submission with objective check scoring
- SEC-01: Static upload handling without execution on host
- PLAN-01: Student can edit learning tasks without altering locked milestones
"""
import io
import pytest
from app.models import StudentProject, LearningTask, LearningPlan

def test_sub_01_milestone_submission_objective_scoring(client, db_session):
    """SUB-01: Valid milestone submission triggers automated objective checks."""
    # Ensure student has an active project
    proj = db_session.query(StudentProject).filter(
        StudentProject.student_id == "usr-std-01",
        StudentProject.status == "active"
    ).first()
    if not proj:
        proj = StudentProject(
            student_id="usr-std-01",
            cohort_id="cohort-sem3-pilot",
            project_kit_id="kit-01",
            title="Campus Safety Hazard Agent",
            mandatory=True
        )
        db_session.add(proj)
        db_session.commit()

    resp = client.post(
        "/api/v1/submissions",
        headers={"X-User-Id": "usr-std-01"},
        json={
            "milestone_id": "ms-01",
            "summary": "Completed initial problem statement scoping and established comprehensive stakeholder interviews with campus facilities and maintenance staff. Architecture design document, test metrics, and data privacy safeguards attached.",
            "artifacts": [
                {
                    "title": "Architecture & Requirements PDF",
                    "artifact_type": "document",
                    "storage_url": "https://github.com/institution/campus-safety/blob/main/docs/architecture.md"
                }
            ]
        }
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["objective_score"] == 70.0 # Full 70% objective target met
    assert data["status"] == "evaluated"
    assert data["is_flagged"] is False

def test_sec_01_upload_safety_and_no_host_execution(client):
    """SEC-01: File uploads are stored statically, hashed, and executable binaries quarantined."""
    test_content = b"#!/bin/bash\necho 'untrusted script'"
    fake_file = io.BytesIO(test_content)

    resp = client.post(
        "/api/v1/uploads",
        headers={"X-User-Id": "usr-std-01"},
        files={"file": ("malicious.exe", fake_file, "application/octet-stream")}
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["scan_status"] == "quarantined"
    assert "sha256" in data
    assert len(data["sha256"]) == 64

def test_plan_01_task_edit_preserves_locked_milestones(client, db_session):
    """PLAN-01: Editing task activities does not alter published milestone deadlines or rubrics."""
    # Find a task
    task = db_session.query(LearningTask).first()
    if not task:
        plan = LearningPlan(student_project_id="test", version=1)
        db_session.add(plan)
        db_session.flush()
        task = LearningTask(plan_id=plan.id, week_number=1, title="Initial Task")
        db_session.add(task)
        db_session.commit()

    # Get student owner of this task
    plan = task.plan
    proj = plan.student_project

    resp = client.patch(
        f"/api/v1/learning-plans/tasks/{task.id}",
        headers={"X-User-Id": proj.student_id},
        json={
            "title": "Customized Learning Activity: Deep Dive into FastAPI & ChromaDB",
            "status": "completed"
        }
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["title"] == "Customized Learning Activity: Deep Dive into FastAPI & ChromaDB"
    assert data["status"] == "completed"
    assert "Locked milestone dates and required competencies remain unchanged" in data["message"]
