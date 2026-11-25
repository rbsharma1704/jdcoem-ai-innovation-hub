"""
Tests for High-Impact Student & Faculty Features:
1. Faculty 1-Click AI Rubric Evaluator (POST /api/v1/reviews/{case_id}/ai-draft-rubric)
2. Student Pre-Submission AI Code Auditor (POST /api/v1/submissions/pre-flight-check)
3. Autonomous Continuous Internal Evaluation (CIE) Marksheet Exporter (GET /api/v1/hod/reports/cie-marksheet)
"""
import pytest
from app.models import ReviewCase, Submission, StudentProject


def test_faculty_ai_draft_rubric_evaluation(client, db_session):
    """Verify faculty can auto-draft rubric evaluation for review queue cases."""
    # Ensure a review case exists
    case = db_session.query(ReviewCase).first()
    if not case:
        proj = db_session.query(StudentProject).filter(StudentProject.student_id == "usr-std-01").first()
        if not proj:
            proj = StudentProject(
                student_id="usr-std-01",
                cohort_id="cohort-sem3-pilot",
                project_kit_id="kit-01",
                title="AI Powered Student Assistance Platform",
                mandatory=True,
                difficulty_level=1,
                status="active"
            )
            db_session.add(proj)
            db_session.commit()

        sub = db_session.query(Submission).filter(Submission.student_project_id == proj.id).first()
        if not sub:
            sub = Submission(
                student_project_id=proj.id,
                milestone_id="ms-01",
                attempt_number=1,
                summary="Implemented complete FastAPI architecture with LangChain agent and unit tests using pytest.",
                status="submitted"
            )
            db_session.add(sub)
            db_session.commit()

        case = ReviewCase(
            student_project_id=proj.id,
            submission_id=sub.id,
            trigger_type="audit_sample",
            status="open"
        )
        db_session.add(case)
        db_session.commit()

    # 1. Student should be denied (403 Forbidden)
    student_resp = client.post(
        f"/api/v1/reviews/{case.id}/ai-draft-rubric",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert student_resp.status_code == 403

    # 2. Faculty Assessor can draft rubric
    fac_resp = client.post(
        f"/api/v1/reviews/{case.id}/ai-draft-rubric",
        headers={"X-User-Id": "usr-fac-01"}
    )
    assert fac_resp.status_code == 200, fac_resp.text
    res = fac_resp.json()["data"]

    assert res["case_id"] == case.id
    assert res["total_marks_25"] >= 10
    assert res["total_marks_100"] >= 40
    assert res["recommended_decision"] in ["competent", "needs_improvement"]
    assert "draft_feedback" in res
    assert len(res["draft_feedback"]) > 50
    assert "criteria_breakdown" in res

    criteria = res["criteria_breakdown"]
    assert "functionality" in criteria
    assert "code_quality" in criteria
    assert "ai_tool_usage" in criteria
    assert "security" in criteria
    assert "documentation" in criteria

    assert len(res["key_strengths"]) >= 1
    assert len(res["suggested_improvements"]) >= 1


def test_student_preflight_code_audit(client):
    """Verify pre-submission code auditor performs checks and returns mock viva questions."""
    # 1. Clean valid submission
    clean_payload = {
        "milestone_number": 2,
        "deliverable_url": "https://github.com/jdcoem-student/ai-traffic-monitoring",
        "summary": "Implemented FastAPI backend integrated with LangChain agent and YOLOv8 pipeline. Added pytest unit tests and Dockerfile.",
        "ai_tools_used": "GitHub Copilot, Cursor IDE"
    }
    resp = client.post(
        "/api/v1/submissions/pre-flight-check",
        json=clean_payload,
        headers={"X-User-Id": "usr-std-01"}
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()["data"]

    assert data["passed_preflight"] is True
    assert data["readiness_score"] >= 80
    assert len(data["checks"]) == 5
    assert len(data["mock_viva_questions"]) == 3
    assert len(data["actionable_tips"]) >= 1

    # 2. Submission with leaked secret (should fail security check)
    leaked_payload = {
        "milestone_number": 1,
        "deliverable_url": "https://github.com/jdcoem-student/leak-test",
        "summary": "Integrated OpenAI using sk-proj-1234567890abcdef1234567890 in main.py for model inference.",
        "ai_tools_used": "ChatGPT"
    }
    leak_resp = client.post(
        "/api/v1/submissions/pre-flight-check",
        json=leaked_payload,
        headers={"X-User-Id": "usr-std-01"}
    )
    assert leak_resp.status_code == 200
    leak_data = leak_resp.json()["data"]

    assert leak_data["passed_preflight"] is False
    sec_check = next((c for c in leak_data["checks"] if c["name"] == "Security & Secrets Hygiene"), None)
    assert sec_check is not None
    assert sec_check["status"] == "fail"
    assert "CRITICAL" in sec_check["details"]


def test_hod_cie_marksheet_json_and_csv(client):
    """Verify autonomous CIE marksheet export in both JSON and CSV formats."""
    # 1. Unauthorized student access check
    student_resp = client.get(
        "/api/v1/hod/reports/cie-marksheet",
        headers={"X-User-Id": "usr-std-01"}
    )
    assert student_resp.status_code == 403

    # 2. Authorized HOD JSON report
    hod_resp = client.get(
        "/api/v1/hod/reports/cie-marksheet?format=json",
        headers={"X-User-Id": "usr-hod-01"}
    )
    assert hod_resp.status_code == 200, hod_resp.text
    data = hod_resp.json()

    assert "meta" in data
    assert "JD College of Engineering and Management (An Autonomous Institute)" in data["meta"]["institution"]
    assert data["meta"]["max_marks"] == 100
    assert data["meta"]["pass_marks"] == 50
    assert "grade_distribution" in data
    assert "students" in data
    assert len(data["students"]) > 0

    first_student = data["students"][0]
    assert "roll_no" in first_student
    assert "student_name" in first_student
    assert "m1_marks_25" in first_student
    assert "m2_marks_25" in first_student
    assert "m3_marks_25" in first_student
    assert "m4_marks_25" in first_student
    assert "total_cie_100" in first_student
    assert "grade" in first_student
    assert "exam_status" in first_student

    # 3. Faculty Assessor CSV export
    csv_resp = client.get(
        "/api/v1/hod/reports/cie-marksheet?format=csv",
        headers={"X-User-Id": "usr-fac-01"}
    )
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.headers["content-type"]
    assert "attachment; filename=" in csv_resp.headers["content-disposition"]
    assert "JDCOEM_CIE_Marksheet" in csv_resp.headers["content-disposition"]

    csv_text = csv_resp.text
    assert "# JD COLLEGE OF ENGINEERING AND MANAGEMENT (AN AUTONOMOUS INSTITUTE)" in csv_text
    assert "Roll_No,Student_Name,Department,Semester" in csv_text
    assert "Total_CIE_100,Grade,Exam_Eligibility_Status" in csv_text
