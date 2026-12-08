"""
Test Suite for Track-Based Milestone & Rigor-Gated Progression.
Verifies (isolated on test_ai_hub.db):
1. Track enrollment and comprehensive 4-phase milestone roadmap initialization
2. Sequential gating: Milestone 1 unlocked, Milestones 2-6 locked
3. AI Tool Proof-of-Work gate required BEFORE quiz unlocks
4. Passing Mastery Assessment (>=83%) completes Milestone 1 and unlocks Milestone 2
5. Failing Mastery Assessment (<83%) prevents milestone advancement and activates retake cooldown
"""
from app.models import StudentModuleProgress, ModuleToolEvidence
from tests.helpers import submit_all_module_tool_proofs, get_db_answer_map


def _submit_lab_proof(client, module_id: str, tool_used: str = "Cursor IDE", user_id: str = "usr-std-01"):
    resp = client.post(
        f"/api/v1/assessments/modules/{module_id}/submit-evidence",
        headers={"X-User-Id": user_id},
        json={
            "tool_used": tool_used,
            "artifact_url": f"https://github.com/jdcoem-std/{module_id}-lab-submission",
            "prompt_log": f"Iterated with {tool_used} using codebase context schemas and explicit boundary conditions for {module_id}.",
            "bug_caught_and_fixed": "Caught silent shared mutable fixture bug and missing edge-case test handling; verified fix locally.",
            "output_snippet": "pytest --cov=app --cov-branch -> 14 passed, 94% branch coverage",
            "reflection": "Learned systematic boundary testing and static verification instead of trusting initial happy-path AI outputs.",
            "hours_spent": 2.5
        }
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


def test_track_journey_structure(client):
    """Verify student track journey returns 6 milestones with 4-phase roadmaps & initial gating."""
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
    assert "phases" in milestones[0]["roadmap"]

    first_active_found = False
    for m in milestones:
        if m["status"] == "active":
            first_active_found = True
        elif first_active_found:
            assert m["status"] == "locked"
            assert m["is_unlocked"] is False


def test_track_enrollment(client):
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
    assert milestones[0]["code"] == "CORE-101"
    assert milestones[4]["code"].startswith("DAML")
    assert milestones[0]["is_unlocked"] is True


def test_assessment_gated_milestone_progression(client, db_session):
    """
    Verify Proof-of-Work + Assessment gate:
    1) Quiz blocked without lab evidence
    2) Valid tool proof unlocks Milestone 1 exam
    3) Passing Milestone 1 mastery exam (>=83%) completes Milestone 1 and unlocks Milestone 2
    """
    client.post(
        "/api/v1/tracks/enroll",
        json={"track_id": "trk-01"},
        headers={"X-User-Id": "usr-std-01"}
    )

    # Clean progress for std-01 on computing common core milestones 1 & 2
    db_session.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == "usr-std-01",
        ModuleToolEvidence.module_id.in_(["mod-core-01", "mod-core-02"])
    ).delete(synchronize_session=False)
    db_session.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-01",
        StudentModuleProgress.module_id.in_(["mod-core-01", "mod-core-02"])
    ).delete(synchronize_session=False)
    db_session.commit()

    # 1. Attempting quiz without lab proof fails cleanly (403)
    gate_resp = client.get("/api/v1/assessments/modules/mod-core-01/quiz", headers={"X-User-Id": "usr-std-01"})
    assert gate_resp.status_code == 403

    # 2. Submit lab proofs for ALL tools in CORE-101
    submit_all_module_tool_proofs(client, db_session, "mod-core-01", student_id="usr-std-01", assert_partial_locked=True)

    # 3. Fetch randomized 12-Q exam & solve all 12
    q_resp = client.get("/api/v1/assessments/modules/mod-core-01/quiz", headers={"X-User-Id": "usr-std-01"})
    assert q_resp.status_code == 200, q_resp.text
    q_data = q_resp.json()["data"]

    key_map = get_db_answer_map(db_session, "mod-core-01")
    answers_pass = {q["id"]: key_map[q["id"]] for q in q_data["questions"]}

    quiz_resp = client.post(
        "/api/v1/assessments/modules/mod-core-01/quiz-submit",
        json={"answers": answers_pass, "attempt_token": q_data["attempt_token"]},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert quiz_resp.status_code == 200, quiz_resp.text
    quiz_res = quiz_resp.json()["data"]
    assert quiz_res["passed"] is True
    assert quiz_res["score_percent"] == 100

    # 4. Check journey: Milestone 1 completed, Milestone 2 active, Milestone 3 locked
    journey_resp = client.get(
        "/api/v1/tracks/my-journey",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert journey_resp.status_code == 200
    j_data = journey_resp.json()["data"]
    assert j_data["milestones"][0]["status"] == "completed"
    assert j_data["milestones"][1]["status"] == "active"
    assert j_data["milestones"][1]["is_unlocked"] is True
    assert j_data["milestones"][2]["status"] == "locked"
    assert j_data["milestones"][2]["is_unlocked"] is False


def test_failing_assessment_does_not_unlock_next_milestone_and_triggers_cooldown(client, db_session):
    """Verify failing Milestone 2 (<80%) prevents completion, activates retake cooldown, and withholds answer keys."""
    # Submit all tool proofs for Milestone 2 so quiz opens
    submit_all_module_tool_proofs(client, db_session, "mod-core-02", student_id="usr-std-01")

    q_resp = client.get("/api/v1/assessments/modules/mod-core-02/quiz", headers={"X-User-Id": "usr-std-01"})
    assert q_resp.status_code == 200, q_resp.text
    q_data = q_resp.json()["data"]

    # Pick wrong option text explicitly for every question
    key_map = get_db_answer_map(db_session, "mod-core-02")
    answers_fail = {}
    for q in q_data["questions"]:
        wrong_opt = next(o for o in q["options"] if o != key_map[q["id"]])
        answers_fail[q["id"]] = wrong_opt

    quiz_resp = client.post(
        "/api/v1/assessments/modules/mod-core-02/quiz-submit",
        json={"answers": answers_fail, "attempt_token": q_data["attempt_token"]},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert quiz_resp.status_code == 200, quiz_resp.text
    res = quiz_resp.json()["data"]
    assert res["passed"] is False
    assert res["cooldown"] is not None
    assert res["cooldown"]["cooldown_remaining_seconds"] > 0

    # Verify failed feedback gives concept_hint WITHOUT full explanation or answer key
    for item in res["feedback"]:
        assert item["is_correct"] is False
        assert item["concept_hint"]
        assert "explanation" not in item

    # Immediate retry should be blocked by 429 cooldown
    retry_resp = client.get("/api/v1/assessments/modules/mod-core-02/quiz", headers={"X-User-Id": "usr-std-01"})
    assert retry_resp.status_code == 429
    assert retry_resp.json()["detail"]["code"] == "COOLDOWN_ACTIVE"

    # Journey must still show Milestone 2 active and Milestone 3 locked
    journey_resp = client.get(
        "/api/v1/tracks/my-journey",
        headers={"X-User-Id": "usr-std-01"}
    )
    j_data = journey_resp.json()["data"]
    assert j_data["milestones"][1]["status"] == "active"
    assert j_data["milestones"][2]["status"] == "locked"
    assert j_data["milestones"][2]["is_unlocked"] is False
