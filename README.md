# JD College of Engineering and Management — AI Innovation Hub
**An Autonomous Institute &middot; Phase A MVP Platform**  
**Version 1.0 | 19 November 2026 Authoritative Change Control Implementation**  
**Platform Owner:** Technology Integrated Learning (TIL) &middot; **Governance:** Faculty Assessor & Department Validators

---

## 1. Executive Summary & Purpose
The **AI Innovation Hub** is a student-driven, AI-enabled, project-based learning platform enabling engineering undergraduates (Semesters 3–7) to build independently accountable solutions with AI assistance, graduating with verifiable competencies. 

This repository delivers the **Phase A working pilot application**, built with a modular, maintainable, and scalable architecture conforming to the **19 November 2026 Authoritative Change Control**.

---

## 2. Key Architectural Decisions for Scalability & Maintainability
- **Decoupled Layered Architecture:**
  - `Database Layer`: Relational schema with foreign keys, indexes, timestamps, and audit logging. Compatible with SQLite (development/testing) and PostgreSQL (production).
  - `Pydantic v2 Schemas`: Strict validation contracts for requests, responses, and events.
  - `FastAPI Modular Routers`: Clean domain separation (`auth`, `tracks`, `tools`, `foundation`, `projects`, `student_projects`, `milestones`, `submissions`, `reviews`, `hackathons`, `passports`, `learning_plans`, `club`, `operations`, `integrations`, `support`).
  - `Stateless API & Role-Based Access Control (RBAC)`: Server-side authorization protecting every mutation and inquiry.
- **Fail-Safe External Integrations:**
  - Mock Moodle Web Services adapter with retry queues, idempotency, and reconciliation reporting.
  - Mock AI Provider interface with usage budgets and prompt data minimization.
  - **Zero untrusted student code execution on host/Moodle servers.** Submissions are stored statically with checksum validation and binary quarantine.
- **Accessible, Mobile-First UI (WCAG 2.2 AA):**
  - Responsive, lightweight UI designed for phone (360px–412px) and desktop layouts.
  - Zero heavy frontend runtime dependencies (runs directly with FastAPI static mounting).
  - Built-in persona switcher for seamless validation across Student, Club Member, Faculty Assessor, Department Validator, and TIL Admin roles.

---

## 3. Authoritative Change Control Summary (19 Nov 2026)

| # | Principle | Implementation |
|---|---|---|
| 1 | **Fixed Tracks, Not AI-Generated Roadmaps** | Exactly six centrally published, versioned tracks: Software Development, Data & ML, Automation & Agents, Engineering, Entrepreneurship, and Creative Media. Official pathways are immutable. |
| 2 | **Foundation First** | Compulsory self-paced AI Foundation (prompting, privacy, responsible use) completed prior to primary track selection. |
| 3 | **Practical AI Tool Training** | Curated AI Tool Library (24 tools for pilot) with license and privacy review statuses. |
| 4 | **5-Level Project Difficulty Rubric** | Minimum difficulty level enforced per semester (Sem 3→1, 4→2, 5→3, 6→4, 7→5). Semester 8 is internship-only (Hub exempt). |
| 5 | **Two Hackathons per Semester** | Mid-semester developmental hackathon and end-semester showcase requiring verified AI tool evidence. Reuses semester project. |
| 6 | **Domain Inclusivity** | Full support for non-coding tracks (pitch decks, business models, Figma design systems, simulations). |
| 7 | **Skill & AI Tool Passport** | Distinguishes claimed tool use from faculty-verified proficiency. Public share link is off by default and instantly revocable. |
| 8 | **Strict Academic Separation** | Student Club operates non-confidential task board (SIH leads, peer drop-in support). Zero access to confidential student grades or reviews. |

Detailed comparison in [CONTRADICTION_REGISTER.md](file:///Users/jdcoemdesigner/Desktop/AI%20Innovation%20HUB/docs/CONTRADICTION_REGISTER.md).

---

## 4. Quick Start & Local Execution

### Prerequisites
- Python 3.9+ (`python3 --version`)

### 1. Set Up Environment
```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
```bash
cp .env.example .env
```

### 3. Initialize & Seed Database
The application automatically creates and seeds the database on first startup, or you can run:
```bash
python3 -m app.seed_data
```

### 4. Run the Application
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- **Web Application Portal:** [http://localhost:8000](http://localhost:8000)
- **Interactive OpenAPI Documentation (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 5. Automated Test Suite

Run the full automated test suite using pytest:
```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

### Test Coverage Highlights (22 Passing Tests):
- **RBAC & Security:** `AUTH-01` (cross-student submission isolation), `AUTH-02` (club member assessment denial), `AUTH-03` (editor self-publishing blocked), `SEC-01` (quarantine of dangerous uploads and zero server execution).
- **Projects & Lifecycles:** `PROJ-02` (conflict on multiple mandatory projects), `PROJ-03` (switch within cutoff window), `PROJ-04` (post-cutoff switch exception requirement), `SEM-01` (Semester 8 internship exemption), `Difficulty Check` (semester minimum level mismatch rejection).
- **Assessments & Reviews:** `ASMT-01` (anomalous submission flagging), `ASMT-03` (faculty competency sign-off), `ASMT-04` (14-day resubmission window), `ASMT-05` (10% random audit sampling), `Appeals Workflow` (student appeal and resolution).
- **Passports & Integrations:** `Rule #1` (immutable official tracks), `Rule #2` (foundation first gating), `Rule #5` (mandatory hackathon AI tool evidence), `PASS-01 / PASS-02` (revocable passport sharing), `MOOD-01` (idempotent Moodle sync).

---

## 6. Pre-Seeded Test Personas

You can easily switch roles via the dropdown in the web UI header or pass `X-User-Id` in API requests:

| User ID | Name | Role | Department | Purpose |
|---|---|---|---|---|
| `usr-std-01` | Arun Kumar | `STUDENT` | AI & Data Science | Sem 3 student testing workspace, milestones, and passport |
| `usr-std-02` | Priya Sharma | `STUDENT` | AI & Data Science | Sem 3 peer testing isolation and project selection |
| `usr-std-03` | Rahul Varma | `STUDENT` | Electronics (ECE) | Sem 4 student testing difficulty levels and foundation gating |
| `usr-std-sem8`| Kavya Sen | `STUDENT` | Computer Science | Sem 8 student testing internship-only exemption |
| `usr-clb-01` | Vikram Patel | `CLUB_MEMBER`, `CLUB_LEAD` | Computer Science | Testing club task board and confidential data blocking |
| `usr-fac-01` | Dr. Suresh Sharma | `FACULTY_ASSESSOR` | Computer Science | Testing review queue, competency sign-off, and appeals |
| `usr-val-01` | Prof. Meera Nair | `DEPARTMENT_VALIDATOR` | AI & Data Science | Testing project kit validation and feasibility review |
| `usr-til-01` | Rohit Sharma | `TIL_ADMIN`, `HUB_COORDINATOR`| Platform Admin | Testing pilot analytics, Moodle sync, and audit logs |

---

## 7. Pre-Pilot Launch Checklist (Remaining Before Pilot)

Conforming to Section 16 ("Explicitly Deferred Decisions"):
1. **Institutional SSO Configuration:** Integrate institutional CAS / SAML / OIDC provider replacing development headers.
2. **Production Moodle Web Service Credentials:** Replace mock adapter with authorized Moodle REST tokens and configure gradebook sync categories.
3. **Formal Senate Timetable Approval:** Confirm weekly 90-minute timetable integration within departmental laboratory schedules.
4. **Prolonged Inactivity Institutional Policy:** Formulate academic Senate policy for students missing >2 milestones beyond the current "At Risk" recovery workflow.
5. **Recurring Operating Budget Audit:** Transition from illustrative incremental ₹20,000 cash allowance to recurring infrastructure budget.
