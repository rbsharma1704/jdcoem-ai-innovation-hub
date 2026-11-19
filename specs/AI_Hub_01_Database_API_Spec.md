# AI Innovation Hub — Database and API Contract
**Version:** 1.0 | **Date:** 18 November 2026 | **Status:** Proposed engineering contract, subject to institutional review

## 1. Scope and contract conventions
Read `AI_Innovation_Hub_Website_Build_Spec.md` first. This companion specifies a PostgreSQL-oriented data model and REST API for the **50-student MVP**. Do not mistake suggested implementation for approved institutional policy. All timestamps UTC in storage, ISO 8601 in APIs; display institution-local time. UUID primary keys; `created_at`, `updated_at`, optional `deleted_at` on mutable tables. Prefer explicit `academic_year`, `semester_number`, and institution-configured calendar dates. All mutations are authenticated, authorized, validated, audited, and transactional. Student identifiers and private evidence must not appear in public URLs or logs.

## 2. Identity and access
Roles: STUDENT, CLUB_MEMBER, CLUB_LEAD, HUB_COORDINATOR, PROJECT_EDITOR, DEPARTMENT_VALIDATOR, FACULTY_ASSESSOR, TIL_ADMIN, IT_SECURITY, ACADEMIC_AUTHORITY. Role assignments have `scope_type`, `scope_id`, `starts_at`, `ends_at`. A person may have multiple roles; privileges do not combine into unrestricted access. Student-club members may see only explicitly assigned non-sensitive support tasks. Academic decisions require faculty/authorized academic roles. Protect against insecure direct-object references by checking ownership and scopes on every resource access. Moodle/SSO identity mapping uses stable external IDs, never emails as immutable identity keys.

## 3. Relational model: essential tables
Use separate migrations and FK/index definitions. Below is a logical schema, not executable DDL.

| Table | Important fields and constraints |
|---|---|
| `users` | `id`, `institutional_id` UNIQUE, `display_name`, `email`, `status`, `moodle_user_id` nullable UNIQUE |
| `departments` | `id`, `name`, `code` UNIQUE |
| `role_assignments` | `id`, `user_id` FK, `role`, `scope_type`, `scope_id`, `starts_at`, `ends_at`; prevent overlapping duplicate grants |
| `cohorts` | `id`, `name`, `academic_year`, `semester_number` CHECK 3..8, `start_date`, `end_date`, `status` |
| `cohort_memberships` | `cohort_id`, `student_id`, `department_id`; UNIQUE(`cohort_id`,`student_id`) |
| `roadmaps` | `id`, `title`, `description`, `status`; names configurable, not pre-approved |
| `roadmap_enrollments` | `id`, `student_id`, `roadmap_id`, `cohort_id`, `joined_at`, `status`; multiple allowed |
| `competencies` | `id`, `roadmap_id` nullable, `semester_level`, `statement`, `version`, `status` |
| `rubrics` | `id`, `name`, `version`, `objective_weight`, `human_weight`, `approved_by`, `approved_at`, `status`; enforce weights total 100 where used |
| `rubric_criteria` | `id`, `rubric_id`, `criterion_key`, `description`, `max_points`, `assessment_mode`, `minimum_standard` |
| `project_sources` | `id`, `source_url`, `retrieved_at`, `license`, `license_review_status`, `attribution`, `privacy_classification` |
| `project_kits` | `id`, `title`, `problem`, `beneficiary`, `success_metric`, `difficulty`, `estimated_hours`, `source_id`, `version`, `status`, `approved_by`, `approved_at` |
| `project_kit_competencies` | `project_kit_id`, `competency_id`, `required_evidence`; composite UNIQUE |
| `project_kit_reviews` | `id`, `project_kit_id`, `reviewer_id`, `decision`, `comments`, `reviewed_at` |
| `student_projects` | `id`, `student_id`, `cohort_id`, `project_kit_id` nullable, `self_proposal_id` nullable, `mandatory`, `status`, `selected_at`, `locked_at`, `approved_exception_id` nullable; partial UNIQUE(`student_id`,`cohort_id`) WHERE `mandatory=true` AND active |
| `project_switch_requests` | `id`, `student_project_id`, `target_project_kit_id`, `reason`, `requested_at`, `decision`, `decided_by`, `decided_at`; after week 4 require approved exception |
| `learning_plans` | `id`, `student_project_id`, `version`, `period_start`, `period_end`, `generated_by`, `approved_constraints_snapshot`, `status` |
| `learning_tasks` | `id`, `plan_id`, `title`, `description`, `resource_url`, `due_date`, `sort_order`, `is_optional`, `status`; students may edit activities, not locked milestones |
| `milestones` | `id`, `cohort_id`, `number` CHECK 1..4, `due_at`, `requirements_version`; UNIQUE(`cohort_id`,`number`) |
| `submissions` | `id`, `student_project_id`, `milestone_id`, `attempt_number`, `submitted_at`, `status`, `summary`; immutable history per attempt |
| `artifacts` | `id`, `submission_id`, `storage_key`, `mime_type`, `byte_size`, `sha256`, `scan_status`, `visibility`; never expose raw storage key publicly |
| `assessment_runs` | `id`, `submission_id`, `rubric_id`, `runner_version`, `status`, `started_at`, `finished_at`, `objective_score`, `error_code` |
| `criterion_results` | `id`, `assessment_run_id`, `rubric_criterion_id`, `result`, `score`, `evidence_ref`, `explanation` |
| `review_cases` | `id`, `student_project_id`, `submission_id`, `trigger_type`, `status`, `assigned_reviewer_id`, `opened_at`, `resolved_at` |
| `audit_samples` | `id`, `cohort_id`, `student_project_id`, `sampling_batch`, `sampled_at`, `sampling_method`, `status` |
| `competency_decisions` | `id`, `student_project_id`, `competency_id`, `decision` ENUM competent/needs_improvement/faculty_review_required, `decided_by`, `evidence_snapshot`, `rubric_version`, `decided_at`; faculty authorization required for final verification |
| `resubmission_windows` | `id`, `student_project_id`, `opened_at`, `closes_at` (14 calendar days), `reason`, `status` |
| `appeals` | `id`, `decision_id`, `student_id`, `reason`, `status`, `reviewer_id`, `resolution`, `resolved_at` |
| `skill_baselines` | `id`, `student_id`, `competency_id`, `measured_at`, `method`, `result`, `evidence_ref` |
| `skill_passports` | `id`, `student_id`, `issued_at`, `version`, `share_token_hash` nullable, `share_expires_at`, `share_revoked_at` |
| `support_tickets` | `id`, `requester_id`, `category`, `assigned_team`, `priority`, `status`, `resolution` |
| `club_assignments` | `id`, `student_id`, `team`, `role`, `term_start`, `term_end`, `handover_doc_id` nullable |
| `events` | `id`, `title`, `event_type`, `starts_at`, `status` |
| `notifications` | `id`, `recipient_id`, `type`, `payload`, `sent_at`, `read_at`, `delivery_status` |
| `integration_jobs` | `id`, `provider`, `external_key`, `operation`, `payload_hash`, `status`, `attempts`, `last_error`; idempotent sync |
| `cost_usage_records` | `id`, `service`, `cohort_id`, `usage_units`, `estimated_cost_inr`, `recorded_at` |
| `audit_logs` | `id`, `actor_id`, `action`, `resource_type`, `resource_id`, `before_hash`, `after_hash`, `occurred_at`, `request_id`; append-only and restricted |

### Data integrity and retention
- Foreign keys with intentional delete behavior; prefer soft-deletion for academic records and preserve appeals/evidence per approved retention policy.
- Index common queries: `(student_id,cohort_id)`, `(cohort_id,status)`, `(project_kit_id,status)`, `(milestone_id,submitted_at)`, `(assigned_reviewer_id,status)`, `(occurred_at)`.
- Immutable versions for published project kits, rubrics, submissions and competency decisions; corrections create new version/event.
- Keep source attribution/license and approval snapshot with each assigned project; changes to master kits must not silently rewrite historical assignments.
- Encrypt sensitive data in transit and at rest. Keep backups, retention, and public sharing policies configurable pending institutional approval.

## 4. API contract
Base path `/api/v1`. JSON requests/responses. Response envelope: `{ "data": ..., "meta": ... }`; errors: `{ "error": { "code": "...", "message": "...", "request_id": "...", "details": [...] } }`. Cursor pagination; documented filtering and sorting; `Idempotency-Key` for submissions, enrollments, and sync mutations. Return 401 unauthenticated, 403 forbidden, 404 when resource should not be disclosed, 409 state conflict, 422 invalid payload, 429 rate-limited. Use CSRF protection for cookie-based auth.

| Method / path | Authorization | Purpose |
|---|---|---|
| `GET /me` | Authenticated | Profile and effective roles |
| `GET /me/dashboard` | Student | Own progress and alerts |
| `GET /projects` | Authenticated | Published kits; filters `q`, `domain`, `roadmap_id`, `difficulty`, `cursor` |
| `GET /projects/{id}` | Authenticated | Published kit, source, approved rubric and milestones |
| `POST /project-proposals` | Student | Draft self-proposed problem; pending validation |
| `POST /student-projects` | Student | Select one mandatory project for active cohort |
| `POST /student-projects/{id}/switch-requests` | Owner | Request switch; enforce week-4 cutoff/exception |
| `GET /roadmaps` | Authenticated | Browse all roadmaps |
| `POST /roadmap-enrollments` | Student | Join any roadmap, no mandatory-project duplication |
| `GET /student-projects/{id}/learning-plan` | Owner/authorized reviewer | Current rolling four-week plan |
| `PATCH /learning-plans/{id}/tasks` | Owner | Edit optional tasks/resources, not fixed milestones/rubric |
| `POST /learning-plans/{id}/regenerate` | Owner | AI or rules-generated suggestion, versioned and budgeted |
| `GET /student-projects/{id}/milestones` | Owner/authorized reviewer | Requirements and due dates |
| `POST /milestones/{id}/submissions` | Owner | Create immutable attempt with upload references |
| `POST /uploads/initiate` | Owner | Obtain time-limited scoped upload URL, validate limits |
| `POST /uploads/{id}/complete` | Owner | Confirm checksum and malware-scan status |
| `GET /submissions/{id}/feedback` | Owner/authorized reviewer | Objective checks and feedback |
| `GET /review-cases` | Faculty/HUB scoped | Assigned flagged/audited cases |
| `POST /review-cases/{id}/decisions` | Faculty assessor | Record review with rubric and evidence |
| `POST /competency-decisions` | Authorized faculty | Final competency verification |
| `POST /resubmission-windows` | Authorized workflow | Open 14-day window, preserve history |
| `POST /appeals` | Owner | Appeal decision |
| `GET /me/skill-passport` | Student | Baseline, growth, verified outcomes |
| `POST /me/skill-passport/share` | Student | Time-limited opt-in share link |
| `DELETE /me/skill-passport/share` | Student | Revoke link |
| `GET /operations/analytics` | Authorized coordinator/authority | Aggregated, minimum-necessary metrics |
| `POST /project-kits` | Editor | Create draft kit |
| `POST /project-kits/{id}/reviews` | Department validator | Validate or request revision |
| `POST /project-kits/{id}/publish` | Authorized publisher | Publish only approved kit |
| `POST /support-tickets` | Authenticated | Submit help request |
| `GET /club/tasks` | Club member | Non-sensitive assigned tasks only |
| `GET /integrations/moodle/status` | Admin | Sync health, not credentials |

### Representative request/response
```json
POST /api/v1/student-projects
{"cohort_id":"<uuid>","project_kit_id":"<uuid>","mandatory":true}

201 Created
{"data":{"id":"<uuid>","status":"active","selection_locked_at":"<ISO-8601>","project_kit_version":1}}
```
UUID/time placeholders are examples, not actual values. For `POST /competency-decisions`, require evidence references, criterion results, rubric version, explicit authorized decision maker and reason; reject AI-only final decisions.

## 5. Events and scheduled workflows
- `MilestoneDue`: check submissions; first missed milestone sends reminder, second marks At Risk and creates recovery guidance; no auto-failure.
- `SubmissionReceived`: verify ownership/file scan; queue objective checks; publish feedback; open review if checks uncertain.
- `AuditSampling`: sample 5–10% of otherwise satisfactory cases (pilot proposal), log random seed/batch; avoid sampling bias.
- `NeedsImprovement`: create one 14-calendar-day improvement window; recheck on resubmission; unresolved cases to faculty.
- `PlanRefresh`: generate draft weekly updates within rolling four-week horizon; never alter locked outcomes/deadlines.
- `MoodleSync`: outbound/inbound API adapter with idempotency, retries, dead-letter queue, reconciliation report; no direct Moodle DB writes.
- `PassportPublish`: show growth and verified competency distinctly; public sharing only by student opt-in and revocable token.

## 6. Security and negative tests
Students cannot enumerate peers' submissions; club members cannot view confidential assessments; unauthorized users cannot approve project kits or competencies; project changes after week four need approved exception; all uploads checked and private; AI prompts strip unnecessary personal data; never run submitted code in the web or Moodle process. For non-coding/physical projects, automated checks establish evidence completeness only; qualified humans validate technical claims. Provide tests for concurrency (two project selections), stale rubric versions, retries, appeals, time zone boundaries and revoked sharing links.

## 7. Open integration questions
Institutional SSO method, Moodle web-service permissions, production hosting, storage quotas, data retention, consent language, six final roadmap names, and the detailed cost baseline are **TBD**. Implement adapters/interfaces and local mocks; do not invent credentials, policies, or production integrations.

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


### Required database and API extensions (design contract, not migration SQL)
Suggested entities with stable IDs and audit metadata:
- `tracks(id, name, status, version, effective_from, approved_by)`; `track_modules(track_id, module_id, display_order)`; `modules(id, version, title, instructions, exercise, evidence_requirements, status)`.
- `tool_catalog(id, name, category, license_status, privacy_review_status, version, status)`; `module_tools(module_id, tool_id, purpose)`; `competencies(id, rubric_version, domain, verification_criteria)`; `module_competencies`.
- `foundation_attempts(student_id, semester_id, module_version, evidence_id, verified_status)`; `student_track_selections(student_id, semester_id, track_id, selected_at, status)` with one active primary track per semester.
- `project_kits(id, track_id, difficulty_level, rubric_version, status, approved_by)`; `project_tool_recommendations`; `project_assignments(student_id, semester_id, project_id)`; `milestone_evidence`; `tool_use_evidence(student_id, project_id, tool_id, activity, artifact_ref, verification_status)`.
- `hackathons(id, semester_id, kind, status)` with `kind` restricted to `mini` or `final`; `hackathon_entries` and `hackathon_ai_evidence` linked to student, project, tool and demonstrable use.
- `competency_verifications(student_id, competency_id, project_id, verifier_id, status, verified_at)`; `passport_entries` as immutable references to verified evidence; `approval_events`, `audit_events`, `appeals`.
- Add foreign keys, unique constraints for per-semester selections and event participation, authorization scoping, idempotency keys, and immutable evidence/version references. Retention periods TBD policy approval.

Proposed endpoints (versioned, authorization enforced):
`GET /tracks`, `GET /tracks/{id}/modules`, `POST /student/track-selection`, `GET /foundation`, `POST /foundation/evidence`, `GET /tools`, `GET /projects`, `POST /projects/{id}/request-approval`, `POST /projects/{id}/difficulty-review`, `POST /module-evidence`, `GET /hackathons`, `POST /hackathons/{id}/entries`, `POST /hackathons/{id}/ai-evidence`, `GET /passport/me`, `POST /faculty/competencies/{id}/verify`, `POST /admin/catalog/{type}/publish`.
Define schemas, validation, state transitions, errors, permissions, concurrency and audit logs before coding. No self-certification; publishing requires authorized role and version control.

