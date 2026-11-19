# AI Innovation Hub — Development, Testing and Deployment Plan
**Version:** 1.0 | **Date:** 18 November 2026 | **Purpose:** Implementation instructions for an AI coding agent and institutional technical team

## 1. Execution principles
Read the website build specification, database/API contract and UI/UX spec in that order. Build **a secure, working pilot MVP** rather than a polished mockup with nonfunctional buttons. Never claim Moodle, AI tutor, code execution, or academic verification works without tested implementation. All unknown approvals and credentials stay TBD. Keep TIL as platform owner with IT security support and faculty as final academic authority.

## 2. Suggested stack (proposal, not mandatory)
- Frontend: TypeScript + React/Next.js or institution-approved equivalent; accessible component library.
- Backend: TypeScript (NestJS/Next API) or Python (FastAPI) with OpenAPI generation.
- Database: PostgreSQL with migration tool; background jobs via approved queue if needed.
- File storage: institution-approved private object storage or Moodle file API; antivirus scan and signed access.
- Auth: institutional SSO/Moodle integration when available; local dev auth only for sandbox, no production default passwords.
- Moodle: supported web services with integration adapter and reconciliation; no direct database writes.
- AI: vendor-agnostic interface, optional in MVP; structured suggestions with user approval, usage budgets and redaction.
- Code grading: **disabled** until isolated runner/security review; never execute student uploads in application host.

## 3. Phases and definition of done
### Phase 0 — Discovery and security gate (1–2 weeks)
Inventory Moodle version/API availability, hosting, SSO, labs, network, data policy, IT support, approval chain. Decide hosting/stack, threat model, backup owner, project kit ownership and minimum viable reporting. Deliver architecture decision record, risk register, API integration feasibility note, estimate of staff-hours and recurring costs. **Gate:** signed-off pilot scope; do not claim ₹20,000 is a complete development budget.

### Phase 1 — Core MVP (3–5 weeks; indicative)
Implement migrations/seed data, RBAC, onboarding, all-project browsing, 10 draft kits with approval workflow, single mandatory project selection, four milestones, file submissions, editable four-week learning plan (rule-based fallback), notifications, basic objective checklists, faculty review queue, baseline/verified Skill Passport and TIL dashboard. Include student-club non-sensitive task board. Build functional UI connected to real development database, not hard-coded success screens. **Gate:** all critical authorization and workflow tests pass.

### Phase 2 — Pilot hardening (1–2 weeks; indicative)
Test 50 concurrent student accounts, backup restoration, upload failure recovery, accessibility, audit logs, notifications, source attribution and review/appeal workflow. Run faculty calibration for rubrics and non-coding demonstrations. If Moodle API access exists, enable controlled integration with idempotent retries; otherwise use clearly labeled manual CSV import/export. **Gate:** pilot readiness sign-off by TIL, academic reviewer and IT.

### Phase 3 — One-semester pilot (16 weeks)
Enroll 50 Semester 3 AI/ML students; four monthly milestones; monitor support tickets, student growth, competency decisions, automated transactions, review hours, costs and incidents. Run 5–10% random audit proposal on satisfactory submissions and review flagged cases. No automatic misconduct accusations or AI-only final certification. Track AI/model versions if used.

### Phase 4 — Evaluation (2–3 weeks)
Evaluate targets: ≥85% milestone completion; ≥75% verified competency; ≥70% routine assessment transactions automated; ≥80% functional individual projects; ≥95% sampled agreement with human audit. Report denominator, sample size, confidence limitations and adverse events. Compare baseline to final competency. Determine continue/modify/stop and resourcing needs before 150–200 student expansion; 600 only after additional validation.

### Phase 5 — Optional scale features
Secure sandboxed code runner, richer randomized remote challenge, AI-personalized planning, full Moodle sync, industry contribution portal, advanced analytics, and partner workflows. Each needs separate cost/security validation.

## 4. Ordered engineering backlog
**P0 (must-have):** migrations; auth and RBAC; project bank; project selection; milestone calendar; private evidence uploads; objective checklist feedback; faculty review and final decisions; 14-day resubmission; Skill Passport; audit logs; notifications; basic analytics; backups; accessibility.

**P1 (pilot improvement):** approval/versioning of kits; automated at-risk detection after two missed milestones; audit sampling; support ticket escalation; cost/staff-hour tracking; Moodle API adapter; export/import fallback; club handover board.

**P2 (after gates):** secure code grading; AI tutor; adaptive rolling planner; advanced cross-roadmap evidence mapping; external partner intake; events/incubation features.

## 5. Automated test matrix
| ID | Scenario | Expected result |
|---|---|---|
| AUTH-01 | Student requests another student's evidence | Denied, logged; no data leak |
| AUTH-02 | Club member attempts faculty decision | 403; decision unchanged |
| AUTH-03 | Project editor tries to self-publish unapproved kit | Blocked |
| PROJ-01 | Student joins 4 roadmaps | Allowed; still one mandatory project |
| PROJ-02 | Student selects second mandatory project in same cohort | 409 conflict |
| PROJ-03 | Switch within Weeks 1–4 | Allowed with versioned history |
| PROJ-04 | Switch after Week 4 without approved exception | Blocked |
| PLAN-01 | Student edits learning resource | Saved; milestone/rubric unchanged |
| PLAN-02 | AI proposes weaker competency | Rejected by constraints validator |
| SUB-01 | Upload interrupted/retried | No duplicate submission or lost data |
| SUB-02 | Malicious or unsupported file | Quarantined/rejected |
| ASMT-01 | AI assessment flags anomaly | Review created, no misconduct verdict |
| ASMT-02 | Non-coding project lacks physical validation | No unsupported automated certification |
| ASMT-03 | Faculty signs off verified competency | Audit trail with rubric and evidence |
| ASMT-04 | Needs Improvement status | One 14-calendar-day resubmission window |
| ASMT-05 | 5–10% audit sample | Reproducible selection and recorded denominator |
| RISK-01 | First missed milestone | Reminder only |
| RISK-02 | Second missed milestone | At Risk recovery plan, no auto-failure |
| PASS-01 | Passport shared by default | Not public |
| PASS-02 | Share link revoked | Immediately inaccessible |
| MOOD-01 | Sync retried after timeout | Idempotent; no duplicate records |
| MOOD-02 | Moodle unavailable | Local data retained; retry/reconciliation visible |
| SEC-01 | Student uploads executable code | Never executed on web/Moodle host |
| SEM-01 | Semester 8 student | No mandatory Hub activity |

Add unit tests for business rules; API integration tests with ephemeral database; end-to-end browser tests for critical journeys; load tests for 50 students and projected 600; accessibility audits; penetration review before production.

## 6. Performance and reliability targets (proposed, validate)
- Pilot should support at least 50 active students with realistic upload traffic; design capacity test for 600 but don't imply proven readiness.
- Core pages target p95 response under 2 seconds under agreed load, excluding file transfer and AI generation; measure in staging.
- Never lose accepted submissions; show receipt ID and audit record. Queue/retry notifications and integrations.
- Backups must be encrypted and restore-tested; recovery point/time objectives require IT approval.
- Monitor error rates, queue depth, storage, AI spend, failed syncs, support backlog and unresolved reviews.

## 7. Data privacy, security and academic integrity gates
Threat-model role escalation, direct-object access, malicious files, prompt injection, leaked share links, untrusted code, and AI hallucinated judgments. Student data minimized in AI prompts. Consent/notice and retention policies require institutional/legal review; don't invent them. Separate dev/staging/production, no real student data in demos, rotate secrets, log sensitive admin actions. Human reviewers decide uncertain competence; evidence of AI use is not proof of misconduct.

## 8. Acceptance criteria for each release
A release is accepted only when: code is committed; migrations run cleanly and roll back; UI flows work with backend; tests and security checks pass; RBAC matrix is verified; error/empty states exist; documentation is updated; monitoring and rollback plan exist; TIL and authorized reviewers approve release. Mark unimplemented functions clearly and disable misleading buttons.

## 9. Deliverables for coding AI
Produce repository, README, `.env.example`, Docker/local development setup, migrations, seed scripts, OpenAPI spec, UI component library, test suites, threat model, deployment architecture, Moodle adapter/mocks, operations runbook, project-kit template, support procedures and pilot KPI dictionary. Provide a demo script for Student, Club Member, Faculty Assessor and TIL Administrator. Never embed production credentials.

## 10. Metrics dictionary
- **Verified competency rate:** distinct pilot students with authorized verified decision / eligible pilot students; report exclusions.
- **Milestone completion:** on-time or approved-window completed milestone submissions / expected milestone submissions; report both on-time and eventual completion.
- **Functional project rate:** individual projects meeting defined functionality criteria / eligible projects, including review methodology.
- **Routine automation rate:** completed routine assessment transactions processed automatically / total eligible routine assessment transactions; exclude manual judgments from denominator only if pre-defined.
- **Automated assessment weighting:** share of rubric points objectively testable; report separately from routine automation rate.
- **Audit agreement:** sampled automated determinations upheld by qualified human reviewers / determinations audited, with sample size.
- **Growth:** baseline-to-final change on a consistent competency scale; not interchangeable with final competence.
- **Cost per student:** actual incremental cash plus disclosed staff time valuation / participating students; separately report cash-only costs.

## 11. Known deferrals and change control
Recurring operating costs, prolonged inactivity consequences, final academic credit mapping, all six roadmap names, institutional SSO/Moodle API permissions, and data-retention terms remain open. Maintain an `OPEN_DECISIONS.md` log with owner, due date, rationale, and approved outcome. Do not silently fill gaps with invented policies. After pilot, seek separate approval for changes affecting students, assessment or personal data.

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


### Updated build order and tests
1. Reconcile all older roadmap/rolling-plan behavior against fixed centrally published tracks; remove student editing and dynamic AI-generation of official learning paths.
2. Implement catalog schema, publication/version history, six tracks, foundation and practical module evidence.
3. Implement student semester track selection, boundary switching and immutable prior competencies.
4. Implement project bank approval and shared five-level rubric with semester minimum and domain-specific validation.
5. Implement two hackathons and mandatory AI-tool use evidence, supporting creative/business artifacts.
6. Implement faculty verification, Tool Passport, Skill Passport, attribution and audit/appeals.
7. Pilot with 50 students; instrument workload, access, costs, completion, fairness, privacy and reliability; defer scale until validated.

Required tests: unauthorized club/student edits to curricula denied; published versions remain immutable; switching tracks preserves verified history; a lower-level project fails the semester minimum absent authorized exception; both hackathon entries reject missing AI-use evidence; self-reported tool use cannot become verified without faculty authorization; noncoding projects are accepted; faculty scope prevents cross-department data leakage; static demo never presents sample data as live.

