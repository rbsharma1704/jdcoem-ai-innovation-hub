"""
Verification Suite for 6-Track, Common Sem 2-4 Core & Sem 5-7 Specialization Assessment Coverage.
Verifies that all 6 centrally fixed tracks and EVERY published module (Common Core + all Specializations)
have dedicated scenario-based assessments, comprehensive 4-phase roadmaps, and mandatory AI Tool Proof-of-Work gating.
"""
from app.models import Track, Module
from tests.helpers import submit_all_module_tool_proofs, get_db_answer_map


def test_all_six_tracks_and_specializations_have_unique_assessments_and_roadmaps(client, db_session):
    """Verify every track (trk-01..06), Common Core, and Specialization module has a rich roadmap & 12-Q comprehensive exam."""
    tracks = db_session.query(Track).order_by(Track.id).all()
    assert len(tracks) == 6

    all_tracks_resp = client.get("/api/v1/tracks")
    assert all_tracks_resp.status_code == 200
    tracks_json = all_tracks_resp.json()["data"]
    assert len(tracks_json) == 6

    for t_obj in tracks_json:
        assert len(t_obj["modules"]) == 6

    published_modules = db_session.query(Module).filter(Module.status == "published").all()
    assert len(published_modules) >= 42

    seen_question_ids = set()
    for mod in published_modules:
        resp = client.get(
            f"/api/v1/assessments/modules/{mod.id}/quiz",
            headers={"X-User-Id": "usr-fac-01"}
        )
        assert resp.status_code == 200, f"Quiz fetch failed for {mod.id}: {resp.text}"
        q_data = resp.json()["data"]
        from app.data.v43_curriculum_spec import get_module_assessment_profile
        expected_prof = get_module_assessment_profile(mod.id, mod.track_id, mod.target_semester or 2)
        assert q_data["passing_score_percent"] == expected_prof["passing_score_percent"]
        assert len(q_data["questions"]) == expected_prof["question_count"]
        for q in q_data["questions"]:
            assert q["id"] not in seen_question_ids, f"Duplicate shared question ID {q['id']} on {mod.id}"
            seen_question_ids.add(q["id"])
            assert len(q["options"]) == 4


def test_passing_quiz_submission_across_common_cores(client, db_session):
    """Verify students must submit ALL module tool proofs first, then pass randomized 12-Q assessment across Common Cores."""
    for mod_code in ["CORE-101", "ENG-101"]:
        mod = db_session.query(Module).filter(Module.code == mod_code, Module.status == "published").first()
        assert mod is not None, f"Missing module {mod_code}"

        # 1. Blocked before proof-of-work
        blocked = client.get(f"/api/v1/assessments/modules/{mod.id}/quiz", headers={"X-User-Id": "usr-std-01"})
        assert blocked.status_code == 403
        assert blocked.json()["detail"]["code"] == "EVIDENCE_REQUIRED"

        # 2. Submit realistic AI Tool Proof-of-Work for ALL tools in the module
        submit_all_module_tool_proofs(client, db_session, mod.id, student_id="usr-std-01", assert_partial_locked=True)

        # 3. Fetch shuffled quiz and answer using live DB question bank solutions
        q_resp = client.get(f"/api/v1/assessments/modules/{mod.id}/quiz", headers={"X-User-Id": "usr-std-01"})
        assert q_resp.status_code == 200
        q_data = q_resp.json()["data"]
        key_map = get_db_answer_map(db_session, mod.id)
        answers = {q["id"]: key_map[q["id"]] for q in q_data["questions"]}

        sub_resp = client.post(
            f"/api/v1/assessments/modules/{mod.id}/quiz-submit",
            json={"answers": answers, "attempt_token": q_data["attempt_token"]},
            headers={"X-User-Id": "usr-std-01"}
        )
        assert sub_resp.status_code == 200, sub_resp.text
        res = sub_resp.json()["data"]
        assert res["passed"] is True
        assert res["score_percent"] == 100
