"""
Comprehensive Rigor & Anti-Cheating Verification Tests:
1. Blocks student direct completion bypass (`POST /tracks/modules/{id}/progress` with `completed`)
2. Enforces 4-phase study checklist cap (max 40% before evidence + exam)
3. Rejects placeholder deliverable URLs, leaked API secrets, spam reflections, and sub-1.5h labs
4. Verifies dynamic option/question shuffling and single-use attempt_token binding
5. Verifies Faculty AI Tool Lab Verification Queue (`demonstrated` -> `faculty_verified`, `request_revision`, and cooldown reset)
"""
from app.models import ToolUseEvidence, StudentModuleProgress


def test_student_direct_completion_bypass_blocked(client):
    """Student cannot self-mark a module `completed` via shortcut endpoint."""
    resp = client.post(
        "/api/v1/tracks/modules/mod-da-01/progress",
        headers={"X-User-Id": "usr-std-02"},
        json={"status": "completed", "progress_percent": 100}
    )
    assert resp.status_code == 400
    assert "Direct completion bypass is disabled" in resp.json()["detail"]


def test_study_checklist_advances_capped_at_40_percent(client):
    """Checking all 4 roadmap study phases advances prep to 40% without completing module."""
    headers = {"X-User-Id": "usr-std-02"}
    for phase in ["phase_1", "phase_2", "phase_3", "phase_4"]:
        r = client.post(
            "/api/v1/tracks/modules/mod-da-01/checklist",
            headers=headers,
            json={"phase_key": phase, "completed": True}
        )
        assert r.status_code == 200
    last_data = r.json()["data"]
    assert last_data["done_phases"] == 4
    assert last_data["progress_percent"] == 40
    assert last_data["status"] == "in_progress"


def test_evidence_gate_rejects_placeholders_secrets_and_fluff(client):
    """Evidence evaluator catches dummy URLs, leaked OpenAI keys, spam prose, and <1.5h effort."""
    headers = {"X-User-Id": "usr-std-02"}
    base_valid = {
        "tool_used": "YData Profiling",
        "artifact_url": "https://colab.research.google.com/drive/1AbCDefGhIjkLmNoP",
        "prompt_log": "Generated leakage-safe ColumnTransformer pipeline splitting X_train before IterativeImputer and RobustScaler fits.",
        "bug_caught_and_fixed": "AI initially ran fit_transform on full dataset before train_test_split causing distribution leakage; fixed strictly inside Pipeline.",
        "output_snippet": "pytest tests/test_clean.py -> 9 passed, 0 NaNs remaining after transform",
        "reflection": "Learned why MNAR income missingness requires binary missing indicators and verified zero data leakage across holdout split.",
        "hours_spent": 2.5
    }

    # 1. Placeholder URL blocked
    bad_url = dict(base_valid, artifact_url="https://github.com/student/module-practice-evidence")
    r_url = client.post("/api/v1/assessments/modules/mod-da-01/submit-evidence", headers=headers, json=bad_url)
    assert r_url.status_code == 400
    assert "placeholder" in r_url.json()["detail"]["message"].lower()

    # 2. Leaked OpenAI secret blocked
    bad_secret = dict(base_valid, output_snippet="Running client with OPENAI_API_KEY=sk-proj-abc1234567890xyz987654321 worked cleanly")
    r_sec = client.post("/api/v1/assessments/modules/mod-da-01/submit-evidence", headers=headers, json=bad_secret)
    assert r_sec.status_code == 400
    assert "SECURITY BLOCK" in r_sec.json()["detail"]["message"]

    # 3. Repetitive spam text blocked
    bad_spam = dict(base_valid, bug_caught_and_fixed="test test test test test test test test test test test test")
    r_spam = client.post("/api/v1/assessments/modules/mod-da-01/submit-evidence", headers=headers, json=bad_spam)
    assert r_spam.status_code == 400

    # 4. Unrealistic short time blocked
    bad_hours = dict(base_valid, hours_spent=0.5)
    r_hrs = client.post("/api/v1/assessments/modules/mod-da-01/submit-evidence", headers=headers, json=bad_hours)
    assert r_hrs.status_code == 400
    assert "1.5 hours" in r_hrs.json()["detail"]["message"]


def test_shuffled_quiz_and_faculty_verification_workflow(client, db_session):
    """Verify real proof submission -> honest 'demonstrated' passport -> attempt_token check -> Faculty audit."""
    std_headers = {"X-User-Id": "usr-std-02"}
    fac_headers = {"X-User-Id": "usr-fac-01"}

    # 1. Submit genuine evidence for DAML-101
    ev_resp = client.post(
        "/api/v1/assessments/modules/mod-da-01/submit-evidence",
        headers=std_headers,
        json={
            "tool_used": "YData Profiling",
            "artifact_url": "https://colab.research.google.com/drive/1AbCDefGhIjkLmNoP_real",
            "prompt_log": "Generated leakage-safe ColumnTransformer pipeline splitting X_train before IterativeImputer and RobustScaler fits.",
            "bug_caught_and_fixed": "AI initially ran fit_transform on full dataset before train_test_split causing leakage; refactored strictly inside sklearn Pipeline.",
            "output_snippet": "YData Profiling: 0 post-pipeline NaNs, outlier IQR skew reduced from 4.8 to 0.6",
            "reflection": "Learned how MNAR missingness behaves differently from MCAR and verified our test assertions catch unknown categorical values cleanly.",
            "hours_spent": 3.0
        }
    )
    assert ev_resp.status_code == 200, ev_resp.text
    ev_data = ev_resp.json()["data"]
    assert ev_data["evidence_score"] >= 80
    assert ev_data["quiz_unlocked"] is True

    # Honest Rule #7 check: must be 'demonstrated' (NOT self-certified 'faculty_verified') before faculty acts!
    te = db_session.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == "usr-std-02",
        ToolUseEvidence.artifact_ref == "https://colab.research.google.com/drive/1AbCDefGhIjkLmNoP_real"
    ).first()
    assert te is not None
    assert te.proficiency_level == "demonstrated"

    # 2. Forged/bad attempt_token submission fails
    bad_tok = client.post(
        "/api/v1/assessments/modules/mod-da-01/quiz-submit",
        headers=std_headers,
        json={"answers": {"da101_q1": "fake"}, "attempt_token": "forged-token-999"}
    )
    assert bad_tok.status_code == 400

    # 3. Verify two consecutive faculty quiz fetches shuffle options dynamically
    q1_resp = client.get("/api/v1/assessments/modules/mod-da-01/quiz", headers=fac_headers).json()["data"]
    q2_resp = client.get("/api/v1/assessments/modules/mod-da-01/quiz", headers=fac_headers).json()["data"]
    assert q1_resp["attempt_token"] != q2_resp["attempt_token"]
    # Option order or question order differs cleanly
    order1 = [q["id"] + ":" + q["options"][0] for q in q1_resp["questions"]]
    order2 = [q["id"] + ":" + q["options"][0] for q in q2_resp["questions"]]
    assert order1 != order2

    # 4. Faculty checks Tool Evidence Queue -> sees usr-std-02's submission & promotes to faculty_verified
    queue_resp = client.get("/api/v1/assessments/faculty/evidence-queue", headers=fac_headers)
    assert queue_resp.status_code == 200
    items = queue_resp.json()["data"]
    target = next((i for i in items if i["progress_id"] == ev_data["progress_id"]), None)
    assert target is not None
    assert target["evidence_status"] == "submitted"
    assert "columntransformer pipeline" in target["prompt_log"].lower()

    # Student cannot verify own or peer evidence (RBAC 403)
    std_audit = client.post(
        f"/api/v1/assessments/faculty/evidence/{target['progress_id']}/review",
        headers=std_headers,
        json={"decision": "verify", "feedback": "Self approve attempt"}
    )
    assert std_audit.status_code == 403

    # Faculty verifies tool proficiency -> Skill Passport updates to faculty_verified!
    fac_audit = client.post(
        f"/api/v1/assessments/faculty/evidence/{target['progress_id']}/review",
        headers=fac_headers,
        json={"decision": "verify", "feedback": "Verified clean sklearn pipeline avoiding train-test leakage."}
    )
    assert fac_audit.status_code == 200
    db_session.refresh(te)
    assert te.proficiency_level == "faculty_verified"

    # 5. Faculty can also request revision cleanly -> marks needs_revision & locks unapproved progress
    rev_resp = client.post(
        f"/api/v1/assessments/faculty/evidence/{target['progress_id']}/review",
        headers=fac_headers,
        json={"decision": "request_revision", "feedback": "Attach confusion matrix comparison and Colab share output."}
    )
    assert rev_resp.status_code == 200
    prog = db_session.query(StudentModuleProgress).filter(StudentModuleProgress.id == target["progress_id"]).first()
    assert prog.evidence_status == "needs_revision"
    assert prog.status == "in_progress"
