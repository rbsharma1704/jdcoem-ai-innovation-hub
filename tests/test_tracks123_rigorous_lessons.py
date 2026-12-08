"""
Verification suite for Tracks 1, 2, and 3 rigorous 10-hour-per-lesson courses,
4-stage guided exercises, acceptance rubrics, and per-lesson 5-question quizzes.
"""
from app.models import Module, StudentModuleProgress
from app.routers.tracks import _resolve_roadmap
from app.data.tracks123_rigorous_courses import get_lesson_quiz_questions


def test_tracks123_modules_have_10hr_lessons_guided_exercises_and_quiz_meta(client):
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = {t["id"]: t for t in resp.json()["data"]}

    seen_mods = set()

    def _verify_mod(mod):
        if mod["id"] in seen_mods:
            return
        seen_mods.add(mod["id"])
        rm = mod["roadmap"]
        gc = rm["guided_course"]
        lessons = gc["lessons"]
        if gc.get("is_cohesive_pathway"):
            assert 13 <= len(lessons) <= 15
            assert len(rm.get("tools_15_20_coverage") or []) >= 5
        else:
            assert len(lessons) == 21
            assert len(rm.get("tools_15_20_coverage") or []) >= 15
        expected_total = round(sum(float(l.get("study_hours_breakdown", {}).get("total_hours", 0.65)) for l in lessons), 1)
        assert f"{int(round(expected_total))} Hours" in rm["estimated_time"]
        for l in lessons:
            kind = l.get("lesson_kind")
            hb = l.get("study_hours_breakdown") or {}
            if kind == "capstone_exam_prep":
                assert l.get("duration") == "60 min"
                assert hb.get("total_hours") == 1.0
            else:
                assert kind == "industry_practical"
                assert l.get("duration") == "40 min"
                assert hb.get("total_hours") == 0.65
            for req_sec in ("aim", "goal", "resources", "methodology", "task", "how_to_do", "what_will_be_achieved", "test_cases", "evaluation"):
                assert l.get(req_sec), f"{mod['code']} {l['id']} missing {req_sec}"
            assert len(l["test_cases"]) == 3
            assert len(l.get("deep_theory_notes") or []) >= 4
            exs = l.get("guided_exercises") or []
            assert len(exs) == 4, f"{mod['code']} {l['id']} expected 4 guided exercises"
            for ex in exs:
                assert ex.get("id") and ex.get("objective") and ex.get("verification_check")
            assert len(l.get("acceptance_criteria") or []) >= 3
            qm = l.get("lesson_quiz_meta") or {}
            assert qm.get("question_count") == 5
            assert qm.get("marks_per_question") == 4
            assert qm.get("total_marks") == 20
            assert qm.get("passing_marks") == 16
            assert qm.get("passing_score_percent") == 80

    for tid in ("trk-01", "trk-02", "trk-03"):
        trk = tracks[tid]
        for mod in trk["modules"]:
            _verify_mod(mod)
        for sp in trk.get("specializations") or []:
            sp_resp = client.get(f"/api/v1/tracks/{tid}?specialization_id={sp['id']}")
            assert sp_resp.status_code == 200
            for mod in sp_resp.json()["data"]["modules"]:
                _verify_mod(mod)

    assert len(seen_mods) >= 21


def test_per_lesson_quiz_get_grade_fail_and_pass_persistence(client, db_session):
    std = {"X-User-Id": "usr-std-01"}
    sample_cases = [
        ("mod-core-01", "practical_2"),
        ("mod-da-501", "practical_1"),
        ("mod-ag-501", "practical_2"),
    ]

    for mod_id, lesson_id in sample_cases:
        mod = db_session.query(Module).filter(Module.id == mod_id).first()
        assert mod is not None
        rm = _resolve_roadmap(mod)
        lesson = next(l for l in rm["guided_course"]["lessons"] if l["id"] == lesson_id)
        truth = get_lesson_quiz_questions(mod.id, mod.code, mod.title, mod.track_id, lesson)
        assert len(truth) == 5

        # 1. GET quiz strips answers and returns 5 questions × 4 marks = 20 Marks
        g = client.get(f"/api/v1/tracks/modules/{mod_id}/lessons/{lesson_id}/quiz", headers=std)
        assert g.status_code == 200
        q_data = g.json()["data"]
        assert q_data["passing_score_percent"] == 80
        assert q_data["marks_per_question"] == 4
        assert q_data["total_marks"] == 20
        assert q_data["passing_marks"] == 16
        assert len(q_data["questions"]) == 5
        for q in q_data["questions"]:
            assert "correct_answer" not in q
            assert "explanation" not in q
            assert len(q["options"]) == 4

        # 2. Submit 3/5 (12/20 Marks = 60%) -> fails cleanly without marking passed
        partial_answers = {
            q["id"]: (q["correct_answer"] if i < 3 else "WRONG_CHOICE")
            for i, q in enumerate(truth)
        }
        fail_res = client.post(
            f"/api/v1/tracks/modules/{mod_id}/lessons/{lesson_id}/quiz-submit",
            headers=std,
            json={"answers": partial_answers},
        )
        assert fail_res.status_code == 200
        fd = fail_res.json()["data"]
        assert fd["passed"] is False
        assert fd["score_percent"] == 60
        assert fd["earned_marks"] == 12
        assert fd["total_marks"] == 20
        assert len(fd["results"]) == 5

        # 3. Submit 5/5 (20/20 Marks = 100%) -> passes, updates lesson_quizzes and checkpoint
        full_answers = {q["id"]: q["correct_answer"] for q in truth}
        pass_res = client.post(
            f"/api/v1/tracks/modules/{mod_id}/lessons/{lesson_id}/quiz-submit",
            headers=std,
            json={"answers": full_answers},
        )
        assert pass_res.status_code == 200
        pd = pass_res.json()["data"]
        assert pd["passed"] is True
        assert pd["score_percent"] == 100
        assert pd["earned_marks"] == 20
        assert pd["best_marks"] == 20
        assert pd["checklist_state"]["lesson_quizzes"][lesson_id]["passed"] is True

        # 4. Interactive Test Case checkbox persistence works cleanly
        tc_res = client.post(
            f"/api/v1/tracks/modules/{mod_id}/checklist",
            headers=std,
            json={"phase_key": "p_1_tc_1", "completed": True},
        )
        assert tc_res.status_code == 200
        assert tc_res.json()["data"]["checklist_state"]["p_1_tc_1"] is True


def test_track_aware_common_core_resources_lectures_and_topic_quizzes(client, db_session):
    # 1. Track 2 vs Track 1 Common Core contextualization
    t1 = client.get("/api/v1/tracks/trk-01").json()["data"]
    t2 = client.get("/api/v1/tracks/trk-02").json()["data"]
    t3 = client.get("/api/v1/tracks/trk-03").json()["data"]

    t1_c201 = next(m for m in t1["modules"] if m["id"] == "mod-core-02")
    t2_c201 = next(m for m in t2["modules"] if m["id"] == "mod-core-02")
    t3_c301 = next(m for m in t3["modules"] if m["id"] == "mod-core-03")
    t2_c301 = next(m for m in t2["modules"] if m["id"] == "mod-core-03")

    assert "Track 1 Bridge" in t1_c201["roadmap"].get("track_bridge_note", "")
    assert "Track 2 Bridge" in t2_c201["roadmap"].get("track_bridge_note", "")
    assert "Track 3 Bridge" in t3_c301["roadmap"].get("track_bridge_note", "")

    # Track-contextualized choice slot metadata preserved in Track 1/2/3 roadmaps
    c2_opts = t1_c201["roadmap"]["choice_slots"][0]["options"]
    assert any("Playwright" in o["tool"] and "trk-01" in o["default_for_tracks"] for o in c2_opts)
    assert any("Great Expectations" in o["tool"] and "trk-02" in o["default_for_tracks"] for o in c2_opts)
    c3_opts = t2_c301["roadmap"]["choice_slots"][0]["options"]
    assert any("Streamlit" in o["tool"] and "trk-02" in o["default_for_tracks"] for o in c3_opts)

    # 2. Zero mismatched cross-tool resources + every practical has lecture_notes
    for m in t1["modules"]:
        for l in m["roadmap"]["guided_course"]["lessons"]:
            assert len(l.get("lecture_notes") or []) >= 3
            res_titles = " ".join(r.get("title", "") for r in l.get("videos_and_resources") or [])
            tools_txt = " ".join(it.get("tool_name", "") for it in l.get("integrated_tools") or [])
            if "DuckDB" in tools_txt:
                assert "Playwright" not in res_titles
            if "Langfuse" in tools_txt:
                assert "Speakeasy" not in res_titles

    # 3. Topic-matched practical quizzes (DuckDB asks DuckDB/SQL, n8n asks n8n/webhooks)
    mod_c2 = db_session.query(Module).filter(Module.id == "mod-core-02").first()
    rm_c2 = _resolve_roadmap(mod_c2, track_id="trk-02")
    duck_lesson = next(l for l in rm_c2["guided_course"]["lessons"] if any("DuckDB" in it["tool_name"] for it in l.get("integrated_tools", [])))
    duck_qs = get_lesson_quiz_questions(mod_c2.id, mod_c2.code, mod_c2.title, "trk-02", duck_lesson)
    assert any("DuckDB" in q["question"] or "join" in q["question"].lower() for q in duck_qs)
    assert all("Playwright" not in q["question"] for q in duck_qs)

    mod_c3 = db_session.query(Module).filter(Module.id == "mod-core-03").first()
    rm_c3 = _resolve_roadmap(mod_c3, track_id="trk-03")
    n8n_lesson = next(l for l in rm_c3["guided_course"]["lessons"] if any("n8n" in it["tool_name"] for it in l.get("integrated_tools", [])))
    n8n_qs = get_lesson_quiz_questions(mod_c3.id, mod_c3.code, mod_c3.title, "trk-03", n8n_lesson)
    assert any("n8n" in q["question"] or "webhook" in q["question"].lower() for q in n8n_qs)


def test_referenced_sample_datasets_exist_and_serve_200(client):
    from app.data.twenty_practicals_catalog import SAMPLE_DATASETS_BY_FILENAME

    t1 = client.get("/api/v1/tracks/trk-01").json()["data"]
    c201 = next(m for m in t1["modules"] if m["id"] == "mod-core-02")
    p1 = c201["roadmap"]["guided_course"]["lessons"][0]
    assert any(sf["filename"] == "retail_dirty.csv" for sf in p1.get("sample_files") or [])

    for fname, meta in SAMPLE_DATASETS_BY_FILENAME.items():
        r = client.get(meta["url"])
        assert r.status_code == 200, f"Sample download {fname} returned {r.status_code}"
        assert len(r.content) > 50
