"""
Faculty Reviews, Competency Verification, 14-day Resubmissions & Appeals Tests.
Tests:
- ASMT-01: Anomaly flagging queues cases for human faculty
- ASMT-03: Authorized human faculty sign-off
- ASMT-04: Needs improvement triggers 14-day resubmission window
- ASMT-05: Random 10% audit sampling
- Appeals submission and resolution
"""
import pytest
from app.models import StudentProject, ReviewCase, Submission, CompetencyDecision

def test_asmt_01_flagged_submission_creates_review_case(client, db_session):
    """ASMT-01: Low objective check score flags submission and queues for faculty."""
    proj = db_session.query(StudentProject).filter(
        StudentProject.student_id == "usr-std-01",
        StudentProject.status == "active"
    ).first()

    # Submit with very short summary and no artifacts (< 20 words)
    resp = client.post(
        "/api/v1/submissions",
        headers={"X-User-Id": "usr-std-01"},
        json={
            "milestone_id": "ms-02",
            "summary": "Too short summary.",
            "artifacts": []
        }
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["is_flagged"] is True
    assert data["status"] == "flagged"

    # Verify review case exists in queue
    case = db_session.query(ReviewCase).filter(
        ReviewCase.submission_id == data["submission_id"]
    ).first()
    assert case is not None
    assert case.trigger_type == "flagged"
    assert case.status == "open"

def test_asmt_03_and_04_faculty_competency_and_14_day_resubmission(client, db_session):
    """ASMT-03 & ASMT-04: Needs Improvement opens 14-calendar-day resubmission window."""
    proj = db_session.query(StudentProject).filter(
        StudentProject.student_id == "usr-std-01"
    ).first()

    # Faculty records 'needs_improvement'
    resp = client.post(
        f"/api/v1/competency-decisions?project_id={proj.id}",
        headers={"X-User-Id": "usr-fac-01"},
        json={
            "decision": "needs_improvement",
            "competency_statement": "Prototype requires more robust exception handling and empirical test runs.",
            "rubric_version": 1
        }
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["decision"] == "needs_improvement"
    assert data["resubmission_window"] is not None
    assert data["resubmission_window"]["days_allowed"] == 14

def test_asmt_05_audit_sampling(client):
    """ASMT-05: Sampling 10% of active cohort projects queues audit cases."""
    resp = client.post(
        "/api/v1/reviews/sample-audit?cohort_id=cohort-sem3-pilot&sample_percent=10",
        headers={"X-User-Id": "usr-fac-01"}
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "sampled_count" in data
    assert data["sample_percent"] == 10

def test_appeals_workflow(client, db_session):
    """Student submits an appeal and faculty resolves it."""
    # Find a competency decision
    decision = db_session.query(CompetencyDecision).first()
    assert decision is not None

    # Student appeals
    resp_appeal = client.post(
        "/api/v1/appeals",
        headers={"X-User-Id": decision.student_id},
        json={
            "decision_id": decision.id,
            "reason": "Submitted updated error logs and edge case tests satisfying the rubric."
        }
    )
    assert resp_appeal.status_code == 201
    appeal_id = resp_appeal.json()["data"]["id"]

    # Faculty resolves appeal
    resp_resolve = client.post(
        f"/api/v1/appeals/{appeal_id}/resolve",
        headers={"X-User-Id": "usr-fac-01"},
        json={
            "status": "approved",
            "resolution": "Updated test logs verified. Appeal granted."
        }
    )
    assert resp_resolve.status_code == 200
    assert resp_resolve.json()["data"]["status"] == "approved"
