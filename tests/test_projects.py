"""
Project Selection and Lifecycle Tests.
Tests:
- PROJ-02: Second mandatory project in same cohort returns 409 Conflict
- PROJ-03 / PROJ-04: Project switch cutoff logic
- SEM-01: Semester 8 has no mandatory Hub project
- Difficulty Level Enforcement: Minimum level matching semester progression
"""
import pytest
from app.models import StudentProject

def test_proj_02_duplicate_mandatory_project_conflict(client, db_session):
    """PROJ-02: Student cannot select two mandatory projects in the same cohort (409 Conflict)."""
    # Clean any existing projects for student 2
    db_session.query(StudentProject).filter(StudentProject.student_id == "usr-std-02").delete()
    db_session.commit()

    # Select first mandatory project
    resp1 = client.post(
        "/api/v1/student-projects",
        headers={"X-User-Id": "usr-std-02"},
        json={
            "cohort_id": "cohort-sem3-pilot",
            "project_kit_id": "kit-01",
            "mandatory": True
        }
    )
    assert resp1.status_code == 201

    # Attempt to select second mandatory project in same cohort
    resp2 = client.post(
        "/api/v1/student-projects",
        headers={"X-User-Id": "usr-std-02"},
        json={
            "cohort_id": "cohort-sem3-pilot",
            "project_kit_id": "kit-02",
            "mandatory": True
        }
    )
    assert resp2.status_code == 409
    assert "already has an active mandatory project" in resp2.json()["detail"]

def test_sem_01_semester_8_internship_exempt(client):
    """SEM-01: Semester 8 students have no mandatory Hub project or assessment."""
    resp = client.post(
        "/api/v1/student-projects",
        headers={"X-User-Id": "usr-std-sem8"},
        json={
            "cohort_id": "cohort-sem8-internship",
            "project_kit_id": "kit-10",
            "mandatory": True
        }
    )
    assert resp.status_code == 400
    assert "Semester 8 is internship-only" in resp.json()["detail"]

def test_project_difficulty_level_mismatch(client):
    """Difficulty Level Check: Semester 4 requires level >= 2; selecting level 1 is rejected."""
    resp = client.post(
        "/api/v1/student-projects",
        headers={"X-User-Id": "usr-std-03"},
        json={
            "cohort_id": "cohort-sem4-pilot", # Sem 4 min_difficulty_level = 2
            "project_kit_id": "kit-01",       # kit-01 difficulty_level = 1
            "mandatory": True
        }
    )
    assert resp.status_code == 400
    assert "Difficulty Level Mismatch" in resp.json()["detail"]

def test_proj_03_switch_within_cutoff_window(client, db_session):
    """PROJ-03: Switching project within active cutoff window succeeds."""
    proj = db_session.query(StudentProject).filter(
        StudentProject.student_id == "usr-std-02",
        StudentProject.cohort_id == "cohort-sem3-pilot"
    ).first()
    assert proj is not None

    resp = client.post(
        f"/api/v1/student-projects/{proj.id}/switch-requests",
        headers={"X-User-Id": "usr-std-02"},
        json={
            "target_project_kit_id": "kit-02",
            "reason": "Aligns better with my data analytics background."
        }
    )
    assert resp.status_code == 200
    assert "switched successfully" in resp.json()["data"]["message"]

def test_proj_04_switch_after_cutoff_requires_exception(client, db_session):
    """PROJ-04: Post-cutoff switch request routes to pending faculty exception review."""
    # Create project in cohort-sem4-pilot (whose selection_cutoff_date is in the past)
    proj = StudentProject(
        student_id="usr-std-03",
        cohort_id="cohort-sem4-pilot",
        project_kit_id="kit-03",
        title="Prerequisite Advisory Agent",
        difficulty_level=2,
        mandatory=True
    )
    db_session.add(proj)
    db_session.commit()

    resp = client.post(
        f"/api/v1/student-projects/{proj.id}/switch-requests",
        headers={"X-User-Id": "usr-std-03"},
        json={
            "target_project_kit_id": "kit-04",
            "reason": "Hardware unavailability for prerequisite agent."
        }
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["status"] == "pending_faculty_exception"
