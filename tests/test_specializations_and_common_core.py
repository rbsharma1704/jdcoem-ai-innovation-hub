"""
Comprehensive Verification Suite for Common Sem 2-4 Core & Sem 5-7 Specializations:
1. Unified Sem 2-4 Common Core across Tracks 1, 2 & 3 with 100% progress carry-over on switch
2. Track 1 four Sem 5-7 specializations (Full Stack, Software Testing w/ Playwright, Networking, Embedded & IoT for ETC)
3. Track 2 (Data Analytics) & Track 3 (Automation & AI Agents) continuing cleanly in Sem 5-7
4. Track 4 shared Core Engineering Sem 2-4 across CIVIL/EE/MECH + branch-specific Sem 5-7 specializations
5. Zero hard branch restriction (smart branch recommendation without blocking cross-branch enrollment)
6. Specialization-aware sequential gating & Project Bank filtering
"""
from app.models import StudentModuleProgress
from tests.helpers import submit_all_module_tool_proofs, get_db_answer_map


def _complete_module(client, db_session, module_id: str, user_id: str):
    submit_all_module_tool_proofs(client, db_session, module_id, student_id=user_id)

    q_resp = client.get(f"/api/v1/assessments/modules/{module_id}/quiz", headers={"X-User-Id": user_id})
    assert q_resp.status_code == 200, q_resp.text
    q_data = q_resp.json()["data"]
    key_map = get_db_answer_map(db_session, module_id)
    answers = {q["id"]: key_map[q["id"]] for q in q_data["questions"]}

    sub = client.post(
        f"/api/v1/assessments/modules/{module_id}/quiz-submit",
        headers={"X-User-Id": user_id},
        json={"answers": answers, "attempt_token": q_data["attempt_token"]}
    )
    assert sub.status_code == 200, sub.text
    assert sub.json()["data"]["passed"] is True


def test_tracks_1_2_3_share_common_core_and_carry_over_progress(client, db_session):
    """Completing Sem 2-4 Common Core in Track 1 carries over 100% into Track 2 (Data Analytics) & Track 3 (Agents)."""
    user_id = "usr-std-02"
    db_session.query(StudentModuleProgress).filter(StudentModuleProgress.student_id == user_id).delete()
    db_session.commit()

    # Enroll in Track 1 and complete Sem 2, Sem 3, Sem 4 Common Core
    e1 = client.post("/api/v1/tracks/enroll", json={"track_id": "trk-01"}, headers={"X-User-Id": user_id})
    assert e1.status_code == 200
    _complete_module(client, db_session, "mod-core-01", user_id)
    _complete_module(client, db_session, "mod-core-02", user_id)
    _complete_module(client, db_session, "mod-core-03", user_id)

    # Switch to Track 2 (Data Analytics) -> Sem 2-4 must already be completed & Sem 5 DAML-501 unlocked!
    e2 = client.post("/api/v1/tracks/enroll", json={"track_id": "trk-02"}, headers={"X-User-Id": user_id})
    assert e2.status_code == 200
    j2 = e2.json()["data"]
    assert j2["active_specialization"]["id"] == "spec-daml-analytics"
    assert [m["code"] for m in j2["milestones"]] == ["CORE-101", "CORE-201", "CORE-301", "DAML-501", "DAML-601", "DAML-701"]
    assert j2["milestones"][0]["status"] == "completed"
    assert j2["milestones"][1]["status"] == "completed"
    assert j2["milestones"][2]["status"] == "completed"
    assert j2["milestones"][3]["status"] == "active"
    assert j2["milestones"][3]["is_unlocked"] is True

    # Switch to Track 3 (Automation & AI Agents) -> Sem 2-4 still completed & AGN-501 unlocked!
    e3 = client.post("/api/v1/tracks/enroll", json={"track_id": "trk-03"}, headers={"X-User-Id": user_id})
    assert e3.status_code == 200
    j3 = e3.json()["data"]
    assert j3["active_specialization"]["id"] == "spec-ag-automation"
    assert [m["code"] for m in j3["milestones"]] == ["CORE-101", "CORE-201", "CORE-301", "AGN-501", "AGN-601", "AGN-701"]
    assert j3["milestones"][3]["status"] == "active"
    assert j3["milestones"][3]["is_unlocked"] is True


def test_track1_specializations_and_cross_branch_open_access(client):
    """Verify Track 1 has all 4 specializations and allows any student (no branch lock) plus smart EXTC recommendation."""
    sp_resp = client.get("/api/v1/tracks/trk-01/specializations?branch=EXTC")
    assert sp_resp.status_code == 200
    specs = sp_resp.json()["data"]
    assert [s["id"] for s in specs] == [
        "spec-swe-fullstack",
        "spec-swe-testing",
        "spec-swe-networking",
        "spec-swe-iot",
    ]
    iot_spec = next(s for s in specs if s["id"] == "spec-swe-iot")
    assert iot_spec["recommended_for_branch"] is True

    # Non-ETC student (AIDS usr-std-02) can freely select Embedded & IoT OR Software Testing (no branch restriction)
    sel_iot = client.post(
        "/api/v1/tracks/select-specialization",
        json={"track_id": "trk-01", "specialization_id": "spec-swe-iot"},
        headers={"X-User-Id": "usr-std-02"}
    )
    assert sel_iot.status_code == 200
    assert [m["code"] for m in sel_iot.json()["data"]["milestones"]] == [
        "CORE-101", "CORE-201", "CORE-301", "SWE-IOT-501", "SWE-IOT-601", "SWE-IOT-701"
    ]

    sel_qa = client.post(
        "/api/v1/tracks/select-specialization",
        json={"track_id": "trk-01", "specialization_id": "spec-swe-testing"},
        headers={"X-User-Id": "usr-std-02"}
    )
    assert sel_qa.status_code == 200
    qa_data = sel_qa.json()["data"]
    assert [m["code"] for m in qa_data["milestones"]] == [
        "CORE-101", "CORE-201", "CORE-301", "SWE-QA-501", "SWE-QA-601", "SWE-QA-701"
    ]
    # Since usr-std-02 already cleared CORE-101..301 in test above, SWE-QA-501 is unlocked and SWE-QA-601 is locked!
    assert qa_data["milestones"][3]["is_unlocked"] is True
    assert qa_data["milestones"][4]["is_unlocked"] is False


def test_track4_core_engineering_common_core_and_branch_specializations(client):
    """Verify Track 4 shares Sem 2-4 across CIVIL, EE, MECH and defaults to branch-specific Sem 5-7 specializations."""
    expected_map = [
        ("usr-std-civ", "CIVIL", "spec-eng-civil", ["ENG-101", "ENG-201", "ENG-301", "ENG-CIV-501", "ENG-CIV-601", "ENG-CIV-701"]),
        ("usr-std-ee", "EE", "spec-eng-ee", ["ENG-101", "ENG-201", "ENG-301", "ENG-EE-501", "ENG-EE-601", "ENG-EE-701"]),
        ("usr-std-mech", "MECH", "spec-eng-mech", ["ENG-101", "ENG-201", "ENG-301", "ENG-MECH-501", "ENG-MECH-601", "ENG-MECH-701"]),
    ]

    for uid, branch_code, expected_spec, expected_codes in expected_map:
        resp = client.get("/api/v1/tracks/my-journey", headers={"X-User-Id": uid})
        assert resp.status_code == 200
        d = resp.json()["data"]
        assert d["has_active_track"] is True
        assert d["student_branch"] == branch_code
        assert d["track"]["id"] == "trk-04"
        assert d["active_specialization"]["id"] == expected_spec
        assert [m["code"] for m in d["milestones"]] == expected_codes
        assert all(m["is_common_core"] for m in d["milestones"][:3])
        assert all(not m["is_common_core"] for m in d["milestones"][3:])


def test_project_bank_filters_by_specialization_and_branch(client):
    """Verify Project Bank returns targeted kits for Testing, Networking, ETC IoT, Civil, EE, and Mechanical."""
    for spec_id in ["spec-swe-testing", "spec-swe-networking", "spec-swe-iot", "spec-eng-civil", "spec-eng-ee", "spec-eng-mech"]:
        r = client.get(f"/api/v1/projects?specialization_id={spec_id}")
        assert r.status_code == 200
        items = r.json()["data"]
        assert len(items) >= 2, f"Expected >=2 specialized project kits for {spec_id}"
        assert all(p["specialization_id"] == spec_id for p in items)

    civ_branch = client.get("/api/v1/projects?track_id=trk-04&branch=CIVIL")
    assert civ_branch.status_code == 200
    assert any(p["id"] == "proj-civ-01" for p in civ_branch.json()["data"])
