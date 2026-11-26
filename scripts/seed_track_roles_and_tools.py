"""
Seeds all 6 learning tracks and all 36 modules with:
1. Target Industry Roles with Indian market salaries (LPA) and key differentiators.
2. Industry Certifications with issuing bodies, URLs, and skill levels.
3. Role Skills (5-8 required competencies per module).
4. Mandatory AI Tools (5-6 tools per module with name, URL, purpose, and tier).
5. Comprehensive Curated Learning Resources (6-8 courses/docs per module from NPTEL, SWAYAM, MS Learn, Coursera, Hugging Face, official docs, etc.).
"""
import json
import sqlite3

TRACK_ENRICHMENTS = {
    "trk-01": {
        "target_roles": [
            {"title": "AI Software Engineer", "salary_lpa": "₹12–28 LPA", "description": "Builds LLM-integrated apps, autonomous agents, and AI pair-programming systems.", "key_differentiator": "End-to-end full-lifecycle AI integration"},
            {"title": "Full-Stack AI Developer", "salary_lpa": "₹10–22 LPA", "description": "Develops responsive modern frontends hooked to scalable AI backend pipelines.", "key_differentiator": "Frontend UX + AI API orchestration"},
            {"title": "DevOps / LLMOps Engineer", "salary_lpa": "₹14–30 LPA", "description": "Manages automated CI/CD, containerization, model monitoring, and latency guardrails.", "key_differentiator": "Production reliability & low latency"},
            {"title": "ML Platform Engineer", "salary_lpa": "₹18–35 LPA", "description": "Architects infrastructure for scalable model inference, vector indices, and caching.", "key_differentiator": "High-throughput distributed systems"},
            {"title": "Software Architect (AI-Augmented)", "salary_lpa": "₹20–45 LPA", "description": "Synthesizes modular system architecture leveraging AI coding assistants & formal verification.", "key_differentiator": "System design & governance"}
        ],
        "certifications": [
            {"name": "GitHub Copilot Fundamentals", "issuer": "Microsoft / GitHub", "url": "https://learn.microsoft.com/en-us/training/paths/copilot/", "level": "Beginner"},
            {"name": "AZ-204: Azure Developer Associate", "issuer": "Microsoft", "url": "https://learn.microsoft.com/en-us/certifications/azure-developer/", "level": "Intermediate"},
            {"name": "AWS Certified Developer – Associate", "issuer": "AWS", "url": "https://aws.amazon.com/certification/certified-developer-associate/", "level": "Intermediate"},
            {"name": "Docker Certified Associate (DCA)", "issuer": "Docker Inc.", "url": "https://training.mirantis.com/dca-certification-exam/", "level": "Advanced"},
            {"name": "Certified Kubernetes Application Developer (CKAD)", "issuer": "CNCF / Linux Foundation", "url": "https://www.cncf.io/certification/ckad/", "level": "Advanced"}
        ]
    },
    "trk-02": {
        "target_roles": [
            {"title": "Data Scientist", "salary_lpa": "₹10–25 LPA", "description": "Builds statistical models, feature stores, and predictive machine learning systems.", "key_differentiator": "Statistical rigor & predictive analytics"},
            {"title": "Machine Learning Engineer", "salary_lpa": "₹14–30 LPA", "description": "Designs scalable training and low-latency model inference serving architectures.", "key_differentiator": "Production-grade model deployment"},
            {"title": "Data Analyst / BI Specialist", "salary_lpa": "₹6–16 LPA", "description": "Delivers business intelligence, automated KPI dashboards, and data hygiene pipelines.", "key_differentiator": "Business insight delivery & storytelling"},
            {"title": "NLP / LLM Engineer", "salary_lpa": "₹18–40 LPA", "description": "Fine-tunes foundation models, architects hybrid RAG, and manages vector indices.", "key_differentiator": "Specialized language model optimization"},
            {"title": "MLOps Engineer", "salary_lpa": "₹16–35 LPA", "description": "Implements continuous ML training, drift detection, feature stores, and model governance.", "key_differentiator": "Pipeline automation & model lifecycle"}
        ],
        "certifications": [
            {"name": "Google Professional ML Engineer", "issuer": "Google Cloud", "url": "https://cloud.google.com/certification/machine-learning-engineer", "level": "Advanced"},
            {"name": "AWS Certified Machine Learning – Specialty", "issuer": "AWS", "url": "https://aws.amazon.com/certification/certified-machine-learning-specialty/", "level": "Advanced"},
            {"name": "Microsoft Azure AI Engineer (AI-102)", "issuer": "Microsoft", "url": "https://learn.microsoft.com/en-us/certifications/azure-ai-engineer/", "level": "Intermediate"},
            {"name": "Hugging Face NLP Certificate", "issuer": "Hugging Face", "url": "https://huggingface.co/learn/nlp-course", "level": "Intermediate"},
            {"name": "DeepLearning.AI MLOps Specialization", "issuer": "Coursera / deeplearning.ai", "url": "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops", "level": "Advanced"}
        ]
    },
    "trk-03": {
        "target_roles": [
            {"title": "AI Automation Engineer", "salary_lpa": "₹10–24 LPA", "description": "Builds autonomous n8n/Make workflows integrated with LLM tool-calling backends.", "key_differentiator": "Hybrid visual automation + pro-code"},
            {"title": "AI Agent Developer", "salary_lpa": "₹14–32 LPA", "description": "Architects multi-agent swarms, role delegation graphs, and stateful memory loops.", "key_differentiator": "Autonomous goal-seeking agent systems"},
            {"title": "Process Automation Specialist (RPA+AI)", "salary_lpa": "₹8–18 LPA", "description": "Automates legacy enterprise processes bridging UiPath/Power Automate with AI.", "key_differentiator": "Enterprise legacy modernization"},
            {"title": "LLMOps & Agent Reliability Engineer", "salary_lpa": "₹16–35 LPA", "description": "Manages execution guardrails, token budget tracing, and sandbox security.", "key_differentiator": "Safety, security, and cost governance"},
            {"title": "Conversational AI Engineer", "salary_lpa": "₹10–22 LPA", "description": "Builds omnichannel conversational bots, voice agents, and WhatsApp AI channels.", "key_differentiator": "Real-time human-like interactions"}
        ],
        "certifications": [
            {"name": "n8n Advanced Developer Certification", "issuer": "n8n", "url": "https://docs.n8n.io/learning-and-resources/certifications/", "level": "Intermediate"},
            {"name": "Microsoft Power Automate RPA Developer Associate", "issuer": "Microsoft", "url": "https://learn.microsoft.com/en-us/certifications/power-automate-rpa-developer-associate/", "level": "Intermediate"},
            {"name": "DeepLearning.AI AI Agents in LangGraph", "issuer": "DeepLearning.AI", "url": "https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/", "level": "Intermediate"},
            {"name": "UiPath RPA Developer Foundation", "issuer": "UiPath", "url": "https://academy.uipath.com", "level": "Beginner"},
            {"name": "AWS Certified Developer – Automation Track", "issuer": "AWS", "url": "https://aws.amazon.com/certification/", "level": "Intermediate"}
        ]
    },
    "trk-04": {
        "target_roles": [
            {"title": "Embedded AI / Edge ML Engineer", "salary_lpa": "₹8–20 LPA", "description": "Deploys quantized TinyML neural networks on microcontrollers and Jetson edges.", "key_differentiator": "Resource-constrained hardware optimization"},
            {"title": "IoT Systems Engineer", "salary_lpa": "₹8–18 LPA", "description": "Builds sensor telemetry pipelines with MQTT, OPC-UA, and time-series databases.", "key_differentiator": "Industrial connectivity & protocols"},
            {"title": "Industrial Computer Vision Engineer", "salary_lpa": "₹12–28 LPA", "description": "Deploys real-time YOLO defect inspection systems in smart manufacturing.", "key_differentiator": "Sub-millisecond optical inspection"},
            {"title": "Predictive Maintenance Engineer", "salary_lpa": "₹10–24 LPA", "description": "Models Remaining Useful Life (RUL) and equipment degradation anomalies.", "key_differentiator": "Zero-unplanned-downtime algorithms"},
            {"title": "Robotics & Applied ML Engineer", "salary_lpa": "₹14–30 LPA", "description": "Develops autonomous perception, kinematics, and digital twin simulation models.", "key_differentiator": "Physical-to-digital twin integration"}
        ],
        "certifications": [
            {"name": "Professional Certificate in TinyML", "issuer": "Harvard / Google (edX)", "url": "https://www.edx.org/professional-certificate/harvardx-tiny-machine-learning", "level": "Intermediate"},
            {"name": "NVIDIA DLI: AI for Jetson / Edge", "issuer": "NVIDIA", "url": "https://www.nvidia.com/en-us/training/", "level": "Intermediate"},
            {"name": "Edge Impulse Certified Developer", "issuer": "Edge Impulse", "url": "https://edgeimpulse.com", "level": "Intermediate"},
            {"name": "Microsoft Certified: Azure IoT Developer", "issuer": "Microsoft", "url": "https://learn.microsoft.com/en-us/certifications/azure-iot-developer-specialty/", "level": "Intermediate"},
            {"name": "AWS Certified IoT Specialty", "issuer": "AWS", "url": "https://aws.amazon.com/certification/", "level": "Advanced"}
        ]
    },
    "trk-05": {
        "target_roles": [
            {"title": "AI Product Manager", "salary_lpa": "₹14–32 LPA", "description": "Defines product roadmaps, probabilistic UX, and unit economics for AI applications.", "key_differentiator": "Data-first roadmapping & token ROI"},
            {"title": "Tech Startup Founder / Co-Founder", "salary_lpa": "Equity + High Upside", "description": "Builds zero-to-one ventures leveraging AI for hyper-lean operational efficiency.", "key_differentiator": "Rapid prototyping & venture velocity"},
            {"title": "AI Strategy Consultant", "salary_lpa": "₹16–40 LPA", "description": "Advises enterprise leaders on AI adoption, governance, and business value realization.", "key_differentiator": "C-suite advisory & ROI modeling"},
            {"title": "Growth Hacker / AI Marketing Lead", "salary_lpa": "₹8–20 LPA", "description": "Orchestrates automated acquisition funnels, A/B pricing tests, and viral loops.", "key_differentiator": "Algorithmic conversion optimization"},
            {"title": "Venture Analyst (VC / Angel)", "salary_lpa": "₹12–24 LPA", "description": "Evaluates tech startups, AI defensibility, unit economics, and market sizing.", "key_differentiator": "Due diligence & AI moat evaluation"}
        ],
        "certifications": [
            {"name": "Microsoft AI-900: Azure AI Fundamentals", "issuer": "Microsoft", "url": "https://learn.microsoft.com/en-us/certifications/azure-ai-fundamentals/", "level": "Beginner"},
            {"name": "Product Management Certificate (PMC)", "issuer": "Product School", "url": "https://productschool.com", "level": "Intermediate"},
            {"name": "Google Digital Marketing Certificate", "issuer": "Google / Coursera", "url": "https://grow.google/certificates/", "level": "Beginner"},
            {"name": "SWAYAM / IIM: Entrepreneurship Certificate", "issuer": "IIM Bangalore / SWAYAM", "url": "https://swayam.gov.in", "level": "Intermediate"},
            {"name": "Y Combinator Startup School Credential", "issuer": "Y Combinator", "url": "https://www.startupschool.org", "level": "All Levels"}
        ]
    },
    "trk-06": {
        "target_roles": [
            {"title": "Creative AI Director", "salary_lpa": "₹14–35 LPA", "description": "Directs end-to-end multi-modal creative campaigns orchestrating AI generative stacks.", "key_differentiator": "Aesthetic curation & agency leadership"},
            {"title": "AI Brand Designer / Visual Identity Lead", "salary_lpa": "₹8–20 LPA", "description": "Synthesizes generative brand systems, design tokens, and commercial asset libraries.", "key_differentiator": "Brand consistency & token design"},
            {"title": "Motion Designer / Generative Video Creator", "salary_lpa": "₹8–18 LPA", "description": "Produces cinematic commercial video campaigns using Runway, Kling, and DaVinci.", "key_differentiator": "Generative camera motion choreography"},
            {"title": "AI UI/UX Designer", "salary_lpa": "₹10–22 LPA", "description": "Prototypes responsive generative UI, user journeys, and Figma design tokens.", "key_differentiator": "Generative wireframing & rapid UX"},
            {"title": "Content Strategist & Synthetic Media Producer", "salary_lpa": "₹6–16 LPA", "description": "Generates localized multi-lingual voice, audio, and visual campaigns at scale.", "key_differentiator": "Cross-cultural content scaling"}
        ],
        "certifications": [
            {"name": "Adobe Certified Professional: Visual Design", "issuer": "Adobe", "url": "https://certification.adobe.com", "level": "Intermediate"},
            {"name": "Google UX Design Professional Certificate", "issuer": "Google / Coursera", "url": "https://grow.google/certificates/ux-design/", "level": "Beginner"},
            {"name": "Figma Professional Certificate", "issuer": "Figma / Coursera", "url": "https://figma.com", "level": "Intermediate"},
            {"name": "NVIDIA Generative AI for Creative Professionals", "issuer": "NVIDIA DLI", "url": "https://www.nvidia.com/en-us/training/", "level": "Intermediate"},
            {"name": "Meta Social Media Marketing Certificate", "issuer": "Meta / Coursera", "url": "https://www.coursera.org/professional-certificates/facebook-social-media-marketing", "level": "Beginner"}
        ]
    }
}

MODULE_ENRICHMENTS = {
    # ── Track 1: AI-Assisted Software Development ──
    "mod-swe-01": {
        "role_skills": ["Python Fluency", "Git Version Control", "IDE Prompt Engineering", "AST Codebase Navigation", "Inline Refactoring", "Context Window Management"],
        "ai_tools": [
            {"name": "GitHub Copilot", "url": "https://github.com/features/copilot", "purpose": "Inline code generation and Copilot Chat workspace mapping", "tier": "Academic / Paid"},
            {"name": "Cursor IDE", "url": "https://cursor.com", "purpose": "Multi-file AI editing and AST-indexed semantic search", "tier": "Freemium"},
            {"name": "Codeium", "url": "https://codeium.com", "purpose": "Free AI coding assistant with multi-IDE extension support", "tier": "Free"},
            {"name": "Claude / ChatGPT", "url": "https://claude.ai", "purpose": "Architectural planning and code logic explanation", "tier": "Freemium"},
            {"name": "Continue.dev", "url": "https://continue.dev", "purpose": "Open-source local LLM coding extension for VS Code", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Programming & Modern Software Tools (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105225"},
            {"title": "Microsoft Learn: Introduction to GitHub Copilot", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/"},
            {"title": "Harvard CS50P: Introduction to Programming with Python", "platform": "edX / Harvard (Free)", "url": "https://cs50.harvard.edu/python/"},
            {"title": "roadmap.sh: Python Developer Roadmap", "platform": "Community Guide", "url": "https://roadmap.sh/python"},
            {"title": "The Odin Project: Clean Coding & Foundations", "platform": "The Odin Project (Free)", "url": "https://theodinproject.com"},
            {"title": "Scaler: Clean Code & Modern AI Workflows", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-swe-02": {
        "role_skills": ["Test-Driven Development (TDD)", "Pytest Fixtures & Parametrization", "Mutation Testing", "Branch Coverage ≥90%", "Static Code Quality Gates", "Pre-commit SAST Hooks"],
        "ai_tools": [
            {"name": "Codium AI (Qodo)", "url": "https://codium.ai", "purpose": "Autonomous unit and regression test suite generation", "tier": "Freemium"},
            {"name": "Semgrep", "url": "https://semgrep.dev", "purpose": "Lightweight static code analysis with custom rule synthesis", "tier": "Free & Open Source"},
            {"name": "SonarQube Community", "url": "https://sonarqube.org", "purpose": "Automated code smell and cyclomatic complexity detection", "tier": "Free & Open Source"},
            {"name": "GitHub Copilot", "url": "https://github.com/features/copilot", "purpose": "Boundary test case prompt synthesis", "tier": "Academic / Paid"},
            {"name": "DeepSource", "url": "https://deepsource.com", "purpose": "Automated code review and security issue remediation", "tier": "Free for Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Software Engineering & Automated Testing (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105182"},
            {"title": "Microsoft Learn: Shift-Left DevOps Testing Strategy", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/devops/develop/shift-left-make-testing-fast-reliable"},
            {"title": "Pytest Official Documentation & Test Fixtures", "platform": "Official Docs", "url": "https://docs.pytest.org/en/stable/"},
            {"title": "Real Python: Test-Driven Development with Python Guide", "platform": "Real Python (Free)", "url": "https://realpython.com/test-driven-development-of-a-django-restful-api/"},
            {"title": "TestDriven.io: Modern Python Testing Guide", "platform": "TestDriven.io (Free)", "url": "https://testdriven.io"},
            {"title": "Scaler: Test-Driven Development (TDD) Mastery", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/test-driven-development/"}
        ]
    },
    "mod-swe-03": {
        "role_skills": ["OpenAPI 3.1 Schema Design", "JWT Auth & Refresh Token Flow", "Role-Based Access Control (RBAC)", "Pydantic v2 Validation", "Alembic Database Migrations", "API Gateway & Latency Profiling"],
        "ai_tools": [
            {"name": "Postman AI (Postbot)", "url": "https://postman.com", "purpose": "Automated API contract testing and documentation generation", "tier": "Freemium"},
            {"name": "Speakeasy", "url": "https://speakeasyapi.dev", "purpose": "AI SDK generation from OpenAPI schemas", "tier": "Freemium"},
            {"name": "Zuplo", "url": "https://zuplo.com", "purpose": "AI-powered edge API gateway and rate-limiting enforcement", "tier": "Freemium"},
            {"name": "GitHub Copilot", "url": "https://github.com/features/copilot", "purpose": "FastAPI router and ORM model scaffolding", "tier": "Academic / Paid"},
            {"name": "Claude / ChatGPT", "url": "https://claude.ai", "purpose": "Microservice decomposition and architectural design reviews", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Cloud Computing & Distributed Systems (IIT Patna)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105168"},
            {"title": "Microsoft Learn: Design RESTful APIs Best Practices", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design"},
            {"title": "FastAPI Official Production Guide & OpenAPI Schema", "platform": "Official Docs", "url": "https://fastapi.tiangolo.com"},
            {"title": "freeCodeCamp: REST API Design & Architecture Tutorial", "platform": "freeCodeCamp (YouTube)", "url": "https://youtube.com/freecodecamp"},
            {"title": "roadmap.sh: Backend & API Design Roadmap", "platform": "Community Guide", "url": "https://roadmap.sh/api-design"},
            {"title": "Scaler: Scalable Backend System Design", "platform": "Scaler", "url": "https://www.scaler.com/topics/system-design/"}
        ]
    },
    "mod-swe-04": {
        "role_skills": ["Autonomous Terminal AI Workflows", "Git Interactive Rebase & Bisect", "Multi-file Autonomous Code Edits", "Pre-commit Hook Automation", "AI PR Review Pipelines", "Agentic Debugging"],
        "ai_tools": [
            {"name": "Claude Code", "url": "https://claude.ai/code", "purpose": "Terminal-based agent for deep codebase exploration and multi-file refactoring", "tier": "Commercial CLI"},
            {"name": "Aider", "url": "https://aider.chat", "purpose": "Terminal AI pair programming with automatic git commit creation", "tier": "Free & Open Source"},
            {"name": "Sweep AI", "url": "https://sweep.dev", "purpose": "Autonomous bug fix and feature generation from GitHub issues to PRs", "tier": "Freemium"},
            {"name": "GitHub Actions", "url": "https://docs.github.com/en/actions", "purpose": "Event-driven workflow orchestration and automated PR reviews", "tier": "Freemium"},
            {"name": "Continue.dev", "url": "https://continue.dev", "purpose": "Open-source terminal and IDE agent connector", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "Anthropic Claude Code CLI Documentation & Workflows", "platform": "Official Docs", "url": "https://docs.anthropic.com/claude-code"},
            {"title": "Aider: AI Pair Programming in Terminal Documentation", "platform": "Official Docs", "url": "https://aider.chat/docs/"},
            {"title": "Microsoft Learn: Automate Git and GitHub Workflows", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/automate-workflow-github-actions/"},
            {"title": "Pro Git Book (Complete Official Reference)", "platform": "Git SCM (Free)", "url": "https://git-scm.com/book/en/v2"},
            {"title": "freeCodeCamp: Advanced Git & GitHub Workflows", "platform": "freeCodeCamp (YouTube)", "url": "https://youtube.com/freecodecamp"},
            {"title": "Scaler: DevOps & Continuous Delivery Mastery", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-swe-05": {
        "role_skills": ["Model Context Protocol (MCP)", "FastMCP Python Server Development", "AI Tool Engineering (@mcp.tool)", "Agent Permission Sandboxing", "Claude Desktop & CLI MCP Integration", "Read/Write Boundary Security"],
        "ai_tools": [
            {"name": "FastMCP (Python)", "url": "https://gofastmcp.com", "purpose": "High-level framework for building Model Context Protocol servers in Python", "tier": "Free & Open Source"},
            {"name": "MCP Inspector", "url": "https://github.com/modelcontextprotocol/inspector", "purpose": "Interactive developer UI for testing and debugging MCP tools", "tier": "Free & Open Source"},
            {"name": "Claude Desktop", "url": "https://claude.ai/download", "purpose": "AI client that natively connects to local MCP servers for agent tool calling", "tier": "Free Tier"},
            {"name": "Claude Code CLI", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code", "purpose": "Terminal agent with native MCP server integration", "tier": "Commercial CLI"},
            {"name": "Semgrep", "url": "https://semgrep.dev", "purpose": "Static code analysis to audit MCP tool input validation and sanitization", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "FastMCP Official Documentation & Getting Started", "platform": "Official Docs", "url": "https://gofastmcp.com/getting-started/welcome"},
            {"title": "Anthropic Model Context Protocol Specification", "platform": "Anthropic Standard (Free)", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/mcp"},
            {"title": "Model Context Protocol Explained (Video Guide)", "platform": "YouTube (Free)", "url": "https://www.youtube.com/watch?v=5-YnwCFWqUQ"},
            {"title": "MCP GitHub Organization & Example Servers", "platform": "GitHub Community (Free)", "url": "https://github.com/modelcontextprotocol"},
            {"title": "Microsoft Learn: Secure Cloud Application Development", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/secure-your-cloud-apps/"},
            {"title": "OWASP Top 10 for Large Language Model Applications", "platform": "OWASP Standard (Free)", "url": "https://owasp.org/www-project-top-10-for-large-language-model-applications/"}
        ]
    },
    "mod-swe-06": {
        "role_skills": ["Multi-stage Dockerfile Optimization", "Zero-downtime CI/CD Pipelines", "Kubernetes (K8s) Deployment Fundamentals", "Cloud Health Checks & Auto-scaling", "Live System Architecture Defense", "Technical Interview Problem Solving"],
        "ai_tools": [
            {"name": "Docker", "url": "https://docs.docker.com", "purpose": "Containerization with minimal Alpine multi-stage build layers", "tier": "Free & Open Source"},
            {"name": "GitHub Actions", "url": "https://docs.github.com/en/actions", "purpose": "Production automated build, test, and container publish pipeline", "tier": "Freemium"},
            {"name": "Railway / Render", "url": "https://railway.app", "purpose": "Zero-configuration cloud staging and production deployment", "tier": "Freemium"},
            {"name": "Pulumi AI", "url": "https://pulumi.com", "purpose": "Natural language infrastructure-as-code generation", "tier": "Freemium"},
            {"name": "Weights & Biases / LangSmith", "url": "https://smith.langchain.com", "purpose": "Production telemetry, trace visualization, and error logging", "tier": "Freemium"},
            {"name": "Claude / ChatGPT", "url": "https://claude.ai", "purpose": "System design mock interview interrogation and code defense", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "NPTEL: DevOps & Cloud Architecture (IIT Roorkee)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106107257"},
            {"title": "Docker: Production Multi-Stage Build Best Practices", "platform": "Docker Docs (Free)", "url": "https://docs.docker.com/develop/develop-images/dockerfile_best-practices/"},
            {"title": "Scaler: System Design & Mock Interview Preparation", "platform": "Scaler", "url": "https://www.scaler.com/topics/system-design/"},
            {"title": "CKAD Study Guide & Practical Exercises", "platform": "GitHub Community (Free)", "url": "https://github.com/dgkanatsios/CKAD-exercises"},
            {"title": "NeetCode: Data Structures, Algorithms & System Design", "platform": "NeetCode (Free)", "url": "https://neetcode.io"},
            {"title": "Microsoft Learn: Deploy Applications with Azure DevOps", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/deploy-applications-with-azure-devops/"},
            {"title": "Full Stack Deep Learning: Production Engineering Bootcamp", "platform": "UC Berkeley / FSDL (Free)", "url": "https://fullstackdeeplearning.com"},
            {"title": "Scaler: Software Engineering Career Portfolio & Viva Prep", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },

    # ── Track 2: Data Analytics & Machine Learning ──
    "mod-da-01": {
        "role_skills": ["Pandas & NumPy Fluency", "Missing Value Imputation Strategies", "Outlier Detection (IQR / Z-score)", "Exploratory Data Analysis (EDA)", "SQL Aggregations & Joins", "Matplotlib / Seaborn Storytelling"],
        "ai_tools": [
            {"name": "Julius AI", "url": "https://julius.ai", "purpose": "Conversational data analysis, statistical modeling, and charting", "tier": "Freemium"},
            {"name": "Mito", "url": "https://trymito.io", "purpose": "Spreadsheet interface that automatically generates Python Pandas code", "tier": "Free & Open Source"},
            {"name": "YData Profiling", "url": "https://ydata-profiling.ydata.ai", "purpose": "One-line automated exploratory data analysis reports", "tier": "Free & Open Source"},
            {"name": "Microsoft LIDA", "url": "https://github.com/microsoft/lida", "purpose": "Grammar-agnostic AI library for automated chart generation", "tier": "Free & Open Source"},
            {"name": "ChatGPT Advanced Data Analysis", "url": "https://chat.openai.com", "purpose": "Rapid data profiling and statistical sanity checks", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Python for Data Science (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106183"},
            {"title": "Kaggle Learn: Data Cleaning & Exploratory Analysis", "platform": "Kaggle (Free)", "url": "https://kaggle.com/learn/data-cleaning"},
            {"title": "Microsoft Learn: Analyze Data with Python", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/analyze-data-with-python/"},
            {"title": "Pandas Official Documentation & 10-Minute Guide", "platform": "Official Docs", "url": "https://pandas.pydata.org/docs/"},
            {"title": "StatQuest with Josh Starmer: Statistics Fundamentals", "platform": "StatQuest (YouTube, Free)", "url": "https://youtube.com/@statquest"},
            {"title": "Scaler: Data Wrangling & Preprocessing with Pandas", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/"}
        ]
    },
    "mod-da-02": {
        "role_skills": ["Scikit-learn Pipeline Construction", "Hyperparameter Search (Grid / Bayesian)", "Cross-Validation Schemes", "AutoML Framework Benchmarking", "Feature Importance Attribution", "Ensemble Modeling (XGBoost / LightGBM)"],
        "ai_tools": [
            {"name": "PyCaret", "url": "https://pycaret.org", "purpose": "Low-code machine learning library for automated model comparison", "tier": "Free & Open Source"},
            {"name": "Microsoft FLAML", "url": "https://microsoft.github.io/FLAML/", "purpose": "Fast and lightweight automated ML and tuning library", "tier": "Free & Open Source"},
            {"name": "Weights & Biases Sweeps", "url": "https://wandb.ai/site/sweeps", "purpose": "Automated hyperparameter optimization and sweep visualization", "tier": "Freemium"},
            {"name": "Evidently AI", "url": "https://evidentlyai.com", "purpose": "Evaluation reports for ML models during cross-validation", "tier": "Free & Open Source"},
            {"name": "GitHub Copilot", "url": "https://github.com/features/copilot", "purpose": "Scikit-learn pipeline boilerplate synthesis", "tier": "Academic / Paid"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Applied Machine Learning (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106139"},
            {"title": "fast.ai: Practical Deep Learning for Coders", "platform": "fast.ai (Free)", "url": "https://course.fast.ai"},
            {"title": "PyCaret Official Documentation & Tutorials", "platform": "Official Docs", "url": "https://pycaret.readthedocs.io"},
            {"title": "Kaggle: Intro to Machine Learning Course", "platform": "Kaggle (Free)", "url": "https://kaggle.com/learn/intro-to-machine-learning"},
            {"title": "Scikit-Learn Official User Guide", "platform": "Official Docs", "url": "https://scikit-learn.org/stable/user_guide.html"},
            {"title": "Machine Learning Mastery: Applied ML Tutorials", "platform": "ML Mastery (Free)", "url": "https://machinelearningmastery.com"}
        ]
    },
    "mod-da-03": {
        "role_skills": ["SHAP (Shapley Values) Interpretation", "LIME Local Explanations", "Algorithmic Bias Auditing", "Fairlearn Metrics (Demographic Parity)", "Model Card Documentation", "EU AI Act Compliance Basics"],
        "ai_tools": [
            {"name": "SHAP", "url": "https://shap.readthedocs.io", "purpose": "Game-theoretic approach to explain model predictions", "tier": "Free & Open Source"},
            {"name": "Fairlearn", "url": "https://fairlearn.org", "purpose": "Assess and improve fairness of artificial intelligence systems", "tier": "Free & Open Source"},
            {"name": "Alibi Explain", "url": "https://docs.seldon.io/projects/alibi", "purpose": "Algorithms for machine learning model inspection and interpretability", "tier": "Free & Open Source"},
            {"name": "InterpretML", "url": "https://interpret.ml", "purpose": "Microsoft framework for training glassbox models and blackbox explanations", "tier": "Free & Open Source"},
            {"name": "Google What-If Tool", "url": "https://pair-code.github.io/what-if-tool/", "purpose": "Interactive visual interface to probe ML models without code", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Ethical AI & Responsible Data Science (IIT Bombay)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106101211"},
            {"title": "Microsoft Learn: Responsible AI Business Principles", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/responsible-ai-business-principles/"},
            {"title": "Google PAIR: People + AI Guidebook & Explorables", "platform": "Google Research (Free)", "url": "https://pair.withgoogle.com/explorables/"},
            {"title": "Fairlearn Official Documentation & Assessment Guide", "platform": "Official Docs", "url": "https://fairlearn.org/main/user_guide/"},
            {"title": "DeepLearning.AI: AI for Everyone by Andrew Ng", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/learn/ai-for-everyone"},
            {"title": "Scaler: Ethical AI & Fairness in Machine Learning", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/"}
        ]
    },
    "mod-da-04": {
        "role_skills": ["Text Chunking Strategies", "Dense & Sparse Embeddings", "Vector Similarity Search (Cosine / HNSW)", "Hybrid Retrieval (BM25 + Dense)", "LangChain / LlamaIndex Pipeline Design", "Hallucination Filtering"],
        "ai_tools": [
            {"name": "Qdrant", "url": "https://qdrant.tech", "purpose": "High-performance vector database with rich payload filtering", "tier": "Free & Open Source"},
            {"name": "LangChain", "url": "https://langchain.com", "purpose": "Composable framework for LLM orchestration and document QA", "tier": "Free & Open Source"},
            {"name": "LlamaIndex", "url": "https://llamaindex.ai", "purpose": "Data framework connecting custom data sources to LLMs", "tier": "Free & Open Source"},
            {"name": "Chroma DB", "url": "https://trychroma.com", "purpose": "Lightweight embedded open-source vector store for fast prototyping", "tier": "Free & Open Source"},
            {"name": "Pinecone", "url": "https://pinecone.io", "purpose": "Fully managed cloud-native vector search service", "tier": "Freemium"},
            {"name": "OpenAI Embeddings", "url": "https://platform.openai.com/docs/guides/embeddings", "purpose": "Industry benchmark text-embedding-3 models", "tier": "API Metered"}
        ],
        "curated_courses": [
            {"title": "DeepLearning.AI: Building Systems with the ChatGPT API", "platform": "DeepLearning.AI (Free)", "url": "https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/"},
            {"title": "Qdrant Official Documentation & Vector Search Tutorials", "platform": "Official Docs", "url": "https://qdrant.tech/documentation/"},
            {"title": "LlamaIndex Official Documentation & Guidebooks", "platform": "Official Docs", "url": "https://docs.llamaindex.ai"},
            {"title": "Microsoft Learn: Implement Knowledge Mining with Azure AI Search", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search"},
            {"title": "NPTEL: Deep Learning for NLP (IIT Ropar)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106104196"},
            {"title": "Hugging Face: Building Production RAG Applications", "platform": "Hugging Face (Free)", "url": "https://huggingface.co/learn"},
            {"title": "Scaler: Vector Databases & Information Retrieval", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/"}
        ]
    },
    "mod-da-05": {
        "role_skills": ["LoRA & QLoRA Parameter Efficient Tuning", "Model Quantization (4-bit / 8-bit AWQ)", "Instruction Tuning Dataset Formatting", "Hugging Face PEFT & TRL", "Unsloth Optimization", "LLM Evaluation Benchmarking"],
        "ai_tools": [
            {"name": "Unsloth AI", "url": "https://unsloth.ai", "purpose": "Ultra-fast LLM fine-tuning library with 80% memory reduction", "tier": "Free & Open Source"},
            {"name": "Hugging Face Transformers", "url": "https://huggingface.co", "purpose": "Universal library and hub for open-source foundation models", "tier": "Free & Open Source"},
            {"name": "Axolotl", "url": "https://github.com/axolotl-ai-cloud/axolotl", "purpose": "Streamlined configuration-driven LLM fine-tuning platform", "tier": "Free & Open Source"},
            {"name": "LM Studio", "url": "https://lmstudio.ai", "purpose": "Run quantized open-source LLMs locally on desktop hardware", "tier": "Free"},
            {"name": "Ollama", "url": "https://ollama.ai", "purpose": "Get up and running with large language models locally via CLI", "tier": "Free & Open Source"},
            {"name": "Weights & Biases", "url": "https://wandb.ai", "purpose": "Track fine-tuning loss curves, GPU utilization, and checkpoints", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Hugging Face: Open-Source LLM Fine-Tuning Course", "platform": "Hugging Face (Free)", "url": "https://huggingface.co/learn/nlp-course"},
            {"title": "NPTEL: Deep Learning for NLP (IIT Ropar)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106104196"},
            {"title": "DeepLearning.AI: Finetuning Large Language Models", "platform": "DeepLearning.AI (Free)", "url": "https://www.deeplearning.ai/short-courses/finetuning-large-language-models/"},
            {"title": "Unsloth AI Fast Fine-Tuning Guide & Colabs", "platform": "Official Docs", "url": "https://docs.unsloth.ai"},
            {"title": "fast.ai: Deep Learning Part 2 (Advanced NLP)", "platform": "fast.ai (Free)", "url": "https://course.fast.ai/Lessons/part2.html"},
            {"title": "Scaler: Transformer Architectures & LLM Engineering", "platform": "Scaler", "url": "https://www.scaler.com/topics/nlp/"},
            {"title": "LLM Visualization by Brendan Bycroft (3D Interactive)", "platform": "Interactive Web (Free)", "url": "https://bbycroft.net/llm"}
        ]
    },
    "mod-da-06": {
        "role_skills": ["MLflow Model Registry & Lineage", "FastAPI Low-Latency Model Serving (<100ms)", "Data & Concept Drift Monitoring", "Docker Model Packaging", "Kubernetes / BentoML Deployment", "End-to-End System Defense Viva"],
        "ai_tools": [
            {"name": "MLflow", "url": "https://mlflow.org", "purpose": "End-to-end machine learning lifecycle management and model registry", "tier": "Free & Open Source"},
            {"name": "Evidently AI", "url": "https://evidentlyai.com", "purpose": "Production data drift detection and model performance monitoring", "tier": "Free & Open Source"},
            {"name": "BentoML", "url": "https://bentoml.com", "purpose": "Unified framework for building and shipping reliable AI applications", "tier": "Free & Open Source"},
            {"name": "DVC (Data Version Control)", "url": "https://dvc.org", "purpose": "Git-like version control for machine learning datasets and models", "tier": "Free & Open Source"},
            {"name": "Prefect", "url": "https://prefect.io", "purpose": "Modern workflow orchestration for data science and ML pipelines", "tier": "Freemium"},
            {"name": "Kubeflow", "url": "https://kubeflow.org", "purpose": "Cloud-native machine learning platform for Kubernetes", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Big Data Computing & MLOps (IIT Patna)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106107254"},
            {"title": "MLflow: Production Model Tracking & Serving Documentation", "platform": "Official Docs", "url": "https://mlflow.org/docs/latest/index.html"},
            {"title": "DeepLearning.AI: MLOps Specialization", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/specializations/machine-learning-engineering-for-production-mlops"},
            {"title": "Full Stack Deep Learning: Production AI Systems", "platform": "UC Berkeley (Free)", "url": "https://fullstackdeeplearning.com/course/2022/"},
            {"title": "Made With ML by Goku Mohandas (Production MLOps Guide)", "platform": "Made With ML (Free)", "url": "https://madewithml.com"},
            {"title": "DVC Official Documentation & MLOps Tutorials", "platform": "Official Docs", "url": "https://dvc.org/doc"},
            {"title": "Evidently AI: ML System Monitoring Best Practices", "platform": "Official Docs", "url": "https://docs.evidentlyai.com"},
            {"title": "Scaler: Production MLOps & Career Portfolio Guide", "platform": "Scaler", "url": "https://www.scaler.com/topics/data-science/mlops/"}
        ]
    },

    # ── Track 3: Automation & AI Agents ──
    "mod-ag-01": {
        "role_skills": ["Zero-shot / Few-shot Prompting", "Chain-of-Thought (CoT) Prompting", "LLM Tool Calling & Function Signatures", "ReAct Agent Loop Dynamics", "JSON Structured Output Parsing", "Prompt Versioning"],
        "ai_tools": [
            {"name": "ChatGPT (OpenAI)", "url": "https://chat.openai.com", "purpose": "Prompt experimentation and function calling parameter tuning", "tier": "Freemium"},
            {"name": "Claude (Anthropic)", "url": "https://claude.ai", "purpose": "Long context system prompt design and complex reasoning loops", "tier": "Freemium"},
            {"name": "Gemini (Google)", "url": "https://gemini.google.com", "purpose": "Multimodal agent inputs and Google Workspace integrations", "tier": "Freemium"},
            {"name": "LangChain", "url": "https://langchain.com", "purpose": "Core framework for wrapping LLMs with external tools and agents", "tier": "Free & Open Source"},
            {"name": "PromptLayer", "url": "https://promptlayer.com", "purpose": "Prompt management, version control, and regression testing platform", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "DeepLearning.AI: Prompt Engineering for Developers", "platform": "DeepLearning.AI (Free)", "url": "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/"},
            {"title": "Anthropic: Building Tool Use & Agent Workflows", "platform": "Anthropic Docs (Free)", "url": "https://docs.anthropic.com/claude/docs/tool-use"},
            {"title": "Microsoft Learn: Introduction to Azure OpenAI Service", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/modules/explore-azure-openai/"},
            {"title": "NPTEL: Natural Language Processing Foundations (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106198"},
            {"title": "Learn Prompting: Comprehensive Open Source Course", "platform": "LearnPrompting.org (Free)", "url": "https://learnprompting.org"},
            {"title": "Scaler: Foundations of LLMs & Autonomous Agents", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-ag-02": {
        "role_skills": ["Visual Workflow Graph Design", "Webhook Ingestion & Routing", "OAuth2 & API Key Authentication", "Conditional Branching & Loops", "Error Handling & Automated Retries", "Low-Code / Pro-Code Hybrid Scripts"],
        "ai_tools": [
            {"name": "n8n", "url": "https://n8n.io", "purpose": "Self-hosted visual workflow automation with native AI agent nodes", "tier": "Free & Open Source"},
            {"name": "Make.com", "url": "https://make.com", "purpose": "Visual integration platform connecting 1,500+ cloud applications", "tier": "Freemium"},
            {"name": "Zapier", "url": "https://zapier.com", "purpose": "No-code automation tool with AI-powered Zap assistant", "tier": "Freemium"},
            {"name": "Flowise", "url": "https://flowiseai.com", "purpose": "Drag & drop visual UI to build customized LangChain agents", "tier": "Free & Open Source"},
            {"name": "Langflow", "url": "https://langflow.org", "purpose": "Visual framework for building multi-agent and RAG architectures", "tier": "Free & Open Source"},
            {"name": "Typebot", "url": "https://typebot.io", "purpose": "Conversational app builder embedded into automation flows", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "n8n Official Documentation & Beginner-to-Advanced Courses", "platform": "Official Docs", "url": "https://docs.n8n.io"},
            {"title": "Make.com Academy: Visual Automation Certification", "platform": "Make Academy (Free)", "url": "https://academy.make.com"},
            {"title": "Microsoft Learn: Automate Business Processes with Power Automate", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/automate-process-power-automate/"},
            {"title": "Zapier University: Automation Foundations", "platform": "Zapier (Free)", "url": "https://learn.zapier.com"},
            {"title": "Flowise GitHub Tutorials & Real-World Blueprints", "platform": "GitHub Community (Free)", "url": "https://github.com/FlowiseAI/Flowise"},
            {"title": "Coursera: AI Automation Engineer with n8n Specialization", "platform": "Coursera", "url": "https://coursera.org"}
        ]
    },
    "mod-ag-03": {
        "role_skills": ["Role-Based Multi-Agent Design", "Shared Memory & Blackboard Systems", "Agent-to-Agent Delegation", "Task Decomposition & Scheduling", "CrewAI Crew Configuration", "Consensus & Conflict Resolution"],
        "ai_tools": [
            {"name": "CrewAI", "url": "https://crewai.com", "purpose": "Production framework for orchestrating role-playing autonomous AI agents", "tier": "Free & Open Source"},
            {"name": "Microsoft AutoGen", "url": "https://microsoft.github.io/autogen/", "purpose": "Framework enabling conversational multi-agent systems to solve complex tasks", "tier": "Free & Open Source"},
            {"name": "LangGraph", "url": "https://langchain-ai.github.io/langgraph/", "purpose": "Stateful agent coordination using cyclic graph topologies", "tier": "Free & Open Source"},
            {"name": "OpenAI Swarm", "url": "https://github.com/openai/swarm", "purpose": "Educational, lightweight multi-agent orchestration framework", "tier": "Free & Open Source"},
            {"name": "AgentOps", "url": "https://agentops.ai", "purpose": "Observability, debugging, and replay platform for multi-agent systems", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "DeepLearning.AI: Multi AI Agent Systems with crewAI", "platform": "DeepLearning.AI (Free)", "url": "https://www.deeplearning.ai/short-courses/multi-ai-agent-systems-with-crewai/"},
            {"title": "LangGraph Official Documentation & Stateful Agent Tutorials", "platform": "Official Docs", "url": "https://langchain-ai.github.io/langgraph/"},
            {"title": "Microsoft AutoGen Official Tutorials & Blueprints", "platform": "GitHub Docs", "url": "https://microsoft.github.io/autogen/"},
            {"title": "Microsoft Learn: Multi-Agent Architecture Patterns", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/"},
            {"title": "CrewAI Official Documentation & Best Practices", "platform": "Official Docs", "url": "https://docs.crewai.com"},
            {"title": "Scaler: Enterprise Agentic Microservices Architecture", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-ag-04": {
        "role_skills": ["Playwright Browser Automation", "Anthropic Computer Use API", "Visual Grounding & Screen Scraping", "DOM Parsing & Session Persistence", "Anti-Bot & CAPTCHA Awareness", "Autonomous Web Agent Workflows"],
        "ai_tools": [
            {"name": "Anthropic Computer Use", "url": "https://anthropic.com/computer-use", "purpose": "Direct mouse/keyboard interaction model for desktop and browser", "tier": "API Commercial"},
            {"name": "Playwright", "url": "https://playwright.dev", "purpose": "Fast, reliable cross-browser automation library with headless Chrome/Firefox", "tier": "Free & Open Source"},
            {"name": "Browserbase", "url": "https://browserbase.com", "purpose": "Cloud browser infrastructure designed specifically for AI agents", "tier": "Freemium"},
            {"name": "Stagehand", "url": "https://stagehand.dev", "purpose": "AI web browsing framework with natural language locator actions", "tier": "Free & Open Source"},
            {"name": "Firecrawl", "url": "https://firecrawl.dev", "purpose": "Crawl entire websites into clean LLM-ready markdown format", "tier": "Freemium"},
            {"name": "Skyvern", "url": "https://skyvern.com", "purpose": "Automate browser workflows using computer vision and LLMs", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "Playwright: Modern Headless Web Automation Guide", "platform": "Official Docs", "url": "https://playwright.dev/docs/intro"},
            {"title": "Anthropic: Computer Use Quickstart & Reference Architecture", "platform": "Anthropic Docs (Free)", "url": "https://docs.anthropic.com/claude/docs/computer-use"},
            {"title": "Browser-Use: Open-Source Web Agent Library Guide", "platform": "GitHub (Free)", "url": "https://github.com/browser-use/browser-use"},
            {"title": "Microsoft Learn: Web UI Automation with Playwright", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/"},
            {"title": "Practical Playwright & Headless Browser Mastery", "platform": "Community (YouTube, Free)", "url": "https://youtube.com"},
            {"title": "Scaler: Intelligent Robotic Process & Browser Automation", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },
    "mod-ag-05": {
        "role_skills": ["LLM Trace Analysis & Span Latency", "Token Budget Tracking & Rate Limiting", "Prompt Injection Defense Rails", "NeMo Guardrail Implementation", "Structured Telemetry Logging", "Alerting & Anomaly Detection"],
        "ai_tools": [
            {"name": "LangSmith", "url": "https://smith.langchain.com", "purpose": "Comprehensive debugging, testing, and tracing platform for LLM apps", "tier": "Freemium"},
            {"name": "Arize Phoenix", "url": "https://phoenix.arize.com", "purpose": "Open-source AI observability and evaluation for LLMs and agents", "tier": "Free & Open Source"},
            {"name": "Helicone", "url": "https://helicone.ai", "purpose": "LLM monitoring, cost management proxy, and latency analytics", "tier": "Freemium"},
            {"name": "NVIDIA NeMo Guardrails", "url": "https://github.com/NVIDIA/NeMo-Guardrails", "purpose": "Ensure safety, topicality, and security in conversational systems", "tier": "Free & Open Source"},
            {"name": "Meta Llama Guard", "url": "https://llama.meta.com", "purpose": "Open model for input/output safety classification", "tier": "Free & Open Source"},
            {"name": "Portkey", "url": "https://portkey.ai", "purpose": "Control plane and AI gateway for production LLM traffic management", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "LangSmith Official Documentation & Tracing Guide", "platform": "Official Docs", "url": "https://docs.smith.langchain.com"},
            {"title": "Arize Phoenix: Open-Source AI Observability Tutorials", "platform": "Official Docs", "url": "https://docs.arize.com/phoenix"},
            {"title": "DeepLearning.AI: LLMOps: Building Real-World Applications", "platform": "DeepLearning.AI (Free)", "url": "https://www.deeplearning.ai/short-courses/llmops/"},
            {"title": "OWASP: Top 10 for Large Language Model Security", "platform": "OWASP Standard (Free)", "url": "https://owasp.org/www-project-top-10-for-large-language-model-applications/"},
            {"title": "Helicone Blog: Optimizing Token Economics & Cost Reduction", "platform": "Helicone (Free)", "url": "https://helicone.ai/blog"},
            {"title": "Scaler: LLM Cost Optimization & Safety Guardrails", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-ag-06": {
        "role_skills": ["FastAPI + WebSocket Stateful Agent Services", "Redis State & Session Persistence", "Human-in-the-Loop (HITL) Approval Gates", "Docker / gVisor Sandboxed Execution", "Kubernetes Production Microservices", "Enterprise Agentic Security Defense"],
        "ai_tools": [
            {"name": "LangGraph", "url": "https://langchain-ai.github.io/langgraph/", "purpose": "Production framework for cyclic, multi-actor state machines", "tier": "Free & Open Source"},
            {"name": "Redis", "url": "https://redis.io", "purpose": "In-memory data structure store used for agent thread state and cache", "tier": "Free & Open Source"},
            {"name": "FastAPI", "url": "https://fastapi.tiangolo.com", "purpose": "High-performance asynchronous Python web framework for agent endpoints", "tier": "Free & Open Source"},
            {"name": "Docker + gVisor", "url": "https://gvisor.dev", "purpose": "Application kernel for secure, sandboxed LLM code execution", "tier": "Free & Open Source"},
            {"name": "Datadog", "url": "https://datadoghq.com", "purpose": "Cloud-scale monitoring, alerting, and APM tracing for enterprise microservices", "tier": "Enterprise / Trial"},
            {"name": "Claude / GPT-4o", "url": "https://claude.ai", "purpose": "Core cognitive reasoning engines powering enterprise microservices", "tier": "Commercial API"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Cloud Computing & Microservices Architecture (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105168"},
            {"title": "LangGraph: Human-in-the-Loop & State Management", "platform": "Official Docs", "url": "https://langchain-ai.github.io/langgraph/concepts/human_in_the_loop/"},
            {"title": "Microsoft Learn: Deploy Cloud-Native Apps with Azure Container Apps", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/deploy-cloud-native-applications-to-azure-container-apps/"},
            {"title": "Redis University: RU101 Introduction to Redis Data Structures", "platform": "Redis University (Free)", "url": "https://university.redis.com"},
            {"title": "Full Stack Deep Learning: LLM Bootcamp & Agent Systems", "platform": "UC Berkeley / FSDL (Free)", "url": "https://fullstackdeeplearning.com"},
            {"title": "Docker: Sandboxing Security Best Practices for Untrusted Code", "platform": "Docker Docs (Free)", "url": "https://docs.docker.com/engine/security/"},
            {"title": "Scaler: Enterprise Microservices & Agent Architecture", "platform": "Scaler", "url": "https://www.scaler.com/topics/software-engineering/"}
        ]
    },

    # ── Track 4: Engineering & Applied Innovation ──
    "mod-eng-01": {
        "role_skills": ["Sensor Telemetry Ingestion", "Signal Filtering (Butterworth / Savitzky-Golay)", "FFT Spectral Frequency Analysis", "Pandas Time-Series Resampling", "TSFresh Automated Feature Extraction", "Interactive Plotly Visualizations"],
        "ai_tools": [
            {"name": "Plotly / Dash", "url": "https://plotly.com", "purpose": "Interactive scientific and industrial sensor time-series visualization", "tier": "Free & Open Source"},
            {"name": "TSFresh", "url": "https://tsfresh.readthedocs.io", "purpose": "Automated extraction of relevant features from time series data", "tier": "Free & Open Source"},
            {"name": "Julius AI", "url": "https://julius.ai", "purpose": "Conversational data science for vibration and thermal sensor anomalies", "tier": "Freemium"},
            {"name": "ChatGPT Code Interpreter", "url": "https://chat.openai.com", "purpose": "Rapid signal processing script generation and filtering", "tier": "Freemium"},
            {"name": "GitHub Copilot", "url": "https://github.com/features/copilot", "purpose": "Numerical algorithm and Fourier transform code scaffolding", "tier": "Academic / Paid"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Introduction to Internet of Things (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105166"},
            {"title": "Microsoft Learn: Introduction to Azure IoT Services", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/introduction-to-azure-iot/"},
            {"title": "Edge Impulse: Sensor Data Collection & Signal Processing", "platform": "Official Docs (Free)", "url": "https://docs.edgeimpulse.com"},
            {"title": "Coursera: Embedded Systems Essentials with ARM", "platform": "Coursera (Free Audit)", "url": "https://coursera.org"},
            {"title": "Kaggle: Time Series Forecasting Course", "platform": "Kaggle (Free)", "url": "https://kaggle.com/learn/time-series"},
            {"title": "Scaler: IoT & Sensor Data Analytics Fundamentals", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-eng-02": {
        "role_skills": ["Parametric 3D CAD Modeling", "Generative Topology Optimization", "FEA Structural Stress Simulation", "STL/STEP Mesh Hygiene for 3D Printing", "Text-to-3D Prompt Engineering", "Python CAD Scripting Automation"],
        "ai_tools": [
            {"name": "Autodesk Fusion 360 AI", "url": "https://autodesk.com/fusion", "purpose": "Generative design algorithms balancing strength-to-weight ratios", "tier": "Academic Free"},
            {"name": "FreeCAD", "url": "https://freecad.org", "purpose": "Open-source parametric 3D modeler with Python API scripting", "tier": "Free & Open Source"},
            {"name": "Meshy AI", "url": "https://meshy.ai", "purpose": "Generative 3D mesh creation from natural language descriptions", "tier": "Freemium"},
            {"name": "Tripo3D", "url": "https://tripo3d.ai", "purpose": "High-fidelity text/image to 3D asset generation for rapid prototyping", "tier": "Freemium"},
            {"name": "nTopology", "url": "https://ntopology.com", "purpose": "Engineering software for advanced generative lattice and topology optimization", "tier": "Enterprise / Academic"},
            {"name": "Blender", "url": "https://blender.org", "purpose": "Open-source 3D suite with Python scripting for geometric automation", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Computer Aided Design & Manufacturing (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/112106150"},
            {"title": "Autodesk Fusion 360 Academy: Generative Design Masterclass", "platform": "Autodesk Academy (Free)", "url": "https://academy.autodesk.com"},
            {"title": "FreeCAD Official Documentation & Parametric Modeling Tutorials", "platform": "Official Docs", "url": "https://wiki.freecad.org/Tutorials"},
            {"title": "Meshy AI Documentation & Text-to-3D Prompt Engineering", "platform": "Official Docs", "url": "https://docs.meshy.ai"},
            {"title": "Blender Foundation: 3D Modeling & Procedural Geometry", "platform": "Blender (YouTube, Free)", "url": "https://youtube.com/@BlenderFoundation"},
            {"title": "Scaler: 3D Design & CAD for Modern Engineers", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-eng-03": {
        "role_skills": ["TensorFlow Lite for Microcontrollers (TFLite Micro)", "Post-Training Quantization (INT8)", "Edge Impulse DSP Feature Extraction", "C/C++ Embedded Firmware Development", "Low-Power Duty Cycling (<10mA)", "MCU Hardware Deployment (ESP32/STM32)"],
        "ai_tools": [
            {"name": "Edge Impulse Studio", "url": "https://edgeimpulse.com", "purpose": "Complete web-based IDE for developing TinyML models for edge devices", "tier": "Free for Developers"},
            {"name": "TensorFlow Lite Micro", "url": "https://tensorflow.org/lite/microcontrollers", "purpose": "Run ML models on bare-metal DSPs and microcontrollers with KBs of RAM", "tier": "Free & Open Source"},
            {"name": "Intel OpenVINO", "url": "https://docs.openvino.ai", "purpose": "Optimize and deploy deep learning models on Intel edge silicon", "tier": "Free & Open Source"},
            {"name": "SensiML Analytics Toolkit", "url": "https://sensiml.com", "purpose": "AutoML software for creating smart IoT sensor algorithms", "tier": "Freemium"},
            {"name": "Microsoft Lobe", "url": "https://lobe.ai", "purpose": "Visual machine learning app that exports directly to edge devices", "tier": "Free"}
        ],
        "curated_courses": [
            {"title": "Harvard Professional Certificate in TinyML (Google / edX)", "platform": "Harvard / edX", "url": "https://www.edx.org/professional-certificate/harvardx-tiny-machine-learning"},
            {"title": "NPTEL: Embedded System Design with ARM (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105080"},
            {"title": "Edge Impulse: Complete Embedded ML Developer Certification", "platform": "Official Docs (Free)", "url": "https://docs.edgeimpulse.com"},
            {"title": "TensorFlow Lite Official Microcontroller Guide", "platform": "Official Docs", "url": "https://www.tensorflow.org/lite/microcontrollers"},
            {"title": "NVIDIA: Getting Started with AI on Jetson Nano", "platform": "NVIDIA Developer (Free)", "url": "https://developer.nvidia.com/embedded/learn/get-started-jetson-nano-devkit"},
            {"title": "Microsoft Learn: Develop IoT Solutions with Azure IoT Edge", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/develop-iot-solutions-with-azure-iot-hub/"},
            {"title": "Scaler: Embedded Systems & Edge Computing Careers", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-eng-04": {
        "role_skills": ["Real-time Object Detection (YOLOv11)", "OpenCV Filtering & Morphological Ops", "Surface Defect Classification (mAP@0.5 > 92%)", "Industrial Camera Exposure & Lighting", "Visual Grounding with Grounding DINO", "Inference Latency Optimization (<30ms)"],
        "ai_tools": [
            {"name": "Ultralytics YOLOv11", "url": "https://ultralytics.com", "purpose": "State-of-the-art real-time object detection and segmentation framework", "tier": "Free & Open Source"},
            {"name": "Roboflow", "url": "https://roboflow.com", "purpose": "End-to-end computer vision platform for dataset annotation and model deployment", "tier": "Freemium"},
            {"name": "OpenCV", "url": "https://opencv.org", "purpose": "Foundational open-source computer vision and image processing library", "tier": "Free & Open Source"},
            {"name": "Grounding DINO", "url": "https://github.com/IDEA-Research/GroundingDINO", "purpose": "Open-set object detection using natural language queries", "tier": "Free & Open Source"},
            {"name": "Landing AI (LandingLens)", "url": "https://landing.ai", "purpose": "Visual inspection platform created by Andrew Ng for manufacturing", "tier": "Freemium"},
            {"name": "Label Studio", "url": "https://labelstud.io", "purpose": "Multi-modal data annotation tool for computer vision datasets", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Deep Learning for Computer Vision (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106139"},
            {"title": "Roboflow Learn: Complete Computer Vision Course", "platform": "Roboflow (Free)", "url": "https://learn.roboflow.com"},
            {"title": "PyImageSearch: Computer Vision and Deep Learning Tutorials", "platform": "PyImageSearch (Free)", "url": "https://pyimagesearch.com"},
            {"title": "Microsoft Learn: Explore Computer Vision with Azure AI", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/explore-computer-vision-microsoft-azure/"},
            {"title": "DeepLearning.AI: Convolutional Neural Networks by Andrew Ng", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/learn/convolutional-neural-networks"},
            {"title": "OpenCV Official Documentation & Code Tutorials", "platform": "Official Docs", "url": "https://docs.opencv.org/4.x/d9/df8/tutorial_root.html"},
            {"title": "Scaler: Industrial Computer Vision & Edge AI Applications", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-eng-05": {
        "role_skills": ["Time-Series Anomaly Detection", "Remaining Useful Life (RUL) Modeling", "Weibull Hazard & Survival Analysis", "NASA C-MAPSS Turbofan Benchmarks", "Isolation Forest & LSTM Autoencoders", "Automated Maintenance Alerting"],
        "ai_tools": [
            {"name": "Meta Prophet", "url": "https://facebook.github.io/prophet/", "purpose": "Time series forecasting procedure robust to missing data and shifts", "tier": "Free & Open Source"},
            {"name": "PyOD", "url": "https://pyod.readthedocs.io", "purpose": "Comprehensive Python toolkit for detecting outlying objects in multivariate data", "tier": "Free & Open Source"},
            {"name": "InfluxDB", "url": "https://influxdata.com", "purpose": "Purpose-built time-series database optimized for industrial sensor telemetry", "tier": "Free & Open Source"},
            {"name": "Grafana", "url": "https://grafana.com", "purpose": "Observability platform for monitoring live sensor telemetry and triggering alerts", "tier": "Free & Open Source"},
            {"name": "NVIDIA Modulus", "url": "https://developer.nvidia.com/modulus", "purpose": "Physics-informed machine learning framework for engineering systems", "tier": "Free & Open Source"},
            {"name": "Scikit-Learn", "url": "https://scikit-learn.org", "purpose": "Outlier detection algorithms including One-Class SVM and EllipticEnvelope", "tier": "Free & Open Source"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Reliability Engineering & Maintenance Systems (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/112105124"},
            {"title": "NASA Prognostics Center of Excellence Benchmark Datasets", "platform": "NASA Open Science (Free)", "url": "https://ti.arc.nasa.gov/tech/dash/groups/pcoe/prognostic-data-repository/"},
            {"title": "Microsoft Learn: Detect Anomalies with Azure AI Metrics Advisor", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/azure/ai-services/anomaly-detector/"},
            {"title": "Kaggle: Predictive Maintenance Turbofan Degradation Tutorials", "platform": "Kaggle (Free)", "url": "https://kaggle.com/datasets"},
            {"title": "Coursera: Predictive Analytics for Industrial Equipment", "platform": "Coursera (Free Audit)", "url": "https://coursera.org"},
            {"title": "Scaler: Time Series Forecasting & Predictive Maintenance", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-eng-06": {
        "role_skills": ["Industrial Telemetry Gateway Architecture", "Mosquitto MQTT Broker Configuration", "InfluxDB Time-Series Ingestion", "Grafana Dashboard & Threshold Alerts", "OPC-UA Protocol Integration", "Physical System Verification Defense"],
        "ai_tools": [
            {"name": "Eclipse Mosquitto", "url": "https://mosquitto.org", "purpose": "Lightweight open-source MQTT message broker for IoT edge devices", "tier": "Free & Open Source"},
            {"name": "Node-RED", "url": "https://nodered.org", "purpose": "Flow-based programming tool for wiring hardware devices and APIs", "tier": "Free & Open Source"},
            {"name": "InfluxDB", "url": "https://influxdata.com", "purpose": "Time-series database engine handling millions of sensor metrics per second", "tier": "Free & Open Source"},
            {"name": "Grafana", "url": "https://grafana.com", "purpose": "Industrial dashboard interface with real-time anomaly alerting rules", "tier": "Free & Open Source"},
            {"name": "NVIDIA Jetson / Raspberry Pi", "url": "https://developer.nvidia.com/embedded/jetson", "purpose": "Industrial edge compute gateway hardware running Linux", "tier": "Hardware Platform"},
            {"name": "AWS IoT Core / Azure IoT Hub", "url": "https://aws.amazon.com/iot-core/", "purpose": "Managed cloud gateway connecting edge nodes to enterprise clouds", "tier": "Cloud Metered"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Industrial Internet of Things (IIoT) (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106105168"},
            {"title": "Microsoft Learn: Architect IoT Solutions with Azure IoT", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/architect-iot-solutions/"},
            {"title": "Node-RED Official Documentation & Hardware Interfacing", "platform": "Official Docs", "url": "https://nodered.org/docs/"},
            {"title": "InfluxDB University: InfluxDB Essentials & Flux Language", "platform": "InfluxData (Free)", "url": "https://university.influxdata.com"},
            {"title": "Eclipse IoT Working Group: Industrial Standards & Guides", "platform": "Eclipse Foundation (Free)", "url": "https://iot.eclipse.org/resources/"},
            {"title": "Grafana Official Production Dashboard Documentation", "platform": "Official Docs", "url": "https://grafana.com/docs/grafana/latest/"},
            {"title": "Scaler: Industrial IoT & Edge Computing Careers", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },

    # ── Track 5: AI for Entrepreneurship & Business ──
    "mod-biz-01": {
        "role_skills": ["Jobs-To-Be-Done (JTBD) Framework", "Customer Persona Synthesis", "TAM / SAM / SOM Market Sizing", "Competitive Landscape Matrix", "AI-Augmented Qualitative Research", "User Interview Scripting"],
        "ai_tools": [
            {"name": "Perplexity AI", "url": "https://perplexity.ai", "purpose": "Real-time AI market research with verified scholarly and web citations", "tier": "Freemium"},
            {"name": "ChatGPT / Claude", "url": "https://chat.openai.com", "purpose": "Customer persona simulation and interview question synthesis", "tier": "Freemium"},
            {"name": "Notion AI", "url": "https://notion.so", "purpose": "Connected workspace for structuring customer research findings", "tier": "Freemium"},
            {"name": "Gamma.app", "url": "https://gamma.app", "purpose": "Generate market sizing and problem statement presentations automatically", "tier": "Freemium"},
            {"name": "Crunchbase", "url": "https://crunchbase.com", "purpose": "Database of market trends, funding rounds, and competitor funding history", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Entrepreneurship Essentials & Customer Discovery (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110105118"},
            {"title": "Y Combinator Startup School: How to Talk to Users", "platform": "Y Combinator (Free)", "url": "https://www.startupschool.org"},
            {"title": "Steve Blank: The Four Steps to the Epiphany (Customer Development)", "platform": "Steve Blank Blog (Free)", "url": "https://steveblank.com"},
            {"title": "Microsoft Learn: AI Strategy for Business Leaders", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/"},
            {"title": "SWAYAM: Entrepreneurship & New Venture Planning", "platform": "SWAYAM (Free)", "url": "https://swayam.gov.in"},
            {"title": "Scaler: Market Research & Product Strategy", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-02": {
        "role_skills": ["3-Statement Financial Modeling", "DCF Valuation & Sensitivity Analysis", "CAC / LTV / Payback Period Analysis", "Cohort Churn Modeling", "Monthly Burn Rate Forecasting", "Spreadsheet Python Automation"],
        "ai_tools": [
            {"name": "Microsoft Copilot for Excel", "url": "https://microsoft.com/copilot", "purpose": "Automated formula creation, scenario modeling, and data summarization", "tier": "Enterprise / Paid"},
            {"name": "Julius AI", "url": "https://julius.ai", "purpose": "Conversational financial modeling and Monte Carlo simulations", "tier": "Freemium"},
            {"name": "Rows.com", "url": "https://rows.com", "purpose": "AI spreadsheet with native integrations to company data and APIs", "tier": "Freemium"},
            {"name": "ChatGPT Advanced Data Analysis", "url": "https://chat.openai.com", "purpose": "Execute financial modeling scripts and sensitivity tables in Python", "tier": "Freemium"},
            {"name": "Beautiful.ai", "url": "https://beautiful.ai", "purpose": "AI presentation maker that formats financial tables cleanly", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Managerial Economics & Financial Modeling (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110106049"},
            {"title": "Corporate Finance Institute (CFI): 3-Statement Financial Modeling", "platform": "CFI (Free Tier)", "url": "https://corporatefinanceinstitute.com"},
            {"title": "Coursera: Financial Markets by Robert Shiller (Yale University)", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/learn/financial-markets-global"},
            {"title": "Microsoft Learn: Analyze Business Performance in Excel", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/"},
            {"title": "Khan Academy: Finance, Capital Markets & Economics", "platform": "Khan Academy (Free)", "url": "https://khanacademy.org/college-careers-more/personal-finance"},
            {"title": "Scaler: Financial Data Analytics with Python", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-03": {
        "role_skills": ["Price Elasticity Modeling", "A/B Testing Hypothesis Design", "Dynamic Pricing Algorithms", "Cohort Revenue Retention (NRR)", "Conversion Funnel Optimization", "Statistical Significance Testing (p < 0.05)"],
        "ai_tools": [
            {"name": "Google Analytics 4 (GA4)", "url": "https://analytics.google.com", "purpose": "Machine learning insights on user purchase probability and churn", "tier": "Free"},
            {"name": "Mixpanel", "url": "https://mixpanel.com", "purpose": "Product analytics and user conversion funnel tracking", "tier": "Freemium"},
            {"name": "Statsig", "url": "https://statsig.com", "purpose": "Feature flagging and automated A/B experiment evaluation platform", "tier": "Freemium"},
            {"name": "Hotjar", "url": "https://hotjar.com", "purpose": "Heatmaps, click tracking, and user behavior recordings", "tier": "Freemium"},
            {"name": "ChatGPT / Claude", "url": "https://claude.ai", "purpose": "Pricing tier packaging strategy and willingness-to-pay synthesis", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "SWAYAM: Quantitative Marketing & Dynamic Pricing (IIM Bangalore)", "platform": "SWAYAM / IIM", "url": "https://swayam.gov.in"},
            {"title": "Google Analytics Academy: Advanced GA4 Analytics", "platform": "Google (Free)", "url": "https://analytics.google.com/analytics/academy/"},
            {"title": "Kaggle: Price Optimization & Elasticity Modeling", "platform": "Kaggle (Free)", "url": "https://kaggle.com"},
            {"title": "Microsoft Learn: Customer Insights & Behavioral Segmentation", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/dynamics365/"},
            {"title": "Udacity: A/B Testing by Google Course", "platform": "Udacity (Free)", "url": "https://udacity.com"},
            {"title": "Scaler: A/B Testing & Statistical Experimentation", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-04": {
        "role_skills": ["Automated Contract Clause Extraction", "India DPDP Act Compliance", "GDPR Data Processing Principles", "Intellectual Property (IP) Due Diligence", "AI Commercial Licensing Scrutiny", "Regulatory Risk Assessment"],
        "ai_tools": [
            {"name": "Harvey AI", "url": "https://harvey.ai", "purpose": "Generative AI platform designed for legal research, analysis, and diligence", "tier": "Commercial Legal"},
            {"name": "Spellbook", "url": "https://spellbook.legal", "purpose": "AI contract drafting and clause risk review built on GPT-4", "tier": "Commercial / Trial"},
            {"name": "Luminance", "url": "https://luminance.com", "purpose": "AI for contract analysis, compliance verification, and M&A due diligence", "tier": "Enterprise"},
            {"name": "ChatGPT / Claude", "url": "https://claude.ai", "purpose": "Summarization of Terms of Service and data protection gap identification", "tier": "Freemium"},
            {"name": "MeitY DPDP Portal", "url": "https://meity.gov.in", "purpose": "Official repository for India Digital Personal Data Protection compliance", "tier": "Government Free"}
        ],
        "curated_courses": [
            {"title": "NPTEL: Cyber Law & Intellectual Property Rights (IIT Kharagpur)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/109105133"},
            {"title": "Stanford CodeX: Center for Legal Informatics Research", "platform": "Stanford University (Free)", "url": "https://codex.stanford.edu"},
            {"title": "MeitY: India Digital Personal Data Protection Act (DPDP) Guidelines", "platform": "Government of India (Free)", "url": "https://meity.gov.in/data-protection-framework"},
            {"title": "Coursera: AI, Law & Ethics Specialization", "platform": "Coursera (Free Audit)", "url": "https://coursera.org"},
            {"title": "Microsoft Learn: Manage Data Privacy & Information Protection", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/describe-microsoft-priva/"},
            {"title": "Scaler: Tech Law, IP & Startup Regulatory Compliance", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-05": {
        "role_skills": ["Investor Narrative Structure (Problem-Solution-Moat)", "Financial Traction Presentation", "AI-Simulated Investor Q&A Handling", "Interactive Demo Day Deck Design", "Term Sheet & SAFE Mechanics", "Elevator Pitch Delivery"],
        "ai_tools": [
            {"name": "Gamma.app", "url": "https://gamma.app", "purpose": "AI presentation maker producing engaging venture pitch decks in seconds", "tier": "Freemium"},
            {"name": "Beautiful.ai", "url": "https://beautiful.ai", "purpose": "Smart presentation tool that applies graphic design rules automatically", "tier": "Freemium"},
            {"name": "Tome", "url": "https://tome.app", "purpose": "AI-powered storytelling format combining visual layouts with narrative text", "tier": "Freemium"},
            {"name": "Pitch.com", "url": "https://pitch.com", "purpose": "Collaborative presentation platform with AI deck generator integrations", "tier": "Freemium"},
            {"name": "Canva Magic Studio", "url": "https://canva.com", "purpose": "AI design toolkit for creating graphics, diagrams, and founder decks", "tier": "Freemium"},
            {"name": "ChatGPT / Claude", "url": "https://claude.ai", "purpose": "Simulate ruthless angel investor questions and stress-test assumptions", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Sequoia Capital: The Art of the Pitch Deck", "platform": "Sequoia Capital (Free)", "url": "https://www.sequoiacap.com/article/how-to-present-to-investors/"},
            {"title": "Andreessen Horowitz (a16z): Startup Venture Playbook", "platform": "a16z (Free)", "url": "https://a16z.com/the-pmarca-guide-to-startups/"},
            {"title": "Y Combinator Startup School: Pitching & Raising Money", "platform": "Y Combinator (Free)", "url": "https://www.startupschool.org"},
            {"title": "Coursera: Entrepreneurship: Financing & Profitability (Wharton)", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/specializations/wharton-entrepreneurship"},
            {"title": "NPTEL: Managing Innovation & Entrepreneurship (IIT Bombay)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/110101005"},
            {"title": "Sam Altman / Stanford CS183B: How to Start a Startup", "platform": "Stanford (YouTube, Free)", "url": "https://youtube.com/playlist?list=PL5q_lef6zVkaTY_cT1k7qFNF2TidHCe-1"},
            {"title": "Scaler: Venture Storytelling & Tech Pitching", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-biz-06": {
        "role_skills": ["Go-To-Market (GTM) Channel Execution", "Customer Letters of Intent (LOIs)", "Startup India DPIIT Recognition", "Institutional Incubation Defense", "Comprehensive 20-Page Business Plan", "Unit Economics Defensibility"],
        "ai_tools": [
            {"name": "Claude 3.5 Sonnet", "url": "https://claude.ai", "purpose": "Synthesizes comprehensive 20-page business commercialization plans", "tier": "Freemium"},
            {"name": "Perplexity AI", "url": "https://perplexity.ai", "purpose": "Gathers up-to-date industry validation data and market quotes", "tier": "Freemium"},
            {"name": "Notion AI", "url": "https://notion.so", "purpose": "Centralized company wiki, sprint planning, and GTM milestone board", "tier": "Freemium"},
            {"name": "Gamma.app", "url": "https://gamma.app", "purpose": "Creates institutional incubation committee presentation decks", "tier": "Freemium"},
            {"name": "Zoho CRM (Free Tier)", "url": "https://zoho.com/crm", "purpose": "Manage initial pilot customer leads, LOI pipelines, and interactions", "tier": "Freemium"},
            {"name": "Startup India Hub Portal", "url": "https://startupindia.gov.in", "purpose": "DPIIT startup recognition, seed funding schemes, and tax exemption filings", "tier": "Government Free"}
        ],
        "curated_courses": [
            {"title": "Startup India Hub: Guidelines & Incubation Schemes", "platform": "Startup India (Free)", "url": "https://www.startupindia.gov.in/content/sih/en/startup-schemes.html"},
            {"title": "JDCOEM Innovation & Incubation Center (IIC) Charter", "platform": "JDCOEM Institutional", "url": "https://jdcoem.ac.in"},
            {"title": "iCreate Incubator India: Venture Incubation Framework", "platform": "iCreate (Free)", "url": "https://icreate.org.in"},
            {"title": "SWAYAM: Startup Ecosystem & Incubation Management", "platform": "SWAYAM (Free)", "url": "https://swayam.gov.in"},
            {"title": "Paul Graham: Collection of Essays on Startups", "platform": "Paul Graham (Free)", "url": "https://paulgraham.com/articles.html"},
            {"title": "Stanford CS183B: Building Scalable Businesses", "platform": "Stanford (YouTube, Free)", "url": "https://youtube.com/playlist?list=PL5q_lef6zVkaTY_cT1k7qFNF2TidHCe-1"},
            {"title": "Scaler: Tech Product Management & Venture Careers", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },

    # ── Track 6: AI for Creative Design & Digital Media ──
    "mod-med-01": {
        "role_skills": ["Design Token Architecture", "Color Harmony & Contrast (WCAG)", "Typography Hierarchy Systems", "Brand Style Guide Documentation", "Commercial-Safe Generative Prompting", "Vector Logo Refinement"],
        "ai_tools": [
            {"name": "Midjourney", "url": "https://midjourney.com", "purpose": "High-fidelity conceptual art, mood boards, and aesthetic inspiration", "tier": "Paid"},
            {"name": "Adobe Firefly", "url": "https://firefly.adobe.com", "purpose": "Commercially safe generative AI models trained on public domain and Adobe Stock", "tier": "Freemium"},
            {"name": "Ideogram", "url": "https://ideogram.ai", "purpose": "Generative image tool excelling at legible typography inside images", "tier": "Freemium"},
            {"name": "Figma", "url": "https://figma.com", "purpose": "Industry standard interface for design token definition and component libraries", "tier": "Freemium"},
            {"name": "Canva AI", "url": "https://canva.com", "purpose": "Rapid automated brand kit generation and social media dimensioning", "tier": "Freemium"},
            {"name": "Looka", "url": "https://looka.com", "purpose": "AI-powered logo creation and brand asset tokenization", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Google Material Design 3 Guidelines & Design Systems", "platform": "Google Design (Free)", "url": "https://m3.material.io"},
            {"title": "Figma: Design Systems & Component Tokens Community Guide", "platform": "Figma Help (Free)", "url": "https://www.figma.com/community"},
            {"title": "Google UX Design Professional Certificate", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/professional-certificates/google-ux-design"},
            {"title": "Microsoft Learn: Accessibility & Inclusive Design Foundations", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/"},
            {"title": "The Futur with Chris Do: Brand Identity & Design Systems", "platform": "The Futur (YouTube, Free)", "url": "https://youtube.com/@thefutur"},
            {"title": "Scaler: UI/UX Principles & Design Systems", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-02": {
        "role_skills": ["Information Architecture & User Journeys", "Figma Interactive Component Wiring", "Nielsen Norman 10 Usability Heuristics", "Accessibility Standards (WCAG 2.1 AA)", "Generative UI Prompting (v0 / Bolt)", "Design System Handoff"],
        "ai_tools": [
            {"name": "v0 by Vercel", "url": "https://v0.dev", "purpose": "Generative UI system that produces accessible React + Tailwind code from prompts", "tier": "Freemium"},
            {"name": "Figma AI", "url": "https://figma.com", "purpose": "Auto-layout generation, smart component renaming, and realistic text filling", "tier": "Freemium"},
            {"name": "Uizard", "url": "https://uizard.io", "purpose": "Converts hand-drawn sketches and text descriptions into editable wireframes", "tier": "Freemium"},
            {"name": "Framer AI", "url": "https://framer.com", "purpose": "Generates published, responsive web applications directly from prompts", "tier": "Freemium"},
            {"name": "Relume", "url": "https://relume.io", "purpose": "AI-powered sitemap and wireframe generator built for Figma and Webflow", "tier": "Freemium"},
            {"name": "Bolt.new", "url": "https://bolt.new", "purpose": "In-browser AI full-stack development sandbox with live UI preview", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Nielsen Norman Group: 10 Usability Heuristics for UI Design", "platform": "NN/g (Free)", "url": "https://nngroup.com/articles/"},
            {"title": "v0 by Vercel: Generative UI Development Documentation", "platform": "Vercel Docs", "url": "https://v0.dev/docs"},
            {"title": "Google UX Design: Foundations of User Experience Design", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/professional-certificates/google-ux-design"},
            {"title": "Figma Academy: Advanced Interactive Prototyping", "platform": "Figma (Free)", "url": "https://www.figma.com/resources/learn-design/"},
            {"title": "Microsoft Learn: Accessibility Fundamentals for Web & UX", "platform": "Microsoft Learn", "url": "https://learn.microsoft.com/en-us/training/paths/accessibility-fundamentals/"},
            {"title": "Scaler: Modern Frontend UI Engineering & UX", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-03": {
        "role_skills": ["Cinematic Camera Motion Prompts (Pan/Tilt/Crane)", "Aspect Ratio & Lighting Choreography", "AI B-Roll Generation & Insertion", "Audio-Visual Rhythm Synchronization", "Color Grading & Motion Blur Tuning", "Video Upscaling to 4K"],
        "ai_tools": [
            {"name": "Runway Gen-3 Alpha", "url": "https://runwayml.com", "purpose": "Industry benchmark for cinematic generative video with camera trajectory controls", "tier": "Freemium"},
            {"name": "Luma Dream Machine", "url": "https://lumalabs.ai", "purpose": "High-fidelity video generation maintaining physical world consistency", "tier": "Freemium"},
            {"name": "Kling AI", "url": "https://klingai.com", "purpose": "Photorealistic AI video model with advanced motion physics", "tier": "Freemium"},
            {"name": "Pika Labs", "url": "https://pika.art", "purpose": "Generative video tool with visual effects and motion brush capabilities", "tier": "Freemium"},
            {"name": "Blackmagic DaVinci Resolve", "url": "https://blackmagicdesign.com/davinci", "purpose": "Hollywood-standard editing, color grading, and audio mastering", "tier": "Free Software"},
            {"name": "CapCut AI", "url": "https://capcut.com", "purpose": "Social video editing with auto-captioning and AI transitions", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Runway Academy: Generative Video Production Masterclasses", "platform": "Runway Academy (Free)", "url": "https://runwayml.com/academy"},
            {"title": "Luma AI Dream Machine Official Tutorials & Prompt Guides", "platform": "Official Docs", "url": "https://lumalabs.ai/dream-machine"},
            {"title": "Blackmagic DaVinci Resolve Official Training & Certification", "platform": "Blackmagic Design (Free)", "url": "https://www.blackmagicdesign.com/pages/davinciresolve/training"},
            {"title": "YouTube Creator Academy: Video Production & Cinematic Storytelling", "platform": "YouTube (Free)", "url": "https://creatoracademy.youtube.com"},
            {"title": "Adobe Premiere Rush Video Editing Fundamentals", "platform": "Adobe (Free)", "url": "https://helpx.adobe.com/premiere-rush/tutorials.html"},
            {"title": "Scaler: Digital Media & Visual Storytelling", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-04": {
        "role_skills": ["Voice Model Cloning & Emotion Modulations", "Multilingual TTS (English, Hindi, Marathi)", "Dynamic Soundtrack Generation (Suno/Udio)", "Audio Frequency Balancing & Mastering (-14 LUFS)", "Spectral Noise Removal", "SRT Subtitle Sync & Lip Sync"],
        "ai_tools": [
            {"name": "ElevenLabs", "url": "https://elevenlabs.io", "purpose": "Voice cloning, emotion modulation, and multilingual narration synthesis", "tier": "Freemium"},
            {"name": "Murf AI", "url": "https://murf.ai", "purpose": "Studio-quality AI voice generator for educational and marketing voiceovers", "tier": "Freemium"},
            {"name": "Suno AI", "url": "https://suno.com", "purpose": "Generates complete instrumental and lyrical musical scores from prompts", "tier": "Freemium"},
            {"name": "Udio", "url": "https://udio.com", "purpose": "High-fidelity AI music composition across jazz, acoustic, and electronic genres", "tier": "Freemium"},
            {"name": "Audacity", "url": "https://audacityteam.org", "purpose": "Open-source multitrack audio editor and loudness normalizer", "tier": "Free & Open Source"},
            {"name": "Adobe Podcast Enhance", "url": "https://podcast.adobe.com", "purpose": "AI noise cancellation making recorded voice sound studio-recorded", "tier": "Free"}
        ],
        "curated_courses": [
            {"title": "ElevenLabs API Documentation & Voice Design Guide", "platform": "Official Docs", "url": "https://docs.elevenlabs.io"},
            {"title": "Berklee Online: Sound Design & Foley Fundamentals", "platform": "Berklee Online (Free)", "url": "https://online.berklee.edu/"},
            {"title": "Audacity Audio Mastering & Frequency Balancing Guide", "platform": "Official Docs", "url": "https://manual.audacityteam.org"},
            {"title": "Coursera: The Art of Music Production (Berklee College of Music)", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/learn/music-production"},
            {"title": "Adobe Podcast Audio Enhancement Documentation", "platform": "Adobe (Free)", "url": "https://podcast.adobe.com"},
            {"title": "Scaler: Voice AI, Sound Design & Multilingual Localization", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-05": {
        "role_skills": ["Text-to-3D Mesh Generation", "Polygon Retopology (<20k Polygons)", "PBR Texture Baking (Albedo, Normal, Roughness)", "glTF & USDZ Mobile / Web Export", "Three.js WebGL Interactive Embedding", "Spatial Computing & AR Interaction Basics"],
        "ai_tools": [
            {"name": "Meshy AI", "url": "https://meshy.ai", "purpose": "Transforms 2D images and text prompts into 3D polygonal meshes", "tier": "Freemium"},
            {"name": "Tripo3D", "url": "https://tripo3d.ai", "purpose": "Fast 3D model generation with instant topology optimization", "tier": "Freemium"},
            {"name": "Spline 3D", "url": "https://spline.design", "purpose": "Collaborative 3D design software with interactive WebGL export to websites", "tier": "Freemium"},
            {"name": "Three.js", "url": "https://threejs.org", "purpose": "JavaScript 3D library for displaying 3D animated graphics in a browser", "tier": "Free & Open Source"},
            {"name": "Blender", "url": "https://blender.org", "purpose": "Professional open-source 3D modeling, UV unwrapping, and rigging suite", "tier": "Free & Open Source"},
            {"name": "Luma AI NeRF / Gaussian Splatting", "url": "https://lumalabs.ai", "purpose": "Capture physical objects and scenes into interactive 3D Gaussian splats", "tier": "Freemium"}
        ],
        "curated_courses": [
            {"title": "Spline 3D Design & WebGL Integration Tutorials", "platform": "Spline Docs", "url": "https://spline.design/tutorials"},
            {"title": "Three.js Official Documentation & Interactive Examples", "platform": "Three.js Docs", "url": "https://threejs.org/docs/"},
            {"title": "Three.js Journey by Bruno Simon (Definitive 3D Web Guide)", "platform": "Three.js Journey", "url": "https://threejs-journey.com"},
            {"title": "Blender Foundation: 3D Retopology & UV Unwrapping", "platform": "Blender (YouTube, Free)", "url": "https://youtube.com/@BlenderFoundation"},
            {"title": "Meshy AI: Generating Game-Ready 3D Assets Guide", "platform": "Official Docs", "url": "https://docs.meshy.ai"},
            {"title": "NPTEL: Computer Graphics (IIT Madras)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/106106090"},
            {"title": "Scaler: 3D Design & Spatial Computing for Web", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    },
    "mod-med-06": {
        "role_skills": ["Integrated Multi-Modal Brand Campaign Architecture", "Behance / Dribbble In-Depth Case Study Writing", "Generative Asset Copyright & IP Provenance", "Agency-Standard Creative Walkthrough Presentation", "Brand Asset Token Delivery", "Live Creative Defense Viva"],
        "ai_tools": [
            {"name": "Canva Pro AI", "url": "https://canva.com", "purpose": "Production of multi-format marketing collateral across all aspect ratios", "tier": "Freemium"},
            {"name": "Adobe Express", "url": "https://adobe.com/express", "purpose": "Brand-consistent asset generation with enterprise fonts and color palettes", "tier": "Freemium"},
            {"name": "Midjourney", "url": "https://midjourney.com", "purpose": "High-fidelity campaign key art and hero visuals", "tier": "Paid"},
            {"name": "Runway Gen-3", "url": "https://runwayml.com", "purpose": "Production of campaign video teasers and dynamic backgrounds", "tier": "Freemium"},
            {"name": "Gamma.app", "url": "https://gamma.app", "purpose": "Creative agency pitch and client strategy documentation", "tier": "Freemium"},
            {"name": "Behance", "url": "https://behance.net", "purpose": "World's largest creative portfolio platform for in-depth design case studies", "tier": "Free Platform"}
        ],
        "curated_courses": [
            {"title": "Behance: Case Study Architecture & Creative Portfolios", "platform": "Behance (Free)", "url": "https://www.behance.net"},
            {"title": "Awwwards: Masterclasses in Digital Media & Web Design", "platform": "Awwwards", "url": "https://www.awwwards.com"},
            {"title": "Coursera: Brand Management: Aligning Business & Brand", "platform": "Coursera (Free Audit)", "url": "https://coursera.org/learn/brand-management"},
            {"title": "Adobe Certified Professional Examination Preparation", "platform": "Adobe Help (Free)", "url": "https://www.adobe.com/africa/creativecloud/learn/tutorials.html"},
            {"title": "The Futur with Chris Do: How to Present Creative Work to Clients", "platform": "The Futur (YouTube, Free)", "url": "https://youtube.com/@thefutur"},
            {"title": "NPTEL: Design Thinking: A Primer (IIT Bombay)", "platform": "NPTEL / SWAYAM", "url": "https://nptel.ac.in/courses/109101074"},
            {"title": "Scaler: Creative Tech Careers & Portfolio Development", "platform": "Scaler", "url": "https://www.scaler.com/topics/"}
        ]
    }
}


def apply_seed_enrichments(db_path="ai_hub.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    print(f"Applying comprehensive enrichments to {db_path}...")

    # 1. Enrich Tracks
    for track_id, data in TRACK_ENRICHMENTS.items():
        cur.execute(
            "UPDATE tracks SET target_roles = ?, certifications = ? WHERE id = ?",
            (json.dumps(data["target_roles"]), json.dumps(data["certifications"]), track_id)
        )
        print(f"  ✓ Updated track: {track_id}")

    # 2. Enrich Modules
    updated_mod_count = 0
    for mod_id, data in MODULE_ENRICHMENTS.items():
        cur.execute(
            """
            UPDATE modules 
            SET role_skills = ?, ai_tools = ?, curated_courses = ?
            WHERE id = ?
            """,
            (
                json.dumps(data["role_skills"]),
                json.dumps(data["ai_tools"]),
                json.dumps(data["curated_courses"]),
                mod_id
            )
        )
        updated_mod_count += 1

    conn.commit()
    conn.close()
    print(f"Successfully enriched {len(TRACK_ENRICHMENTS)} tracks and {updated_mod_count} modules in {db_path}!")


if __name__ == "__main__":
    apply_seed_enrichments("ai_hub.db")
