"""Audit 1-to-1 alignment between each lesson's AI tool and its resources, tasks, and quiz."""

from app.data.tracks123_rigorous_courses import get_lesson_quiz_questions


def _collect_all_track123_modules(client) -> list[dict]:
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = {t["id"]: t for t in resp.json()["data"]}
    seen = {}

    for tid in ("trk-01", "trk-02", "trk-03"):
        trk = tracks[tid]
        for mod in trk["modules"]:
            seen.setdefault(mod["id"], (tid, mod))
        for sp in trk.get("specializations") or []:
            sp_resp = client.get(f"/api/v1/tracks/{tid}?specialization_id={sp['id']}")
            assert sp_resp.status_code == 200
            for mod in sp_resp.json()["data"]["modules"]:
                seen.setdefault(mod["id"], (tid, mod))
    return list(seen.values())


def test_all_published_track123_lessons_have_non_boilerplate_tasks_and_aligned_resources(client):
    track_mods = _collect_all_track123_modules(client)
    assert len(track_mods) >= 21

    for tid, mod in track_mods:
        lessons = mod["roadmap"]["guided_course"]["lessons"]
        for lesson in lessons:
            # 1. Zero boilerplate fallback exercise text
            for ex in lesson.get("guided_exercises", []):
                steps = ex.get("steps", [])
                joined = "\n".join(steps)
                assert "# Verify tool access & baseline output on a 10-line sample input" not in joined, (
                    f"Boilerplate exercise found in {mod['code']} {lesson['id']}"
                )

            # 2. Every lesson has videos_and_resources and 5 quiz questions
            assert len(lesson.get("videos_and_resources", [])) >= 1, (
                f"Missing videos_and_resources in {mod['code']} {lesson['id']}"
            )
            questions = get_lesson_quiz_questions(mod["id"], mod["code"], mod["title"], tid, lesson)
            assert len(questions) == 5, (
                f"Expected 5 quiz questions in {mod['code']} {lesson['id']}, got {len(questions)}"
            )


def test_specific_tool_resource_and_quiz_alignments(client):
    resp = client.get("/api/v1/tracks/trk-01")
    assert resp.status_code == 200
    trk1_mods = {m["id"]: m for m in resp.json()["data"]["modules"]}

    # CORE-101: Practical 1 must stay focused on Git/Codespaces baseline (not Ruff/CodeRabbit); Claude practical must not ask CodeRabbit/Ruff
    core101 = trk1_mods["mod-core-01"]
    c1_lessons = core101["roadmap"]["guided_course"]["lessons"]
    assert 13 <= len(c1_lessons) <= 15
    assert c1_lessons[0].get("is_cohesive") is True
    l1 = c1_lessons[0]
    assert l1["lesson_kind"] == "industry_practical"
    q1 = get_lesson_quiz_questions(core101["id"], core101["code"], core101["title"], "trk-01", l1)
    q1_text = " ".join(q["question"].lower() for q in q1)
    assert "coderabbit" not in q1_text

    claude_lesson = next(
        l for l in c1_lessons
        if any("claude" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    q_claude = get_lesson_quiz_questions(core101["id"], core101["code"], core101["title"], "trk-01", claude_lesson)
    q_claude_text = " ".join(q["question"].lower() for q in q_claude)
    assert "coderabbit" not in q_claude_text and "ruff" not in q_claude_text

    # CORE-101: Ruff & Pytest lesson resources should reference Ruff or Pytest
    ruff_lesson = next(
        l for l in c1_lessons
        if any("ruff" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    ruff_res_text = " ".join((r.get("title") or "").lower() for r in ruff_lesson.get("videos_and_resources", []))
    assert "ruff" in ruff_res_text or "pytest" in ruff_res_text

    # CORE-201: Qodo lesson must not ask Semgrep/Playwright
    core201 = trk1_mods["mod-core-02"]
    qodo_lesson = next(
        l for l in core201["roadmap"]["guided_course"]["lessons"]
        if any("qodo" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    q_qodo = get_lesson_quiz_questions(core201["id"], core201["code"], core201["title"], "trk-01", qodo_lesson)
    q_qodo_text = " ".join(q["question"].lower() for q in q_qodo)
    assert "semgrep" not in q_qodo_text and "playwright" not in q_qodo_text

    # DAML-501 (Track 2): PandasAI resources mention PandasAI; Streamlit quiz asks Streamlit and not DuckDB
    trk2_da = client.get("/api/v1/tracks/trk-02?specialization_id=spec-trk2-data-ml").json()["data"]["modules"]
    daml501 = next(m for m in trk2_da if m["id"] == "mod-da-501")
    pandas_lesson = next(
        l for l in daml501["roadmap"]["guided_course"]["lessons"]
        if any("pandasai" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    pandas_res_text = " ".join((r.get("title") or "").lower() for r in pandas_lesson.get("videos_and_resources", []))
    assert "pandasai" in pandas_res_text

    streamlit_lesson = next(
        l for l in daml501["roadmap"]["guided_course"]["lessons"]
        if any("streamlit" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    q_st = get_lesson_quiz_questions(daml501["id"], daml501["code"], daml501["title"], "trk-02", streamlit_lesson)
    q_st_text = " ".join(q["question"].lower() for q in q_st)
    assert "streamlit" in q_st_text and "duckdb" not in q_st_text

    # AGN-501: Mem0 resources must not contain n8n; Mem0 quiz asks Mem0 and not Langfuse
    all_mods = _collect_all_track123_modules(client)
    agn_tid, agn501 = next(((tid, m) for tid, m in all_mods if m["id"] == "mod-ag-501"), (None, None))
    assert agn501 is not None
    mem0_lesson = next(
        l for l in agn501["roadmap"]["guided_course"]["lessons"]
        if any("mem0" in (t.get("tool_name") or "").lower() for t in l.get("integrated_tools", []))
    )
    mem0_res_text = " ".join((r.get("title") or "").lower() for r in mem0_lesson.get("videos_and_resources", []))
    assert "n8n" not in mem0_res_text and "mem0" in mem0_res_text

    q_mem0 = get_lesson_quiz_questions(agn501["id"], agn501["code"], agn501["title"], agn_tid, mem0_lesson)
    q_mem0_text = " ".join(q["question"].lower() for q in q_mem0)
    assert "mem0" in q_mem0_text and "langfuse" not in q_mem0_text


def test_all_six_tracks_have_starter_packs_exercises_non_search_resources_and_domain_quizzes(client):
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]
    assert len(tracks) == 6

    seen = {}
    for trk in tracks:
        tid = trk["id"]
        for mod in trk["modules"]:
            seen[mod["id"]] = (tid, mod)
        for sp in trk.get("specializations") or []:
            sp_resp = client.get(f"/api/v1/tracks/{tid}?specialization_id={sp['id']}")
            assert sp_resp.status_code == 200
            for mod in sp_resp.json()["data"]["modules"]:
                seen[mod["id"]] = (tid, mod)

    assert len(seen) >= 45
    for mid, (tid, mod) in seen.items():
        lessons = mod["roadmap"]["guided_course"]["lessons"]
        if mod["roadmap"]["guided_course"].get("is_cohesive_pathway"):
            assert any(l.get("starter_code") or l.get("sample_files") for l in lessons), (
                f"Missing starter_code or sample_files across cohesive {tid} {mod['code']}"
            )
        else:
            assert lessons[0].get("starter_code"), f"Missing starter_code in {tid} {mod['code']}"

        for l in lessons:
            exs = l.get("guided_exercises") or []
            assert len(exs) == 4, f"Expected 4 guided exercises in {tid} {mod['code']} {l['id']}"
            for r in l.get("videos_and_resources") or []:
                assert "youtube.com/results?search_query=" not in (r.get("url") or ""), (
                    f"YouTube search URL leaked in {tid} {mod['code']} {l['id']}"
                )
            for it in l.get("integrated_tools") or []:
                setup_txt = " ".join(it.get("setup_steps") or []).lower()
                pit_txt = (it.get("pitfall_to_avoid") or "").lower()
                assert "pip install autodesk" not in setup_txt, f"Broken autodesk pip cmd in {mod['code']}"
                assert "boundary conditions, units, or source accuracy" not in pit_txt, (
                    f"Generic boilerplate playbook in {tid} {mod['code']} {it.get('tool_name')}"
                )
                if "platformio" in (it.get("tool_name") or "").lower():
                    assert "platformio" in setup_txt

    # Domain quiz sanity for Tracks 4, 5, 6 (must NEVER fall back to python_core append_item)
    for mod_id, tid in [("mod-eng-civ-01", "trk-04"), ("mod-biz-04", "trk-05"), ("mod-med-03", "trk-06")]:
        _, mod = seen[mod_id]
        l2 = mod["roadmap"]["guided_course"]["lessons"][1]
        qs = get_lesson_quiz_questions(mod["id"], mod["code"], mod["title"], tid, l2)
        assert len(qs) == 5
        joined_q = " ".join(q["question"].lower() for q in qs)
        assert "append_item" not in joined_q, f"Python core quiz leaked into {mod_id}"


def test_tier3_pedagogy_links_readable_ai000_and_hint_ladder(client):
    dead_ids = {
        "5-YnwCFWqUQ", "9G6Y4N4Q5jA", "YPTjR3GDaTQ", "cyA4R3J3Y5o",
        "fs8_z4d7uJg", "ocMOZTPQO0E", "pTFZFxd5hgI", "qTaOZrDnGYQ", "r-J302X2s0I", "xV2tV8fB9cI",
    }
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    for trk in resp.json()["data"]:
        for mod in trk["modules"]:
            rm = mod["roadmap"]
            assert rm.get("module_project_thread")
            assert rm.get("resume_bullet")
            assert len(rm.get("bilingual_glossary") or {}) >= 15
            for l in rm["guided_course"]["lessons"]:
                for note in l.get("lecture_notes") or []:
                    assert "Understanding how " not in (note.get("summary") or "")
                for pr in (l.get("part_a_mobile") or {}).get("resources") or []:
                    u = pr.get("url") or ""
                    assert "+hindi+tutorial" not in u or "CORE+" not in u
                    for did in dead_ids:
                        assert did not in u
                for r in l.get("videos_and_resources") or []:
                    for did in dead_ids:
                        assert did not in (r.get("url") or "")
                for it in l.get("integrated_tools") or []:
                    assert it.get("simple_analogy")
                    assert it.get("zero_install_option")

    std = {"X-User-Id": "usr-std-01"}
    ai000 = client.get("/api/v1/tracks/onboarding/ai-000", headers=std)
    assert ai000.status_code == 200
    lessons = ai000.json()["data"]["lessons"]
    assert len(lessons) == 3
    for l in lessons:
        assert l.get("plain_summary") and l.get("analogy") and l.get("try_it_prompt")

    hint = client.post(
        "/api/v1/tracks/modules/mod-core-01/hint-ladder",
        headers=std,
        json={"lesson_id": "lesson_2", "step": 2},
    )
    assert hint.status_code == 200
    assert "Decimal" in hint.json()["data"]["hint"] or "trap" in hint.json()["data"]["hint"].lower()

    # Honest 0.5h proof is accepted cleanly (no longer blocked at 1.5h minimum)
    ev = client.post(
        "/api/v1/assessments/modules/mod-core-01/submit-evidence",
        headers=std,
        json={
            "tool_used": "Cursor IDE",
            "artifact_url": "https://colab.research.google.com/drive/1TestValidColabLink",
            "prompt_log": "Use @codebase to inspect pricing.py and enforce Decimal rounding cleanly without modifying signatures",
            "bug_caught_and_fixed": "Cursor suggested float() on discount calculation causing IEEE rounding drift; replaced with Decimal ROUND_HALF_UP",
            "output_snippet": "pytest -v: 5 passed in 0.11s",
            "reflection": "Running boundary tests before accepting AI edits caught the precision drift immediately during code review.",
            "hours_spent": 0.5,
        },
    )
    assert ev.status_code == 200


