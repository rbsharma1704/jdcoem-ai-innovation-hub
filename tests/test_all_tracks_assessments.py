"""
Verification Suite for 6-Track Assessment Coverage.
Verifies that all 6 centrally fixed tracks have dedicated, domain-specific
competency assessments with passing evaluation logic.
"""
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import Track, Module

client = TestClient(app)


def test_all_six_tracks_have_dedicated_assessments():
    """Verify that every single track (trk-01 through trk-06) returns dedicated assessment questions."""
    db = SessionLocal()
    tracks = db.query(Track).order_by(Track.id).all()
    assert len(tracks) == 6

    expected_keywords_by_track = {
        "trk-01": "AST",
        "trk-02": "LoRA",
        "trk-03": "CrewAI",
        "trk-04": "TinyML",
        "trk-05": "TAM",
        "trk-06": "Design Tokens"
    }

    for track in tracks:
        mod = db.query(Module).filter(Module.track_id == track.id).first()
        assert mod is not None, f"Track {track.id} has no modules"

        resp = client.get(f"/api/v1/assessments/modules/{mod.id}/quiz")
        assert resp.status_code == 200, f"Quiz fetch failed for {track.id}: {resp.text}"
        data = resp.json()["data"]

        assert data["module_id"] == mod.id
        assert len(data["questions"]) == 3
        assert data["passing_score_percent"] == 80

        # Check for presence of track-specific domain keyword
        expected_kw = expected_keywords_by_track.get(track.id)
        all_q_text = " ".join([q["question"] for q in data["questions"]])
        assert expected_kw in all_q_text, (
            f"Expected domain keyword '{expected_kw}' not found in Track {track.id} ({track.name}) questions: {all_q_text}"
        )

    db.close()


def test_passing_quiz_submission_across_tracks():
    """Verify that a student can successfully submit a passing quiz for any track."""
    db = SessionLocal()
    
    # Test submission on Track 3 (Automation & AI Agents)
    mod_agents = db.query(Module).filter(Module.code == "AGN-101").first()
    assert mod_agents is not None

    answers = {
        "q1": 0,
        "q2": 0,
        "q3": 0
    }
    resp = client.post(
        f"/api/v1/assessments/modules/{mod_agents.id}/quiz-submit",
        json={"answers": answers},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 200
    res = resp.json()["data"]
    assert res["passed"] is True
    assert res["score_percent"] == 100

    # Test submission on Track 4 (Engineering & Applied Innovation)
    mod_eng = db.query(Module).filter(Module.code == "ENG-101").first()
    assert mod_eng is not None

    resp_eng = client.post(
        f"/api/v1/assessments/modules/{mod_eng.id}/quiz-submit",
        json={"answers": answers},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp_eng.status_code == 200
    res_eng = resp_eng.json()["data"]
    assert res_eng["passed"] is True
    assert res_eng["score_percent"] == 100

    db.close()
