"""
Comprehensive Verification Suite for JDCOEM_AI_Hub_Curriculum_Spec_v4.3.md:
1. Universal Onboarding Module AI-000 (pledge + 10-Q >=90% quiz)
2. Central ToolRegistry (12 slots, free parity, Tome replaced by Slidev)
3. Dynamic N+2 Micro-Courses (Part A Mobile + Part B Lab + Lesson N+2) across all 45 modules
4. Track-Flavored choice_slots equivalence mobility (CORE-201 Great Expectations vs Playwright)
5. CampusProxy, 3-Step Hint Ladder, Pre-Flight Check, EvidenceVault SHA-256 archival
6. 24 live questions/module, unseen-first Attempt 2, bilingual glossary, Portfolio Jury Viva, Optional Gold, BlackoutWindows & Pilot Outcomes
"""
from app.models import Module, ExamQuestion, EvidenceVaultRecord, ModuleToolEvidence, StudentModuleProgress
from tests.helpers import get_db_answer_map, submit_all_module_tool_proofs


def test_v43_onboarding_ai000_pledge_and_quiz(client, db_session):
    std = {"X-User-Id": "usr-std-01"}
    ob = client.get("/api/v1/tracks/onboarding/ai-000", headers=std)
    assert ob.status_code == 200
    assert len(ob.json()["data"]["lessons"]) == 3

    pledge = client.post(
        "/api/v1/tracks/onboarding/ai-000/pledge",
        headers=std,
        json={"privacy_notice_accepted": True, "integrity_pledge_accepted": True, "preferred_language": "hi-en"}
    )
    assert pledge.status_code == 200
    assert pledge.json()["data"]["quiz_unlocked"] is True

    qz = client.get("/api/v1/assessments/modules/mod-onboard-00/quiz", headers=std)
    assert qz.status_code == 200
    q_data = qz.json()["data"]
    assert q_data["passing_score_percent"] == 90
    assert len(q_data["questions"]) == 10
    assert "hallucination" in q_data["bilingual_glossary"]

    ans_map = get_db_answer_map(db_session, "mod-onboard-00")
    sub = client.post(
        "/api/v1/assessments/modules/mod-onboard-00/quiz-submit",
        headers=std,
        json={"answers": {q["id"]: ans_map[q["id"]] for q in q_data["questions"]}, "attempt_token": q_data["attempt_token"]}
    )
    assert sub.status_code == 200
    assert sub.json()["data"]["passed"] is True


def test_v43_tool_registry_n_plus_2_and_24_questions(client, db_session):
    fac = {"X-User-Id": "usr-fac-01"}
    reg = client.get("/api/v1/assessments/faculty/tool-registry", headers=fac)
    assert reg.status_code == 200
    slots = reg.json()["data"]
    assert len(slots) >= 12
    assert all(s["cost_exposure"] in ("none", "campus_licence") for s in slots)
    assert any(s["replacement_of"] == "Tome" for s in slots)

    # Student cannot access ToolRegistry or Pilot Outcomes (backend-only §0.7)
    assert client.get("/api/v1/assessments/faculty/tool-registry", headers={"X-User-Id": "usr-std-01"}).status_code == 403
    assert client.get("/api/v1/assessments/faculty/pilot-outcomes", headers={"X-User-Id": "usr-std-01"}).status_code == 403

    tracks = client.get("/api/v1/tracks").json()["data"]
    for trk in tracks:
        for mod in trk["modules"]:
            rm = mod["roadmap"]
            gc = rm["guided_course"]
            assert gc["n_plus_2_count"] == len(gc["lessons"])
            if gc.get("is_cohesive_pathway"):
                assert 13 <= len(gc["lessons"]) <= 15
                assert len(rm["tools_15_20_coverage"]) >= 5
            else:
                assert len(gc["lessons"]) == 21
                assert len(rm["tools_15_20_coverage"]) >= 15
            assert gc["is_20_practicals_pathway"] is True
            assert gc["lessons"][0]["lesson_kind"] == "industry_practical"
            assert gc["lessons"][-1]["lesson_kind"] == "capstone_exam_prep"
            assert rm["curriculum_version_id"] == "v2026.1"
            assert rm["plain_english_hook"]
            assert "target_roles" in rm["where_this_gets_you_hired"]
            # Tome must never appear in BIZ-501 tools
            assert all(t["name"] != "Tome" for t in mod["ai_tools"])

            q_cnt = db_session.query(ExamQuestion).filter(
                ExamQuestion.module_id == mod["id"],
                ExamQuestion.status == "live"
            ).count()
            assert q_cnt >= 24, f"Expected >=24 live questions on {mod['code']}, got {q_cnt}"


def test_v43_choice_slot_equivalence_campus_proxy_hints_preflight_vault_and_gold(client, db_session):
    std = {"X-User-Id": "usr-std-02"}
    fac = {"X-User-Id": "usr-fac-01"}

    # 1. CampusProxy virtual key & 3-Step Hint Ladder
    cp = client.get("/api/v1/tracks/me/campus-proxy", headers=std)
    assert cp.status_code == 200
    assert cp.json()["data"]["virtual_key_masked"].startswith("cpk-jdcoem-")

    h1 = client.post("/api/v1/tracks/modules/mod-core-02/hint-ladder", headers=std, json={"lesson_id": "lesson_2", "step": 1})
    assert h1.status_code == 200 and h1.json()["data"]["next_step"] == 2
    h3 = client.post("/api/v1/tracks/modules/mod-core-02/hint-ladder", headers=std, json={"lesson_id": "lesson_2", "step": 3})
    assert h3.status_code == 200 and h3.json()["data"]["next_step"] is None

    # 2. Pre-Flight Check
    pf = client.post(
        "/api/v1/assessments/modules/mod-core-02/preflight",
        headers=std,
        json={"artifact_url": "https://github.com/jdcoem-std/core201-lab", "reflection": "Verified Pandera schema contracts and Great Expectations thresholds cleanly across dirty CSVs.", "tool_used": "Great Expectations"}
    )
    assert pf.status_code == 200 and pf.json()["data"]["all_passed"] is True

    # 3. Choice Slot on CORE-201 (Great Expectations satisfies Playwright slot equivalently)
    cs = client.post(
        "/api/v1/tracks/modules/mod-core-02/choice-slot",
        headers=std,
        json={"slot_id": "slot_verify_layer", "chosen_tool": "Great Expectations"}
    )
    assert cs.status_code == 200

    # Clean & submit CORE-201 proofs -> verify EvidenceVault SHA-256 record created
    db_session.query(ModuleToolEvidence).filter(
        ModuleToolEvidence.student_id == "usr-std-02",
        ModuleToolEvidence.module_id == "mod-core-02"
    ).delete(synchronize_session=False)
    db_session.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-02",
        StudentModuleProgress.module_id == "mod-core-02"
    ).delete(synchronize_session=False)
    db_session.commit()
    submit_all_module_tool_proofs(client, db_session, "mod-core-02", student_id="usr-std-02")
    vault_cnt = db_session.query(EvidenceVaultRecord).filter(
        EvidenceVaultRecord.student_id == "usr-std-02",
        EvidenceVaultRecord.module_id == "mod-core-02"
    ).count()
    assert vault_cnt >= 1

    # 4. Warm-up & Unseen-First Attempt 2
    wu = client.post("/api/v1/assessments/modules/mod-core-02/warmup-complete", headers=std, json={})
    assert wu.status_code == 200 and wu.json()["data"]["warm_up_completed"] is True

    q1 = client.get("/api/v1/assessments/modules/mod-core-02/quiz", headers=std).json()["data"]
    q2 = client.get("/api/v1/assessments/modules/mod-core-02/quiz", headers=std).json()["data"]
    ids1 = {q["id"] for q in q1["questions"]}
    ids2 = {q["id"] for q in q2["questions"]}
    assert len(ids1 & ids2) == 0, "Attempt 2 should draw unseen questions first from 24-Q bank!"

    # 5. Optional Gold Walkthrough on verified Sem 5 module + Portfolio Jury + BlackoutWindows + Pilot Outcomes
    prog5 = db_session.query(StudentModuleProgress).filter(
        StudentModuleProgress.student_id == "usr-std-02",
        StudentModuleProgress.module_id == "mod-swe-fs-01"
    ).first()
    if not prog5:
        prog5 = StudentModuleProgress(student_id="usr-std-02", module_id="mod-swe-fs-01", status="completed", progress_percent=100)
        db_session.add(prog5)
    else:
        prog5.status = "completed"
    db_session.commit()

    gold = client.post(
        "/api/v1/assessments/modules/mod-swe-fs-01/go-for-gold",
        headers=std,
        json={"media_url": "https://www.loom.com/share/abc123456789", "language": "hi-en"}
    )
    assert gold.status_code == 200 and gold.json()["data"]["gold_status"] == "submitted"

    jury = client.post(
        "/api/v1/assessments/faculty/modules/mod-biz-04/portfolio-jury/usr-std-02",
        headers=fac,
        json={"scores": {"problem_market_validity": 3, "numerical_integrity": 4, "source_verification": 3, "risk_compliance": 3, "pitch_defense": 3}}
    )
    assert jury.status_code == 200 and jury.json()["data"]["passed"] is True

    sw = client.post("/api/v1/tracks/switch-preview?target_track_id=trk-05", headers=std)
    assert sw.status_code == 200 and sw.json()["data"]["ai_000_carries_over"] is True

    bw = client.get("/api/v1/assessments/faculty/blackout-windows", headers=fac)
    assert bw.status_code == 200 and len(bw.json()["data"]) >= 1

    po = client.get("/api/v1/assessments/faculty/pilot-outcomes", headers=fac)
    assert po.status_code == 200 and po.json()["data"]["integrity_and_faculty_load"]["daily_viva_cap_per_reviewer"] == 12
