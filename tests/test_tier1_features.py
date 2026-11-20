"""
Test suite for Tier 1 Innovation Features:
1. Student Self-Analytics & 6-Track Competency Radar
2. Automated GitHub Repository Quality & Secrets Verification
3. HOD 1-Click NBA & NAAC Accreditation Report & Printable Dossier
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_student_self_analytics():
    """Verify student gets 6-track radar competencies, velocity, and AI recommendation."""
    resp = client.get(
        "/api/v1/students/usr-std-01/analytics",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()["data"]

    assert "student" in data
    assert data["student"]["name"] == "Arun Kumar"

    # Radar competencies
    assert "radar_competencies" in data
    assert len(data["radar_competencies"]) == 6
    track_codes = [r["track_code"] for r in data["radar_competencies"]]
    assert "TRACK-01" in track_codes
    assert "TRACK-03" in track_codes

    # Learning velocity
    velocity = data["velocity"]
    assert "overall_mastery_index" in velocity
    assert "cohort_percentile" in velocity
    assert velocity["cohort_percentile"] >= 90

    # AI recommendation
    rec = data["ai_recommendation"]
    assert "target_track" in rec
    assert "recommended_module" in rec
    assert "skill_gain" in rec


def test_github_repo_verification():
    """Verify automated audit of GitHub repository."""
    payload = {
        "repo_url": "https://github.com/jdcoem-student/enterprise-rag-agent",
        "project_id": "proj-rag-01"
    }
    resp = client.post(
        "/api/v1/verify/github",
        json=payload,
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 200, resp.text
    res = resp.json()
    data = res["data"]

    assert data["repository"]["owner"] == "jdcoem-student"
    assert data["repository"]["name"] == "enterprise-rag-agent"
    assert data["overall_score"] >= 60
    assert data["is_verified"] is True
    assert "JDCOEM-GH-VERIFIED-" in data["verification_stamp"]
    assert len(data["checklist"]) == 5
    assert "ai_tools_detected" in data


def test_github_repo_invalid_url_rejected():
    """Verify invalid URL is rejected with 400 error."""
    payload = {"repo_url": "not-a-valid-github-url"}
    resp = client.post(
        "/api/v1/verify/github",
        json=payload,
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 400


def test_hod_nba_naac_report_endpoints():
    """Verify HOD accreditation summary and printable dossier endpoints."""
    # JSON Summary endpoint
    resp = client.get(
        "/api/v1/hod/reports/nba-summary?branch=dept-ai-01&semester=3",
        headers={"X-User-Id": "usr-val-01"}
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()["data"]
    assert "JD College of Engineering and Management" in data["institution"]
    assert "criteria_evidence" in data
    assert "nba_criterion_2_2" in data["criteria_evidence"]
    assert "naac_criterion_2_6" in data["criteria_evidence"]
    po_breakdown = data["criteria_evidence"]["naac_criterion_2_6"]["po_breakdown"]
    assert any("PO-5" in po["po"] for po in po_breakdown)

    # Printable HTML dossier endpoint
    resp_html = client.get("/api/v1/hod/reports/nba-export?semester=3")
    assert resp_html.status_code == 200
    assert "text/html" in resp_html.headers["content-type"]
    assert "NBA TIER-II & NAAC" in resp_html.text
    assert "JD College of Engineering and Management" in resp_html.text


def test_public_portfolio_standalone_html_pages():
    """Verify public standalone HTML portfolio and resume pages load with full metadata."""
    # 1. Public Portfolio Webpage by user_id
    resp = client.get("/portfolio/usr-std-01")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "Arun Kumar" in resp.text
    assert "JD College of Engineering and Management" in resp.text
    assert "Cryptographic Provenance Stamp" in resp.text
    assert "Verified Industry Capstone Projects" in resp.text

    # 2. Public Portfolio Webpage by Roll Number
    resp_roll = client.get("/portfolio/STU2026001")
    assert resp_roll.status_code == 200
    assert "Arun Kumar" in resp_roll.text

    # 3. Public Harvard ATS Resume Webpage
    resp_resume = client.get("/portfolio/usr-std-01/resume")
    assert resp_resume.status_code == 200
    assert "text/html" in resp_resume.headers["content-type"]
    assert "Harvard ATS Resume" in resp_resume.text
    assert "Technical Skills &amp; AI Stack" in resp_resume.text


