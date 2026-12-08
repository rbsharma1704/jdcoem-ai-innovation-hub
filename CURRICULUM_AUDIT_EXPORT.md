# JDCOEM AI Innovation Hub — Complete Curriculum Audit Export

Exported for curriculum auditing: **AI-000 (Mandatory Onboarding)** + **All 6 Tracks (45 Modules)**.

---

## Part 1: Mandatory Onboarding — AI-000: Prompting, Verification & Data Privacy Hygiene

- **id**: mod-onboard-00
- **code**: AI-000
- **title**: AI Literacy, Anti-'Vibe Coding' Discipline & Data Privacy Hygiene
- **description**: Mandatory Pre-Sem 2 Zero-Credit Onboarding Badge covering LLM hallucinations, Indian DPDP Act, CampusProxy, 1-Click Cloud Launchers, and the Academic Integrity Pledge.

### AI-000 Lessons (3)

#### 1. Lesson 1 (20 min): Why AI Lies Confidently & How to Prompt Right
- **id**: ai000_l1
- **duration**: 20 min
- **plain_summary**: LLMs do NOT 'know' facts — they guess the next plausible word like a fast autocomplete. That means AI can invent fake Python functions, wrong formulas, or fake court cases with 100% confidence (Hallucination).
- **analogy**: Samjho Asaan Bhasha Mein: Treat AI like an over-enthusiastic junior intern. Always give [Role + Input + Output Rules + Edge Case Check], then verify every fact yourself.
- **try_it_prompt**: Role: Senior Reviewer.
Task: Check this snippet for edge cases (empty list, negative price, None value).
Rules: Output a 3-row table [Bug | Fix | Test Case]. Do NOT rewrite unrelated code.
- **key_takeaways**:
```json
[
  "Green Zone: Brainstorming, debugging hints, writing test cases, plain-English explanations.",
  "Red Zone: Pasting unedited AI answers into exams/submissions or blaming AI for bugs you didn't test."
]
```
- **video_url**: https://www.youtube.com/watch?v=QKqcAa9iOSQ
- **video_title**: Watch: How to Use Google AI Studio (First Prompt Walkthrough, 12m)

#### 2. Lesson 2 (20 min): Never Leak Passwords or Aadhaar (DPDP Privacy Rule)
- **id**: ai000_l2
- **duration**: 20 min
- **plain_summary**: Under India's DPDP Act & basic cyber hygiene, NEVER paste real names, phone numbers, Aadhaar/PAN, college roll lists, or sk-/ghp_ API keys into public chatbots. Always replace real data with fake placeholders first.
- **analogy**: Samjho Asaan Bhasha Mein: Replace 'Aarav Sharma | +91-9876543210 | sk-live-987x' with '<USER_1> | <PHONE> | <API_KEY>' BEFORE hitting Send!
- **try_it_prompt**: # Redaction Drill — Replace before pasting into ChatGPT/Gemini:
Bad:  student = {'name': 'Priya Patel', 'aadhaar': '4123-5566-7788', 'api_key': 'ghp_Abc123RealSecret'}
Good: student = {'name': '<STUDENT_A>', 'aadhaar': '<REDACTED_ID>', 'api_key': '<ENV_VAR_TOKEN>'}
- **key_takeaways**:
```json
[
  "Always keep secrets inside `.env` (never committed to GitHub or screenshots).",
  "Never upload internal college marksheets, patient forms, or real customer CSVs to public free tools."
]
```

#### 3. Lesson 3 (20 min): Zero-Install Cloud Labs & Passing Your First Proof
- **id**: ai000_l3
- **duration**: 20 min
- **plain_summary**: Every module in this hub works even on a 4GB RAM laptop or college lab PC via Google Colab or GitHub Codespaces. When submitting proof, save 4 simple things: working link + prompt used + 1 mistake caught + real screenshot/output.
- **analogy**: Samjho Asaan Bhasha Mein: Click 'Open Google Colab' or 'GitHub Codespaces', run the starter file, catch 1 AI mistake, and share the link ('Anyone with link can view').
- **try_it_prompt**: # 30-Second Public Link Checklist:
1. Google Colab / Drive -> Click Share -> 'Anyone with the link (Viewer)'.
2. GitHub Repo -> Make repo Public so faculty and recruiters can open your link.
3. Always run Check Before Submitting before clicking Submit!
- **key_takeaways**:
```json
[
  "If stuck for >10 minutes, click 'Stuck? 3-Step Hint' inside any lesson instead of copying random answers.",
  "Pass score is 90% on this short AI-000 check (unlimited retries!) to unlock your Track."
]
```

---

## Part 2: All 6 Learning Tracks

## Track 1: AI-assisted Software Development (`trk-01`)

- **description**: Build modern production systems using AI coding assistants, automated test generation, and architecture verification.

**Published Modules in Track 1:** 6

### 1.1 AI Coding Co-Pilot, Python, Git & Debugging Discipline (`mod-core-01`)

- **description**: Common Semester 2 foundation for Tracks 1, 2 & 3. Master AI pair programming with Cursor/Windsurf/Copilot, Git diff review, context budgeting, and intercepting silent Python bugs (Decimal rounding, null keys, mutability).
- **stage**: Beginner
- **prerequisites**: None — Common Foundation for Tracks 1, 2 & 3

---

### 1.2 Data Hygiene, SQL Analytics & Automated Testing (Playwright + Pytest) (`mod-core-02`)

- **description**: Common Semester 3 foundation for Tracks 1, 2 & 3. Combine automated data profiling & SQL analytics (Pandas, DuckDB, ydata-profiling) with rigorous automated testing (Pytest boundary TDD, Playwright browser tests + Codegen, Semgrep SAST).
- **stage**: Intermediate
- **prerequisites**: CORE-101 (Sem 2 Common Core)

---

### 1.3 Backend APIs, Networking Basics & AI Agent Workflows (`mod-core-03`)

- **description**: Common Semester 4 foundation for Tracks 1, 2 & 3. Build persistent FastAPI + Pydantic v2 microservices, master HTTP/DNS/TLS/API debugging, and design deterministic LLM tool-calling & n8n webhook automations before Sem 5 specialization.
- **stage**: Intermediate
- **prerequisites**: CORE-201 (Sem 3 Common Core)

---

### 1.4 Full Stack: AI-Accelerated React/Next.js UI & Accessible Design Systems (`mod-swe-fs-01`)

- **description**: Semester 5 Full Stack Specialization. Build type-safe, accessible React/Next.js + Tailwind frontends using v0.dev, Lovable, and Cursor while eliminating hydration errors, XSS, and N+1 fetch waterfalls.
- **stage**: Advanced
- **prerequisites**: CORE-301 (Sem 4 Common Core)

---

### 1.5 Full Stack: Production Databases, Auth/RBAC & Custom MCP Servers (`mod-swe-fs-02`)

- **description**: Semester 6 Full Stack Specialization. Architect PostgreSQL schemas with Row-Level Security (Supabase/SQLAlchemy), JWT RBAC authentication, Redis caching, and custom FastMCP tool servers.
- **stage**: Advanced
- **prerequisites**: SWE-FS-501

---

### 1.6 Full Stack Capstone: Multi-Stage Docker, CI/CD & Production Viva (`mod-swe-fs-03`)

- **description**: Semester 7 Full Stack Capstone. Package full-stack applications in non-root multi-stage Docker images (<200MB), automate GitHub Actions CI/CD with Snyk security gates, configure observability, and defend the 7-Artifact Portfolio Viva.
- **stage**: Industry-Ready
- **prerequisites**: SWE-FS-601

---

## Track 2: Data Analytics & Machine Learning (`trk-02`)

- **description**: Master exploratory data analysis, predictive modeling, and feature engineering with ethical and privacy guardrails.

**Published Modules in Track 2:** 6

### 2.1 AI Coding Co-Pilot, Python, Git & Debugging Discipline (`mod-core-01`)

- **description**: Common Semester 2 foundation for Tracks 1, 2 & 3. Master AI pair programming with Cursor/Windsurf/Copilot, Git diff review, context budgeting, and intercepting silent Python bugs (Decimal rounding, null keys, mutability).
- **stage**: Beginner
- **prerequisites**: None — Common Foundation for Tracks 1, 2 & 3

---

### 2.2 Data Hygiene, SQL Analytics & Automated Testing (Playwright + Pytest) (`mod-core-02`)

- **description**: Common Semester 3 foundation for Tracks 1, 2 & 3. Combine automated data profiling & SQL analytics (Pandas, DuckDB, ydata-profiling) with rigorous automated testing (Pytest boundary TDD, Playwright browser tests + Codegen, Semgrep SAST).
- **stage**: Intermediate
- **prerequisites**: CORE-101 (Sem 2 Common Core)

---

### 2.3 Backend APIs, Networking Basics & AI Agent Workflows (`mod-core-03`)

- **description**: Common Semester 4 foundation for Tracks 1, 2 & 3. Build persistent FastAPI + Pydantic v2 microservices, master HTTP/DNS/TLS/API debugging, and design deterministic LLM tool-calling & n8n webhook automations before Sem 5 specialization.
- **stage**: Intermediate
- **prerequisites**: CORE-201 (Sem 3 Common Core)

---

### 2.4 Data Analytics: Modern SQL Warehousing (DuckDB/dbt) & Executive BI (`mod-da-501`)

- **description**: Semester 5 Data Analytics Specialization. Build reproducible ELT analytics pipelines with DuckDB, Polars, and dbt Core, enforce schema data contracts with Great Expectations, and ship interactive executive BI dashboards with Streamlit & PandasAI.
- **stage**: Advanced
- **prerequisites**: CORE-301 (Sem 4 Common Core)

---

### 2.5 Data Analytics: Predictive Forecasting, AutoML & Explainable AI (SHAP) (`mod-da-601`)

- **description**: Semester 6 Data Analytics Specialization. Build calibrated classification and time-series forecasting models with PyCaret, LightGBM, Prophet, and Optuna—then audit every prediction with SHAP explainability and Fairlearn algorithmic fairness.
- **stage**: Advanced
- **prerequisites**: DAML-501

---

### 2.6 Data Analytics Capstone: Enterprise RAG Analytics & Production MLOps (`mod-da-701`)

- **description**: Semester 7 Data Analytics Capstone. Combine hybrid RAG analytics over organizational reports (Qdrant/Ragas) with containerized MLflow + FastAPI/BentoML model serving, Evidently AI drift monitoring, and an executive viva defense.
- **stage**: Industry-Ready
- **prerequisites**: DAML-601

---

## Track 3: Automation & AI Agents (`trk-03`)

- **description**: Design workflow orchestration systems, autonomous multi-step agents, and custom tool connectors.

**Published Modules in Track 3:** 6

### 3.1 AI Coding Co-Pilot, Python, Git & Debugging Discipline (`mod-core-01`)

- **description**: Common Semester 2 foundation for Tracks 1, 2 & 3. Master AI pair programming with Cursor/Windsurf/Copilot, Git diff review, context budgeting, and intercepting silent Python bugs (Decimal rounding, null keys, mutability).
- **stage**: Beginner
- **prerequisites**: None — Common Foundation for Tracks 1, 2 & 3

---

### 3.2 Data Hygiene, SQL Analytics & Automated Testing (Playwright + Pytest) (`mod-core-02`)

- **description**: Common Semester 3 foundation for Tracks 1, 2 & 3. Combine automated data profiling & SQL analytics (Pandas, DuckDB, ydata-profiling) with rigorous automated testing (Pytest boundary TDD, Playwright browser tests + Codegen, Semgrep SAST).
- **stage**: Intermediate
- **prerequisites**: CORE-101 (Sem 2 Common Core)

---

### 3.3 Backend APIs, Networking Basics & AI Agent Workflows (`mod-core-03`)

- **description**: Common Semester 4 foundation for Tracks 1, 2 & 3. Build persistent FastAPI + Pydantic v2 microservices, master HTTP/DNS/TLS/API debugging, and design deterministic LLM tool-calling & n8n webhook automations before Sem 5 specialization.
- **stage**: Intermediate
- **prerequisites**: CORE-201 (Sem 3 Common Core)

---

### 3.4 Automation & Agents: Multi-Agent Swarms & LangGraph State Machines (`mod-ag-501`)

- **description**: Semester 5 Automation & AI Agents Specialization. Design stateful cyclic graphs in LangGraph and role-based multi-agent crews in CrewAI/AutoGen with persistent memory (Mem0/SQLite) and deterministic loop termination.
- **stage**: Advanced
- **prerequisites**: CORE-301 (Sem 4 Common Core)

---

### 3.5 Automation & Agents: Web Agents, Document Pipelines & Observability (`mod-ag-601`)

- **description**: Semester 6 Automation & AI Agents Specialization. Build autonomous browser agents (Playwright / Browser-Use), clean PDF/web extraction pipelines (Firecrawl / Unstructured), custom FastMCP connectors, and full Langfuse / NeMo Guardrails telemetry.
- **stage**: Advanced
- **prerequisites**: AGN-501

---

### 3.6 Automation Capstone: Enterprise Agentic Microservice & HITL Defense (`mod-ag-701`)

- **description**: Semester 7 Automation & AI Agents Capstone. Deploy a stateful FastAPI + WebSocket + Redis agentic microservice featuring Human-in-the-Loop (HITL) approval gates for high-risk actions, sandboxed execution (Docker/gVisor), and live architecture defense.
- **stage**: Industry-Ready
- **prerequisites**: AGN-601

---

## Track 4: Engineering & Applied Innovation (`trk-04`)

- **description**: Apply AI to CAD modeling, physical simulation, IoT telemetry, and embedded sensor analytics.

**Published Modules in Track 4:** 6

### 4.1 Engineering Python, Dimensional Unit Safety & Signal Telemetry (`mod-eng-01`)

- **description**: Common Semester 2 Foundation for Civil, Electrical & Mechanical branches. Replace brittle spreadsheets with Python (NumPy, SciPy, Plotly), dimensional unit checks (`Pint`), and FFT frequency/signal diagnostics while catching AI formula and unit hallucinations.
- **stage**: Beginner
- **prerequisites**: None — Common Core Engineering Foundation (Civil, EE, Mech)

---

### 4.2 AI-Assisted Parametric CAD, Engineering Geometry & Simulation Literacy (`mod-eng-02`)

- **description**: Common Semester 3 Foundation for Civil, Electrical & Mechanical branches. Write programmatic 3D parametric geometry with CadQuery/FreeCAD Python, run AI-assisted generative design concepts, and validate mesh/STEP dimensions & load constraints.
- **stage**: Intermediate
- **prerequisites**: ENG-101 (Sem 2 Core Common)

---

### 4.3 Smart Sensor Telemetry, IoT Simulation & Predictive Engineering Analytics (`mod-eng-03`)

- **description**: Common Semester 4 Foundation for Civil, Electrical & Mechanical branches. Connect physical-world measurements (strain, voltage, temperature, vibration) through simulated IoT pipelines (Wokwi/MQTT), statistical anomaly detection, and predictive regression baselines before Sem 5 branch specialization.
- **stage**: Intermediate
- **prerequisites**: ENG-201 (Sem 3 Core Common)

---

### 4.4 Mechanical Engineering: Generative CAD Lightweighting & FEA Validation (`mod-eng-mech-01`)

- **description**: Semester 5 Mechanical Specialization. Combine Fusion 360 / nTopology generative design with parametric CadQuery & CalculiX FEA stress verification to achieve >30% structural mass reduction while preserving Factor of Safety >= 1.5 and CNC/3D-print manufacturability.
- **stage**: Advanced
- **prerequisites**: ENG-301 (Sem 4 Core Common)

---

### 4.5 Mechanical Engineering: Bearing RUL Prediction & Shop-Floor Vision QA (`mod-eng-mech-02`)

- **description**: Semester 6 Mechanical Specialization. Model turbofan/CNC Remaining Useful Life (RUL) on NASA C-MAPSS using PyTorch LSTM + rolling vibration kurtosis, and deploy YOLOv11 automated weld/machined-surface defect inspection.
- **stage**: Advanced
- **prerequisites**: ENG-MECH-501

---

### 4.6 Mechanical Capstone: Industry 4.0 Digital Twin, OEE & Robotics HIL (`mod-eng-mech-03`)

- **description**: Semester 7 Mechanical Capstone. Build an Industry 4.0 Factory Digital Twin streaming CNC/motor health into InfluxDB + Grafana OEE (Availability × Performance × Quality) dashboards, paired with ROS 2 / kinematic collision safety verification and live defense.
- **stage**: Industry-Ready
- **prerequisites**: ENG-MECH-601

---

## Track 5: AI for Entrepreneurship & Business (`trk-05`)

- **description**: Validate market viability, customer acquisition models, financial feasibility, and AI-enabled product launch.

**Published Modules in Track 5:** 6

### 5.1 AI-Powered Customer Discovery & Market Sizing (`mod-biz-01`)

- **description**: Synthesizing qualitative customer interviews, competitor matrix mapping, and bottom-up TAM/SAM/SOM market sizing using Perplexity and Claude.
- **stage**: Beginner
- **prerequisites**: None — Absolute Beginner friendly. Curiosity in startups and business innovation. Open to all semesters.

---

### 5.2 Financial Modeling, Revenue Projections & Unit Economics (`mod-biz-02`)

- **description**: Constructing dynamic 3-statement financial models, SaaS cohort economics (CAC, LTV, Churn, Payback), and Monte Carlo risk simulations.
- **stage**: Intermediate
- **prerequisites**: Basic spreadsheet literacy (BIZ-101 recommended). Open to all semesters.

---

### 5.3 Algorithmic Pricing & Dynamic Revenue Optimization (`mod-biz-03`)

- **description**: Pricing optimization models, price elasticity of demand estimation, competitor scraping engines, and statistical A/B testing design.
- **stage**: Intermediate
- **prerequisites**: Basic regression and business metrics (BIZ-201 recommended). Open to all semesters.

---

### 5.4 AI Legal Due Diligence, Contract Analysis & Regulatory Review (`mod-biz-04`)

- **description**: Automating contract redlining, NDA analysis, vendor SLA auditing, and intellectual property due diligence using legal LLM pipelines.
- **stage**: Advanced
- **prerequisites**: Business operations comprehension (BIZ-101/201). Open to all semesters.

---

### 5.5 AI Pitch Deck Synthesis, Investor Q&A Simulator & Storyboarding (`mod-biz-05`)

- **description**: Generating institutional-grade venture pitch decks using Gamma and Tome, and stress-testing financial assumptions with simulated VC personas.
- **stage**: Advanced
- **prerequisites**: Validated business idea and financial projections (BIZ-101/201). Open to all semesters.

---

### 5.6 Job-Ready Venture Launch Blueprint & Institutional Incubation Defense (`mod-biz-06`)

- **description**: Completing an end-to-end commercialization dossier: working MVP, verified customer letters of intent (LOIs), unit economics, and formal incubation board defense.
- **stage**: Industry-Ready
- **prerequisites**: Complete business dossier development (BIZ-101 to BIZ-501). Open to all semesters.

---

## Track 6: AI for Creative Design & Digital Media (`trk-06`)

- **description**: Explore generative brand identity, digital UX prototyping, multi-modal video/audio production, and creative storytelling.

**Published Modules in Track 6:** 6

### 6.1 Generative Brand Identity & Design System Tokenization (`mod-med-01`)

- **description**: Creating comprehensive brand guidelines, color palettes, typography hierarchies, and design tokens in Figma with generative AI plugins and WCAG accessibility standards.
- **stage**: Beginner
- **prerequisites**: None — Absolute Beginner friendly. Visual aesthetics interest. Open to all semesters.

---

### 6.2 AI-Enhanced UI/UX Prototyping & User Flow Generation (`mod-med-02`)

- **description**: Accelerating frontend user experience design using v0.dev, Relume, and Uizard. Rapid interactive wireframing, heuristic usability evaluation, and micro-interactions.
- **stage**: Intermediate
- **prerequisites**: Design system basics (MED-101 recommended). Open to all semesters.

---

### 6.3 Cinematic AI Video Production & Camera Motion Choreography (`mod-med-03`)

- **description**: Directing photorealistic generative video sequences using Runway Gen-3, Luma Dream Machine, and Kling AI. Camera keyframing, motion vectors, and multi-shot continuity.
- **stage**: Intermediate
- **prerequisites**: Visual storytelling and prompt engineering fundamentals (MED-101). Open to all semesters.

---

### 6.4 Voice Synthesis, Multilingual Localization & Sound Design (`mod-med-04`)

- **description**: Generating expressive voiceovers with ElevenLabs, dynamic background scores with Suno/Udio, and lip-sync multilingual localization.
- **stage**: Advanced
- **prerequisites**: Audio recording / video editing basics (MED-301). Open to all semesters.

---

### 6.5 3D Generative Asset Creation & Spatial Computing (`mod-med-05`)

- **description**: Text-to-3D mesh generation using Meshy, Spline AI, and Tripo3D. Polygon retopology, PBR texture mapping, and interactive WebGL / AR export.
- **stage**: Advanced
- **prerequisites**: 3D spatial awareness and basic web technologies. Open to all semesters.

---

### 6.6 Job-Ready Digital Campaign Showcase & Creative Portfolio Viva (`mod-med-06`)

- **description**: Delivering an integrated multi-modal brand campaign (Design system + 4K cinematic teaser + 3D web interactive), Behance portfolio publishing, and creative defense.
- **stage**: Industry-Ready
- **prerequisites**: Multi-modal digital production experience (MED-101 to MED-501). Open to all semesters.

---
