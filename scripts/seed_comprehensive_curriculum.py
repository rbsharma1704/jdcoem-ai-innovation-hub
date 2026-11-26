"""
End-to-End Curriculum & Project Generator for JDCOEM AI Innovation Hub.
Populates 36 progressive modules (6 per track: Beginner -> Intermediate -> Advanced -> Job-Ready)
and 36 exhaustive industry project kits (6 per track: Level 1 to Level 4).
"""
import sqlite3
import json

DB_PATH = "ai_hub.db"

# ═════════════════════════════════════════════════════════════════════════════
# 36 COMPREHENSIVE MODULES (6 per track across 6 tracks)
# ═════════════════════════════════════════════════════════════════════════════
MODULES = [
    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 1: AI-assisted Software Development (trk-01)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-swe-01",
        "track_id": "trk-01",
        "code": "SWE-101",
        "title": "Your AI Coding Co-Pilot — Fix Real Bugs 3x Faster",
        "description": "Foundations of AI pair programming with Cursor and Codeium. Master context window prompt patterns, AST code indexing, and inline refactoring on real buggy services.",
        "learning_outcomes": "1. Configure Cursor IDE / Codeium with project indexing. 2. Formulate context-rich prompts passing failing tests and types instead of full files. 3. Navigate large codebases using AST semantic search in <5 minutes. 4. Spot and intercept subtle AI hallucinations in diffs.",
        "exercise_instructions": "STEP 1: Install Cursor IDE (Free Tier) or Codeium in VS Code.\n\nSTEP 2: Open order_pricing_service.py from the starter code tab and run it in terminal.\n\nSTEP 3: Use the guided prompt recipe to fix floating-point rounding, KeyError on missing keys, and case-sensitive discount codes.\n\nSTEP 4: Review the green/red diff carefully, verify with the edge-case test, and push to GitHub.",
        "evidence_requirements": "GitHub repository URL with refactored order_pricing_service.py, prompt log used, and reflection on floating-point arithmetic.",
        "display_order": 1,
        "resource_links": [
            {"title": "Microsoft Learn: GitHub Copilot Fundamentals", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/", "source": "Microsoft Learn"},
            {"title": "Cursor IDE Documentation & Multi-File Edits", "url": "https://docs.cursor.com", "source": "Cursor"},
            {"title": "Python Decimal Module Documentation", "url": "https://docs.python.org/3/library/decimal.html", "source": "Python Docs"}
        ]
    },
    {
        "id": "mod-swe-02",
        "track_id": "trk-01",
        "code": "SWE-201",
        "title": "Writing Bug-Free Code — TDD & AI-Generated Tests with Pytest",
        "description": "Synthesizing unit and integration test suites using pytest and pytest-cov. Boundary value fuzzing, mocking, and achieving ≥90% branch coverage on campus grading logic.",
        "learning_outcomes": "1. Generate automated unit test suites targeting ≥90% code coverage. 2. Execute boundary value testing at exact thresholds (e.g. 74.9% vs 75.0% attendance). 3. Use @pytest.mark.parametrize for clean, maintainable test tables. 4. Catch logic gaps that AI-generated tests systematically miss.",
        "exercise_instructions": "STEP 1: Take student_grade_service.py from the starter code tab.\n\nSTEP 2: Use Cursor Composer to synthesize tests/test_student_grade_service.py with @pytest.mark.parametrize.\n\nSTEP 3: Run pytest with pytest-cov to verify ≥90% branch coverage.\n\nSTEP 4: Manually add the attendance boundary case at 75.0% and push the verified suite to GitHub.",
        "evidence_requirements": "GitHub repository link showing pytest test suite, test coverage report (≥90%), and passing test execution log.",
        "display_order": 2,
        "resource_links": [
            {"title": "NPTEL: Software Engineering & Testing (IIT Kharagpur)", "url": "https://nptel.ac.in/courses/106105182", "source": "NPTEL / IIT"},
            {"title": "Pytest Official Documentation — Parametrize", "url": "https://docs.pytest.org/en/stable/how-to/parametrize.html", "source": "Pytest Docs"},
            {"title": "unittest.mock Quick Reference Guide", "url": "https://docs.python.org/3/library/unittest.mock.html", "source": "Python Docs"}
        ]
    },
    {
        "id": "mod-swe-03",
        "track_id": "trk-01",
        "code": "SWE-301",
        "title": "Building Production Backend APIs — FastAPI, Pydantic v2 & SQLAlchemy",
        "description": "Designing scalable, decoupled microservices with FastAPI, SQLAlchemy 2.0 ORM, and Pydantic v2 field validators. Building a persistent Campus Grievance API with OpenAPI specs.",
        "learning_outcomes": "1. Design OpenAPI 3.1 compliant schemas with Pydantic v2. 2. Implement async SQLAlchemy 2.0 session lifecycle with commit/rollback transactions. 3. Build paginated and filtered REST endpoints. 4. Enforce strict input validation using @field_validator.",
        "exercise_instructions": "STEP 1: Start from the provided main_scaffold.py file.\n\nSTEP 2: Instruct Cursor Composer to implement an SQLite database layer with SQLAlchemy 2.0 async sessions.\n\nSTEP 3: Implement POST /api/v1/grievances with persistence and GET /api/v1/grievances with category filtering and limit/offset pagination.\n\nSTEP 4: Verify in Swagger UI (http://127.0.0.1:8000/docs) that data persists across server restarts.",
        "evidence_requirements": "GitHub repository with working FastAPI + SQLite microservice, Swagger UI screenshots with real IDs, and prompt conversation log.",
        "display_order": 3,
        "resource_links": [
            {"title": "FastAPI Official Production Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/", "source": "FastAPI Docs"},
            {"title": "Pydantic v2 Validators & Schema Design", "url": "https://docs.pydantic.dev/latest/concepts/validators/", "source": "Pydantic Docs"},
            {"title": "SQLAlchemy 2.0 Quickstart & Async ORM", "url": "https://docs.sqlalchemy.org/en/20/orm/quickstart.html", "source": "SQLAlchemy Docs"}
        ]
    },
    {
        "id": "mod-swe-04",
        "track_id": "trk-01",
        "code": "SWE-401",
        "title": "Autonomous Terminal Agents — Multi-File Bug Hunting with Claude Code",
        "description": "Autonomous CLI agents using Claude Code and Aider. Multi-file bug localization, concurrency race condition repair, and autonomous test-and-repair feedback loops.",
        "learning_outcomes": "1. Configure and run Claude Code CLI / Aider as autonomous terminal agents. 2. Guide an agent through multi-file traceback analysis across models, services, and tests. 3. Enforce Human-in-the-Loop governance by reviewing git diffs before accepting. 4. Fix state synchronization and race conditions with threading.Lock().",
        "exercise_instructions": "STEP 1: Set up the provided buggy_inventory/ multi-file directory and verify test_suite.py fails.\n\nSTEP 2: Launch Claude Code CLI ('claude') or Aider in the directory.\n\nSTEP 3: Instruct the agent to analyze the failing concurrency test, diagnose the check-then-act race condition, and implement atomic reservation.\n\nSTEP 4: Inspect the agent's git diff, confirm both tests pass green, and push the commit to GitHub.",
        "evidence_requirements": "Git repository link showing autonomous agent commit diff, terminal session log of the test-and-repair loop, and passing pytest output.",
        "display_order": 4,
        "resource_links": [
            {"title": "Anthropic Claude Code CLI Documentation", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code", "source": "Anthropic Docs"},
            {"title": "Aider AI Pair Programmer Guide", "url": "https://aider.chat/docs/", "source": "Aider Docs"},
            {"title": "Python threading.Lock Reference", "url": "https://docs.python.org/3/library/threading.html#lock-objects", "source": "Python Docs"}
        ]
    },
    {
        "id": "mod-swe-05",
        "track_id": "trk-01",
        "code": "SWE-501",
        "title": "Supercharging AI with Custom Tools — Building Your Own MCP Server",
        "description": "Building custom Model Context Protocol (MCP) servers with FastMCP in Python. Exposing live campus database tools to AI agents with strict security sandboxing.",
        "learning_outcomes": "1. Master the Model Context Protocol (MCP) standard architecture. 2. Implement custom @mcp.tool() functions using FastMCP. 3. Connect local MCP servers to Claude Desktop and Claude Code. 4. Enforce read-only vs mutating tool permission boundaries.",
        "exercise_instructions": "STEP 1: Install FastMCP ('pip install \"mcp[cli]\"').\n\nSTEP 2: Run and test the provided campus_mcp_server.py in the MCP Inspector ('mcp dev campus_mcp_server.py').\n\nSTEP 3: Add two new tools: list_departments() and get_courses_by_department(dept).\n\nSTEP 4: Connect the server to Claude Desktop or Claude Code and verify autonomous multi-step tool calling.",
        "evidence_requirements": "GitHub repo containing campus_mcp_server.py with 4 tools and agent trace log showing successful tool invocation.",
        "display_order": 5,
        "resource_links": [
            {"title": "FastMCP Official Documentation", "url": "https://gofastmcp.com", "source": "FastMCP Docs"},
            {"title": "Anthropic Model Context Protocol Specification", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/mcp", "source": "Anthropic Docs"},
            {"title": "MCP Inspector GitHub Repository", "url": "https://github.com/modelcontextprotocol/inspector", "source": "MCP GitHub"}
        ]
    },
    {
        "id": "mod-swe-06",
        "track_id": "trk-01",
        "code": "SWE-601",
        "title": "Ship It to Production — Docker, CI/CD & Your Portfolio Defense",
        "description": "Packaging applications with multi-stage Dockerfiles, automating GitHub Actions CI/CD with Snyk security scanning, and completing the 7-Artifact Portfolio Viva.",
        "learning_outcomes": "1. Construct multi-stage Dockerfiles optimizing image size (<200MB) with non-root security. 2. Build GitHub Actions CI/CD pipelines with automated testing and container smoke tests. 3. Integrate Snyk vulnerability scanning to block vulnerable dependencies. 4. Defend the 7 Mandatory Portfolio Artifacts in a live technical viva.",
        "exercise_instructions": "STEP 1: Use the provided Dockerfile and .github/workflows/ci.yml starter templates.\n\nSTEP 2: Build the container image locally ('docker build -t campus-api:v1 .') and verify non-root user execution.\n\nSTEP 3: Push to GitHub to trigger the GitHub Actions workflow and achieve a green build badge.\n\nSTEP 4: Fill in your 7 Portfolio Artifacts in the Systems Architecture Studio and achieve the 100% Production Verified badge.",
        "evidence_requirements": "GitHub repo URL with passing CI badge, Docker image size screenshot (<200MB), and verified 7-Artifact Architecture Specification in the platform.",
        "display_order": 6,
        "resource_links": [
            {"title": "Docker Multi-Stage Build Best Practices", "url": "https://docs.docker.com/build/building/multi-stage/", "source": "Docker Docs"},
            {"title": "GitHub Actions Quickstart & CI Guide", "url": "https://docs.github.com/en/actions", "source": "GitHub Docs"},
            {"title": "Snyk CLI Vulnerability Scanner Reference", "url": "https://docs.snyk.io/snyk-cli", "source": "Snyk Docs"}
        ]
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 2: Data Analytics & Machine Learning (trk-02)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-da-01",
        "track_id": "trk-02",
        "code": "DAML-101",
        "title": "Data Hygiene, Missing Value Imputation & Profiling",
        "description": "Automated data cleaning and exploratory data analysis using ydata-profiling, Mito, and Pandas. Statistical anomaly detection and distribution normalization.",
        "learning_outcomes": "1. Generate comprehensive HTML data profiling reports in <2 minutes. 2. Implement multivariate missing data imputation (KNN, iterative MICE). 3. Identify and handle statistical outliers and skewness. 4. Synthesize reproducible data cleaning pipelines.",
        "exercise_instructions": "STEP 1: Load a raw, dirty dataset (e.g., Titanic or Housing Prices from Kaggle).\n\nSTEP 2: Run ydata-profiling to identify missing columns, high cardinality, and multicollinearity.\n\nSTEP 3: Use Scikit-Learn IterativeImputer and RobustScaler to clean features.\n\nSTEP 4: Complete Kaggle Learn Data Cleaning course: https://www.kaggle.com/learn/data-cleaning",
        "evidence_requirements": "Jupyter Notebook (.ipynb) with rendered profiling report and data cleaning pipeline with unit tests on data types.",
        "display_order": 1,
        "resource_links": [
            {"title": "Kaggle Learn: Data Cleaning Micro-Course", "url": "https://www.kaggle.com/learn/data-cleaning", "source": "Kaggle"},
            {"title": "NPTEL: Python for Data Science (IIT Madras)", "url": "https://nptel.ac.in/courses/106106212", "source": "NPTEL / IIT"},
            {"title": "Scaler: Data Wrangling & Preprocessing with Pandas", "url": "https://www.scaler.com/topics/data-science/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-da-02",
        "track_id": "trk-02",
        "code": "DAML-201",
        "title": "Automated Machine Learning (AutoML) & Model Benchmarking",
        "description": "Leveraging AutoML frameworks (FLAML, PyCaret, LightGBM) for fast model exploration, hyperparameter optimization, and ensemble stacking.",
        "learning_outcomes": "1. Benchmark 15+ classification or regression models with PyCaret in parallel. 2. Implement Bayesian hyperparameter tuning with Optuna. 3. Construct blended and stacked ensemble models improving AUC-ROC by ≥5%. 4. Export production ONNX model artifacts.",
        "exercise_instructions": "STEP 1: Setup PyCaret environment with a multi-class tabular classification dataset.\n\nSTEP 2: Run compare_models() and evaluate cross-validated metrics (F1, Precision, Recall).\n\nSTEP 3: Tune top 3 models using Optuna Bayesian search.\n\nSTEP 4: Study fast.ai Practical Deep Learning for Coders: https://course.fast.ai/",
        "evidence_requirements": "Executed notebook comparing baseline vs AutoML vs tuned ensemble models with ROC curve charts.",
        "display_order": 2,
        "resource_links": [
            {"title": "PyCaret Official Documentation & Tutorials", "url": "https://pycaret.gitbook.io/docs", "source": "PyCaret Docs"},
            {"title": "fast.ai: Practical Deep Learning for Coders", "url": "https://course.fast.ai/", "source": "fast.ai"},
            {"title": "Microsoft Learn: Automated ML in Azure", "url": "https://learn.microsoft.com/en-us/training/modules/use-automated-machine-learning/", "source": "Microsoft Learn"}
        ]
    },
    {
        "id": "mod-da-03",
        "track_id": "trk-02",
        "code": "DAML-301",
        "title": "Explainable AI (XAI) & Algorithmic Fairness Auditing",
        "description": "Interpreting complex black-box models using SHAP, LIME, and Fairlearn. Auditing disparate impact across demographic slices for ethical AI compliance.",
        "learning_outcomes": "1. Calculate global and local feature attribution values using SHAP TreeExplainer. 2. Produce individual waterfall plots for prediction transparency. 3. Audit demographic parity and equalized odds with Fairlearn. 4. Author an algorithmic impact assessment report.",
        "exercise_instructions": "STEP 1: Train an XGBoost or Random Forest model on a credit scoring or hiring dataset.\n\nSTEP 2: Compute SHAP summary, dependence, and force plots.\n\nSTEP 3: Run Fairlearn MetricFrame across protected demographic attributes (gender/age) and calculate Disparate Impact ratio.\n\nSTEP 4: Review IIT Bombay Ethics in AI course notes: https://www.cse.iitb.ac.in/",
        "evidence_requirements": "Comprehensive XAI audit document containing SHAP waterfall plots and Fairlearn demographic fairness metrics.",
        "display_order": 3,
        "resource_links": [
            {"title": "SHAP (SHapley Additive exPlanations) Documentation", "url": "https://shap.readthedocs.io/en/latest/", "source": "SHAP Docs"},
            {"title": "Fairlearn: Fairness Assessment Toolkit", "url": "https://fairlearn.org/", "source": "Fairlearn"},
            {"title": "NPTEL: Ethical AI & Responsible Data Science (IIT Bombay)", "url": "https://nptel.ac.in/courses/106105215", "source": "NPTEL / IIT"}
        ]
    },
    {
        "id": "mod-da-04",
        "track_id": "trk-02",
        "code": "DAML-401",
        "title": "Retrieval-Augmented Generation (RAG) & Vector Database Indexing",
        "description": "Building production RAG pipelines with Qdrant, Chroma, LangChain, and dense-sparse hybrid search. Evaluating RAG hallucination with Ragas.",
        "learning_outcomes": "1. Implement contextual document chunking strategies. 2. Index embeddings in Qdrant / Chroma vector stores. 3. Configure hybrid dense + sparse (BM25) search with re-ranking. 4. Measure RAG fidelity, answer relevancy, and context recall with Ragas.",
        "exercise_instructions": "STEP 1: Ingest 50+ domain PDF documents (e.g., JDCOEM college policy regulations).\n\nSTEP 2: Generate embeddings with text-embedding-3-small and store in Qdrant collection.\n\nSTEP 3: Implement query pipeline with Cohere Re-ranker.\n\nSTEP 4: Run Ragas evaluation on 20 test Q&A pairs to benchmark faithfulness (>0.85).",
        "evidence_requirements": "GitHub repository with functional RAG pipeline, Qdrant indexing scripts, and Ragas automated benchmark score report.",
        "display_order": 4,
        "resource_links": [
            {"title": "DeepLearning.AI: Building Systems with the ChatGPT API", "url": "https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/", "source": "DeepLearning.AI"},
            {"title": "Qdrant Vector Database Documentation", "url": "https://qdrant.tech/documentation/", "source": "Qdrant Docs"},
            {"title": "Scaler: Vector Databases & LLM Information Retrieval", "url": "https://www.scaler.com/topics/deep-learning/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-da-05",
        "track_id": "trk-02",
        "code": "DAML-501",
        "title": "Fine-Tuning Open-Source LLMs with PEFT & LoRA",
        "description": "Parameter-Efficient Fine-Tuning (PEFT) and QLoRA on Llama 3 and Mistral using Hugging Face TRL and Unsloth. Dataset formatting and instruction alignment.",
        "learning_outcomes": "1. Format custom instruction datasets in Alpaca and ShareGPT formats. 2. Configure 4-bit quantized LoRA adapters with Unsloth. 3. Monitor training loss, perplexity, and gradient norms on WandB. 4. Merge and quantize LoRA weights to GGUF format for local edge inference.",
        "exercise_instructions": "STEP 1: Prepare a 1,000-example domain-specific JSONL dataset.\n\nSTEP 2: Use Google Colab (free T4 GPU) with Unsloth to fine-tune Llama 3 8B with r=16, lora_alpha=32.\n\nSTEP 3: Evaluate qualitative completions before and after fine-tuning.\n\nSTEP 4: Study Hugging Face NLP Course: https://huggingface.co/learn/nlp-course/",
        "evidence_requirements": "Google Colab notebook link, WandB training loss curves, and Hugging Face model adapter card.",
        "display_order": 5,
        "resource_links": [
            {"title": "Hugging Face: Open-Source LLM Fine-Tuning Guide", "url": "https://huggingface.co/learn/nlp-course/", "source": "Hugging Face"},
            {"title": "Unsloth AI Fast Fine-Tuning Documentation", "url": "https://docs.unsloth.ai/", "source": "Unsloth Docs"},
            {"title": "NPTEL: Deep Learning for NLP (IIT Ropar)", "url": "https://nptel.ac.in/courses/106106184", "source": "NPTEL / IIT"}
        ]
    },
    {
        "id": "mod-da-06",
        "track_id": "trk-02",
        "code": "DAML-601",
        "title": "Job-Ready MLOps Pipeline, Model Serving & Portfolio Viva",
        "description": "Production model packaging, tracking experiments with MLflow, FastAPI microservice serving, drift monitoring with Evidently AI, and capstone interview defense.",
        "learning_outcomes": "1. Track model hyperparameter lineage and artifacts with MLflow. 2. Containerize model serving endpoint with FastAPI and Docker (latency < 100ms). 3. Detect data drift and concept drift in production using Evidently AI. 4. Defend full data pipeline in an industry panel viva.",
        "exercise_instructions": "STEP 1: Log model training runs, parameters, and confusion matrix artifacts in MLflow.\n\nSTEP 2: Deploy inference endpoint with FastAPI and load-test with Locust.\n\nSTEP 3: Setup an automated drift detection cron job that generates an Evidently AI report when distribution p-value < 0.05.\n\nSTEP 4: Review Scaler MLOps Engineering Curriculum: https://www.scaler.com/topics/data-science/mlops/",
        "evidence_requirements": "Live deployed ML inference API URL, MLflow tracking dashboard screenshot, and Evidently AI drift monitoring report.",
        "display_order": 6,
        "resource_links": [
            {"title": "MLflow Official Production Guide", "url": "https://mlflow.org/docs/latest/index.html", "source": "MLflow Docs"},
            {"title": "Evidently AI: Production ML Monitoring", "url": "https://docs.evidentlyai.com/", "source": "Evidently AI"},
            {"title": "Scaler: Production MLOps & Career Portfolio Guide", "url": "https://www.scaler.com/topics/data-science/mlops/", "source": "Scaler"}
        ]
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 3: Automation & AI Agents (trk-03)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-ag-01",
        "track_id": "trk-03",
        "code": "AGN-101",
        "title": "Foundations of AI Agents, Tool Calling & Prompt Engineering",
        "description": "Core mechanics of autonomous agents: JSON schema function calling, ReAct reasoning trajectories, few-shot prompting, and structured output parsing.",
        "learning_outcomes": "1. Author OpenAPI/JSON schemas for deterministic function calling. 2. Implement ReAct (Thought-Action-Observation) reasoning loops. 3. Parse and validate LLM outputs using Pydantic. 4. Mitigate infinite execution loops with max-turn guardrails.",
        "exercise_instructions": "STEP 1: Define 3 Python tools (e.g., calculator, weather API, database lookup) with JSON schemas.\n\nSTEP 2: Implement an agent loop using OpenAI / Anthropic client that executes the tools based on user queries.\n\nSTEP 3: Implement step limits and exception handling for invalid arguments.\n\nSTEP 4: Complete DeepLearning.AI course: 'Building Systems with the ChatGPT API': https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/",
        "evidence_requirements": "Python repository demonstrating tool schema validation, ReAct loop execution logs, and handled edge cases.",
        "display_order": 1,
        "resource_links": [
            {"title": "DeepLearning.AI: Prompt Engineering & Tool Calling", "url": "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/", "source": "DeepLearning.AI"},
            {"title": "Scaler: Foundations of LLMs & AI Agents", "url": "https://www.scaler.com/topics/artificial-intelligence/", "source": "Scaler"},
            {"title": "Anthropic: Building Tool Use & Agent Workflows", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/tool-use", "source": "Anthropic Docs"}
        ]
    },
    {
        "id": "mod-ag-02",
        "track_id": "trk-03",
        "code": "AGN-201",
        "title": "Low-Code Workflow Automation & Webhook Integration",
        "description": "Connecting enterprise APIs, databases, webhooks, and AI nodes using self-hosted n8n and Make.com. Event-driven triggers and automated notification pipelines.",
        "learning_outcomes": "1. Deploy self-hosted n8n in Docker. 2. Build multi-branch workflows with error triggers and retry queues. 3. Integrate OpenAI/Anthropic nodes with Slack, Google Sheets, and PostgreSQL. 4. Secure webhook endpoints with HMAC authentication.",
        "exercise_instructions": "STEP 1: Run n8n locally via Docker: 'docker run -d --name n8n -p 5678:5678 n8nio/n8n'.\n\nSTEP 2: Create a workflow that listens to a webhook, extracts sentiment with an AI node, and sends an alert to Discord or Slack.\n\nSTEP 3: Add error-handling sub-workflows with automatic email notifications on failures.\n\nSTEP 4: Explore n8n Academy tutorials: https://academy.n8n.io/",
        "evidence_requirements": "Exported n8n workflow JSON file and video screen recording showing end-to-end execution from webhook to delivery.",
        "display_order": 2,
        "resource_links": [
            {"title": "n8n Academy: Beginner to Advanced Automation", "url": "https://academy.n8n.io/", "source": "n8n Academy"},
            {"title": "Make.com Community & Workflow Patterns", "url": "https://www.make.com/en/help", "source": "Make Docs"},
            {"title": "Microsoft Learn: Automated Cloud Workflows", "url": "https://learn.microsoft.com/en-us/training/modules/automate-processes-with-power-automate/", "source": "Microsoft Learn"}
        ]
    },
    {
        "id": "mod-ag-03",
        "track_id": "trk-03",
        "code": "AGN-301",
        "title": "Multi-Agent Swarms & Collaborative Problem Solving",
        "description": "Orchestrating teams of specialized autonomous agents using CrewAI, AutoGen, and LangGraph. Role definition, hierarchical delegation, and shared memory.",
        "learning_outcomes": "1. Architect hierarchical multi-agent teams with Researcher, Coder, and Reviewer roles. 2. Implement short-term and long-term memory with SQLite/Chroma. 3. Configure inter-agent communication protocols and message boards. 4. Resolve deadlocks and conflicting agent decisions.",
        "exercise_instructions": "STEP 1: Install CrewAI: 'pip install crewai crewai-tools'.\n\nSTEP 2: Define a Crew with 3 agents: Lead Market Researcher, Financial Analyst, and Executive Summary Writer.\n\nSTEP 3: Assign sequential and hierarchical tasks to synthesize a 5-page competitor report on a target tech sector.\n\nSTEP 4: Study CrewAI documentation: https://docs.crewai.com/",
        "evidence_requirements": "GitHub repo with CrewAI / LangGraph source code, agent role definitions, and output research report.",
        "display_order": 3,
        "resource_links": [
            {"title": "CrewAI Official Framework Documentation", "url": "https://docs.crewai.com/", "source": "CrewAI Docs"},
            {"title": "Microsoft AutoGen Multi-Agent Systems", "url": "https://microsoft.github.io/autogen/", "source": "Microsoft AutoGen"},
            {"title": "LangChain Academy: LangGraph Orchestration", "url": "https://academy.langchain.com/", "source": "LangChain Academy"}
        ]
    },
    {
        "id": "mod-ag-04",
        "track_id": "trk-03",
        "code": "AGN-401",
        "title": "Autonomous Web Browsing & Screen UI Automation",
        "description": "Building browser automation agents using Browser-Use, Playwright AI, and headless Chrome. Dynamic DOM extraction, multi-step navigation, and state recovery.",
        "learning_outcomes": "1. Control headless Chrome with Playwright and visual AI models. 2. Extract structured datasets from dynamic, JavaScript-rendered web pages. 3. Implement robust cookie session persistence and stateful logins. 4. Handle navigation timeouts and transient DOM state changes gracefully.",
        "exercise_instructions": "STEP 1: Install browser-use: 'pip install browser-use'.\n\nSTEP 2: Create an agent that navigates to an e-commerce or research portal, searches for 5 products, and extracts pricing into a CSV.\n\nSTEP 3: Record agent screen captures and inspect the reasoning steps taken for each DOM action.\n\nSTEP 4: Study Playwright official docs: https://playwright.dev/python/docs/intro",
        "evidence_requirements": "Python script, generated CSV dataset, and MP4 screen recording of the browser agent navigating autonomously.",
        "display_order": 4,
        "resource_links": [
            {"title": "Browser-Use: Open-Source Web Automation Agent", "url": "https://github.com/browser-use/browser-use", "source": "Browser-Use GitHub"},
            {"title": "Playwright for Python Official Documentation", "url": "https://playwright.dev/python/docs/intro", "source": "Playwright Docs"},
            {"title": "Scaler: Web Scraping & Headless Automation", "url": "https://www.scaler.com/topics/python/web-scraping-using-python/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-ag-05",
        "track_id": "trk-03",
        "code": "AGN-501",
        "title": "Agent Observability, Tracing & Cost Guardrails",
        "description": "Tracing multi-turn agent execution trees using Langfuse and Arize Phoenix. Latency breakdown, token budget optimization, and prompt injection defense.",
        "learning_outcomes": "1. Instrument agent applications with OpenTelemetry / Langfuse. 2. Analyze token spend per agent step and implement hard token caps. 3. Monitor prompt latency, TTFT (time-to-first-token), and error rates. 4. Implement guardrails against prompt injection with Llama Guard.",
        "exercise_instructions": "STEP 1: Setup a free Langfuse cloud or self-hosted instance.\n\nSTEP 2: Add Langfuse callback handlers to your LangGraph or CrewAI project.\n\nSTEP 3: Trigger a complex 10-turn task and inspect the flame graph of tool calls and token expenditures.\n\nSTEP 4: Add budget circuit-breakers that terminate the agent if cost exceeds $0.10.",
        "evidence_requirements": "Langfuse dashboard screenshot showing trace waterfall, cost breakdown, and passing unit test for guardrail budget limits.",
        "display_order": 5,
        "resource_links": [
            {"title": "Langfuse: Open Source LLM Engineering Platform", "url": "https://langfuse.com/docs", "source": "Langfuse Docs"},
            {"title": "Arize Phoenix: AI Tracing & Evaluations", "url": "https://docs.arize.com/phoenix", "source": "Arize Docs"},
            {"title": "OWASP Top 10 for Large Language Model Applications", "url": "https://owasp.org/www-project-top-10-for-large-language-model-applications/", "source": "OWASP"}
        ]
    },
    {
        "id": "mod-ag-06",
        "track_id": "trk-03",
        "code": "AGN-601",
        "title": "Job-Ready Enterprise Agentic Microservice & Security Hardening",
        "description": "Deploying production-grade multi-agent backend systems with Human-in-the-Loop (HITL) approval gates, sandboxed code execution, and capstone viva.",
        "learning_outcomes": "1. Build stateful multi-agent services with FastAPI, WebSockets, and Redis. 2. Implement Human-in-the-Loop (HITL) interrupt and approval gates for high-risk actions. 3. Sandbox agent code execution using gVisor or Docker-in-Docker. 4. Defend enterprise agent architecture before an industry panel.",
        "exercise_instructions": "STEP 1: Develop an agentic IT Support / Ops microservice that diagnoses issues and requests human sign-off before modifying production resources.\n\nSTEP 2: Implement WebSocket real-time progress streaming to a frontend dashboard.\n\nSTEP 3: Write comprehensive integration tests simulating prompt jailbreak attacks.\n\nSTEP 4: Review Scaler Enterprise Multi-Agent Systems curriculum: https://www.scaler.com/topics/",
        "evidence_requirements": "Live deployed agent backend URL, GitHub repository, and recorded 5-minute video demonstrating human-in-the-loop interruption.",
        "display_order": 6,
        "resource_links": [
            {"title": "LangGraph: Human-in-the-Loop & State Management", "url": "https://langchain-ai.github.io/langgraph/concepts/human_in_the_loop/", "source": "LangGraph Docs"},
            {"title": "Scaler: Enterprise Microservices & Agent Architecture", "url": "https://www.scaler.com/topics/software-engineering/", "source": "Scaler"},
            {"title": "Docker Sandboxing for LLM Generated Code", "url": "https://docs.docker.com/engine/security/", "source": "Docker Security"}
        ]
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 4: Engineering & Applied Innovation (trk-04)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-eng-01",
        "track_id": "trk-04",
        "code": "ENG-101",
        "title": "Simulation Data Extraction & Sensor Time-Series Analysis",
        "description": "Extracting, filtering, and analyzing industrial sensor streams (vibration, thermal, acoustic, pressure) using SciPy, Pandas, and Fourier Transforms (FFT).",
        "learning_outcomes": "1. Parse raw high-frequency time-series from industrial sensors. 2. Apply Butterworth filtering and Fast Fourier Transform (FFT) for frequency analysis. 3. Extract statistical time-domain features (RMS, Kurtosis, Crest Factor). 4. Visualize spectral spectrograms to detect bearing anomalies.",
        "exercise_instructions": "STEP 1: Load NASA Bearing vibration dataset or simulated accelerometer data.\n\nSTEP 2: Compute FFT power spectrum and identify dominant rotational harmonics.\n\nSTEP 3: Extract time-domain and frequency-domain feature matrices for machine learning.\n\nSTEP 4: Study NPTEL Sensor Technologies & Signal Processing: https://nptel.ac.in/courses/108108179",
        "evidence_requirements": "Jupyter Notebook with sensor spectrogram plots, feature extraction functions, and anomaly detection baseline.",
        "display_order": 1,
        "resource_links": [
            {"title": "NPTEL: Sensor Technologies & Signal Processing (IIT Delhi)", "url": "https://nptel.ac.in/courses/108108179", "source": "NPTEL / IIT"},
            {"title": "Scaler: Python for Engineers & Signal Analysis", "url": "https://www.scaler.com/topics/python/", "source": "Scaler"},
            {"title": "SciPy Signal Processing Official Documentation", "url": "https://docs.scipy.org/doc/scipy/reference/signal.html", "source": "SciPy Docs"}
        ]
    },
    {
        "id": "mod-eng-02",
        "track_id": "trk-04",
        "code": "ENG-201",
        "title": "Generative CAD, Algorithmic Modeling & Topology Optimization",
        "description": "Automating CAD geometry creation and finite element analysis (FEA) topology optimization for structural lightweighting and stress minimization.",
        "learning_outcomes": "1. Write parametric CAD generation scripts using Python and FreeCAD / Onshape API. 2. Set up FEA boundary conditions, fixed constraints, and load vectors. 3. Run topology optimization reducing structural mass by ≥30% while maintaining safety factor > 1.5. 4. Export STEP / STL files for additive manufacturing.",
        "exercise_instructions": "STEP 1: Create a parametric mechanical bracket in FreeCAD Python scripting console.\n\nSTEP 2: Define load cases (e.g., 5000 N shear force) and material properties (Aluminium 6061-T6).\n\nSTEP 3: Run topology optimization to remove unneeded material along stress distribution lines.\n\nSTEP 4: Study Autodesk Generative Design tutorials: https://www.autodesk.com/solutions/generative-design",
        "evidence_requirements": "3D CAD model file (STEP/STL), FEA Von Mises stress contour plot, and mass reduction comparison table.",
        "display_order": 2,
        "resource_links": [
            {"title": "Autodesk: Generative Design & Topology Optimization", "url": "https://www.autodesk.com/solutions/generative-design", "source": "Autodesk"},
            {"title": "NPTEL: Finite Element Method in Engineering (IIT Madras)", "url": "https://nptel.ac.in/courses/112106135", "source": "NPTEL / IIT"},
            {"title": "FreeCAD Python Scripting Documentation", "url": "https://wiki.freecad.org/Power_users_hub", "source": "FreeCAD Wiki"}
        ]
    },
    {
        "id": "mod-eng-03",
        "track_id": "trk-04",
        "code": "ENG-301",
        "title": "Embedded Edge AI & TinyML Model Optimization",
        "description": "Quantizing and compiling neural networks for microcontroller deployment (ESP32, STM32, Arduino Nano 33 BLE) using TensorFlow Lite for Microcontrollers.",
        "learning_outcomes": "1. Train a lightweight neural network (<50KB) for audio keyword spotting or gesture recognition. 2. Perform Post-Training Quantization (PTQ) to INT8 precision with zero accuracy degradation. 3. Deploy and benchmark inference on an ESP32 / Arduino microcontroller. 4. Optimize RAM usage to fit within 32KB SRAM limits.",
        "exercise_instructions": "STEP 1: Train a 1D CNN on accelerometer gesture data in Google Colab.\n\nSTEP 2: Convert model using TFLiteConverter with int8 quantization: 'converter.optimizations = [tf.lite.Optimize.DEFAULT]'.\n\nSTEP 3: Flash C++ array header to ESP32 / Arduino and measure inference latency (target < 50ms).\n\nSTEP 4: Complete Edge Impulse University TinyML course: https://docs.edgeimpulse.com/",
        "evidence_requirements": "GitHub repository with Arduino / ESP32 C++ firmware, tflite model binary, and serial monitor inference output screenshot.",
        "display_order": 3,
        "resource_links": [
            {"title": "Edge Impulse: TinyML Development Documentation", "url": "https://docs.edgeimpulse.com/", "source": "Edge Impulse"},
            {"title": "Harvard TinyML OpenEdX Course Notes", "url": "https://www.edx.org/course/fundamentals-of-tinyml", "source": "Harvard / edX"},
            {"title": "TensorFlow Lite for Microcontrollers Documentation", "url": "https://www.tensorflow.org/lite/microcontrollers", "source": "TensorFlow"}
        ]
    },
    {
        "id": "mod-eng-04",
        "track_id": "trk-04",
        "code": "ENG-401",
        "title": "Computer Vision for Industrial Quality Inspection",
        "description": "Real-time automated defect detection, surface crack segmentation, and part verification using YOLOv11 and Roboflow on industrial video feeds.",
        "learning_outcomes": "1. Annotate industrial manufacturing datasets using Roboflow. 2. Train and validate YOLOv11 defect detection models achieving mAP50 > 0.90. 3. Implement high-FPS edge inference with OpenCV and TensorRT / ONNX Runtime. 4. Trigger automated hardware rejection relays via GPIO / Modbus.",
        "exercise_instructions": "STEP 1: Collect or download a PCB surface defect dataset (missing solder, bridged pins).\n\nSTEP 2: Train YOLOv11 small model with image augmentations.\n\nSTEP 3: Run real-time webcam inference loop with OpenCV calculating FPS and defect bounding boxes.\n\nSTEP 4: Review Ultralytics YOLO documentation: https://docs.ultralytics.com/",
        "evidence_requirements": "Trained YOLOv11 model weights (.pt / .onnx), confusion matrix chart, and video clip showing live defect detection overlay.",
        "display_order": 4,
        "resource_links": [
            {"title": "Ultralytics YOLO Official Documentation", "url": "https://docs.ultralytics.com/", "source": "Ultralytics"},
            {"title": "Roboflow Universe: Industrial Computer Vision Datasets", "url": "https://universe.roboflow.com/", "source": "Roboflow"},
            {"title": "Scaler: Computer Vision & Real-Time Object Detection", "url": "https://www.scaler.com/topics/deep-learning/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-eng-05",
        "track_id": "trk-04",
        "code": "ENG-501",
        "title": "Predictive Maintenance & Remaining Useful Life (RUL) Modeling",
        "description": "Predicting mechanical and electrical equipment failure timelines using LSTM networks, survival analysis, and Weibull degradation curves.",
        "learning_outcomes": "1. Model machine health degradation indices over operating cycles. 2. Train LSTM recurrent models to predict Remaining Useful Life (RUL) in operating hours. 3. Benchmark predictions against NASA C-MAPSS Turbofan degradation dataset. 4. Author automated maintenance work order generation logic.",
        "exercise_instructions": "STEP 1: Ingest NASA C-MAPSS engine run-to-failure simulation dataset.\n\nSTEP 2: Construct rolling window features (rolling mean, std dev, min/max) across 14 sensor channels.\n\nSTEP 3: Train an LSTM regression model targeting RUL in cycles. Evaluate RMSE and NASA scoring metric.\n\nSTEP 4: Study NPTEL Reliability Engineering course: https://nptel.ac.in/courses/112107297",
        "evidence_requirements": "Jupyter Notebook with RUL prediction plots, true vs predicted failure scatter charts, and RMSE evaluation metrics.",
        "display_order": 5,
        "resource_links": [
            {"title": "NASA Prognostics Center of Excellence Datasets", "url": "https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/", "source": "NASA"},
            {"title": "NPTEL: Reliability Engineering & Maintenance (IIT Kharagpur)", "url": "https://nptel.ac.in/courses/112107297", "source": "NPTEL / IIT"},
            {"title": "Scaler: Time Series Forecasting & Predictive Modeling", "url": "https://www.scaler.com/topics/machine-learning/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-eng-06",
        "track_id": "trk-04",
        "code": "ENG-601",
        "title": "Job-Ready Industrial IoT Edge Gateway & Physical Verification",
        "description": "End-to-end industrial edge gateway with MQTT, InfluxDB, Grafana dashboards, hardware-in-the-loop (HIL) testing, and capstone engineering viva.",
        "learning_outcomes": "1. Build an industrial telemetry edge gateway using Raspberry Pi / Jetson with MQTT and Mosquitto. 2. Ingest sensor telemetry into InfluxDB time-series database. 3. Build live Grafana monitoring dashboards with automated anomaly alarm alerts. 4. Defend physical system design in an industry panel viva.",
        "exercise_instructions": "STEP 1: Configure Mosquitto MQTT broker and publish simulated vibration/temperature telemetry.\n\nSTEP 2: Write an edge subscriber daemon in Python that writes points to InfluxDB.\n\nSTEP 3: Design a production Grafana dashboard with gauge panels, trend graphs, and threshold alert rules.\n\nSTEP 4: Review AWS IoT Architecture whitepapers: https://aws.amazon.com/iot/",
        "evidence_requirements": "Live Grafana dashboard URL / export JSON, GitHub repository for edge gateway code, and 5-minute hardware demo video.",
        "display_order": 6,
        "resource_links": [
            {"title": "Grafana Official Dashboard Documentation", "url": "https://grafana.com/docs/grafana/latest/", "source": "Grafana Docs"},
            {"title": "Eclipse Mosquitto MQTT Architecture Guide", "url": "https://mosquitto.org/documentation/", "source": "Mosquitto Docs"},
            {"title": "Scaler: Industrial IoT & Edge Computing Careers", "url": "https://www.scaler.com/topics/software-engineering/", "source": "Scaler"}
        ]
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 5: AI for Entrepreneurship & Business (trk-05)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-biz-01",
        "track_id": "trk-05",
        "code": "BIZ-101",
        "title": "AI-Powered Customer Discovery & Market Sizing",
        "description": "Synthesizing qualitative customer interviews, competitor matrix mapping, and bottom-up TAM/SAM/SOM market sizing using Perplexity and Claude.",
        "learning_outcomes": "1. Synthesize 20+ qualitative customer interview transcripts into prioritized pain-point clusters. 2. Build automated competitive intelligence matrices using Perplexity AI. 3. Formulate verifiable bottom-up TAM, SAM, and SOM estimations with citations. 4. Author a structured Problem-Solution Fit validation memo.",
        "exercise_instructions": "STEP 1: Conduct or simulate 10 customer interviews for a campus AI service (e.g., smart cafeteria queue management).\n\nSTEP 2: Use Claude to extract recurring friction themes, willingness-to-pay signals, and feature requests.\n\nSTEP 3: Build a bottom-up market sizing spreadsheet with documented formulas and census data citations.\n\nSTEP 4: Study Y Combinator Startup School: 'How to Talk to Users': https://www.startupschool.org/",
        "evidence_requirements": "Market validation memo (PDF/Doc) with customer interview synthesis, competitive matrix, and verifiable TAM/SAM/SOM breakdown.",
        "display_order": 1,
        "resource_links": [
            {"title": "Y Combinator Startup School: Customer Discovery", "url": "https://www.startupschool.org/", "source": "Y Combinator"},
            {"title": "NPTEL: Entrepreneurship Essentials (IIT Kharagpur)", "url": "https://nptel.ac.in/courses/110105067", "source": "NPTEL / IIT"},
            {"title": "Scaler: Market Research & Product Strategy", "url": "https://www.scaler.com/topics/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-biz-02",
        "track_id": "trk-05",
        "code": "BIZ-201",
        "title": "Financial Modeling, Revenue Projections & Unit Economics",
        "description": "Constructing dynamic 3-statement financial models, SaaS cohort economics (CAC, LTV, Churn, Payback), and Monte Carlo risk simulations.",
        "learning_outcomes": "1. Build 3-year P&L, Cash Flow, and Balance Sheet forecast models in Google Sheets / Excel. 2. Calculate customer acquisition cost (CAC), lifetime value (LTV), and LTV/CAC ratio. 3. Model monthly runway, burn rate, and break-even points. 4. Run Monte Carlo revenue sensitivity simulations using Python.",
        "exercise_instructions": "STEP 1: Build a financial model template with variable assumptions (pricing tier, conversion rate, churn).\n\nSTEP 2: Write a Python script using NumPy to run 10,000 Monte Carlo simulation runs on gross margin and cash runway.\n\nSTEP 3: Plot probability distributions of reaching profitability within 18 months.\n\nSTEP 4: Review Corporate Finance Institute (CFI) financial modeling standards: https://corporatefinanceinstitute.com/",
        "evidence_requirements": "Google Sheets / Excel workbook with dynamic formulas and Python Monte Carlo simulation notebook with risk charts.",
        "display_order": 2,
        "resource_links": [
            {"title": "Corporate Finance Institute: Financial Modeling Guide", "url": "https://corporatefinanceinstitute.com/resources/financial-modeling/", "source": "CFI"},
            {"title": "Scaler: Financial Data Analytics with Python", "url": "https://www.scaler.com/topics/data-science/", "source": "Scaler"},
            {"title": "NPTEL: Managerial Economics & Financial Analysis (IIT Madras)", "url": "https://nptel.ac.in/courses/110106110", "source": "NPTEL / IIT"}
        ]
    },
    {
        "id": "mod-biz-03",
        "track_id": "trk-05",
        "code": "BIZ-301",
        "title": "Algorithmic Pricing & Dynamic Revenue Optimization",
        "description": "Pricing optimization models, price elasticity of demand estimation, competitor scraping engines, and statistical A/B testing design.",
        "learning_outcomes": "1. Estimate price elasticity of demand curves from historical purchase data. 2. Design automated competitor pricing scrapers with alert triggers. 3. Construct statistically rigorous A/B testing frameworks with sample size calculators. 4. Maximize revenue while maintaining customer retention > 80%.",
        "exercise_instructions": "STEP 1: Analyze an e-commerce pricing dataset to fit an elasticity regression curve.\n\nSTEP 2: Calculate revenue-maximizing price point (P_opt = MC / (1 + 1/e)).\n\nSTEP 3: Design a 14-day pricing A/B test with power analysis (alpha=0.05, power=0.80) to detect a 5% conversion uplift.\n\nSTEP 4: Complete Reforge Product Analytics tutorials: https://www.reforge.com/",
        "evidence_requirements": "Pricing strategy recommendation brief with elasticity charts, python optimization code, and A/B test protocol.",
        "display_order": 3,
        "resource_links": [
            {"title": "Kaggle: Price Optimization & Elasticity Modeling", "url": "https://www.kaggle.com/", "source": "Kaggle"},
            {"title": "Scaler: A/B Testing & Statistical Experimentation", "url": "https://www.scaler.com/topics/data-science/ab-testing/", "source": "Scaler"},
            {"title": "Harvard Business Review: The Art of Dynamic Pricing", "url": "https://hbr.org/", "source": "HBR Open"}
        ]
    },
    {
        "id": "mod-biz-04",
        "track_id": "trk-05",
        "code": "BIZ-401",
        "title": "AI Legal Due Diligence, Contract Analysis & Regulatory Review",
        "description": "Automating contract redlining, NDA analysis, vendor SLA auditing, and intellectual property due diligence using legal LLM pipelines.",
        "learning_outcomes": "1. Extract indemnification, limitation of liability, and IP assignment clauses using NLP. 2. Build automated contract compliance checkers against standard terms. 3. Audit data privacy terms for GDPR / DPDP (Digital Personal Data Protection Act India) compliance. 4. Author a legal risk matrix.",
        "exercise_instructions": "STEP 1: Collect 5 sample SaaS master service agreements (MSAs) or NDAs.\n\nSTEP 2: Build a script with Claude / GPT-4 that highlights non-standard clauses and ranks liability exposure.\n\nSTEP 3: Audit vendor clauses against India DPDP Act 2023 consent standards.\n\nSTEP 4: Review Stanford CodeX Legal Tech papers: https://law.stanford.edu/codex-the-stanford-center-for-legal-informatics/",
        "evidence_requirements": "Contract redlining report, risk matrix table with severity ratings, and automated clause extraction script.",
        "display_order": 4,
        "resource_links": [
            {"title": "Stanford CodeX Center for Legal Informatics", "url": "https://law.stanford.edu/codex-the-stanford-center-for-legal-informatics/", "source": "Stanford CodeX"},
            {"title": "India Digital Personal Data Protection Act (DPDP) Overview", "url": "https://www.meity.gov.in/", "source": "MeitY"},
            {"title": "Law Insider Contract Clauses Repository", "url": "https://www.lawinsider.com/clauses", "source": "Law Insider"}
        ]
    },
    {
        "id": "mod-biz-05",
        "track_id": "trk-05",
        "code": "BIZ-501",
        "title": "AI Pitch Deck Synthesis, Investor Q&A Simulator & Storyboarding",
        "description": "Generating institutional-grade venture pitch decks using Gamma and Tome, and stress-testing financial assumptions with simulated VC personas.",
        "learning_outcomes": "1. Structure a 12-slide institutional pitch deck conforming to Sequoia Capital guidelines. 2. Synthesize clear narrative arcs, value propositions, and unfair advantages. 3. Simulate high-pressure VC partner Q&A sessions using LLM persona agents. 4. Produce a polished investor data room index.",
        "exercise_instructions": "STEP 1: Synthesize a 12-slide deck (Problem, Solution, Market, Product, Traction, Team, Financials) using Gamma / Tome.\n\nSTEP 2: Configure an LLM agent prompted as a skeptical Tier-1 Venture Capitalist. Submit your pitch and record its 10 hardest follow-up challenges.\n\nSTEP 3: Revise deck slides and write concise 2-sentence responses to each challenge.\n\nSTEP 4: Review Sequoia Capital Pitch Deck Template: https://www.sequoiacap.com/",
        "evidence_requirements": "Published 12-slide pitch deck link, transcript of investor persona stress-test Q&A, and investor data room checklist.",
        "display_order": 5,
        "resource_links": [
            {"title": "Sequoia Capital: The Art of the Pitch Deck", "url": "https://www.sequoiacap.com/", "source": "Sequoia Capital"},
            {"title": "Andreessen Horowitz (a16z): Startup Playbook", "url": "https://a16z.com/", "source": "a16z"},
            {"title": "Scaler: Venture Storytelling & Tech Pitching", "url": "https://www.scaler.com/topics/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-biz-06",
        "track_id": "trk-05",
        "code": "BIZ-601",
        "title": "Job-Ready Venture Launch Blueprint & Institutional Incubation Defense",
        "description": "Completing an end-to-end commercialization dossier: working MVP, verified customer letters of intent (LOIs), unit economics, and formal incubation board defense.",
        "learning_outcomes": "1. Consolidate a comprehensive 20-page business commercialization dossier. 2. Secure documented pilot customer Letters of Intent (LOIs) or waitlist signups (>50). 3. Present go-to-market (GTM) channel strategy and CAC efficiency forecasts. 4. Successfully defend venture before the JDCOEM Incubation Advisory Board.",
        "exercise_instructions": "STEP 1: Assemble all deliverables: working MVP URL, audited financial spreadsheet, legal formation docs, and customer discovery quotes.\n\nSTEP 2: Build a live landing page with analytics tracking visitor conversion.\n\nSTEP 3: Prepare a 7-minute formal incubation presentation.\n\nSTEP 4: Study Startup India incubation and funding guidelines: https://www.startupindia.gov.in/",
        "evidence_requirements": "Full commercialization blueprint (PDF), live MVP link with active waitlist/users, and pitch presentation slide deck.",
        "display_order": 6,
        "resource_links": [
            {"title": "Startup India Hub Guidelines & Schemes", "url": "https://www.startupindia.gov.in/", "source": "Startup India"},
            {"title": "JDCOEM Innovation & Incubation Center (IIC) Charter", "url": "https://jdcoem.ac.in", "source": "JDCOEM"},
            {"title": "Scaler: Tech Product Management & Venture Careers", "url": "https://www.scaler.com/topics/", "source": "Scaler"}
        ]
    },

    # ─────────────────────────────────────────────────────────────────────────
    # TRACK 6: AI for Creative Design & Digital Media (trk-06)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "id": "mod-med-01",
        "track_id": "trk-06",
        "code": "MED-101",
        "title": "Generative Brand Identity & Design System Tokenization",
        "description": "Creating comprehensive brand guidelines, color palettes, typography hierarchies, and design tokens in Figma with generative AI plugins and WCAG accessibility standards.",
        "learning_outcomes": "1. Generate coherent multi-channel brand moodboards with Midjourney / Adobe Firefly. 2. Construct accessible design token sets (Color, Typography, Spacing, Shadows) in Figma. 3. Audit color contrast to ensure strict WCAG 2.1 AAA compliance. 4. Export design tokens to JSON for frontend CSS integration.",
        "exercise_instructions": "STEP 1: Define a creative brief for a modern autonomous institutional tech platform.\n\nSTEP 2: Generate 4 distinct moodboards and color harmonies using Midjourney and Adobe Firefly.\n\nSTEP 3: Build a Figma component library with auto-layout and export tokens using Figma Tokens plugin.\n\nSTEP 4: Complete Google Material Design 3 guidelines study: https://m3.material.io/",
        "evidence_requirements": "Figma community file link showing tokenized design system, WCAG contrast audit score sheet, and exported tokens.json.",
        "display_order": 1,
        "resource_links": [
            {"title": "Google Material Design 3 Guidelines", "url": "https://m3.material.io/", "source": "Google Material"},
            {"title": "Figma: Design Systems & Component Tokens", "url": "https://help.figma.com/hc/en-us/categories/360002042553", "source": "Figma Help"},
            {"title": "Scaler: UI/UX Principles & Design Systems", "url": "https://www.scaler.com/topics/software-engineering/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-med-02",
        "track_id": "trk-06",
        "code": "MED-201",
        "title": "AI-Enhanced UI/UX Prototyping & User Flow Generation",
        "description": "Accelerating frontend user experience design using v0.dev, Relume, and Uizard. Rapid interactive wireframing, heuristic usability evaluation, and micro-interactions.",
        "learning_outcomes": "1. Generate complete responsive application screens from text prompts with v0.dev. 2. Build multi-step interactive click-through prototypes with branching logic. 3. Conduct Nielsen Norman heuristic usability evaluations on AI-generated wireframes. 4. Export clean Tailwind CSS / React JSX code directly to development.",
        "exercise_instructions": "STEP 1: Prompt v0.dev to generate a clean, responsive student grade tracking dashboard with dark mode.\n\nSTEP 2: Refine component states (hover, active, error, loading skeletons).\n\nSTEP 3: Conduct a 10-point heuristic usability review identifying touch targets and visual hierarchy issues.\n\nSTEP 4: Review Nielsen Norman Group UX Heuristics: https://www.nngroup.com/articles/ten-usability-heuristics/",
        "evidence_requirements": "Interactive prototype URL (v0 or Figma) and exported React JSX / Tailwind CSS components repository link.",
        "display_order": 2,
        "resource_links": [
            {"title": "v0 by Vercel: Generative UI Development", "url": "https://v0.dev", "source": "Vercel v0"},
            {"title": "Nielsen Norman Group: 10 Usability Heuristics", "url": "https://www.nngroup.com/articles/ten-usability-heuristics/", "source": "NN/g"},
            {"title": "Scaler: Modern Frontend UI Engineering & UX", "url": "https://www.scaler.com/topics/software-engineering/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-med-03",
        "track_id": "trk-06",
        "code": "MED-301",
        "title": "Cinematic AI Video Production & Camera Motion Choreography",
        "description": "Directing photorealistic generative video sequences using Runway Gen-3, Luma Dream Machine, and Kling AI. Camera keyframing, motion vectors, and multi-shot continuity.",
        "learning_outcomes": "1. Choreograph cinematic camera trajectories (dolly, crane, orbit) via text prompt syntax. 2. Maintain character and environment consistency across 5+ contiguous shots. 3. Apply motion brushes and camera speed curves. 4. Edit, color grade, and master 4K teaser trailers in DaVinci Resolve.",
        "exercise_instructions": "STEP 1: Write a storyboard script for a 30-second futuristic campus innovation promo.\n\nSTEP 2: Generate contiguous video scenes using Runway Gen-3 Alpha and Luma Dream Machine using consistent character seed anchors.\n\nSTEP 3: Assemble video clips in DaVinci Resolve / Premiere Pro, adding transitions and cinematic letterboxing.\n\nSTEP 4: Study Runway Academy Video Masterclasses: https://runwayml.com/learn/",
        "evidence_requirements": "30-second 1080p/4K mastered MP4 video link and accompanying storyboard document with prompt parameters.",
        "display_order": 3,
        "resource_links": [
            {"title": "Runway Academy: Generative Video Production", "url": "https://runwayml.com/learn/", "source": "Runway Academy"},
            {"title": "Luma AI Dream Machine Tutorials", "url": "https://lumalabs.ai/dream-machine", "source": "Luma AI"},
            {"title": "Scaler: Digital Media & Visual Storytelling", "url": "https://www.scaler.com/topics/", "source": "Scaler"}
        ]
    },
    {
        "id": "mod-med-04",
        "track_id": "trk-06",
        "code": "MED-401",
        "title": "Voice Synthesis, Multilingual Localization & Sound Design",
        "description": "Generating expressive voiceovers with ElevenLabs, dynamic background scores with Suno/Udio, and lip-sync multilingual localization.",
        "learning_outcomes": "1. Clone and modulate voice models with custom emotion, pacing, and pitch. 2. Compose dynamic background ambient music scores matching scene sentiment with Suno. 3. Translate and lip-sync video narration into Hindi, Marathi, and English. 4. Master audio frequency balance with spectral de-noising and loudness normalization (-14 LUFS).",
        "exercise_instructions": "STEP 1: Script a 60-second instructional walkthrough.\n\nSTEP 2: Synthesize voiceover in English and Hindi using ElevenLabs with appropriate inflection.\n\nSTEP 3: Generate a bespoke instrumental acoustic soundtrack with Suno/Udio.\n\nSTEP 4: Mix voice and music in Audacity / Premiere, ensuring vocal clarity over background audio.",
        "evidence_requirements": "Audio stems (vocal + music + mixed master) and video clip with accurate multilingual subtitle files (.srt).",
        "display_order": 4,
        "resource_links": [
            {"title": "ElevenLabs API Documentation & Voice Design", "url": "https://elevenlabs.io/docs", "source": "ElevenLabs"},
            {"title": "Berklee Online: Sound Design & Foley Fundamentals", "url": "https://online.berklee.edu/", "source": "Berklee Online"},
            {"title": "Audacity Audio Mastering Guide", "url": "https://manual.audacityteam.org/", "source": "Audacity"}
        ]
    },
    {
        "id": "mod-med-05",
        "track_id": "trk-06",
        "code": "MED-501",
        "title": "3D Generative Asset Creation & Spatial Computing",
        "description": "Text-to-3D mesh generation using Meshy, Spline AI, and Tripo3D. Polygon retopology, PBR texture mapping, and interactive WebGL / AR export.",
        "learning_outcomes": "1. Generate clean 3D polygonal models from text descriptions and reference images. 2. Retopologize high-poly meshes to lightweight game-ready budgets (<20k polys). 3. Bake PBR texture maps (Albedo, Normal, Roughness, Metalness). 4. Embed interactive 3D assets into responsive web pages using Three.js / Spline WebGL.",
        "exercise_instructions": "STEP 1: Generate a 3D mascot or hardware asset using Meshy / Tripo3D.\n\nSTEP 2: Import into Blender or Spline to optimize polygon count and apply PBR materials.\n\nSTEP 3: Export as glTF / USDZ format and create a web page that allows users to orbit and inspect the 3D model.\n\nSTEP 4: Study Three.js Journey and Spline 3D Design tutorials: https://spline.design/",
        "evidence_requirements": "3D model glTF file link and live interactive WebGL webpage URL allowing real-time 3D rotation and zoom.",
        "display_order": 5,
        "resource_links": [
            {"title": "Spline 3D Design & WebGL Tutorials", "url": "https://spline.design/tutorials", "source": "Spline 3D"},
            {"title": "Three.js Official Documentation & Examples", "url": "https://threejs.org/docs/", "source": "Three.js"},
            {"title": "Blender Foundation: 3D Retopology & UV Unwrapping", "url": "https://www.blender.org/support/tutorials/", "source": "Blender"}
        ]
    },
    {
        "id": "mod-med-06",
        "track_id": "trk-06",
        "code": "MED-601",
        "title": "Job-Ready Digital Campaign Showcase & Creative Portfolio Viva",
        "description": "Delivering an integrated multi-modal brand campaign (Design system + 4K cinematic teaser + 3D web interactive), Behance portfolio publishing, and creative defense.",
        "learning_outcomes": "1. Deliver a cohesive multi-channel campaign portfolio meeting international creative agency standards. 2. Publish an in-depth case study on Behance and Dribbble detailing creative process and AI tool stack. 3. Document ethical considerations and intellectual property provenance for all generative assets. 4. Defend creative choices in an industry panel viva.",
        "exercise_instructions": "STEP 1: Synthesize all creative assets (Brand tokens, UI prototype, 30s video, 3D asset, voiceover) into an integrated campaign.\n\nSTEP 2: Publish a comprehensive Behance case study with before/after comparisons and design rationale.\n\nSTEP 3: Record a 5-minute creative walkthrough pitch.\n\nSTEP 4: Review Awwwards Agency Case Study Standards: https://www.awwwards.com/",
        "evidence_requirements": "Public Behance / Dribbble case study URL, campaign website link, and recorded 5-minute creative director defense video.",
        "display_order": 6,
        "resource_links": [
            {"title": "Behance Case Study Architecture Best Practices", "url": "https://www.behance.net/", "source": "Behance"},
            {"title": "Awwwards: Masterclasses in Digital Media & Web Design", "url": "https://www.awwwards.com/", "source": "Awwwards"},
            {"title": "Scaler: Creative Tech Careers & Portfolio Development", "url": "https://www.scaler.com/topics/", "source": "Scaler"}
        ]
    }
]

# ═════════════════════════════════════════════════════════════════════════════
# 36 EXHAUSTIVE INDUSTRY PROJECT KITS (6 per track: Level 1 to Level 4)
# ═════════════════════════════════════════════════════════════════════════════
PROJECTS = [
    # ── TRACK 1: AI-assisted Software Development (trk-01) ──
    {
        "id": "proj-swe-01",
        "track_id": "trk-01",
        "title": "Automated Unit Test & Regression Suite Generator (Level 1)",
        "domain": "Software Quality Assurance",
        "beneficiary": "JDCOEM Computer Science Department & Student Labs",
        "problem_statement": "Student lab assignments frequently lack unit tests, leading to regressions and high manual grading effort for faculty.",
        "success_metric": "Auto-generates pytest suites achieving >85% branch coverage on student Python submissions in <30 seconds.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://github.com/pytest-dev/pytest",
        "license": "MIT Open Source",
        "recommended_tools": "GitHub Copilot, Cursor, pytest, pytest-cov",
        "track_modules": "SWE-101, SWE-201",
        "track_tools": "GitHub Copilot, Cursor, Pytest"
    },
    {
        "id": "proj-swe-02",
        "track_id": "trk-01",
        "title": "Decoupled Campus Event Booking & QR Pass Service (Level 2)",
        "domain": "Full-Stack Web Engineering",
        "beneficiary": "JDCOEM Student Council & College Event Organizers",
        "problem_statement": "College festivals and seminars suffer from chaotic physical ticket lines and duplicate entry fraud.",
        "success_metric": "FastAPI + React event management service processing 200+ concurrent bookings with cryptographically signed QR codes.",
        "difficulty_level": 2,
        "estimated_hours": 50,
        "source_url": "https://github.com/fastapi/fastapi",
        "license": "Academic License",
        "recommended_tools": "Cursor, Copilot, FastAPI, Pydantic, PostgreSQL",
        "track_modules": "SWE-101, SWE-201, SWE-301",
        "track_tools": "Cursor, FastAPI, PostgreSQL"
    },
    {
        "id": "proj-swe-03",
        "track_id": "trk-01",
        "title": "CLI Terminal Autonomous Git Refactoring Agent (Level 3)",
        "domain": "Developer Tools & Automation",
        "beneficiary": "Engineering Students & Open-Source Maintainers",
        "problem_statement": "Developers spend up to 40% of their coding time manually refactoring boilerplate and updating deprecated APIs across multi-file codebases.",
        "success_metric": "Command-line agent that traverses a repository, identifies deprecated calls, applies AST transforms, verifies tests, and creates clean git commits.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://github.com/aider-ai/aider",
        "license": "Apache 2.0",
        "recommended_tools": "Claude Code, Aider, Python AST, GitPython",
        "track_modules": "SWE-301, SWE-401",
        "track_tools": "Claude Code, Aider, Git"
    },
    {
        "id": "proj-swe-04",
        "track_id": "trk-01",
        "title": "Automated DevSecOps Pipeline & Vulnerability Remediation Bot (Level 3)",
        "domain": "Application Security & DevSecOps",
        "beneficiary": "College IT Infrastructure & Cloud Hosting Teams",
        "problem_statement": "Student project submissions frequently contain hardcoded secrets, outdated vulnerable dependencies, and SQL injection flaws.",
        "success_metric": "GitHub Actions bot that runs SAST scans, generates automated pull requests with remediated code, and verifies zero regression.",
        "difficulty_level": 3,
        "estimated_hours": 80,
        "source_url": "https://github.com/semgrep/semgrep",
        "license": "MIT Open Source",
        "recommended_tools": "Semgrep, Snyk, GitHub Actions, Copilot Chat",
        "track_modules": "SWE-201, SWE-501",
        "track_tools": "Semgrep, Snyk, GitHub Actions"
    },
    {
        "id": "proj-swe-05",
        "track_id": "trk-01",
        "title": "Scalable Microservices API Gateway with Rate-Limiting & RBAC (Level 4)",
        "domain": "Distributed Cloud Systems",
        "beneficiary": "JDCOEM Central Enterprise IT & Smart Campus Systems",
        "problem_statement": "Multiple campus applications (library, hostel, cafeteria, exam portal) operate in silos with redundant authentication and no traffic rate-limiting.",
        "success_metric": "High-throughput API gateway supporting JWT SSO, token bucket rate-limiting (1000 req/sec), and distributed telemetry with p99 < 50ms.",
        "difficulty_level": 4,
        "estimated_hours": 100,
        "source_url": "https://github.com/Kong/kong",
        "license": "Apache 2.0",
        "recommended_tools": "FastAPI, Redis, Docker, Prometheus, Grafana",
        "track_modules": "SWE-301, SWE-501, SWE-601",
        "track_tools": "FastAPI, Docker, Redis"
    },
    {
        "id": "proj-swe-06",
        "track_id": "trk-01",
        "title": "Job-Ready Capstone: Full-Stack Cloud ERP with Zero-Downtime CI/CD (Level 4)",
        "domain": "Enterprise Software Engineering",
        "beneficiary": "JDCOEM Academic Administration & Regional MSMEs",
        "problem_statement": "Small manufacturing enterprises in Vidarbha / Nagpur region lack modern, scalable ERP solutions with automated CI/CD deployments.",
        "success_metric": "Complete multi-tenant ERP system deployed on AWS/Render with Docker, automated Blue-Green deployments, and passing live architectural viva.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://github.com/frappe/erpnext",
        "license": "GPLv3 / Open Source",
        "recommended_tools": "FastAPI, React, PostgreSQL, Docker, GitHub Actions, SonarQube",
        "track_modules": "SWE-101 to SWE-601",
        "track_tools": "Docker, GitHub Actions, SonarQube, FastAPI"
    },

    # ── TRACK 2: Data Analytics & Machine Learning (trk-02) ──
    {
        "id": "proj-da-01",
        "track_id": "trk-02",
        "title": "Automated Academic Performance & Dropout Risk Profiler (Level 1)",
        "domain": "Educational Data Mining",
        "beneficiary": "JDCOEM Academic Mentors & Student Guidance Cell",
        "problem_statement": "Faculty advisors currently detect struggling students only after end-semester exams, preventing timely remediation.",
        "success_metric": "Identifies at-risk students with >82% accuracy by Mid-Term using attendance, assignment submissions, and internal assessment trends.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success",
        "license": "Open Data CC-BY 4.0",
        "recommended_tools": "ydata-profiling, Scikit-Learn, Pandas, Streamlit",
        "track_modules": "DAML-101, DAML-201",
        "track_tools": "ydata-profiling, Pandas, Scikit-Learn"
    },
    {
        "id": "proj-da-02",
        "track_id": "trk-02",
        "title": "AutoML Hospital Patient Readmission Risk Predictor (Level 2)",
        "domain": "Healthcare Predictive Analytics",
        "beneficiary": "Regional Government & Charitable Hospitals (Nagpur)",
        "problem_statement": "Hospital emergency wards face overcrowding due to preventable 30-day readmissions of chronic disease patients.",
        "success_metric": "Ensemble AutoML pipeline achieving AUC-ROC > 0.88 with cross-validated calibration across diabetic and cardiac cohorts.",
        "difficulty_level": 2,
        "estimated_hours": 55,
        "source_url": "https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008",
        "license": "Public Domain",
        "recommended_tools": "PyCaret, FLAML, LightGBM, Optuna",
        "track_modules": "DAML-101, DAML-201",
        "track_tools": "PyCaret, LightGBM, Optuna"
    },
    {
        "id": "proj-da-03",
        "track_id": "trk-02",
        "code": "DAML-PROJ-3",
        "title": "Explainable Loan Credit Underwriting & Bias Auditor (Level 3)",
        "domain": "Fintech & Algorithmic Fairness",
        "beneficiary": "Regional Rural Banks & Micro-Finance Lending Institutions",
        "problem_statement": "Automated credit underwriting algorithms often exhibit unintended demographic biases against rural and low-income borrowers without transparent explanations.",
        "success_metric": "XGBoost credit scoring system with interactive SHAP individual explanation reports and Fairlearn Disparate Impact ratio > 0.85.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://www.kaggle.com/datasets/laotse/credit-risk-dataset",
        "license": "Open Database License",
        "recommended_tools": "SHAP, Fairlearn, XGBoost, Streamlit",
        "track_modules": "DAML-201, DAML-301",
        "track_tools": "SHAP, Fairlearn, XGBoost"
    },
    {
        "id": "proj-da-04",
        "track_id": "trk-02",
        "title": "Multilingual Campus Regulatory RAG Knowledge Assistant (Level 3)",
        "domain": "Natural Language Processing & RAG",
        "beneficiary": "JDCOEM Students, Faculty & University Administration",
        "problem_statement": "Students struggle to navigate 200+ pages of academic autonomous regulations, ordinance booklets, and exam guidelines.",
        "success_metric": "Qdrant-backed hybrid RAG system answering policy questions in English, Hindi, and Marathi with exact ordinance citations and Ragas faithfulness > 0.88.",
        "difficulty_level": 3,
        "estimated_hours": 85,
        "source_url": "https://qdrant.tech",
        "license": "Academic License",
        "recommended_tools": "Qdrant, LangChain, Cohere Re-rank, Ragas, OpenAI",
        "track_modules": "DAML-301, DAML-401",
        "track_tools": "Qdrant, LangChain, Ragas"
    },
    {
        "id": "proj-da-05",
        "track_id": "trk-02",
        "title": "Domain-Specific Legal & Academic LLM Fine-Tuning with QLoRA (Level 4)",
        "domain": "Large Language Model Engineering",
        "beneficiary": "Legal Aid Clinics & University Autonomous Governance Cell",
        "problem_statement": "General foundation models hallucinate specific Indian legal statutes and autonomous college grading rules without specialized adaptation.",
        "success_metric": "Fine-tuned Llama 3 8B model via QLoRA achieving >92% factual accuracy on university statutory benchmarks with GGUF export for offline laptop inference.",
        "difficulty_level": 4,
        "estimated_hours": 105,
        "source_url": "https://huggingface.co/models",
        "license": "Apache 2.0",
        "recommended_tools": "Hugging Face TRL, Unsloth, Llama 3, WandB, Ollama",
        "track_modules": "DAML-401, DAML-501",
        "track_tools": "Unsloth, Hugging Face, WandB"
    },
    {
        "id": "proj-da-06",
        "track_id": "trk-02",
        "title": "Job-Ready Capstone: Enterprise Real-Time Fraud Detection MLOps Engine (Level 4)",
        "domain": "Production Machine Learning Operations",
        "beneficiary": "Fintech Payment Gateways & Banking Systems",
        "problem_statement": "Financial payment gateways must classify fraud transactions in <50ms while tracking model drift across changing holiday spending patterns.",
        "success_metric": "End-to-end MLOps pipeline with MLflow registry, Dockerized FastAPI serving (p99 latency < 35ms), and Evidently AI drift alerts.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud",
        "license": "Open Data",
        "recommended_tools": "MLflow, FastAPI, Evidently AI, Docker, Locust, PostgreSQL",
        "track_modules": "DAML-101 to DAML-601",
        "track_tools": "MLflow, Evidently AI, Docker, FastAPI"
    },

    # ── TRACK 3: Automation & AI Agents (trk-03) ──
    {
        "id": "proj-ag-01",
        "track_id": "trk-03",
        "title": "Autonomous Intelligent Email Triage & Calendar Dispatcher (Level 1)",
        "domain": "Workflow Automation & Assistant Agents",
        "beneficiary": "Department HODs, Faculty & College Administration",
        "problem_statement": "College department heads receive 100+ daily emails (leaves, seminar approvals, exam inquiries) requiring tedious manual sorting.",
        "success_metric": "Agent that classifies incoming emails into 5 categories, extracts action items, and drafts contextual replies with 90% human acceptance.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://developers.google.com/gmail/api",
        "license": "MIT Open Source",
        "recommended_tools": "OpenAI Function Calling, Pydantic, Gmail API, Python",
        "track_modules": "AGN-101, AGN-201",
        "track_tools": "OpenAI, Pydantic, Gmail API"
    },
    {
        "id": "proj-ag-02",
        "track_id": "trk-03",
        "title": "Event-Driven Incident Alert & Server Ops Automation (Level 2)",
        "domain": "IT Operations & Low-Code Orchestration",
        "beneficiary": "Campus Data Center & Computer Lab Network Administrators",
        "problem_statement": "Server downtime and lab switch outages are often discovered only when students complain during practical examinations.",
        "success_metric": "n8n workflow that monitors campus servers every 60 seconds, auto-diagnoses ping/port drops, and alerts Telegram/Slack channels.",
        "difficulty_level": 2,
        "estimated_hours": 50,
        "source_url": "https://n8n.io",
        "license": "Fair-Code / Open Source",
        "recommended_tools": "n8n, Docker, Telegram Bot API, Bash Scripting",
        "track_modules": "AGN-201, AGN-301",
        "track_tools": "n8n, Docker, Telegram API"
    },
    {
        "id": "proj-ag-03",
        "track_id": "trk-03",
        "title": "Hierarchical Multi-Agent Competitive Market Research Crew (Level 3)",
        "domain": "Multi-Agent Swarm Intelligence",
        "beneficiary": "JDCOEM Entrepreneurship Cell & Campus Startups",
        "problem_statement": "Student entrepreneurs spend weeks gathering competitor data, pricing models, and market trends manually.",
        "success_metric": "CrewAI 3-agent swarm (Scout, Analyst, Report Writer) that generates a comprehensive 10-page market dossier in <8 minutes.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://github.com/crewAIInc/crewAI",
        "license": "MIT Open Source",
        "recommended_tools": "CrewAI, Serper API, Claude 3.5 Sonnet, Markdown",
        "track_modules": "AGN-101, AGN-301",
        "track_tools": "CrewAI, Serper, Claude"
    },
    {
        "id": "proj-ag-04",
        "track_id": "trk-03",
        "title": "Autonomous Web Research & Competitive Pricing Browser Agent (Level 3)",
        "domain": "Autonomous Web UI Agents",
        "beneficiary": "Regional E-Commerce Retailers & Procurement Offices",
        "problem_statement": "Procurement teams manually check 10+ supplier websites daily to compare prices on electronic components and laboratory chemicals.",
        "success_metric": "Browser-Use agent that autonomously logs into portals, navigates category trees, bypasses modal popups, and extracts live pricing into PostgreSQL.",
        "difficulty_level": 3,
        "estimated_hours": 80,
        "source_url": "https://github.com/browser-use/browser-use",
        "license": "MIT Open Source",
        "recommended_tools": "Browser-Use, Playwright, Headless Chromium, Python",
        "track_modules": "AGN-301, AGN-401",
        "track_tools": "Browser-Use, Playwright"
    },
    {
        "id": "proj-ag-05",
        "track_id": "trk-03",
        "title": "Agentic Observability & Token Cost Optimization Proxy (Level 4)",
        "domain": "AI Systems Engineering & FinOps",
        "beneficiary": "Enterprise AI Startups & University Research Labs",
        "problem_statement": "Deploying multi-turn agents without telemetry results in runaway API bills ($100s in hours) and unexplainable reasoning loops.",
        "success_metric": "Langfuse-instrumented reverse proxy that tracks cost per student session, enforces strict token budgets, and terminates loops with 100% reliability.",
        "difficulty_level": 4,
        "estimated_hours": 100,
        "source_url": "https://langfuse.com",
        "license": "MIT Open Source",
        "recommended_tools": "Langfuse, FastAPI, Redis, OpenTelemetry, Arize Phoenix",
        "track_modules": "AGN-401, AGN-501",
        "track_tools": "Langfuse, Redis, OpenTelemetry"
    },
    {
        "id": "proj-ag-06",
        "track_id": "trk-03",
        "title": "Job-Ready Capstone: Autonomous IT Service Desk Agent with Human-in-the-Loop (Level 4)",
        "domain": "Enterprise Autonomous Agent Systems",
        "beneficiary": "JDCOEM IT Helpdesk & Corporate IT Infrastructure",
        "problem_statement": "Campus helpdesk tickets for password resets, software licenses, and VPN access have 24-48 hour resolution backlogs.",
        "success_metric": "LangGraph multi-agent service desk that resolves 65% of standard requests automatically and routes sensitive actions to human admins with approval tokens.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://github.com/langchain-ai/langgraph",
        "license": "MIT Open Source",
        "recommended_tools": "LangGraph, FastAPI, WebSockets, Docker, Redis, Slack Bolt",
        "track_modules": "AGN-101 to AGN-601",
        "track_tools": "LangGraph, FastAPI, Docker, Redis"
    },

    # ── TRACK 4: Engineering & Applied Innovation (trk-04) ──
    {
        "id": "proj-eng-01",
        "track_id": "trk-04",
        "title": "Industrial Vibrational FFT Spectral Anomaly Detector (Level 1)",
        "domain": "Mechanical Diagnostics & Signal Processing",
        "beneficiary": "Mechanical Engineering Workshops & Industrial CNC Labs",
        "problem_statement": "Rotary shaft imbalance and bearing wear go unnoticed until catastrophic tool breakage occurs during machining practicals.",
        "success_metric": "Processes accelerometer vibration telemetry, computes FFT power spectral density, and flags harmonic anomalies with >88% precision.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://www.nasa.gov",
        "license": "Public Domain",
        "recommended_tools": "SciPy, NumPy, Pandas, Matplotlib, Streamlit",
        "track_modules": "ENG-101, ENG-201",
        "track_tools": "SciPy, Pandas, Streamlit"
    },
    {
        "id": "proj-eng-02",
        "track_id": "trk-04",
        "title": "Algorithmic Generative Design for Structural Lightweighting (Level 2)",
        "domain": "Computational CAD & Finite Element Analysis",
        "beneficiary": "Automotive & Drone Fabrication Labs",
        "problem_statement": "Drone frame components fabricated by traditional milling are unnecessarily heavy, limiting battery flight time to under 18 minutes.",
        "success_metric": "Algorithmic topology optimization yielding a 35% weight reduction on drone motor arms while preserving structural safety factor > 2.0.",
        "difficulty_level": 2,
        "estimated_hours": 55,
        "source_url": "https://wiki.freecad.org/Power_users_hub",
        "license": "LGPL Open Source",
        "recommended_tools": "FreeCAD Python, CalculiX FEA, Onshape, Python",
        "track_modules": "ENG-101, ENG-201",
        "track_tools": "FreeCAD, CalculiX, Python"
    },
    {
        "id": "proj-eng-03",
        "track_id": "trk-04",
        "title": "TinyML Real-Time Gesture Recognition on Microcontroller (Level 3)",
        "domain": "Embedded Edge AI & TinyML",
        "beneficiary": "Assistive Healthcare & Wearable Device Manufacturers",
        "problem_statement": "Wearable devices for speech-impaired individuals require low-latency offline recognition without streaming raw sensor data to cloud.",
        "success_metric": "Quantized INT8 neural model deployed on ESP32 running inference in <35ms with <24KB RAM usage and 94% gesture accuracy.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://www.edgeimpulse.com",
        "license": "Academic License",
        "recommended_tools": "Edge Impulse, TensorFlow Lite Micro, ESP32, Arduino C++",
        "track_modules": "ENG-201, ENG-301",
        "track_tools": "Edge Impulse, TFLite Micro, ESP32"
    },
    {
        "id": "proj-eng-04",
        "track_id": "trk-04",
        "title": "Industrial PCB Surface Solder Defect Vision Inspector (Level 3)",
        "domain": "Industrial Computer Vision & Automation",
        "beneficiary": "Electronics Manufacturing Clusters (MIDC Nagpur)",
        "problem_statement": "Manual microscopic inspection of printed circuit boards is fatiguing, resulting in a 12% defect escape rate to end customers.",
        "success_metric": "YOLOv11 defect detector identifying missing solder, bridged pins, and misaligned chips at 45 FPS on live industrial camera feed.",
        "difficulty_level": 3,
        "estimated_hours": 85,
        "source_url": "https://universe.roboflow.com",
        "license": "Open Data",
        "recommended_tools": "Roboflow, YOLOv11, OpenCV, ONNX Runtime",
        "track_modules": "ENG-301, ENG-401",
        "track_tools": "YOLOv11, OpenCV, Roboflow"
    },
    {
        "id": "proj-eng-05",
        "track_id": "trk-04",
        "title": "Predictive Turbomachinery Remaining Useful Life (RUL) Forecaster (Level 4)",
        "domain": "Industrial Reliability Engineering & Deep Learning",
        "beneficiary": "Thermal Power Plants & Heavy Process Industry (Vidarbha)",
        "problem_statement": "Unscheduled turbine outages cost power stations hundreds of thousands of dollars per hour in downtime and grid penalties.",
        "success_metric": "Bidirectional LSTM regression model predicting remaining machine cycles on NASA C-MAPSS dataset with RMSE < 14.5 cycles.",
        "difficulty_level": 4,
        "estimated_hours": 100,
        "source_url": "https://data.nasa.gov",
        "license": "NASA Open Data",
        "recommended_tools": "PyTorch, Scikit-Learn, Streamlit, Pandas",
        "track_modules": "ENG-401, ENG-501",
        "track_tools": "PyTorch, SciPy, Streamlit"
    },
    {
        "id": "proj-eng-06",
        "track_id": "trk-04",
        "title": "Job-Ready Capstone: Smart Campus Industrial IoT Edge Gateway & Telemetry (Level 4)",
        "domain": "Cyber-Physical Systems & Industrial IoT",
        "beneficiary": "JDCOEM Smart Energy & Solar Grid Facility",
        "problem_statement": "Campus solar arrays and power transformer banks lack real-time digital monitoring, causing delayed discovery of inverter phase faults.",
        "success_metric": "End-to-end edge gateway on Raspberry Pi running MQTT broker, local TinyML anomaly inference, InfluxDB logging, and live Grafana monitoring.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://grafana.com",
        "license": "Apache 2.0",
        "recommended_tools": "Mosquitto MQTT, InfluxDB, Grafana, Docker, Python, Raspberry Pi",
        "track_modules": "ENG-101 to ENG-601",
        "track_tools": "Grafana, InfluxDB, Mosquitto, Docker"
    },

    # ── TRACK 5: AI for Entrepreneurship & Business (trk-05) ──
    {
        "id": "proj-biz-01",
        "track_id": "trk-05",
        "title": "AI Customer Discovery & Problem-Solution Fit Analyzer (Level 1)",
        "domain": "Entrepreneurship & Product Strategy",
        "beneficiary": "JDCOEM Student Innovators & Incubation Applicants",
        "problem_statement": "Student startup pitches often propose solutions looking for problems, failing because no structured customer discovery interviews were conducted.",
        "success_metric": "Ingests 15 customer transcripts, extracts prioritized pain clusters, maps competitive alternatives, and scores Problem-Solution Fit > 75/100.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://www.startupschool.org",
        "license": "Educational Use",
        "recommended_tools": "Claude, Perplexity AI, Google Sheets, Streamlit",
        "track_modules": "BIZ-101, BIZ-201",
        "track_tools": "Claude, Perplexity, Streamlit"
    },
    {
        "id": "proj-biz-02",
        "track_id": "trk-05",
        "title": "Automated SaaS 3-Statement Financial Modeling & Unit Economics (Level 2)",
        "domain": "Venture Finance & Financial Modeling",
        "beneficiary": "Regional Micro-Enterprises & Early-Stage Founders",
        "problem_statement": "Early-stage founders lack formal accounting backgrounds and miscalculate burn rates, running out of cash unexpectedly.",
        "success_metric": "Interactive 36-month dynamic financial model calculating CAC, LTV, monthly runway, and break-even revenue under 3 growth scenarios.",
        "difficulty_level": 2,
        "estimated_hours": 50,
        "source_url": "https://corporatefinanceinstitute.com",
        "license": "Academic License",
        "recommended_tools": "Google Sheets API, Python, NumPy, Streamlit",
        "track_modules": "BIZ-101, BIZ-201",
        "track_tools": "Python, NumPy, Google Sheets"
    },
    {
        "id": "proj-biz-03",
        "track_id": "trk-05",
        "title": "Algorithmic Pricing Engine & Demand Elasticity Optimizer (Level 3)",
        "domain": "Revenue Management & Quantitative Marketing",
        "beneficiary": "Local Agricultural Aggregators & Retail Businesses",
        "problem_statement": "Regional agricultural cooperatives set prices arbitrarily, suffering low margins during supply gluts and lost volume during shortages.",
        "success_metric": "Estimates price elasticity of demand from historical sales data and dynamically optimizes selling prices to increase gross margin by ≥8%.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://www.kaggle.com",
        "license": "Open Data",
        "recommended_tools": "Scikit-Learn, SciPy, Pandas, Streamlit",
        "track_modules": "BIZ-201, BIZ-301",
        "track_tools": "Scikit-Learn, SciPy, Pandas"
    },
    {
        "id": "proj-biz-04",
        "track_id": "trk-05",
        "title": "AI Legal Contract Redliner & Regulatory Compliance Auditor (Level 3)",
        "domain": "Legal Technology & Regulatory Compliance",
        "beneficiary": "Campus Startups, MSMEs & Freelance Developers",
        "problem_statement": "Early-stage startups sign unfavorable client master service agreements (MSAs) containing unlimited liability and loss of intellectual property.",
        "success_metric": "Analyzes legal agreements in <30 seconds, flags indemnification traps, and audits data clauses against India DPDP Act 2023 with 92% accuracy.",
        "difficulty_level": 3,
        "estimated_hours": 85,
        "source_url": "https://www.lawinsider.com",
        "license": "Open Access",
        "recommended_tools": "Claude 3.5 Sonnet, Pydantic, FastAPI, Streamlit",
        "track_modules": "BIZ-301, BIZ-401",
        "track_tools": "Claude, FastAPI, Streamlit"
    },
    {
        "id": "proj-biz-05",
        "track_id": "trk-05",
        "title": "Automated Investor Pitch Deck Generator & VC Q&A Stress-Tester (Level 4)",
        "domain": "Venture Capital & Pitch Preparation",
        "beneficiary": "JDCOEM Innovation & Incubation Center (IIC) Startups",
        "problem_statement": "Founders freeze during seed investor pitch Q&A when challenged on unvalidated churn assumptions or defensibility moats.",
        "success_metric": "Generates 12-slide Sequoia-style pitch decks and hosts real-time voice/text simulated VC partner grilling sessions with actionable feedback.",
        "difficulty_level": 4,
        "estimated_hours": 100,
        "source_url": "https://gamma.app",
        "license": "Educational Use",
        "recommended_tools": "Gamma, Tome, Claude 3.5 Sonnet, ElevenLabs, FastAPI",
        "track_modules": "BIZ-401, BIZ-501",
        "track_tools": "Gamma, Claude, ElevenLabs"
    },
    {
        "id": "proj-biz-06",
        "track_id": "trk-05",
        "title": "Job-Ready Capstone: Commercial Venture Commercialization Dossier & Defense (Level 4)",
        "domain": "New Venture Creation & Incubation",
        "beneficiary": "JDCOEM Incubation Advisory Board & Angel Investor Networks",
        "problem_statement": "Bridging the gap between academic student engineering projects and viable, fundable commercially registered technology ventures.",
        "success_metric": "Complete commercialization blueprint with deployed MVP, 50+ validated user waitlists/pilot LOIs, audited financials, and live incubation board defense.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://www.startupindia.gov.in",
        "license": "Proprietary / Founder Owned",
        "recommended_tools": "Full Tech Stack (FastAPI/React), Stripe/Razorpay, Google Analytics",
        "track_modules": "BIZ-101 to BIZ-601",
        "track_tools": "FastAPI, React, Razorpay, Google Analytics"
    },

    # ── TRACK 6: AI for Creative Design & Digital Media (trk-06) ──
    {
        "id": "proj-med-01",
        "track_id": "trk-06",
        "title": "Tokenized Institutional Brand Identity & Design System (Level 1)",
        "domain": "Visual Design & Brand Systems",
        "beneficiary": "JDCOEM Media Cell & Campus Department Publications",
        "problem_statement": "College departments produce fragmented marketing collateral with conflicting colors, unapproved logos, and poor accessibility contrast.",
        "success_metric": "Full Figma tokenized design system (Typography, Spacing, Color tokens) passing WCAG AAA contrast and exported to CSS custom properties.",
        "difficulty_level": 1,
        "estimated_hours": 35,
        "source_url": "https://m3.material.io",
        "license": "Creative Commons CC-BY",
        "recommended_tools": "Figma, Adobe Firefly, Midjourney, Tokens Studio",
        "track_modules": "MED-101, MED-201",
        "track_tools": "Figma, Adobe Firefly, Midjourney"
    },
    {
        "id": "proj-med-02",
        "track_id": "trk-06",
        "title": "Generative Responsive Web App Prototyping with v0 (Level 2)",
        "domain": "UI/UX & Frontend Design Engineering",
        "beneficiary": "Student Developers & Hackathon Participants",
        "problem_statement": "Engineering students build powerful backends during hackathons but lose competitions due to crude, unpolished user interfaces.",
        "success_metric": "Rapidly prototypes complete multi-page responsive dashboards in v0.dev and exports production Tailwind CSS + React components.",
        "difficulty_level": 2,
        "estimated_hours": 50,
        "source_url": "https://v0.dev",
        "license": "MIT Open Source",
        "recommended_tools": "v0.dev, Figma, Tailwind CSS, React, Lucide Icons",
        "track_modules": "MED-101, MED-201",
        "track_tools": "v0.dev, Figma, Tailwind CSS"
    },
    {
        "id": "proj-med-03",
        "track_id": "trk-06",
        "title": "Cinematic AI Campus Innovation Film & Motion Choreography (Level 3)",
        "domain": "Generative Video & Digital Storytelling",
        "beneficiary": "JDCOEM Admissions, Public Relations & Student Recruitment",
        "problem_statement": "Commercial video production agencies charge exorbitant fees ($2,000+) to produce college promotional trailers with long lead times.",
        "success_metric": "Produces a 45-second cinematic 4K video teaser using Runway Gen-3 and Luma Dream Machine with consistent character lighting and motion camera trajectories.",
        "difficulty_level": 3,
        "estimated_hours": 75,
        "source_url": "https://runwayml.com",
        "license": "Educational Use",
        "recommended_tools": "Runway Gen-3, Luma Dream Machine, DaVinci Resolve, Midjourney",
        "track_modules": "MED-201, MED-301",
        "track_tools": "Runway Gen-3, Luma, DaVinci Resolve"
    },
    {
        "id": "proj-med-04",
        "track_id": "trk-06",
        "title": "Multilingual Expressive Voice Synthesis & Sound Design Suite (Level 3)",
        "domain": "Synthetic Audio & Localization Engineering",
        "beneficiary": "E-Learning Platforms & Regional Language Education",
        "problem_statement": "Online technical video tutorials in English exclude regional students who learn better in Hindi and Marathi.",
        "success_metric": "Automated voice cloning and synchronization pipeline translating English technical tutorials into natural Marathi and Hindi with -14 LUFS mastering.",
        "difficulty_level": 3,
        "estimated_hours": 85,
        "source_url": "https://elevenlabs.io",
        "license": "Academic License",
        "recommended_tools": "ElevenLabs, Suno, Audacity, Whisper AI, Python",
        "track_modules": "MED-301, MED-401",
        "track_tools": "ElevenLabs, Suno, Whisper"
    },
    {
        "id": "proj-med-05",
        "track_id": "trk-06",
        "title": "Interactive 3D WebGL Digital Twin & Spatial Asset Showcase (Level 4)",
        "domain": "3D Generative Graphics & Spatial Web",
        "beneficiary": "JDCOEM Virtual Campus Tour & Architecture Labs",
        "problem_statement": "Prospective students and parents from outside Maharashtra cannot tour the campus facilities, library, and laboratories interactively.",
        "success_metric": "Generates game-ready 3D campus building models with Meshy and Spline, retopologized to <25k polygons, running smoothly at 60 FPS in standard mobile browsers.",
        "difficulty_level": 4,
        "estimated_hours": 100,
        "source_url": "https://spline.design",
        "license": "Open Access",
        "recommended_tools": "Meshy, Spline 3D, Blender, Three.js, WebGL",
        "track_modules": "MED-401, MED-501",
        "track_tools": "Spline 3D, Meshy, Three.js"
    },
    {
        "id": "proj-med-06",
        "track_id": "trk-06",
        "title": "Job-Ready Capstone: Full-Spectrum Multi-Modal Brand Campaign Portfolio (Level 4)",
        "domain": "Creative Direction & Integrated Campaign Production",
        "beneficiary": "Regional Brands, Tech Startups & Creative Agencies",
        "problem_statement": "Creative tech graduates require a comprehensive industry portfolio demonstrating mastery across typography, UI, video, audio, and 3D.",
        "success_metric": "Complete multi-modal commercial campaign published on Behance/Dribbble with live interactive landing page, passing formal creative director viva.",
        "difficulty_level": 4,
        "estimated_hours": 120,
        "source_url": "https://www.behance.net",
        "license": "All Rights Reserved / Portfolio",
        "recommended_tools": "Figma, Runway Gen-3, ElevenLabs, Spline 3D, React, Behance",
        "track_modules": "MED-101 to MED-601",
        "track_tools": "Figma, Runway, ElevenLabs, Spline 3D"
    }
]

def seed_comprehensive_curriculum():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print(f"Connecting to {DB_PATH} to seed 36 modules and 36 projects...")

    # 1. Update or Insert Modules
    from scripts.enrich_modules_comprehensive_pathways import MODULE_ENRICHMENTS

    for m in MODULES:
        res_json = json.dumps(m["resource_links"])
        enrich = MODULE_ENRICHMENTS.get(m["id"], {})
        stage = enrich.get("stage", "Beginner")
        prereq = enrich.get("prerequisites", "None — Open to all semesters and skill levels")
        duration = enrich.get("estimated_duration", "8-12 Hours (Self-paced)")
        courses_json = json.dumps(enrich.get("curated_courses", []))

        cur.execute("""
            INSERT INTO modules (id, track_id, code, title, description, stage, prerequisites, estimated_duration, learning_outcomes, exercise_instructions, evidence_requirements, display_order, version, status, resource_links, curated_courses)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '1.0.0', 'published', ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                track_id=excluded.track_id,
                code=excluded.code,
                title=excluded.title,
                description=excluded.description,
                stage=excluded.stage,
                prerequisites=excluded.prerequisites,
                estimated_duration=excluded.estimated_duration,
                learning_outcomes=excluded.learning_outcomes,
                exercise_instructions=excluded.exercise_instructions,
                evidence_requirements=excluded.evidence_requirements,
                display_order=excluded.display_order,
                resource_links=excluded.resource_links,
                curated_courses=excluded.curated_courses;
        """, (
            m["id"], m["track_id"], m["code"], m["title"], m["description"],
            stage, prereq, duration,
            m["learning_outcomes"], m["exercise_instructions"], m["evidence_requirements"],
            m["display_order"], res_json, courses_json
        ))

    # 2. Update or Insert Projects
    for p in PROJECTS:
        cur.execute("""
            INSERT INTO project_kits (id, track_id, title, domain, beneficiary, problem_statement, success_metric, difficulty_level, estimated_hours, source_url, license, recommended_tools, rubric_version, status, track_modules, track_tools)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '2.0.0', 'published', ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                track_id=excluded.track_id,
                title=excluded.title,
                domain=excluded.domain,
                beneficiary=excluded.beneficiary,
                problem_statement=excluded.problem_statement,
                success_metric=excluded.success_metric,
                difficulty_level=excluded.difficulty_level,
                estimated_hours=excluded.estimated_hours,
                source_url=excluded.source_url,
                license=excluded.license,
                recommended_tools=excluded.recommended_tools,
                track_modules=excluded.track_modules,
                track_tools=excluded.track_tools;
        """, (
            p["id"], p["track_id"], p["title"], p["domain"], p["beneficiary"],
            p["problem_statement"], p["success_metric"], p["difficulty_level"],
            p["estimated_hours"], p["source_url"], p["license"], p["recommended_tools"],
            p.get("track_modules", ""), p.get("track_tools", "")
        ))

    conn.commit()

    # Verify counts
    cur.execute("SELECT count(*) FROM modules")
    mod_count = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM project_kits")
    proj_count = cur.fetchone()[0]

    cur.execute("SELECT track_id, count(*) FROM modules GROUP BY track_id")
    mod_breakdown = cur.fetchall()

    cur.execute("SELECT track_id, count(*) FROM project_kits GROUP BY track_id")
    proj_breakdown = cur.fetchall()

    conn.close()

    print(f"SUCCESS: Total modules in DB: {mod_count}")
    print(f"Modules per track: {mod_breakdown}")
    print(f"SUCCESS: Total projects in DB: {proj_count}")
    print(f"Projects per track: {proj_breakdown}")

if __name__ == "__main__":
    seed_comprehensive_curriculum()
