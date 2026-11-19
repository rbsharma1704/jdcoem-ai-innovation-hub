"""
Authentication and RBAC Security Tests.
Tests:
- AUTH-01: Student cannot access another student's private submission/milestones
- AUTH-02: Club member cannot view confidential reviews or certify competencies
- AUTH-03: Project Editor or Student cannot self-publish unapproved kits
"""
import pytest
from app.models import StudentProject, Submission, ProjectKit

def test_auth_01_student_cannot_access_other_student_milestones(client, db_session):
    """AUTH-01: Student A cannot view Student B's private project milestone submissions."""
    # std_arun (usr-std-01) has a project, std_priya (usr-std-02) tries to access it
    proj = db_session.query(StudentProject).filter(StudentProject.student_id == "usr-std-01").first()
    if not proj:
        # Create a dummy project for student 1
        proj = StudentProject(
            student_id="usr-std-01",
            cohort_id="cohort-sem3-pilot",
            project_kit_id="kit-01",
            title="Arun Private Project",
            mandatory=True
        )
        db_session.add(proj)
        db_session.commit()

    # Student 2 attempts to fetch Student 1's milestones
    resp = client.get(
        f"/api/v1/milestones/project/{proj.id}",
        headers={"X-User-Id": "usr-std-02"}
    )
    assert resp.status_code == 403
    assert "Forbidden" in resp.json()["detail"]

def test_auth_02_club_member_cannot_access_review_queue(client):
    """AUTH-02: Club member attempts to access faculty review queue -> 403 Forbidden."""
    resp = client.get(
        "/api/v1/reviews",
        headers={"X-User-Id": "usr-clb-01"}
    )
    assert resp.status_code == 403
    assert "Access denied" in resp.json()["detail"]

def test_auth_02_club_member_cannot_record_competency_decision(client):
    """AUTH-02: Club member attempts to sign off competency -> 403 Forbidden."""
    resp = client.post(
        "/api/v1/competency-decisions?project_id=test-proj",
        headers={"X-User-Id": "usr-clb-01"},
        json={
            "decision": "competent",
            "competency_statement": "Attempted self-certification"
        }
    )
    assert resp.status_code == 403

def test_auth_03_editor_cannot_self_publish_without_validation(client, db_session):
    """AUTH-03: Editor tries to validate/publish a kit directly without Dept Validator role."""
    kit = ProjectKit(
        title="Unvalidated Student Kit",
        domain="Software",
        beneficiary="Students",
        problem_statement="Test statement",
        success_metric="Test metric",
        status="pending_validation",
        created_by="usr-edt-01"
    )
    db_session.add(kit)
    db_session.commit()

    resp = client.post(
        f"/api/v1/projects/{kit.id}/validate",
        headers={"X-User-Id": "usr-edt-01"}, # Project Editor lacks DEPARTMENT_VALIDATOR role
        json={"decision": "approved"}
    )
    assert resp.status_code == 403
