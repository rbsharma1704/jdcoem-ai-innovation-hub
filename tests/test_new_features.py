import pytest


def test_coordinator_bulk_upload_and_sso(client):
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

def test_hod_analytics(client):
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

def test_competency_assessment_quiz_flow(client):
    from app.data.module_questions import MODULE_QUESTION_BANKS
    headers = {"X-User-Id": "usr-std-01"}

    # 1. Quiz should be gated before submitting AI Tool Lab Evidence
    locked_resp = client.get("/api/v1/assessments/modules/mod-swe-01/quiz", headers=headers)
    assert locked_resp.status_code == 403
    assert locked_resp.json()["detail"]["code"] == "EVIDENCE_REQUIRED"

    # 2. Submit valid AI Tool Proof-of-Work Lab
    ev_resp = client.post(
        "/api/v1/assessments/modules/mod-swe-01/submit-evidence",
        headers=headers,
        json={
            "tool_used": "Cursor IDE",
            "artifact_url": "https://github.com/arun-jdcoem/fastapi-rate-limiter-pr/pull/4",
            "prompt_log": "@workspace trace middleware.py and refactor per-IP sliding window rate limiter enforcing HTTP 429 with Retry-After and Pydantic v2 validation.",
            "bug_caught_and_fixed": "Cursor initially emitted Pydantic v1 @validator and omitted TTL eviction on old IP keys; switched to @field_validator and bounded cache eviction.",
            "output_snippet": "pytest tests/test_ratelimit.py -v -> 8 passed, Branch Coverage 94%",
            "reflection": "Learned how AST codebase mapping locates callers across routers and why TTL memory eviction prevents slow DoS exhaustion leaks on sliding-window middleware.",
            "hours_spent": 3.0
        }
    )
    assert ev_resp.status_code == 200, ev_resp.text
    assert ev_resp.json()["data"]["quiz_unlocked"] is True

    # 3. Fetch randomized scenario quiz using student auth header
    resp = client.get("/api/v1/assessments/modules/mod-swe-01/quiz", headers=headers)
    assert resp.status_code == 200, resp.text
    quiz = resp.json()["data"]
    assert len(quiz["questions"]) == 6
    assert quiz["passing_score_percent"] == 83
    assert quiz["attempt_token"]

    # Build real verified answers dynamically against module bank (options are shuffled!)
    answer_lookup = {q["id"]: q["correct_answer"] for q in MODULE_QUESTION_BANKS["mod-swe-01"]}
    answers = {q["id"]: answer_lookup[q["id"]] for q in quiz["questions"]}

    sub_resp = client.post(
        "/api/v1/assessments/modules/mod-swe-01/quiz-submit",
        json={"answers": answers, "attempt_token": quiz["attempt_token"]},
        headers=headers
    )
    assert sub_resp.status_code == 200, sub_resp.text
    res = sub_resp.json()["data"]
    assert res["passed"] is True
    assert res["score_percent"] == 100

def test_public_portfolio_and_resume(client):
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

def test_institutional_auth_endpoints(client):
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
