# AI Innovation Hub — UI/UX and Screen Flow Specification
**Version:** 1.0 | **Date:** 18 November 2026 | **Audience:** UI designer, frontend engineer, AI coding assistant

## 1. Design objective
Create a credible, modern, **mobile-first** institutional platform that makes independent project work straightforward. The experience should be supportive, not a surveillance dashboard. Reuse institutional branding only when provided; otherwise use neutral accessible defaults. Do not fabricate institutional logos, endorsements, results or real student data. MVP must work well on Android phones and desktop browsers, with low bandwidth and keyboard accessibility.

## 2. Navigation by role
**Student:** Home · Explore Projects · My Project · Learning Plan · Roadmaps · Skill Passport · Help · Events.
**Student Club:** Club Tasks · Problem Leads · Peer Support · Events · Handover.
**Faculty/Validator:** Review Queue · Project Kit Approvals · Assigned Students · Reports.
**TIL/Operations:** Cohorts · Milestones · Project Bank · Support Queue · Analytics · Integrations · Audit.
Never expose menu items without authorization, but also enforce permissions server-side.

## 3. Visual language and accessibility
- Clean academic-product aesthetic; readable typography, restrained accent color, generous whitespace, consistent 8px spacing scale.
- Status is always conveyed by words **and** color/icon: On Track, Reminder, At Risk, Needs Improvement, Faculty Review Required, Competent.
- Minimum touch target around 44×44px; clear focus rings, meaningful labels, keyboard and screen-reader support; WCAG 2.2 AA as implementation target.
- Responsive: single-column phone layouts; tablet/desktop multi-column; tables collapse into accessible cards or scroll with visible headers.
- Empty/loading/error states for every page; no false completion claims. Use skeletons for slow fetches; retry with retained form data.
- Mobile uploads support camera, files and links; show progress, limits, privacy, virus-scan state and retry.
- Keep long project rubrics collapsible, with an accessible full view. Low-bandwidth mode reduces imagery and disables nonessential animation.

## 4. Student screens and acceptance details
### A. Login and onboarding
Institutional sign-in when authorized; otherwise approved local development auth. Show semester/cohort, interests, optional accessibility preferences and privacy notice. Ask for only essential data. **Never** force a single career roadmap.

### B. Student Home
Top: current project title, milestone progress (1/4–4/4), next deadline, actionable next task. Secondary: current rolling plan, skill growth preview, support shortcut. Two missed milestones show **At Risk** with recovery link; do not shame or publicly rank students. Empty state: browse Project Bank.

### C. Explore All Projects
Search, filters (domain, roadmap, difficulty, problem type, free tools, available data, estimated effort), saved filters and accessible list/card toggle. Show every published project across disciplines; personalized suggestions may be displayed first but **never hide** other projects. Each card: title, problem category, difficulty, beneficiary, prerequisites, estimated scope, source and licensing status. Allow same kit for multiple independent students.

### D. Project Detail
Hero: clear problem and beneficiary. Sections: success criteria, tools/materials, prerequisites, data/source rights, four milestones, assessment criteria, accessibility alternatives and optional stretch goals. Primary action: `Choose this project` during selection window. After Week 4 show disabled switching with reason and `Request exception` path.

### E. My Project Workspace
Tabs: Overview · Work Log · Evidence · Milestones · Feedback. Weekly 90-minute college sessions are dedicated to project work; home work optional. Submission forms show required evidence, permitted file types, status and last successful upload. Immutable version history. No peer-submission visibility.

### F. Rolling Learning Plan
Four-week timeline with editable learning activities, drag/reorder or move controls, resource links and `Suggest next steps`. Display **locked** milestone dates and competency targets separately. Student can edit, delete and add activities but cannot edit required outcomes. Regeneration shows changes before acceptance; provide undo/version history.

### G. Roadmap Explorer
Unlimited enrollment, easy search and cross-roadmap exploration. Distinguish `Exploring`, `Enrolled`, and `Verified competencies`; joining a roadmap does not create a second mandatory project. Show prerequisite gaps without blocking exploration.

### H. Assessment and Feedback
Clearly separate `Automated objective checks`, `Faculty review`, and `Final competency status`. Explain why a submission was flagged without accusations. If Needs Improvement, show specific next actions and the 14-day resubmission deadline. Randomly audited students see a fair explanation and a remote AI-permitted challenge/demo option. Appeal workflow accessible.

### I. Skill Passport
Sections: starting skill baseline, measured growth, verified competencies, five-semester project timeline, evidence links and dates. Labels distinguish unverified work from faculty-approved verification. Share link is **off by default**, expires, and can be revoked. Provide printable/exportable view only with privacy-safe fields.

### J. Help and Events
Searchable FAQs, ticket creation, AI tutor with disclosure that suggestions may be wrong, and human escalation. Events/showcases/hackathons optional. Avoid promises of internships or placement outcomes.

## 5. Faculty, club and management screens
### Faculty Review Queue
Filters by cohort, department, project type, status and due date. Each case: evidence, rubric/version, automated checks, student explanation, history, review actions, appeal status. Faculty must explicitly confirm final competency; AI cannot press the approval action.

### Project Bank Editor and Validator
Draft → Validation → Published → Archived. Source URL, attribution, license check, real-world beneficiary, scope estimate, competency mapping, objective/human rubric, approval checklist and reviewer comments. Editors cannot self-publish without authorized validation.

### Student Club Console
Task board for Project Bank sourcing, technical support, student guidance, events, and annual handover. No confidential student grades, private evidence or disciplinary information. Club members can raise issues, not decide assessments.

### TIL Operations Dashboard
Pilot KPIs: 50 enrollment target, milestone completion, verified competency, functional projects, routine automation, audit agreement, support tickets, staff hours, estimated costs. Label all targets as **proposed** until measured. Drilldowns permission-scoped. Provide export of anonymized aggregate reports.

### System Administration
Users/roles, cohorts, semester calendar, integration health, notification templates, backup status, audit trails. Sensitive operations require explicit confirmation and logging.

## 6. Core user journeys
**Project choice:** Student signs in → browses all projects → opens detail → selects → confirms one mandatory project → workspace created → four-week learning plan generated. If later than Week 4, exception approval required.

**Milestone submission:** Workspace → requirements → upload/link evidence → scan/validation → submit → receipt → objective checks → feedback → faculty queue only if flagged or audited.

**Competency recovery:** Needs Improvement → actionable feedback → 14-day deadline → student revises → recheck → if unresolved, Faculty Review Required.

**Project bank publication:** Club/editor proposes online source → faculty validates real-world need, licensing, feasibility and rubric → authorized publication → visible to all students.

**Passport share:** Student reviews baseline/growth/verification → enables time-limited link → previews public view → revokes whenever desired.

## 7. Design components
Reusable `AppShell`, `RoleNav`, `ProjectCard`, `ProjectFilters`, `MilestoneStepper`, `LearningTaskEditor`, `EvidenceUploader`, `AssessmentResult`, `StatusPill`, `ReviewPanel`, `SkillGrowthChart`, `PassportPreview`, `SupportTicketForm`, `ConfirmationDialog`, `AuditTimeline`, `EmptyState`, `ErrorState`.

## 8. Prototype data and acceptance
Seed fictitious students, 10 **illustrative** pilot kits, four milestones, sample rubric and sample flags. Mark demo analytics `Sample data` and never show fabricated achieved success rates. Test phone widths 360px and 412px, tablet and desktop; keyboard-only navigation; screen readers; slow network; upload errors; expired sessions; empty results; permission denied. No production UI claims without connected, tested services.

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


### Updated information architecture and interface requirements
Use a plain white background, conventional readable typography, restrained accent, clear hierarchy and minimal diagrams. Responsive and keyboard-accessible.
- Public navigation: Home | Student Journey | Six Tracks | AI Tool Library | Project Bank | Hackathons | Skill Passport | Operations.
- Student dashboard: foundation progress → track selection → self-paced modules → practical evidence → project milestones → hackathon evidence → verified passport.
- Track screen: centrally published version, module cards, skill criteria, tool mappings, resources, practice instructions; jump to any module. No edit official pathway control.
- Tool screen: capability/category, access/licensing status, associated competencies, suggested practice, approved alternatives.
- Project screen: faculty-approved level, common rubric, domain criteria, scope, deliverables, tools, milestones, evidence and attribution.
- Hackathon screen: both events, submission checklist requiring AI-tool evidence and personal contribution; accessibility for noncoding submissions.
- Passport screen: distinguish claimed tool use from faculty-verified proficiency; preserve history across track changes.
- Faculty and operations: approval queues, central catalogue publishing, audit history, student club role restrictions and pilot metrics.
- Explicit empty/loading/error states; no invented student records, live availability, approvals, budgets or credentials.

