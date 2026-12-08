"""
Unified Cohesive Pathway Verification across ALL 6 Tracks (45 Published Non-Onboarding Modules):
1. Verifies 100% cohesive structure (13-15 items, N+1 Big Exam, >=5 focused tools).
2. Verifies non-empty platform, prerequisites, what_you_will_learn, ai_tool_rationale, >=3 steps.
3. Verifies distinct Case Study titles across Track 4 Engineering (0 duplicates).
4. Verifies Capstone Career Kits on every final module practical.
5. Verifies HTTP 200 across every static downloadable file in SAMPLE_DATASETS_BY_FILENAME.
"""
from app.data.twenty_practicals_catalog import SAMPLE_DATASETS_BY_FILENAME


def test_all_45_published_modules_across_6_tracks_are_cohesive(client):
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]
    assert len(tracks) == 6

    seen = {}
    for trk in tracks:
        tid = trk["id"]
        for m in trk["modules"]:
            seen[m["id"]] = (tid, m)
        for sp in trk.get("specializations") or []:
            sp_resp = client.get(f"/api/v1/tracks/{tid}?specialization_id={sp['id']}")
            assert sp_resp.status_code == 200
            for m in sp_resp.json()["data"]["modules"]:
                seen[m["id"]] = (tid, m)

    assert len(seen) >= 45
    eng_case_studies = set()
    for mid, (tid, mod) in sorted(seen.items()):
        rm = mod["roadmap"]
        gc = rm["guided_course"]
        lessons = gc["lessons"]

        assert gc.get("is_cohesive_pathway") is True, f"{tid} {mod['code']} ({mid}) not cohesive"
        assert 13 <= len(lessons) <= 15, f"{mod['code']} unexpected lesson count {len(lessons)}"
        assert lessons[-1]["lesson_kind"] == "capstone_exam_prep"
        assert lessons[-1]["step_number"] == len(lessons)
        assert len(rm.get("tools_15_20_coverage") or []) >= 5

        pracs = [l for l in lessons if l["lesson_kind"] == "industry_practical"]
        for p in pracs:
            assert p.get("platform"), f"{mod['code']} {p['id']} missing platform"
            assert p.get("prerequisites"), f"{mod['code']} {p['id']} missing prerequisites"
            assert p.get("what_you_will_learn"), f"{mod['code']} {p['id']} missing learn"
            assert p.get("ai_tool_rationale"), f"{mod['code']} {p['id']} missing rationale"
            assert len(p["how_to_do"]["steps"]) >= 3, f"{mod['code']} {p['id']} <3 steps"

        ck = pracs[-1].get("career_kit")
        assert ck and ck.get("resume_bullet") and ck.get("demo_script"), f"{mod['code']} missing career_kit"
        assert len(ck.get("interview_questions") or []) >= 3

        if tid == "trk-04":
            cst = (rm.get("case_study") or {}).get("title", "")
            assert cst and cst not in eng_case_studies, f"Duplicate Track 4 case study: {cst}"
            assert "Automated Engineering Inspection & Digital Twin Telemetry" not in cst
            eng_case_studies.add(cst)


def test_all_114_sample_download_urls_return_200(client):
    assert len(SAMPLE_DATASETS_BY_FILENAME) >= 100
    for fname, meta in SAMPLE_DATASETS_BY_FILENAME.items():
        r = client.get(meta["url"])
        assert r.status_code == 200, f"{fname} returned {r.status_code}"
        assert len(r.content) > 0, f"{fname} is empty"
