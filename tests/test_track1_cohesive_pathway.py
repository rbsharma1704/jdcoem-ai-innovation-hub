"""
Contract verification for Track 1 Cohesive Pathway Overhaul (15 Modules: Phase I Common Core + 4 Specializations).
Verifies AI-first workflow alignment, zero starter-code/tutorial leaks, Capstone Career Kits,
and HTTP 200 static sample dataset availability.
"""
from app.data.twenty_practicals_catalog import SAMPLE_DATASETS_BY_FILENAME


def _collect_track1_modules(client):
    mods = {}
    base = client.get("/api/v1/tracks/trk-01")
    assert base.status_code == 200
    data = base.json()["data"]
    for m in data["modules"]:
        mods[m["id"]] = m
    for sp in data.get("specializations") or []:
        sp_resp = client.get(f"/api/v1/tracks/trk-01?specialization_id={sp['id']}")
        assert sp_resp.status_code == 200
        for m in sp_resp.json()["data"]["modules"]:
            mods[m["id"]] = m
    return mods


def test_track1_15_cohesive_modules_structure_and_career_kits(client):
    mods = _collect_track1_modules(client)
    expected_ids = {
        "mod-core-01", "mod-core-02", "mod-core-03",
        "mod-swe-fs-01", "mod-swe-fs-02", "mod-swe-fs-03",
        "mod-swe-qa-01", "mod-swe-qa-02", "mod-swe-qa-03",
        "mod-swe-net-01", "mod-swe-net-02", "mod-swe-net-03",
        "mod-swe-iot-01", "mod-swe-iot-02", "mod-swe-iot-03",
    }
    assert expected_ids.issubset(set(mods.keys()))

    for mid in sorted(expected_ids):
        mod = mods[mid]
        rm = mod["roadmap"]
        gc = rm["guided_course"]
        lessons = gc["lessons"]
        assert gc.get("is_cohesive_pathway") is True, f"{mid} missing is_cohesive_pathway"
        assert 13 <= len(lessons) <= 15, f"{mid} expected 13..15 items, got {len(lessons)}"
        assert lessons[-1]["lesson_kind"] == "capstone_exam_prep"
        assert lessons[-1]["step_number"] == len(lessons)

        pracs = [l for l in lessons if l["lesson_kind"] == "industry_practical"]
        for p in pracs:
            assert p.get("platform"), f"{mid} {p['id']} missing platform"
            assert p.get("prerequisites"), f"{mid} {p['id']} missing prerequisites"
            assert p.get("what_you_will_learn"), f"{mid} {p['id']} missing what_you_will_learn"
            assert p.get("ai_tool_rationale"), f"{mid} {p['id']} missing ai_tool_rationale"
            assert p.get("project_name"), f"{mid} {p['id']} missing project_name"
            assert p.get("real_world_application") is None, f"{mid} {p['id']} leaked generic real_world_application"
            assert len(p["how_to_do"]["steps"]) >= 3, f"{mid} {p['id']} needs >=3 steps"

        # Every cohesive module's final practical includes a full Capstone Career Kit
        last_prac = pracs[-1]
        ck = last_prac.get("career_kit")
        assert ck and ck.get("resume_bullet") and ck.get("demo_script"), f"{mid} missing career_kit"
        assert len(ck.get("interview_questions") or []) >= 3


def test_core201_p1_zero_leakage_and_all_sample_urls_return_200(client):
    mods = _collect_track1_modules(client)
    core201 = mods["mod-core-02"]
    p1 = core201["roadmap"]["guided_course"]["lessons"][0]

    assert "Colab" in p1["title"]
    assert "Google Colab" in p1["platform"]
    res_titles = " | ".join(r["title"] for r in p1["resources"]).lower()
    assert "colab" in res_titles or "pandas" in res_titles
    assert "git & github" not in res_titles

    sample_names = [s["filename"] for s in p1.get("sample_files") or []]
    assert "retail_dirty.csv" in sample_names
    assert "check_exam_eligibility" not in str(p1.get("starter_code") or "")

    # Verify every single sample dataset/starter URL serves HTTP 200 non-empty bytes
    for fname, meta in SAMPLE_DATASETS_BY_FILENAME.items():
        r = client.get(meta["url"])
        assert r.status_code == 200, f"Sample file {fname} returned {r.status_code}"
        assert len(r.content) > 0, f"Sample file {fname} is empty"
