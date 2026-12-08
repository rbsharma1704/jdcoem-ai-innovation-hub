"""
Self-Contained Guided Course Journeys for Track 1 (Common Core Sem 2-4 + Sem 5-7 Specializations).
Each module is structured as an ordered sequence of guided lessons where concepts,
integrated AI tools + worked examples, curated videos/resources, and hands-on checkpoints
live together in one cohesive learning flow.
"""
from typing import Dict, List, Optional


# Curated video & documentation library per domain/topic
VIDEO_AND_RESOURCE_BANK: Dict[str, List[dict]] = {
    "core-01": [
        {"title": "Cursor 3.0 — Full Course for Beginners (@codebase & Agent)", "url": "https://www.youtube.com/watch?v=Tv8mLrLtyxo", "source": "YouTube · Tech With Tim", "type": "Video", "duration": "28m"},
        {"title": "Python Decimal vs Float & Financial Precision", "url": "https://docs.python.org/3/library/decimal.html", "source": "Python Official Docs", "type": "Docs", "duration": "10m read"},
        {"title": "Git & GitHub Crash Course for Engineers", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk", "source": "YouTube · freeCodeCamp", "type": "Video", "duration": "1h 08m"},
        {"title": "Pytest Tutorial — How to Test Python Code", "url": "https://www.youtube.com/watch?v=cHYq1MRoyI0", "source": "YouTube · freeCodeCamp", "type": "Video", "duration": "35m"},
        {"title": "Python Tutorial In Hindi (Setup & Basics · CodeWithHarry)", "url": "https://www.youtube.com/watch?v=ihk_Xglr164", "source": "YouTube · Hindi", "type": "Video", "duration": "25m"},
    ],
    "core-02": [
        {"title": "Playwright Full Course & Trace Viewer Deep Dive", "url": "https://www.youtube.com/watch?v=Xz6lhEzgI5I", "source": "YouTube · Playwright", "type": "Video", "duration": "45m"},
        {"title": "DuckDB Complete Course for Beginners (SQL on Files)", "url": "https://www.youtube.com/watch?v=AjsB6lM2-zw", "source": "YouTube · Data with Marc", "type": "Video", "duration": "25m"},
        {"title": "DuckDB Python & CSV Profiling Docs", "url": "https://duckdb.org/docs/guides/python/sql_on_pandas", "source": "DuckDB Docs", "type": "Docs", "duration": "10m read"},
        {"title": "Playwright Best Practices & Web-First Assertions", "url": "https://playwright.dev/docs/best-practices", "source": "Playwright Docs", "type": "Docs", "duration": "15m read"},
        {"title": "Semgrep SAST Rules & OWASP Top 10", "url": "https://semgrep.dev/docs/getting-started/quickstart/", "source": "Semgrep Docs", "type": "Docs", "duration": "10m read"},
    ],
    "core-03": [
        {"title": "FastAPI Full Course (Pydantic v2, SQLite & Auth)", "url": "https://www.youtube.com/watch?v=7t2alSnE2-I", "source": "YouTube · freeCodeCamp", "type": "Video", "duration": "1h 15m"},
        {"title": "n8n AI Agents & Webhook Automation Tutorial", "url": "https://www.youtube.com/watch?v=ZHH3sr234zY", "source": "YouTube · n8n", "type": "Video", "duration": "28m"},
        {"title": "Python Pydantic Tutorial — Data Validation (Used by FastAPI)", "url": "https://www.youtube.com/watch?v=M81pfi64eeM", "source": "YouTube · Corey Schafer", "type": "Video", "duration": "30m"},
        {"title": "Postman Postbot & Automated API Testing", "url": "https://learning.postman.com/docs/writing-scripts/test-scripts/", "source": "Postman Docs", "type": "Docs", "duration": "10m read"},
        {"title": "Langfuse LLM Observability Quickstart", "url": "https://langfuse.com/docs/get-started", "source": "Langfuse Docs", "type": "Docs", "duration": "8m read"},
    ],
    "swe-fs": [
        {"title": "v0 Tutorial: Beginner to Pro in 15 Minutes (Build UI with AI)", "url": "https://www.youtube.com/watch?v=Gb3tF3jp4XU", "source": "YouTube · Sean Matthew", "type": "Video", "duration": "15m"},
        {"title": "Docker & Multi-Stage Builds Crash Course", "url": "https://www.youtube.com/watch?v=3c-iBn73dDE", "source": "YouTube · TechWorld with Nana", "type": "Video", "duration": "45m"},
        {"title": "FastMCP Python Server Guide", "url": "https://gofastmcp.com/getting-started/welcome", "source": "FastMCP Docs", "type": "Docs", "duration": "12m read"},
        {"title": "Supabase Auth & Row-Level Security", "url": "https://supabase.com/docs/guides/database/postgres/row-level-security", "source": "Supabase Docs", "type": "Docs", "duration": "15m read"},
        {"title": "GitHub Actions CI/CD Workflows", "url": "https://docs.github.com/en/actions/quickstart", "source": "GitHub Docs", "type": "Docs", "duration": "10m read"},
    ],
    "swe-qa": [
        {"title": "Playwright Full Course & Trace Viewer Deep Dive", "url": "https://www.youtube.com/watch?v=Xz6lhEzgI5I", "source": "YouTube · Playwright", "type": "Video", "duration": "45m"},
        {"title": "Basics of Load Testing with k6 & Grafana (20 min)", "url": "https://www.youtube.com/watch?v=gvounvDSDGg", "source": "YouTube · Grafana k6", "type": "Video", "duration": "20m"},
        {"title": "Evaluate AI Agents & RAG in Python with Ragas", "url": "https://www.youtube.com/watch?v=dOKHuw52YTA", "source": "YouTube · NeuralNine", "type": "Video", "duration": "18m"},
        {"title": "Schemathesis Property-Based API Fuzzing", "url": "https://schemathesis.readthedocs.io/en/stable/", "source": "Schemathesis Docs", "type": "Docs", "duration": "12m read"},
        {"title": "OWASP ZAP Automated Security Baseline Scan", "url": "https://www.zaproxy.org/docs/docker/baseline-scan/", "source": "OWASP ZAP Docs", "type": "Docs", "duration": "10m read"},
    ],
    "swe-net": [
        {"title": "Wireshark Tutorial for Beginners (Step-by-Step Packet Guide)", "url": "https://www.youtube.com/watch?v=NdTu3bDTBbo", "source": "YouTube · LanWanNinja", "type": "Video", "duration": "22m"},
        {"title": "Containerlab Virtual Network Topologies", "url": "https://containerlab.dev/quickstart/", "source": "Containerlab Docs", "type": "Docs", "duration": "12m read"},
        {"title": "Ansible Network Automation & Lightspeed", "url": "https://docs.ansible.com/ansible/latest/network/index.html", "source": "Ansible Docs", "type": "Docs", "duration": "15m read"},
        {"title": "Terraform Infrastructure as Code Course", "url": "https://www.youtube.com/watch?v=SLB_c_ayRMo", "source": "YouTube · freeCodeCamp", "type": "Video", "duration": "1h 20m"},
        {"title": "Batfish Pre-Change Network Verification", "url": "https://batfish.readthedocs.io/en/latest/", "source": "Batfish Docs", "type": "Docs", "duration": "10m read"},
    ],
    "swe-iot": [
        {"title": "Wokwi ESP32 & MQTT Simulation Walkthrough", "url": "https://docs.wokwi.com/guides/esp32-wifi", "source": "Wokwi Docs", "type": "Docs", "duration": "10m read"},
        {"title": "PlatformIO + ESP32 Embedded C++ Setup", "url": "https://www.youtube.com/watch?v=JmvMvIphMnY", "source": "YouTube · DroneBot Workshop", "type": "Video", "duration": "32m"},
        {"title": "Getting Started with Edge Impulse (Embedded ML Walkthrough)", "url": "https://www.youtube.com/watch?v=lVr4pGeSQKg", "source": "YouTube · Edge Impulse", "type": "Video", "duration": "18m"},
        {"title": "Eclipse Mosquitto MQTT & Node-RED Telemetry", "url": "https://mosquitto.org/documentation/", "source": "Mosquitto Docs", "type": "Docs", "duration": "10m read"},
        {"title": "InfluxDB & Grafana IoT Time-Series Stack", "url": "https://docs.influxdata.com/influxdb/v2/get-started/", "source": "InfluxDB Docs", "type": "Docs", "duration": "12m read"},
    ],
}


def _pick_resources_for_module(mod_id: str) -> List[dict]:
    mid = (mod_id or "").lower()
    if "core-01" in mid:
        return VIDEO_AND_RESOURCE_BANK["core-01"]
    if "core-02" in mid:
        return VIDEO_AND_RESOURCE_BANK["core-02"]
    if "core-03" in mid:
        return VIDEO_AND_RESOURCE_BANK["core-03"]
    if "swe-fs" in mid:
        return VIDEO_AND_RESOURCE_BANK["swe-fs"]
    if "swe-qa" in mid:
        return VIDEO_AND_RESOURCE_BANK["swe-qa"]
    if "swe-net" in mid:
        return VIDEO_AND_RESOURCE_BANK["swe-net"]
    if "swe-iot" in mid:
        return VIDEO_AND_RESOURCE_BANK["swe-iot"]
    return []


def build_track1_guided_course(
    mod_id: str,
    code: str,
    title: str,
    tools: List[dict],
    tool_examples: List[dict],
    checkpoints: List[dict],
    phases: dict,
    case_study: dict,
) -> Optional[dict]:
    """Builds a self-contained guided course journey for any Track 1 module (Common Core + Sem 5-7 Specializations)."""
    resources = _pick_resources_for_module(mod_id)
    if not resources:
        return None

    ex_by_name = {e.get("tool_name", "").lower(): e for e in (tool_examples or [])}

    # Partition tools across 4 core learning lessons + 1 Capstone/Verification lesson
    p1 = phases.get("phase_1", {})
    p2 = phases.get("phase_2", {})
    p3 = phases.get("phase_3", {})
    p4 = phases.get("phase_4", {})

    def _tool_bundle(slice_tools: List[dict]) -> List[dict]:
        out = []
        for t in slice_tools:
            name = t.get("name", "AI Tool")
            ex = ex_by_name.get(name.lower(), {})
            out.append({
                "tool_name": name,
                "purpose": t.get("purpose", ""),
                "tier": t.get("tier", "Tool"),
                "url": t.get("url", ""),
                "worked_example": ex.get("example_prompt_or_command", ""),
                "expected_output": ex.get("expected_output", ""),
                "pitfall_to_avoid": ex.get("pitfall_to_avoid", ""),
            })
        return out

    # Distribute tools cleanly across lessons 1..4 so every single tool is taught inside a lesson
    buckets: List[List[dict]] = [[], [], [], []]
    for idx, t in enumerate(tools):
        buckets[idx % 4].append(t)

    cp_list = list(checkpoints or [])

    lessons = [
        {
            "id": "lesson_1",
            "step_number": 1,
            "title": p1.get("title", f"Foundations & Setup for {code}"),
            "duration": p1.get("duration", "1.5 Hours"),
            "learning_objective": (p1.get("why_it_matters") or f"Establish clean engineering fundamentals and workspace baseline for {title}."),
            "concepts": p1.get("concepts", [])[:4],
            "integrated_tools": _tool_bundle(buckets[0]),
            "videos_and_resources": resources[:2],
            "hands_on_checkpoint": cp_list[0] if len(cp_list) > 0 else {
                "id": "cp_1",
                "title": f"Baseline Setup ({code})",
                "verification_criteria": "Run starter code/environment and record baseline output.",
            },
        },
        {
            "id": "lesson_2",
            "step_number": 2,
            "title": p2.get("title", "AI-Assisted Implementation & Prompt Workflows"),
            "duration": p2.get("duration", "2.5 Hours"),
            "learning_objective": (p2.get("why_it_matters") or "Apply AI tools with strict schema/context constraints instead of blind code generation."),
            "concepts": p2.get("concepts", [])[:4],
            "integrated_tools": _tool_bundle(buckets[1]),
            "videos_and_resources": resources[2:4] if len(resources) >= 4 else resources[:2],
            "hands_on_checkpoint": cp_list[1] if len(cp_list) > 1 else {
                "id": "cp_2",
                "title": "Guided AI Tool Drills",
                "verification_criteria": "Execute worked prompt/CLI recipes and save reproducible logs.",
            },
        },
        {
            "id": "lesson_3",
            "step_number": 3,
            "title": p3.get("title", "Debugging, Edge Cases & Production Hardening"),
            "duration": p3.get("duration", "3 Hours"),
            "learning_objective": (p3.get("why_it_matters") or p3.get("project_brief") or "Catch AI hallucinations, edge-case bugs, and security defects manually."),
            "concepts": (p3.get("hallucination_traps") or p3.get("definition_of_done") or [])[:4],
            "integrated_tools": _tool_bundle(buckets[2]),
            "videos_and_resources": resources[3:5] if len(resources) >= 5 else resources[-2:],
            "hands_on_checkpoint": cp_list[2] if len(cp_list) > 2 else {
                "id": "cp_3",
                "title": "Bug & Hallucination Catch",
                "verification_criteria": "Patch at least 1 subtle defect per tool with passing assertions.",
            },
        },
        {
            "id": "lesson_4",
            "step_number": 4,
            "title": f"Case Study Architecture & Capstone Verification ({code})",
            "duration": p4.get("duration", "2 Hours"),
            "learning_objective": f"Apply {case_study.get('title', title)} patterns, verify measurable KPIs, and submit all {len(tools)} tool proofs to unlock the exam.",
            "concepts": [
                f"Case Study Problem: {case_study.get('problem_statement', '')}",
                f"Resolved Pitfalls: {case_study.get('pitfalls_resolved', '')}",
                f"Target Outcome: {case_study.get('measurable_outcome', '')}",
            ],
            "integrated_tools": _tool_bundle(buckets[3]),
            "videos_and_resources": resources[:1] + resources[-1:],
            "hands_on_checkpoint": cp_list[3] if len(cp_list) > 3 else {
                "id": "cp_4",
                "title": f"Complete All {len(tools)} Tool Proofs & Unlock Exam",
                "verification_criteria": f"Verify all {len(tools)}/{len(tools)} tool proofs and pass the 12-question exam (>=80%).",
            },
        },
    ]

    return {
        "is_self_contained_course": True,
        "course_subtitle": f"Self-Contained Guided Course · {len(lessons)} Lessons · {len(tools)} Integrated AI Tools · Videos, Docs & Case Study",
        "lessons": lessons,
    }
