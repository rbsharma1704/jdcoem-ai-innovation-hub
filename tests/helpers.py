"""Shared test helpers for N-of-N multi-tool proof submission and DB-backed exam answer lookup."""
import json
from app.models import Module, ExamQuestion
from app.data.roadmap_and_exam_enrichment import get_enriched_tools_for_module


def submit_all_module_tool_proofs(client, db_session, module_id: str, student_id: str = "usr-std-01", assert_partial_locked: bool = False):
    """Submits distinct, valid Proof-of-Work for EVERY tool required by a module."""
    mod = db_session.query(Module).filter(Module.id == module_id).first()
    assert mod is not None, f"Module {module_id} not found"
    tools = get_enriched_tools_for_module(mod.id, json.loads(mod.ai_tools or "[]"))
    assert len(tools) >= 1

    last_data = None
    for idx, t in enumerate(tools):
        t_name = t["name"]
        resp = client.post(
            f"/api/v1/assessments/modules/{module_id}/submit-evidence",
            headers={"X-User-Id": student_id},
            json={
                "tool_used": t_name,
                "artifact_url": f"https://github.com/jdcoem-std/{module_id}-lab-submission",
                "prompt_log": f"[{t_name}] Prompt #{idx + 1} for {mod.code}: enforce strict schema contracts, edge-case guards, and deterministic verification.",
                "bug_caught_and_fixed": f"[{t_name}] Caught tool-specific hallucination #{idx + 1} (missing boundary/null guard) and verified fix via unit assertions.",
                "output_snippet": f"[{t_name}] pytest/check output #{idx + 1}: all assertions green, 0 regressions.",
                "reflection": f"Practiced {t_name} on {mod.code} ({mod.title}), documented real failure modes, and verified reproducible outputs.",
                "hours_spent": 2.0,
            }
        )
        assert resp.status_code == 200, f"Tool proof failed for {module_id} / {t_name}: {resp.text}"
        last_data = resp.json()["data"]
        if assert_partial_locked and idx < len(tools) - 1:
            assert last_data["quiz_unlocked"] is False, f"Exam unlocked prematurely at tool {idx + 1}/{len(tools)}"

    assert last_data is not None and last_data["quiz_unlocked"] is True
    return last_data


def get_db_answer_map(db_session, module_id: str) -> dict:
    """Returns {question_id: correct_answer} from the live DB ExamQuestion table."""
    rows = db_session.query(ExamQuestion).filter(ExamQuestion.module_id == module_id).all()
    return {r.id: r.correct_answer for r in rows}
