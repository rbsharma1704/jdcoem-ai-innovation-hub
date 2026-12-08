"""
Seed data generator for the AI Innovation Hub.
Populates standard departments, cohorts, 6 fixed tracks, 24 tools, 10 project kits,
milestones, hackathons, and demo users across all RBAC roles.
"""
from datetime import datetime, timedelta
from app.database import SessionLocal, Base, engine
from app.models import (
    Department, User, RoleAssignment, Cohort, Track, Specialization, Module, ToolCatalog,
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

    # 1. Departments (All 8 JDCOEM Branches)
    dept_cs = Department(id="dept-cs-01", name="Computer Science & Engineering", code="CSE")
    dept_ai = Department(id="dept-ai-01", name="Artificial Intelligence & Data Science", code="AIDS")
    dept_it = Department(id="dept-it-01", name="Information Technology", code="IT")
    dept_ec = Department(id="dept-ec-01", name="Electronics & Telecommunication Engineering", code="EXTC")
    dept_cv = Department(id="dept-cv-01", name="Civil Engineering", code="CIVIL")
    dept_ee = Department(id="dept-ee-01", name="Electrical Engineering", code="EE")
    dept_me = Department(id="dept-me-01", name="Mechanical Engineering", code="MECH")
    dept_mg = Department(id="dept-mg-01", name="Management & Entrepreneurship", code="MGMT")
    db.add_all([dept_cs, dept_ai, dept_it, dept_ec, dept_cv, dept_ee, dept_me, dept_mg])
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
        # Students (Sem 3, 4, 5, 8 across Computing, EXTC & Core Engineering branches)
        ("usr-std-01", "STU2026001", "Arun Kumar", "arun.kumar@jdcoem.ac.in", dept_ai.id, 3, [ROLE_STUDENT]),
        ("usr-std-02", "STU2026002", "Priya Sharma", "priya.sharma@jdcoem.ac.in", dept_ai.id, 3, [ROLE_STUDENT]),
        ("usr-std-03", "STU2026003", "Rahul Varma", "rahul.varma@jdcoem.ac.in", dept_ec.id, 4, [ROLE_STUDENT]),
        ("usr-std-etc", "STU2026041", "Ananya Deshmukh", "ananya.deshmukh@jdcoem.ac.in", dept_ec.id, 5, [ROLE_STUDENT]),
        ("usr-std-civ", "STU2026051", "Rohan Kulkarni", "rohan.kulkarni@jdcoem.ac.in", dept_cv.id, 5, [ROLE_STUDENT]),
        ("usr-std-ee", "STU2026061", "Sneha Joshi", "sneha.joshi@jdcoem.ac.in", dept_ee.id, 5, [ROLE_STUDENT]),
        ("usr-std-mech", "STU2026071", "Aditya Patil", "aditya.patil@jdcoem.ac.in", dept_me.id, 5, [ROLE_STUDENT]),
        ("usr-std-sem8", "STU2026088", "Kavya Sen", "kavya.sen@jdcoem.ac.in", dept_cs.id, 8, [ROLE_STUDENT]),
        
        # Student Club
        ("usr-clb-01", "CLB2026010", "Vikram Patel", "vikram.patel@jdcoem.ac.in", dept_cs.id, 5, [ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD]),
        ("usr-clb-02", "CLB2026011", "Ananya Roy", "ananya.roy@jdcoem.ac.in", dept_ai.id, 4, [ROLE_STUDENT, ROLE_CLUB_MEMBER]),
        
        # Staff & Faculty
        ("usr-edt-01", "EDT2026001", "Dr. Rajesh Iyer", "rajesh.iyer@jdcoem.ac.in", dept_cs.id, 3, [ROLE_PROJECT_EDITOR]),
        ("usr-val-01", "VAL2026001", "Prof. Meera Nair", "meera.nair@jdcoem.ac.in", dept_ai.id, 3, [ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR]),
        ("usr-fac-01", "FAC2026001", "Dr. Suresh Sharma", "suresh.sharma@jdcoem.ac.in", dept_cs.id, 3, [ROLE_FACULTY_ASSESSOR]),
        ("usr-hod-01", "HOD2026001", "Dr. Amit Verma (HOD AI&DS)", "hod.aids@jdcoem.ac.in", dept_ai.id, 3, [ROLE_HOD, ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR]),
        
        # Administration & Governance
        ("usr-til-01", "TIL2026001", "Rohit Sharma (TIL Admin)", "rohit.sharma@jdcoem.ac.in", None, 3, [ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR]),
        ("usr-sec-01", "SEC2026001", "Sanjay Joshi (IT/Sec)", "sanjay.joshi@jdcoem.ac.in", None, 3, [ROLE_IT_SECURITY]),
        ("usr-aca-01", "ACA2026001", "Dean Academic Affairs", "dean.academics@jdcoem.ac.in", None, 3, [ROLE_ACADEMIC_AUTHORITY]),
    ]

    for uid, inst_id, d_name, email, d_id, sem_num, roles in users_data:
        u = User(
            id=uid,
            institutional_id=inst_id,
            display_name=d_name,
            email=email,
            department_id=d_id,
            current_semester=sem_num,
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

    # 4B. Seed Sem 5-7 Specializations across Tracks 1-6
    from app.data.specializations_curriculum import (
        SPECIALIZATIONS, COMMON_AND_SPECIALIZED_MODULES, SPECIALIZED_PROJECT_KITS
    )
    for sp in SPECIALIZATIONS:
        spec = Specialization(
            id=sp["id"],
            track_id=sp["track_id"],
            code=sp["code"],
            name=sp["name"],
            description=sp["description"],
            branch_scope=json.dumps(sp.get("branch_scope", ["ALL"])),
            is_default=bool(sp.get("is_default", False)),
            target_roles=json.dumps(sp.get("target_roles", [])),
            certifications=json.dumps(sp.get("certifications", [])),
            ai_tools_stack=json.dumps(sp.get("ai_tools_stack", [])),
            display_order=sp.get("display_order", 1),
            status="published"
        )
        db.add(spec)
    db.commit()

    # 5. Fixed Track Modules:
    #    - Tracks 1-4: Common Core (Sem 2-4) + Specialization Modules (Sem 5-7) from COMMON_AND_SPECIALIZED_MODULES
    #    - Tracks 5-6: Continuous 6-module progressions from MODULES
    from scripts.seed_comprehensive_curriculum import MODULES, PROJECTS
    from scripts.enrich_modules_comprehensive_pathways import MODULE_ENRICHMENTS as OLD_MODULE_ENRICHMENTS
    from app.data.module_roadmaps import MODULE_ROADMAPS
    from app.data.track1_roadmaps import TRACK1_ROADMAPS
    from app.data.all_tracks_comprehensive_curriculum import SEMESTER_MAPPING

    for m in COMMON_AND_SPECIALIZED_MODULES:
        mod = Module(
            id=m["id"],
            track_id=m["track_id"],
            specialization_id=m.get("specialization_id"),
            common_group=m.get("common_group"),
            branch_scope=json.dumps(m.get("branch_scope", ["ALL"])),
            code=m["code"],
            title=m["title"],
            description=m["description"],
            stage=m.get("stage", "Beginner"),
            target_semester=m.get("target_semester", 2),
            semester_label=m.get("semester_label", f"Semester {m.get('target_semester', 2)}"),
            prerequisites=m.get("prerequisites", "None — Open to all semesters and skill levels"),
            estimated_duration=m.get("estimated_duration", "10-12 Hours (Self-paced)"),
            learning_outcomes=m.get("learning_outcomes"),
            exercise_instructions=m.get("exercise_instructions"),
            evidence_requirements=m.get("evidence_requirements"),
            display_order=m.get("display_order", 1),
            resource_links=json.dumps(m.get("resource_links", [])),
            curated_courses=json.dumps(m.get("curated_courses", [])),
            role_skills=json.dumps(m.get("role_skills", [])),
            ai_tools=json.dumps(m.get("ai_tools", [])),
            roadmap_json=json.dumps(m.get("roadmap", {})),
            version=1,
            status="published"
        )
        db.add(mod)

    for m in MODULES:
        if m["track_id"] not in ("trk-05", "trk-06"):
            continue
        old_enrich = OLD_MODULE_ENRICHMENTS.get(m["id"], {})
        new_enrich = MODULE_ENRICHMENTS.get(m["id"], {})
        sem_info = SEMESTER_MAPPING.get(m["display_order"], {})
        target_sem = sem_info.get("semester", m["display_order"] + 1)
        sem_label = f"Semester {target_sem}"
        spec_id = (
            "spec-biz-venture" if (m["track_id"] == "trk-05" and target_sem >= 5)
            else ("spec-med-creative" if (m["track_id"] == "trk-06" and target_sem >= 5) else None)
        )
        mod = Module(
            id=m["id"],
            track_id=m["track_id"],
            specialization_id=spec_id,
            common_group=None,
            branch_scope=json.dumps(["ALL"]),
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

    for p in PROJECTS + SPECIALIZED_PROJECT_KITS:
        pk = ProjectKit(
            id=p["id"],
            track_id=p["track_id"],
            specialization_id=p.get("specialization_id"),
            branch_scope=json.dumps(p.get("branch_scope", ["ALL"])),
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
    seed_v43_foundations(db)
    if close_db:
        db.close()
    print("Database seeding completed successfully!")


def seed_v43_foundations(db):
    """Idempotently seeds v4.3 ToolRegistry, AI-000 Onboarding Module, BlackoutWindow, and CampusProxyKeys."""
    import json
    from app.models import (
        ToolRegistry, BlackoutWindow, CampusProxyKey, ExamQuestion
    )
    from app.data.v43_curriculum_spec import (
        TOOL_REGISTRY_SEED, MODULE_HOOKS_AND_CAREERS, MODULE_CHOICE_SLOTS,
        get_module_assessment_profile, get_ai_000_questions,
    )

    # 1. Seed ToolRegistry
    for entry in TOOL_REGISTRY_SEED:
        existing = db.query(ToolRegistry).filter(ToolRegistry.tool_id == entry["tool_id"]).first()
        if not existing:
            db.add(ToolRegistry(
                tool_id=entry["tool_id"],
                capability_slot=entry["capability_slot"],
                status=entry.get("status", "active"),
                primary_tool_json=json.dumps(entry["primary_tool"]),
                free_parity_alternative_json=json.dumps(entry["free_parity_alternative"]),
                free_tier_snapshot_json=json.dumps(entry.get("free_tier_snapshot", {})),
                min_hardware_spec=entry.get("min_hardware_spec", "Browser-only (4GB RAM)"),
                cloud_sandbox_fallback=entry.get("cloud_sandbox_fallback", "Google Colab / Codespaces"),
                one_click_launcher_url=entry.get("one_click_launcher_url", "https://codespaces.new/jdcoem-ai-hub/starter-template"),
                replacement_of=entry.get("replacement_of"),
                pow_credit_map_json=json.dumps(entry.get("pow_credit_map", [])),
                satisfies_pow_gate=True,
            ))

    # 2. Seed Universal Onboarding Module AI-000 (mod-onboard-00)
    onboard = db.query(Module).filter(Module.id == "mod-onboard-00").first()
    if not onboard:
        meta = MODULE_HOOKS_AND_CAREERS["mod-onboard-00"]
        onboard = Module(
            id="mod-onboard-00",
            track_id="trk-01",
            specialization_id=None,
            common_group="UNIVERSAL_ONBOARDING",
            branch_scope='["ALL"]',
            code="AI-000",
            title="AI Literacy, Anti-'Vibe Coding' Discipline & Data Privacy Hygiene",
            description="Mandatory Pre-Sem 2 Zero-Credit Onboarding Badge covering LLM hallucinations, Indian DPDP Act, CampusProxy, 1-Click Cloud Launchers, and the Academic Integrity Pledge.",
            stage="Beginner",
            target_semester=1,
            semester_label="Pre-Semester 2 (Universal Onboarding)",
            estimated_duration="2 Hours (3 Lessons)",
            ai_tools=json.dumps([
                {"name": "Frontier Reasoning LLM (via CampusProxy)", "url": "https://ai.google.dev/", "purpose": "Context -> Constraints -> Output Schema prompting", "tier": "CampusProxy Gateway"}
            ]),
            display_order=0,
            status="published",
            curriculum_version_id="v2026.1",
            assessment_profile="onboarding",
            bloom_level=meta["bloom"],
            co_po_mapping=meta["co_po"],
            plain_english_hook=meta["hook"],
            where_this_gets_you_hired_json=json.dumps(meta),
        )
        db.add(onboard)
        db.flush()

    if db.query(ExamQuestion).filter(ExamQuestion.module_id == "mod-onboard-00").count() == 0:
        for q in get_ai_000_questions():
            db.add(ExamQuestion(
                id=q["id"],
                module_id="mod-onboard-00",
                question=q["question"],
                options_json=json.dumps(q["options"]),
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
                concept_hint=q["concept_hint"],
                difficulty=q["difficulty"],
                question_type=q["question_type"],
                tool_focus=q["tool_focus"],
                is_active=True,
                status="live",
                bloom_level=q["bloom_level"],
                co_po_mapping=q["co_po_mapping"],
                audit_status="audited_approved",
                version=1,
            ))

    # 3. Update v4.3 metadata on published modules
    for mod in db.query(Module).filter(Module.status == "published").all():
        prof = get_module_assessment_profile(mod.id, mod.track_id, getattr(mod, "target_semester", 2) or 2)
        mod.curriculum_version_id = "v2026.1"
        mod.assessment_profile = prof["profile"]
        if mod.id in MODULE_CHOICE_SLOTS:
            mod.choice_slots_json = json.dumps(MODULE_CHOICE_SLOTS[mod.id])
        if mod.id in MODULE_HOOKS_AND_CAREERS:
            m = MODULE_HOOKS_AND_CAREERS[mod.id]
            mod.plain_english_hook = m["hook"]
            mod.bloom_level = m["bloom"]
            mod.co_po_mapping = m["co_po"]
            mod.where_this_gets_you_hired_json = json.dumps(m)

    # 4. Seed BlackoutWindow if empty
    if db.query(BlackoutWindow).count() == 0:
        db.add(BlackoutWindow(
            id="bw-cie-1",
            title="CIE-1 & Practical Exam Week (Milestone Timers Auto-Paused)",
            window_type="cie",
            start_date="2026-09-14",
            end_date="2026-09-21",
            pause_timers=True,
        ))

    # 5. Seed CampusProxyKeys for student accounts
    students = db.query(User).filter(User.id.like("usr-std-%")).all()
    for st in students:
        if not db.query(CampusProxyKey).filter(CampusProxyKey.student_id == st.id).first():
            db.add(CampusProxyKey(
                student_id=st.id,
                virtual_key_masked=f"cpk-jdcoem-{st.id[-4:]}-****",
                provider_route="gemini-free / groq / campus-ollama",
                token_budget=250000,
                tokens_used=1240,
                is_active=True,
            ))

    db.commit()

if __name__ == "__main__":
    seed_database()
