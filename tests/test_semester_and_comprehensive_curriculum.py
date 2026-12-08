"""
Tests for Semester-Wise Curriculum Progression, Common Sem 2-4 Core,
Sem 5-7 Specializations, and AI Tools Stacks.
"""
from app.models import Module, Specialization


def test_each_track_has_at_least_15_to_20_curated_ai_tools(client):
    """Verify all 6 tracks return at least 15-20 modern, vetted AI tools."""
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]
    assert len(tracks) == 6

    for trk in tracks:
        tools_stack = trk.get("ai_tools_stack", [])
        assert len(tools_stack) >= 15, f"Track {trk['id']} has fewer than 15 AI tools: {len(tools_stack)}"
        assert len(tools_stack) == 20, f"Expected 20 AI tools for {trk['id']}, found {len(tools_stack)}"

        for tool in tools_stack:
            assert "name" in tool and tool["name"]
            assert "category" in tool and tool["category"]
            assert "url" in tool and tool["url"].startswith("http")
            assert "purpose" in tool and tool["purpose"]
            assert "tier" in tool and tool["tier"]


def test_all_published_modules_mapped_to_semesters_2_through_7(client, db_session):
    """Verify every published module & specialization pathway maps cleanly across Semesters 2-7."""
    modules = db_session.query(Module).filter(Module.status == "published").all()
    assert len(modules) >= 42

    for mod in modules:
        assert mod.target_semester is not None, f"Module {mod.code} has null target_semester"
        if mod.id == "mod-onboard-00":
            assert mod.target_semester == 1
        else:
            assert 2 <= mod.target_semester <= 7, f"Module {mod.code} has out-of-range target_semester: {mod.target_semester}"
            expected_label = f"Semester {mod.target_semester}"
            assert mod.semester_label == expected_label, f"Module {mod.code} label mismatch: {mod.semester_label} != {expected_label}"

    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]

    for trk in tracks:
        semesters_in_track = [m["target_semester"] for m in trk["modules"]]
        assert semesters_in_track == [2, 3, 4, 5, 6, 7], f"Track {trk['id']} modules not ordered Sem 2 to 7: {semesters_in_track}"
        for m in trk["modules"]:
            assert m["semester_label"] == f"Semester {m['target_semester']}"

        # Verify every specialization provides Sem 5, 6, 7
        for sp in trk.get("specializations", []):
            sp_sems = [m["target_semester"] for m in sp.get("modules", [])]
            assert sp_sems == [5, 6, 7], f"Specialization {sp['code']} modules not [5, 6, 7]: {sp_sems}"


def test_track_journey_includes_semester_progression(client):
    """Verify that student journey milestones include semester metadata and Common Core flags."""
    resp = client.get("/api/v1/tracks/my-journey?track_id=trk-01", headers={"X-User-Id": "usr-std-01"})
    assert resp.status_code == 200
    data = resp.json()["data"]

    milestones = data.get("milestones", [])
    assert len(milestones) == 6
    for idx, m in enumerate(milestones, start=2):
        assert m.get("target_semester") == idx
        assert m.get("semester_label") == f"Semester {idx}"
        assert m.get("is_common_core") is (idx <= 4)
