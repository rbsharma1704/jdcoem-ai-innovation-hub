# AI Innovation Hub — Contradiction Register & Authoritative Decisions
**Package Version:** 1.0 (18 Nov 2026) | **Authoritative Change Control:** 19 November 2026  
**Policy Source of Truth:** `AI_Innovation_Hub_Website_Build_Spec.md` (inclusive of Authoritative Change Control Section)

---

## 1. Resolved Contradictions

| # | Topic | Legacy Statement (18 Nov 2026) | Authoritative Decision (19 Nov 2026) | Implementation in Code |
|---|---|---|---|---|
| 1 | **Curriculum Structure** | Dynamic, AI-generated career roadmaps and student/faculty customizable pathways. | **Exactly six fixed, centrally published, versioned learning tracks.** Modules remain accessible in any order. No dynamic AI generation or routine editing of official pathways. | Centralized catalog with versioning; strictly 6 tracks; immutable official modules; students browse in any order. |
| 2 | **Semester Sequence & Selection Cutoff** | Week 1–4 project selection lock; selection locked after Week 4. | **Illustrative Sequence:** W1–2 Foundation; W3 Track selection; W4–5 Tool training; W6 Project selection; W7–12 Project dev + Mid Hackathon; W13–14 Testing; W15–16 Final Hackathon + Demo. Selection locks after selection window; exceptions require formal authorization. | Configurable cohort calendar dates. Project selection locks at cohort `selection_cutoff_date`; post-cutoff switches require approved faculty exception. |
| 3 | **Foundation Phase** | Students immediately select project or explore roadmaps in Week 1. | **Foundation First:** At start of each semester, students must complete common self-paced AI Foundation (responsible use, prompting, privacy, evidence) before primary track selection. | `foundation_attempts` model and gate requiring Foundation completion before project workspace activation. |
| 4 | **AI Tool Training** | Optional suggestions embedded in learning planner. | **Compulsory Practical AI Tool Training:** Learn → Practise → Submit Evidence → Demonstrate Proficiency → Apply in project. Curated AI Tool Library (20–25 tools). | `tool_catalog` and `tool_use_evidence` tables; Tool Passport distinguishing claimed vs verified proficiency. |
| 5 | **Project Difficulty & Progression** | Vague semester progression guidelines. | **Strict 5-Level Rubric:** Sem 3 → Level 1; Sem 4 → Level 2; Sem 5 → Level 3; Sem 6 → Level 4; Sem 7 → Level 5; Sem 8 is internship-only (no Hub project). Minimum level enforced on project selection. | Validation check during `POST /api/v1/student-projects` that `project_kit.difficulty_level >= cohort.min_difficulty_level`. |
| 6 | **Hackathons & Workload** | Optional events/showcases. | **Two Mandatory Hackathons per Semester:** Mid-semester developmental event & End-semester final event. Mandatory AI tool evidence. Reuses semester project to prevent extra compulsory burden. Non-coding tracks supported. | `hackathons` table (`mini` and `final`), with `hackathon_entries` requiring documented AI tool use & reflection. |
| 7 | **Domain Inclusivity** | Coding/software-centric project assumptions. | **Full Domain Inclusion:** Entrepreneurship (market validation, feasibility), Creative (branding, video, campaigns), Engineering. Non-coding artifacts accepted without automated code execution requirement. | Flexible artifact types (`pdf`, `figma_link`, `video_link`, `deck`, `repo_link`, `dataset`). Automated checks verify presence and format only, human verifies domain quality. |
| 8 | **Student Club Access** | Ambiguous boundary between peer assistance and task queue. | **Strict Academic Separation:** Club members participate in problem leads, peer support, and event ops. Zero access to student grades, private submissions, or disciplinary data. | RBAC middleware strictly blocks `CLUB_MEMBER` and `CLUB_LEAD` from `/reviews`, `/assessments`, and student submission data. |

---

## 2. Six Published Learning Tracks (Working Labels)

The authoritative change control establishes exactly six tracks:
1. **AI-assisted Software Development** (Modern coding agents, refactoring, test generation, verification)
2. **Data Analytics & Machine Learning** (Feature engineering, tabular/unstructured data, exploratory modeling, ethics)
3. **Automation & AI Agents** (Workflow orchestration, web agents, tool use, API connectors)
4. **Engineering & Applied Innovation** (CAD/simulation, sensor data analysis, physical systems prototyping)
5. **AI for Entrepreneurship & Business** (Market validation, customer discovery, unit economics, pitch decks)
6. **AI for Creative Design & Digital Media** (Visual design, generative media, storyboarding, brand kits)

---

## 3. Explicitly Deferred Decisions (Open Decisions Log)

As required by change control rule #10 ("No guesswork"), the following items remain institutional TBDs and are handled via documented mocks and configurable parameters:
1. **SSO Identity Provider:** Local development auth / session cookie used for pilot; adapter pattern provided for SAML/OIDC/CAS.
2. **Moodle API Credentials & Web Services:** Mock adapter implemented with retry queue, idempotency, and reconciliation report.
3. **Prolonged Inactivity Penalty:** System flags "At Risk" after 2 missed milestones and alerts coordinator; punitive final outcomes are deferred.
4. **Recurring Infrastructure Budget:** Pilot operates on illustrative incremental ₹20,000 cash allowance; production infrastructure costs deferred.
5. **Academic Credit / Mark Mapping:** Competency-based recognition implemented; direct GPA/grade mapping deferred to institutional Senate approval.
