import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_coordinator_bulk_upload_and_sso():
    # 1. Bulk upload students as Coordinator / TIL Admin
    csv_payload = """semester,branch,roll_no,name,email
Semester 3,AIDS,STU2026999,Test Student One,test.one@jdcoem.ac.in
Semester 3,AIDS,STU2026998,Test Student Two,test.two@jdcoem.ac.in"""

    response = client.post(
        "/api/v1/coordinator/students/bulk-upload",
        json={
            "csv_data": csv_payload,
            "branch_default": "AIDS",
            "semester_default": "Semester 3"
        },
        headers={"X-User-Id": "usr-til-01"}
    )
    assert response.status_code == 200
    data = response.json()
    assert (data["data"]["created_count"] + data["data"]["updated_count"]) >= 2

    # 2. Verify Google SSO login simulation
    sso_resp = client.post(
        "/api/v1/coordinator/google-sso-login",
        json={"email": "test.one@jdcoem.ac.in"}
    )
    assert sso_resp.status_code == 200
    sso_data = sso_resp.json()
    assert sso_data["data"]["email"] == "test.one@jdcoem.ac.in"
    assert "STUDENT" in sso_data["data"]["roles"]

def test_hod_analytics():
    # HOD or Admin fetching analytics
    resp = client.get(
        "/api/v1/hod/analytics?branch=AIDS",
        headers={"X-User-Id": "usr-val-01"}
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "kpis" in data
    assert "top_ai_tools" in data
    assert "nba_po_attainment" in data
    assert data["department"]["code"] == "AIDS"

def test_competency_assessment_quiz_flow():
    # 1. Fetch quiz for module
    resp = client.get("/api/v1/assessments/modules/mod-swe-01/quiz")
    assert resp.status_code == 200
    quiz = resp.json()["data"]
    assert len(quiz["questions"]) > 0
    q1 = quiz["questions"][0]
    assert "id" in q1
    assert "question" in q1
    assert "options" in q1

    # 2. Submit passing answers
    answers = {
        "q1": "It enables semantic symbol resolution across imported modules rather than raw keyword matches.",
        "q2": 1,
        "q3": "Human-in-the-Loop (HITL) approval gates and strictly typed function parameter schemas."
    }
    sub_resp = client.post(
        "/api/v1/assessments/modules/mod-swe-01/quiz-submit",
        json={"answers": answers},
        headers={"X-User-Id": "usr-std-01"}
    )
    assert sub_resp.status_code == 200
    res = sub_resp.json()["data"]
    assert res["passed"] is True
    assert res["score_percent"] == 100

def test_public_portfolio_and_resume():
    # 1. Fetch Public Portfolio
    port_resp = client.get("/api/v1/public/portfolio/usr-std-01")
    assert port_resp.status_code == 200
    port_data = port_resp.json()["data"]
    assert port_data["student_profile"]["name"] == "Arun Kumar"
    assert "verification_metadata" in port_data
    assert "ai_tool_passport" in port_data

    # 2. Fetch Harvard ATS Resume
    resume_resp = client.get("/api/v1/public/portfolio/usr-std-01/resume")
    assert resume_resp.status_code == 200
    resume_data = resume_resp.json()["data"]
    assert resume_data["header"]
    assert resume_data["technical_skills"]
    assert resume_data["verified_projects"]

def test_institutional_auth_endpoints():
    # 1. Google Workspace login
    g_resp = client.post(
        "/api/v1/auth/login-google",
        json={"email": "arun.kumar@jdcoem.ac.in"}
    )
    assert g_resp.status_code == 200
    g_data = g_resp.json()
    assert g_data["status"] == "authenticated"
    assert g_data["data"]["display_name"] == "Arun Kumar"
    assert "STUDENT" in g_data["data"]["roles"]

    # 2. Reject non-institutional email
    bad_resp = client.post(
        "/api/v1/auth/login-google",
        json={"email": "random@gmail.com"}
    )
    assert bad_resp.status_code == 400

    # 3. Credentials login (Roll number)
    c_resp = client.post(
        "/api/v1/auth/login-credentials",
        json={"identifier": "STU2026001", "password": "any"}
    )
    assert c_resp.status_code == 200
    assert c_resp.json()["data"]["id"] == "usr-std-01"
