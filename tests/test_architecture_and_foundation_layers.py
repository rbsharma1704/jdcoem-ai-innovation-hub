"""
Tests for Systems Architecture, Foundation Layers & LLD Blueprints.
Verifies adoption of production engineering standards derived from the masterclass.
"""

import pytest
from app.models import StudentProject

STUDENT_HEADERS = {"X-User-Id": "usr-std-01"}
FACULTY_HEADERS = {"X-User-Id": "usr-fac-01"}
HOD_HEADERS = {"X-User-Id": "usr-hod-01"}


def test_get_architecture_overview(client):
    """Verifies that the architecture overview endpoint returns all foundational pillars."""
    response = client.get("/api/v1/architecture/overview", headers=STUDENT_HEADERS)
    assert response.status_code == 200
    data = response.json()["data"]

    # Verify 3-Floor Foundation Model
    assert "three_floor_foundation" in data
    assert len(data["three_floor_foundation"]["floors"]) == 3
    assert data["three_floor_foundation"]["floors"][0]["floor_number"] == 1
    assert "Software Engineering" in data["three_floor_foundation"]["floors"][0]["name"]

    # Verify 4-Layer Responsibility Stack
    assert "four_layer_responsibility_stack" in data
    assert len(data["four_layer_responsibility_stack"]["layers"]) == 4

    # Verify HLD 4-Stage Production Pipeline
    assert "high_level_design" in data
    assert len(data["high_level_design"]["stages"]) == 4
    assert len(data["high_level_design"]["cross_cutting_controls"]) == 6

    # Verify 4 LLD Patterns
    assert "low_level_design_patterns" in data
    assert len(data["low_level_design_patterns"]) == 4
    codes = [p["code"] for p in data["low_level_design_patterns"]]
    assert "LLD-RAG-EVAL" in codes
    assert "LLD-WORKFLOW-AUTO" in codes
    assert "LLD-CONSTRAINED-AGENT" in codes
    assert "LLD-PAPER-TO-PROD" in codes

    # Verify 7 Industry Company Patterns
    assert "industry_company_patterns" in data
    assert len(data["industry_company_patterns"]) == 7
    companies = [c["company"] for c in data["industry_company_patterns"]]
    assert "Google" in companies
    assert "Meta" in companies
    assert "Microsoft" in companies
    assert "OpenAI" in companies
    assert "Anthropic" in companies

    # Verify 7 Mandatory Portfolio Artifacts
    assert "portfolio_seven_artifacts" in data
    assert len(data["portfolio_seven_artifacts"]["artifacts"]) == 7


def test_get_hld_and_cross_cutting_controls(client):
    """Verifies HLD stages and cross-cutting controls contract."""
    response = client.get("/api/v1/architecture/hld", headers=STUDENT_HEADERS)
    assert response.status_code == 200
    hld = response.json()["data"]

    stage_names = [s["name"] for s in hld["stages"]]
    assert any("Input" in name for name in stage_names)
    assert any("Retrieval" in name for name in stage_names)
    assert any("Model Execution" in name for name in stage_names)
    assert any("Validation" in name for name in stage_names)

    control_ids = [c["id"] for c in hld["cross_cutting_controls"]]
    assert "CTRL-01" in control_ids  # Cost Metering
    assert "CTRL-02" in control_ids  # Latency Budgets
    assert "CTRL-03" in control_ids  # Automated Evals


def test_get_lld_pattern_detail_and_code_template(client):
    """Verifies that each LLD pattern returns a runnable Python code template."""
    for pattern_code in ["LLD-RAG-EVAL", "LLD-WORKFLOW-AUTO", "LLD-CONSTRAINED-AGENT", "LLD-PAPER-TO-PROD"]:
        response = client.get(f"/api/v1/architecture/lld-patterns/{pattern_code}", headers=STUDENT_HEADERS)
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["code"] == pattern_code
        assert "full_code_template" in data
        assert "class " in data["full_code_template"]
        assert "BaseModel" in data["full_code_template"]


def test_portfolio_rubric_seven_artifacts(client):
    """Verifies the 7 mandatory portfolio artifacts specification."""
    response = client.get("/api/v1/architecture/portfolio-rubric", headers=STUDENT_HEADERS)
    assert response.status_code == 200
    rubric = response.json()["data"]
    artifacts = rubric["artifacts"]
    assert len(artifacts) == 7
    ids = [a["id"] for a in artifacts]
    for i in range(1, 8):
        assert f"ART-0{i}" in ids


def test_student_project_architecture_spec_save_and_retrieve(client, db_session):
    """Tests saving and retrieving a complete 7-artifact architecture specification for a student project."""
    # Ensure student has an active project
    db_session.query(StudentProject).filter(StudentProject.student_id == "usr-std-01").delete()
    db_session.commit()

    select_resp = client.post(
        "/api/v1/student-projects",
        headers=STUDENT_HEADERS,
        json={
            "cohort_id": "cohort-sem3-pilot",
            "project_kit_id": "kit-01",
            "mandatory": True
        }
    )
    assert select_resp.status_code == 201, select_resp.text
    project_id = select_resp.json()["data"]["id"]

    # Save 7-artifact specification
    payload = {
        "chosen_lld_pattern": "LLD-WORKFLOW-AUTO",
        "artifact_01_problem_context": "Targeting JDCOEM Examination cell handling 800+ re-evaluation grievances per semester, taking 45 hours weekly.",
        "artifact_02_architecture_diagram": "Webhook -> InputSanitizer -> EntityExtractorLLM -> DeterministicPydanticRules -> DBTransaction -> AuditLog",
        "artifact_03_conscious_tradeoffs": "Chose Llama-3-8B local quantized over GPT-4 API to preserve student grade data privacy and eliminate token cost.",
        "artifact_04_eval_suite": "Golden test set of 45 historical student queries with 94% target category precision and 0 hallucinated grades.",
        "artifact_05_failure_cases": "Unreadable scans trigger deterministic escalation to manual staff queue; ambiguity flag prevents auto-rejection.",
        "artifact_06_latency_cost_budget": "Average 1,200 input tokens, $0.00 cost via local server, P95 latency profiled at 1,150ms on M2 Ultra host.",
        "artifact_07_measurable_impact": "Reduces manual triage time by 72% (from 45h to 12h per week) with zero misrouted confidential grievances."
    }

    save_resp = client.post(
        f"/api/v1/architecture/student-projects/{project_id}/spec",
        json=payload,
        headers=STUDENT_HEADERS
    )
    assert save_resp.status_code == 200, save_resp.text
    res_data = save_resp.json()["data"]
    assert res_data["project_id"] == project_id
    assert res_data["passed_artifacts_count"] == 7
    assert res_data["readiness_percentage"] == 100
    assert res_data["is_production_ready"] is True

    # Retrieve spec as student
    get_resp = client.get(
        f"/api/v1/architecture/student-projects/{project_id}/spec",
        headers=STUDENT_HEADERS
    )
    assert get_resp.status_code == 200
    spec_retrieved = get_resp.json()["data"]["architecture_spec"]
    assert spec_retrieved["chosen_lld_pattern"] == "LLD-WORKFLOW-AUTO"
    assert spec_retrieved["readiness_percentage"] == 100

    # Retrieve spec as faculty
    fac_resp = client.get(
        f"/api/v1/architecture/student-projects/{project_id}/spec",
        headers=FACULTY_HEADERS
    )
    assert fac_resp.status_code == 200
    assert fac_resp.json()["data"]["is_complete"] is True
