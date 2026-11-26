"""
Unit and integration tests for Track 1 Novice-to-Expert Master Roadmaps.
Verifies starter code presence, prompt recipes, agentic tools, and API responses.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.data.module_roadmaps import MODULE_ROADMAPS

client = TestClient(app)

SWE_MODULE_IDS = [
    "mod-swe-01",
    "mod-swe-02",
    "mod-swe-03",
    "mod-swe-04",
    "mod-swe-05",
    "mod-swe-06"
]

def test_all_six_swe_modules_have_starter_code_and_guided_phases():
    """Verify all 6 Track 1 modules have starter code and complete 4-phase roadmaps."""
    for mod_id in SWE_MODULE_IDS:
        assert mod_id in MODULE_ROADMAPS, f"Missing roadmap for {mod_id}"
        rm = MODULE_ROADMAPS[mod_id]
        
        # Verify student-friendly metadata
        assert "student_friendly_title" in rm
        assert "difficulty_level" in rm
        assert "overview_goal" in rm
        
        # Verify starter code snippet
        assert "starter_code" in rm
        sc = rm["starter_code"]
        assert "filename" in sc and len(sc["filename"]) > 0
        assert "description" in sc and len(sc["description"]) > 0
        assert "code" in sc and len(sc["code"]) > 50, f"Starter code too short for {mod_id}"
        
        # Verify 4 phases
        phases = rm.get("phases", {})
        assert "phase_1" in phases
        assert "phase_2" in phases
        assert "phase_3" in phases
        assert "phase_4" in phases
        
        # Verify prompt recipes exist in Phase 2
        p2 = phases["phase_2"]
        assert "prompt_recipes" in p2 and len(p2["prompt_recipes"]) >= 2
        for pr in p2["prompt_recipes"]:
            assert "prompt" in pr and len(pr["prompt"]) > 20
            assert "tool" in pr
            
        # Verify Phase 4 has viva questions and evidence checklist
        p4 = phases["phase_4"]
        assert "evidence_checklist" in p4 and len(p4["evidence_checklist"]) >= 3
        assert "mock_viva_questions" in p4 and len(p4["mock_viva_questions"]) >= 2

def test_track1_modern_agentic_tools_integration():
    """Verify modern agentic tools (Claude Code, MCP/FastMCP, Cursor, Docker) are integrated."""
    # mod-swe-01: Cursor / Codeium
    assert "Cursor" in str(MODULE_ROADMAPS["mod-swe-01"]["mandatory_tools"])
    # mod-swe-04: Claude Code CLI
    assert "Claude Code" in str(MODULE_ROADMAPS["mod-swe-04"]["mandatory_tools"])
    # mod-swe-05: FastMCP / MCP
    assert "FastMCP" in str(MODULE_ROADMAPS["mod-swe-05"]["mandatory_tools"])
    # mod-swe-06: Docker / CI/CD
    assert "Docker" in str(MODULE_ROADMAPS["mod-swe-06"]["mandatory_tools"])

def test_api_tracks_modules_returns_starter_code_and_roadmap():
    """Test REST API endpoint returns enriched Track 1 module data."""
    headers = {"X-User-Id": "usr-stu-01"}
    
    # Query all tracks
    tracks_resp = client.get("/api/v1/tracks", headers=headers)
    assert tracks_resp.status_code == 200
    tracks_data = tracks_resp.json()["data"]
    
    # Find Track 1
    trk_01 = next((t for t in tracks_data if t["id"] == "trk-01"), None)
    assert trk_01 is not None
    assert trk_01["code"] == "TRK-SWE"
    
    # Verify module details
    modules = trk_01.get("modules", [])
    assert len(modules) == 6
    
    swe_01 = next((m for m in modules if m["id"] == "mod-swe-01"), None)
    assert swe_01 is not None
    assert "Your AI Coding Co-Pilot" in swe_01["title"]
    assert "roadmap" in swe_01
    assert "starter_code" in swe_01["roadmap"]
    assert swe_01["roadmap"]["starter_code"]["filename"] == "order_pricing_service.py"
    assert "calculate_order_total" in swe_01["roadmap"]["starter_code"]["code"]

