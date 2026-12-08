"""
Comprehensive Module Roadmap Enrichment & 18-Question Stratified Exam Bank Generator.
Provides:
- Curated supplemental tools so every published module has 5-8 high-value industry tools
- Concrete measurable goals, interactive verification checkpoints, expanded multi-format resources
- Real-world engineering case studies, worked per-tool usage examples, and real-time industry applications
- 18-question stratified exam pools per module covering Concept Mastery, Tool Application,
  Debugging & Hallucination Catch, and Case Study Architecture.
"""
from typing import Dict, List, Optional
from app.data.track1_course_journeys import build_track1_guided_course
from app.data.v43_curriculum_spec import (
    sanitize_legacy_tool_name,
    build_v43_n_plus_2_roadmap,
    build_v43_24_questions,
    get_ai_000_questions,
)
from app.data.self_contained_tool_playbooks import build_tool_playbook, resolve_tool_url, DOMAIN_LESSON_RESOURCES


# Supplemental real-world tools to ensure every published module has 5-8 substantive tools
SUPPLEMENTAL_MODULE_TOOLS: Dict[str, List[dict]] = {
    "mod-core-01": [
        {"name": "Ruff & Pytest", "url": "https://docs.astral.sh/ruff/", "purpose": "Fast AST linting and boundary unit tests to catch AI-generated syntax/type regressions", "tier": "Free / OSS"},
    ],
    "mod-core-02": [
        {"name": "Pandera", "url": "https://pandera.readthedocs.io/", "purpose": "Runtime DataFrame schema validation before SQL/analytics ingestion", "tier": "Free / OSS"},
    ],
    "mod-core-03": [
        {"name": "Langfuse", "url": "https://langfuse.com/", "purpose": "Open-source LLM trace observability, prompt latency, and token cost auditing", "tier": "Free / OSS"},
    ],
    "mod-swe-iot-01": [
        {"name": "Arduino CLI & Serial Monitor", "url": "https://arduino.github.io/arduino-cli/", "purpose": "Automated firmware compilation and UART telemetry debugging", "tier": "Free / OSS"},
    ],
    "mod-swe-net-02": [
        {"name": "Cisco pyATS / Genie", "url": "https://developer.cisco.com/pyats/", "purpose": "Structured network state parsing and pre/post-change validation", "tier": "Free / OSS"},
    ],
    "mod-swe-iot-03": [
        {"name": "Prometheus & cAdvisor", "url": "https://prometheus.io/", "purpose": "Edge container and telemetry scraper metrics monitoring", "tier": "Free / OSS"},
    ],
    "mod-ag-701": [
        {"name": "LangSmith / Arize Phoenix", "url": "https://phoenix.arize.com/", "purpose": "Production multi-agent trace evaluation, latency profiling, and HITL auditing", "tier": "Free / OSS"},
    ],
    "mod-eng-civ-01": [
        {"name": "Speckle BIM", "url": "https://speckle.systems/", "purpose": "Open-source 3D CAD/BIM model versioning and collaborative geometry streaming", "tier": "Free / OSS"},
    ],
    "mod-eng-ee-01": [
        {"name": "Pandapower", "url": "https://www.pandapower.org/", "purpose": "Python power-flow and short-circuit grid simulation", "tier": "Free / OSS"},
    ],
    "mod-eng-mech-01": [
        {"name": "ParaView", "url": "https://www.paraview.org/", "purpose": "Post-processing FEA/CFD stress fields and mesh convergence visualization", "tier": "Free / OSS"},
    ],
    "mod-eng-civ-02": [
        {"name": "Label Studio", "url": "https://labelstud.io/", "purpose": "Defect annotation workflow for concrete cracks, spalling, and site safety vision datasets", "tier": "Free / OSS"},
    ],
    "mod-eng-ee-02": [
        {"name": "ONNX Runtime", "url": "https://onnxruntime.ai/", "purpose": "Quantized low-latency edge inference for substation anomaly models", "tier": "Free / OSS"},
    ],
    "mod-eng-mech-02": [
        {"name": "SciPy Signal / FFT", "url": "https://docs.scipy.org/doc/scipy/reference/signal.html", "purpose": "Bearing vibration spectral feature extraction prior to anomaly scoring", "tier": "Free / OSS"},
    ],
    "mod-eng-civ-03": [
        {"name": "GeoPandas & Folium", "url": "https://geopandas.org/", "purpose": "Geospatial corridor mapping and flood-zone overlay analytics", "tier": "Free / OSS"},
        {"name": "Google OR-Tools", "url": "https://developers.google.com/optimization", "purpose": "Mixed-integer optimization for fleet routing and material dispatch", "tier": "Free / OSS"},
    ],
    "mod-eng-ee-03": [
        {"name": "Prometheus", "url": "https://prometheus.io/", "purpose": "Time-series scraping and alert rules for smart-grid telemetry exporters", "tier": "Free / OSS"},
    ],
    "mod-eng-mech-03": [
        {"name": "Node-RED", "url": "https://nodered.org/", "purpose": "Low-code IIoT telemetry flow wiring between PLC/MQTT and InfluxDB", "tier": "Free / OSS"},
    ],
}


# Curated worked usage examples matched by substring/keyword in tool name
TOOL_USAGE_LIBRARY: List[tuple] = [
    ("cursor", {
        "scenario": "Multi-file refactor with strict invariant preservation",
        "example_prompt_or_command": "@codebase Inspect pricing.py and tests/. Refactor discount calculation to use decimal.Decimal with ROUND_HALF_UP. Do NOT change function signatures. Output unified diff + failing edge-case tests first.",
        "expected_output": "Clean diff replacing float arithmetic with Decimal('0.01') quantization + 4 new boundary tests passing under pytest -v.",
        "pitfall_to_avoid": "Accepting Tab/Composer edits blindly when Cursor invents non-existent helper imports or converts Decimal back to float inside JSON serialization."
    }),
    ("copilot", {
        "scenario": "Test-driven function synthesis with explicit type contracts",
        "example_prompt_or_command": "# Write a pure function parse_ledger_row(raw: dict) -> Decimal that raises ValueError on negative qty or missing 'unit_price'. Use Decimal, never float.",
        "expected_output": "Deterministic parser rejecting None/negative values, validated by parameterized pytest cases.",
        "pitfall_to_avoid": "Ghost-text completions silently using dict['key'] instead of .get() or swallowing ValueError with bare except."
    }),
    ("windsurf", {
        "scenario": "Cascade cross-module dependency trace & bug fix",
        "example_prompt_or_command": "Trace all callers of calculate_tax() across app/ and fix inconsistent rounding precision without breaking existing API response schemas.",
        "expected_output": "Call-graph summary + synchronized patch across service and schema layers with 0 broken tests.",
        "pitfall_to_avoid": "Letting Cascade auto-edit test expectations to match buggy code instead of fixing the production bug."
    }),
    ("coderabbit", {
        "scenario": "Automated PR diff security and edge-case audit",
        "example_prompt_or_command": "Open PR with >=3 changed files -> review CodeRabbit inline findings -> resolve race conditions, SQL string interpolation, and missing null guards before merge.",
        "expected_output": "PR review checklist showing >=2 real defects caught and patched in follow-up commit.",
        "pitfall_to_avoid": "Resolving review threads without verifying whether the suggested fix breaks downstream callers."
    }),
    ("playwright", {
        "scenario": "Deterministic E2E user journey with network/DOM assertions",
        "example_prompt_or_command": "npx playwright test tests/checkout.spec.ts --trace=on\n# Use getByRole('button', { name: 'Submit' }) and await expect(locator).toBeVisible() — never waitForTimeout().",
        "expected_output": "All E2E specs pass across Chromium & WebKit with trace.zip showing zero console/5xx errors.",
        "pitfall_to_avoid": "Hardcoded sleep(3000) calls or brittle CSS selectors (.btn-1 > div:nth-child(2)) generated by naive recorders."
    }),
    ("qodo", {
        "scenario": "Automated boundary & regression test suite generation",
        "example_prompt_or_command": "Run Qodo Cover on target module -> generate parameterized edge-case tests for empty strings, leap-year dates, max-int, and concurrent writes.",
        "expected_output": "Branch coverage climbs from <60% to >=90% with explicit mutation-killing assertions.",
        "pitfall_to_avoid": "Keeping generated tests that only assert `result is not None` without checking exact output invariants."
    }),
    ("duckdb", {
        "scenario": "Zero-copy SQL profiling over multi-million-row Parquet/CSV",
        "example_prompt_or_command": "SELECT department, COUNT(*) AS rows, COUNT(*) FILTER (WHERE score IS NULL) AS nulls, QUANTILE_CONT(score, 0.95) AS p95 FROM read_csv_auto('data.csv') GROUP BY 1;",
        "expected_output": "Sub-second profile table exposing null rates, skewed distributions, and schema anomalies before model/BI load.",
        "pitfall_to_avoid": "Auto-casting mixed numeric/string IDs silently into DOUBLE and losing leading zeros."
    }),
    ("semgrep", {
        "scenario": "Static AST security scan (SAST) in CI",
        "example_prompt_or_command": "semgrep --config p/owasp-top-ten --config p/python --error app/",
        "expected_output": "0 high-severity findings (SQLi, hardcoded secrets, unsafe yaml.load) and clean exit code 0.",
        "pitfall_to_avoid": "Suppressing findings with `# nosemgrep` instead of parameterizing the query or sanitizing input."
    }),
    ("n8n", {
        "scenario": "Webhook-triggered AI classification + deterministic schema router",
        "example_prompt_or_command": "Webhook Trigger -> Schema Validator (IF node) -> LLM Structured JSON Output -> Postgres/Slack Alert + Dead-Letter Error Branch",
        "expected_output": "End-to-end execution log handling both valid payloads and malformed inputs without silent drops.",
        "pitfall_to_avoid": "Connecting LLM raw text straight into downstream API calls without JSON Schema validation or retry backoff."
    }),
    ("pydantic", {
        "scenario": "Strict typed LLM structured output contract",
        "example_prompt_or_command": "class TicketTriage(BaseModel):\n    severity: Literal['P0','P1','P2']\n    summary: str = Field(min_length=15, max_length=200)\n    confidence: float = Field(ge=0.0, le=1.0)",
        "expected_output": "Validated Python object rejecting malformed/hallucinated enum values automatically with ValidationError retry.",
        "pitfall_to_avoid": "Using unconstrained dict outputs from LLMs and crashing downstream parsers on missing keys."
    }),
    ("postman", {
        "scenario": "Automated API contract & negative-auth test suite via Postbot",
        "example_prompt_or_command": "pm.test('Rejects unauthenticated write with 401/403', () => { pm.expect([401,403]).to.include(pm.response.code); });\npm.test('Response matches OpenAPI schema', () => { pm.response.to.have.jsonSchema(schema); });",
        "expected_output": "Collection runner passes 100% of positive + negative security assertions.",
        "pitfall_to_avoid": "Only testing HTTP 200 happy paths and shipping broken 422/403 error handling."
    }),
    ("gitguardian", {
        "scenario": "Pre-commit & repo history secret leak prevention",
        "example_prompt_or_command": "ggshield secret scan repo . --exit-zero=false",
        "expected_output": "Zero exposed API keys, JWT secrets, or DB connection strings across staged diffs and git history.",
        "pitfall_to_avoid": "Deleting an API key in a new commit without rotating it or scrubbing earlier commits."
    }),
    ("langgraph", {
        "scenario": "Stateful cyclic agent graph with bounded retries & HITL checkpoint",
        "example_prompt_or_command": "graph.add_conditional_edges('verify', route_or_retry, {'pass': END, 'retry': 'planner', 'escalate': 'human_review'})\n# Enforce max_iterations=3 in AgentState.",
        "expected_output": "Traceable state transitions with zero infinite loops and resumable checkpoint thread_id.",
        "pitfall_to_avoid": "Unbounded agent loops burning API credits when a tool returns repeated validation errors."
    }),
    ("fastmcp", {
        "scenario": "Typed Model Context Protocol server exposing read/write tools safely",
        "example_prompt_or_command": "@mcp.tool()\ndef query_inventory(sku: str) -> dict:\n    '''Read-only SKU lookup with strict regex validation.'''\n    if not re.fullmatch(r'[A-Z0-9-]{4,20}', sku): raise ValueError('Invalid SKU')",
        "expected_output": "MCP Inspector discovers tool schema cleanly and blocks malformed injection payloads.",
        "pitfall_to_avoid": "Exposing raw SQL/shell execution inside MCP tools without input allowlists."
    }),
    ("docker", {
        "scenario": "Multi-stage non-root container build with healthcheck",
        "example_prompt_or_command": "FROM python:3.12-slim AS runtime\nRUN useradd -m appuser && chown -R appuser /app\nUSER appuser\nHEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1",
        "expected_output": "Slim <200MB image running as non-root with verified /health probe.",
        "pitfall_to_avoid": "Running containers as root with `.env` secrets baked into image layers via COPY ."
    }),
    ("wireshark", {
        "scenario": "Packet-level TCP handshake & TLS/DNS latency triage",
        "example_prompt_or_command": "tshark -r capture.pcapng -Y 'tcp.analysis.retransmission || dns.time > 0.2' -T fields -e frame.number -e ip.src -e ip.dst -e tcp.analysis.flags",
        "expected_output": "Exact packet index pinpointing retransmissions, MTU fragmentation, or slow DNS upstream.",
        "pitfall_to_avoid": "Guessing application-layer timeouts without inspecting SYN/ACK RTT and TCP window scaling."
    }),
    ("wokwi", {
        "scenario": "Virtual ESP32/STM32 sensor + MQTT telemetry hardware simulation",
        "example_prompt_or_command": "Configure diagram.json (ESP32 + DHT22 + OLED) -> flash firmware -> stream JSON payload over WiFi/MQTT broker with watchdog timer enabled.",
        "expected_output": "Stable 1Hz sensor frames published without heap fragmentation or brownout resets.",
        "pitfall_to_avoid": "Using blocking `delay()` inside main loop and starving MQTT keepalive / WiFi stack."
    }),
    ("shap", {
        "scenario": "Model explainability & leakage detection via TreeExplainer",
        "example_prompt_or_command": "explainer = shap.TreeExplainer(model)\nshap_values = explainer(X_val)\nshap.plots.beeswarm(shap_values, max_display=12)",
        "expected_output": "Global + per-prediction feature attribution chart verifying domain-sensible drivers.",
        "pitfall_to_avoid": "Deploying a 99% AUC model whose top SHAP feature is a post-event target-leakage ID column."
    }),
    ("dbt", {
        "scenario": "Modular SQL transformation with schema & freshness tests",
        "example_prompt_or_command": "dbt build --select +mart_student_cohort\n# schema.yml enforces not_null, unique, and accepted_values tests.",
        "expected_output": "Materialized analytics mart with 100% passing data quality tests and lineage DAG.",
        "pitfall_to_avoid": "Joining raw un-deduplicated event tables directly in BI dashboards, inflating metrics 3x."
    }),
    ("yolo", {
        "scenario": "Industrial defect / safety object detection with mAP & latency benchmark",
        "example_prompt_or_command": "yolo detect train data=defects.yaml model=yolo11s.pt imgsz=640 epochs=50\nyolo val model=runs/detect/train/weights/best.pt",
        "expected_output": "mAP50 >= 0.85 on held-out test split with verified confusion matrix and <25ms inference.",
        "pitfall_to_avoid": "Splitting augmented frames from the same video clip across train and validation sets (data leakage)."
    }),
    ("influxdb", {
        "scenario": "High-frequency IIoT/grid time-series ingestion & Grafana alerting",
        "example_prompt_or_command": "from(bucket: \"telemetry\") |> range(start: -15m) |> filter(fn: (r) => r._measurement == \"motor_vib\") |> aggregateWindow(every: 10s, fn: mean)",
        "expected_output": "Live dashboard plotting rolling RMS vibration & threshold breach alerts <5s lag.",
        "pitfall_to_avoid": "Storing high-cardinality UUIDs as InfluxDB tags, causing series cardinality explosion."
    }),
    ("ragas", {
        "scenario": "Automated RAG faithfulness & context-recall evaluation gate",
        "example_prompt_or_command": "evaluate(eval_dataset, metrics=[faithfulness, answer_relevancy, context_recall])\n# Fail CI if faithfulness < 0.85.",
        "expected_output": "Quantitative JSON evaluation scorecard pinpointing retrieval misses vs. LLM hallucinations.",
        "pitfall_to_avoid": "Shipping RAG pipelines judged only on 3 manual 'vibe-check' prompts."
    }),
]


# Curated Domain Profiles for Case Studies, Goals, Checkpoints & Real-Time Industry Applications
DOMAIN_PROFILES: Dict[str, dict] = {
    "core-01": {
        "concrete_goals": [
            "Refactor a legacy buggy codebase to 100% decimal/null safety with zero floating-point currency drift.",
            "Adopt structured AI co-pilot workflows (AST search, diff review, Ruff + Pytest verification) while catching >=3 deliberate AI hallucinations.",
            "Maintain clean atomic Git commits with pre-merge automated lint & test checks passing."
        ],
        "case_study": {
            "title": "FinTech Invoice & GST Billing Drift Incident",
            "organization_context": "A mid-sized B2B SaaS billing engine processing 45,000 daily GST invoices.",
            "problem_statement": "AI-generated checkout helpers used Python `float` and `dict['discount']` lookups, causing Rs. 0.01-0.05 rounding mismatches on multi-line invoices and 500 crashes when optional coupon keys were absent.",
            "architecture_and_ai_workflow": "Engineers used Cursor AST search to map every arithmetic call site, migrated monetary fields to `decimal.Decimal` (`ROUND_HALF_UP`), added `ruff` + `pytest` parameterized boundary tests, and gated PRs via CodeRabbit AI diff review.",
            "pitfalls_resolved": "Caught AI suggestions that rounded intermediate line items before summing tax, and eliminated bare `except:` blocks hiding malformed payloads.",
            "measurable_outcome": "100% ledger reconciliation accuracy across 1.2M test rows and 68% faster PR bug triage."
        },
        "realtime_industry_applications": [
            {"sector": "FinTech & Payments", "company_pattern": "Razorpay / Stripe-style Ledger Teams", "live_workflow": "AI-assisted PR refactoring paired with deterministic Decimal invariant tests & automated Ruff/CodeRabbit gates.", "production_kpis": "0.00% currency drift, <15 min PR review cycle"},
            {"sector": "Enterprise SaaS", "company_pattern": "High-velocity Backend Engineering", "live_workflow": "Cursor/Copilot context-grounded multi-file migrations across legacy Python services.", "production_kpis": ">=90% branch coverage on refactored modules"}
        ],
    },
    "core-02": {
        "concrete_goals": [
            "Profile and clean raw institutional/enterprise datasets into schema-validated tables (0 silent nulls or duplicate PKs) using DuckDB & Pandera.",
            "Write deterministic Playwright E2E + Qodo boundary tests achieving >=90% branch coverage without flaky `sleep()` waits.",
            "Pass Semgrep OWASP/SAST scans with zero critical or high-severity vulnerabilities."
        ],
        "case_study": {
            "title": "EdTech Admissions Portal Data & E2E Reliability Overhaul",
            "organization_context": "University admissions & fee portal serving 18,000 concurrent applicants.",
            "problem_statement": "Duplicate CSV uploads corrupted reporting dashboards, and manual QA missed broken form states on mobile viewports, leading to failed fee receipts.",
            "architecture_and_ai_workflow": "Built a DuckDB + Pandera ingestion pipeline catching schema drift in <1s, paired with Playwright + Codegen & Playwright MCP E2E suites plus Qodo edge-case unit tests and Semgrep CI gates.",
            "pitfalls_resolved": "Replaced brittle AI-suggested `waitForTimeout(2000)` calls with role-based web-first assertions and fixed an unvalidated CSV formula-injection risk flagged by Semgrep.",
            "measurable_outcome": "99.94% clean admissions records and 82% reduction in post-release hotfixes."
        },
        "realtime_industry_applications": [
            {"sector": "E-Commerce & EdTech QA", "company_pattern": "Continuous Release Engineering", "live_workflow": "Playwright MCP + Trace Viewer CI pipelines verifying checkout/enrollment flows on every PR.", "production_kpis": "<2% test flake rate, 100% critical path coverage"},
            {"sector": "Analytics Engineering", "company_pattern": "Modern Data Stack Teams", "live_workflow": "DuckDB + Pandera pre-warehouse profiling catching upstream CSV/API schema breaks.", "production_kpis": "<5s profiling on 5M rows"}
        ],
    },
    "core-03": {
        "concrete_goals": [
            "Design and ship a persistent FastAPI + Pydantic v2 microservice with full OpenAPI contracts and Postman Postbot negative-auth tests.",
            "Build an automated n8n + PydanticAI structured webhook workflow with schema validation and dead-letter error handling.",
            "Eliminate secret leaks via GitGuardian and instrument LLM latency/cost traces with Langfuse."
        ],
        "case_study": {
            "title": "Automated Customer Escalation Triage Microservice",
            "organization_context": "SaaS support operations handling 6,000+ daily support webhooks.",
            "problem_statement": "Unstructured LLM summaries frequently broke downstream Jira/CRM webhooks and accidentally logged customer bearer tokens.",
            "architecture_and_ai_workflow": "FastAPI + Pydantic v2 backend persisted tickets in SQLite/Postgres; n8n orchestrated webhook ingestion -> PydanticAI strict JSON classification -> Langfuse trace logging, while GitGuardian & Postman Postbot enforced zero secret leaks and strict 401/422 contract checks.",
            "pitfalls_resolved": "Fixed silent n8n webhook drops during LLM rate limits by adding exponential retry + dead-letter queue routing.",
            "measurable_outcome": "4.2x faster P1 incident routing with 99.8% valid JSON schema compliance."
        },
        "realtime_industry_applications": [
            {"sector": "API & SaaS Platforms", "company_pattern": "AI-Native Microservice Teams", "live_workflow": "FastAPI + PydanticAI + Langfuse powering deterministic tool-calling endpoints.", "production_kpis": "<400ms P95 API overhead, 100% schema validity"},
            {"sector": "RevOps & Support Automation", "company_pattern": "n8n / Webhook Orchestration", "live_workflow": "Event-driven AI triage routing CRM/Slack alerts with strict secret scanning.", "production_kpis": "0 leaked credentials, >99.5% workflow delivery"}
        ],
    },
    "swe-fs": {
        "concrete_goals": [
            "Ship an accessible, responsive full-stack web app with clean component architecture, auth/RBAC, and persistent database state.",
            "Validate end-to-end UI accessibility, API contracts, and containerized CI/CD deployment with zero critical security alerts."
        ],
        "case_study": {
            "title": "Multi-Tenant Campus Placement & Interview Scheduler",
            "organization_context": "Full-stack placement platform connecting 2,500 students and 120 recruiters.",
            "problem_statement": "Rapidly AI-scaffolded UI components lacked keyboard accessibility, had N+1 database queries under slot-booking spikes, and leaked admin endpoints.",
            "architecture_and_ai_workflow": "Prototyped UI with v0/Lovable/Cursor, hardened backend APIs & Supabase/FastMCP integrations, verified accessibility via Playwright Accessibility checks, and shipped non-root Docker containers via GitHub Actions + Snyk Code AI.",
            "pitfalls_resolved": "Caught AI-generated client-side-only role checks and enforced server-side RBAC + atomic DB transactions on slot booking.",
            "measurable_outcome": "Zero double-booked interview slots under 500 concurrent requests and WCAG AA compliance."
        },
        "realtime_industry_applications": [
            {"sector": "Product Engineering", "company_pattern": "SaaS & Consumer Web Teams", "live_workflow": "AI-accelerated UI/API delivery gated by Playwright E2E, Snyk SAST, and Docker CI/CD.", "production_kpis": "<120ms API P95, 0 critical Snyk alerts"},
            {"sector": "Developer Platforms", "company_pattern": "Internal Tooling & MCP Integrations", "live_workflow": "FastMCP + Supabase AI connecting internal dashboards to audited tool servers.", "production_kpis": "99.9% uptime, full audit trail"}
        ],
    },
    "swe-qa": {
        "concrete_goals": [
            "Eliminate flaky UI/API tests using deterministic Playwright Trace Viewer, Playwright MCP, and property-based Schemathesis fuzzing.",
            "Benchmark system throughput under load (k6/Locust), scan for OWASP vulnerabilities (ZAP), and measure test suite strength via mutation testing & DeepEval/Ragas."
        ],
        "case_study": {
            "title": "Zero-Flake Release Gate for High-Traffic Payment Checkout",
            "organization_context": "Retail fintech checkout processing 1,200 transactions/minute during flash sales.",
            "problem_statement": "Legacy Selenium tests took 90 minutes with 28% false failures, while API schema drift and LLM chatbot regressions slipped into production.",
            "architecture_and_ai_workflow": "Migrated to Playwright Test + Trace Viewer & Applitools visual checks, added Schemathesis OpenAPI fuzzing + Grafana k6 load scripts + OWASP ZAP baseline scans + Mutmut/Ragas quality gates in GitHub Actions.",
            "pitfalls_resolved": "Uncovered an unhandled 500 crash on negative quantity fuzz payloads via Schemathesis and caught prompt-injection regressions with DeepEval.",
            "measurable_outcome": "CI feedback dropped from 90m to 8m with <0.5% flake rate and 94% mutation kill score."
        },
        "realtime_industry_applications": [
            {"sector": "SDET & Quality Engineering", "company_pattern": "Fintech & E-Commerce Release Gates", "live_workflow": "Parallel Playwright + k6 + ZAP pipelines blocking regressions pre-merge.", "production_kpis": "<10m CI suite, >90% mutation score"},
            {"sector": "AI Quality & LLMOps", "company_pattern": "Enterprise AI QA Teams", "live_workflow": "DeepEval/Ragas regression suites evaluating RAG/agent releases on every prompt change.", "production_kpis": ">=0.88 faithfulness threshold"}
        ],
    },
    "swe-net": {
        "concrete_goals": [
            "Diagnose packet-level latency, DNS, and routing failures using Wireshark/TShark, Scapy, and Containerlab.",
            "Automate idempotent network provisioning with Ansible Lightspeed, Batfish pre-change verification, and Terraform/Kubernetes Zero-Trust policies."
        ],
        "case_study": {
            "title": "Zero-Outage Multi-Site BGP & Firewall Policy Automation",
            "organization_context": "Campus & enterprise hybrid network spanning 40+ switches and Kubernetes ingress clusters.",
            "problem_statement": "Manual CLI edits caused ACL lockouts and intermittent TCP retransmissions across VLANs.",
            "architecture_and_ai_workflow": "Captured faults via TShark/Zeek, modeled topology in Containerlab, validated ACL/BGP intent offline with Batfish + pyATS before deploying via Ansible/Terraform + Checkov + Prometheus/Grafana.",
            "pitfalls_resolved": "Caught an AI-generated Cisco/FRR ACL rule that implicitly denied health-check probes during Batfish simulation before touching production.",
            "measurable_outcome": "100% pre-change config verification and 75% faster MTTR on packet-loss incidents."
        },
        "realtime_industry_applications": [
            {"sector": "Cloud & NetDevOps", "company_pattern": "ISP / Cloud Infrastructure Teams", "live_workflow": "Batfish + Ansible/Terraform GitOps pipelines with Checkov compliance checks.", "production_kpis": "0 unplanned ACL outages"},
            {"sector": "Zero-Trust Security", "company_pattern": "Enterprise SOC & Kubernetes Platform", "live_workflow": "Cilium eBPF policies + Zeek telemetry + Prometheus alerting.", "production_kpis": "<30s anomaly detection"}
        ],
    },
    "swe-iot": {
        "concrete_goals": [
            "Design non-blocking embedded firmware in Wokwi/PlatformIO with hardware watchdog and clean UART/MQTT telemetry.",
            "Quantize and benchmark TinyML models (Edge Impulse / TFLite Micro) and stream live edge metrics into InfluxDB + Grafana."
        ],
        "case_study": {
            "title": "Battery-Powered Industrial Motor Acoustic & Vibration Edge Node",
            "organization_context": "Smart manufacturing shop-floor monitoring 80 induction motors.",
            "problem_statement": "Streaming raw 16kHz audio over WiFi drained batteries in 6 hours and saturated MQTT brokers.",
            "architecture_and_ai_workflow": "Prototyped ESP32 firmware in Wokwi/PlatformIO, trained an INT8 quantized TinyML classifier in Edge Impulse / TFLite Micro (<40KB RAM), and published only compressed anomaly events via Mosquitto MQTT to Node-RED + InfluxDB + Grafana.",
            "pitfalls_resolved": "Eliminated blocking `delay()` loops and float32 memory overflow caught during on-target arena profiling.",
            "measurable_outcome": "14x battery life extension and <15ms on-device anomaly inference."
        },
        "realtime_industry_applications": [
            {"sector": "Embedded & TinyML", "company_pattern": "Smart Wearables & Industrial Edge", "live_workflow": "On-device TFLite Micro / OpenVINO inference transmitting lightweight MQTT alerts.", "production_kpis": "<50KB SRAM footprint, <20ms latency"},
            {"sector": "Connected IIoT", "company_pattern": "Factory & Smart Building Telemetry", "live_workflow": "Mosquitto + Node-RED + InfluxDB/Grafana containerized edge stacks.", "production_kpis": "99.9% telemetry delivery"}
        ],
    },
    "daml": {
        "concrete_goals": [
            "Build modular, tested analytical data pipelines (DuckDB, dbt, Polars, Great Expectations) with zero silent schema drift.",
            "Train, tune, and audit leakage-free predictive/BI models (Optuna, SHAP, Fairlearn) and deploy monitored endpoints/RAG insights (MLflow, Evidently, Ragas)."
        ],
        "case_study": {
            "title": "Leakage-Free Student Retention & Cohort Analytics Platform",
            "organization_context": "Institutional analytics team tracking 12,000+ student outcomes across 6 semesters.",
            "problem_statement": "Initial ML models reported 98% accuracy due to post-exam feature leakage, while fragmented spreadsheets gave conflicting pass-rate numbers.",
            "architecture_and_ai_workflow": "Unified data into DuckDB + dbt Core with Great Expectations contracts, tuned LightGBM via Optuna/PyCaret, audited feature drivers with SHAP & Fairlearn, and tracked drift & RAG Q&A quality via MLflow + Evidently + Ragas.",
            "pitfalls_resolved": "Removed 3 leaky post-outcome columns exposed by SHAP beeswarm plots and fixed subgroup calibration skew detected by Fairlearn.",
            "measurable_outcome": "Single source of truth for academic leadership with verified 0.87 ROC-AUC out-of-time."
        },
        "realtime_industry_applications": [
            {"sector": "Modern BI & Analytics", "company_pattern": "FinTech & SaaS Data Teams", "live_workflow": "DuckDB + Polars + dbt Core powering real-time Streamlit/BI executive marts.", "production_kpis": "100% dbt test pass rate, <3s dashboard query"},
            {"sector": "Production ML & Governance", "company_pattern": "Credit Risk & Healthcare Analytics", "live_workflow": "Optuna + SHAP + Evidently drift monitoring with automated retraining alerts.", "production_kpis": "PSI drift <0.15, audited fairness parity"}
        ],
    },
    "agn": {
        "concrete_goals": [
            "Architect stateful multi-agent graphs (LangGraph/CrewAI/PydanticAI) with bounded retries, memory, and strict structured tool schemas.",
            "Secure production agent systems with FastMCP, NeMo/Llama Guardrails, Langfuse observability, Redis state, and sandboxed HITL execution."
        ],
        "case_study": {
            "title": "Autonomous Procurement & Compliance Review Agent",
            "organization_context": "Enterprise legal/procurement desk reviewing 800 vendor proposals per month.",
            "problem_statement": "Single-prompt LLM scripts entered infinite tool loops, hallucinated contract clauses, and were vulnerable to indirect prompt injection inside PDFs.",
            "architecture_and_ai_workflow": "Orchestrated a LangGraph state machine with PydanticAI tool contracts, Firecrawl/Unstructured ingestion, FastMCP audited tools, NeMo Guardrails input/output filters, Langfuse tracing, and Redis-backed Human-in-the-Loop approval.",
            "pitfalls_resolved": "Bounded graph recursion to `max_steps=4` and isolated untrusted PDF text from system tool privileges.",
            "measurable_outcome": "70% reduction in manual first-pass review time with 0 unauthorized tool executions."
        },
        "realtime_industry_applications": [
            {"sector": "Enterprise Agentic AI", "company_pattern": "Automated Operations & Support", "live_workflow": "LangGraph + FastMCP + Langfuse with deterministic HITL approval gates.", "production_kpis": "<2% escalation error rate, full trace audit"},
            {"sector": "Browser & Document Automation", "company_pattern": "Compliance & Research Workflows", "live_workflow": "Playwright/Browser-Use + Firecrawl feeding guardrailed extraction pipelines.", "production_kpis": "98% structured extraction accuracy"}
        ],
    },
    "eng": {
        "concrete_goals": [
            "Apply scientific Python, CAD/BIM/FEA simulation, and signal processing (SciPy, CadQuery, PyPSA, OpenCV) with verified physical units and tolerances.",
            "Deploy edge-to-cloud IIoT & vision inspection pipelines (YOLOv11, MQTT, InfluxDB, Grafana) catching real physical anomalies."
        ],
        "case_study": {
            "title": "Automated Engineering Inspection & Digital Twin Telemetry",
            "organization_context": "Multidisciplinary civil/electrical/mechanical plant monitoring critical assets.",
            "problem_statement": "Manual periodic inspections missed early structural/bearing/transformer faults, and siloed CAD/SCADA spreadsheets delayed maintenance.",
            "architecture_and_ai_workflow": "Combined parametric CAD/BIM/grid models (FreeCAD/CadQuery/IfcOpenShell/PyPSA) with YOLOv11/SciPy FFT anomaly detection and live Mosquitto MQTT + InfluxDB + Grafana digital twin dashboards.",
            "pitfalls_resolved": "Corrected AI-generated unit conversions (mm vs m, kW vs kVA) and eliminated time-series frame leakage in inspection splits.",
            "measurable_outcome": "42% earlier fault detection and unified real-time asset health visibility."
        },
        "realtime_industry_applications": [
            {"sector": "Smart Grid & Energy", "company_pattern": "Utility & Microgrid Operators", "live_workflow": "PyPSA/Pandapower load forecasting + MQTT/InfluxDB substation telemetry.", "production_kpis": "<3% forecast MAPE, <5s alarm latency"},
            {"sector": "Civil/Mechanical Digital Twins", "company_pattern": "Infrastructure & Manufacturing", "live_workflow": "BIM/CAD automation + YOLOv11/FFT predictive maintenance.", "production_kpis": "35% downtime reduction"}
        ],
    },
    "biz": {
        "concrete_goals": [
            "Conduct citation-verified market, financial, and funnel analytics (Perplexity, Julius/Excel Copilot, GA4/Mixpanel) with transparent unit-economics assumptions.",
            "Audit contracts/DPDP compliance, build investor-grade pitch narratives, and launch live CRM/go-to-market funnels."
        ],
        "case_study": {
            "title": "D2C SaaS Unit-Economics Reset & DPDP-Compliant GTM Launch",
            "organization_context": "Early-stage Indian B2B/D2C startup preparing Seed-round metrics & compliance.",
            "problem_statement": "AI-generated TAM slides cited unverified blogs, CAC/LTV spreadsheets hid cohort churn, and onboarding forms lacked DPDP consent logs.",
            "architecture_and_ai_workflow": "Validated market sizing via Perplexity primary citations, built dynamic sensitivity models in Excel Copilot/Julius, instrumented GA4/Mixpanel funnels, audited privacy terms with Spellbook/DPDP checklists, and launched Zoho CRM pipelines.",
            "pitfalls_resolved": "Replaced hallucinated CAGR statistics with verified primary filings and fixed LTV overstatement caused by ignoring gross margin.",
            "measurable_outcome": "Investor-audited financial model and +28% trial-to-paid conversion clarity."
        },
        "realtime_industry_applications": [
            {"sector": "Strategy & Venture Finance", "company_pattern": "Startup Founders & Analysts", "live_workflow": "Citation-grounded market research + sensitivity-tested unit economics models.", "production_kpis": "100% verifiable source citations"},
            {"sector": "Growth & LegalOps", "company_pattern": "Product Growth & Compliance Teams", "live_workflow": "GA4/Mixpanel A/B experiments + automated contract/DPDP clause review.", "production_kpis": "2x faster contract turnaround"}
        ],
    },
    "med": {
        "concrete_goals": [
            "Direct cohesive brand, UI/UX, video, audio, and 3D WebGL experiences with consistent design tokens, loudness/frame standards, and clean licensing.",
            "Package multi-modal AI assets into shippable interactive web/3D deliverables with documented prompt-to-production provenance."
        ],
        "case_study": {
            "title": "Interactive 3D Product Launch Microsite & Multi-Modal Campaign",
            "organization_context": "Creative studio launching a hardware-software consumer product in 3 weeks.",
            "problem_statement": "Raw generative images, video clips, and 3D meshes had mismatched lighting, clipping audio (-6 LUFS), and unoptimized 80MB GLB payloads.",
            "architecture_and_ai_workflow": "Unified visual direction in Midjourney/Figma/Relume, built responsive UI with v0/Framer, mastered video/audio in DaVinci Resolve + ElevenLabs (-14 LUFS), and optimized Meshy/Blender GLTF assets inside Three.js/Spline.",
            "pitfalls_resolved": "Re-baked bloated AI meshes via Blender decimation and replaced non-commercial font/stock generations with cleared assets.",
            "measurable_outcome": "<2.1s LCP on 3D microsite and cohesive campaign shipped in 14 days."
        },
        "realtime_industry_applications": [
            {"sector": "Digital Product & Brand Studios", "company_pattern": "Design-to-Code Agencies", "live_workflow": "Figma + v0/Framer rapid prototyping with tokenized accessibility.", "production_kpis": "<2.5s LCP, 60fps UI transitions"},
            {"sector": "Spatial Web & Media Production", "company_pattern": "3D Commerce & Creator Studios", "live_workflow": "Blender/Three.js WebGL optimization + mastered AI audio/video pipelines.", "production_kpis": "<5MB compressed GLB payloads"}
        ],
    },
}


def _match_domain_profile(mod_id: str, code: str, track_id: str) -> dict:
    mid = (mod_id or "").lower()
    cd = (code or "").lower()
    if "core-01" in mid or "core-101" in cd:
        return DOMAIN_PROFILES["core-01"]
    if "core-02" in mid or "core-201" in cd:
        return DOMAIN_PROFILES["core-02"]
    if "core-03" in mid or "core-301" in cd:
        return DOMAIN_PROFILES["core-03"]
    if "swe-fs" in mid or "fs-" in cd:
        return DOMAIN_PROFILES["swe-fs"]
    if "swe-qa" in mid or "qa-" in cd:
        return DOMAIN_PROFILES["swe-qa"]
    if "swe-net" in mid or "net-" in cd:
        return DOMAIN_PROFILES["swe-net"]
    if "swe-iot" in mid or "iot-" in cd:
        return DOMAIN_PROFILES["swe-iot"]
    if "da-" in mid or "daml" in cd or track_id == "trk-02":
        return DOMAIN_PROFILES["daml"]
    if "ag-" in mid or "agn" in cd or track_id == "trk-03":
        return DOMAIN_PROFILES["agn"]
    if "eng-" in mid or track_id == "trk-04":
        return DOMAIN_PROFILES["eng"]
    if "biz-" in mid or track_id == "trk-05":
        return DOMAIN_PROFILES["biz"]
    if "med-" in mid or track_id == "trk-06":
        return DOMAIN_PROFILES["med"]
    return DOMAIN_PROFILES["core-01"]


def _build_tool_usage_example(
    tool: dict,
    mod_code: str,
    mod_title: str,
    track_id: str = "trk-01",
    free_parity: Optional[str] = None,
) -> dict:
    return build_tool_playbook(
        tool=tool,
        mod_code=mod_code,
        mod_title=mod_title,
        track_id=track_id,
        free_parity=free_parity,
    )


MODULE_CASE_STUDIES: Dict[str, dict] = {
    "mod-swe-fs-01": {
        "title": "SWE-FS-501: Accessible Campus Placement UI Design System",
        "organization_context": "Frontend team rebuilding student interview slot booking for mobile & keyboard users.",
        "problem_statement": "AI-scaffolded `<div onclick>` cards broke screen-reader & Tab navigation and overflowed at 375px mobile width.",
        "architecture_and_ai_workflow": "Generated component drafts in v0.dev, structured multi-page flows in Relume, and gated every PR with Playwright Accessibility assertions.",
        "pitfalls_resolved": "Replaced non-semantic clickable divs with native `<button>` controls and fixed failing contrast ratios.",
        "measurable_outcome": "100% WCAG AA keyboard pass and <1.8s mobile LCP.",
    },
    "mod-swe-fs-02": {
        "title": "SWE-FS-601: Multi-Tenant RBAC & Audited MCP Tool Server",
        "organization_context": "Backend team exposing recruiter/student slot APIs and AI tool servers.",
        "problem_statement": "Missing Supabase RLS policies allowed cross-tenant row reads and unvalidated MCP tool arguments risked SQL injection.",
        "architecture_and_ai_workflow": "Enforced Supabase Row-Level Security, built typed FastMCP tools verified in MCP Inspector, and reviewed diffs with Claude Code + CodeRabbit.",
        "pitfalls_resolved": "Eliminated client-side-only role checks and blocked malformed SKU/ID inputs inside FastMCP.",
        "measurable_outcome": "0 cross-tenant leaks across 500 concurrent booking tests.",
    },
    "mod-swe-fs-03": {
        "title": "SWE-FS-701: Zero-Downtime Containerized CI/CD & Production Viva",
        "organization_context": "Release engineering shipping the full-stack placement portal.",
        "problem_statement": "Fat 1.1GB root Docker images leaked `.env` secrets and lacked automated CVE/runtime error alerts.",
        "architecture_and_ai_workflow": "Built <180MB non-root multi-stage Docker images, gated merges with GitHub Actions + Snyk, deployed to Railway/Render, and instrumented Sentry.",
        "pitfalls_resolved": "Moved `.env` to `.dockerignore` + host secrets and scrubbed PII from Sentry traces.",
        "measurable_outcome": "99.95% uptime and <4 min automated CI-to-prod pipeline.",
    },
    "mod-swe-qa-01": {
        "title": "SWE-QA-501: Zero-Flake Playwright E2E & Visual Regression Gate",
        "organization_context": "QA team replacing brittle 90-minute Selenium suites.",
        "problem_statement": "Hardcoded `sleep()` waits and CSS nth-child selectors caused 28% false failures and missed mobile layout shifts.",
        "architecture_and_ai_workflow": "Built deterministic `getByRole` specs with Playwright Trace Viewer, Playwright MCP, `toHaveScreenshot()` visual diffs, and bounded Browser-Use flows.",
        "pitfalls_resolved": "Masked live timestamps in visual snapshots and eliminated `waitForTimeout()` calls.",
        "measurable_outcome": "Suite runtime cut from 90m to 6m with <0.5% flake rate.",
    },
    "mod-swe-qa-02": {
        "title": "SWE-QA-601: OpenAPI Fuzzing, k6 Load Spike & OWASP DAST Audit",
        "organization_context": "Performance & security QA stress-testing payment checkout APIs.",
        "problem_statement": "Happy-path Postman tests missed 500 crashes on negative quantities, N+1 DB slowdowns under 50 VUs, and missing CSP headers.",
        "architecture_and_ai_workflow": "Fuzzed `/openapi.json` with Schemathesis, benchmarked p95 latency in k6 & Locust, and ran OWASP ZAP baseline scans.",
        "pitfalls_resolved": "Patched unhandled 500 ValueErrors and added strict CSP/X-Content-Type-Options headers.",
        "measurable_outcome": "0 fuzzed 500s and p95 latency <180ms at 50 concurrent VUs.",
    },
    "mod-swe-qa-03": {
        "title": "SWE-QA-701: Mutation Testing & LLM Hallucination CI Gate",
        "organization_context": "AI QA team certifying test-suite strength and RAG chatbot reliability.",
        "problem_statement": "92% line coverage hid weak assertions (`assert res is not None`) and RAG answers invented refund policies.",
        "architecture_and_ai_workflow": "Killed surviving mutants with Mutmut + Qodo, gated RAG faithfulness >=0.85 in DeepEval/Ragas, and enforced SonarQube + CodeRabbit CI.",
        "pitfalls_resolved": "Replaced tautological AI-generated assertions with exact invariant checks.",
        "measurable_outcome": "91% mutation kill score and >=0.88 RAG faithfulness.",
    },
    "mod-da-501": {
        "title": "DAML-501: Columnar DuckDB + dbt Tested Cohort Warehouse",
        "organization_context": "Institutional analytics team unifying messy CSV attendance and grade exports.",
        "problem_statement": "Raw BI dashboards double-counted duplicate student rows and silently dropped leading zeros on roll numbers.",
        "architecture_and_ai_workflow": "Profiled raw CSVs in DuckDB & Polars, built modular dbt models with `unique`/`not_null` tests, and shipped cached Streamlit + PandasAI views.",
        "pitfalls_resolved": "Explicitly typed IDs as VARCHAR and cross-checked PandasAI's `last_code_executed` against SQL.",
        "measurable_outcome": "Sub-second cohort queries with 100% passing dbt schema tests.",
    },
    "mod-da-601": {
        "title": "DAML-601: Leakage-Free Risk Forecasting & Fairlearn XAI Audit",
        "organization_context": "ML team building early-warning student retention & credit risk models.",
        "problem_statement": "Initial 99% AUC models relied on post-event ID leakage and exhibited 18% false-negative disparity across campus cohorts.",
        "architecture_and_ai_workflow": "Benchmarked models in PyCaret, tuned CV pipelines with Optuna, audited top drivers via SHAP + Fairlearn, and tracked runs in W&B.",
        "pitfalls_resolved": "Removed leaky target-proxy columns and applied ThresholdOptimizer parity mitigation.",
        "measurable_outcome": "0.87 honest out-of-time AUC with <4% subgroup disparity.",
    },
    "mod-da-701": {
        "title": "DAML-701: Grounded Enterprise RAG & Drift-Monitored MLOps",
        "organization_context": "MLOps team deploying campus policy Q&A and production drift alerts.",
        "problem_statement": "Unmonitored RAG endpoints hallucinated scholarship rules and tabular models degraded silently after semester shift.",
        "architecture_and_ai_workflow": "Built Qdrant + LlamaIndex hybrid retrieval, registered models in MLflow, served typed BentoML/FastAPI APIs, and monitored drift via Evidently + Ragas.",
        "pitfalls_resolved": "Caught chunk-boundary table splits and added input-example validation on serving.",
        "measurable_outcome": "0.90 Ragas faithfulness and <15m automated drift detection.",
    },
    "mod-ag-501": {
        "title": "AGN-501: Bounded LangGraph Swarm & Scoped Mem0 Memory",
        "organization_context": "Automation team building a multi-agent procurement & triage assistant.",
        "problem_statement": "Unbounded agent loops burned tokens on failing tool calls and shared memory leaked preferences across users.",
        "architecture_and_ai_workflow": "Built cyclic LangGraph StateGraphs (`max_iterations=3`), structured PydanticAI outputs, CrewAI/AutoGen role verification, and `user_id`-scoped Mem0.",
        "pitfalls_resolved": "Added deterministic human-escalation edges and strict per-user memory isolation.",
        "measurable_outcome": "0 infinite loops and 100% cross-user memory isolation.",
    },
    "mod-ag-601": {
        "title": "AGN-601: Guardrailed Web Extraction & Traced MCP Pipeline",
        "organization_context": "AgentOps team automating vendor catalog & compliance ingestion.",
        "problem_statement": "Scraped web pages embedded hidden prompt injections and silent tool errors went undiagnosed.",
        "architecture_and_ai_workflow": "Automated bounded Browser-Use & Firecrawl Markdown extraction, exposed FastMCP tools, traced spans in Langfuse/Phoenix, and blocked jailbreaks via NeMo Guardrails.",
        "pitfalls_resolved": "Sanitized untrusted Markdown before LLM context and enforced `max_steps`.",
        "measurable_outcome": "100% injection block rate on test suite and full span observability.",
    },
    "mod-ag-701": {
        "title": "AGN-701: Sandboxed HITL Agent Microservice & Rate-Limited Gateway",
        "organization_context": "Platform team shipping an enterprise agent with approval gates.",
        "problem_statement": "Unsafe code-execution tools risked host compromise and burst traffic exhausted LLM quotas.",
        "architecture_and_ai_workflow": "Wired LangGraph HITL checkpoints over FastAPI WebSockets, added Redis TTL rate limiting, sandboxed execution in Docker/gVisor, and traced in Phoenix/LangSmith.",
        "pitfalls_resolved": "Blocked outbound network inside sandbox containers and enforced 429 burst limits.",
        "measurable_outcome": "Zero sandbox escapes and sub-200ms WebSocket HITL resume.",
    },
    "mod-eng-01": {
        "title": "ENG-101: Lab Rig Signal Cleaner & Pint SI Dimensional Shield",
        "organization_context": "Multidisciplinary engineering test lab cleaning noisy benchtop CSV telemetry.",
        "problem_statement": "Mixing mm vs m and C vs K silently broke strain calculations and FFT vibration checks.",
        "architecture_and_ai_workflow": "Normalized all sensor series with Python `Pint` SI units, ran SciPy FFT + TSFresh statistical features in Google Colab, and verified bounds with Pytest.",
        "pitfalls_resolved": "Caught unit-mismatch scaling explosions and removed gravity DC spikes before FFT peak detection.",
        "measurable_outcome": "100% SI-unit-verified sensor reports with automated pytest CI checks.",
    },
    "mod-eng-02": {
        "title": "ENG-201: Parametric Bracket & Electronics Enclosure CAD Pipeline",
        "organization_context": "Hardware prototyping team converting dimensions into printable STL/STEP parts.",
        "problem_statement": "Fixed-coordinate CAD drawings needed painful manual redraws whenever PCB mounting holes changed and failed 3D-print manifold checks.",
        "architecture_and_ai_workflow": "Built parametric models in Onshape, OpenSCAD & CadQuery (Colab), verified watertight manifold meshes with Trimesh, and inspected clearances in browser 3D viewer.",
        "pitfalls_resolved": "Fixed wall-thickness violations (<1.5mm) and non-manifold boundary edges before slicer export.",
        "measurable_outcome": "Zero-error parametric `.stl`/`.step` geometry regenerating in <3 seconds.",
    },
    "mod-eng-03": {
        "title": "ENG-301: ESP32 Smart Sensor Stream & Anomaly Threshold Monitor",
        "organization_context": "Campus lab building unattended compressor health monitoring on low-cost hardware.",
        "problem_statement": "Raw microcontroller streams flooded MQTT brokers on noise spikes without flagging gradual drift.",
        "architecture_and_ai_workflow": "Simulated dual-sensor firmware in Wokwi ESP32, published telemetry via HiveMQ MQTTX, scored outliers with PyOD & Scikit-Learn, and built a Streamlit live console.",
        "pitfalls_resolved": "Removed future-window leakage in anomaly scaling and added reconnect cooldown timers.",
        "measurable_outcome": "Real-time anomaly alerts with <2% false positive alarm rate.",
    },
    "mod-eng-civ-01": {
        "title": "ENG-CIV-501: OpenBIM Quantity Take-Off & IS-456 Compliance Audit",
        "organization_context": "Structural BIM team automating concrete BOQ and code checks.",
        "problem_statement": "Manual CAD take-offs mixed mm/m units and missed undersized structural columns.",
        "architecture_and_ai_workflow": "Parsed `.ifc` building models in IfcOpenShell + OpenBIM viewers, cross-checked IS-456 rules in Colab, and computed clean m3 quantities.",
        "pitfalls_resolved": "Normalized `IfcUnitAssignment` before summing volumes.",
        "measurable_outcome": "100% reproducible m3 BOQ in <5 seconds.",
    },
    "mod-eng-civ-02": {
        "title": "ENG-CIV-601: Structural Concrete Crack CV & Campus Drainage GIS",
        "organization_context": "Civil inspection team triaging façade crack photos and campus monsoon runoff.",
        "problem_statement": "Manual crack logging missed hairline shear growth and flat spreadsheets hid low-lying flood pockets.",
        "architecture_and_ai_workflow": "Annotated crack images in CVAT/Roboflow concepts, measured pixel-to-mm width in OpenCV + YOLOv11 (Colab), and mapped drainage slopes via Shapely/Rasterio.",
        "pitfalls_resolved": "Excluded image-aug duplicates from validation splits and calibrated reference scale markers.",
        "measurable_outcome": "Automated mm-scaled crack severity triage and stormwater elevation heatmaps.",
    },
    "mod-eng-civ-03": {
        "title": "ENG-CIV-701: Construction CPM Schedule Risk & Low-CO2 Mix Optimization",
        "organization_context": "Site project controls team preventing cascading steel/concrete procurement delays.",
        "problem_statement": "Static Gantt charts hid near-critical path floats and rigid concrete recipes wasted cement cost & CO2.",
        "architecture_and_ai_workflow": "Computed NetworkX Critical Path float, simulated schedule variance with SciPy/OR-Tools, tuned compressive-strength vs CO2 mix models with Optuna + SHAP, and deployed Streamlit.",
        "pitfalls_resolved": "Flagged zero-float parallel bottlenecks and bounded water-cement ratio constraints.",
        "measurable_outcome": "Quantified P90 completion buffers and 14% embodied-CO2 concrete savings.",
    },
    "mod-eng-ee-01": {
        "title": "ENG-EE-501: EV Charging Feeder Voltage Sag & Harmonic THD Audit",
        "organization_context": "Distribution utility modeling peak EV fast-charger impact on IEEE 9-bus feeders.",
        "problem_statement": "Unchecked EV clusters dropped bus voltage below 0.92 p.u. and inverter harmonics exceeded IEEE-519 THD limits.",
        "architecture_and_ai_workflow": "Solved AC power flow in Pandapower/PyPSA, computed 50Hz FFT harmonics in SciPy, and built chronological load forecasts.",
        "pitfalls_resolved": "Replaced linear DC approximations with full AC Newton-Raphson power flow.",
        "measurable_outcome": "All buses restored to 0.95–1.05 p.u. via optimal PV/capacitor placement.",
    },
    "mod-eng-ee-02": {
        "title": "ENG-EE-601: EV Battery BMS (SoC/SoH) & 3-Phase Motor Fault AI",
        "organization_context": "EV powertrain R&D lab tracking cell degradation and stator current faults.",
        "problem_statement": "Simple open-circuit voltage lookups drifted >10% during dynamic drive cycles and hid rotor bar sidebands.",
        "architecture_and_ai_workflow": "Simulated drive-cycle Li-ion cells with PyBamm/RC models, extracted MCSA current spectra in SciPy, and classified faults using Scikit-Learn + SHAP + Edge Impulse.",
        "pitfalls_resolved": "Grouped train/test splits strictly by battery drive cycle ID to prevent memorization.",
        "measurable_outcome": "<2.5% SoC MAE across dynamic load steps and early motor fault classification.",
    },
    "mod-eng-ee-03": {
        "title": "ENG-EE-701: Substation Telemetry Gateway (MQTT/OPC-UA) & Trip Dashboard",
        "organization_context": "Smart-grid team building resilient SCADA telemetry over intermittent links.",
        "problem_statement": "Polling failures dropped breaker trip timestamps and raw telemetry crossed alarm fatigue thresholds.",
        "architecture_and_ai_workflow": "Simulated feeder sensors in Wokwi, published QoS-1 MQTT & python-opcua frames via HiveMQ/MQTTX, buffered SQLite/Influx logs, and alerted via Streamlit/Grafana rules.",
        "pitfalls_resolved": "Added deadband hysteresis & Last-Will offline detection to eliminate alarm storms.",
        "measurable_outcome": "Zero lost trip events across simulated link drops and <3s dashboard alerts.",
    },
    "mod-eng-mech-01": {
        "title": "ENG-MECH-501: Parametric CadQuery Bracket & CalculiX FEA Lightweighting",
        "organization_context": "Mechanical design team reducing drone/EV bracket mass by 25%.",
        "problem_statement": "Over-engineered solid brackets wasted mass while naive cutouts caused >Yield stress concentrations.",
        "architecture_and_ai_workflow": "Generated parametric `.step` geometry in Onshape/CadQuery, checked Von Mises stress & Safety Factor via CalculiX/SimScale principles, and verified mass savings in Trimesh.",
        "pitfalls_resolved": "Fixed N-vs-kN unit errors and added generous stress-relief fillet radii.",
        "measurable_outcome": "26% mass reduction while maintaining Safety Factor >= 2.1.",
    },
    "mod-eng-mech-02": {
        "title": "ENG-MECH-601: CNC Bearing RUL Prediction & Shop-Floor Vision QA",
        "organization_context": "Precision manufacturing cell predicting spindle bearing wear and inspecting surface burrs.",
        "problem_statement": "RMS thresholds triggered too late after bearing spalling started, and manual camera checks missed lighting shifts.",
        "architecture_and_ai_workflow": "Extracted envelope/kurtosis & FFT features in SciPy, scored novelty via PyOD, forecasted Remaining Useful Life with XGBoost + SHAP, and inspected parts via OpenCV/YOLO.",
        "pitfalls_resolved": "Eliminated random split look-ahead leakage by splitting strictly by bearing ID.",
        "measurable_outcome": "Predicted degradation onset >40 cycles earlier with explainable SHAP drivers.",
    },
    "mod-eng-mech-03": {
        "title": "ENG-MECH-701: Smart Factory OEE Digital Twin & 2-Link Robotics Kinematics",
        "organization_context": "Automation lab integrating CNC OEE analytics with a simulated pick-and-place workcell.",
        "problem_statement": "Machine downtime logs hid micro-stops lowering OEE below 60%, and naive inverse-kinematics targets hit joint limits.",
        "architecture_and_ai_workflow": "Computed Availability×Performance×Quality OEE KPIs in Pandas, simulated 2-link arm reachability in PyBullet (Colab), streamed MQTT machine states, and surfaced live KPIs in Streamlit.",
        "pitfalls_resolved": "Validated workspace radius bounds (`r_min <= r <= r_max`) before issuing joint angles.",
        "measurable_outcome": "Unified OEE bottleneck visibility and 100% collision/singularity-safe kinematics.",
    },
    "mod-biz-01": {
        "title": "BIZ-101: Citation-Verified Market Sizing & Mom-Test Discovery",
        "organization_context": "Founder team validating Tier-2 Cold-Chain SaaS demand.",
        "problem_statement": "Initial pitch relied on hallucinated blog TAM numbers and biased 'Would you buy?' surveys.",
        "architecture_and_ai_workflow": "Grounded bottom-up TAM/SAM/SOM in Perplexity primary citations, drafted Lean Canvas & PRDs in Notion AI, and ran Tally/Typeform discovery.",
        "pitfalls_resolved": "Removed 3 unverified market stats and rewrote leading survey questions.",
        "measurable_outcome": "100% source-linked TAM and 15+ unbiased customer interviews.",
    },
    "mod-biz-02": {
        "title": "BIZ-201: Cohort-Audited SaaS 3-Statement & Runway Model",
        "organization_context": "Finance ops preparing Seed-stage CAC, LTV & burn sensitivity.",
        "problem_statement": "Broken Excel averages hid churn spikes and overstated LTV by ignoring COGS/gross margin.",
        "architecture_and_ai_workflow": "Built dynamic driver formulas in Google Sheets/Excel & Julius AI, stress-tested Best/Base/Worst scenarios in Rows.com, and verified break-even in Colab.",
        "pitfalls_resolved": "Added `#DIV/0!` churn guards and gross-margin-adjusted payback math.",
        "measurable_outcome": "Audit-ready 12-month cash runway & sensitivity matrix.",
    },
    "mod-biz-03": {
        "title": "BIZ-301: Funnel Drop-Off & Statistically Validated Pricing Experiment",
        "organization_context": "Growth team diagnosing 68% mobile checkout abandonment.",
        "problem_statement": "Vanity pageview metrics hid checkout friction and teams shipped pricing changes after 2 days of noisy data.",
        "architecture_and_ai_workflow": "Audited GA4 Demo & Mixpanel activation funnels, designed PostHog feature-flag rollouts, and validated significance in Statsig (`p < 0.05`).",
        "pitfalls_resolved": "Prevented premature peeking and added DPDP-compliant Hotjar PII masking.",
        "measurable_outcome": "+22% verified trial-to-paid conversion lift.",
    },
    "mod-biz-04": {
        "title": "BIZ-401: Citation-Grounded SLA Redlining & DPDP 2023 Audit",
        "organization_context": "Startup ops reviewing a third-party SaaS vendor agreement before launch.",
        "problem_statement": "Vendor SLA silently claimed rights to train public AI on student PII and capped liability at Rs. 100.",
        "architecture_and_ai_workflow": "Cross-examined clauses with exact inline citations in Google NotebookLM against MeitY DPDP Act 2023 checklists.",
        "pitfalls_resolved": "Caught all 3 planted poison clauses and drafted DPDP-compliant consent & erasure notices.",
        "measurable_outcome": "100% clause traceability and DPDP-ready signup flow.",
    },
    "mod-biz-05": {
        "title": "BIZ-501: Evidence-Backed Investor Pitch & Hard Q&A Defense",
        "organization_context": "Founders preparing for Demo Day & incubator jury.",
        "problem_statement": "Text-heavy AI slides repeated generic buzzwords without connecting BIZ-101/201 unit economics.",
        "architecture_and_ai_workflow": "Synthesized clean 10-slide narrative in Gamma/Pitch/Slidev, embedded verified charts, and drilled investor Q&A objections.",
        "pitfalls_resolved": "Replaced generic titles with quantified takeaway headlines and <30 words/slide.",
        "measurable_outcome": "Concise 10-slide deck passing mock investor Q&A rubric.",
    },
    "mod-biz-06": {
        "title": "BIZ-601: Live GTM Pipeline & DPIIT Incubation Launch Packet",
        "organization_context": "Venture team operationalizing first-100-customer outreach and incubator application.",
        "problem_statement": "Leads sat untracked in spreadsheets with no stage hygiene or DPIIT eligibility proof.",
        "architecture_and_ai_workflow": "Configured 5-stage Zoho Free CRM pipeline with automated follow-ups and compiled Startup India DPIIT readiness packet.",
        "pitfalls_resolved": "Enforced quantified INR deal values and next-action dates on every active lead.",
        "measurable_outcome": "Live CRM pipeline + complete institutional incubation dossier.",
    },
    "mod-med-01": {
        "title": "MED-101: Tokenized Brand Identity & WCAG AA Design System",
        "organization_context": "Brand team launching a cohesive visual identity for a campus tech product.",
        "problem_statement": "Raw AI raster images couldn't scale as SVGs and muted slate text failed 4.5:1 WCAG contrast.",
        "architecture_and_ai_workflow": "Explored directions in Ideogram Free / Firefly, rebuilt clean vectors & W3C tokens in Figma, and shipped Canva campaign assets.",
        "pitfalls_resolved": "Converted raster concepts into clean vector marks and fixed failing contrast pairs.",
        "measurable_outcome": "100% WCAG AA tokenized Figma library & vector brand kit.",
    },
    "mod-med-02": {
        "title": "MED-201: Responsive Multi-Device UI Prototype & Interactive Flow",
        "organization_context": "Product design team turning brand tokens into a live launch microsite.",
        "problem_statement": "Static desktop mockups broke with horizontal overflow at 375px mobile width.",
        "architecture_and_ai_workflow": "Generated components in v0/Bolt.new, structured flows in Relume, and published responsive breakpoints in Framer & Figma.",
        "pitfalls_resolved": "Replaced fixed pixel containers with fluid CSS Grid/Flexbox and semantic buttons.",
        "measurable_outcome": "Live responsive prototype passing 375px/768px/1280px checks.",
    },
    "mod-med-03": {
        "title": "MED-301: Artifact-Free AI Video Storyboard & Color-Graded Reel",
        "organization_context": "Motion team producing a 20-second product launch teaser.",
        "problem_statement": "Raw generative video clips suffered frame-morphing tails and mismatched lighting across cuts.",
        "architecture_and_ai_workflow": "Directed locked camera shots in Runway/Luma Free, trimmed artifacts & color-matched in DaVinci Resolve, and proofread captions in CapCut.",
        "pitfalls_resolved": "Cut garbled tail frames and unified LUT/white-balance across all 3 shots.",
        "measurable_outcome": "Seamless 1080p launch reel with 0 visible AI morphs.",
    },
    "mod-med-04": {
        "title": "MED-401: Multilingual Voiceover & Broadcast -14 LUFS Audio Mix",
        "organization_context": "Audio team localizing launch narration in English & Hindi/Marathi.",
        "problem_statement": "TTS mispronounced technical acronyms and background music drowned speech at -6 LUFS clipping.",
        "architecture_and_ai_workflow": "Synthesized phonetic-tuned narration in ElevenLabs, generated instrumental bed in Suno, cleaned speech in Adobe Podcast (65% strength), and mastered in Audacity.",
        "pitfalls_resolved": "Ducked music -18 dB under speech and normalized master bus to -14 LUFS.",
        "measurable_outcome": "Broadcast-clean multilingual mix with 0 dB clipping.",
    },
    "mod-med-05": {
        "title": "MED-501: Decimated <5MB 3D Hero Asset & 60fps Three.js WebGL Scene",
        "organization_context": "Spatial web team embedding interactive 3D product views on the microsite.",
        "problem_statement": "Raw AI-generated `.glb` meshes exceeded 45MB / 200k tris and stalled mobile browsers.",
        "architecture_and_ai_workflow": "Generated base mesh in Meshy/Tripo3D, decimated & cleaned UVs in Blender (<5MB), staged in Spline, and rendered in Three.js.",
        "pitfalls_resolved": "Reduced polygon count by 80% and capped WebGL devicePixelRatio at 2.",
        "measurable_outcome": "<3MB `.glb` asset rendering at smooth 60fps.",
    },
    "mod-med-06": {
        "title": "MED-601: End-to-End Campaign Launch & Public Behance Case Study",
        "organization_context": "Creative director packaging all 5 modalities into a recruiter-ready portfolio.",
        "problem_statement": "Isolated pretty images lacked technical QA proof (WCAG, -14 LUFS, <5MB GLB) and process narrative.",
        "architecture_and_ai_workflow": "Unified collateral in Canva Free / Adobe Express, documented prompt-to-QA metrics, and published full case study on Behance.",
        "pitfalls_resolved": "Added before/after optimization metrics and verified public Incognito access.",
        "measurable_outcome": "Published end-to-end portfolio case study ready for jury defense.",
    },
}


# Per-module free/freemium tool replacements & deduplication (ensures every student can access tools without paid enterprise keys)
MODULE_TOOL_REWRITES: Dict[str, Dict[str, dict]] = {
    "mod-swe-qa-01": {
        "applitools eyes": {"name": "Playwright Visual (toHaveScreenshot)", "url": "https://playwright.dev/docs/test-snapshots", "purpose": "100% free built-in pixel/layout visual regression assertions in Playwright", "tier": "Free / OSS"},
    },
    "mod-swe-fs-01": {
        "cursor ide": {"name": "Tailwind & shadcn/ui Assembly", "url": "https://ui.shadcn.com/docs", "purpose": "Compose accessible React/Next.js components from v0/Relume with strict TypeScript props", "tier": "Free / OSS"},
    },
    "mod-eng-civ-01": {
        "autodesk revit / civil 3d": {"name": "OpenBIM + IfcOpenShell Colab", "url": "https://ifcopenshell.org/", "purpose": "Free open-source IFC inspection and automated quantity BOQ in Chrome without heavy desktop Revit installs", "tier": "Free / OSS"},
    },
    "mod-eng-mech-01": {
        "ntopology / ansys discovery": {"name": "FreeCAD FEM + CalculiX", "url": "https://wiki.freecad.org/FEM_Workbench", "purpose": "100% open-source parametric lightweighting & Von Mises FEA validation", "tier": "Free / OSS"},
        "autodesk fusion 360": {"name": "Onshape Free Browser CAD", "url": "https://www.onshape.com/en/education/", "purpose": "Cloud-native parametric CAD running in Chrome on any 4GB laptop", "tier": "Free Education"},
    },
    "mod-eng-mech-03": {
        "ros 2 / nvidia isaac sim": {"name": "PyBullet + MQTT Digital Twin (Colab)", "url": "https://pybullet.org/", "purpose": "Zero-GPU Colab 2-link arm kinematics and MQTT OEE telemetry simulation", "tier": "Free / OSS"},
    },
    "mod-biz-01": {
        "gamma.app": {"name": "Typeform / Tally AI", "url": "https://tally.so/", "purpose": "Conversational customer discovery surveys with conditional logic & DPDP notice", "tier": "Free Tier"},
        "crunchbase": {"name": "Startup India & Primary Filings", "url": "https://www.startupindia.gov.in/", "purpose": "Verify competitor & market benchmarks using free public registries and filings", "tier": "100% Free"},
    },
    "mod-biz-03": {
        "chatgpt / claude": {"name": "PostHog Free", "url": "https://posthog.com/docs", "purpose": "Retention cohorts, activation funnels, and safe feature-flag rollouts", "tier": "Generous Free Tier"},
    },
    "mod-biz-04": {
        "harvey ai": {"name": "Google NotebookLM + DPDP Rubric", "url": "https://notebooklm.google.com/", "purpose": "100% free citation-grounded contract & vendor SLA clause extraction", "tier": "100% Free"},
        "spellbook": {"name": "Microsoft Presidio PII Redactor", "url": "https://microsoft.github.io/presidio/", "purpose": "Anonymize personal names, emails, and phones inside contracts in Colab before AI review", "tier": "Free / OSS"},
        "luminance": {"name": "Indian Kanoon & DPDP Audit Checklist", "url": "https://indiankanoon.org/", "purpose": "Cross-check SLA indemnity, jurisdiction, and IT Act terms against public Indian precedents", "tier": "100% Free"},
        "chatgpt / claude": {"name": "NotebookLM Clause Redliner", "url": "https://notebooklm.google.com/", "purpose": "Quote-verified SLA redlining against Indian Contract & DPDP rules", "tier": "100% Free"},
    },
    "mod-biz-05": {
        "chatgpt / claude": {"name": "Slidev / Google Slides + Gemini", "url": "https://sli.dev/", "purpose": "Developer/founder Markdown-to-slides & investor Q&A defense prep", "tier": "Free / OSS"},
    },
    "mod-med-01": {
        "midjourney": {"name": "Ideogram Free / FLUX.1", "url": "https://ideogram.ai/", "purpose": "Free-tier generative brand visuals with legible typography (Midjourney noted as commercial option)", "tier": "Free Tier"},
    },
    "mod-med-06": {
        "canva pro ai": {"name": "Canva Free + Photoroom", "url": "https://www.canva.com/", "purpose": "Free-tier campaign collateral & studio product cutouts without paid Pro lock-in", "tier": "Freemium"},
        "midjourney": {"name": "Ideogram Free / FLUX.1", "url": "https://ideogram.ai/", "purpose": "Free-tier hero campaign artwork with verified palette & brand consistency", "tier": "Free Tier"},
    },
}


def get_enriched_tools_for_module(mod_id: str, base_tools: List[dict]) -> List[dict]:
    """Merges supplemental real tools into base_tools and applies free/freemium parity & deduplication."""
    rewrites = MODULE_TOOL_REWRITES.get(mod_id, {})
    merged: List[dict] = []
    existing_names = set()
    for raw_t in (base_tools or []) + SUPPLEMENTAL_MODULE_TOOLS.get(mod_id, []):
        tc = dict(raw_t)
        raw_name = sanitize_legacy_tool_name(tc.get("name", ""))
        rw = rewrites.get(raw_name.strip().lower())
        if rw:
            tc["name"] = rw["name"]
            tc["url"] = rw["url"]
            tc["purpose"] = rw["purpose"]
            tc["tier"] = rw["tier"]
        else:
            tc["name"] = raw_name
            tc["url"] = resolve_tool_url(tc["name"], tc.get("url"))
        key = tc["name"].strip().lower()
        if key and key not in existing_names:
            merged.append(tc)
            existing_names.add(key)
    return merged


def enrich_module_roadmap(
    mod_id: str,
    code: str,
    title: str,
    track_id: str,
    ai_tools: List[dict],
    resource_links: Optional[List[dict]] = None,
    curated_courses: Optional[List[dict]] = None,
    base_roadmap: Optional[dict] = None,
    target_semester: Optional[int] = None,
) -> dict:
    """Returns a complete, backward-compatible roadmap enriched with goals, checkpoints,
    curated multi-format resources, case study, per-tool usage examples, and industry apps."""
    rm = dict(base_roadmap or {})
    if target_semester is not None:
        rm["target_semester"] = target_semester
    profile = _match_domain_profile(mod_id, code, track_id)
    tools = get_enriched_tools_for_module(mod_id, ai_tools or [])

    if not rm.get("concrete_goals"):
        rm["concrete_goals"] = list(profile["concrete_goals"])

    if not rm.get("checkpoints"):
        tool_names_preview = ", ".join(t.get("name", "Tool") for t in tools[:3])
        rm["checkpoints"] = [
            {
                "id": "cp_1",
                "title": f"Environment & Concept Baseline ({code})",
                "verification_criteria": "Set up workspace, inspect starter code/dataset, and pass baseline lint or schema check.",
                "artifact_expected": "Initialized repo/workspace with baseline run log",
                "estimated_minutes": 45,
            },
            {
                "id": "cp_2",
                "title": f"Toolstack Guided Drills ({tool_names_preview})",
                "verification_criteria": f"Execute worked usage examples for all {len(tools)} module tools and log prompt/config recipes.",
                "artifact_expected": "Reproducible prompt/CLI logs across tools",
                "estimated_minutes": 120,
            },
            {
                "id": "cp_3",
                "title": "Hallucination & Edge-Case Catch",
                "verification_criteria": "Identify and patch at least 1 subtle AI defect, security issue, or boundary failure per tool.",
                "artifact_expected": "Diff/test proof showing before-and-after verification",
                "estimated_minutes": 90,
            },
            {
                "id": "cp_4",
                "title": "Case Study Architecture & Benchmark Validation",
                "verification_criteria": "Replicate the module case-study architecture pattern and record measurable KPIs/metrics.",
                "artifact_expected": "Live repo/PR/notebook deliverable + terminal metric snippet",
                "estimated_minutes": 120,
            },
            {
                "id": "cp_5",
                "title": f"All-Tools Proof Submission ({len(tools)}/{len(tools)} Tools) & Exam Prep",
                "verification_criteria": f"Submit verified Proof-of-Work for all {len(tools)} tools in {code} and review viva/case-study questions.",
                "artifact_expected": "All module tools verified -> Competency Exam unlocked",
                "estimated_minutes": 45,
            },
        ]

    if not rm.get("learning_resources"):
        docs_and_articles = [
            {"title": r.get("title", "Reference"), "url": r.get("url", ""), "source": r.get("source", "Docs"), "format": "Article / Docs"}
            for r in (resource_links or [])
            if r.get("url")
        ]
        courses_and_labs = [
            {"title": c.get("title", "Course"), "url": c.get("url", ""), "source": c.get("platform", "Course"), "format": c.get("type", "Guided Lab")}
            for c in (curated_courses or [])
            if c.get("url")
        ]
        tool_docs = [
            {"title": f"{t.get('name')} Official Documentation", "url": t.get("url", ""), "source": t.get("tier", "Tool Docs"), "format": "Tool Reference"}
            for t in tools
            if t.get("url")
        ]
        rm["learning_resources"] = {
            "official_docs_and_articles": docs_and_articles,
            "guided_courses_and_labs": courses_and_labs,
            "tool_references": tool_docs,
        }

    if mod_id in MODULE_CASE_STUDIES:
        rm["case_study"] = dict(MODULE_CASE_STUDIES[mod_id])
    elif not rm.get("case_study"):
        cs = dict(profile["case_study"])
        cs["title"] = f"{code}: {cs['title']}"
        rm["case_study"] = cs

    # Always synchronize tool_usage_examples with the module's current tool list (1-to-1)
    rm["tool_usage_examples"] = [_build_tool_usage_example(t, code, title, track_id=track_id) for t in tools]

    if not rm.get("learning_resources", {}).get("official_docs_and_articles") and not rm.get("learning_resources", {}).get("guided_courses_and_labs"):
        fallback_res = DOMAIN_LESSON_RESOURCES.get(mod_id) or DOMAIN_LESSON_RESOURCES.get(track_id, DOMAIN_LESSON_RESOURCES["trk-01"])
        rm["learning_resources"] = {
            "official_docs_and_articles": [
                {"title": r["title"], "url": r["url"], "source": r["source"], "format": r["type"]}
                for r in fallback_res
            ],
            "guided_courses_and_labs": [],
            "tool_references": [
                {"title": f"{t.get('name')} Official Documentation", "url": resolve_tool_url(t.get("name", ""), t.get("url")), "source": t.get("tier", "Tool Docs"), "format": "Tool Reference"}
                for t in tools
            ],
        }

    if not rm.get("realtime_industry_applications"):
        rm["realtime_industry_applications"] = list(profile["realtime_industry_applications"])

    # Apply v4.3 N+2 Micro-Course Architecture (Part A Mobile + Part B Lab + Lesson N+2) across all modules
    rm = build_v43_n_plus_2_roadmap(
        mod_id=mod_id,
        code=code,
        title=title,
        track_id=track_id,
        target_semester=int(rm.get("target_semester", 2) or 2),
        tools=tools,
        tool_examples=rm.get("tool_usage_examples", []),
        base_roadmap=rm,
        case_study=rm.get("case_study", {}),
    )

    # Preserve Track 1 curated video/resource enrichments inside lessons 1..4 where available
    if track_id == "trk-01" or (mod_id or "").startswith("mod-core-") or (mod_id or "").startswith("mod-swe-"):
        gc_t1 = build_track1_guided_course(
            mod_id=mod_id,
            code=code,
            title=title,
            tools=tools,
            tool_examples=rm.get("tool_usage_examples", []),
            checkpoints=rm.get("checkpoints", []),
            phases=rm.get("phases", {}),
            case_study=rm.get("case_study", {}),
        )
        if gc_t1 and rm.get("guided_course", {}).get("lessons"):
            # Merge curated Track 1 videos into Part A/B lessons cleanly
            t1_videos = []
            for l in gc_t1.get("lessons", []):
                t1_videos.extend(l.get("videos_and_resources", []))
            if t1_videos:
                for idx, lesson in enumerate(rm["guided_course"]["lessons"]):
                    if not lesson.get("videos_and_resources"):
                        lesson["videos_and_resources"] = t1_videos[idx % len(t1_videos): (idx % len(t1_videos)) + 2]

    return rm


def get_expanded_module_questions(
    mod_id: str,
    code: str,
    title: str,
    track_id: str,
    ai_tools: List[dict],
    base_questions: List[dict],
    roadmap: Optional[dict] = None,
) -> List[dict]:
    """Expands a module's 6 base questions into a comprehensive 18-question pool covering:
    - concept_mastery (base + expanded)
    - tool_application (specific to each tool in mod.ai_tools)
    - debugging_scenario (AI hallucination & edge-case catch)
    - case_study_architecture (module case study & production trade-offs)
    """
    questions: List[dict] = []
    seen_ids = set()

    for idx, q in enumerate(base_questions or [], start=1):
        qid = q.get("id") or f"{mod_id}-base-{idx}"
        q_copy = dict(q)
        q_copy["id"] = qid
        q_copy.setdefault("difficulty", "applied")
        q_copy.setdefault("tool_focus", "Applied Lab")
        q_copy.setdefault("concept_hint", f"Review {code} core principles.")
        if "question_type" not in q_copy:
            low_q = q_copy.get("question", "").lower()
            if any(k in low_q for k in ("bug", "fail", "error", "leak", "hallucinat", "wrong", "crash", "flaky")):
                q_copy["question_type"] = "debugging_scenario"
            elif q_copy.get("tool_focus") and q_copy.get("tool_focus") != "Applied Lab":
                q_copy["question_type"] = "tool_application"
            else:
                q_copy["question_type"] = "concept_mastery"
        questions.append(q_copy)
        seen_ids.add(qid)

    tools = get_enriched_tools_for_module(mod_id, ai_tools or [])
    rm = roadmap or enrich_module_roadmap(mod_id, code, title, track_id, tools)
    case_study = rm.get("case_study", {})
    examples = rm.get("tool_usage_examples", [])

    # 1. Add Tool Application questions (1 per tool up to 7)
    for t_idx, tool in enumerate(tools[:7], start=1):
        t_name = tool.get("name", f"Tool {t_idx}")
        t_purpose = tool.get("purpose", "engineering workflow")
        ex = next((e for e in examples if e.get("tool_name") == t_name), {})
        pitfall = ex.get("pitfall_to_avoid") or f"Accepting default {t_name} output without manual edge-case verification."
        qid = f"{mod_id}-tool-{t_idx}"
        if qid in seen_ids:
            continue
        seen_ids.add(qid)
        correct = f"Use {t_name} specifically for {t_purpose}, validate outputs against deterministic checks, and guard against: {pitfall}"
        questions.append({
            "id": qid,
            "difficulty": "applied" if t_idx <= 3 else "intermediate",
            "question_type": "tool_application",
            "tool_focus": t_name,
            "question": f"[{code}] When applying {t_name} in {title}, which engineering workflow prevents silent production defects?",
            "options": [
                correct,
                f"Run {t_name} once with default settings and ship the raw output directly to production without verification tests.",
                f"Disable validation rules and hardcode sample outputs whenever {t_name} flags a schema or boundary warning.",
                f"Skip {t_name} completely and rely on manual visual guesswork without reproducible logs."
            ],
            "correct_answer": correct,
            "concept_hint": f"Review the Worked Tool Usage Example for {t_name} in the {code} roadmap.",
            "explanation": f"{t_name} adds reliable value only when paired with deterministic verification and explicit mitigation of '{pitfall}'."
        })

    # 2. Add Case Study & Real-Time Architecture questions (3 questions)
    cs_title = case_study.get("title", f"{code} Production Case Study")
    cs_problem = case_study.get("problem_statement", "Reliability and accuracy regressions under production load.")
    cs_pitfalls = case_study.get("pitfalls_resolved", "Validated boundary invariants and eliminated silent failure paths.")
    cs_outcome = case_study.get("measurable_outcome", "Verified reliability and measurable KPI improvement.")

    cs_specs = [
        (
            f"{mod_id}-cs-1",
            "intermediate",
            f"[{code} Case Study] In '{cs_title}', what was the root architectural cause of the incident ({cs_problem[:110]}...)?",
            f"Unvalidated AI/data assumptions and missing automated verification gates allowed silent defects into production.",
            [
                "Unvalidated AI/data assumptions and missing automated verification gates allowed silent defects into production.",
                "Using version control and automated tests slowed down the deployment pipeline.",
                "Adding strict schema contracts caused legitimate valid requests to be logged.",
                "Monitoring latency and error rates created unnecessary observability overhead."
            ],
            f"Root cause analysis in {cs_title} showed that missing validation gates allowed silent failures; resolving them produced: {cs_outcome}"
        ),
        (
            f"{mod_id}-cs-2",
            "advanced",
            f"[{code} Architecture] Which remediation pattern directly resolved the critical failure mode in '{cs_title}'?",
            f"Enforcing deterministic validation & automated checks ({cs_pitfalls[:130]})",
            [
                f"Enforcing deterministic validation & automated checks ({cs_pitfalls[:130]})",
                "Swallowing exceptions silently with empty fallback blocks so alerts stop firing.",
                "Increasing manual spreadsheet sign-offs while removing automated CI/regression checks.",
                "Duplicating unvalidated prompt outputs across multiple services without schema checks."
            ],
            f"Remediation required concrete verification gates: {cs_pitfalls}"
        ),
        (
            f"{mod_id}-cs-3",
            "intermediate",
            f"[{code} Production KPIs] How should an engineering team verify that a '{title}' deployment stays healthy in real-time production?",
            "Track automated quantitative KPIs (latency, schema/test pass rate, drift/error rate) with reproducible alerts rather than one-time manual checks.",
            [
                "Track automated quantitative KPIs (latency, schema/test pass rate, drift/error rate) with reproducible alerts rather than one-time manual checks.",
                "Run a single manual smoke test on launch day and disable telemetry afterward.",
                "Judge system health solely by average CPU utilization without domain metrics.",
                "Allow AI tools to auto-modify production thresholds without audit logs."
            ],
            "Real-time industry deployments continuously monitor domain KPIs and error budgets."
        ),
    ]
    for qid, diff, qtext, ans, opts, expl in cs_specs:
        if qid not in seen_ids:
            seen_ids.add(qid)
            questions.append({
                "id": qid,
                "difficulty": diff,
                "question_type": "case_study_architecture",
                "tool_focus": "Case Study & Architecture",
                "question": qtext,
                "options": opts,
                "correct_answer": ans,
                "concept_hint": f"Re-read the Case Study & Real-Time Industry Applications in {code}.",
                "explanation": expl,
            })

    # 3. Add Debugging & Hallucination Catch scenarios up to 18 total questions
    debug_templates = [
        (
            "debugging_scenario",
            "Applied Debugging",
            f"[{code} Debugging] An AI assistant generates a clean-looking implementation for '{title}' that passes a 1-row happy-path test, but fails intermittently in staging. What is the highest-leverage diagnostic step?",
            "Write targeted boundary & negative tests (empty/null, scale, concurrency, malformed schema) and inspect reproducible logs/traces to isolate the violated invariant.",
            [
                "Write targeted boundary & negative tests (empty/null, scale, concurrency, malformed schema) and inspect reproducible logs/traces to isolate the violated invariant.",
                "Re-prompt the AI to rewrite the entire file from scratch without reading the failure trace.",
                "Wrap the failing call in `try ... except Exception: pass` so staging stops logging errors.",
                "Delete the staging test case because the happy-path unit test already passed."
            ],
            "AI-generated code frequently passes happy paths while failing null, precision, concurrency, or schema edge cases."
        ),
        (
            "debugging_scenario",
            "Security & Provenance",
            f"[{code} Integrity] During code review of an AI-assisted '{title}' deliverable, you spot an `.env` token committed in git history and a suppressed linter rule (`# nosec` / `# noqa`). What is the required engineering action?",
            "Rotate the exposed credential immediately, remove it from tracked code/history, fix the underlying security rule cleanly, and re-run automated scans.",
            [
                "Rotate the exposed credential immediately, remove it from tracked code/history, fix the underlying security rule cleanly, and re-run automated scans.",
                "Keep the token in git history and add a comment asking teammates not to use it.",
                "Suppress additional linter rules until CI returns green.",
                "Rename the variable from API_KEY to MY_VAL so scanners ignore it."
            ],
            "Deleting a secret in a later commit does not revoke it from history; rotation and clean remediation are mandatory."
        ),
        (
            "concept_mastery",
            "Verification Discipline",
            f"[{code} Mastery] What distinguishes production-grade AI-assisted engineering in '{title}' from 'vibe coding'?",
            "Explicit specifications, deterministic verification (tests/schemas/benchmarks), reproducible artifacts, and human accountability for every edge case.",
            [
                "Explicit specifications, deterministic verification (tests/schemas/benchmarks), reproducible artifacts, and human accountability for every edge case.",
                "Generating the largest possible codebase in the shortest time regardless of test coverage.",
                "Using only a single AI prompt without inspecting diffs, dependencies, or runtime outputs.",
                "Bypassing peer/faculty review whenever the UI renders without visible errors."
            ],
            "Engineering mastery combines AI speed with rigorous verification, observability, and ownership."
        ),
    ]
    d_idx = 1
    while len(questions) < 18:
        qtype, tfocus, qtext, ans, opts, expl = debug_templates[(d_idx - 1) % len(debug_templates)]
        qid = f"{mod_id}-dbg-{d_idx}"
        d_idx += 1
        if qid in seen_ids:
            continue
        seen_ids.add(qid)
        questions.append({
            "id": qid,
            "difficulty": "intermediate" if d_idx % 2 == 0 else "advanced",
            "question_type": qtype,
            "tool_focus": tfocus,
            "question": qtext if d_idx <= 4 else f"[{code} Scenario #{d_idx - 1}] {qtext}",
            "options": opts,
            "correct_answer": ans,
            "concept_hint": f"Apply verification & debugging principles from {code}.",
            "explanation": expl,
        })

    if mod_id == "mod-onboard-00":
        return get_ai_000_questions()

    return build_v43_24_questions(
        mod_id=mod_id,
        code=code,
        title=title,
        track_id=track_id,
        target_semester=int((rm or {}).get("target_semester", 2) or 2),
        ai_tools=tools,
        base_18_questions=questions,
    )
