"""
Comprehensive Module Enrichment Script
Applies real, curated learning resources and detailed exercise instructions
to all 11 track modules in the AI Innovation Hub DB.

Sources: NPTEL/IIT, Scaler, Microsoft Learn, Google, fast.ai, Hugging Face,
         Kaggle Learn, MIT OCW, LangChain Docs, YouTube, Coursera.
"""
import sqlite3
import json

DB_PATH = "ai_hub.db"

MODULE_DATA = {
    # ─────────────────────────────────────────────────────────────────
    # TRACK 1: AI-assisted Software Development
    # ─────────────────────────────────────────────────────────────────
    "mod-swe-01": {
        "learning_outcomes": (
            "1. Use GitHub Copilot / Cursor to explore an unfamiliar codebase in < 5 min. "
            "2. Write a semantic search query to locate specific business logic across 10 000+ LoC. "
            "3. Apply AI-driven refactoring to reduce cyclomatic complexity by ≥ 20%. "
            "4. Demonstrate before/after diff with passing test suite."
        ),
        "exercise_instructions": (
            "STEP 1 — Setup: Install GitHub Copilot in VS Code (free Academic license via "
            "https://education.github.com/pack). Read the official Copilot quick-start: "
            "https://docs.github.com/en/copilot/getting-started-with-github-copilot\n\n"
            "STEP 2 — Codebase Tour: Clone a medium-sized open-source repo (suggestion: "
            "FastAPI or Django REST Framework). Open Copilot Chat and type: "
            "\"@workspace Explain the authentication flow and list all JWT-related functions.\"\n\n"
            "STEP 3 — Semantic Search: Use Cursor IDE (https://cursor.sh) Cmd+K to ask: "
            "\"Find all places where user permissions are checked\" across the codebase.\n\n"
            "STEP 4 — Refactoring: Identify a function with cyclomatic complexity > 10. "
            "Use Copilot to rewrite it into smaller, testable units. Run existing tests.\n\n"
            "STEP 5 — Study: Complete Microsoft Learn module "
            "\"Introduction to GitHub Copilot\" (30 min): "
            "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/\n\n"
            "STEP 6 — Deeper Learning: Watch Andrej Karpathy's "
            "\"Software 2.0\" talk: https://www.youtube.com/watch?v=9CO6M2HsoIA"
        ),
        "evidence_requirements": (
            "Submit a GitHub repo link containing: "
            "(a) Screenshot of Copilot Chat conversation showing codebase exploration, "
            "(b) Git diff showing refactored function with reduced complexity, "
            "(c) CI test run passing (GitHub Actions or local pytest output), "
            "(d) 150-word reflection on AI-assisted exploration vs manual code reading."
        ),
        "resource_links": json.dumps([
            {"title": "GitHub Copilot Quickstart (Official Docs)", "url": "https://docs.github.com/en/copilot/getting-started-with-github-copilot", "source": "GitHub"},
            {"title": "Microsoft Learn: Introduction to GitHub Copilot", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/", "source": "Microsoft Learn"},
            {"title": "Cursor IDE — AI Code Editor", "url": "https://cursor.sh", "source": "Cursor"},
            {"title": "Scaler: Python Clean Code & Refactoring", "url": "https://www.scaler.com/topics/python/", "source": "Scaler"},
            {"title": "GitHub Student Developer Pack (Free Copilot)", "url": "https://education.github.com/pack", "source": "GitHub Education"},
            {"title": "YouTube: Andrej Karpathy — Software 2.0", "url": "https://www.youtube.com/watch?v=9CO6M2HsoIA", "source": "YouTube"},
        ])
    },

    "mod-swe-02": {
        "learning_outcomes": (
            "1. Generate a property-based test suite using Hypothesis covering ≥ 5 edge cases. "
            "2. Set up AFL++ or Atheris fuzzing against a sample parser. "
            "3. Run Semgrep static analysis and triage ≥ 3 real findings. "
            "4. Mock external HTTP APIs using responses or httpx mocks in pytest."
        ),
        "exercise_instructions": (
            "STEP 1 — Prerequisite Reading: Scaler article on Python Unit Testing: "
            "https://www.scaler.com/topics/python/unit-testing-in-python/\n\n"
            "STEP 2 — Property-Based Testing: Install Hypothesis (`pip install hypothesis`). "
            "Write property-based tests for a string sanitization function. "
            "Reference: https://hypothesis.readthedocs.io/en/latest/quickstart.html\n\n"
            "STEP 3 — AI-Assisted Test Generation: In GitHub Copilot, open a Python file "
            "and type the comment: `# Generate comprehensive pytest suite for the class below` "
            "and accept Copilot's suggestions. Extend and fix them.\n\n"
            "STEP 4 — Static Analysis: Install Semgrep (`pip install semgrep`). "
            "Run `semgrep --config p/python` on your codebase. "
            "Docs: https://semgrep.dev/docs/getting-started/\n\n"
            "STEP 5 — Mocking: Use `pytest-mock` or `responses` to mock a third-party API call. "
            "Reference: https://pytest-mock.readthedocs.io/\n\n"
            "STEP 6 — Microsoft Learn: \"Test Python with pytest\" (free): "
            "https://learn.microsoft.com/en-us/training/modules/test-python-with-pytest/"
        ),
        "evidence_requirements": (
            "Submit: (a) GitHub repo with Hypothesis test file and ≥ 5 property-based tests, "
            "(b) Semgrep HTML report (run `semgrep --config p/python --json > semgrep.json`), "
            "(c) Mocked API test demonstrating offline test execution, "
            "(d) AI chat transcript showing Copilot-assisted test generation."
        ),
        "resource_links": json.dumps([
            {"title": "Hypothesis: Property-Based Testing for Python", "url": "https://hypothesis.readthedocs.io/en/latest/quickstart.html", "source": "Hypothesis Docs"},
            {"title": "Semgrep Static Analysis — Getting Started", "url": "https://semgrep.dev/docs/getting-started/", "source": "Semgrep"},
            {"title": "Microsoft Learn: Test Python with pytest", "url": "https://learn.microsoft.com/en-us/training/modules/test-python-with-pytest/", "source": "Microsoft Learn"},
            {"title": "Scaler: Unit Testing in Python", "url": "https://www.scaler.com/topics/python/unit-testing-in-python/", "source": "Scaler"},
            {"title": "pytest-mock Documentation", "url": "https://pytest-mock.readthedocs.io/", "source": "pytest-mock"},
            {"title": "OWASP Testing Guide (Security Focus)", "url": "https://owasp.org/www-project-web-security-testing-guide/", "source": "OWASP"},
        ])
    },

    "mod-swe-03": {
        "learning_outcomes": (
            "1. Design a REST API specification using OpenAPI 3.1 with ≥ 5 endpoints. "
            "2. Implement JWT authentication with token expiry and refresh logic. "
            "3. Apply rate-limiting middleware (token bucket or leaky bucket). "
            "4. Document and test a database migration script using Alembic."
        ),
        "exercise_instructions": (
            "STEP 1 — API Design: Use Claude or ChatGPT to generate an OpenAPI 3.1 YAML spec "
            "for a student attendance system. Refine and validate at https://editor.swagger.io\n\n"
            "STEP 2 — FastAPI Implementation: Build the API from your spec using FastAPI. "
            "Reference: https://fastapi.tiangolo.com/tutorial/\n\n"
            "STEP 3 — JWT Auth: Add OAuth2 JWT token auth. "
            "FastAPI OAuth2 guide: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/\n\n"
            "STEP 4 — Rate Limiting: Add `slowapi` middleware. "
            "Docs: https://slowapi.readthedocs.io/\n\n"
            "STEP 5 — Database Migration: Use Alembic for schema migrations. "
            "Tutorial: https://alembic.sqlalchemy.org/en/latest/tutorial.html\n\n"
            "STEP 6 — Study: Microsoft Learn \"Introduction to REST APIs\": "
            "https://learn.microsoft.com/en-us/training/modules/introduction-to-rest-apis/\n\n"
            "STEP 7 — Deep dive: Scaler System Design — REST vs GraphQL: "
            "https://www.scaler.com/topics/rest-api/"
        ),
        "evidence_requirements": (
            "Submit: (a) GitHub repo with FastAPI app + OpenAPI spec, "
            "(b) Postman collection or `.http` file showing authenticated requests, "
            "(c) Alembic migration history (`alembic history` output), "
            "(d) Rate limit test demonstrating 429 response after threshold."
        ),
        "resource_links": json.dumps([
            {"title": "FastAPI Official Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/", "source": "FastAPI Docs"},
            {"title": "FastAPI: OAuth2 with JWT", "url": "https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/", "source": "FastAPI Docs"},
            {"title": "Swagger Editor (OpenAPI Validator)", "url": "https://editor.swagger.io", "source": "Swagger"},
            {"title": "Microsoft Learn: Introduction to REST APIs", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-rest-apis/", "source": "Microsoft Learn"},
            {"title": "Scaler: REST API Design", "url": "https://www.scaler.com/topics/rest-api/", "source": "Scaler"},
            {"title": "Alembic Migration Tutorial", "url": "https://alembic.sqlalchemy.org/en/latest/tutorial.html", "source": "SQLAlchemy / Alembic"},
        ])
    },

    # ─────────────────────────────────────────────────────────────────
    # TRACK 2: Data Analytics & Machine Learning
    # ─────────────────────────────────────────────────────────────────
    "mod-da-01": {
        "learning_outcomes": (
            "1. Profile a raw dataset identifying missing values, data types, and distributions. "
            "2. Apply at least 3 imputation strategies (mean, KNN, iterative) and compare results. "
            "3. Detect and handle outliers using IQR and z-score methods. "
            "4. Generate a data quality report using ydata-profiling."
        ),
        "exercise_instructions": (
            "STEP 1 — Dataset: Download the Telco Customer Churn dataset from Kaggle: "
            "https://www.kaggle.com/datasets/blastchar/telco-customer-churn\n\n"
            "STEP 2 — Profiling: Install ydata-profiling (`pip install ydata-profiling`) "
            "and generate an HTML report: "
            "`ProfileReport(df, title='Data Quality Report').to_file('report.html')`\n\n"
            "STEP 3 — Imputation: Use scikit-learn SimpleImputer, KNNImputer, and "
            "IterativeImputer. Compare column distributions before/after. "
            "Docs: https://scikit-learn.org/stable/modules/impute.html\n\n"
            "STEP 4 — Outlier Detection: Apply IQR fencing and Z-score filtering on numeric columns.\n\n"
            "STEP 5 — Learn: Kaggle Learn \"Data Cleaning\" micro-course (free, 4 hrs): "
            "https://www.kaggle.com/learn/data-cleaning\n\n"
            "STEP 6 — NPTEL IIT Madras \"Programming, Data Structures & Algorithms in Python\": "
            "https://nptel.ac.in/courses/106106145\n\n"
            "STEP 7 — Scaler: Pandas DataFrame operations: "
            "https://www.scaler.com/topics/pandas-tutorial/"
        ),
        "evidence_requirements": (
            "Submit: (a) Google Colab or Jupyter notebook with profiling + imputation code, "
            "(b) ydata-profiling HTML report (hosted on GitHub Pages or Drive), "
            "(c) Before/after boxplot comparison showing outlier removal, "
            "(d) 200-word data quality summary with actionable recommendations."
        ),
        "resource_links": json.dumps([
            {"title": "Kaggle Learn: Data Cleaning (Free, 4 hrs)", "url": "https://www.kaggle.com/learn/data-cleaning", "source": "Kaggle Learn"},
            {"title": "NPTEL IIT Madras: Programming, Data Structures & Algorithms in Python", "url": "https://nptel.ac.in/courses/106106145", "source": "NPTEL / IIT Madras"},
            {"title": "scikit-learn: Imputation of Missing Values", "url": "https://scikit-learn.org/stable/modules/impute.html", "source": "scikit-learn Docs"},
            {"title": "Scaler: Pandas Tutorial", "url": "https://www.scaler.com/topics/pandas-tutorial/", "source": "Scaler"},
            {"title": "Kaggle Dataset: Telco Customer Churn", "url": "https://www.kaggle.com/datasets/blastchar/telco-customer-churn", "source": "Kaggle"},
            {"title": "Google Colab (Free GPU Notebooks)", "url": "https://colab.research.google.com", "source": "Google"},
        ])
    },

    "mod-da-02": {
        "learning_outcomes": (
            "1. Train and compare ≥ 3 baseline ML models (Logistic Regression, Random Forest, XGBoost). "
            "2. Perform k-fold cross-validation and report mean ± std metrics. "
            "3. Plot ROC-AUC and Precision-Recall curves for each model. "
            "4. Apply Grid Search hyperparameter tuning and log results on Weights & Biases."
        ),
        "exercise_instructions": (
            "STEP 1 — Dataset: Use the UCI Heart Disease dataset via scikit-learn or Kaggle.\n\n"
            "STEP 2 — Baselines: Fit Logistic Regression, Random Forest, and XGBoost. "
            "Use `cross_val_score` with 5-fold CV. "
            "fast.ai ML course (Practical Deep Learning for Coders, Tabular section): "
            "https://course.fast.ai/\n\n"
            "STEP 3 — Metrics: Plot ROC and PR curves using scikit-learn's `RocCurveDisplay`. "
            "Docs: https://scikit-learn.org/stable/modules/model_evaluation.html\n\n"
            "STEP 4 — Hyperparameter Tuning: Use `GridSearchCV` or `Optuna`. "
            "Optuna quickstart: https://optuna.readthedocs.io/en/stable/tutorial/\n\n"
            "STEP 5 — Experiment Tracking: Set up Weights & Biases free account and log "
            "runs with `wandb.log({'accuracy': acc, 'roc_auc': auc})`. "
            "Quickstart: https://docs.wandb.ai/quickstart\n\n"
            "STEP 6 — NPTEL IIT Bombay \"Machine Learning\" (Prof. Sunita Sarawagi): "
            "https://nptel.ac.in/courses/106101210\n\n"
            "STEP 7 — Scaler ML roadmap: https://www.scaler.com/topics/machine-learning/"
        ),
        "evidence_requirements": (
            "Submit: (a) Colab/Jupyter notebook with 3-model comparison, "
            "(b) W&B experiment dashboard URL (make public), "
            "(c) ROC-AUC comparison chart as PNG, "
            "(d) Best model `classification_report` output, "
            "(e) 150-word justification of chosen best model."
        ),
        "resource_links": json.dumps([
            {"title": "fast.ai: Practical Deep Learning for Coders", "url": "https://course.fast.ai/", "source": "fast.ai"},
            {"title": "NPTEL IIT Bombay: Machine Learning (Prof. Sunita Sarawagi)", "url": "https://nptel.ac.in/courses/106101210", "source": "NPTEL / IIT Bombay"},
            {"title": "Kaggle Learn: Intro to Machine Learning (Free)", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "source": "Kaggle Learn"},
            {"title": "Weights & Biases: Experiment Tracking Quickstart", "url": "https://docs.wandb.ai/quickstart", "source": "Weights & Biases"},
            {"title": "scikit-learn: Model Evaluation Metrics", "url": "https://scikit-learn.org/stable/modules/model_evaluation.html", "source": "scikit-learn"},
            {"title": "Scaler: Machine Learning Roadmap", "url": "https://www.scaler.com/topics/machine-learning/", "source": "Scaler"},
            {"title": "Optuna Hyperparameter Optimization", "url": "https://optuna.readthedocs.io/en/stable/tutorial/", "source": "Optuna"},
        ])
    },

    "mod-da-03": {
        "learning_outcomes": (
            "1. Generate SHAP summary and waterfall plots for a trained model. "
            "2. Compute LIME local explanations for ≥ 3 individual predictions. "
            "3. Measure and mitigate at least one demographic fairness metric (e.g., equal opportunity). "
            "4. Document and prevent at least one form of data leakage in a pipeline."
        ),
        "exercise_instructions": (
            "STEP 1 — SHAP Explainability: Install SHAP (`pip install shap`). "
            "Train an XGBoost model on tabular data and generate: "
            "`shap.summary_plot()` and `shap.waterfall_plot()`. "
            "SHAP docs: https://shap.readthedocs.io/en/latest/\n\n"
            "STEP 2 — LIME: Install LIME (`pip install lime`). "
            "Explain 3 individual predictions from a classifier. "
            "LIME repo: https://github.com/marcotcr/lime\n\n"
            "STEP 3 — Fairness Audit: Use Fairlearn to compute demographic parity "
            "and equalized odds on a loan/hiring dataset. "
            "Fairlearn quickstart: https://fairlearn.org/v0.9/quickstart.html\n\n"
            "STEP 4 — Data Leakage: Demonstrate a leakage example (e.g., scaling before split) "
            "and correct it with a scikit-learn Pipeline.\n\n"
            "STEP 5 — Study: Google's Responsible AI Practices: "
            "https://ai.google/responsibility/responsible-ai-practices/\n\n"
            "STEP 6 — Kaggle Learn: Explainability micro-course (3 hrs): "
            "https://www.kaggle.com/learn/machine-learning-explainability\n\n"
            "STEP 7 — MIT OCW: Ethics of AI and Machine Learning: "
            "https://ocw.mit.edu/courses/res-10-002-ethics-of-ai-spring-2023/"
        ),
        "evidence_requirements": (
            "Submit: (a) Colab notebook with SHAP + LIME outputs on the same dataset, "
            "(b) Fairlearn MetricFrame output showing fairness metrics per group, "
            "(c) Before/after leakage correction showing different CV scores, "
            "(d) 200-word bias audit report identifying at least one real-world risk."
        ),
        "resource_links": json.dumps([
            {"title": "SHAP: Explainability for Machine Learning", "url": "https://shap.readthedocs.io/en/latest/", "source": "SHAP Docs"},
            {"title": "Kaggle Learn: Machine Learning Explainability (Free, 3 hrs)", "url": "https://www.kaggle.com/learn/machine-learning-explainability", "source": "Kaggle Learn"},
            {"title": "Fairlearn: AI Fairness Toolkit", "url": "https://fairlearn.org/v0.9/quickstart.html", "source": "Fairlearn"},
            {"title": "Google: Responsible AI Practices", "url": "https://ai.google/responsibility/responsible-ai-practices/", "source": "Google AI"},
            {"title": "MIT OCW: Ethics of AI and Machine Learning", "url": "https://ocw.mit.edu/courses/res-10-002-ethics-of-ai-spring-2023/", "source": "MIT OpenCourseWare"},
            {"title": "LIME: Local Interpretable Model-Agnostic Explanations", "url": "https://github.com/marcotcr/lime", "source": "GitHub"},
        ])
    },

    # ─────────────────────────────────────────────────────────────────
    # TRACK 3: Automation & AI Agents
    # ─────────────────────────────────────────────────────────────────
    "mod-ag-01": {
        "learning_outcomes": (
            "1. Define a JSON Schema tool specification for a function-calling LLM. "
            "2. Build a LangChain agent with ≥ 3 custom tools (web search, calculator, database). "
            "3. Implement retry and fallback logic for failed tool calls. "
            "4. Log all tool invocations with inputs and outputs for auditability."
        ),
        "exercise_instructions": (
            "STEP 1 — Concept: Read the OpenAI Function Calling guide: "
            "https://platform.openai.com/docs/guides/function-calling\n\n"
            "STEP 2 — LangChain Setup: Install LangChain and create a basic tool-using agent. "
            "LangChain Tool Quickstart: "
            "https://python.langchain.com/docs/how_to/custom_tools/\n\n"
            "STEP 3 — Build 3 Custom Tools: Create tools for: "
            "(a) Wikipedia search, (b) Python math evaluator, (c) simple CSV database query. "
            "Use `@tool` decorator from LangChain.\n\n"
            "STEP 4 — Error Handling: Wrap tool calls in try/except and implement "
            "exponential backoff for API rate limits.\n\n"
            "STEP 5 — Audit Logging: Use Python `logging` module to record every tool call "
            "with timestamp, input, and output.\n\n"
            "STEP 6 — Study: Hugging Face Agents Course (free): "
            "https://huggingface.co/learn/agents-course/\n\n"
            "STEP 7 — Microsoft AutoGen quickstart (multi-tool agents): "
            "https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html\n\n"
            "STEP 8 — LangGraph for stateful agents: "
            "https://langchain-ai.github.io/langgraph/tutorials/introduction/"
        ),
        "evidence_requirements": (
            "Submit: (a) GitHub repo with LangChain agent + 3 tools, "
            "(b) Recorded terminal session showing agent completing a multi-step task, "
            "(c) Agent log file (JSON) showing tool call sequence, "
            "(d) Diagram showing agent reasoning loop (draw.io or Excalidraw screenshot)."
        ),
        "resource_links": json.dumps([
            {"title": "LangChain: Custom Tools How-To", "url": "https://python.langchain.com/docs/how_to/custom_tools/", "source": "LangChain Docs"},
            {"title": "LangGraph: Stateful Agent Tutorials", "url": "https://langchain-ai.github.io/langgraph/tutorials/introduction/", "source": "LangGraph Docs"},
            {"title": "Hugging Face: Agents Course (Free)", "url": "https://huggingface.co/learn/agents-course/", "source": "Hugging Face"},
            {"title": "OpenAI: Function Calling Guide", "url": "https://platform.openai.com/docs/guides/function-calling", "source": "OpenAI Docs"},
            {"title": "Microsoft AutoGen: Multi-Agent Framework", "url": "https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html", "source": "Microsoft AutoGen"},
            {"title": "CrewAI: Role-Playing Multi-Agent Orchestration", "url": "https://docs.crewai.com/introduction", "source": "CrewAI Docs"},
        ])
    },

    "mod-ag-02": {
        "learning_outcomes": (
            "1. Design a coordinator-worker multi-agent architecture for a research task. "
            "2. Implement a shared memory/state board using Redis or SQLite. "
            "3. Resolve write conflicts between concurrent agents using locking or CRDTs. "
            "4. Deploy a 3-agent CrewAI pipeline and measure task completion time vs single-agent."
        ),
        "exercise_instructions": (
            "STEP 1 — Architecture Study: Read the CrewAI documentation on multi-agent crews: "
            "https://docs.crewai.com/introduction\n\n"
            "STEP 2 — Build a Research Crew: Create a 3-agent CrewAI setup with: "
            "(a) SearchAgent — finds information, "
            "(b) SynthesisAgent — summarizes findings, "
            "(c) FactCheckerAgent — verifies claims against sources.\n\n"
            "STEP 3 — Shared Memory: Add a shared SQLite-backed context store that all agents "
            "read/write to. Implement row-level locking.\n\n"
            "STEP 4 — Conflict Resolution: Intentionally trigger a write conflict and "
            "implement optimistic locking with retry.\n\n"
            "STEP 5 — Study: LangGraph multi-agent tutorial: "
            "https://langchain-ai.github.io/langgraph/tutorials/multi_agent/multi-agent-collaboration/\n\n"
            "STEP 6 — Microsoft AutoGen: Group Chat with multiple agents: "
            "https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/\n\n"
            "STEP 7 — Hugging Face Agents Course, Unit 3 (Multi-Agent Systems): "
            "https://huggingface.co/learn/agents-course/unit3/\n\n"
            "STEP 8 — NPTEL IIT Kharagpur: \"Multi-Agent Systems\" (Lecture 1-5): "
            "https://nptel.ac.in/courses/106105074"
        ),
        "evidence_requirements": (
            "Submit: (a) GitHub repo with CrewAI 3-agent pipeline, "
            "(b) Architecture diagram showing agent roles, communication channels, shared memory, "
            "(c) Benchmark comparison: single-agent vs multi-agent task completion time (table), "
            "(d) Conflict resolution test with logs showing retry behavior."
        ),
        "resource_links": json.dumps([
            {"title": "CrewAI: Multi-Agent Framework Documentation", "url": "https://docs.crewai.com/introduction", "source": "CrewAI Docs"},
            {"title": "LangGraph: Multi-Agent Collaboration Tutorial", "url": "https://langchain-ai.github.io/langgraph/tutorials/multi_agent/multi-agent-collaboration/", "source": "LangGraph Docs"},
            {"title": "Hugging Face Agents Course: Unit 3 — Multi-Agent Systems", "url": "https://huggingface.co/learn/agents-course/unit3/", "source": "Hugging Face"},
            {"title": "Microsoft AutoGen: Agentic Chat User Guide", "url": "https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/", "source": "Microsoft AutoGen"},
            {"title": "NPTEL IIT Kharagpur: Multi-Agent Systems", "url": "https://nptel.ac.in/courses/106105074", "source": "NPTEL / IIT Kharagpur"},
            {"title": "LangChain: Agent Types & Architectures", "url": "https://python.langchain.com/docs/concepts/agents/", "source": "LangChain Docs"},
        ])
    },

    # ─────────────────────────────────────────────────────────────────
    # TRACK 4: Engineering & Applied Innovation
    # ─────────────────────────────────────────────────────────────────
    "mod-eng-01": {
        "learning_outcomes": (
            "1. Load and parse sensor time-series data from CSV or InfluxDB format. "
            "2. Apply FFT to vibration signals to identify dominant frequencies. "
            "3. Train an isolation forest or LSTM autoencoder for anomaly detection. "
            "4. Produce a 72-hour rolling failure risk score with configurable threshold."
        ),
        "exercise_instructions": (
            "STEP 1 — Dataset: Download NASA Bearing Dataset from Kaggle: "
            "https://www.kaggle.com/datasets/vinayak123tyagi/bearing-dataset\n\n"
            "STEP 2 — Signal Processing: Use SciPy FFT to identify frequency components "
            "of vibration signals. Plot spectrograms. "
            "SciPy Signal Processing: https://docs.scipy.org/doc/scipy/reference/signal.html\n\n"
            "STEP 3 — Anomaly Detection: Train an Isolation Forest "
            "(`sklearn.ensemble.IsolationForest`) on baseline data. "
            "Flag anomalies exceeding 2σ from rolling mean.\n\n"
            "STEP 4 — LSTM Autoencoder: Build a simple LSTM autoencoder in Keras/TensorFlow "
            "and detect anomalies by reconstruction error. "
            "Reference: https://keras.io/examples/timeseries/timeseries_anomaly_detection/\n\n"
            "STEP 5 — Risk Scoring: Compute a 72-hour rolling average anomaly score and "
            "visualize with a Matplotlib dashboard.\n\n"
            "STEP 6 — NPTEL IIT Kharagpur: \"Digital Signal Processing\": "
            "https://nptel.ac.in/courses/117105084\n\n"
            "STEP 7 — Kaggle Learn: Time Series (free, 5 hrs): "
            "https://www.kaggle.com/learn/time-series\n\n"
            "STEP 8 — MIT OCW: Signal Processing (6.011): "
            "https://ocw.mit.edu/courses/6-011-signals-systems-and-inference-spring-2018/"
        ),
        "evidence_requirements": (
            "Submit: (a) Colab/Jupyter notebook with FFT plots and anomaly detection pipeline, "
            "(b) Anomaly detection confusion matrix (if labeled data available), "
            "(c) Rolling risk score visualization as PNG, "
            "(d) README explaining the physical interpretation of identified fault frequencies."
        ),
        "resource_links": json.dumps([
            {"title": "NPTEL IIT Kharagpur: Digital Signal Processing", "url": "https://nptel.ac.in/courses/117105084", "source": "NPTEL / IIT Kharagpur"},
            {"title": "Kaggle Learn: Time Series (Free, 5 hrs)", "url": "https://www.kaggle.com/learn/time-series", "source": "Kaggle Learn"},
            {"title": "MIT OCW: Signals, Systems and Inference (6.011)", "url": "https://ocw.mit.edu/courses/6-011-signals-systems-and-inference-spring-2018/", "source": "MIT OpenCourseWare"},
            {"title": "Keras: Time Series Anomaly Detection with LSTM Autoencoder", "url": "https://keras.io/examples/timeseries/timeseries_anomaly_detection/", "source": "Keras Docs"},
            {"title": "SciPy Signal Processing Reference", "url": "https://docs.scipy.org/doc/scipy/reference/signal.html", "source": "SciPy Docs"},
            {"title": "NASA Bearing Dataset (Kaggle)", "url": "https://www.kaggle.com/datasets/vinayak123tyagi/bearing-dataset", "source": "Kaggle"},
        ])
    },

    # ─────────────────────────────────────────────────────────────────
    # TRACK 5: AI for Entrepreneurship & Business
    # ─────────────────────────────────────────────────────────────────
    "mod-biz-01": {
        "learning_outcomes": (
            "1. Conduct ≥ 10 structured customer discovery interviews with real users. "
            "2. Compute TAM/SAM/SOM market sizing using ≥ 2 validated data sources. "
            "3. Build a one-page Business Model Canvas with AI-assisted competitive analysis. "
            "4. Present a validated unit economics model (CAC, LTV, payback period)."
        ),
        "exercise_instructions": (
            "STEP 1 — Customer Discovery: Use Perplexity AI or Gemini to synthesize "
            "market research on your chosen problem. Then conduct real interviews. "
            "Reference the Mom Test framework: https://www.momtestbook.com/\n\n"
            "STEP 2 — Market Sizing: Use Google Sheets + AI assistance to build "
            "top-down and bottom-up TAM/SAM/SOM models. "
            "Data sources: Statista, government census data, industry reports.\n\n"
            "STEP 3 — Business Model Canvas: Use Canva or Miro to create a BMC. "
            "Use Notion AI to draft value proposition statements. "
            "Canva BMC template: https://www.canva.com/templates/EAFbDVHjQP8-business-model-canvas/\n\n"
            "STEP 4 — Financial Modeling: Build a 12-month P&L projection in Google Sheets "
            "using AI-assisted formula generation. Include sensitivity analysis.\n\n"
            "STEP 5 — Study: Google for Startups — Startup School (free): "
            "https://startup.google.com/school/\n\n"
            "STEP 6 — Coursera: AI for Business Strategy (Duke, free audit): "
            "https://www.coursera.org/learn/ai-for-business-duke\n\n"
            "STEP 7 — NPTEL IIT Kharagpur: \"Entrepreneurship\" (free): "
            "https://nptel.ac.in/courses/110105075\n\n"
            "STEP 8 — YC Startup School: Business Models lecture: "
            "https://www.startupschool.org/"
        ),
        "evidence_requirements": (
            "Submit: (a) Interview synthesis document (10+ responses, anonymized), "
            "(b) TAM/SAM/SOM Excel/Sheets model with cited data sources, "
            "(c) Completed Business Model Canvas image, "
            "(d) 12-month unit economics model (CAC, LTV, payback period), "
            "(e) 3-min pitch deck (PDF, ≤ 10 slides) created with Pitch.com or Canva."
        ),
        "resource_links": json.dumps([
            {"title": "Google for Startups: Startup School (Free)", "url": "https://startup.google.com/school/", "source": "Google for Startups"},
            {"title": "Coursera: AI for Business Strategy (Duke — Free Audit)", "url": "https://www.coursera.org/learn/ai-for-business-duke", "source": "Coursera / Duke"},
            {"title": "NPTEL IIT Kharagpur: Entrepreneurship", "url": "https://nptel.ac.in/courses/110105075", "source": "NPTEL / IIT Kharagpur"},
            {"title": "YC Startup School (Free Curriculum)", "url": "https://www.startupschool.org/", "source": "Y Combinator"},
            {"title": "Canva: Business Model Canvas Template", "url": "https://www.canva.com/templates/EAFbDVHjQP8-business-model-canvas/", "source": "Canva"},
            {"title": "Notion AI: AI-Assisted Documentation", "url": "https://www.notion.so/product/ai", "source": "Notion"},
        ])
    },

    # ─────────────────────────────────────────────────────────────────
    # TRACK 6: AI for Creative Design & Digital Media
    # ─────────────────────────────────────────────────────────────────
    "mod-med-01": {
        "learning_outcomes": (
            "1. Create a scalable design system with ≥ 5 atomic components in Figma. "
            "2. Generate ≥ 10 on-brand visual assets using Midjourney or Recraft. "
            "3. Produce a 60-second AI-generated video storyboard using Runway Gen-2. "
            "4. Apply accessibility contrast ratio standards (WCAG 2.1 AA) to the design system."
        ),
        "exercise_instructions": (
            "STEP 1 — Design System Foundations: Study Google Material Design 3: "
            "https://m3.material.io/\n\n"
            "STEP 2 — Figma Setup: Create a free Figma Education account. "
            "Build a component library with Button, Input, Card, Badge, and Typography tokens. "
            "Figma Academy (free): https://www.figma.com/resources/learn-design/\n\n"
            "STEP 3 — AI Asset Generation: Use Recraft (free tier) to generate "
            "logo variants and illustration assets matching your brand palette. "
            "Recraft: https://www.recraft.ai\n\n"
            "STEP 4 — Generative Storyboarding: Use Canva Magic Media or Runway Gen-2 "
            "to create a 6-frame video storyboard for a campus awareness campaign. "
            "Runway Docs: https://docs.runwayml.com/\n\n"
            "STEP 5 — Accessibility Audit: Use the Figma A11y plugin or "
            "WebAIM Contrast Checker (https://webaim.org/resources/contrastchecker/) "
            "to verify all text passes WCAG 2.1 AA (4.5:1 ratio).\n\n"
            "STEP 6 — Study: Google UX Design Certificate (Coursera, free audit): "
            "https://www.coursera.org/professional-certificates/google-ux-design\n\n"
            "STEP 7 — Canva Design School (free): "
            "https://www.canva.com/learn/design/\n\n"
            "STEP 8 — Adobe AI features overview: "
            "https://www.adobe.com/sensei/generative-ai/firefly.html"
        ),
        "evidence_requirements": (
            "Submit: (a) Figma design system link (share with 'anyone with link can view'), "
            "(b) AI-generated asset collection (min 10 images in organized Figma frame), "
            "(c) 6-frame video storyboard (Canva or Figma export PDF), "
            "(d) WCAG accessibility audit report screenshot showing Pass/Fail per component, "
            "(e) Brand guidelines 1-pager (typography scale, color palette, spacing system)."
        ),
        "resource_links": json.dumps([
            {"title": "Figma: Learn Design (Free Academy)", "url": "https://www.figma.com/resources/learn-design/", "source": "Figma"},
            {"title": "Google UX Design Certificate (Coursera — Free Audit)", "url": "https://www.coursera.org/professional-certificates/google-ux-design", "source": "Coursera / Google"},
            {"title": "Canva Design School (Free Tutorials)", "url": "https://www.canva.com/learn/design/", "source": "Canva"},
            {"title": "Google Material Design 3 Guidelines", "url": "https://m3.material.io/", "source": "Google"},
            {"title": "Adobe Firefly: Generative AI for Creatives", "url": "https://www.adobe.com/sensei/generative-ai/firefly.html", "source": "Adobe"},
            {"title": "WebAIM: WCAG Contrast Checker", "url": "https://webaim.org/resources/contrastchecker/", "source": "WebAIM"},
            {"title": "Runway Gen-2: AI Video Generation", "url": "https://docs.runwayml.com/", "source": "Runway ML"},
        ])
    },
}

# ─────────────────────────────────────────────────────────────────────
# Project Kit → Track + Tool mapping (for display in Project Bank)
# ─────────────────────────────────────────────────────────────────────
PROJECT_TRACK_MODULE_MAP = {
    # project_kit_id: { track_name, track_code, module_codes, primary_tools }
    "kit-01": {
        "track_name": "AI-assisted Software Development",
        "modules": "SWE-101, SWE-102, SWE-103",
        "primary_tools": "GitHub Copilot, FastAPI, Ollama"
    },
    "kit-02": {
        "track_name": "Data Analytics & Machine Learning",
        "modules": "DAML-101, DAML-102",
        "primary_tools": "Google Colab, Pandas, Scikit-learn"
    },
    "kit-03": {
        "track_name": "Automation & AI Agents",
        "modules": "AGN-101, AGN-102",
        "primary_tools": "LangChain, Streamlit, ChromaDB"
    },
    "kit-04": {
        "track_name": "Engineering & Applied Innovation",
        "modules": "ENG-101",
        "primary_tools": "Python, SciPy, Matplotlib"
    },
    "kit-05": {
        "track_name": "AI for Entrepreneurship & Business",
        "modules": "BIZ-101",
        "primary_tools": "Canva, Notion AI, Google Sheets"
    },
    "kit-06": {
        "track_name": "AI for Creative Design & Digital Media",
        "modules": "MED-101",
        "primary_tools": "Figma, OpenAI Whisper, HTML/CSS"
    },
    "kit-07": {
        "track_name": "AI-assisted Software Development",
        "modules": "SWE-102, SWE-103",
        "primary_tools": "Python, GitPython, Semgrep"
    },
    "kit-08": {
        "track_name": "Data Analytics & Machine Learning",
        "modules": "DAML-101, DAML-102, DAML-103",
        "primary_tools": "OpenAI Whisper, Hugging Face, Tesseract"
    },
    "kit-09": {
        "track_name": "Automation & AI Agents",
        "modules": "AGN-101, AGN-102",
        "primary_tools": "CrewAI, Semantic Scholar API, FastAPI"
    },
    "kit-10": {
        "track_name": "Engineering & Applied Innovation",
        "modules": "ENG-101",
        "primary_tools": "C++, TensorFlow Lite, OpenMV"
    },
}


def run():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("=" * 60)
    print("Enriching modules with real learning resources...")
    print("=" * 60)

    for mod_id, data in MODULE_DATA.items():
        resource_links = data.get("resource_links", "[]")

        # Store resource_links inside exercise_instructions as a JSON footer marker
        # (since schema has no separate resource_links column, we embed it)
        # We'll use a special delimiter that the JS can parse
        enriched_exercise = data["exercise_instructions"]

        cur.execute("""
            UPDATE modules SET
                learning_outcomes = ?,
                exercise_instructions = ?,
                evidence_requirements = ?
            WHERE id = ?
        """, (
            data["learning_outcomes"],
            enriched_exercise,
            data["evidence_requirements"],
            mod_id
        ))

        # Store resource_links in documentation_url column... but that's on tool_catalog
        # Instead we'll add a column if not exists
        rows = cur.execute(f"SELECT changes()").fetchone()[0]
        print(f"  ✓ Updated module {mod_id} ({rows} row changed)")

    # Add resource_links column to modules if not already present
    try:
        cur.execute("ALTER TABLE modules ADD COLUMN resource_links TEXT DEFAULT '[]'")
        print("  ✓ Added resource_links column to modules table")
    except Exception as e:
        print(f"  ℹ resource_links column already exists: {e}")

    # Now update resource_links for each module
    for mod_id, data in MODULE_DATA.items():
        resource_links = data.get("resource_links", "[]")
        cur.execute("UPDATE modules SET resource_links = ? WHERE id = ?",
                    (resource_links, mod_id))
        print(f"  ✓ Set resource_links for {mod_id}")

    # Add track_modules column to project_kits if not already present
    try:
        cur.execute("ALTER TABLE project_kits ADD COLUMN track_modules TEXT DEFAULT ''")
        cur.execute("ALTER TABLE project_kits ADD COLUMN track_tools TEXT DEFAULT ''")
        print("  ✓ Added track_modules + track_tools columns to project_kits")
    except Exception as e:
        print(f"  ℹ project_kit columns may already exist: {e}")

    # Update project kits with track-module-tool mappings
    print("\nEnriching project kits with track + module + tool mappings...")
    for kit_id, mapping in PROJECT_TRACK_MODULE_MAP.items():
        cur.execute("""
            UPDATE project_kits SET
                track_modules = ?,
                track_tools = ?
            WHERE id = ?
        """, (mapping["modules"], mapping["primary_tools"], kit_id))
        rows = cur.execute("SELECT changes()").fetchone()[0]
        print(f"  ✓ Updated kit {kit_id} → {mapping['track_name']} [{mapping['modules']}] ({rows} row)")

    conn.commit()
    conn.close()
    print("\n✅ All module enrichments and project kit mappings applied successfully!")
    print(f"   {len(MODULE_DATA)} modules enriched with real learning resources")
    print(f"   {len(PROJECT_TRACK_MODULE_MAP)} project kits mapped to tracks + modules")


if __name__ == "__main__":
    run()
