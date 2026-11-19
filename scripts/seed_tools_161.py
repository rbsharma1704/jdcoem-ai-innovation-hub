"""
Script to expand the AI Innovation Hub Tool Catalog to 161 comprehensive AI tools.
Spans all 6 Learning Tracks plus Cross-Cutting Foundation & Academic Research.
"""
import sqlite3
import json

DB_PATH = "ai_hub.db"

# Import existing 87 tools hierarchy
from scripts.enrich_tools_hierarchy import TOOL_HIERARCHY, TRACK_METADATA

# Additional 74 tools to reach 161 total tools
ADDITIONAL_TOOLS = [
    # ── Track 1: AI-assisted Software Development ──
    (
        "tool-88", "Windsurf IDE (Codeium)", "Code",
        "Agentic AI-native IDE with Cascade multi-file reasoning, terminal awareness, and proactive code editing.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Perform an autonomous multi-file refactoring task across a full-stack repository using Cascade.",
        "https://codeium.com/windsurf",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Apply AI code completion, refactoring suggestions, and unit test generation to reduce technical debt.",
        [
            {"title": "Windsurf IDE Quickstart Guide", "url": "https://docs.codeium.com/windsurf", "source": "Codeium"},
            {"title": "Cascade Agentic Workflows in Windsurf", "url": "https://codeium.com/blog", "source": "Codeium Blog"}
        ]
    ),
    (
        "tool-89", "Codeium", "Code",
        "Ultra-fast free AI code completion extension supporting over 70+ programming languages and 40+ IDEs.",
        "Free for Individuals", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Install Codeium in VS Code or JetBrains and benchmark completion latency on a legacy C++ or Python repo.",
        "https://codeium.com",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Apply AI code completion, refactoring suggestions, and unit test generation to reduce technical debt.",
        [
            {"title": "Codeium User Documentation", "url": "https://docs.codeium.com", "source": "Codeium"},
            {"title": "Codeium vs Copilot Comparison", "url": "https://codeium.com", "source": "Codeium"}
        ]
    ),
    (
        "tool-90", "Sourcegraph Cody", "Code",
        "AI coding assistant that understands your entire codebase using Sourcegraph's code graph and search engine.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Use Cody to answer complex architectural queries spanning multiple microservice repositories.",
        "https://sourcegraph.com/cody",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Execute codebase-wide semantic navigation, multi-file refactoring, and terminal debugging.",
        [
            {"title": "Cody Documentation", "url": "https://sourcegraph.com/docs/cody", "source": "Sourcegraph"},
            {"title": "Codebase Context Retrieval in Cody", "url": "https://sourcegraph.com/blog", "source": "Sourcegraph"}
        ]
    ),
    (
        "tool-91", "Supermaven", "Code",
        "Next-generation AI code completion tool featuring sub-100ms latency and 1-million-token context windows.",
        "Free/Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Benchmark long-context completion accuracy on a monolithic project repository.",
        "https://supermaven.com",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Apply AI code completion, refactoring suggestions, and unit test generation to reduce technical debt.",
        [
            {"title": "Supermaven Docs & Installation", "url": "https://supermaven.com/docs", "source": "Supermaven"}
        ]
    ),
    (
        "tool-92", "CodiumAI (Qodo)", "Code",
        "AI code integrity tool that generates comprehensive unit tests, boundary condition assertions, and PR analysis.",
        "Free for Developers", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a complete test suite for an edge-case heavy algorithmic function and review test coverage.",
        "https://www.qodo.ai",
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-02: Construct property-based tests, boundary condition assertions, and PR review summaries.",
        [
            {"title": "Qodo (CodiumAI) User Guide", "url": "https://docs.qodo.ai", "source": "Qodo"},
            {"title": "Automated Test Generation Best Practices", "url": "https://www.qodo.ai/blog/", "source": "Qodo Blog"}
        ]
    ),
    (
        "tool-93", "Mutable.ai", "Code",
        "Automated AI codebase documentation system that generates Wikipedia-style technical wikis from repos.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Connect an open-source GitHub repo and generate a fully hyperlinked architectural documentation site.",
        "https://mutable.ai",
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-02: Synthesize automated living software architecture documentation and test suites.",
        [
            {"title": "Mutable.ai Auto-Wiki Documentation", "url": "https://wiki.mutable.ai", "source": "Mutable.ai"}
        ]
    ),
    (
        "tool-94", "GitHub Copilot Workspace", "Code",
        "Copilot-native environment taking developers from a GitHub Issue to specification, plan, and pull request.",
        "Academic License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Take a feature issue on GitHub and use Copilot Workspace to draft, iterate, and submit a functional PR.",
        "https://githubnext.com/projects/copilot-workspace/",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Execute specification-to-pull-request agentic development workflows.",
        [
            {"title": "Copilot Workspace Technical Overview", "url": "https://githubnext.com/projects/copilot-workspace/", "source": "GitHub Next"}
        ]
    ),
    (
        "tool-95", "OpenHands (All-Hands AI)", "Code",
        "Open-source software development agent capable of writing code, running commands, and browsing the web autonomously.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Run OpenHands locally via Docker to solve an open GitHub issue in a sandboxed Python environment.",
        "https://github.com/All-Hands-AI/OpenHands",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-02: Orchestrate open-source autonomous software engineering agents across command line and editor.",
        [
            {"title": "OpenHands Documentation", "url": "https://docs.all-hands.dev", "source": "All-Hands AI"}
        ]
    ),
    (
        "tool-96", "Devin (Cognition AI)", "Code",
        "First autonomous AI software engineer capable of building and deploying complex applications end-to-end.",
        "Commercial Preview", "Data Minimization Required", "Data Minimization Required",
        "Observe Devin autonomously clone a repo, configure a broken poetry environment, and fix failing tests.",
        "https://cognition.ai",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-02: Direct autonomous software agents to resolve GitHub issues, debug dependencies, and deploy.",
        [
            {"title": "Devin Announcement & Architecture", "url": "https://cognition.ai/blog/introducing-devin", "source": "Cognition AI"}
        ]
    ),
    (
        "tool-97", "LocalAI", "Code",
        "Free, open-source drop-in replacement REST API for OpenAI that runs models locally on consumer CPU/GPU hardware.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Deploy LocalAI locally with Docker and serve audio transcription, embeddings, and chat completions.",
        "https://localai.io",
        "trk-01", "Local LLM Serving & Execution",
        "CO-SWE-04: Provision drop-in OpenAI-compatible REST API endpoints on local hardware without cloud costs.",
        [
            {"title": "LocalAI Getting Started", "url": "https://localai.io/basics/getting_started/", "source": "LocalAI Docs"}
        ]
    ),
    (
        "tool-98", "Text Generation Inference (TGI)", "Code",
        "Purpose-built solution by Hugging Face for deploying and serving Large Language Models in production at scale.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Deploy a Llama 3 8B model with Hugging Face TGI utilizing continuous batching and FlashAttention-2.",
        "https://github.com/huggingface/text-generation-inference",
        "trk-01", "Local LLM Serving & Execution",
        "CO-SWE-04: Deploy high-performance Hugging Face model inference containers with FlashAttention.",
        [
            {"title": "TGI Documentation", "url": "https://huggingface.co/docs/text-generation-inference", "source": "Hugging Face"}
        ]
    ),
    (
        "tool-99", "Snyk AI (DeepCode)", "Code",
        "Developer security platform powered by AI to find and automatically fix vulnerabilities in code and open-source packages.",
        "Free for Individuals", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Scan an API repository for CVE dependencies and use Snyk AI to automatically create one-click fix PRs.",
        "https://snyk.io",
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-03: Implement automated AST-based vulnerability scanning and CI security policies.",
        [
            {"title": "Snyk Code Security Guide", "url": "https://docs.snyk.io/scan-using-snyk/snyk-code", "source": "Snyk Docs"}
        ]
    ),
    (
        "tool-100", "SonarQube AI", "Code",
        "Continuous code quality and security platform with AI-assisted code fix recommendations and clean code metrics.",
        "Free Community Edition", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Configure SonarQube in a GitHub Actions pipeline and enforce clean code quality gates.",
        "https://www.sonarsource.com",
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-03: Mitigate code smells, bugs, and maintainability issues across enterprise repositories.",
        [
            {"title": "SonarQube Documentation", "url": "https://docs.sonarsource.com/sonarqube/", "source": "SonarSource"}
        ]
    ),
    (
        "tool-101", "GitLab Duo", "Code",
        "Suite of AI capabilities integrated into GitLab for code explanation, test generation, and CI/CD debugging.",
        "Academic License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Use GitLab Duo to diagnose a failed CI/CD pipeline job and apply recommended fix script.",
        "https://about.gitlab.com/gitlab-duo/",
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-03: Integrate AI-driven CI/CD root cause analysis and security vulnerability resolution.",
        [
            {"title": "GitLab Duo Documentation", "url": "https://docs.gitlab.com/ee/user/gitlab_duo/", "source": "GitLab"}
        ]
    ),
    (
        "tool-102", "Blackbox AI", "Code",
        "AI coding assistant specializing in natural language code search across millions of open repositories and videos.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Search for complex architectural code snippets (e.g. distributed locking in Redis) with Blackbox.",
        "https://www.blackbox.ai",
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Rapidly search, extract, and adapt code snippets from global developer repositories.",
        [
            {"title": "Blackbox AI User Guide", "url": "https://www.blackbox.ai", "source": "Blackbox"}
        ]
    ),

    # ── Track 2: Data Analytics & Machine Learning ──
    (
        "tool-103", "JAX (Google)", "Data",
        "High-performance numerical computing library combining Autograd and XLA compilation for high-performance ML research.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Implement a vectorized neural network forward pass using jax.vmap and compile with jax.jit for GPU acceleration.",
        "https://github.com/google/jax",
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-02: Author custom neural network architectures using autograd and tensor computations.",
        [
            {"title": "JAX Quickstart Tutorial", "url": "https://jax.readthedocs.io/en/latest/notebooks/quickstart.html", "source": "Google JAX"},
            {"title": "DeepMind: Introduction to JAX and Haiku", "url": "https://deepmind.google/discover/blog/", "source": "DeepMind"}
        ]
    ),
    (
        "tool-104", "XGBoost", "Data",
        "Optimized distributed gradient boosting library designed to be highly efficient, flexible, and portable.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Train an XGBoost regressor with early stopping on structured tabular data and evaluate feature importances.",
        "https://xgboost.readthedocs.io",
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-01: Train scalable gradient boosted decision tree ensembles with regularization.",
        [
            {"title": "XGBoost Python Package Guide", "url": "https://xgboost.readthedocs.io/en/stable/python/index.html", "source": "XGBoost Docs"},
            {"title": "Kaggle Learn: XGBoost Tutorial", "url": "https://www.kaggle.com/learn/intermediate-machine-learning", "source": "Kaggle"}
        ]
    ),
    (
        "tool-105", "LightGBM (Microsoft)", "Data",
        "Fast, distributed, high-performance gradient boosting framework based on decision tree algorithms by Microsoft.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Train a LightGBM classifier on a dataset with over 100,000 rows and benchmark training speed vs standard GBDTs.",
        "https://lightgbm.readthedocs.io",
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-01: Optimize tree-based learning with leaf-wise split algorithms for high efficiency.",
        [
            {"title": "LightGBM Documentation", "url": "https://lightgbm.readthedocs.io/en/latest/Python-Intro.html", "source": "Microsoft LightGBM"}
        ]
    ),
    (
        "tool-106", "CatBoost (Yandex)", "Data",
        "Open-source gradient boosting on decision trees library with out-of-the-box support for categorical features.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Train a CatBoost model directly on unprocessed string categorical columns without manual one-hot encoding.",
        "https://catboost.ai",
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-01: Model complex categorical feature interactions with minimal target leakage.",
        [
            {"title": "CatBoost Python Quickstart", "url": "https://catboost.ai/en/docs/concepts/python-quickstart", "source": "CatBoost Docs"}
        ]
    ),
    (
        "tool-107", "SHAP", "Data",
        "Game-theoretic approach to explain the output of any machine learning model using Shapley values.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Generate SHAP summary and waterfall plots for an XGBoost model and interpret global vs local feature importance.",
        "https://shap.readthedocs.io",
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Calculate game-theoretic feature attributions to explain black-box model decisions.",
        [
            {"title": "SHAP Documentation & Examples", "url": "https://shap.readthedocs.io/en/latest/index.html", "source": "SHAP Docs"},
            {"title": "Kaggle Learn: Machine Learning Explainability", "url": "https://www.kaggle.com/learn/machine-learning-explainability", "source": "Kaggle Learn"}
        ]
    ),
    (
        "tool-108", "LIME", "Data",
        "Local Interpretable Model-agnostic Explanations that explains the predictions of any classifier in a faithful way.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Explain three individual misclassified predictions from a tabular classifier using LIME TabularExplainer.",
        "https://github.com/marcotcr/lime",
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Generate local linear surrogate explanations for individual model predictions.",
        [
            {"title": "LIME Tutorial on Tabular Data", "url": "https://marcotcr.github.io/lime/tutorials/Tutorial%20-%20continuous%20and%20categorical%20features.html", "source": "LIME GitHub"}
        ]
    ),
    (
        "tool-109", "Fairlearn (Microsoft)", "Data",
        "Open-source community project to help data scientists assess and improve the fairness of machine learning systems.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Compute demographic parity difference and equalized odds ratio on a credit underwriting dataset.",
        "https://fairlearn.org",
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Audit demographic disparity and implement equalized odds fairness mitigations.",
        [
            {"title": "Fairlearn Quickstart Guide", "url": "https://fairlearn.org/main/quickstart.html", "source": "Fairlearn Docs"}
        ]
    ),
    (
        "tool-110", "Great Expectations", "Data",
        "Shared, open standard for data quality testing, automated profiling, and living documentation.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Create an Expectation Suite asserting column types and non-null constraints, generating an HTML Data Doc report.",
        "https://greatexpectations.io",
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-01: Implement programmatic data validation assertions and automated documentation.",
        [
            {"title": "Great Expectations Getting Started", "url": "https://docs.greatexpectations.io/docs/", "source": "Great Expectations"}
        ]
    ),
    (
        "tool-111", "Apache Spark / PySpark", "Data",
        "Unified analytics engine for large-scale data processing with support for SQL, streaming, and machine learning.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Write a PySpark script executing distributed groupBy aggregations and window operations on a million-record dataset.",
        "https://spark.apache.org",
        "trk-02", "Cloud ML Environments & Notebooks",
        "CO-DAML-01: Process distributed big data transformations across partitioned cluster memory.",
        [
            {"title": "PySpark Getting Started Guide", "url": "https://spark.apache.org/docs/latest/api/python/getting_started/index.html", "source": "Apache Spark"}
        ]
    ),
    (
        "tool-112", "DuckDB", "Data",
        "In-process SQL OLAP database management system engineered for high-performance analytical queries.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Query multi-gigabyte Parquet files directly using DuckDB SQL without spinning up external database servers.",
        "https://duckdb.org",
        "trk-02", "Cloud ML Environments & Notebooks",
        "CO-DAML-01: Execute vectorized columnar SQL analytical queries directly in-process without server setup.",
        [
            {"title": "DuckDB Documentation & Python API", "url": "https://duckdb.org/docs/", "source": "DuckDB Docs"}
        ]
    ),
    (
        "tool-113", "Ray & Ray Train", "Data",
        "Open-source unified compute framework that makes it easy to scale AI and Python workloads from laptop to cluster.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Distribute a PyTorch model training loop across multiple worker processes using Ray Train.",
        "https://www.ray.io",
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Scale distributed AI training and hyperparameter tuning across GPU clusters.",
        [
            {"title": "Ray Overview and Tutorials", "url": "https://docs.ray.io/en/latest/", "source": "Anyscale Ray"}
        ]
    ),
    (
        "tool-114", "Evidently AI", "Data",
        "Open-source ML observability platform that evaluates, tests, and monitors data and ML models throughout lifecycle.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Generate a Data Drift Report comparing training vs production inference distributions with statistical tests.",
        "https://www.evidentlyai.com",
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Monitor production data drift, model degradation, and target distribution shifts.",
        [
            {"title": "Evidently AI Documentation", "url": "https://docs.evidentlyai.com", "source": "Evidently Docs"}
        ]
    ),
    (
        "tool-115", "Arize Phoenix", "Data",
        "AI observability platform built for LLM evaluation, troubleshooting hallucination, and visualizing RAG search spaces.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Instrument an agent pipeline with OpenInference and trace LLM latency and hallucination spans in Phoenix UI.",
        "https://phoenix.arize.com",
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Trace LLM execution spans and visualize RAG retrieval quality metrics.",
        [
            {"title": "Arize Phoenix Docs", "url": "https://docs.arize.com/phoenix", "source": "Arize AI"}
        ]
    ),
    (
        "tool-116", "Triton Inference Server", "Data",
        "Open-source inference serving software that optimizes AI model deployment across GPUs and CPUs.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Configure model repository and deploy PyTorch + ONNX models with dynamic request batching in Triton.",
        "https://developer.nvidia.com/triton-inference-server",
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Deploy multi-framework deep learning models with dynamic batching and GPU concurrency.",
        [
            {"title": "NVIDIA Triton Documentation", "url": "https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/", "source": "NVIDIA"}
        ]
    ),

    # ── Track 3: Automation & AI Agents ──
    (
        "tool-117", "Haystack (deepset)", "Agent",
        "End-to-end framework for building custom LLM and RAG pipelines using components, builders, and retrievers.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build a semantic document search pipeline combining an embedding retriever and generative LLM generator.",
        "https://haystack.deepset.ai",
        "trk-03", "Document Ingestion, Parsing & RAG Pipelines",
        "CO-AGN-03: Build composable neural search and question-answering pipelines with custom components.",
        [
            {"title": "Haystack 2.0 Quickstart", "url": "https://docs.haystack.deepset.ai/docs/intro", "source": "deepset Docs"}
        ]
    ),
    (
        "tool-118", "Milvus / Zilliz", "Agent",
        "Cloud-native, highly-scalable open-source vector database built for massive-scale similarity search and AI applications.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Set up a Milvus collection with IVF_FLAT indexing and perform vector similarity queries on 100,000 embeddings.",
        "https://milvus.io",
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Deploy cloud-native distributed vector databases for billion-scale similarity indexing.",
        [
            {"title": "Milvus Documentation", "url": "https://milvus.io/docs", "source": "Milvus Docs"}
        ]
    ),
    (
        "tool-119", "Marqo", "Agent",
        "End-to-end vector search engine with integrated inference for text, image, and multimodal document search.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Index both product descriptions and product photos into Marqo and execute cross-modal search queries.",
        "https://www.marqo.ai",
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Implement end-to-end multimodal tensor search across text, images, and video.",
        [
            {"title": "Marqo Getting Started", "url": "https://docs.marqo.ai/2.0.0/", "source": "Marqo Docs"}
        ]
    ),
    (
        "tool-120", "Vespa.ai", "Agent",
        "Complete open-source platform for big data vector search, lexical search, and real-time machine learned ranking.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Deploy a Vespa application package combining BM25 keyword matching with tensor rank profiles.",
        "https://vespa.ai",
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Scale real-time vector search combined with complex online ML inference computations.",
        [
            {"title": "Vespa Documentation", "url": "https://docs.vespa.ai", "source": "Vespa Docs"}
        ]
    ),
    (
        "tool-121", "Mem0", "Agent",
        "Universal memory layer for AI agents and applications that remembers user preferences and context across sessions.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Integrate Mem0 with a LangChain conversational agent to persist user profile details across chat sessions.",
        "https://mem0.ai",
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-01: Equip conversational agents with continuous long-term episodic user memory.",
        [
            {"title": "Mem0 Quickstart Guide", "url": "https://docs.mem0.ai", "source": "Mem0 Docs"}
        ]
    ),
    (
        "tool-122", "SuperAGI", "Agent",
        "Open-source infrastructure for building, managing, and running autonomous agent swarms with custom action loops.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Configure an autonomous research agent with web-search tools and step-budget execution limits.",
        "https://superagi.com",
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-02: Run autonomous agent swarms with action loop observability and tool marketplaces.",
        [
            {"title": "SuperAGI Documentation", "url": "https://superagi.com/docs/", "source": "SuperAGI"}
        ]
    ),
    (
        "tool-123", "MetaGPT", "Agent",
        "Multi-agent framework that assigns diverse roles to agents and automates the entire software development lifecycle.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Provide a one-sentence app requirement to MetaGPT and review generated PRD, design document, and Python code.",
        "https://github.com/geekan/MetaGPT",
        "trk-03", "Multi-Agent Collaboration & Role-Playing",
        "CO-AGN-02: Encode Standard Operating Procedures (SOPs) into multi-agent collaborative workflows.",
        [
            {"title": "MetaGPT Official Documentation", "url": "https://docs.deepwisdom.ai/main/en/", "source": "MetaGPT Docs"}
        ]
    ),
    (
        "tool-124", "ChatDev", "Agent",
        "Virtual software development company operated by multi-agent roles communicating via chat-based cooperative protocols.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Run ChatDev simulation to create a retro arcade game (Gomoku/Pong) completely autonomously.",
        "https://github.com/OpenBMB/ChatDev",
        "trk-03", "Multi-Agent Collaboration & Role-Playing",
        "CO-AGN-02: Orchestrate virtual software teams consisting of CEO, CTO, Programmer, and Reviewer.",
        [
            {"title": "ChatDev Documentation & Papers", "url": "https://github.com/OpenBMB/ChatDev", "source": "OpenBMB"}
        ]
    ),
    (
        "tool-125", "Smolagents (Hugging Face)", "Agent",
        "Lightweight library by Hugging Face where agents write code actions directly in Python syntax rather than JSON blobs.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build a CodeAgent using smolagents that performs multi-step calculation and data scraping in sandboxed Python.",
        "https://github.com/huggingface/smolagents",
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-01: Build lightweight code-first agents that formulate actions directly in Python code.",
        [
            {"title": "smolagents Documentation & Guided Tour", "url": "https://huggingface.co/docs/smolagents", "source": "Hugging Face"}
        ]
    ),
    (
        "tool-126", "Browser-Use", "Agent",
        "Open-source AI agent that navigates the web autonomously using visual vision models and DOM element inspection.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Instruct Browser-Use to autonomously navigate to a university admissions portal and extract tuition tables into CSV.",
        "https://github.com/browser-use/browser-use",
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-01: Direct autonomous visual browser agents to interact with web applications and extract live state.",
        [
            {"title": "Browser-Use Documentation", "url": "https://docs.browser-use.com", "source": "Browser-Use"}
        ]
    ),
    (
        "tool-127", "n8n AI", "Agent",
        "Fair-code workflow automation tool with built-in AI agent nodes, vector stores, and integrations with 400+ services.",
        "Free Self-Hosted", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Create an n8n workflow that triggers on incoming email, runs an AI summary agent, and logs action items in Notion.",
        "https://n8n.io",
        "trk-03", "Visual No-Code / Low-Code Agent Builders",
        "CO-AGN-04: Integrate self-hosted workflow automations with AI agent chains and custom webhooks.",
        [
            {"title": "n8n AI Agent Workflow Guide", "url": "https://docs.n8n.io/advanced-ai/", "source": "n8n Docs"}
        ]
    ),
    (
        "tool-128", "Zapier Central", "Agent",
        "Experimental AI workspace where users train autonomous bots to work across over 6,000 commercial web applications.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Configure an autonomous lead-qualification assistant that listens to spreadsheet rows and sends Slack alerts.",
        "https://zapier.com/central",
        "trk-03", "Visual No-Code / Low-Code Agent Builders",
        "CO-AGN-04: Build autonomous cross-application trigger-and-action agents across SaaS integrations.",
        [
            {"title": "Zapier Central Help Center", "url": "https://help.zapier.com/hc/en-us/articles/24647317769997-Get-started-with-Zapier-Central", "source": "Zapier"}
        ]
    ),

    # ── Track 4: Engineering & Applied Innovation ──
    (
        "tool-129", "PyBullet", "Engineering",
        "Fast and easy to use Python module for physics simulation for robotics, games, and machine learning.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Simulate a 4-DOF robotic arm trajectory and compute inverse kinematics using PyBullet.",
        "https://pybullet.org",
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-04: Simulate articulated rigid-body kinematics and contact mechanics for robotic control.",
        [
            {"title": "PyBullet Quickstart Guide", "url": "https://pybullet.org/wordpress/", "source": "PyBullet"}
        ]
    ),
    (
        "tool-130", "MuJoCo (Google DeepMind)", "Engineering",
        "Multi-Joint dynamics with Contact physics engine designed for robotics and biomechanics research.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Load a quadruped robot MJCF model in MuJoCo and simulate locomotion under external force perturbations.",
        "https://mujoco.org",
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-04: Execute multi-joint contact dynamics for reinforcement learning in robotics.",
        [
            {"title": "MuJoCo Documentation & Overview", "url": "https://mujoco.readthedocs.io/en/stable/overview.html", "source": "DeepMind MuJoCo"}
        ]
    ),
    (
        "tool-131", "NVIDIA Isaac Sim", "Engineering",
        "Robotics simulation and synthetic data generation application built on NVIDIA Omniverse.",
        "Academic License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Import a robot CAD assembly into Isaac Sim and simulate LiDAR telemetry in a digital twin warehouse.",
        "https://developer.nvidia.com/isaac-sim",
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-04: Generate photorealistic synthetic sensor datasets and simulate autonomous mobile robots.",
        [
            {"title": "NVIDIA Isaac Sim Documentation", "url": "https://docs.omniverse.nvidia.com/isaacsim/latest/index.html", "source": "NVIDIA"}
        ]
    ),
    (
        "tool-132", "OpenCV AI Kit (OAK-D)", "Engineering",
        "Embedded spatial AI and stereo depth camera platform capable of running neural networks on-device at 30+ FPS.",
        "Free Open Source Software", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Deploy a MobileNet SSD object detector on an OAK-D camera calculating real-time 3D spatial (X, Y, Z) coordinates.",
        "https://luxonis.com",
        "trk-04", "Embedded TinyML & Sensor Analytics",
        "CO-ENG-02: Deploy on-chip stereo depth perception and neural inference on embedded vision processors.",
        [
            {"title": "DepthAI Documentation & Tutorials", "url": "https://docs.luxonis.com", "source": "Luxonis DepthAI"}
        ]
    ),
    (
        "tool-133", "NVIDIA Modulus", "Engineering",
        "Open-source deep-learning framework for building physics-ML surrogate models for engineering simulations.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Train a Physics-Informed Neural Network (PINN) to solve 2D Navier-Stokes equations for airflow over an airfoil.",
        "https://developer.nvidia.com/modulus",
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-04: Build physics-informed neural operator models for heat transfer and computational fluid dynamics.",
        [
            {"title": "NVIDIA Modulus Documentation", "url": "https://docs.nvidia.com/deeplearning/modulus/", "source": "NVIDIA"}
        ]
    ),
    (
        "tool-134", "MATLAB AI & Deep Learning Toolbox", "Engineering",
        "Platform for designing, training, and simulating engineering deep learning models with automated C/C++ code generation.",
        "Academic Campus License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Train a vibration fault classifier in MATLAB and export optimized standalone C code for microcontrollers.",
        "https://www.mathworks.com/products/deep-learning.html",
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-01: Synthesize sensor fusion networks and automate Simulink AI controller generation.",
        [
            {"title": "Deep Learning Toolbox Overview", "url": "https://www.mathworks.com/help/deeplearning/", "source": "MathWorks"}
        ]
    ),
    (
        "tool-135", "ESMFold / Boltz-1", "Engineering",
        "Fast atomic-resolution protein structure prediction directly from sequence using protein language models.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Fold a 300-residue peptide sequence in under 10 seconds and visualize predicted aligned error (PAE) matrices.",
        "https://github.com/facebookresearch/esm",
        "trk-04", "Cheminformatics & Molecular Modeling",
        "CO-ENG-03: Rapidly predict biomolecular complex 3D structures at atomic resolution using language models.",
        [
            {"title": "ESM Metagenomic Atlas", "url": "https://esmatlas.com", "source": "Meta AI"}
        ]
    ),
    (
        "tool-136", "OpenVINO (Intel)", "Engineering",
        "Open-source toolkit for optimizing and deploying deep learning inference on Intel CPU, iGPU, and NPU architectures.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Convert a PyTorch computer vision model to OpenVINO IR format and measure latency speedup on consumer laptop CPU.",
        "https://docs.openvino.ai",
        "trk-04", "Edge Hardware Acceleration & Optimization",
        "CO-ENG-02: Accelerate neural network execution on Intel hardware with model optimizer conversion.",
        [
            {"title": "OpenVINO Getting Started Guide", "url": "https://docs.openvino.ai/2024/get-started.html", "source": "Intel OpenVINO"}
        ]
    ),

    # ── Track 5: AI for Entrepreneurship & Business ──
    (
        "tool-137", "Tome AI", "Business",
        "Generative storytelling presentation workspace that creates executive pitches and narrative prototypes.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Input a problem statement and synthesize a 6-page interactive narrative pitch deck with generated visuals.",
        "https://tome.app",
        "trk-05", "Pitch Decks & Automated Presentation Design",
        "CO-BIZ-02: Produce narrative business strategy outlines and interactive venture pitch decks.",
        [
            {"title": "Tome AI Product Overview", "url": "https://tome.app", "source": "Tome"}
        ]
    ),
    (
        "tool-138", "Fireflies.ai", "Business",
        "AI meeting recorder and transcription platform that automatically captures conversations and synchronizes action items.",
        "Free Tier Available", "Approved for Educational Use", "Data Minimization Required",
        "Record a mock customer interview session and review Fireflies automatic topic tracking and sentiment score.",
        "https://fireflies.ai",
        "trk-05", "Customer Discovery, Meetings & Analytics",
        "CO-BIZ-03: Capture customer discovery interviews and automatically sync sentiment to CRMs.",
        [
            {"title": "Fireflies.ai Help Center", "url": "https://guide.fireflies.ai", "source": "Fireflies"}
        ]
    ),
    (
        "tool-139", "Glean", "Business",
        "Enterprise AI search assistant that connects and indexes knowledge across all company SaaS applications and drives.",
        "Enterprise Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Simulate an enterprise knowledge search query across department handbooks, PRDs, and slide libraries.",
        "https://www.glean.com",
        "trk-05", "Product Requirements, Strategy & Knowledge Management",
        "CO-BIZ-01: Implement enterprise-wide semantic search and knowledge synthesis across company wikis.",
        [
            {"title": "Glean Work AI Platform Overview", "url": "https://www.glean.com/product", "source": "Glean"}
        ]
    ),
    (
        "tool-140", "Perplexity Enterprise", "Business",
        "Secure knowledge discovery platform with collaborative research spaces and strict enterprise data protection.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Set up a department research Space to collaboratively compile competitive market analyses with source citations.",
        "https://www.perplexity.ai/enterprise",
        "trk-05", "Product Requirements, Strategy & Knowledge Management",
        "CO-BIZ-01: Conduct market intelligence queries grounded in internal proprietary documentation.",
        [
            {"title": "Perplexity Enterprise Guide", "url": "https://www.perplexity.ai/enterprise", "source": "Perplexity"}
        ]
    ),
    (
        "tool-141", "Causal", "Business",
        "Modern financial modeling and forecasting tool where formulas are written like plain English with Monte Carlo simulations.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Build a 3-year startup financial model with interactive sliders for customer acquisition cost and churn.",
        "https://www.causal.app",
        "trk-05", "Customer Discovery, Meetings & Analytics",
        "CO-BIZ-02: Construct dynamic financial scenario models with Monte Carlo probability distributions.",
        [
            {"title": "Causal Modeling University", "url": "https://www.causal.app/docs", "source": "Causal"}
        ]
    ),
    (
        "tool-142", "HubSpot AI (Breeze)", "Business",
        "AI engine powering customer relationship management, sales prospecting, customer service, and marketing content.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Draft personalized cold customer outreach emails tailored to specific buyer personas in HubSpot.",
        "https://www.hubspot.com/products/artificial-intelligence",
        "trk-05", "Product Requirements, Strategy & Knowledge Management",
        "CO-BIZ-04: Automate customer relationship management workflows and personalized outreach copy.",
        [
            {"title": "HubSpot AI Assistant Guide", "url": "https://knowledge.hubspot.com/artificial-intelligence/", "source": "HubSpot"}
        ]
    ),
    (
        "tool-143", "Typeform AI (Formless)", "Business",
        "Conversational AI form platform that collects complex customer discovery feedback through open-ended dialogue.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Deploy a Formless conversational intake form that asks intelligent follow-up questions based on student answers.",
        "https://www.typeform.com",
        "trk-05", "Customer Discovery, Meetings & Analytics",
        "CO-BIZ-03: Collect structured customer feedback through dynamic conversational intake forms.",
        [
            {"title": "Formless by Typeform Documentation", "url": "https://formless.ai", "source": "Typeform"}
        ]
    ),
    (
        "tool-144", "AdCreative.ai", "Business",
        "AI platform that generates high-converting advertising creatives, banner assets, and marketing headlines.",
        "Free Trial", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate 10 multi-format digital campaign banners for a college hackathon with predicted conversion scores.",
        "https://www.adcreative.ai",
        "trk-05", "Pitch Decks & Automated Presentation Design",
        "CO-BIZ-02: Generate high-converting digital advertising collateral backed by performance scoring.",
        [
            {"title": "AdCreative.ai Platform Tour", "url": "https://www.adcreative.ai", "source": "AdCreative"}
        ]
    ),

    # ── Track 6: AI for Creative Design & Digital Media ──
    (
        "tool-145", "Magnific AI", "Creative",
        "Advanced generative upscaler and image enhancer that re-imagines details and textures at ultra-high resolutions.",
        "Commercial Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Upscale a low-resolution campus photograph to 4K resolution using controlled Hallucination slider parameters.",
        "https://magnific.ai",
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Perform generative upscaling and hallucinate fine photorealistic texture detail.",
        [
            {"title": "Magnific AI Tutorial & Settings Guide", "url": "https://magnific.ai", "source": "Magnific AI"}
        ]
    ),
    (
        "tool-146", "Topaz Video AI", "Creative",
        "Production-grade video enhancement software for AI upscaling, deinterlacing, motion smoothing, and stabilization.",
        "Academic Lab License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Enhance archival low-frame-rate student project video to crisp 60fps 1080p video.",
        "https://www.topazlabs.com/topaz-video-ai",
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Upscale, de-noise, and interpolate video frame rates up to 4K 60fps with AI.",
        [
            {"title": "Topaz Video AI User Guide", "url": "https://docs.topazlabs.com/video-ai/", "source": "Topaz Labs"}
        ]
    ),
    (
        "tool-147", "Meshy.ai", "Creative",
        "3D generative AI tool creating textured 3D game and animation assets from text descriptions and 2D concept photos.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a complete textured 3D low-poly drone model from a prompt and export in GLB/FBX format.",
        "https://www.meshy.ai",
        "trk-06", "UI/UX Prototyping & Scalable Vector Design",
        "CO-MED-01: Generate textured 3D mesh assets from text prompts and 2D concept images.",
        [
            {"title": "Meshy Documentation & Tutorials", "url": "https://docs.meshy.ai", "source": "Meshy Docs"}
        ]
    ),
    (
        "tool-148", "Tripo3D", "Creative",
        "Fast 3D model generation platform creating detailed geometry and PBR materials from single images in under a minute.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Convert a 2D student character sketch into an articulated 3D mesh model ready for 3D printing.",
        "https://www.tripo3d.ai",
        "trk-06", "UI/UX Prototyping & Scalable Vector Design",
        "CO-MED-01: Synthesize production-ready 3D geometry in seconds for game engines and AR applications.",
        [
            {"title": "Tripo3D User Guide", "url": "https://www.tripo3d.ai", "source": "Tripo3D"}
        ]
    ),
    (
        "tool-149", "Spline AI", "Creative",
        "Collaborative 3D design software featuring AI generation for 3D objects, animations, and interactive web materials.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Prompt and animate an interactive 3D robot model that tracks user mouse coordinates on a web page.",
        "https://spline.design/ai",
        "trk-06", "UI/UX Prototyping & Scalable Vector Design",
        "CO-MED-01: Generate interactive 3D web scenes and physics animations with natural language.",
        [
            {"title": "Spline AI Documentation", "url": "https://docs.spline.design/spline-ai", "source": "Spline Docs"}
        ]
    ),
    (
        "tool-150", "Descript", "Audio",
        "All-in-one audio and video editor where editing the text transcript automatically cuts and splices media files.",
        "Free Tier Available", "Approved for Educational Use", "Data Minimization Required",
        "Edit a 10-minute student podcast episode by removing all filler words ('um', 'uh') with one click.",
        "https://www.descript.com",
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Edit video and podcast media timelines directly by editing transcribed script text.",
        [
            {"title": "Descript Help Center & Tutorials", "url": "https://help.descript.com", "source": "Descript"}
        ]
    ),
    (
        "tool-151", "CapCut AI", "Creative",
        "Video editing suite offering auto-captions, AI background removal, text-to-speech, and generative scriptwriters.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Produce a 60-second vertical social media showcase video with auto-synced kinetic captions and voiceover.",
        "https://www.capcut.com",
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Automate video subtitle synchronization, visual transitions, and background removal.",
        [
            {"title": "CapCut Video Editing Tutorials", "url": "https://www.capcut.com/resource", "source": "CapCut"}
        ]
    ),
    (
        "tool-152", "Synthesia", "Creative",
        "AI video creation platform transforming scripts into professional presentations featuring realistic virtual avatars.",
        "Freemium", "Approved for Educational Use", "Data Minimization Required",
        "Create a safety briefing video featuring a digital avatar delivering instructions in English and Hindi.",
        "https://www.synthesia.io",
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Create corporate video training presentations with customized digital AI avatars.",
        [
            {"title": "Synthesia Academy", "url": "https://www.synthesia.io/academy", "source": "Synthesia"}
        ]
    ),
    (
        "tool-153", "ComfyUI", "Creative",
        "Modular node-based graphical interface for designing complex Stable Diffusion, SDXL, and FLUX workflows.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Construct a ComfyUI workflow combining ControlNet edge detection with FLUX image generation.",
        "https://github.com/comfyanonymous/ComfyUI",
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Construct modular node-based generation pipelines for Stable Diffusion and FLUX.",
        [
            {"title": "ComfyUI Guide & Examples", "url": "https://comfyanonymous.github.io/ComfyUI_examples/", "source": "ComfyUI"}
        ]
    ),
    (
        "tool-154", "Audiocraft / MusicGen (Meta AI)", "Audio",
        "Open-source deep learning framework by Meta for controllable music and audio generation from text descriptions.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Generate a 30-second 120-BPM ambient electronic music track locally using MusicGen-small in Python.",
        "https://github.com/facebookresearch/audiocraft",
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Generate controllable conditional music and audio samples using autoregressive models.",
        [
            {"title": "Audiocraft GitHub & Colab Demo", "url": "https://github.com/facebookresearch/audiocraft", "source": "Meta AI"}
        ]
    ),

    # ── Foundation Models, Reasoning & Academic Research ──
    (
        "tool-155", "Mistral Large & Le Chat", "Research",
        "Frontier reasoning model by Mistral AI offering 128k context, top-tier coding performance, and precise JSON output.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Benchmark Mistral Large on complex multilingual summarization across French, German, Hindi, and English.",
        "https://chat.mistral.ai",
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Execute advanced multilingual reasoning and multi-step JSON tool calling.",
        [
            {"title": "Mistral AI Documentation & API", "url": "https://docs.mistral.ai", "source": "Mistral AI"}
        ]
    ),
    (
        "tool-156", "Grok (xAI)", "Research",
        "Frontier intelligence engine with real-time access to global social and news streams for live analysis.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Analyze a breaking scientific announcement by comparing real-time reaction discourse with research preprints.",
        "https://x.ai",
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Synthesize real-time global information and news with internet grounding.",
        [
            {"title": "xAI Model Architecture Overview", "url": "https://x.ai/blog", "source": "xAI"}
        ]
    ),
    (
        "tool-157", "Cohere Command R+", "Research",
        "Enterprise-optimized scalable LLM engineered specifically for complex Retrieval-Augmented Generation workflows.",
        "Free Trial / Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Execute a RAG query over 50 documents using Command R+ and verify exact in-line citation attribution tokens.",
        "https://cohere.com/command",
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Deploy enterprise-grade conversational RAG with verifiable citation spans.",
        [
            {"title": "Cohere Documentation & RAG Guides", "url": "https://docs.cohere.com", "source": "Cohere"}
        ]
    ),
    (
        "tool-158", "Llama 3.3 (Meta AI)", "Research",
        "Frontier open-weights 70B parameter model matching leading proprietary models on industry benchmarks.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Run Llama 3.3 locally or via cloud API to generate synthetic training datasets with verified formatting.",
        "https://llama.meta.com",
        "trk-foundation", "Open-Weight Mathematical & Logical Reasoning",
        "CO-FND-02: Fine-tune and evaluate 70B open-weights foundation models on domain-specific corpora.",
        [
            {"title": "Meta Llama Documentation & Downloads", "url": "https://llama.meta.com/docs/", "source": "Meta AI"}
        ]
    ),
    (
        "tool-159", "Qwen 2.5 & Qwen-Max", "Research",
        "Open-weight frontier intelligence model series by Alibaba excelling in coding, mathematics, and multilingual tasks.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Evaluate Qwen 2.5 Coder on solving competitive programming problems (LeetCode hard level) with proofs.",
        "https://github.com/QwenLM/Qwen2.5",
        "trk-foundation", "Open-Weight Mathematical & Logical Reasoning",
        "CO-FND-02: Solve complex mathematics, competitive programming, and long-form reasoning problems.",
        [
            {"title": "Qwen 2.5 Technical Report & Hugging Face", "url": "https://huggingface.co/Qwen", "source": "Alibaba Cloud"}
        ]
    ),
    (
        "tool-160", "ResearchRabbit", "Research",
        "Visual research discovery engine ('Spotify for Papers') mapping interconnected citation and co-authorship networks.",
        "Free Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Create a literature Collection in ResearchRabbit and explore earlier vs later work in an interactive graph.",
        "https://www.researchrabbit.ai",
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Explore interconnected citation graphs and receive automated paper recommendation digests.",
        [
            {"title": "ResearchRabbit User Guide", "url": "https://www.researchrabbit.ai", "source": "ResearchRabbit"}
        ]
    ),
    (
        "tool-161", "OpenAlex", "Research",
        "Free and open catalog of the world's research system indexing 250M+ scholarly works with full citation graphs.",
        "Free Open Data", "Open Source - Permitted", "Approved for Educational Use",
        "Query the OpenAlex REST API in Python to find top-cited papers on TinyML published in the last 24 months.",
        "https://openalex.org",
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Programmatically query global bibliographic metadata across 250M+ scholarly works.",
        [
            {"title": "OpenAlex API Documentation", "url": "https://docs.openalex.org", "source": "OpenAlex"}
        ]
    ),
]


def run():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("=" * 70)
    print("Expanding Tool Catalog to 161 Comprehensive AI Tools...")
    print("=" * 70)

    # First, make sure existing 87 tools have all columns populated
    cur.execute("SELECT COUNT(*) FROM tool_catalog")
    initial_count = cur.fetchone()[0]
    print(f"Current tools in database: {initial_count}")

    # Upsert the 74 new tools
    added = 0
    for item in ADDITIONAL_TOOLS:
        tid, name, cat, desc, tier, lic, priv, prac, doc_url, trk_id, subtopic, cos, resources = item
        trk_name = TRACK_METADATA.get(trk_id, "General")
        res_json = json.dumps(resources)

        cur.execute("""
            INSERT INTO tool_catalog (
                id, name, category, description, access_tier, license_status,
                privacy_review_status, suggested_practice, documentation_url,
                track_id, track_name, subtopic, course_outcomes, learning_resources, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'published')
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                category = excluded.category,
                description = excluded.description,
                access_tier = excluded.access_tier,
                license_status = excluded.license_status,
                privacy_review_status = excluded.privacy_review_status,
                suggested_practice = excluded.suggested_practice,
                documentation_url = excluded.documentation_url,
                track_id = excluded.track_id,
                track_name = excluded.track_name,
                subtopic = excluded.subtopic,
                course_outcomes = excluded.course_outcomes,
                learning_resources = excluded.learning_resources,
                status = excluded.status
        """, (tid, name, cat, desc, tier, lic, priv, prac, doc_url, trk_id, trk_name, subtopic, cos, res_json))
        added += 1

    conn.commit()

    # Query total tools count and distribution
    cur.execute("SELECT COUNT(*) FROM tool_catalog")
    total_tools = cur.fetchone()[0]

    cur.execute("""
        SELECT track_name, COUNT(*), COUNT(DISTINCT subtopic)
        FROM tool_catalog
        GROUP BY track_name
        ORDER BY COUNT(*) DESC
    """)
    rows = cur.fetchall()

    conn.close()

    print(f"\n✅ Total tools in database is now: {total_tools} (added/upserted {added} tools)!")
    print("\nExhaustive Breakdown by Track & Subtopics:")
    for trk_name, tool_count, subtopic_count in rows:
        print(f"  • {trk_name or 'General':44s}: {tool_count:2d} tools across {subtopic_count} subtopics")


if __name__ == "__main__":
    run()
