"""
Test Suite for Track-Based Milestone & Assessment-Gated Progression.
Verifies:
1. Track enrollment and milestone roadmap initialization
2. Milestone sequential gating: Milestone 1 unlocked, Milestones 2-6 locked
3. Assessment-gated progression: Scoring >=80% completes milestone and unlocks next milestone
4. Failing assessment (<80%) prevents advancement and keeps subsequent milestones locked
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import StudentModuleProgress, StudentTrackSelection

client = TestClient(app)


def test_track_journey_structure():
    """Verify student track journey returns 6 milestones with proper initial gating."""
    resp = client.get(
        "/api/v1/tracks/my-journey",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()["data"]

    assert data["has_active_track"] is True
    assert "track" in data
    assert "progress_summary" in data
    assert "milestones" in data

    milestones = data["milestones"]
    assert len(milestones) == 6
    assert milestones[0]["milestone_number"] == 1
    assert milestones[0]["is_unlocked"] is True

    # Milestones after the first non-completed one must be locked
    first_active_found = False
    for m in milestones:
        if m["status"] == "active":
            first_active_found = True
        elif first_active_found:
            assert m["status"] == "locked"
            assert m["is_unlocked"] is False


def test_track_enrollment():
    """Verify student can enroll into a new track and launch its roadmap."""
    enroll_resp = client.post(
        "/api/v1/tracks/enroll",
        json={"track_id": "trk-02"},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert enroll_resp.status_code == 200, enroll_resp.text
    data = enroll_resp.json()["data"]

    assert data["has_active_track"] is True
    assert data["track"]["id"] == "trk-02"
    assert "Data Analytics & Machine Learning" in data["track"]["name"]

    milestones = data["milestones"]
    assert len(milestones) == 6
    assert milestones[0]["code"].startswith("DAML")
    assert milestones[0]["is_unlocked"] is True


def test_assessment_gated_milestone_progression():
    """
    Verify assessment gate:
    Passing Milestone 1 quiz (>=80%) completes Milestone 1 and unlocks Milestone 2.
    """
    # 1. Enroll back in Track 1 (SWE)
    client.post(
        "/api/v1/tracks/enroll",
        json={"track_id": "trk-01"},
        headers={"X-User-Id": "usr-std-01"}
    )

    # Clean any progress on mod-swe-02 to test unlocking
    db = SessionLocal()
    db.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-01",
        StudentModuleProgress.module_id == "mod-swe-02"
    ).delete()
    db.commit()
    db.close()

    # 2. Submit passing quiz for Milestone 1 (mod-swe-01)
    answers_pass = {
        "q1": "It enables semantic symbol resolution across imported modules rather than raw keyword matches.",
        "q2": 1,
        "q3": "Human-in-the-Loop (HITL) approval gates and strictly typed function parameter schemas."
    }
    quiz_resp = client.post(
        "/api/v1/assessments/modules/mod-swe-01/quiz-submit",
        json={"answers": answers_pass},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert quiz_resp.status_code == 200
    quiz_res = quiz_resp.json()["data"]
    assert quiz_res["passed"] is True
    assert quiz_res["score_percent"] == 100

    # 3. Check journey: Milestone 1 should be completed, Milestone 2 should be active/unlocked
    journey_resp = client.get(
        "/api/v1/tracks/my-journey",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert journey_resp.status_code == 200
    j_data = journey_resp.json()["data"]
    m1 = j_data["milestones"][0]
    m2 = j_data["milestones"][1]
    m3 = j_data["milestones"][2]

    assert m1["status"] == "completed"
    assert m1["is_unlocked"] is True
    assert m2["status"] == "active"
    assert m2["is_unlocked"] is True
    assert m3["status"] == "locked"
    assert m3["is_unlocked"] is False


def test_failing_assessment_does_not_unlock_next_milestone():
    """Verify that failing a milestone quiz (<80%) prevents milestone completion and keeps next milestone locked."""
    # Submit all wrong answers for Milestone 2 (mod-swe-02)
    answers_fail = {
        "q1": "Incorrect Answer 1",
        "q2": 3,
        "q3": "Incorrect Answer 3"
    }
    quiz_resp = client.post(
        "/api/v1/assessments/modules/mod-swe-02/quiz-submit",
        json={"answers": answers_fail},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert quiz_resp.status_code == 200
    res = quiz_resp.json()["data"]
    assert res["passed"] is False

    # Check journey: Milestone 2 should still be active (not completed), Milestone 3 must remain locked
    journey_resp = client.get(
        "/api/v1/tracks/my-journey",
        headers={"X-User-Id": "usr-std-01"}
    )
    j_data = journey_resp.json()["data"]
    m2 = j_data["milestones"][1]
    m3 = j_data["milestones"][2]

    assert m2["status"] == "active"
    assert m3["status"] == "locked"
    assert m3["is_unlocked"] is False
