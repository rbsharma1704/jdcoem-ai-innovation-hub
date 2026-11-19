"""
Enriches all 36 modules with:
1. Stage classification: Beginner, Intermediate, Advanced, Industry-Ready
2. Decoupled prerequisites (open access across all semesters)
3. Estimated duration (self-paced)
4. Curated courses from NPTEL, SWAYAM, Microsoft Learn, Coursera, fast.ai, and official docs
"""
import sqlite3
import json

DB_PATH = "ai_hub.db"

MODULE_ENRICHMENTS = {
    # ── Track 1: AI-assisted Software Development ──
    "mod-swe-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Open to students of any semester or background.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Programming & Modern Software Tools (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105225"},
            {"title": "Microsoft Learn: Introduction to GitHub Copilot", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/"},
            {"title": "Scaler: Clean Code & Modern AI Workflows", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-swe-02": {
        "stage": "Intermediate",
        "prerequisites": "Basic Python or JavaScript syntax (SWE-101 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Software Engineering & Automated Testing (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105182"},
            {"title": "Scaler: Test-Driven Development (TDD) Mastery", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/test-driven-development/"},
            {"title": "Pytest Official Documentation & Test Fixtures", "platform": "Official Docs", "url": "https://docs.pytest.org/en/stable/"}
        ]
    },
    "mod-swe-03": {
        "stage": "Intermediate",
        "prerequisites": "Understanding of HTTP and databases (SWE-101/201 recommended). Open to all semesters.",
        "estimated_duration": "12-14 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Cloud Computing & Distributed Systems (IIT Patna)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105167"},
            {"title": "Microsoft Learn: Design RESTful APIs Best Practices", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design"},
            {"title": "FastAPI Production Guide & OpenAPI Schema", "platform": "Official Docs", "url": "https://fastapi.tiangolo.com/tutorial/"}
        ]
    },
    "mod-swe-04": {
        "stage": "Advanced",
        "prerequisites": "Git CLI basics and multi-file code editing experience. Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Microsoft Learn: Automate Git and GitHub Workflows", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/automate-devops-github-actions/"},
            {"title": "Anthropic Claude Code CLI Documentation & Workflows", "platform": "Official Docs", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code"},
            {"title": "Aider: AI Pair Programming in Terminal", "platform": "Official Docs", "url": "https://aider.chat/docs/"}
        ]
    },
    "mod-swe-05": {
        "stage": "Advanced",
        "prerequisites": "API development and database interaction (SWE-301 recommended). Open to all semesters.",
        "estimated_duration": "12-14 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Information Security & Secure Coding (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106129"},
            {"title": "OWASP: Top 10 Web Application Security Risks", "platform": "OWASP Standard", "url": "https://owasp.org/www-project-top-ten/"},
            {"title": "Snyk Learn: Developer Security Tutorials", "platform": "Snyk Education", "url": "https://learn.snyk.io/"}
        ]
    },
    "mod-swe-06": {
        "stage": "Industry-Ready",
        "prerequisites": "Full-stack development foundations (SWE-101 to SWE-501 recommended). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "NPTEL: DevOps & Cloud Architecture (IIT Roorkee)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106107220"},
            {"title": "Scaler: System Design & Mock Interview Preparation", "platform": "Scaler", "url": "https://www.scaler.com/topics/system-design/"},
            {"title": "Docker: Production Multi-Stage Build Best Practices", "platform": "Docker Docs", "url": "https://docs.docker.com/develop/develop-images/dockerfile_best-practices/"}
        ]
    },

    # ── Track 2: Data Analytics & Machine Learning ──
    "mod-da-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Basic high-school mathematics. Open to all semesters.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Python for Data Science (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106212"},
            {"title": "Kaggle Learn: Data Cleaning & Exploratory Analysis", "platform": "Kaggle", "url": "https://www.kaggle.com/learn/data-cleaning"},
            {"title": "Scaler: Data Wrangling & Preprocessing with Pandas", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/"}
        ]
    },
    "mod-da-02": {
        "stage": "Intermediate",
        "prerequisites": "Basic Python and data manipulation (DAML-101 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Applied Machine Learning (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106139"},
            {"title": "fast.ai: Practical Deep Learning for Coders", "platform": "fast.ai", "url": "https://course.fast.ai/"},
            {"title": "PyCaret Official Documentation & AutoML Tutorials", "platform": "Official Docs", "url": "https://pycaret.gitbook.io/docs"}
        ]
    },
    "mod-da-03": {
        "stage": "Intermediate",
        "prerequisites": "Machine learning basics (DAML-201 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Ethical AI & Responsible Data Science (IIT Bombay)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105215"},
            {"title": "SHAP: Interpretability for Black-Box Models", "platform": "Official Docs", "url": "https://shap.readthedocs.io/en/latest/"},
            {"title": "Fairlearn: Algorithmic Fairness Toolkit", "platform": "Fairlearn", "url": "https://fairlearn.org/"}
        ]
    },
    "mod-da-04": {
        "stage": "Advanced",
        "prerequisites": "Python and familiarity with text processing (DAML-101/201). Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "DeepLearning.AI: Building Systems with the ChatGPT API", "platform": "DeepLearning.AI", "url": "https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/"},
            {"title": "Qdrant Vector Database Official Documentation", "platform": "Qdrant", "url": "https://qdrant.tech/documentation/"},
            {"title": "Scaler: Vector Databases & Information Retrieval", "platform": "Scaler", "url": "https://www.scaler.com/topics/deep-learning/"}
        ]
    },
    "mod-da-05": {
        "stage": "Advanced",
        "prerequisites": "PyTorch basics and neural network foundations (DAML-201/401). Open to all semesters.",
        "estimated_duration": "14-18 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Deep Learning for NLP (IIT Ropar)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106184"},
            {"title": "Hugging Face: Open-Source LLM Fine-Tuning Course", "platform": "Hugging Face", "url": "https://huggingface.co/learn/nlp-course/"},
            {"title": "Unsloth AI Fast Fine-Tuning Guide", "platform": "Official Docs", "url": "https://docs.unsloth.ai/"}
        ]
    },
    "mod-da-06": {
        "stage": "Industry-Ready",
        "prerequisites": "End-to-end ML workflow experience (DAML-101 to DAML-501). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "NPTEL: Big Data Computing & MLOps (IIT Patna)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105186"},
            {"title": "MLflow: Production Model Tracking & Serving", "platform": "Official Docs", "url": "https://mlflow.org/docs/latest/index.html"},
            {"title": "Scaler: Production MLOps & Career Portfolio Guide", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/mlops/"}
        ]
    },

    # ── Track 3: Automation & AI Agents ──
    "mod-ag-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Basic JSON syntax understanding. Open to all semesters.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "DeepLearning.AI: Prompt Engineering for Developers", "platform": "DeepLearning.AI", "url": "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/"},
            {"title": "Scaler: Foundations of LLMs & Autonomous Agents", "platform": "Scaler", "url": "https://www.scaler.com/topics/artificial-intelligence/"},
            {"title": "Anthropic: Building Tool Use & Agent Workflows", "platform": "Anthropic Docs", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/tool-use"}
        ]
    },
    "mod-ag-02": {
        "stage": "Intermediate",
        "prerequisites": "Basic understanding of webhooks and API calls (AGN-101). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Microsoft Learn: Automate Processes with Power Automate", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/automate-processes-with-power-automate/"},
            {"title": "n8n Academy: Beginner to Advanced Workflow Automation", "platform": "n8n Academy", "url": "https://academy.n8n.io/"},
            {"title": "Make.com Community & Enterprise Workflow Patterns", "platform": "Make Docs", "url": "https://www.make.com/en/help"}
        ]
    },
    "mod-ag-03": {
        "stage": "Intermediate",
        "prerequisites": "Python object-oriented programming (AGN-101 recommended). Open to all semesters.",
        "estimated_duration": "12-14 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Artificial Intelligence: Search & Planning (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106126"},
            {"title": "CrewAI Official Multi-Agent Framework Documentation", "platform": "CrewAI", "url": "https://docs.crewai.com/"},
            {"title": "Microsoft AutoGen Multi-Agent Systems Documentation", "platform": "Microsoft AutoGen", "url": "https://microsoft.github.io/autogen/"}
        ]
    },
    "mod-ag-04": {
        "stage": "Advanced",
        "prerequisites": "Python async programming and HTML DOM comprehension. Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Microsoft Learn: Web Scraping & Headless Automation", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/web-scraping/"},
            {"title": "Playwright for Python Official Documentation", "platform": "Playwright Docs", "url": "https://playwright.dev/python/docs/intro"},
            {"title": "Browser-Use: Open-Source Web Automation Agent", "platform": "GitHub Docs", "url": "https://github.com/browser-use/browser-use"}
        ]
    },
    "mod-ag-05": {
        "stage": "Advanced",
        "prerequisites": "Experience deploying agents and API services (AGN-201/301). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Linux Foundation: OpenTelemetry for Distributed Observability", "platform": "Linux Foundation", "url": "https://opentelemetry.io/docs/"},
            {"title": "Langfuse: Open Source LLM Engineering Platform", "platform": "Langfuse Docs", "url": "https://langfuse.com/docs"},
            {"title": "OWASP: Top 10 for Large Language Model Applications", "platform": "OWASP Standard", "url": "https://owasp.org/www-project-top-10-for-large-language-model-applications/"}
        ]
    },
    "mod-ag-06": {
        "stage": "Industry-Ready",
        "prerequisites": "Multi-agent systems and API backend engineering (AGN-101 to AGN-501). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "NPTEL: Enterprise Systems & Multi-Agent Architecture (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105191"},
            {"title": "LangGraph: Human-in-the-Loop & State Management", "platform": "LangChain Academy", "url": "https://langchain-ai.github.io/langgraph/concepts/human_in_the_loop/"},
            {"title": "Scaler: Enterprise Microservices & Agent Architecture", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },

    # ── Track 4: Engineering & Applied Innovation ──
    "mod-eng-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Basic engineering fundamentals. Open to all semesters.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Sensor Technologies & Signal Processing (IIT Delhi)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/108108179"},
            {"title": "Scaler: Python for Engineers & Signal Analysis", "platform": "Scaler", "url": "https://www.scaler.com/topics/python/"},
            {"title": "SciPy Signal Processing Official Documentation", "platform": "SciPy Docs", "url": "https://docs.scipy.org/doc/scipy/reference/signal.html"}
        ]
    },
    "mod-eng-02": {
        "stage": "Intermediate",
        "prerequisites": "Basic 3D geometry & engineering mechanics (ENG-101 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Finite Element Method in Engineering (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/112106135"},
            {"title": "Autodesk: Generative Design & Topology Optimization", "platform": "Autodesk Education", "url": "https://www.autodesk.com/solutions/generative-design"},
            {"title": "FreeCAD Python Scripting & Parametric CAD Guide", "platform": "FreeCAD Wiki", "url": "https://wiki.freecad.org/Power_users_hub"}
        ]
    },
    "mod-eng-03": {
        "stage": "Intermediate",
        "prerequisites": "C++ / Arduino basics and digital logic (ENG-101 recommended). Open to all semesters.",
        "estimated_duration": "12-14 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Embedded Systems Design & TinyML (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105193"},
            {"title": "Harvard edX: Fundamentals of TinyML", "platform": "Harvard / edX", "url": "https://www.edx.org/course/fundamentals-of-tinyml"},
            {"title": "Edge Impulse: Embedded ML Development Documentation", "platform": "Edge Impulse", "url": "https://docs.edgeimpulse.com/"}
        ]
    },
    "mod-eng-04": {
        "stage": "Advanced",
        "prerequisites": "Python and basic computer vision concepts (ENG-101/301). Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Computer Vision & Industrial Quality Inspection (IIT Delhi)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106102064"},
            {"title": "Ultralytics YOLO Official Documentation", "platform": "Ultralytics", "url": "https://docs.ultralytics.com/"},
            {"title": "Roboflow Universe: Industrial Defect Datasets", "platform": "Roboflow", "url": "https://universe.roboflow.com/"}
        ]
    },
    "mod-eng-05": {
        "stage": "Advanced",
        "prerequisites": "Time series analysis and neural network basics (ENG-101/301). Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Reliability Engineering & Maintenance Modeling (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/112107297"},
            {"title": "NASA Prognostics Center of Excellence Datasets", "platform": "NASA Open Science", "url": "https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/"},
            {"title": "Scaler: Time Series Forecasting & Predictive Maintenance", "platform": "Scaler", "url": "https://www.scaler.com/topics/machine-learning/"}
        ]
    },
    "mod-eng-06": {
        "stage": "Industry-Ready",
        "prerequisites": "Embedded hardware, networking, and dashboard design (ENG-101 to ENG-501). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "NPTEL: Industrial Internet of Things (IIoT) (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105195"},
            {"title": "Eclipse Mosquitto MQTT Architecture & Security", "platform": "Official Docs", "url": "https://mosquitto.org/documentation/"},
            {"title": "Grafana Official Production Dashboard Documentation", "platform": "Grafana Docs", "url": "https://grafana.com/docs/grafana/latest/"}
        ]
    },

    # ── Track 5: AI for Entrepreneurship & Business ──
    "mod-biz-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Curiosity in startups and business innovation. Open to all semesters.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Entrepreneurship Essentials & Customer Discovery (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110105067"},
            {"title": "Y Combinator Startup School: How to Talk to Users", "platform": "Y Combinator", "url": "https://www.startupschool.org/"},
            {"title": "Scaler: Market Research & Product Strategy", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-02": {
        "stage": "Intermediate",
        "prerequisites": "Basic spreadsheet literacy (BIZ-101 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Managerial Economics & Financial Modeling (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110106110"},
            {"title": "Corporate Finance Institute (CFI): 3-Statement Financial Modeling", "platform": "CFI", "url": "https://corporatefinanceinstitute.com/resources/financial-modeling/"},
            {"title": "Scaler: Financial Data Analytics with Python", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/"}
        ]
    },
    "mod-biz-03": {
        "stage": "Intermediate",
        "prerequisites": "Basic regression and business metrics (BIZ-201 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "SWAYAM: Quantitative Marketing & Dynamic Pricing (IIM Bangalore)", "platform": "SWAYAM / IIM", "url": "https://swayam.gov.in/"},
            {"title": "Kaggle: Price Optimization & Elasticity Modeling", "platform": "Kaggle", "url": "https://www.kaggle.com/"},
            {"title": "Scaler: A/B Testing & Statistical Experimentation", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/ab-testing/"}
        ]
    },
    "mod-biz-04": {
        "stage": "Advanced",
        "prerequisites": "Business operations comprehension (BIZ-101/201). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "NPTEL: Cyber Law & Intellectual Property Rights (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110105079"},
            {"title": "Stanford CodeX: Center for Legal Informatics Papers", "platform": "Stanford CodeX", "url": "https://law.stanford.edu/codex-the-stanford-center-for-legal-informatics/"},
            {"title": "MeitY: India Digital Personal Data Protection Act (DPDP) Guidelines", "platform": "Government of India", "url": "https://www.meity.gov.in/"}
        ]
    },
    "mod-biz-05": {
        "stage": "Advanced",
        "prerequisites": "Validated business idea and financial projections (BIZ-101/201). Open to all semesters.",
        "estimated_duration": "12-14 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Sequoia Capital: The Art of the Pitch Deck", "platform": "Sequoia Capital", "url": "https://www.sequoiacap.com/"},
            {"title": "Andreessen Horowitz (a16z): Startup Venture Playbook", "platform": "a16z", "url": "https://a16z.com/"},
            {"title": "Scaler: Venture Storytelling & Tech Pitching", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-06": {
        "stage": "Industry-Ready",
        "prerequisites": "Complete business dossier development (BIZ-101 to BIZ-501). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "Startup India Hub: Guidelines & Incubation Schemes", "platform": "Startup India", "url": "https://www.startupindia.gov.in/"},
            {"title": "JDCOEM Innovation & Incubation Center (IIC) Charter", "platform": "JDCOEM Institutional", "url": "https://jdcoem.ac.in"},
            {"title": "Scaler: Tech Product Management & Venture Careers", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },

    # ── Track 6: Creative Design & Digital Media ──
    "mod-med-01": {
        "stage": "Beginner",
        "prerequisites": "None — Absolute Beginner friendly. Visual aesthetics interest. Open to all semesters.",
        "estimated_duration": "8-10 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Google Material Design 3 Guidelines & Design Systems", "platform": "Google Design", "url": "https://m3.material.io/"},
            {"title": "Figma: Design Systems & Component Tokens", "platform": "Figma Help", "url": "https://help.figma.com/hc/en-us/categories/360002042553"},
            {"title": "Scaler: UI/UX Principles & Design Systems", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-med-02": {
        "stage": "Intermediate",
        "prerequisites": "Design system basics (MED-101 recommended). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Nielsen Norman Group: 10 Usability Heuristics", "platform": "NN/g", "url": "https://www.nngroup.com/articles/ten-usability-heuristics/"},
            {"title": "v0 by Vercel: Generative UI Development Documentation", "platform": "Vercel Docs", "url": "https://v0.dev"},
            {"title": "Scaler: Modern Frontend UI Engineering & UX", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-med-03": {
        "stage": "Intermediate",
        "prerequisites": "Visual storytelling and prompt engineering fundamentals (MED-101). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Runway Academy: Generative Video Production Masterclasses", "platform": "Runway Academy", "url": "https://runwayml.com/learn/"},
            {"title": "Luma AI Dream Machine Official Tutorials", "platform": "Luma AI", "url": "https://lumalabs.ai/dream-machine"},
            {"title": "Scaler: Digital Media & Visual Storytelling", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-04": {
        "stage": "Advanced",
        "prerequisites": "Audio recording / video editing basics (MED-301). Open to all semesters.",
        "estimated_duration": "10-12 Hours (Self-paced)",
        "curated_courses": [
            {"title": "ElevenLabs API Documentation & Voice Design", "platform": "ElevenLabs Docs", "url": "https://elevenlabs.io/docs"},
            {"title": "Berklee Online: Sound Design & Foley Fundamentals", "platform": "Berklee Online", "url": "https://online.berklee.edu/"},
            {"title": "Audacity Audio Mastering & Frequency Balancing Guide", "platform": "Audacity Docs", "url": "https://manual.audacityteam.org/"}
        ]
    },
    "mod-med-05": {
        "stage": "Advanced",
        "prerequisites": "3D spatial awareness and basic web technologies. Open to all semesters.",
        "estimated_duration": "12-15 Hours (Self-paced)",
        "curated_courses": [
            {"title": "Spline 3D Design & WebGL Integration Tutorials", "platform": "Spline Docs", "url": "https://spline.design/tutorials"},
            {"title": "Three.js Official Documentation & WebGL Shaders", "platform": "Three.js Docs", "url": "https://threejs.org/docs/"},
            {"title": "Blender Foundation: 3D Retopology & UV Unwrapping", "platform": "Blender Docs", "url": "https://www.blender.org/support/tutorials/"}
        ]
    },
    "mod-med-06": {
        "stage": "Industry-Ready",
        "prerequisites": "Multi-modal digital production experience (MED-101 to MED-501). Open to all semesters.",
        "estimated_duration": "15-20 Hours (Self-paced Capstone)",
        "curated_courses": [
            {"title": "Behance: Case Study Architecture & Creative Portfolios", "platform": "Behance", "url": "https://www.behance.net/"},
            {"title": "Awwwards: Masterclasses in Digital Media & Web Design", "platform": "Awwwards", "url": "https://www.awwwards.com/"},
            {"title": "Scaler: Creative Tech Careers & Portfolio Development", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    }
}

def enrich():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    updated = 0
    for mod_id, meta in MODULE_ENRICHMENTS.items():
        courses_json = json.dumps(meta["curated_courses"])
        cur.execute("""
            UPDATE modules
            SET stage = ?,
                prerequisites = ?,
                estimated_duration = ?,
                curated_courses = ?
            WHERE id = ?;
        """, (meta["stage"], meta["prerequisites"], meta["estimated_duration"], courses_json, mod_id))
        if cur.rowcount > 0:
            updated += 1

    conn.commit()
    conn.close()
    print(f"Enriched {updated} modules with stage, prerequisites, duration, and curated NPTEL/SWAYAM/MS Learn courses.")

if __name__ == "__main__":
    enrich()
