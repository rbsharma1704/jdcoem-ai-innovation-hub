"""
Verification suite ensuring every lesson in every module is a complete,
self-contained learning unit with zero fake sandbox/API dependencies.
"""


def test_every_lesson_is_self_contained_across_all_tracks(client):
    resp = client.get("/api/v1/tracks")
    assert resp.status_code == 200
    tracks = resp.json()["data"]
    assert len(tracks) >= 6

    checked_modules = 0
    checked_lessons = 0
    checked_tools = 0

    seen_mod_ids = set()

    def _check_mod(mod):
        nonlocal checked_modules, checked_lessons, checked_tools
        if mod["id"] in seen_mod_ids:
            return
        seen_mod_ids.add(mod["id"])
        checked_modules += 1
        rm = mod["roadmap"]
        lessons = rm["guided_course"]["lessons"]
        assert len(lessons) >= 3, f"{mod['code']} has too few lessons"

        for lesson in lessons:
            checked_lessons += 1
            lid = lesson.get("id")
            assert lesson.get("learning_objective"), f"{mod['code']} {lid} missing learning_objective"
            assert lesson.get("hands_on_checkpoint", {}).get("verification_criteria"), (
                f"{mod['code']} {lid} missing verification_criteria"
            )

            # Zero fake sandbox / cloud lab / pre-flight copy
            serialized = str(lesson)
            for forbidden in ("codespaces.new/jdcoem-ai-hub", "JDCOEM Cloud Sandbox", "1-Click Lab Launcher", "1-Click Cloud Lab"):
                assert forbidden not in serialized, f"{mod['code']} {lid} still contains forbidden ref: {forbidden}"

            # Every lesson must have at least 1 real https:// resource
            resources = lesson.get("videos_and_resources") or []
            assert len(resources) >= 1, f"{mod['code']} {lid} has empty videos_and_resources"
            for r in resources:
                assert r.get("url", "").startswith("https://"), f"{mod['code']} {lid} invalid resource url: {r}"

            if lesson.get("lesson_kind") == "setup":
                assert len(lesson.get("local_setup_steps") or []) >= 2, f"{mod['code']} Lesson 1 missing local_setup_steps"

            if lesson.get("lesson_kind") == "capstone_exam_prep":
                assert lesson.get("case_study", {}).get("title"), f"{mod['code']} capstone lesson missing case_study"
                assert lesson.get("assessment_profile", {}).get("question_count", 0) >= 10

            for tool in lesson.get("integrated_tools") or []:
                checked_tools += 1
                tname = tool.get("tool_name")
                assert tool.get("url", "").startswith("https://"), f"{mod['code']} {lid} tool {tname} missing https url"
                assert len(tool.get("setup_steps") or []) >= 2, f"{mod['code']} {lid} tool {tname} missing setup_steps"
                assert len(tool.get("how_to_use_steps") or []) >= 3, f"{mod['code']} {lid} tool {tname} missing how_to_use_steps"
                we = tool.get("worked_example") or ""
                assert we and "Define strict schema/constraints for:" not in we, (
                    f"{mod['code']} {lid} tool {tname} still uses generic boilerplate worked_example"
                )
                assert tool.get("expected_output"), f"{mod['code']} {lid} tool {tname} missing expected_output"
                assert tool.get("pitfall_to_avoid"), f"{mod['code']} {lid} tool {tname} missing pitfall_to_avoid"
                assert tool.get("proof_deliverable"), f"{mod['code']} {lid} tool {tname} missing proof_deliverable"

    for trk in tracks:
        for mod in trk["modules"]:
            _check_mod(mod)
        for sp in trk.get("specializations") or []:
            sp_resp = client.get(f"/api/v1/tracks/{trk['id']}?specialization_id={sp['id']}")
            assert sp_resp.status_code == 200
            for mod in sp_resp.json()["data"]["modules"]:
                _check_mod(mod)

    assert checked_modules >= 45
    assert checked_lessons >= 300
    assert checked_tools >= 200
