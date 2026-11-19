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
    ROLE_TIL_ADMIN, ROLE_IT_SECURITY, ROLE_ACADEMIC_AUTHORITY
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
        ("usr-std-01", "STU2026001", "Arun Kumar", "arun.kumar@institution.edu", dept_ai.id, [ROLE_STUDENT]),
        ("usr-std-02", "STU2026002", "Priya Sharma", "priya.sharma@institution.edu", dept_ai.id, [ROLE_STUDENT]),
        ("usr-std-03", "STU2026003", "Rahul Varma", "rahul.varma@institution.edu", dept_ec.id, [ROLE_STUDENT]),
        ("usr-std-sem8", "STU2026088", "Kavya Sen", "kavya.sen@institution.edu", dept_cs.id, [ROLE_STUDENT]),
        
        # Student Club
        ("usr-clb-01", "CLB2026010", "Vikram Patel", "vikram.patel@institution.edu", dept_cs.id, [ROLE_STUDENT, ROLE_CLUB_MEMBER, ROLE_CLUB_LEAD]),
        ("usr-clb-02", "CLB2026011", "Ananya Roy", "ananya.roy@institution.edu", dept_ai.id, [ROLE_STUDENT, ROLE_CLUB_MEMBER]),
        
        # Staff & Faculty
        ("usr-edt-01", "EDT2026001", "Dr. Rajesh Iyer", "rajesh.iyer@institution.edu", dept_cs.id, [ROLE_PROJECT_EDITOR]),
        ("usr-val-01", "VAL2026001", "Prof. Meera Nair", "meera.nair@institution.edu", dept_ai.id, [ROLE_DEPARTMENT_VALIDATOR, ROLE_FACULTY_ASSESSOR]),
        ("usr-fac-01", "FAC2026001", "Dr. Suresh Sharma", "suresh.sharma@institution.edu", dept_cs.id, [ROLE_FACULTY_ASSESSOR]),
        
        # Administration & Governance
        ("usr-til-01", "TIL2026001", "Anil Deshmukh (TIL Admin)", "anil.deshmukh@institution.edu", None, [ROLE_TIL_ADMIN, ROLE_HUB_COORDINATOR]),
        ("usr-sec-01", "SEC2026001", "Sanjay Joshi (IT/Sec)", "sanjay.joshi@institution.edu", None, [ROLE_IT_SECURITY]),
        ("usr-aca-01", "ACA2026001", "Dean Academic Affairs", "dean.academics@institution.edu", None, [ROLE_ACADEMIC_AUTHORITY]),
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
        track = Track(id=tid, name=tname, code=tcode, description=tdesc, version=tver, status="published")
        db.add(track)

    db.commit()

    # 5. Fixed Track Modules (Ordered, browseable in any order)
    modules_data = [
        # Track 1: SWE
        ("mod-swe-01", "trk-01", "SWE-101", "AI-Assisted Code Exploration & Refactoring",
         "Techniques for codebase comprehension, semantic search, and test-driven refactoring using modern AI tools.", 1),
        ("mod-swe-02", "trk-01", "SWE-102", "Automated Testing, Fuzzing & Static Analysis",
         "Generating property-based test suites, mocking external dependencies, and identifying security vulnerabilities.", 2),
        ("mod-swe-03", "trk-01", "SWE-103", "Architectural Synthesis & Secure API Design",
         "Designing resilient REST/GraphQL APIs, database migrations, and rate-limiting schemes with AI assistance.", 3),
        
        # Track 2: DAML
        ("mod-da-01", "trk-02", "DAML-101", "Data Hygiene, Missing Value Imputation & Profiling",
         "Automated data quality checks, schema inference, and anomaly detection.", 1),
        ("mod-da-02", "trk-02", "DAML-102", "Supervised & Unsupervised Model Benchmarking",
         "Training baseline regressors/classifiers, cross-validation, and ROC/PR metric visualization.", 2),
        ("mod-da-03", "trk-02", "DAML-103", "Model Interpretability & Bias Auditing",
         "Feature attributions (SHAP/LIME), fairness metrics, and data leakage safeguards.", 3),

        # Track 3: Agents
        ("mod-ag-01", "trk-03", "AGN-101", "Structured Tool Use & Function Calling",
         "Equipping language models with structured JSON schemas and robust error recovery.", 1),
        ("mod-ag-02", "trk-03", "AGN-102", "Multi-Agent Coordination & Shared Memory",
         "Architecting coordinator-worker workflows, state boards, and conflict resolution.", 2),

        # Track 4: Engineering
        ("mod-eng-01", "trk-04", "ENG-101", "Simulation Data Extraction & Predictive Maintenance",
         "Analyzing vibration, thermal, and sensor time-series to detect mechanical anomalies.", 1),

        # Track 5: Business
        ("mod-biz-01", "trk-05", "BIZ-101", "AI-Powered Customer Discovery & Market Sizing",
         "Synthesizing customer interviews, competitor landscapes, and TAM/SAM/SOM estimations.", 1),

        # Track 6: Media
        ("mod-med-01", "trk-06", "MED-101", "Brand Design Systems & Generative Storyboarding",
         "Creating scalable typography, token sets, and cohesive multi-modal campaign assets.", 1),
    ]

    for mid, trk_id, mcode, mtitle, mdesc, order in modules_data:
        m = Module(
            id=mid,
            track_id=trk_id,
            code=mcode,
            title=mtitle,
            description=mdesc,
            learning_outcomes=f"Demonstrate applied proficiency in {mtitle} with verified evidence.",
            exercise_instructions="Execute the hands-on lab exercise, record tool prompts and outputs, and submit the artifact link.",
            evidence_requirements="Link to repository or document showing before/after code, data visualizations, or design assets.",
            display_order=order,
            status="published"
        )
        db.add(m)
    db.commit()

    # 6. Curated AI Tool Library (24 Pilot Tools)
    tools_data = [
        ("tool-01", "GitHub Copilot", "Code", "AI code completion, refactoring suggestions, and unit test generation.", "Academic License", "Approved for Educational Use"),
        ("tool-02", "Cursor IDE", "Code", "AI-native code editor with codebase indexing and multi-file editing.", "Freemium", "Approved for Educational Use"),
        ("tool-03", "Claude Sonnet", "Research", "Long-context reasoning, code review, and technical document drafting.", "Freemium", "Data Minimization Required"),
        ("tool-04", "Gemini 1.5 Pro", "Research", "Multimodal analysis across video, audio, PDFs, and code repositories.", "Free/Academic", "Approved for Educational Use"),
        ("tool-05", "ChatGPT (GPT-4o)", "Research", "General-purpose ideation, code prototyping, and data interpretation.", "Freemium", "Data Minimization Required"),
        ("tool-06", "Hugging Face Transformers", "Data", "Open-source library of pre-trained models for NLP, vision, and audio.", "Free Open Source", "Open Source - Permitted"),
        ("tool-07", "Google Colab", "Data", "Hosted Jupyter notebooks with free GPU accelerators for deep learning.", "Free/Freemium", "Approved for Educational Use"),
        ("tool-08", "Weights & Biases", "Data", "MLOps tracking, experiment comparison, and hyperparameter tuning.", "Academic Free", "Approved for Educational Use"),
        ("tool-09", "LangChain / LangGraph", "Agent", "Framework for building context-aware reasoning applications and agents.", "Free Open Source", "Open Source - Permitted"),
        ("tool-10", "AutoGPT", "Agent", "Autonomous agent exploration for multi-step task execution.", "Free Open Source", "Open Source - Permitted"),
        ("tool-11", "CrewAI", "Agent", "Multi-agent role-playing orchestration framework.", "Free Open Source", "Open Source - Permitted"),
        ("tool-12", "Figma AI", "Creative", "Generative layout suggestions, auto-renaming, and design system helpers.", "Academic Free", "Approved for Educational Use"),
        ("tool-13", "Midjourney / Recraft", "Creative", "High-fidelity vector and raster asset generation for interface design.", "Freemium", "Approved for Educational Use"),
        ("tool-14", "Runway Gen-2", "Creative", "AI video synthesis and editing for campaign storytelling.", "Freemium", "Data Minimization Required"),
        ("tool-15", "Canva Magic Studio", "Creative", "Rapid visual branding, slide presentation, and social mockups.", "Academic Free", "Approved for Educational Use"),
        ("tool-16", "Perplexity AI", "Research", "Citation-backed deep search for literature and patent exploration.", "Freemium", "Approved for Educational Use"),
        ("tool-17", "Semantic Scholar / Elicit", "Research", "Automated research paper synthesis, citation graphs, and evidence extraction.", "Free", "Approved for Educational Use"),
        ("tool-18", "OpenAI Whisper", "Audio", "Speech-to-text audio transcription for user interview analysis.", "Free Open Source", "Open Source - Permitted"),
        ("tool-19", "Streamlit", "Code", "Fast web UI generation for ML and data science prototypes.", "Free Open Source", "Open Source - Permitted"),
        ("tool-20", "FastAPI", "Code", "High-performance Python web framework for microservice and API backends.", "Free Open Source", "Open Source - Permitted"),
        ("tool-21", "Ollama", "Code", "Local execution of open LLMs (Llama 3, Mistral) without external cloud costs.", "Free Open Source", "Open Source - Fully Offline"),
        ("tool-22", "Notion AI", "Business", "Project documentation, PRD drafting, and stakeholder updates.", "Freemium", "Data Minimization Required"),
        ("tool-23", "Pitch.com AI", "Business", "Automated slide generation for customer discovery and investor decks.", "Freemium", "Approved for Educational Use"),
        ("tool-24", "RDKit / OpenMM", "Engineering", "Cheminformatics and molecular mechanics for biochemical simulation.", "Free Open Source", "Open Source - Permitted"),
    ]

    for tid, tname, tcat, tdesc, tier, lic in tools_data:
        tool = ToolCatalog(
            id=tid,
            name=tname,
            category=tcat,
            description=tdesc,
            access_tier=tier,
            license_status=lic,
            privacy_review_status="Reviewed and Approved for Pilot",
            suggested_practice=f"Complete hands-on exercise using {tname} and upload output verification link.",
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
