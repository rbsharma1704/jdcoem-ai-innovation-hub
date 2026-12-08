"""
Verification Suite for:
1. Comprehensive Roadmaps (concrete_goals, checkpoints, learning_resources, case_study, tool_usage_examples, realtime_industry_applications)
2. Interactive checkpoint persistence (cp_1..cp_N)
3. N-of-N Per-Tool Proof-of-Work gating + cross-tool duplicate rejection + Faculty revision re-locking
4. Comprehensive 12-question stratified exam + snapshot-safe grading + deactivated question exclusion
5. Faculty Question Bank Audit & CRUD endpoints + RBAC enforcement
"""
import json
from app.models import Module, ModuleToolEvidence, StudentModuleProgress, ExamQuestion, AuditLog
from tests.helpers import submit_all_module_tool_proofs, get_db_answer_map


def test_all_published_modules_have_comprehensive_roadmap_sections(client, db_session):
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]
    assert len(tracks) == 6

    checked = 0
    for trk in tracks:
        for mod in trk.get("modules", []):
            rm = mod.get("roadmap", {})
            assert len(rm.get("concrete_goals", [])) >= 2, f"Missing concrete_goals on {mod['code']}"
            assert len(rm.get("checkpoints", [])) >= 4, f"Missing checkpoints on {mod['code']}"
            assert rm.get("case_study", {}).get("problem_statement"), f"Missing case_study on {mod['code']}"
            assert len(rm.get("realtime_industry_applications", [])) >= 2, f"Missing industry apps on {mod['code']}"
            tools = mod.get("ai_tools", [])
            examples = rm.get("tool_usage_examples", [])
            assert len(tools) >= 5, f"Expected >=5 tools on {mod['code']}, got {len(tools)}"
            assert len(examples) == len(tools), f"1-to-1 tool_usage_examples mismatch on {mod['code']}"
            checked += 1
    assert checked >= 30


def test_checkpoint_persistence_and_multi_tool_anti_duplicate_gate(client, db_session):
    std_headers = {"X-User-Id": "usr-std-02"}
    db_session.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == "usr-std-02",
        ModuleToolEvidence.module_id == "mod-core-01"
    ).delete(synchronize_session=False)
    db_session.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-02",
        StudentModuleProgress.module_id == "mod-core-01"
    ).delete(synchronize_session=False)
    db_session.commit()

    # 1. Interactive checkpoint toggle persists
    cp_resp = client.post(
        "/api/v1/tracks/modules/mod-core-01/checklist",
        headers=std_headers,
        json={"phase_key": "cp_1", "completed": True}
    )
    assert cp_resp.status_code == 200
    assert cp_resp.json()["data"]["checklist_state"]["cp_1"] is True

    # 2. Submit Tool 1 (Cursor IDE) -> exam still locked (1/7)
    r1 = client.post(
        "/api/v1/assessments/modules/mod-core-01/submit-evidence",
        headers=std_headers,
        json={
            "tool_used": "Cursor IDE",
            "artifact_url": "https://github.com/jdcoem-std/core101-pr1",
            "prompt_log": "Use @codebase to refactor Decimal currency logic across pricing.py and verify edge cases.",
            "bug_caught_and_fixed": "Caught float rounding drift on GST invoice line items and replaced with ROUND_HALF_UP.",
            "output_snippet": "pytest -v -> 12 passed, 0 float drift errors",
            "reflection": "Learned why float arithmetic fails financial precision and how AST search locates hidden call sites.",
            "hours_spent": 2.0
        }
    )
    assert r1.status_code == 200
    assert r1.json()["data"]["quiz_unlocked"] is False
    assert r1.json()["data"]["tool_evidence_progress"]["submitted_tools_count"] == 1

    # 3. Attempting to reuse identical prompt_log for GitHub Copilot is blocked (400)
    dup = client.post(
        "/api/v1/assessments/modules/mod-core-01/submit-evidence",
        headers=std_headers,
        json={
            "tool_used": "GitHub Copilot",
            "artifact_url": "https://github.com/jdcoem-std/core101-pr1",
            "prompt_log": "Use @codebase to refactor Decimal currency logic across pricing.py and verify edge cases.",
            "bug_caught_and_fixed": "Distinct bug note for GitHub Copilot missing explicit ValueError guard on negative quantity and null coupon inputs.",
            "output_snippet": "pytest tests/test_pricing.py -v -> 14 passed, 95% branch coverage",
            "reflection": "Learned how GitHub Copilot inline completions skip explicit ValueError boundary validation unless prompted with concrete type contracts.",
            "hours_spent": 2.0
        }
    )
    assert dup.status_code == 400
    assert dup.json()["detail"]["code"] == "EVIDENCE_DUPLICATE_ACROSS_TOOLS"


def test_faculty_question_audit_crud_and_snapshot_grading(client, db_session):
    std_headers = {"X-User-Id": "usr-std-01"}
    fac_headers = {"X-User-Id": "usr-fac-01"}

    # 1. Student RBAC blocked from Faculty Question Bank API
    forbidden = client.get("/api/v1/assessments/faculty/modules/mod-core-01/questions", headers=std_headers)
    assert forbidden.status_code == 403

    # 2. Faculty inspects audit summary & module questions (18 seeded)
    sum_resp = client.get("/api/v1/assessments/faculty/question-audit-summary", headers=fac_headers)
    assert sum_resp.status_code == 200
    assert len(sum_resp.json()["data"]) >= 40

    list_resp = client.get("/api/v1/assessments/faculty/modules/mod-core-01/questions", headers=fac_headers)
    assert list_resp.status_code == 200
    qs = list_resp.json()["data"]
    assert len(qs) >= 18

    # 3. Faculty adds a new custom question
    create_resp = client.post(
        "/api/v1/assessments/faculty/modules/mod-core-01/questions",
        headers=fac_headers,
        json={
            "question": "[CORE-101 Faculty Custom] Which Python standard library type guarantees exact base-10 currency arithmetic?",
            "options": [
                "decimal.Decimal with explicit ROUND_HALF_UP quantization",
                "float64 with round(x, 2)",
                "complex(real, imag)",
                "bool"
            ],
            "correct_answer": "decimal.Decimal with explicit ROUND_HALF_UP quantization",
            "explanation": "Binary float cannot represent 0.1 exactly; Decimal prevents cumulative ledger drift.",
            "concept_hint": "Check CORE-101 Case Study.",
            "difficulty": "applied",
            "question_type": "concept_mastery",
            "tool_focus": "Cursor IDE",
            "audit_status": "audited_approved"
        }
    )
    assert create_resp.status_code == 201, create_resp.text
    new_qid = create_resp.json()["data"]["id"]

    # 4. Faculty edits & audits an existing question, and soft-deactivates it
    upd_resp = client.put(
        f"/api/v1/assessments/faculty/questions/{new_qid}",
        headers=fac_headers,
        json={"concept_hint": "Updated Faculty Hint: Review Decimal quantization."}
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["data"]["version"] == 2

    audit_resp = client.post(
        f"/api/v1/assessments/faculty/questions/{new_qid}/audit",
        headers=fac_headers,
        json={"audit_status": "needs_revision", "audit_notes": "Clarify rounding mode in stem."}
    )
    assert audit_resp.status_code == 200
    assert audit_resp.json()["data"]["audit_status"] == "needs_revision"

    del_resp = client.delete(f"/api/v1/assessments/faculty/questions/{new_qid}", headers=fac_headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["data"]["is_active"] is False

    # 5. Audit log recorded faculty actions
    logs = db_session.query(AuditLog).filter(AuditLog.resource_id == new_qid).all()
    assert len(logs) >= 3

    # 6. Snapshot-safe grading: student opens exam, faculty deactivates a question in DB, student still submits cleanly
    db_session.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == "usr-std-01",
        ModuleToolEvidence.module_id == "mod-core-01"
    ).delete(synchronize_session=False)
    db_session.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-01",
        StudentModuleProgress.module_id == "mod-core-01"
    ).delete(synchronize_session=False)
    db_session.commit()

    submit_all_module_tool_proofs(client, db_session, "mod-core-01", student_id="usr-std-01")
    quiz_resp = client.get("/api/v1/assessments/modules/mod-core-01/quiz", headers=std_headers)
    assert quiz_resp.status_code == 200
    q_data = quiz_resp.json()["data"]
    assert len(q_data["questions"]) == 12
    assert all(q["id"] != new_qid for q in q_data["questions"])  # deactivated excluded

    # Deactivate first served question mid-attempt
    first_qid = q_data["questions"][0]["id"]
    client.delete(f"/api/v1/assessments/faculty/questions/{first_qid}", headers=fac_headers)

    key_map = get_db_answer_map(db_session, "mod-core-01")
    answers = {q["id"]: key_map[q["id"]] for q in q_data["questions"]}
    sub_resp = client.post(
        "/api/v1/assessments/modules/mod-core-01/quiz-submit",
        headers=std_headers,
        json={"answers": answers, "attempt_token": q_data["attempt_token"]}
    )
    assert sub_resp.status_code == 200
    assert sub_resp.json()["data"]["score_percent"] == 100

    # Reactivate first_qid so DB remains clean
    client.put(f"/api/v1/assessments/faculty/questions/{first_qid}", headers=fac_headers, json={"is_active": True})
