# AI Innovation Hub — Website & Platform Build Specification

**Status:** Implementation brief for an AI coding agent. **Version:** 1.0 — 18 November 2026.  
**Owner:** Technology Integrated Learning (TIL).  
**Purpose:** Build a student-driven, AI-enabled, project-based learning platform that integrates with the institution's existing Moodle environment.

> **Instruction to AI developer:** Treat this document as the product requirements baseline. Build a secure, usable MVP first. Clearly label assumptions, mock integrations, and unfinished capabilities. Do not claim AI scoring, secure code execution, or Moodle synchronization is operational unless implemented and tested. Ask for credentials and deployment configuration through secure environment variables, never hard-code them.

## 1. Vision and principles

Enable engineering students to identify genuine problems, build independently accountable solutions with AI assistance, and graduate with verifiable evidence of competence and growth.

- Target scale: ~600 students; initial pilot: 50 Semester 3 AI/ML students.
- Participation: Semesters 3–7; Semester 8 is internship-only and has no extra Hub obligation.
- One mandatory **individual** project per student per semester (Semesters 3–7); optional additional projects.
- 90 minutes/week for 16 weeks (24 structured hours), preferably integrated with existing approved project/practical hours, subject to institutional approval. Students may also work at home. No new course credits or marks without academic authorization.
- Entire weekly session is for project work; contextual learning and AI assistance are available on demand, not separate compulsory lectures.
- Unlimited roadmap exploration/enrollment; no restriction to departmental projects. Competencies must be proven individually, even on interdisciplinary work.
- AI is allowed for project creation and all verification activities. Student remains responsible for functioning, decisions, explanation, and evidence.
- Personalization: rolling four-week plan, adjusted from project progress; students may edit activities/resources but cannot weaken milestones or competency standards.
- Competency-based recognition rather than new stand-alone numerical grades.

## 2. Roles and permissions

Implement role-based access control (RBAC) with server-side enforcement, least privilege, and audit logging.

| Role | Permitted scope |
|---|---|
| Student | Browse all projects, choose/switch within window, join unlimited roadmaps, work on own project, submit evidence, view own feedback, plans and Skill Passport, request appeal |
| Student Club Member | Contribute draft problem leads, peer guidance, event support; no confidential assessment access |
| Club Team Lead / President | Coordinate assigned club activities and volunteer rosters; no competency certification or grading authority |
| Hub Program Coordinator | Enrollment operations, communications, milestone oversight, case routing, reports within approved scope |
| Project Bank Editor | Draft and curate project kits, source metadata; cannot publish without approval |
| Department Validator / Subject Expert | Validate project feasibility, rubric, subject content; review assigned flagged cases |
| Faculty Assessor | Review flagged/audited work, conduct verification, approve competency decisions and appeals as delegated |
| TIL Platform Administrator | Platform configuration, operational monitoring, user management; sensitive data access limited and audited |
| Institutional IT/Security | Hosting, security, backup/restore, incident response |
| Steering Committee / Authorized Academic Authority | Policy, exceptions, escalation, quality oversight, formal academic approvals |

**Student club:** 15–20 selected core members for pilot, one-year terms, open volunteer contributions, annual documented handover. Teams: Project Bank, Technical Support, Student Support, Events. Student club supports operations; faculty retain academic authority. TIL owns platform operations with institutional IT support.

## 3. Student experience: primary screens

1. **Login and onboarding:** institutional SSO/Moodle account where supported; profile, semester, department, interests, accessible-device constraints where voluntarily supplied; informed privacy notice.
2. **Dashboard:** current project, milestones, deadlines, risk notifications, next suggested action, skill growth, support link.
3. **Explore All Projects:** searchable cross-disciplinary bank with filters for discipline, roadmap, difficulty, tools, duration, dataset availability, problem category, and verified source.
4. **Project detail:** real-world problem, beneficiary, expected deliverable, prerequisite skills, source/license, data availability, acceptance tests, rubric, accessibility, estimated minimum effort.
5. **Project selection / proposal:** select curated project or submit self-proposed problem for faculty validation. Students can switch during Weeks 1–4; after Week 4 only approved infeasibility exceptions. Project remains individual even when others choose same title.
6. **Roadmap explorer:** join any number of career roadmaps; project evidence may support multiple roadmap competencies only when separately verified. Keep all previously verified achievements when switching roadmaps at semester boundaries.
7. **AI Learning Planner:** editable rolling four-week task plan, recommended resources and skill-gap hints; regenerate as progress changes without modifying required outcomes.
8. **Project workspace:** weekly log, optional AI guidance, artifact uploads/links, version history, evidence, milestone checklist, feedback.
9. **Assessments & review:** objective checks, clear feedback, flags, randomized remote challenge when selected for review, appeal/resubmission status.
10. **AI Skill Passport:** baseline skill assessment, growth evidence, final verified competencies, project artifacts, dated verification, public-share controls and revocation.
11. **Help and support:** knowledge base, AI tutor with source-aware disclaimers, student club support ticket, faculty escalation.
12. **Events:** hackathons, showcases, optional advanced challenges and incubation referrals.

## 4. Faculty / operations / management screens

- **Project Bank Console:** draft → departmental validation → published → archived; version history; source/license verification; duplicates and outdated resources.
- **Milestone Monitor:** progress by cohort/semester/department/roadmap, missed milestones, completion rates; actionable exceptions.
- **Review Queue:** flagged cases and randomized audit samples; rubric evidence, reviewer decisions, student explanations, appeals, immutable history.
- **Support Queue:** triage by technical, academic, access, administrative; service ownership and escalation.
- **Student Club Console:** assigned tasks, problem sourcing, content drafts, event operations, handover checklist; no private grading data.
- **Analytics:** baseline-to-final growth, verified competency rate, functional project rate, automation coverage, audit agreement, faculty hours, project quality, participation, retention, support resolution and cost.
- **Administration:** cohorts, academic calendar, deadlines, competency/rubric versions, users/roles, integrations, audit logs, backup status, retention rules.

## 5. Semester workflow (16 weeks)

| Weeks | Activity | Milestone |
|---|---|---|
| 1–4 | Discover problem, select project, establish baseline, define requirements and plan | M1: approved problem and plan; selection locks after Week 4 |
| 5–8 | Build first working prototype, learn required skills while building | M2: prototype evidence |
| 9–12 | Test, troubleshoot, measure, improve | M3: test and improvement evidence |
| 13–16 | Validate, document, demonstrate and assemble portfolio | M4: final deliverable and competency evidence |

The planner can update weekly, but the four milestone dates and required rubric remain stable. A first missed milestone triggers an automatic reminder. Two missed milestones trigger **At Risk** status and a recovery plan, with coordinator escalation if nonparticipation continues. The final policy for prolonged inactivity is **deferred** and must be configured only after academic approval.

## 6. Progressive competency standards

**Shared definition:** “Competency means a student can independently demonstrate a functional project, explain key decisions, and meet the published rubric for their semester and roadmap.”

- Semester 3: identify a real problem and deliver a basic functioning solution.
- Semester 4: independently implement, test and explain a solution.
- Semester 5: integrate tools, methods or engineering components.
- Semester 6: demonstrate measured improvement against a baseline and justify design tradeoffs.
- Semester 7: independently validate and professionally demonstrate a substantial, realistic capstone solution.
- Semester 8: internship only; optional recognition of evidence through existing approved processes, no separate Hub workload.

A student may change roadmaps between semesters; progression is based on semester maturity, not a fixed tool syllabus. Projects need not match intended internship domains.

## 7. Central Project Bank

**Ownership:** Hub/TIL centrally; department validators approve technical suitability. **Sourcing:** internet-first, supplemented by faculty, community, student and optional industry proposals. Industry problems are one optional category, never mandatory. Public source examples: Smart India Hackathon archives, Kaggle, UCI datasets, government open-data portals, open-source issue trackers. Verify current licensing and usage rights; a dataset alone is not a validated real-world problem.

Each `ProjectKit` requires:
- Title, domain, real-world user/beneficiary, specific problem statement, measurable success criterion.
- Original source URL, source date, license/usage conditions, data privacy/safety classification.
- Semester difficulty range, prerequisites, roadmap competency mapping, estimated minimum work, optional extensions.
- Dataset/materials/tools, free-access alternatives, constraints, expected deliverables.
- Four milestone acceptance criteria, objective tests where possible, human rubric, evidence examples.
- AI-generated draft learning resources and accessibility guidance; faculty approval record.
- Version, owner, reviewer, published/retired status and review date.

**Approval checklist:** genuine problem; achievable within reasonable 24-hour minimum scope; ethical/legal data use; accessible materials; working evaluation method; semester-appropriate difficulty; demonstrable individual contribution; not a copied tutorial masquerading as a project.

Pilot: 10 thoroughly validated kits for 50 students. Multiple students may choose the same problem but must independently build, test and defend solutions. Randomize constraints/data/test cases when suitable. Future expansion to a broader bank only after validating maintenance capacity.

## 8. Assessment and integrity

Separate two metrics:
1. **Assessment weighting target:** approximately 70% objective/automated criteria and 30% human-judgment criteria **where a valid rubric supports this split**. This does not mean 70% of students are automatically certified.
2. **Operational automation target:** at least 70% of routine assessment transactions processed automatically, measured separately.

- Assess all students' submitted artifacts against available objective checks.
- Non-coding projects: evidence + short demonstration; automated checks may validate completeness, formats and milestone presence, **not** automatically infer physical performance or innovation quality.
- AI allowed during project development and remote verification.
- No mandatory separate final challenge for everyone. Flagged cases and random audits (pilot planning rate 5–10% of otherwise satisfactory cases) receive a short, randomized remote practical challenge or live demonstration as appropriate.
- Flags are review triggers, not plagiarism verdicts. Faculty decide disputed or uncertain competencies and approve outcomes under policy.
- Statuses: `Competent`, `Needs Improvement`, `Faculty Review Required`; additional internal operational statuses permitted.
- When competency is unmet, provide targeted feedback and **14 calendar days** for one improvement/resubmission window. Recheck objective criteria; unresolved cases go to faculty review.
- Track model/test version, reviewer, reason, evidence, appeal and audit history. Allow fair accommodations and an appeal path.
- Pilot success is **verified competency**, not merely task completion or AI-generated reports.

## 9. Student engagement and rewards

- Skill Passport shows **both starting skill level/growth and final verified competencies**, with dates and evidence.
- Recognition based on demonstrated competence: project showcase, hackathon accelerator, industry feedback when available, incubation referral and optional advanced work.
- Avoid automatic badges for mere enrollment/attendance; no promises of placements or internships.
- Student club handles outreach, reminders, events and peer help; no grading authority.

## 10. Technology architecture

**Preferred architecture:** Moodle-first, modular extensions, no unnecessary new monolithic website.

- **Identity:** institutional SSO/Moodle integration when available; otherwise approved secure login. Respect institutional policies.
- **Frontend:** responsive, mobile-first student portal; accessible navigation and low-bandwidth operation.
- **Backend:** modular API for projects, enrollment, milestones, submissions, planner, assessment, passports, support, analytics and RBAC.
- **Database:** relational DB (e.g. PostgreSQL) with migrations, indexes, foreign keys, row-level authorization enforced in API.
- **Files:** private object storage or approved Moodle file storage; signed time-limited access, malware checks, size limits, retention policy.
- **Moodle adapter:** use supported Moodle web services/APIs where authorized; avoid direct database modification; idempotent sync with retries, error logging and reconciliation.
- **AI provider abstraction:** configurable model/vendor, structured outputs, rate limiting, budget caps, prompts/version logs with personal data minimized. AI creates suggestions, not autonomous final academic decisions.
- **Assessment runner:** separate isolated sandbox for untrusted student code; no execution on Moodle/web server; resource/time/network restrictions and job queues. **Do not ship code execution until security reviewed.**
- **Observability:** structured logs, health checks, error tracking, job metrics, backups and tested restoration.
- **Security:** HTTPS, CSRF/session protection, secure auth, least privilege, encryption, audit trails, secure secrets, data minimization, student privacy, breach response and explicit access control for sharing passports.
- **Accessibility:** responsive mobile UI, keyboard access, readable contrast, captions/alternatives for media, low-bandwidth modes.

### Suggested logical modules

`identity`, `users`, `cohorts`, `roadmaps`, `competencies`, `project_bank`, `project_enrollments`, `learning_plans`, `milestones`, `submissions`, `assessments`, `review_cases`, `skill_passports`, `support`, `events`, `analytics`, `integrations`, `audit`.

### Suggested data entities

`User`, `Role`, `RoleAssignment`, `Department`, `Cohort`, `Semester`, `Roadmap`, `RoadmapEnrollment`, `Competency`, `Rubric`, `ProjectKit`, `ProjectSource`, `ProjectKitReview`, `StudentProject`, `ProjectSwitchRequest`, `LearningPlan`, `LearningTask`, `Milestone`, `Submission`, `Artifact`, `AssessmentRun`, `AssessmentCriterionResult`, `ReviewCase`, `AuditSample`, `Appeal`, `ResubmissionWindow`, `SkillBaseline`, `CompetencyEvidence`, `CompetencyDecision`, `SkillPassport`, `SupportTicket`, `ClubAssignment`, `Event`, `Notification`, `IntegrationSyncJob`, `AuditLog`, `CostUsageRecord`.

Every student-facing entity must be scoped to its owner and cohort; permissions must be checked server-side. Use explicit versioning for rubrics, kits and AI-generated plans.

## 11. Core API capabilities (illustrative, not fixed contract)

- `GET /api/me/dashboard`
- `GET /api/projects?search=&domain=&roadmap=&difficulty=`
- `GET /api/projects/:id`
- `POST /api/student-projects` and `POST /api/student-projects/:id/switch-requests`
- `GET/POST /api/roadmap-enrollments`
- `GET/PATCH /api/student-projects/:id/learning-plan`
- `GET /api/student-projects/:id/milestones`
- `POST /api/milestones/:id/submissions`
- `GET /api/submissions/:id/feedback`
- `POST /api/reviews/:id/decision` (authorized faculty only)
- `POST /api/submissions/:id/resubmission-request`
- `GET /api/me/skill-passport`
- `GET /api/admin/analytics`
- `GET/POST /api/project-bank/reviews` (validator permissions)
- `POST /api/support-tickets`

Add pagination, validation, consistent errors, idempotency where relevant, audit logging and automated API tests.

## 12. Pilot rollout and acceptance criteria

**Preparation (4–6 weeks):** audit Moodle/IT capacity, provision roles, validate 10 kits, configure cohorts and milestones, implement MVP and test privacy/accessibility.  
**Pilot (16 weeks):** 50 Semester 3 AI/ML students, four milestones, collect evidence and operational metrics.  
**Review (2–3 weeks):** independent audit, workload/cost analysis, student feedback, continue/modify/stop decision.  
**Expansion:** ~150–200 students, then ~600 only after successful validation.

**Provisional pilot targets, not achieved results:**
- ≥85% milestone completion (some earlier discussions mentioned 80%; adopt 85% as working target pending steering approval).
- ≥75% students demonstrating verified competency.
- ≥70% routine assessment transactions automated.
- ≥80% functional individual projects.
- ≥95% agreement between sampled automated decisions and qualified human review.
- Track faculty/club hours, accessibility, support resolution, cost per student, baseline-to-final growth, security incidents and student satisfaction; define acceptable thresholds before pilot.

**Budget:** provisional **₹20,000 incremental pilot cash allowance** assuming existing Moodle, labs and staff. This is **not** a vendor quote and excludes staff time, new hosting, paid development, major integrations and security work. Recurring costs remain **TBD** pending infrastructure audit. Do not promise 600-student deployment at this cost.

## 13. Delivery phases for AI coding agent

### Phase A — Working MVP (pilot)
Build authenticated role-aware responsive UI; project bank browsing and draft/approval workflow; student project selection; four milestones and uploads; editable learning plan (initially rules/templates with optional AI suggestions); simple objective quizzes/checklists; faculty review queue; basic dashboard; exportable Skill Passport; notification system; audit log. Use mock Moodle integration until real credentials and permissions are supplied.

### Phase B — Validated automation
Implement secure code sandbox, randomized audit selection, remote challenge workflow, rubric-versioned assessment, support routing, review/appeal, analytics, real Moodle sync and robust AI personalization after security review.

### Phase C — Scale and partnerships
Expand roadmaps, sourcing workflow, industry contribution portal, hackathon events, external verification links, enhanced analytics, operational monitoring and cost controls.

## 14. Required engineering deliverables

1. Architecture decision record and deployment diagram.
2. Source repository with clear folder structure, setup instructions and `.env.example` (no secrets).
3. Database schema, migrations, seed data for 10 illustrative project kits and test users.
4. Responsive UI for all MVP roles with sample data and honest placeholders.
5. API documentation and RBAC permission matrix.
6. Unit, integration, authorization, accessibility and end-to-end tests.
7. Moodle integration adapter specification, test harness and sync error handling.
8. Operational runbook: backup/restore, monitoring, incident escalation, club handover and maintenance.
9. Security/privacy checklist and threat model, especially for uploads and code execution.
10. Pilot KPI dashboard, metric definitions and workload/cost logging.

## 15. Build instructions and non-negotiable acceptance tests

**Start by:** (a) reviewing requirements for contradictions, (b) proposing a minimal stack that works with institutional Moodle, (c) generating an implementation backlog, (d) building Phase A iteratively, and (e) showing working tests and a local demo before requesting production deployment.

**Must pass:**
- Student cannot access another student's private submissions or scores.
- Student club cannot approve competency or view confidential grading data.
- Project switch after Week 4 is blocked unless authorized exception exists.
- Any number of roadmap enrollments allowed without adding mandatory project count.
- Each student has at most one mandatory active project per semester; optional projects tracked separately.
- Planner edits never modify published milestone dates or required competencies.
- After two missed milestones, at-risk support workflow triggers; no punitive final outcome is auto-assigned.
- Resubmission window is 14 calendar days and preserves original submission/version history.
- Flagged assessments never automatically declare plagiarism or misconduct.
- Final competency requires authorized academic sign-off according to policy.
- Skill Passport distinguishes unverified participation, growth, and verified competencies.
- No untrusted student code executes on application or Moodle host.
- Moodle integration failures do not silently lose submissions or create duplicate records.
- Semester 8 has no mandatory Hub project or assessment.

## 16. Explicitly deferred decisions

- Final prolonged-inactivity consequence beyond reminders, support and faculty escalation.
- Verified recurring operating budget and any new procurement.
- Formal academic timetable/credit/mark mapping, subject to institutional approval.
- Exact institutional SSO, Moodle API permissions, hosting, privacy/retention policies and production deployment credentials.
- Final selection of all six career-roadmap titles and full discipline-specific rubric libraries; do not fabricate approvals.

**End state:** A sustainable, student-operated but academically governed Hub, with TIL accountable for platform operations, credible individual evidence of learning, and a staged route from 50-student pilot to institution-wide scale.

---

## Authoritative change control — 19 November 2026

**Priority:** This revision is authoritative over any conflicting older statement in this file or the other four package documents. Preserve compatible earlier requirements. Do not silently implement older behavior where it contradicts the decisions below. The framework is an institutional design pending approvals; implementation does not imply approval.

1. **Fixed tracks, not AI-generated roadmaps.** Exactly six centrally curated, published, versioned learning tracks: AI-assisted Software Development; Data Analytics & Machine Learning; Automation & AI Agents; Engineering & Applied Innovation; AI for Entrepreneurship & Business; AI for Creative Design & Digital Media. The first four names are working labels pending reconciliation with the institutional track register. Every published track has ordered or browseable modules, competency criteria, resources, tool mappings and practical exercises. Modules remain accessible in any order. No dynamic AI generation or routine student/faculty editing of official pathways.
2. **Foundation first.** At the beginning of each semester students complete a common self-paced AI foundation, then select a primary track. Foundation includes responsible use, prompting, verification, research, privacy, basic AI workflows and practical evidence. A student may change primary track at the start of a subsequent semester; earlier verified achievements persist.
3. **Practical AI tool training is compulsory.** Learn → practise → submit evidence → demonstrate proficiency → apply in project. Primarily self-paced tutorials and hands-on exercises; club offers peer support and faculty retain verification authority. A curated AI Tool Library is maintained by central approvers; suggested pilot size 20–25 tools, not an approved procurement list. Project kits recommend a few tools, and students may use justified alternatives subject to safety, licensing and equivalent competency.
4. **Project cycle.** One independently verifiable project per semester in Semesters 3–7; Semester 8 is internship-only. Common five-level rubric considers problem complexity, independence, integration, validation and real-world usefulness. Minimum levels: Semester 3→1, 4→2, 5→3, 6→4, 7→5. Faculty approve project levels; TIL checks cross-track consistency. Students switching tracks may take beginner modules while meeting the current semester project level.
5. **Two hackathons each semester.** Mid-semester developmental event and end-semester final event; meaningful AI tool use and evidence are mandatory in both. Normally use the same semester project to avoid additional compulsory workload. Support creative and entrepreneurial outputs without mandatory coding.
6. **Domain-inclusive outcomes.** Entrepreneurship projects may validate markets, prototypes, feasibility and customers, with optional incubation/startup/freelance progression. Creative projects may include branding, design, video and campaigns. Use domain-specific evidence within the shared five-level difficulty framework.
7. **Skill Passport plus AI Tool Passport.** Track verified competencies, project evidence, tool categories, named tools, claimed use versus demonstrated proficiency, and history across track changes. Students and club cannot certify themselves.
8. **Governance and safeguards.** TIL oversees standards/platform, departmental faculty validate projects and competencies, club supports peer learning and events, IT supports technical operations, and authorized management controls policy/budget. AI and GitHub reuse permitted with attribution, licenses, independent contribution, demonstrations and selective audit. Similarity flags do not prove cheating.
9. **Pilot status.** Pilot with approximately 50 students and a 90-minute weekly session embedded in existing approved structures where possible. Time allocation, accessibility, faculty load, budget and assessment reliability require validation. ₹20,000 is a provisional allowance, not a verified budget. Prolonged inactivity policy and recurring costs remain deferred.
10. **No guesswork.** Unapproved exact module lists, real project inventory, tool licensing, production identity integrations, retention periods, score thresholds, costs and institutional academic policy are **TBD requiring explicit approval**. Do not fabricate operational records, credentials, metrics or approvals.

**Semester sequence (illustrative, subject to pilot):** Weeks 1–2 foundation; Week 3 track selection; Weeks 4–5 tool training; Week 6 project selection; Weeks 7–12 project development with mid-semester hackathon; Weeks 13–14 testing; Weeks 15–16 final hackathon and verified demonstration. Earlier document rules that force final project selection in Week 4 conflict with this illustrative timeline and require an approved calendar decision.


### Product behavior and acceptance additions
- Public website: accessible home, student journey, six track directory, fixed module catalog, AI Tool Library, project bank, hackathon information, governance and clear pilot status.
- Authenticated student: foundation completion, track choice/switch window, module exercise submission, project workspace, milestones, tool-use evidence, hackathon submissions, Skill and Tool Passports.
- Faculty: project-kit and level approval, competency verification, random audit, exceptions and appeals. Club: draft projects, peer-support and event logistics without private academic access.
- Admin: central publish/version/retire operations for tracks, modules, tools, competency mappings and project kits, with effective dates, approval and audit history.
- Every view must distinguish `draft`, `pending_approval`, `published`, `retired` and verified vs self-reported data. Never imply real-time functionality in a static prototype.
- Acceptance: reject unauthorized pathway edits, preserve past passports on track switch, enforce semester minimum project level, and require meaningful AI-use evidence for both hackathons.

