"""
Verification Suite for 6-Track & 36-Module Assessment Coverage.
Verifies that all 6 centrally fixed tracks and ALL 36 modules have dedicated,
module-specific scenario-based assessments, comprehensive 4-phase roadmaps,
and mandatory AI Tool Proof-of-Work gating.
"""
from app.data.module_questions import MODULE_QUESTION_BANKS
from app.models import Track, Module


def _submit_valid_module_proof(client, mod: Module, student_id: str = "usr-std-01", tool: str = "Cursor IDE"):
    resp = client.post(
        f"/api/v1/assessments/modules/{mod.id}/submit-evidence",
        headers={"X-User-Id": student_id},
        json={
            "tool_used": tool,
            "artifact_url": f"https://github.com/jdcoem-student/{mod.code.lower()}-verified-lab",
            "prompt_log": f"Prompted {tool} with strict schema & error constraints for {mod.code}: {mod.title} boundary scenarios.",
            "bug_caught_and_fixed": "Caught hallucinated legacy parameters and missing boundary checks; wrote independent tests verifying expected behavior.",
            "output_snippet": f"{mod.code} verification log: all assertions green (coverage >= 90%, metrics verified cleanly).",
            "reflection": f"Completed practical lab milestones for {mod.code}, verified outputs manually against edge cases, and documented failure traps.",
            "hours_spent": 2.5
        }
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


def test_all_six_tracks_and_36_modules_have_unique_assessments_and_roadmaps(client, db_session):
    """Verify every track (trk-01..06) and module has bespoke 4-phase roadmap & 6 unique questions."""
    tracks = db_session.query(Track).order_by(Track.id).all()
    assert len(tracks) == 6

    all_tracks_resp = client.get("/api/v1/tracks")
    assert all_tracks_resp.status_code == 200
    tracks_json = all_tracks_resp.json()["data"]
    assert len(tracks_json) == 6

    seen_question_ids = set()
    for t_obj in tracks_json:
        assert len(t_obj["modules"]) == 6
        for m_obj in t_obj["modules"]:
            # Verify rich 4-phase comprehensive roadmap exists per module
            rm = m_obj.get("roadmap", {})
            assert "phases" in rm, f"{m_obj['id']} missing 4-phase roadmap"
            for p_key in ["phase_1", "phase_2", "phase_3", "phase_4"]:
                assert p_key in rm["phases"], f"{m_obj['id']} missing {p_key}"
            assert len(rm["phases"]["phase_2"].get("prompt_recipes", [])) >= 2
            assert len(rm["phases"]["phase_2"].get("hallucination_traps", [])) >= 2

            # Verify faculty/admin preview fetches 6 unique module-specific questions
            resp = client.get(
                f"/api/v1/assessments/modules/{m_obj['id']}/quiz",
                headers={"X-User-Id": "usr-fac-01"}
            )
            assert resp.status_code == 200, f"Quiz fetch failed for {m_obj['id']}: {resp.text}"
            q_data = resp.json()["data"]
            assert q_data["passing_score_percent"] == 83
            assert len(q_data["questions"]) == 6
            for q in q_data["questions"]:
                assert q["id"] not in seen_question_ids, f"Duplicate shared question ID {q['id']}"
                seen_question_ids.add(q["id"])
                assert len(q["options"]) == 4


def test_passing_quiz_submission_across_tracks(client, db_session):
    """Verify students must submit AI Tool Proof-of-Work first, then pass randomized shuffled assessment across tracks."""
    # Test Track 3 (AGN-101, using CrewAI/LangChain) & Track 4 (ENG-101, using TSFresh/Plotly)
    for mod_code, tool_name in [("AGN-101", "LangChain"), ("ENG-101", "TSFresh")]:
        mod = db_session.query(Module).filter(Module.code == mod_code).first()
        assert mod is not None

        # 1. Blocked before proof-of-work
        blocked = client.get(f"/api/v1/assessments/modules/{mod.id}/quiz", headers={"X-User-Id": "usr-std-01"})
        assert blocked.status_code == 403
        assert blocked.json()["detail"]["code"] == "EVIDENCE_REQUIRED"

        # 2. Submit realistic AI Tool Proof-of-Work
        _submit_valid_module_proof(client, mod, student_id="usr-std-01", tool=tool_name)

        # 3. Fetch shuffled quiz and answer using genuine module bank solutions
        q_resp = client.get(f"/api/v1/assessments/modules/{mod.id}/quiz", headers={"X-User-Id": "usr-std-01"})
        assert q_resp.status_code == 200
        q_data = q_resp.json()["data"]
        key_map = {q["id"]: q["correct_answer"] for q in MODULE_QUESTION_BANKS[mod.id]}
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
