"""
Unit and integration tests for Track 1 Common Core + 4 Sem 5-7 Specializations
(Full Stack, Software Testing w/ Playwright, Networking, Embedded & IoT for ETC).
"""
from app.data.specializations_curriculum import COMMON_AND_SPECIALIZED_MODULES


def test_all_track1_common_and_specialization_modules_have_starter_code_and_phases():
    """Verify Track 1 Common Core (Sem 2-4) & all 4 Specialization modules have starter code and 4-phase roadmaps."""
    t1_ids = [
        "mod-core-01", "mod-core-02", "mod-core-03",
        "mod-swe-fs-01", "mod-swe-fs-02", "mod-swe-fs-03",
        "mod-swe-qa-01", "mod-swe-qa-02", "mod-swe-qa-03",
        "mod-swe-net-01", "mod-swe-net-02", "mod-swe-net-03",
        "mod-swe-iot-01", "mod-swe-iot-02", "mod-swe-iot-03",
    ]
    mod_map = {m["id"]: m for m in COMMON_AND_SPECIALIZED_MODULES}
    for mod_id in t1_ids:
        assert mod_id in mod_map, f"Missing curriculum entry for {mod_id}"
        rm = mod_map[mod_id]["roadmap"]
        assert "student_friendly_title" in rm
        assert "difficulty_level" in rm
        assert "overview_goal" in rm
        sc = rm.get("starter_code", {})
        assert sc.get("filename")
        assert len(sc.get("code", "")) > 40

        phases = rm.get("phases", {})
        for p_key in ["phase_1", "phase_2", "phase_3", "phase_4"]:
            assert p_key in phases
        assert len(phases["phase_2"].get("prompt_recipes", [])) >= 2
        assert len(phases["phase_4"].get("evidence_checklist", [])) >= 2
        assert len(phases["phase_4"].get("mock_viva_questions", [])) >= 2


def test_track1_playwright_and_advanced_testing_tools_present(client):
    """Verify Common Core Sem 3 and Track 1 Software Testing specialization feature Playwright and AI QA tools."""
    resp = client.get("/api/v1/tracks/trk-01?specialization_id=spec-swe-testing")
    assert resp.status_code == 200
    t1 = resp.json()["data"]
    assert t1["code"] == "TRK-SWE"

    modules = t1["modules"]
    assert len(modules) == 6
    core_201 = next(m for m in modules if m["id"] == "mod-core-02")
    assert "Playwright" in str(core_201["ai_tools"])

    qa_501 = next(m for m in modules if m["id"] == "mod-swe-qa-01")
    assert "Playwright" in str(qa_501["ai_tools"])
    assert "Applitools" in str(qa_501["ai_tools"]) or "Browser-Use" in str(qa_501["ai_tools"])


def test_api_tracks_modules_returns_starter_code_and_roadmap(client):
    """Test REST API endpoint returns enriched Track 1 Common Core + Default Specialization module data."""
    tracks_resp = client.get("/api/v1/tracks", headers={"X-User-Id": "usr-std-01"})
    assert tracks_resp.status_code == 200
    tracks_data = tracks_resp.json()["data"]

    trk_01 = next((t for t in tracks_data if t["id"] == "trk-01"), None)
    assert trk_01 is not None
    assert trk_01["code"] == "TRK-SWE"
    assert len(trk_01["specializations"]) == 4

    modules = trk_01.get("modules", [])
    assert len(modules) == 6
    core_01 = next((m for m in modules if m["id"] == "mod-core-01"), None)
    assert core_01 is not None
    assert "starter_code" in core_01["roadmap"]
    assert core_01["roadmap"]["starter_code"]["filename"] == "order_pricing_service.py"
    assert "calculate_order_total" in core_01["roadmap"]["starter_code"]["code"]
