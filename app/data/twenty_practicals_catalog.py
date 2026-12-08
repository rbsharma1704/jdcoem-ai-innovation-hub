"""
Unified 20-Practical Industry Pathway Engine (Covering 15-20 AI Tools End-to-End per Module + 20-Marks Practical Tests + Big Final Test).
"""
import re
from typing import Dict, List, Optional
from app.data.twenty_practicals_specs_123 import SPECS_TRACKS_123
from app.data.twenty_practicals_specs_456 import SPECS_TRACKS_456
from app.data.self_contained_tool_playbooks import (
    build_tool_playbook,
    get_domain_resources,
    get_resources_for_lesson,
)

ALL_MODULE_PRACTICAL_SPECS: Dict[str, dict] = {
    **SPECS_TRACKS_123,
    **SPECS_TRACKS_456,
}

# Verified official URLs for expanded 15-20 tools per module
EXPANDED_TOOL_URLS: Dict[str, str] = {
    "github codespaces": "https://github.com/features/codespaces",
    "github codespaces + copilot free": "https://github.com/features/codespaces",
    "chatgpt free": "https://chatgpt.com/",
    "claude free": "https://claude.ai/",
    "git + gitlens": "https://git-scm.com/docs",
    "coderabbit ai": "https://www.coderabbit.ai/",
    "google colab gemini": "https://colab.research.google.com/",
    "pandas + pandasai": "https://pandas.pydata.org/docs/",
    "duckdb + sqlfluff": "https://duckdb.org/docs/",
    "playwright + codegen": "https://playwright.dev/docs/codegen",
    "playwright mcp": "https://github.com/microsoft/playwright-mcp",
    "mcp (campus & db mcp)": "https://modelcontextprotocol.io/introduction",
    "postman + postbot": "https://learning.postman.com/docs/getting-started/basics/about-postbot/",
    "n8n ai workflow": "https://docs.n8n.io/",
    "v0.dev + tailwind": "https://v0.dev/",
    "cursor + typescript": "https://www.cursor.com/",
    "supabase + row-level security": "https://supabase.com/docs/guides/database/postgres/row-level-security",
    "docker + trivy": "https://trivy.dev/",
    "codiumai (qodo)": "https://www.qodo.ai/",
    "wireshark + tshark": "https://www.wireshark.org/docs/man-pages/tshark.html",
    "scipy fft + edge impulse": "https://edgeimpulse.com/",
    "wokwi + freertos": "https://wokwi.com/",
    "mqttx + hivemq": "https://mqttx.app/",
    "tsfresh": "https://tsfresh.readthedocs.io/",
    "cadquery (colab)": "https://cadquery.readthedocs.io/",
    "onshape free": "https://www.onshape.com/en/education/",
    "ifcopenshell (colab)": "https://ifcopenshell.org/",
    "pandapower / pypsa": "https://www.pandapower.org/",
    "pybamm": "https://pybamm.org/",
    "pybullet (colab)": "https://pybullet.org/",
    "perplexity ai": "https://www.perplexity.ai/",
    "google notebooklm": "https://notebooklm.google.com/",
    "presidio pii redactor": "https://microsoft.github.io/presidio/",
    "posthog free": "https://posthog.com/docs",
    "ideogram free / flux.1": "https://ideogram.ai/",
    "recraft vector svg": "https://www.recraft.ai/",
    "davinci resolve": "https://www.blackmagicdesign.com/products/davinciresolve",
    "tripo3d / meshy free": "https://www.tripo3d.ai/",
    "edge-tts": "https://github.com/rany2/edge-tts",
    "behance": "https://www.behance.net/",
    "aider ai": "https://aider.chat/",
    "sourcegraph cody": "https://sourcegraph.com/cody",
    "google ai studio (gemini)": "https://aistudio.google.com/",
    "black & isort": "https://black.readthedocs.io/",
    "mypy": "https://mypy-lang.org/",
    "pre-commit": "https://pre-commit.com/",
    "gitlens": "https://www.gitkraken.com/gitlens",
    "openrefine": "https://openrefine.org/",
    "sweetviz": "https://github.com/fbdesignpro/sweetviz",
    "sqlfluff": "https://sqlfluff.com/",
    "hypothesis": "https://hypothesis.readthedocs.io/",
    "httpie": "https://httpie.io/",
    "insomnia": "https://insomnia.rest/",
    "trufflehog": "https://trufflesecurity.com/trufflehog",
    "groq free api": "https://console.groq.com/",
    "tailwind css": "https://tailwindcss.com/docs",
    "shadcn/ui": "https://ui.shadcn.com/",
    "next.js app router": "https://nextjs.org/docs",
    "lucide icons": "https://lucide.dev/",
    "react hook form": "https://react-hook-form.com/",
    "zod": "https://zod.dev/",
    "storybook": "https://storybook.js.org/",
    "axe devtools": "https://www.deque.com/axe/devtools/",
    "lighthouse": "https://developer.chrome.com/docs/lighthouse/",
    "eslint a11y": "https://github.com/jsx-eslint/eslint-plugin-jsx-a11y",
    "dbeaver": "https://dbeaver.io/",
    "prisma / drizzle orm": "https://orm.drizzle.team/",
    "row-level security (rls)": "https://supabase.com/docs/guides/database/postgres/row-level-security",
    "postgresql": "https://www.postgresql.org/docs/",
    "hadolint": "https://github.com/hadolint/hadolint",
    "dive": "https://github.com/wagoodman/dive",
    "trivy": "https://trivy.dev/",
    "act (local ci)": "https://nektosact.com/",
    "allure report": "https://allurereport.org/",
    "faker.js": "https://fakerjs.dev/",
    "msw (mock service worker)": "https://mswjs.io/",
    "pixelmatch": "https://github.com/mapbox/pixelmatch",
    "checkly": "https://www.checklyhq.com/",
    "hoppscotch": "https://hoppscotch.io/",
    "newman": "https://learning.postman.com/docs/collections/using-newman-cli/command-line-integration-with-newman/",
    "nuclei": "https://docs.projectdiscovery.io/tools/nuclei/overview",
    "burp community": "https://portswigger.net/burp/communitydownload",
    "mitmproxy": "https://mitmproxy.org/",
    "coverage.py": "https://coverage.readthedocs.io/",
    "strykerjs": "https://stryker-mutator.io/",
    "promptfoo": "https://www.promptfoo.dev/",
    "giskard": "https://docs.giskard.ai/",
    "bandit": "https://bandit.readthedocs.io/",
    "codecov": "https://about.codecov.io/",
    "tcpdump": "https://www.tcpdump.org/",
    "packettotal": "https://packettotal.com/",
    "mtr / traceroute": "https://www.bitwizard.nl/mtr/",
    "iperf3": "https://iperf.fr/",
    "dig / dnsviz": "https://dnsviz.net/",
    "zeek": "https://zeek.org/",
    "suricata": "https://suricata.io/",
    "textfsm": "https://github.com/google/textfsm",
    "ntc-templates": "https://github.com/networktocode/ntc-templates",
    "napalm": "https://napalm.readthedocs.io/",
    "nornir": "https://nornir.readthedocs.io/",
    "jinja2": "https://jinja.palletsprojects.com/",
    "yamllint": "https://yamllint.readthedocs.io/",
    "localstack (free aws sim)": "https://www.localstack.cloud/",
    "opentofu": "https://opentofu.org/",
    "infracost": "https://www.infracost.io/",
    "tailscale": "https://tailscale.com/",
    "loki": "https://grafana.com/oss/loki/",
    "alertmanager": "https://prometheus.io/docs/alerting/latest/alertmanager/",
    "thonny ide": "https://thonny.org/",
    "unity (c unit testing)": "https://www.throwtheswitch.org/unity",
    "cppcheck": "https://cppcheck.sourceforge.io/",
    "clang-format": "https://clang.llvm.org/docs/ClangFormat.html",
    "netron": "https://netron.app/",
    "mqttx": "https://mqttx.app/",
    "telegraf": "https://www.influxdata.com/time-series-platform/telegraf/",
    "cadvisor": "https://github.com/google/cadvisor",
    "dbt-duckdb": "https://docs.getdbt.com/docs/core/connect-data-platform/duckdb-setup",
    "evidence.dev / metabase oss": "https://evidence.dev/",
    "xgboost": "https://xgboost.readthedocs.io/",
    "lightgbm": "https://lightgbm.readthedocs.io/",
    "yellowbrick": "https://www.scikit-yb.org/",
    "imbalanced-learn": "https://imbalanced-learn.org/",
    "lime": "https://github.com/marcotcr/lime",
    "chromadb": "https://www.trychroma.com/",
    "rank-bm25": "https://github.com/dorianbrown/rank_bm25",
    "trulens": "https://www.trulens.org/",
    "instructor": "https://python.useinstructor.com/",
    "smolagents": "https://huggingface.co/docs/smolagents/index",
    "crawl4ai": "https://docs.crawl4ai.com/",
    "docling (ibm)": "https://ds4sd.github.io/docling/",
    "marker pdf": "https://github.com/VikParuchuri/marker",
    "presidio (pii redaction)": "https://microsoft.github.io/presidio/",
    "pint (unit safety)": "https://pint.readthedocs.io/",
    "sympy": "https://www.sympy.org/",
    "wolfram alpha": "https://www.wolframalpha.com/",
    "onshape free education": "https://www.onshape.com/en/education/",
    "onshape ai advisor": "https://www.onshape.com/",
    "openscad": "https://openscad.org/",
    "zoo / text-to-cad": "https://zoo.dev/",
    "meshlab": "https://www.meshlab.net/",
    "trimesh": "https://trimesh.org/",
    "simscale": "https://www.simscale.com/academic-program/",
    "tinkercad circuits": "https://www.tinkercad.com/circuits",
    "shapely": "https://shapely.readthedocs.io/",
    "openpyxl": "https://openpyxl.readthedocs.io/",
    "civils.ai": "https://www.civils.ai/",
    "cvat": "https://www.cvat.ai/",
    "sam (segment anything)": "https://segment-anything.com/",
    "supervision": "https://supervision.roboflow.com/",
    "rasterio": "https://rasterio.readthedocs.io/",
    "osmnx": "https://osmnx.readthedocs.io/",
    "google earth engine": "https://earthengine.google.com/",
    "networkx": "https://networkx.org/",
    "opendss": "https://www.epri.com/pages/sa/opendss",
    "ltspice / ngspice": "https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html",
    "pybamm": "https://pybamm.org/",
    "pybullet": "https://pybullet.org/",
    "opc-ua (python-opcua)": "https://github.com/FreeOpcUa/opcua-asyncio",
    "google trends": "https://trends.google.com/",
    "answerthepublic": "https://answerthepublic.com/",
    "exploding topics / glimpse": "https://explodingtopics.com/",
    "mospi / rbi data": "https://www.mospi.gov.in/",
    "razorpay pricing calc": "https://razorpay.com/pricing/",
    "causal (free tier)": "https://causal.app/",
    "stripe atlas metrics": "https://stripe.com/guides",
    "microsoft clarity": "https://clarity.microsoft.com/",
    "growthbook": "https://www.growthbook.io/",
    "optimizely calc": "https://www.optimizely.com/sample-size-calculator/",
    "looker studio": "https://lookerstudio.google.com/",
    "india code portal": "https://www.indiacode.nic.in/",
    "indian kanoon": "https://indiankanoon.org/",
    "diffchecker": "https://www.diffchecker.com/",
    "obsidian": "https://obsidian.md/",
    "napkin ai": "https://www.napkin.ai/",
    "excalidraw": "https://excalidraw.com/",
    "grammarly": "https://www.grammarly.com/",
    "calendly": "https://calendly.com/",
    "hubspot free crm": "https://www.hubspot.com/products/crm",
    "brevo / mailchimp free": "https://www.brevo.com/",
    "whatsapp business": "https://business.whatsapp.com/",
    "buffer free": "https://buffer.com/",
    "coolors.co": "https://coolors.co/",
    "realtime colors": "https://www.realtimecolors.com/",
    "webaim contrast checker": "https://webaim.org/resources/contrastchecker/",
    "fontjoy / google fonts": "https://fonts.google.com/",
    "recraft.ai": "https://www.recraft.ai/",
    "remove.bg / photoroom": "https://www.photoroom.com/",
    "vectorizer.ai / inkscape": "https://inkscape.org/",
    "photopea": "https://www.photopea.com/",
    "whimsical ai": "https://whimsical.com/",
    "lottiefiles": "https://lottiefiles.com/",
    "maze free": "https://maze.co/",
    "stark (figma a11y)": "https://www.getstark.co/",
    "unsplash + iconify": "https://iconify.design/",
    "shotcut / kdenlive": "https://kdenlive.org/",
    "mixkit / freesound": "https://mixkit.co/",
    "opusclip": "https://www.opus.pro/",
    "veed.io": "https://www.veed.io/",
    "ffmpeg": "https://ffmpeg.org/",
    "audiomass (browser)": "https://audiomass.co/",
    "bandlab web": "https://www.bandlab.com/",
    "edge tts (python free)": "https://github.com/rany2/edge-tts",
    "openai whisper": "https://github.com/openai/whisper",
    "subtitleedit": "https://www.nikse.dk/subtitleedit",
    "descript free": "https://www.descript.com/",
    "poly haven": "https://polyhaven.com/",
    "mixamo": "https://www.mixamo.com/",
    "sketchfab": "https://sketchfab.com/",
    "model-viewer / a-frame": "https://modelviewer.dev/",
    "gltf-transform": "https://gltf-transform.dev/",
    "gltf validator": "https://github.khronos.org/glTF-Validator/",
    "photoroom": "https://www.photoroom.com/",
}


def _resolve_expanded_url(tool_name: str, pb_url: str) -> str:
    low = (tool_name or "").strip().lower()
    if low in EXPANDED_TOOL_URLS:
        return EXPANDED_TOOL_URLS[low]
    for k, u in sorted(EXPANDED_TOOL_URLS.items(), key=lambda x: len(x[0]), reverse=True):
        if k in low or low in k:
            return u
    return pb_url


def _match_anchor_tool(tool_name: str, anchor_tools: List[dict]) -> Optional[str]:
    low = (tool_name or "").lower()
    for at in anchor_tools:
        aname = (at.get("name") or "").strip()
        alow = aname.lower()
        if not alow:
            continue
        if alow in low or low in alow or alow.split()[0] in low.split():
            return aname
    return None


def _build_plain_how_to_do(tool_name: str, task: str, pb: dict, mod_code: str, track_id: str) -> dict:
    setup = list(pb.get("setup_steps") or [])
    how = list(pb.get("how_to_use_steps") or [])
    url = _resolve_expanded_url(tool_name, pb.get("url", ""))
    steps = []
    if setup:
        steps.append(f"Open {tool_name} ({url}): {setup[0]}")
    else:
        steps.append(f"Open {tool_name} ({url}) in Chrome or your lab workspace.")
    if len(how) >= 2:
        steps.append(f"Follow the task ({task}): {how[0]}")
        steps.append(f"Check carefully: {how[1]}")
    else:
        steps.append(f"Complete the task cleanly: {task}")
        steps.append("Read the tool output line by line before trusting or saving it.")
    steps.append("Run every Test Case below to verify your result works cleanly, then take the 20-Marks Practical Test.")

    return {
        "steps": steps,
        "prompt_or_command": pb.get("example_prompt_or_command") or f"# {mod_code} — {tool_name} Lab\n{task}",
        "zero_install_fallback": pb.get("zero_install_option") or f"4GB Laptop Option: Open {tool_name} free web tier ({url}) or Google Colab / GitHub Codespaces in Chrome.",
        "tool_url": url,
    }


def _collect_practical_resources(mod_id: str, track_id: str, tool_name: str, rm_resources: Optional[dict], domain_res: List[dict]) -> List[dict]:
    res = get_resources_for_lesson(
        mod_id=mod_id,
        track_id=track_id,
        lesson_kind="core_tool",
        tool_name=tool_name,
        tool_url=_resolve_expanded_url(tool_name, ""),
        module_learning_resources=rm_resources,
    )
    if not res:
        res = list(domain_res[:3])
    # Ensure tool official link is always present first if not already listed
    url = _resolve_expanded_url(tool_name, "")
    if url and not any(url in (r.get("url") or "") for r in res):
        res = [{"title": f"{tool_name} Official Quickstart", "url": url, "source": "Official Docs", "type": "Docs", "duration": "10m read"}] + res[:2]
    return res[:3]


def _build_starter_code_for_practical(row, idx: int, base_starter_code: Optional[dict]) -> Optional[dict]:
    """Return practical-specific starter code for cohesive specs; keep legacy idx==1 fallback for tuples."""
    if not isinstance(row, dict):
        return base_starter_code if idx == 1 else None
    snippet = (row.get("starter_code_snippet") or "").strip()
    sfile = (row.get("starter_file") or "").strip()
    if not snippet:
        return None
    display_name = sfile if sfile and not sfile.lower().endswith((".csv", ".pcap")) else f"practical_{idx}_starter.py"
    desc = f"Starter code for Practical {idx}: {row.get('title', '')}"
    if sfile and display_name != sfile:
        desc += f" (runs with downloaded {sfile})"
    return {
        "filename": display_name,
        "code": snippet,
        "description": desc,
    }


def _unpack_practical_row(row) -> dict:
    """Normalize either a cohesive Track 1 dict or legacy 8-tuple row into one common structure."""
    if isinstance(row, dict):
        return {
            "is_cohesive": bool(row.get("is_cohesive", True)),
            "title": row["title"],
            "tool": row["tool"],
            "aim": row.get("what_you_will_learn") or row.get("aim", ""),
            "task": row["task"],
            "achieved": row["achieved"],
            "tc1": row["tc1"],
            "tc2": row["tc2"],
            "tc3": row["tc3"],
            "platform": row.get("platform", "Browser / Cloud Lab (4GB Safe)"),
            "prerequisites": row.get("prerequisites", "None"),
            "what_you_will_learn": row.get("what_you_will_learn", ""),
            "ai_tool_rationale": row.get("ai_tool_rationale", ""),
            "steps": list(row.get("steps") or []),
            "prompt_or_command": row.get("prompt_or_command", ""),
            "common_mistake": row.get("common_mistake", ""),
            "starter_file": row.get("starter_file", ""),
            "career_kit": row.get("career_kit"),
        }
    p_title, tool_name, aim, task, achieved, tc1, tc2, tc3 = row
    return {
        "is_cohesive": False,
        "title": p_title,
        "tool": tool_name,
        "aim": aim,
        "task": task,
        "achieved": achieved,
        "tc1": tc1,
        "tc2": tc2,
        "tc3": tc3,
    }


def build_20_practicals_for_module(
    mod_id: str,
    code: str,
    title: str,
    track_id: str,
    anchor_tools: List[dict],
    base_roadmap: dict,
    case_study: dict,
    assess: dict,
    launcher_url: str,
) -> Optional[dict]:
    """Builds progressive cohesive or 20-practical industry pathways + Item N+1 Big Final Test."""
    spec = ALL_MODULE_PRACTICAL_SPECS.get(mod_id)
    if not spec:
        return None

    rm_res = base_roadmap.get("learning_resources")
    domain_res = get_domain_resources(mod_id, track_id, rm_res)
    starter_code = base_roadmap.get("starter_code")
    industry_apps = base_roadmap.get("realtime_industry_applications") or []
    project_name = spec.get("project_name") or case_study.get("title", code)

    lessons: List[dict] = []
    raw_rows = spec["practicals"]
    total_pracs = len(raw_rows)
    for idx, raw_row in enumerate(raw_rows, 1):
        u = _unpack_practical_row(raw_row)
        p_title = u["title"]
        tool_name = u["tool"]
        aim = u["aim"]
        task = u["task"]
        achieved = u["achieved"]
        tc1, tc2, tc3 = u["tc1"], u["tc2"], u["tc3"]
        is_cohesive = u["is_cohesive"]

        pb = build_tool_playbook(
            tool={"name": tool_name, "purpose": aim, "tier": "Free / Freemium / OSS", "url": _resolve_expanded_url(tool_name, "")},
            mod_code=code,
            mod_title=title,
            track_id=track_id,
        )
        turl = _resolve_expanded_url(tool_name, pb.get("url", ""))
        anchor_match = _match_anchor_tool(tool_name, anchor_tools)
        if is_cohesive:
            pitfall = u["common_mistake"] or pb.get("pitfall_to_avoid") or "Check edge cases before accepting AI output."
            cohesive_steps = list(u["steps"]) or _build_plain_how_to_do(tool_name, task, pb, code, track_id)["steps"]
            if len(cohesive_steps) < 3:
                cohesive_steps.append(f"Verify all 3 Test Cases below on your screen and confirm you avoided: {pitfall}")
            how_to_do = {
                "steps": cohesive_steps,
                "prompt_or_command": u["prompt_or_command"] or f"# {code} — {tool_name}\n{task}",
                "zero_install_fallback": pb.get("zero_install_option")
                or f"4GB Laptop Option: Open {tool_name} ({turl}) directly in Chrome or GitHub Codespaces / Google Colab.",
                "tool_url": turl,
            }
            methodology = f"{u['ai_tool_rationale']} Always catch manually: {pitfall}".strip()
        else:
            how_to_do = _build_plain_how_to_do(tool_name, task, pb, code, track_id)
            pitfall = pb.get("pitfall_to_avoid") or "Check edge cases, units, and outputs before accepting any AI result."
            methodology = (
                f"1. Observe baseline behavior or starter input first. "
                f"2. Apply {tool_name} step-by-step with clear constraints. "
                f"3. Catch common mistake manually ({pitfall}) and prove all 3 Test Cases pass."
            )

        resources = _collect_practical_resources(mod_id, track_id, tool_name, rm_res, domain_res)

        pid = f"practical_{idx}"
        cp_id = f"cp_{idx}"
        test_cases = [
            {"id": f"p_{idx}_tc_1", "label": f"TC-1: {tc1}"},
            {"id": f"p_{idx}_tc_2", "label": f"TC-2: {tc2}"},
            {"id": f"p_{idx}_tc_3", "label": f"TC-3: {tc3}"},
        ]

        # Concrete 4-step checklist compatible with existing exercises tests
        guided_exercises = [
            {
                "id": f"ex_{pid}_1",
                "step": 1,
                "title": f"Open {tool_name} (10 min)",
                "duration_label": "10 min",
                "objective": how_to_do["steps"][0],
                "starter_snippet": how_to_do["zero_install_fallback"],
                "verification_check": f"{tool_name} is open and ready on your laptop or browser.",
            },
            {
                "id": f"ex_{pid}_2",
                "step": 2,
                "title": "Run Practical Task (15 min)",
                "duration_label": "15 min",
                "objective": task,
                "starter_snippet": how_to_do["prompt_or_command"],
                "verification_check": achieved,
            },
            {
                "id": f"ex_{pid}_3",
                "step": 3,
                "title": "Verify All 3 Test Cases (10 min)",
                "duration_label": "10 min",
                "objective": f"Check TC-1, TC-2, and TC-3 against your output and confirm you avoided: {pitfall}",
                "starter_snippet": f"{tc1}\n{tc2}\n{tc3}",
                "verification_check": "All 3 Test Cases checked green.",
            },
            {
                "id": f"ex_{pid}_4",
                "step": 4,
                "title": "Take 20-Marks Practical Test (5 min)",
                "duration_label": "5 min",
                "objective": f"Score at least 16/20 (80%) on the {p_title} Practical Test.",
                "starter_snippet": pb.get("proof_deliverable") or "Complete the 5-question (20 Marks) Practical Test cleanly.",
                "verification_check": "Scored >= 16/20 on this practical's 20-Marks Test.",
            },
        ]

        lecture_notes = [
            {"heading": f"1. Aim — {p_title}", "summary": f"{aim} {pb.get('simple_analogy', '')}".strip()},
            {"heading": "2. Methodology (Simple Steps)", "summary": methodology},
            {"heading": "3. Common Mistake to Catch Manually", "summary": pitfall},
        ]

        sample_query = f"{task} {u.get('starter_file', '')} {how_to_do.get('prompt_or_command', '')} {achieved} {' '.join(u.get('steps') or [])}"
        matched_samples = _match_sample_files(sample_query)
        prac_starter_code = _build_starter_code_for_practical(raw_row, idx, starter_code)

        lessons.append({
            "id": pid,
            "step_number": idx,
            "lesson_kind": "industry_practical",
            "is_cohesive": is_cohesive,
            "title": f"Practical {idx}: {p_title}",
            "tool_name": tool_name,
            "duration": "40 min",
            "study_hours_breakdown": {
                "total_hours": 0.65,
                "theory_hours": 0.1,
                "media_hours": 0.1,
                "exercises_hours": 0.35,
                "deliverable_hours": 0.05,
                "quiz_hours": 0.05,
            },
            "platform": u.get("platform") or pb.get("zero_install_option") or "Browser / 4GB Laptop Safe",
            "prerequisites": u.get("prerequisites") or ("None — First Practical" if idx == 1 else f"Completed Practical {idx - 1}"),
            "what_you_will_learn": u.get("what_you_will_learn") or aim,
            "ai_tool_rationale": u.get("ai_tool_rationale") or "",
            "project_name": project_name,
            "career_kit": u.get("career_kit"),
            "aim": aim,
            "goal": achieved,
            "resources": resources,
            "methodology": methodology,
            "task": task,
            "sample_files": matched_samples,
            "how_to_do": how_to_do,
            "what_will_be_achieved": achieved,
            "test_cases": test_cases,
            "evaluation": {
                "total_marks": 20,
                "passing_marks": 16,
                "marks_per_question": 4,
                "question_count": 5,
                "criteria": f"Verify all 3 Test Cases on your own screen (check off above) + score >= 16/20 on the 20-Marks Practical Test.",
                "is_anchor_proof_tool": bool(anchor_match),
                "anchor_tool_name": anchor_match,
            },
            "learning_objective": f"Aim: {aim} Goal: {achieved}",
            "why_it_matters": aim,
            "starter_code": prac_starter_code,
            "real_world_application": None if is_cohesive else (industry_apps[(idx - 1) % len(industry_apps)] if industry_apps else None),
            "concepts": [f"Aim: {aim}", f"Goal: {achieved}", f"Watch Out: {pitfall}"],
            "deep_theory_notes": [
                f"Plain Aim: {aim}",
                f"Workflow Methodology: {methodology}",
                f"Target Outcome: {achieved}",
                f"Mistake to Catch: {pitfall}",
            ],
            "lecture_notes": lecture_notes,
            "guided_exercises": guided_exercises,
            "acceptance_criteria": [tc1, tc2, tc3],
            "integrated_tools": [
                {
                    "tool_name": tool_name,
                    "purpose": aim,
                    "tier": "Free / Freemium / OSS",
                    "url": turl,
                    "free_parity_alternative": pb.get("free_parity_alternative"),
                    "simple_analogy": pb.get("simple_analogy", ""),
                    "zero_install_option": how_to_do["zero_install_fallback"],
                    "setup_steps": how_to_do["steps"][:2],
                    "how_to_use_steps": how_to_do["steps"],
                    "worked_example": how_to_do["prompt_or_command"],
                    "expected_output": achieved,
                    "pitfall_to_avoid": pitfall,
                    "proof_deliverable": pb.get("proof_deliverable") or f"Saved link or screenshot verifying {p_title}.",
                }
            ],
            "videos_and_resources": resources,
            "hands_on_checkpoint": {
                "id": cp_id,
                "title": f"Complete Practical {idx} & Pass 20-Marks Test",
                "verification_criteria": f"Pass all 3 Test Cases + score >=16/20 on Practical {idx} Test.",
            },
            "lesson_quiz_meta": {
                "question_count": 5,
                "marks_per_question": 4,
                "total_marks": 20,
                "passing_marks": 16,
                "passing_score_percent": 80,
                "unlimited_retries": True,
                "title": f"Practical {idx} Evaluation Test (20 Marks)",
            },
        })

    # Item N+1: Big Final Test after all practicals
    big_step = total_pracs + 1
    is_cohesive_mod = bool(lessons and lessons[0].get("is_cohesive"))
    lessons.append({
        "id": f"practical_{big_step}_big_test",
        "step_number": big_step,
        "lesson_kind": "capstone_exam_prep",
        "is_cohesive": is_cohesive_mod,
        "title": f"Big Final Test: {code} Comprehensive Module Exam",
        "tool_name": f"Full {len(spec['tools_15_20'])}-Tool Stack",
        "duration": "60 min",
        "study_hours_breakdown": {
            "total_hours": 1.0,
            "theory_hours": 0.1,
            "media_hours": 0.1,
            "exercises_hours": 0.4,
            "deliverable_hours": 0.1,
            "quiz_hours": 0.3,
        },
        "platform": "Browser Exam Engine (Built-In)",
        "prerequisites": f"Practicals 1-{total_pracs} & {len(anchor_tools)} Core Anchor Tool Proofs",
        "what_you_will_learn": f"Verify end-to-end mastery across Practicals 1-{total_pracs} inside '{project_name}'.",
        "project_name": project_name,
        "aim": f"Test your combined mastery across all {total_pracs} Practicals and {len(spec['tools_15_20'])} tools in {title}.",
        "goal": f"Pass the final {code} Big Module Exam (>={assess.get('passing_score_percent', 70)}%) and unlock the next module in your track.",
        "resources": domain_res[:3],
        "methodology": f"1. Review Practical 1-{total_pracs} Test Cases & mistakes caught. 2. Ensure Anchor Tool Proofs ({len(anchor_tools)} tools) are submitted. 3. Take the randomized Big Comprehensive Module Exam.",
        "task": f"Connect what you built across Practicals 1-{total_pracs} for '{project_name}' and complete the Big Comprehensive Module Exam.",
        "how_to_do": {
            "steps": [
                "Step 1: Verify your Core Anchor Tool Proof links open cleanly in an Incognito browser window.",
                "Step 2: Review any 20-Marks Practical Tests where you scored below 16/20.",
                f"Step 3: Click 'Start Big Final Module Exam' below and score >= {assess.get('passing_score_percent', 70)}%.",
            ],
            "prompt_or_command": f"# Pre-Exam No-AI Self-Check:\n# 1. Explain 3 bugs or traps you caught manually across Practicals 1-{total_pracs}.\n# 2. Verify all Test Cases and Anchor Tool Links.",
            "zero_install_fallback": "Runs directly inside this platform browser window — zero external install needed.",
            "tool_url": launcher_url,
        },
        "what_will_be_achieved": f"Verified {code} module completion credential covering {len(spec['tools_15_20'])} AI tools across {total_pracs} industry practicals.",
        "test_cases": [
            {"id": f"p_{big_step}_tc_1", "label": f"TC-1: Completed hands-on checks across Practicals 1-{total_pracs}."},
            {"id": f"p_{big_step}_tc_2", "label": f"TC-2: Submitted Anchor Tool Proof links ({len(anchor_tools)}/{len(anchor_tools)})."},
            {"id": f"p_{big_step}_tc_3", "label": f"TC-3: Scored >= {assess.get('passing_score_percent', 70)}% on the Big Comprehensive Module Exam."},
        ],
        "evaluation": {
            "total_marks": 100,
            "passing_marks": assess.get("passing_score_percent", 70),
            "criteria": f"Submit Anchor Tool Proofs + score >= {assess.get('passing_score_percent', 70)}% on the Big Comprehensive Module Exam ({assess.get('question_count', 15)} scenario questions).",
            "is_big_final_test": True,
        },
        "learning_objective": f"Verify end-to-end readiness across all {total_pracs} Practicals in {title} before taking the Big Final Module Test.",
        "why_it_matters": f"Proves you can choose the right AI tool among {len(spec['tools_15_20'])} industry tools and catch mistakes manually without copying blindly.",
        "case_study": case_study,
        "assessment_profile": assess,
        "integrated_tools": [],
        "videos_and_resources": domain_res[:3],
        "concepts": [
            f"End-to-End Integration across {len(spec['tools_15_20'])} tools",
            f"Project Audit: {project_name}",
            f"Big Comprehensive Module Test (>={assess.get('passing_score_percent', 70)}%)",
        ],
        "deep_theory_notes": [
            f"Review all {len(spec['tools_15_20'])} tools covered across Practicals 1-{total_pracs}.",
            f"Pitfalls Resolved in Case Study: {case_study.get('pitfalls_resolved', 'Verify boundary & safety checks.')}",
            "Explain your architecture and debugging decisions clearly without AI.",
            f"Pass the Big Comprehensive Exam (>= {assess.get('passing_score_percent', 70)}%).",
        ],
        "lecture_notes": [
            {"heading": "1. Integration Goal", "summary": f"Connect all {total_pracs} practical workflows cleanly inside '{project_name}'."},
            {"heading": "2. Final Review", "summary": case_study.get("pitfalls_resolved") or "Audit edge cases, privacy/security rules, and test outputs."},
            {"heading": "3. Big Final Test", "summary": f"Pass the {assess.get('question_count', 15)}-question Comprehensive Module Exam."},
        ],
        "guided_exercises": [
            {"id": f"ex_p{big_step}_1", "step": 1, "title": f"Review {total_pracs} Practicals (15 min)", "duration_label": "15 min", "objective": "Confirm all practical tasks and Test Cases are complete.", "starter_snippet": f"Checklist: Practicals 1-{total_pracs} reviewed", "verification_check": "All practical concepts clear."},
            {"id": f"ex_p{big_step}_2", "step": 2, "title": "Verify Anchor Tool Links (10 min)", "duration_label": "10 min", "objective": f"Confirm all {len(anchor_tools)} Core Anchor Tool Proof links open publicly.", "starter_snippet": "Test links in Incognito window", "verification_check": "Anchor Tool gate 100% submitted."},
            {"id": f"ex_p{big_step}_3", "step": 3, "title": "5-Min Quick Confidence Quiz (5 min)", "duration_label": "5 min", "objective": "Take the 20-Marks Capstone Readiness Quick Quiz.", "starter_snippet": f"Take Practical {big_step} Quick Quiz", "verification_check": "Scored >= 16/20."},
            {"id": f"ex_p{big_step}_4", "step": 4, "title": "Complete Big Final Module Test (30 min)", "duration_label": "30 min", "objective": f"Pass the Big Comprehensive Module Exam (>={assess.get('passing_score_percent', 70)}%).", "starter_snippet": "Click 'Start Big Final Module Exam'", "verification_check": "Module Marked Completed."},
        ],
        "acceptance_criteria": [
            f"Practicals 1-{total_pracs} completed covering {len(spec['tools_15_20'])} tools.",
            f"All {len(anchor_tools)} Core Anchor Tool Proofs submitted cleanly.",
            f"Big Final Module Exam passed (>= {assess.get('passing_score_percent', 70)}%).",
        ],
        "hands_on_checkpoint": {
            "id": f"cp_{big_step}",
            "title": f"Pass Big Final Module Test ({code})",
            "verification_criteria": f"Submit Anchor Proofs and pass the Big Comprehensive Module Exam (>={assess.get('passing_score_percent', 70)}%).",
        },
        "lesson_quiz_meta": {
            "question_count": 5,
            "marks_per_question": 4,
            "total_marks": 20,
            "passing_marks": 16,
            "passing_score_percent": 80,
            "unlimited_retries": True,
            "title": f"{code} Big Test Warmup Check (20 Marks)",
        },
    })

    total_hours = round(
        sum(float(l.get("study_hours_breakdown", {}).get("total_hours", 0.65)) for l in lessons),
        1,
    )
    return {
        "lessons": lessons,
        "tools_15_20": list(spec["tools_15_20"]),
        "total_hours": total_hours,
    }


_SAMPLE_FILE_DESCRIPTIONS: Dict[str, str] = {
    "retail_dirty.csv": "Messy Indian retail orders CSV (25 rows with trailing whitespace, 'Rs.' currency strings, missing cities & negative count edge case).",
    "retail.csv": "Clean multi-row retail orders CSV with intentional NULL city/discount edge cases for SQL & analytics.",
    "sensor_log.csv": "Motor temperature & voltage CSV with string-unit traps ('29.1 C') and missing telemetry gaps.",
    "gtm_crm_leads.csv": "Synthetic Indian B2B SaaS leads CSV (City, Stage, INR Deal Value, Next Action Date).",
    "tokens.json": "Starter W3C Design Tokens JSON (brand colors, surfaces, typography spacing) for CSS & UI.",
    "capture.pcap": "Safe synthetic 4-packet loopback .pcap capture (DNS, HTTP 8001, MQTT 1883) for tshark & Wireshark.",
    "retransmit_sample.pcap": "Synthetic TCP capture containing healthy frames plus TCP retransmission & RST errors for incident triage.",
    "order_pricing_service.py": "JDCOEM Campus Canteen & Bookstore starter Python service with intentional float & discount bugs.",
    "broken_receipt.py": "Python GST receipt formatter with float rounding drift and negative discount defects to debug.",
    "cart_bug.py": "Multi-item bookstore cart subtotal calculator with boundary bugs for pytest & Hypothesis.",
    "messy_billing.py": "Unformatted billing script with bare except, type mismatches & poor naming for Ruff/Mypy cleanup.",
    "test_pricing_starter.py": "Starter pytest test suite testing positive totals, GST calculation & error handling.",
    "campusmart_portal.html": "Single-file CampusMart store order portal HTML page ready for Playwright E2E selector labs.",
    "unsafe_order_search.py": "Intentionally vulnerable Python SQLite search script demonstrating f-string SQL injection & key exposure.",
    "order_eligibility_lab.py": "Starter student order discount & scholarship eligibility module with boundary conditions.",
    "student_attendance.csv": "Clean 15-student attendance & CIE marks CSV dataset for Pandas, DuckDB & FastAPI labs.",
    "campus_grievance_api.py": "Starter FastAPI Campus Helpdesk API with /tickets, /triage, and SQLite persistence.",
    "sample_tickets.json": "20 realistic student IT & hostel grievance JSON payloads for Pydantic & AI triage testing.",
    "api_test_starter.py": "Starter FastAPI TestClient suite verifying POST/GET/422 validation on helpdesk endpoints.",
    "webhook_verify_starter.py": "Starter webhook signature & payload verifier for n8n + FastAPI triage integration.",
    "BookingsDashboard.tsx": "Starter Next.js TypeScript bookings table component ready for Tailwind, Zod & a11y fixes.",
    "campus_db_schema.sql": "PostgreSQL + Supabase Row-Level Security (RLS) starter schema for campus room bookings.",
    "campus_mcp_server.py": "Starter Model Context Protocol (MCP) server exposing safe read-only campus resource tools.",
    "Dockerfile.starter": "Starter Dockerfile with root user & unpinned packages ready to harden into multi-stage non-root build.",
    "practice_storefront.html": "Interactive multi-screen CampusMart checkout page for Playwright locator & POM tests.",
    "test_workspace_e2e.py": "Starter Playwright Python Page Object test checking dynamic cart totals & error banners.",
    "qa_users_fixture.json": "Synthetic test users & API contract fixture JSON for Schema/Postbot verification.",
    "qa_sample_api.py": "Sample FastAPI target with intentional IDOR & auth bugs for Postman + Bandit testing.",
    "k6_load_test.js": "Starter Grafana k6 load & latency script asserting p95 < 250ms & error rate < 1%.",
    "pricing_rules_to_mutate.py": "Boundary-heavy fee/discount logic designed to survive naive tests yet catch surviving mutants via mutmut.",
    "promptfooconfig.yaml": "Promptfoo YAML test suite asserting JSON schema, hallucination refusal & prompt-injection defense.",
    "rag_eval_cases.json": "12 golden Q&A evaluation test cases (context + expected ground truth) for RAG/AI safety gating.",
    "llm_eval_gate.py": "Python script parsing Promptfoo/JSON eval outputs to pass/fail CI quality gates automatically.",
    "pcap_triage_starter.py": "Starter Python wrapper parsing tshark JSON packet output into AI-ready incident summaries.",
    "hosts.yaml": "Starter Nornir/NetDevOps YAML inventory mapping lab switches, IPs & management roles.",
    "show_ip_int_brief.txt": "Sample switch CLI `show ip interface brief` output ready for TextFSM regex parsing.",
    "vlan_template.j2": "Jinja2 switch VLAN & port security configuration template ready for idempotent rendering.",
    "netdevops_acl_auditor.py": "Python ACL policy auditor verifying zero `permit any any` security risks.",
    "vpc_zero_trust_starter.tf": "Starter OpenTofu/Terraform config with an open 0.0.0.0/0 SSH rule ready for Trivy remediation.",
    "tailscale_acl_starter.json": "Zero-trust Tailscale HuJSON ACL restricting lab SSH access to ops-group only.",
    "slo_budget.csv": "Service availability CSV computing downtime minutes vs 99.9% SLO error budget.",
    "esp32_freertos_starter.ino": "Starter ESP32 Arduino/FreeRTOS sketch for Wokwi dual-task DHT22 sensor & watchdog labs.",
    "sensor_math.c": "Embedded C fixed-point ring buffer & averaging code with off-by-one bug for Cppcheck/Unity.",
    "test_sensor_unity.c": "Unity C unit test harness verifying ring-buffer bounds and NaN sensor guardrails.",
    "tinyml_vibration_samples.csv": "Labeled 3-axis accelerometer motor vibration CSV (Normal vs Bearing Fault) for SciPy FFT & TinyML.",
    "tinyml_quantize_starter.py": "Python script verifying float32 vs int8 quantized TinyML footprint & accuracy drift.",
    "edge_gateway_starter.py": "Local SQLite store-and-forward MQTT gateway buffering sensor payloads across Wi-Fi drops.",
    # Track 2 & Track 3 Datasets / Starters
    "campusmart_customers.csv": "CampusMart synthetic student customer & cohort CSV with leading-zero IDs and signup months for DuckDB/dbt joins.",
    "dbt_staging_starter.sql": "Starter dbt staging SQL model trimming strings, casting numeric rupees & preserving string IDs.",
    "campus_demand_history.csv": "Monthly CampusMart & Canteen demand time-series CSV with exam-week spikes & semester breaks.",
    "student_risk_cohort.csv": "Synthetic cohort dataset containing leaky post-event columns vs honest early-semester features + Fairlearn subgroup column.",
    "forecasting_xai_starter.py": "Google Colab starter pipeline computing honest CV MAE/AUC + SHAP feature attributions cleanly.",
    "jdcoem_handbook_sample.txt": "Synthetic college attendance, fee concession & exam grievance policy handbook for grounded RAG testing.",
    "rag_benchmark_qa.json": "10 ground-truth Q&A pairs referencing exact clauses inside jdcoem_handbook_sample.txt for Ragas evaluation.",
    "reference_vs_current_scores.csv": "Reference vs shifted production prediction logs for Evidently AI covariate drift checks.",
    "mlops_drift_starter.py": "Minimal FastAPI + Evidently PSI drift check & MLflow experiment logging starter script.",
    "langgraph_swarm_starter.py": "Bounded LangGraph StateGraph starter (`max_steps=4`, SQLiteSaver checkpointer) with mock offline LLM fallback.",
    "notice_board_mock.html": "Safe local scholarship notice board HTML page with clean dates plus hidden prompt-injection test text.",
    "scholarship_application_sample.txt": "Synthetic scholarship applicant letter with dummy PII fields & structured eligibility figures for Docling/Presidio.",
    "web_agent_guard_starter.py": "Starter Pydantic + regex prompt-injection sanitizer and FastMCP read-only tool wrapper.",
    "hitl_agent_service_starter.py": "FastAPI + SSE + fakeredis idempotency lock + LangGraph HITL approval resume starter service.",
    "redteam_agent_prompts.yaml": "Promptfoo adversarial security suite testing fee-waiver SQL/prompt injection & data leakage probes.",
    "Dockerfile.agent": "Starter multi-stage non-root container definition for packaging the HITL agent API securely.",
    # Track 4 Engineering (Core, Civil, EE, Mech) Datasets / Starters
    "motor_waveform.csv": "50Hz motor vibration acceleration samples CSV (200Hz sampling rate, DC offset + 38Hz imbalance tone).",
    "eng_telemetry_starter.py": "Google Colab Python starter demonstrating Pint SI dimensional checks and zero-mean SciPy FFT extraction.",
    "bracket_specs.json": "Parametric L-bracket engineering dimensions (width_mm, thickness_mm, bolt_dia_mm, fillet_r_mm) with safety rules.",
    "parametric_cad_starter.py": "Colab OpenSCAD/CadQuery & Trimesh watertight STL verification starter script for L-bracket CAD.",
    "vibration_stream.json": "Sample ESP32 MQTT JSON telemetry stream with temperature, RMS vibration & sudden drift outlier burst.",
    "smart_sensor_anomaly_starter.py": "PyOD IsolationForest + train/test split-safe anomaly scorer reading vibration_stream.json cleanly.",
    "campus_block_sample.ifc": "Minimal valid IFC2X3 OpenBIM ASCII building file containing metre units, 2 concrete columns & 1 beam.",
    "is456_beam_inputs.csv": "Singly reinforced RC beam design inputs CSV (`b_mm`, `d_mm`, `fck`, `fy`, `mu_knm`) for IS-456 checking.",
    "civil_bim_boq_starter.py": "Python OpenBIM volume BOQ aggregator & IS-456 shear/flexure checker starter script.",
    "wall_crack_metrics.csv": "Measured concrete crack width/length observations with camera calibration factor (`px_per_mm`) & shear flags.",
    "campus_elevation_grid.csv": "Digital Elevation Model (DEM) XY height grid CSV modeling low-lying campus stormwater ponding pockets.",
    "civil_crack_cv_starter.py": "Colab OpenCV crack width measurement & Rasterio/NumPy slope ponding identifier starter.",
    "construction_tasks_cpm.csv": "Hostel block construction tasks CSV (Task, Duration Days, Predecessors, Daily Delay Cost INR).",
    "concrete_mix_trials.csv": "Supplementary cementitious (fly-ash/slag) concrete mix lab trials CSV (28-day MPa vs kg CO2/m3).",
    "civil_cpm_mix_starter.py": "NetworkX Critical Path float calculator + Optuna concrete mix strength/CO2 tradeoff starter.",
    "ev_feeder_load_24h.csv": "24-hour distribution substation feeder load profile CSV with evening EV fast-charger surge.",
    "current_harmonics_50hz.csv": "Non-linear inverter current waveform CSV (fundamental 50Hz + 3rd/5th/7th harmonics) for IEEE-519 THD audit.",
    "ee_harmonics_grid_starter.py": "Colab SciPy FFT Total Harmonic Distortion (THD%) & Pandapower bus voltage sag analyzer starter.",
    "li_ion_drive_cycle.csv": "Dynamic EV Li-ion cell current, terminal voltage & surface temp drive-cycle CSV for BMS SoC validation.",
    "ev_bms_mcsa_starter.py": "Group-split-safe SoC Coulomb counting + 3-phase motor fault classifier starter script.",
    "substation_telemetry_sample.csv": "Time-stamped SCADA feeder telemetry CSV (`kV`, `amps`, `breaker_state`) containing brief link-drop gaps.",
    "substation_scada_starter.py": "Hysteresis deadband alarm filter & SQLite SCADA packet buffer starter script.",
    "bracket_load_cases.json": "Static cantilever load cases JSON (`force_N`, `arm_mm`, `material_yield_MPa`) for lightweighting verification.",
    "mech_fea_lightweight_starter.py": "Python bending stress, Safety Factor & fillet concentration multiplier checker before FEA.",
    "bearing_run_to_failure.csv": "Run-to-failure bearing kurtosis, RMS & cycle index telemetry CSV across 3 distinct bearings.",
    "mech_rul_vision_starter.py": "Bearing-grouped train/test XGBoost RUL regression + kurtosis outlier gate starter script.",
    "cnc_machine_oee_log.csv": "Shift-wise CNC machine run, micro-stop downtime, cycle-time & scrap counts CSV for OEE KPI audit.",
    "industry4_twin_oee_starter.py": "Pandas Availability×Performance×Quality OEE calculator & PyBullet 2-link arm bounds check starter.",
    # Track 5 Business & FinTech Templates / Datasets
    "mom_test_interview_log.csv": "12 customer discovery interview notes CSV separating vague compliments from real INR pain & workarounds.",
    "tam_sam_som_template.csv": "Bottom-up Indian SaaS market sizing calculator spreadsheet (`Segment Count × ARPU × Reach %`) with source URL column.",
    "saas_unit_economics_starter.csv": "Monthly B2B SaaS driver table (Signups, Paid%, ARPU INR, COGS%, Marketing Spend) with gross-margin LTV guard.",
    "cohort_retention_raw.csv": "Monthly customer subscription retention matrix CSV showing active seat decay from Month 0 to Month 6.",
    "three_statement_burn_template.csv": "12-month cash runway & Sensitivity (Best/Base/Worst) financial template CSV for Google Sheets/Colab.",
    "funnel_events_sample.csv": "Anonymized SaaS signup-to-checkout clickstream CSV uncovering mobile OTP abandonment drop-offs.",
    "ab_pricing_experiment.csv": "Randomized Rs.499 vs Rs.699 pricing experiment summary CSV (`visitors`, `conversions`, `net_margin_inr`).",
    "sample_saas_nda_vendor.txt": "Synthetic SaaS Vendor Agreement containing 3 planted poison clauses (AI training rights on student PII, Rs.100 liability cap, auto-renewal).",
    "dpdp_consent_checklist.json": "India DPDP Act 2023 notice, purpose limitation, grievance officer & erasure SLA verification checklist JSON.",
    "seed_pitch_data_room.json": "Verified key metrics & citations JSON linking BIZ-101/201/301 proofs cleanly to slide numbers.",
    "vc_objections_matrix.csv": "Hard seed-investor Q&A matrix CSV (`Objection`, `Weak Defense`, `Evidence-Backed Answer`).",
    "dpiit_pitch_readiness.json": "Startup India DPIIT recognition eligibility criteria & institutional incubator dossier checklist JSON.",
    # Track 6 Creative Design & Digital Media Assets
    "brand_tokens_starter.css": "CSS custom properties starter stylesheet generated from `tokens.json` with WCAG AA contrast pair markers.",
    "ux_wireframe_brief.json": "Campus TechFest responsive ticket-pass user flow JSON listing required breakpoints (`375px`, `768px`, `1280px`).",
    "accessible_checkout_starter.html": "Clean semantic HTML checkout frame ready for keyboard focus, ARIA labels & Lighthouse audits.",
    "storyboard_shotlist_template.csv": "30-second video reel shotlist CSV (`Shot #`, `Duration s`, `Camera Move`, `Key Frame Prompt`, `Color LUT Note`).",
    "subtitle_timing_sample.srt": "Clean bilingual timing subtitle `.srt` track aligned to 30-second launch reel beats.",
    "multilingual_script_en_hi.txt": "Bilingual English + natural Hinglish voiceover script with phonetic bracket hints for technical acronyms.",
    "voiceover_lufs_checklist.json": "Audio mastering target specs JSON (`-14 LUFS integrated`, `-1.0 dBTP true peak`, `-18 dB music ducking`).",
    "sample_lowpoly_crate.obj": "Lightweight valid Wavefront ASCII `.obj` prop mesh (8 vertices, 12 clean triangles) for Blender/Three.js.",
    "threejs_viewer_starter.html": "Zero-build CDN Three.js responsive WebGL viewer HTML with `devicePixelRatio <= 2` cap and OrbitControls.",
    "campaign_launch_brief.json": "Omnichannel creative brief JSON linking logo SVG, video reel, audio LUFS & 3D WebGL KPI proofs.",
    "behance_case_study_template.md": "Recruiter-ready Behance case study Markdown template highlighting prompt-to-QA metrics and before/after proofs.",
}

SAMPLE_DATASETS_BY_FILENAME: Dict[str, dict] = {
    fname: {
        "filename": fname,
        "url": f"/static/samples/{fname}",
        "description": desc,
    }
    for fname, desc in _SAMPLE_FILE_DESCRIPTIONS.items()
}


def _match_sample_files(text: str) -> List[dict]:
    low = (text or "").lower()
    matched = []
    for fname, meta in SAMPLE_DATASETS_BY_FILENAME.items():
        pat = r"(?<![a-z0-9_.-])" + re.escape(fname.lower()) + r"(?![a-z0-9_.-])"
        if re.search(pat, low):
            matched.append(dict(meta))
    return matched


def _rotate_options(opts: List[str], shift: int) -> List[str]:
    if not opts:
        return opts
    k = shift % len(opts)
    return opts[k:] + opts[:k]


def build_practical_20_mark_questions(mod_id: str, code: str, title: str, lesson: dict) -> List[dict]:
    """
    Generates up to 5 unique, practical-grounded MCQs (4 marks each = 20 Marks total)
    strictly based on the selected Practical's Aim, How-To-Do, Test Cases, Achievement, and Pitfall.
    """
    lid = lesson.get("id", "practical_1")
    step_num = int(lesson.get("step_number", 1) or 1)
    p_title = lesson.get("title", f"Practical {step_num}")
    tool_name = lesson.get("tool_name") or (
        (lesson.get("integrated_tools") or [{}])[0].get("tool_name")
    ) or code
    aim = (lesson.get("aim") or lesson.get("learning_objective") or f"Apply {tool_name} safely.").strip()
    achieved = (lesson.get("what_will_be_achieved") or lesson.get("goal") or "Verified clean practical deliverable.").strip()
    tcs = lesson.get("test_cases") or []
    tc1 = (tcs[0].get("label") if len(tcs) > 0 else "TC-1: Core output verified.").replace("TC-1: ", "")
    tc2 = (tcs[1].get("label") if len(tcs) > 1 else "TC-2: Edge case checked cleanly.").replace("TC-2: ", "")
    it = (lesson.get("integrated_tools") or [{}])[0]
    pitfall = (it.get("pitfall_to_avoid") or "Trusting the AI's very first output without testing edge cases.").strip()
    zero_opt = (lesson.get("how_to_do") or {}).get("zero_install_fallback") or f"Use the free web tier or Google Colab / Codespaces path for {tool_name}."

    raw_qs = [
        {
            "id": f"{mod_id}_{lid}_pq1",
            "question": f"[{p_title}] Which statement accurately describes the core problem solved by using {tool_name} in this practical?",
            "options": _rotate_options([
                aim,
                f"To optimize raw UI animations and bundle CSS fonts before checking {code} requirements",
                f"To replace backend validation and rely purely on client-side styling defaults in {tool_name}",
                f"To store unvalidated raw outputs directly into production without checking {code} acceptance rules",
            ], step_num),
            "correct_answer": aim,
            "explanation": f"Practical {step_num} applies {tool_name} specifically toward: {aim}",
        },
        {
            "id": f"{mod_id}_{lid}_pq2",
            "question": f"[{p_title}] Which real-world failure mode must you actively verify and catch when working with {tool_name}?",
            "options": _rotate_options([
                pitfall,
                "Running automated assertions on boundary values before sharing links",
                "Keeping personal emails, keys, and sample tokens separate from public prompts",
                "Exporting clean minimal artifacts that match each Test Case requirement",
            ], step_num + 1),
            "correct_answer": pitfall,
            "explanation": f"Watch out for this recurring {tool_name} failure mode: {pitfall}",
        },
        {
            "id": f"{mod_id}_{lid}_pq3",
            "question": f"[{p_title}] Before marking Test Case 1 as Pass, what concrete result must be visible on screen?",
            "options": _rotate_options([
                tc1,
                f"Only confirming {tool_name} opens in a browser tab without saving or testing any sample input",
                f"Using synthetic hardcoded return values when {tool_name} raises a validation mismatch",
                "Focusing purely on formatting aesthetics rather than verifying input/output correctness",
            ], step_num + 2),
            "correct_answer": tc1,
            "explanation": f"Test Case 1 explicitly checks: {tc1}",
        },
        {
            "id": f"{mod_id}_{lid}_pq4",
            "question": f"[{p_title}] How does Test Case 2 confirm that the final outcome ({achieved}) actually holds?",
            "options": _rotate_options([
                f"Verify '{tc2}' so your final output delivers: {achieved}",
                "Run only the single default happy-path input once on clean formatted data",
                "Treat AI confidence explanations as sufficient proof without re-running checks",
                "Skip negative/empty boundary checks to keep runtime under one second",
            ], step_num + 3),
            "correct_answer": f"Verify '{tc2}' so your final output delivers: {achieved}",
            "explanation": f"Confirming '{tc2}' ensures you genuinely achieve: {achieved}",
        },
        {
            "id": f"{mod_id}_{lid}_pq5",
            "question": f"[{p_title}] On a 4GB RAM student laptop or locked college lab PC without local admin installs, which path keeps you unblocked?",
            "options": _rotate_options([
                zero_opt,
                "Run heavy local Docker containers with multiple background databases at once",
                "Install unverified third-party GUI binaries requiring root permissions",
                "Write untested pseudo-code on paper instead of executing the cloud/browser path",
            ], step_num),
            "correct_answer": zero_opt,
            "explanation": f"The student-accessible path for {tool_name} is: {zero_opt}",
        },
    ]
    return raw_qs
