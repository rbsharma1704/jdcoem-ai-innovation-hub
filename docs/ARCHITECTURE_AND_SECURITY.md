# AI Innovation Hub — Architecture & Security Specification

## 1. Architectural Principles for Scalability & Maintainability
To ensure the system scales smoothly from the **50-student pilot** to **600+ students across departments** while remaining clean and maintainable:
- **Clean Layered Architecture:**
  - `Database Layer`: Relational schema with foreign keys, indexes, timestamps, soft-delete, and audit trail. Compatible with SQLite (development/testing) and PostgreSQL (production).
  - `Domain Model & Schemas`: Strict validation via Pydantic v2 schemas for all requests, responses, and event payloads.
  - `Service & Security Layer`: Centralized RBAC enforcement, scoped resource ownership checks, audit logging, and sanitize/quarantine handlers.
  - `API Layer`: Modular FastAPI routers adhering to REST conventions with consistent envelope `{ "data": ..., "meta": ... }` and error formats.
  - `UI Layer`: Lightweight, responsive mobile-first interface (WCAG 2.2 AA compliant, minimal external assets, zero heavy node runtime dependency) providing immediate visibility into all roles.
- **Stateless Web Tier:** All session/token state is verifiable server-side with zero sticky session requirement.
- **Fail-Safe Asynchronous Integrations:** External systems (Moodle, AI providers) are abstracted behind an adapter interface with exponential backoff, dead-letter queues, and reconciliation reports.

## 2. Role-Based Access Control (RBAC) Matrix

| Endpoint Group | Student | Club Member | Faculty Assessor | Dept Validator | TIL Admin | IT Security |
|---|---|---|---|---|---|---|
| Public Catalog (Tracks, Tools, Kits) | Read | Read | Read | Read | Read | Read |
| Foundation & Track Choice | Own | Own | Read (Assigned) | Read | Read | Read |
| Project Workspace & Evidence | Own | None | Read/Review (Assigned) | Read (Dept) | Read | Audit |
| Milestone Submissions | Own (Create) | None | Read (Assigned) | Read (Dept) | Read | Audit |
| Objective Checklist Evaluation | View Own | None | View (Assigned) | View (Dept) | View | Audit |
| Faculty Competency Sign-off | None | None | Create/Update | None | Audit | Audit |
| 14-day Resubmission & Appeals | Own (Appeal) | None | Review/Decide | Review | Supervise | Audit |
| Student Club Operations Board | None | Read/Write Tasks | None | None | Supervise | Audit |
| Project Kit Validation & Publish | None | Propose Draft | Review/Validate | Approve Kit | Publish/Retire | Audit |
| TIL Pilot Analytics & Moodle Status | None | None | Summary | Dept Metrics | Full Access | Audit/Logs |

## 3. Security Threat Model & Safeguards

1. **Insecure Direct Object Reference (IDOR):**
   - *Threat:* Student A accesses Student B's submissions or reviews by tampering with URL UUIDs.
   - *Safeguard:* Strict server-side ownership verification: `WHERE student_id = current_user.id` or user holds an authorized faculty/admin role.
2. **Untrusted Code Execution:**
   - *Threat:* Malicious script submitted as project deliverable executes on the host server.
   - *Safeguard:* **Zero execution on host.** Submissions are stored as passive static artifacts; checksums, MIME types, and size limits are verified. Execution runners remain disabled until an isolated sandbox environment is provisioned.
3. **Privilege Escalation:**
   - *Threat:* Club member attempts to view confidential assessment notes or certify competencies.
   - *Safeguard:* Hard server-side permission checks. Explicit refusal for club roles to read `/api/v1/reviews` or write `/api/v1/competency-decisions`.
4. **Data Integrity & Versioning:**
   - *Threat:* Master project kit or rubric edits overwrite historical student milestone assessments.
   - *Safeguard:* Immutable snapshotting of kit metadata, rubric version, and criteria at the time of project selection and submission.
5. **Passport Privacy & Share Link Exposure:**
   - *Threat:* Public crawls student profiles or unverified claims are portrayed as verified credentials.
   - *Safeguard:* Passports distinguish unverified participation from faculty-verified competence. Public sharing is opt-in, tokenized, time-limited, and instantly revocable.
