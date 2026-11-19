"""
Tracks, Foundation, Tool Passports, Hackathons, and Integrations Tests.
Tests:
- Rule #1: Six fixed published tracks; rejection of unauthorized additions
- Rule #2: Foundation first requirement
- Rule #5: Hackathon requires AI tool evidence
- Rule #7 & PASS-01/02: Skill and Tool Passports with revocable sharing
- MOOD-01: Idempotent Moodle sync mock
"""
import pytest
from app.models import StudentProject

def test_six_fixed_tracks_published(client):
    """Rule #1: Exactly six centrally curated tracks are returned."""
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 6
    names = [t["name"] for t in data]
    assert "AI-assisted Software Development" in names
    assert "Data Analytics & Machine Learning" in names
    assert "Automation & AI Agents" in names
    assert "Engineering & Applied Innovation" in names
    assert "AI for Entrepreneurship & Business" in names
    assert "AI for Creative Design & Digital Media" in names

def test_rule_1_reject_official_track_modifications(client):
    """Rule #1: Dynamic generation or modification of official pathways is blocked."""
    resp = client.post(
        "/api/v1/tracks",
        headers={"X-User-Id": "usr-til-01"},
        json={"name": "Dynamic Track"}
    )
    assert resp.status_code == 403
    assert "centrally fixed" in resp.json()["detail"]

def test_rule_2_foundation_first_gating(client, db_session):
    """Rule #2: Primary track selection is gated until foundation evidence is completed."""
    # std_rahul (usr-std-03) has not completed foundation yet
    resp = client.post(
        "/api/v1/tracks/select-primary",
        headers={"X-User-Id": "usr-std-03"},
        json={
            "cohort_id": "cohort-sem3-pilot",
            "track_id": "trk-01"
        }
    )
    assert resp.status_code == 400
    assert "Foundation First rule" in resp.json()["detail"]

def test_rule_5_hackathon_mandatory_ai_tool_evidence(client, db_session):
    """Rule #5: Hackathon entry requires meaningful AI tool evidence and contribution summary."""
    proj = db_session.query(StudentProject).filter(
        StudentProject.student_id == "usr-std-01"
    ).first()

    # Attempt with missing AI evidence
    resp_invalid = client.post(
        "/api/v1/hackathons/hack-sem3-mid/entries",
        headers={"X-User-Id": "usr-std-01"},
        json={
            "hackathon_id": "hack-sem3-mid",
            "student_project_id": proj.id,
            "ai_tools_used": "",
            "ai_usage_evidence": "none",
            "personal_contribution_summary": "too short",
            "deliverable_url": "https://github.com/deliverable"
        }
    )
    assert resp_invalid.status_code in [400, 422]

    # Valid submission
    resp_valid = client.post(
        "/api/v1/hackathons/hack-sem3-mid/entries",
        headers={"X-User-Id": "usr-std-01"},
        json={
            "hackathon_id": "hack-sem3-mid",
            "student_project_id": proj.id,
            "ai_tools_used": "Cursor IDE, Claude 3.5, LangChain",
            "ai_usage_evidence": "Applied Cursor for AST refactoring, prompted Claude for edge-case test generation, and verified output against OWASP checklist.",
            "personal_contribution_summary": "Architected the database models, designed the REST API routing contracts, and verified all test suites locally.",
            "deliverable_url": "https://github.com/institution/campus-safety-hackathon"
        }
    )
    assert resp_valid.status_code == 201
    assert resp_valid.json()["data"]["status"] == "verified"

def test_pass_01_and_02_passport_sharing_and_revocation(client):
    """PASS-01 & PASS-02: Passport share link is off by default, enabled with token, and revocable."""
    # Check default status
    resp_initial = client.get("/api/v1/me/skill-passport", headers={"X-User-Id": "usr-std-01"})
    assert resp_initial.status_code == 200
    assert resp_initial.json()["data"]["share_status"]["share_enabled"] is False

    # Enable share
    resp_enable = client.post(
        "/api/v1/me/skill-passport/share",
        headers={"X-User-Id": "usr-std-01"},
        json={"share_enabled": True, "expires_in_days": 15}
    )
    assert resp_enable.status_code == 200
    token = resp_enable.json()["data"]["share_token"]
    assert token is not None

    # Public fetch succeeds
    resp_public = client.get(f"/api/v1/public/passport/{token}")
    assert resp_public.status_code == 200
    assert "student_display_name" in resp_public.json()["data"]

    # Revoke share
    resp_revoke = client.delete("/api/v1/me/skill-passport/share", headers={"X-User-Id": "usr-std-01"})
    assert resp_revoke.status_code == 200

    # Public fetch now returns 404
    resp_revoked_fetch = client.get(f"/api/v1/public/passport/{token}")
    assert resp_revoked_fetch.status_code == 404

def test_mood_01_moodle_sync_idempotency(client):
    """MOOD-01: Repeated Moodle sync calls with the same key are idempotent."""
    key = "sync-test-batch-001"
    resp1 = client.post(
        f"/api/v1/integrations/moodle/sync?idempotency_key={key}",
        headers={"X-User-Id": "usr-til-01"}
    )
    assert resp1.status_code == 200
    assert resp1.json()["data"]["is_duplicate_call"] is False

    resp2 = client.post(
        f"/api/v1/integrations/moodle/sync?idempotency_key={key}",
        headers={"X-User-Id": "usr-til-01"}
    )
    assert resp2.status_code == 200
    assert resp2.json()["data"]["is_duplicate_call"] is True
