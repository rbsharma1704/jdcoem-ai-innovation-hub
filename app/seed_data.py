"""
Seed data generator for the AI Innovation Hub.
Populates standard departments, cohorts, 6 fixed tracks, 24 tools, 10 project kits,
milestones, hackathons, and demo users across all RBAC roles.
"""
from datetime import datetime, timedelta
from app.database import SessionLocal, Base, engine
from app.models import (
    Department, User, RoleAssignment, Cohort, Track, Module, ToolCatalog,
    ProjectKit, Milestone, Hackathon, ClubTask, MoodleSyncJob, CostUsageRecord
)
from app.security import (
    ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD, ROLE_HUB_COORDINATOR,
    ROLE_PROJECT_EDITOR, ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR,
    ROLE_HOD, ROLE_TIL_ADMIN, ROLE_IT_SECURITY, ROLE_ACADEMIC_AUTHORITY
)

def seed_database(db=None):
    close_db = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        close_db = True

    # Check if already seeded
    if db.query(User).first():
        print("Database already contains data, skipping seed.")
        if close_db:
            db.close()
        return

    print("Seeding database with comprehensive pilot data...")

    # 1. Departments
    dept_cs = Department(id="dept-cs-01", name="Computer Science & Engineering", code="CSE")
    dept_ai = Department(id="dept-ai-01", name="Artificial Intelligence & Data Science", code="AIDS")
    dept_ec = Department(id="dept-ec-01", name="Electronics & Communication Engineering", code="ECE")
    dept_me = Department(id="dept-me-01", name="Mechanical Engineering", code="MECH")
    dept_mg = Department(id="dept-mg-01", name="Management & Entrepreneurship", code="MGMT")
    db.add_all([dept_cs, dept_ai, dept_ec, dept_me, dept_mg])
    db.commit()

    # 2. Cohorts
    now = datetime.utcnow()
    cohort_sem3 = Cohort(
        id="cohort-sem3-pilot",
        name="Semester 3 AI/ML (Pilot 50)",
        academic_year="2026-2027",
        semester_number=3,
        start_date=now - timedelta(days=20),
        end_date=now + timedelta(days=92),
        selection_cutoff_date=now + timedelta(days=22), # Still open for selection
        min_difficulty_level=1,
        status="active"
    )
    cohort_sem4 = Cohort(
        id="cohort-sem4-pilot",
        name="Semester 4 Core Engineering",
        academic_year="2026-2027",
        semester_number=4,
        start_date=now - timedelta(days=40),
        end_date=now + timedelta(days=72),
        selection_cutoff_date=now - timedelta(days=12), # Locked selection
        min_difficulty_level=2,
        status="active"
    )
    cohort_sem8 = Cohort(
        id="cohort-sem8-internship",
        name="Semester 8 Capstone & Internship",
        academic_year="2026-2027",
        semester_number=8,
        start_date=now - timedelta(days=20),
        end_date=now + timedelta(days=92),
        selection_cutoff_date=now,
        min_difficulty_level=5,
        status="active"
    )
    db.add_all([cohort_sem3, cohort_sem4, cohort_sem8])
    db.commit()

    # 3. Users and Roles
    users_data = [
        # Students
        ("usr-std-01", "STU2026001", "Arun Kumar", "arun.kumar@jdcoem.ac.in", dept_ai.id, [ROLE_STUDENT]),
        ("usr-std-02", "STU2026002", "Priya Sharma", "priya.sharma@jdcoem.ac.in", dept_ai.id, [ROLE_STUDENT]),
        ("usr-std-03", "STU2026003", "Rahul Varma", "rahul.varma@jdcoem.ac.in", dept_ec.id, [ROLE_STUDENT]),
        ("usr-std-sem8", "STU2026088", "Kavya Sen", "kavya.sen@jdcoem.ac.in", dept_cs.id, [ROLE_STUDENT]),
        
        # Student Club
        ("usr-clb-01", "CLB2026010", "Vikram Patel", "vikram.patel@jdcoem.ac.in", dept_cs.id, [ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD]),
        ("usr-clb-02", "CLB2026011", "Ananya Roy", "ananya.roy@jdcoem.ac.in", dept_ai.id, [ROLE_STUDENT, ROLE_CLUB_MEMBER]),
        
        # Staff & Faculty
        ("usr-edt-01", "EDT2026001", "Dr. Rajesh Iyer", "rajesh.iyer@jdcoem.ac.in", dept_cs.id, [ROLE_PROJECT_EDITOR]),
        ("usr-val-01", "VAL2026001", "Prof. Meera Nair", "meera.nair@jdcoem.ac.in", dept_ai.id, [ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR]),
        ("usr-fac-01", "FAC2026001", "Dr. Suresh Sharma", "suresh.sharma@jdcoem.ac.in", dept_cs.id, [ROLE_FACULTY_ASSESSOR]),
        ("usr-hod-01", "HOD2026001", "Dr. Amit Verma (HOD AI&DS)", "hod.aids@jdcoem.ac.in", dept_ai.id, [ROLE_HOD, ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR]),
        
        # Administration & Governance
        ("usr-til-01", "TIL2026001", "Rohit Sharma (TIL Admin)", "rohit.sharma@jdcoem.ac.in", None, [ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR]),
        ("usr-sec-01", "SEC2026001", "Sanjay Joshi (IT/Sec)", "sanjay.joshi@jdcoem.ac.in", None, [ROLE_IT_SECURITY]),
        ("usr-aca-01", "ACA2026001", "Dean Academic Affairs", "dean.academics@jdcoem.ac.in", None, [ROLE_ACADEMIC_AUTHORITY]),
    ]

    for uid, inst_id, d_name, email, d_id, roles in users_data:
        u = User(
            id=uid,
            institutional_id=inst_id,
            display_name=d_name,
            email=email,
            department_id=d_id,
            status="active"
        )
        db.add(u)
        for r in roles:
            ra = RoleAssignment(user_id=uid, role=r, scope_type="global")
            db.add(ra)
    db.commit()

    # 4. Six Fixed Learning Tracks (19 Nov 2026 Change Control)
    # 4. Centrally defined official tracks (Fixed 6 tracks)
    import json
    from scripts.seed_track_roles_and_tools import TRACK_ENRICHMENTS, MODULE_ENRICHMENTS

    tracks_info = [
        ("trk-01", "AI-assisted Software Development", "TRK-SWE",
         "Build modern production systems using AI coding assistants, automated test generation, and architecture verification.", 1),
        ("trk-02", "Data Analytics & Machine Learning", "TRK-DAML",
         "Master exploratory data analysis, predictive modeling, and feature engineering with ethical and privacy guardrails.", 1),
        ("trk-03", "Automation & AI Agents", "TRK-AGENTS",
         "Design workflow orchestration systems, autonomous multi-step agents, and custom tool connectors.", 1),
        ("trk-04", "Engineering & Applied Innovation", "TRK-ENG",
         "Apply AI to CAD modeling, physical simulation, IoT telemetry, and embedded sensor analytics.", 1),
        ("trk-05", "AI for Entrepreneurship & Business", "TRK-BIZ",
         "Validate market viability, customer acquisition models, financial feasibility, and AI-enabled product launch.", 1),
        ("trk-06", "AI for Creative Design & Digital Media", "TRK-MEDIA",
         "Explore generative brand identity, digital UX prototyping, multi-modal video/audio production, and creative storytelling.", 1),
    ]

    for tid, tname, tcode, tdesc, tver in tracks_info:
        track_enrich = TRACK_ENRICHMENTS.get(tid, {})
        track = Track(
            id=tid,
            name=tname,
            code=tcode,
            description=tdesc,
            version=tver,
            status="published",
            target_roles=json.dumps(track_enrich.get("target_roles", [])),
            certifications=json.dumps(track_enrich.get("certifications", []))
        )
        db.add(track)

    db.commit()

    # 5. Fixed Track Modules (End-to-End Beginner to Job-Ready: 36 Modules across 6 Tracks)
    from scripts.seed_comprehensive_curriculum import MODULES, PROJECTS
    from scripts.enrich_modules_comprehensive_pathways import MODULE_ENRICHMENTS as OLD_MODULE_ENRICHMENTS
    from app.data.module_roadmaps import MODULE_ROADMAPS
    from app.data.track1_roadmaps import TRACK1_ROADMAPS
    from app.data.all_tracks_comprehensive_curriculum import SEMESTER_MAPPING

    for m in MODULES:
        old_enrich = OLD_MODULE_ENRICHMENTS.get(m["id"], {})
        new_enrich = MODULE_ENRICHMENTS.get(m["id"], {})
        sem_info = SEMESTER_MAPPING.get(m["display_order"], {})
        target_sem = sem_info.get("target_semester", m["display_order"] + 1)
        sem_label = sem_info.get("semester_label", f"Semester {target_sem}")
        mod = Module(
            id=m["id"],
            track_id=m["track_id"],
            code=m["code"],
            title=m["title"],
            description=m["description"],
            stage=old_enrich.get("stage", "Beginner"),
            target_semester=target_sem,
            semester_label=sem_label,
            prerequisites=old_enrich.get("prerequisites", "None — Open to all semesters and skill levels"),
            estimated_duration=old_enrich.get("estimated_duration", "8-12 Hours (Self-paced)"),
            learning_outcomes=m["learning_outcomes"],
            exercise_instructions=m["exercise_instructions"],
            evidence_requirements=m["evidence_requirements"],
            display_order=m["display_order"],
            resource_links=json.dumps(m["resource_links"]),
            curated_courses=json.dumps(new_enrich.get("curated_courses", old_enrich.get("curated_courses", []))),
            role_skills=json.dumps(new_enrich.get("role_skills", [])),
            ai_tools=json.dumps(new_enrich.get("ai_tools", [])),
            roadmap_json=json.dumps(TRACK1_ROADMAPS.get(m["id"]) or MODULE_ROADMAPS.get(m["id"], {})),
            version=1,
            status="published"
        )
        db.add(mod)
    db.commit()

    # 6. Curated AI Tool Library (161 Tools grouped across 6 tracks + foundation)
    import json
    from scripts.enrich_tools_hierarchy import TOOL_HIERARCHY, TRACK_METADATA
    from scripts.seed_tools_161 import ADDITIONAL_TOOLS
    from app.tools_data import EXHAUSTIVE_TOOLS

    base_tools_map = {t[0]: t for t in EXHAUSTIVE_TOOLS}

    for tool_id, meta in TOOL_HIERARCHY.items():
        base = base_tools_map.get(tool_id)
        if base:
            trk_id, subtopic, co, resources = meta
            tool = ToolCatalog(
                id=tool_id,
                name=base[1],
                category=base[2],
                description=base[3],
                access_tier=base[4],
                license_status=base[5],
                privacy_review_status=base[6],
                suggested_practice=base[7],
                documentation_url=base[8],
                track_id=trk_id,
                track_name=TRACK_METADATA.get(trk_id, "Cross-Cutting"),
                subtopic=subtopic,
                course_outcomes=co,
                learning_resources=json.dumps(resources),
                status="published"
            )
            db.add(tool)

    for (tid, tname, tcat, tdesc, tier, lic, priv, prac, doc_url, trk_id, subtopic, co, resources) in ADDITIONAL_TOOLS:
        tool = ToolCatalog(
            id=tid,
            name=tname,
            category=tcat,
            description=tdesc,
            access_tier=tier,
            license_status=lic,
            privacy_review_status=priv,
            suggested_practice=prac,
            documentation_url=doc_url,
            track_id=trk_id,
            track_name=TRACK_METADATA.get(trk_id, "Cross-Cutting"),
            subtopic=subtopic,
            course_outcomes=co,
            learning_resources=json.dumps(resources),
            status="published"
        )
        db.add(tool)
    db.commit()

    # 7. Milestones for Active Pilot Cohort (Semester 3)
    milestones_info = [
        ("ms-01", cohort_sem3.id, 1, "Milestone 1: Problem Definition & Plan", now + timedelta(days=14),
         "Approved problem statement, target beneficiary, feasibility review, and 4-week task baseline."),
        ("ms-02", cohort_sem3.id, 2, "Milestone 2: Working Prototype", now + timedelta(days=42),
         "First functional end-to-end prototype demonstrable to faculty validator."),
        ("ms-03", cohort_sem3.id, 3, "Milestone 3: Testing & Improvement", now + timedelta(days=70),
         "Documented test suite, objective evaluation, and measured improvement against baseline."),
        ("ms-04", cohort_sem3.id, 4, "Milestone 4: Final Demonstration & Portfolio", now + timedelta(days=90),
         "Complete functional deliverable, user guide, video demonstration, and Skill/Tool Passport evidence."),
    ]

    for mid, cid, num, mtitle, due, reqs in milestones_info:
        m = Milestone(
            id=mid,
            cohort_id=cid,
            number=num,
            title=mtitle,
            due_at=due,
            requirements_summary=reqs,
            rubric_version=1
        )
        db.add(m)
    db.commit()

    # 8. 10 Illustrative Project Kits (Difficulty Levels 1-5, diverse domains)
    kits_data = [
        ("kit-01", "trk-01", "Campus Safety Hazard Reporting & Routing Agent", "Software",
         "Campus Facility Maintenance Team & Students",
         "Students struggle to report broken infrastructure and lab hazards effectively.",
         "Deploy working web portal with automated image categorization and routing to maintenance staff.",
         1, 24, "https://github.com/example/campus-safety-agent", "MIT", "FastAPI, Ollama, React",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-02", "trk-02", "Hostel Mess Food Waste Predictive Estimator", "Data",
         "Hostel Administration & Kitchen Staff",
         "Hostel kitchens overproduce meals daily due to inaccurate attendance forecasting.",
         "Predict daily mess count within 8% error margin using historical meal logs and weather/exam schedule.",
         1, 24, "https://kaggle.com/datasets/example/food-waste-prediction", "CC-BY-4.0", "Google Colab, Pandas, Scikit-learn",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-03", "trk-03", "Autonomous Course Prerequisite Advisory Agent", "Automation",
         "First and Second-Year Engineering Undergraduates",
         "Students make uninformed elective choices causing credit shortfalls and schedule clashes.",
         "Interactive chat agent resolving elective dependencies from academic handbook with verifiable source citations.",
         2, 28, "https://github.com/example/prerequisite-agent", "Apache-2.0", "LangChain, Streamlit, ChromaDB",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-04", "trk-04", "Solar Microgrid Battery Degradation Telemetry Analyzer", "Engineering",
         "Rural Healthcare Center Microgrid Operators",
         "Solar battery storage fails unexpectedly during monsoon season without prior warning.",
         "Extract voltage/temperature telemetry and produce 72-hour failure risk scoring.",
         3, 30, "https://data.gov.in/example/solar-microgrid", "Open Government Data License", "Python, SciPy, Matplotlib",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-05", "trk-05", "Localized Agri-Cold-Chain Micro-Logistics Feasibility", "Business",
         "Smallholder Tomato & Onion Farmers",
         "Farmers lose 25% harvest value due to lack of immediate shared cold-storage transport.",
         "Validated business plan with 30 farmer interviews, unit economics, and operational dispatch mockup.",
         2, 26, "https://agri-startup-case.org/case-44", "Educational Creative Commons", "Canva, Notion AI, Google Sheets",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-06", "trk-06", "Inclusive Campus Wayfinding System for Visually Impaired", "Creative",
         "Visually Impaired Students & Campus Visitors",
         "Campus buildings lack tactile and accessible audio navigation systems.",
         "Complete high-contrast design system, tactile map layout, and audio-guided QR prototype.",
         2, 26, "https://github.com/example/inclusive-wayfinding", "CC-BY-SA", "Figma, Whisper, HTML/CSS",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-07", "trk-01", "Automated Security Vulnerability Scanner for Student Repositories", "Software",
         "Department Git Administrators",
         "Students accidentally commit AWS/API secrets and vulnerable dependencies to public repos.",
         "CLI tool with AST analysis detecting leaked credentials and unpatched CVEs before commit.",
         3, 32, "https://github.com/example/sec-repo-scanner", "MIT", "Python, GitPython, Semgrep",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-08", "trk-02", "Multilingual Clinical Prescription Summarizer", "Data",
         "Primary Health Clinic Patients in Rural Areas",
         "Patients misunderstand complex prescription dosages written in English handwriting.",
         "OCR and localized speech-synthesized dosage instructions in Kannada, Hindi, and Tamil.",
         4, 36, "https://open-health-data.org/prescriptions", "GPL-3.0", "Whisper, Hugging Face, Tesseract",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-09", "trk-03", "Multi-Agent Research Paper Synthesizer & Fact Checker", "Automation",
         "Undergraduate Research Scholars",
         "Literature reviews take hundreds of hours with risk of hallucinatory citations.",
         "Three-agent pipeline: Retrieval Agent, Synthesis Agent, and Adversarial Citation Verifier.",
         4, 38, "https://arxiv.org/abs/example-multiagent", "MIT", "CrewAI, Semantic Scholar API, FastAPI",
         "published", "usr-edt-01", "usr-val-01"),

        ("kit-10", "trk-04", "Autonomous Quadcopter Vibration Anomaly Detection Capstone", "Engineering",
         "Search and Rescue Drone Operators",
         "Motor bearing failure in mid-flight causes catastrophic drone crashes.",
         "Real-time accelerometer spectral analysis predicting rotor imbalance within 500ms.",
         5, 45, "https://github.com/example/drone-telemetry-anomaly", "MIT", "C++, TensorFlow Lite, OpenMV",
         "published", "usr-edt-01", "usr-val-01"),
    ]

    for kid, tid, title, dom, ben, prob, succ, diff, hrs, src, lic, tools, stat, c_by, a_by in kits_data:
        pk = ProjectKit(
            id=kid,
            track_id=tid,
            title=title,
            domain=dom,
            beneficiary=ben,
            problem_statement=prob,
            success_metric=succ,
            difficulty_level=diff,
            estimated_hours=hrs,
            source_url=src,
            license=lic,
            recommended_tools=tools,
            rubric_version=1,
            status=stat,
            created_by=c_by,
            approved_by=a_by,
            approved_at=now - timedelta(days=10),
            validation_comments="Approved for pilot rollout by Department Validator."
        )
        db.add(pk)
    db.commit()

    for p in PROJECTS:
        pk = ProjectKit(
            id=p["id"],
            track_id=p["track_id"],
            title=p["title"],
            domain=p["domain"],
            beneficiary=p["beneficiary"],
            problem_statement=p["problem_statement"],
            success_metric=p["success_metric"],
            difficulty_level=p["difficulty_level"],
            estimated_hours=p["estimated_hours"],
            source_url=p["source_url"],
            license=p["license"],
            recommended_tools=p["recommended_tools"],
            track_modules=p.get("track_modules", ""),
            track_tools=p.get("track_tools", ""),
            rubric_version=2,
            status="published",
            created_by="usr-edt-01",
            approved_by="usr-val-01",
            approved_at=now - timedelta(days=5),
            validation_comments="Comprehensive industry project approved for student selection."
        )
        db.add(pk)
    db.commit()

    # 9. Two Hackathons (19 Nov 2026 Change Control)
    hack_mini = Hackathon(
        id="hack-sem3-mid",
        cohort_id=cohort_sem3.id,
        kind="mini",
        title="Mid-Semester AI Prototype Hackathon",
        starts_at=now + timedelta(days=35),
        ends_at=now + timedelta(days=37),
        status="upcoming"
    )
    hack_final = Hackathon(
        id="hack-sem3-final",
        cohort_id=cohort_sem3.id,
        kind="final",
        title="End-Semester AI Innovation Showcase & Hackathon",
        starts_at=now + timedelta(days=84),
        ends_at=now + timedelta(days=86),
        status="upcoming"
    )
    db.add_all([hack_mini, hack_final])
    db.commit()

    # 10. Student Club Task Board (Strict non-confidential tasks)
    club_tasks = [
        ClubTask(id="clb-tsk-01", team="project_bank", title="Source Smart India Hackathon 2026 Datasets",
                 description="Review public problem statements from SIH and draft proposal metadata.", status="in_progress", assigned_to="usr-clb-01"),
        ClubTask(id="clb-tsk-02", team="technical_support", title="Create Ollama Local Setup Video Guide",
                 description="Record a 5-minute screencast showing how to run Llama 3 on student laptops.", status="todo", assigned_to="usr-clb-02"),
        ClubTask(id="clb-tsk-03", team="student_support", title="Host Wednesday 90-min Lab Drop-in Hours",
                 description="Coordinate peer guidance in Lab 304 for students having Git or API setup issues.", status="completed", assigned_to="usr-clb-01"),
        ClubTask(id="clb-tsk-04", team="events", title="Mid-Semester Hackathon Logistics & Demo Rosters",
                 description="Prepare presentation schedule and room bookings for the mid-semester event.", status="todo", assigned_to="usr-clb-02"),
    ]
    db.add_all(club_tasks)

    # 11. Mock Moodle Sync Records
    moodle_jobs = [
        MoodleSyncJob(id="mood-job-01", operation="roster_reconciliation", status="success", attempts=1, payload={"enrolled_count": 50, "cohort_id": cohort_sem3.id}),
        MoodleSyncJob(id="mood-job-02", operation="milestone_grade_sync", status="success", attempts=1, payload={"synced_records": 48}),
    ]
    db.add_all(moodle_jobs)

    # 12. Cost tracking
    costs = [
        CostUsageRecord(cohort_id=cohort_sem3.id, service="Moodle Server Allotment", usage_units=1.0, cost_inr=0.0), # Reusing existing infra
        CostUsageRecord(cohort_id=cohort_sem3.id, service="Local Dev Cloud Storage Sandbox", usage_units=1.0, cost_inr=2450.0),
    ]
    db.add_all(costs)

    db.commit()
    if close_db:
        db.close()
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
