"""
Enrichment script for the AI Tool Library.
Populates:
- track_id: "trk-01" to "trk-06" or "trk-foundation"
- track_name: e.g. "AI-assisted Software Development"
- subtopic: e.g. "AI Coding Assistants & Pair Programming"
- course_outcomes: Course Outcome mappings (e.g. CO-SWE-01)
- learning_resources: JSON array of curated learning links with title, url, source
"""
import sqlite3
import json

DB_PATH = "ai_hub.db"

TRACK_METADATA = {
    "trk-01": "AI-assisted Software Development",
    "trk-02": "Data Analytics & Machine Learning",
    "trk-03": "Automation & AI Agents",
    "trk-04": "Engineering & Applied Innovation",
    "trk-05": "AI for Entrepreneurship & Business",
    "trk-06": "AI for Creative Design & Digital Media",
    "trk-foundation": "Foundation Models & Academic Research"
}

# Mapping: tool_id -> (track_id, subtopic, course_outcomes, learning_resources)
TOOL_HIERARCHY = {
    # ── TRACK 1: AI-assisted Software Development ──
    "tool-01": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Apply AI code completion, refactoring suggestions, and unit test generation to reduce technical debt.",
        [
            {"title": "GitHub Copilot Quickstart (Official Docs)", "url": "https://docs.github.com/en/copilot", "source": "GitHub"},
            {"title": "Microsoft Learn: Intro to GitHub Copilot", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/", "source": "Microsoft Learn"},
            {"title": "Scaler: Clean Code & Refactoring with AI", "url": "https://www.scaler.com/topics/software-engineering/", "source": "Scaler"}
        ]
    ),
    "tool-02": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Execute codebase-wide semantic navigation, multi-file refactoring, and terminal debugging.",
        [
            {"title": "Cursor IDE Documentation", "url": "https://docs.cursor.com", "source": "Cursor"},
            {"title": "Deep Dive into Cursor Multi-File Edits", "url": "https://cursor.com/blog", "source": "Cursor Blog"}
        ]
    ),
    "tool-03": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-02: Orchestrate terminal agentic workflows for automated bug localization and git commits.",
        [
            {"title": "Anthropic Claude Code CLI Guide", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code", "source": "Anthropic"},
            {"title": "Agentic Coding Patterns with Claude", "url": "https://docs.anthropic.com", "source": "Anthropic Docs"}
        ]
    ),
    "tool-04": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-02: Drive test-driven development in local terminal with automated git commits.",
        [
            {"title": "Aider Tutorial & Installation Guide", "url": "https://aider.chat/docs/", "source": "Aider Docs"},
            {"title": "Git Best Practices with AI Pair Programming", "url": "https://aider.chat", "source": "Aider"}
        ]
    ),
    "tool-05": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-01: Implement private, airgapped code completion with strict intellectual property compliance.",
        [
            {"title": "Tabnine Enterprise & Local Model Docs", "url": "https://docs.tabnine.com", "source": "Tabnine"},
            {"title": "Data Privacy & IP Protection in AI Coding", "url": "https://www.tabnine.com", "source": "Tabnine"}
        ]
    ),
    "tool-06": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-03: Perform automated security audits and cloud architecture code generation.",
        [
            {"title": "AWS Q Developer User Guide", "url": "https://docs.aws.amazon.com/amazonq/", "source": "AWS Docs"},
            {"title": "Automated Code Modernization with Amazon Q", "url": "https://aws.amazon.com/q/developer/", "source": "AWS"}
        ]
    ),
    "tool-07": (
        "trk-01", "AI Coding Assistants & Pair Programming",
        "CO-SWE-02: Integrate custom local LLM backends into developer IDE environments.",
        [
            {"title": "Continue.dev Extension Guide", "url": "https://docs.continue.dev", "source": "Continue"},
            {"title": "Connecting Continue to Ollama Locally", "url": "https://docs.continue.dev/walkthroughs/tab-autocomplete", "source": "Continue"}
        ]
    ),
    "tool-08": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-05: Translate natural language component specifications into accessible React/Tailwind frontend code.",
        [
            {"title": "v0 by Vercel Documentation", "url": "https://v0.dev/faq", "source": "Vercel"},
            {"title": "Modern Component Design with shadcn/ui & v0", "url": "https://ui.shadcn.com", "source": "shadcn/ui"}
        ]
    ),
    "tool-09": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-05: Rapidly synthesize full-stack web applications with WebContainers and in-browser runtime.",
        [
            {"title": "Bolt.new Overview & Architecture", "url": "https://bolt.new", "source": "Bolt"},
            {"title": "StackBlitz WebContainers Guide", "url": "https://webcontainers.io", "source": "StackBlitz"}
        ]
    ),
    "tool-10": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-05: Direct end-to-end autonomous application scoping, dependency resolution, and cloud deployment.",
        [
            {"title": "Replit Agent Docs", "url": "https://docs.replit.com/replit-ai/agent", "source": "Replit"},
            {"title": "Autonomous App Prototyping on Replit", "url": "https://replit.com", "source": "Replit"}
        ]
    ),
    "tool-11": (
        "trk-01", "Local LLM Serving & Execution",
        "CO-SWE-04: Provision and serve quantized open-weights LLMs on local infrastructure with REST interfaces.",
        [
            {"title": "Ollama Official Documentation", "url": "https://github.com/ollama/ollama/blob/main/docs/api.md", "source": "Ollama GitHub"},
            {"title": "Running Llama 3 & DeepSeek Locally with Ollama", "url": "https://ollama.com/library", "source": "Ollama Library"}
        ]
    ),
    "tool-12": (
        "trk-01", "Local LLM Serving & Execution",
        "CO-SWE-04: Deploy high-concurrency LLM inference endpoints utilizing continuous batching and PagedAttention.",
        [
            {"title": "vLLM Documentation & Quickstart", "url": "https://docs.vllm.ai/en/latest/", "source": "vLLM Docs"},
            {"title": "High-Throughput Serving Benchmarks (vLLM)", "url": "https://blog.vllm.ai", "source": "vLLM Blog"}
        ]
    ),
    "tool-13": (
        "trk-01", "Local LLM Serving & Execution",
        "CO-SWE-04: Evaluate and benchmark quantized GGUF architectures locally under hardware constraints.",
        [
            {"title": "LM Studio Documentation", "url": "https://lmstudio.ai/docs", "source": "LM Studio"},
            {"title": "Local GGUF Quantization Overview", "url": "https://huggingface.co/docs/hub/gguf", "source": "Hugging Face"}
        ]
    ),
    "tool-14": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-03: Design resilient, asynchronous REST/SSE APIs for low-latency AI model inference.",
        [
            {"title": "FastAPI Official Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/", "source": "FastAPI Docs"},
            {"title": "FastAPI Async Endpoints & SSE Streaming", "url": "https://fastapi.tiangolo.com/advanced/custom-response/", "source": "FastAPI"}
        ]
    ),
    "tool-15": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-05: Construct interactive web interfaces and model parameter dashboards in pure Python.",
        [
            {"title": "Streamlit Documentation & Component Gallery", "url": "https://docs.streamlit.io", "source": "Streamlit"},
            {"title": "Building GenAI Apps with Streamlit", "url": "https://docs.streamlit.io/develop/tutorials/llms", "source": "Streamlit"}
        ]
    ),
    "tool-16": (
        "trk-01", "Generative UI, Prototyping & Web Frameworks",
        "CO-SWE-05: Package multimodal machine learning models into shareable web demonstrations.",
        [
            {"title": "Gradio Quickstart & Blocks Tutorial", "url": "https://www.gradio.app/guides/quickstart", "source": "Gradio Docs"},
            {"title": "Sharing Gradio Apps on Hugging Face Spaces", "url": "https://huggingface.co/docs/hub/spaces-overview", "source": "Hugging Face"}
        ]
    ),
    "tool-17": (
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-03: Implement automated AST-based vulnerability scanning and CI security policies.",
        [
            {"title": "Semgrep Getting Started Guide", "url": "https://semgrep.dev/docs/getting-started/", "source": "Semgrep Docs"},
            {"title": "OWASP Top 10 Rulepack for Semgrep", "url": "https://semgrep.dev/p/owasp-top-ten", "source": "Semgrep Registry"}
        ]
    ),
    "tool-18": (
        "trk-01", "Code Security, Static Analysis & Testing",
        "CO-SWE-03: Generate automated regression assertions and mock environments from OpenAPI schemas.",
        [
            {"title": "Postman Learning Center & Postbot Guide", "url": "https://learning.postman.com/docs/postman-flows/tutorials/postbot/", "source": "Postman"},
            {"title": "Automating API Tests with Postman CLI (Newman)", "url": "https://learning.postman.com/docs/collections/using-newman-cli/", "source": "Postman"}
        ]
    ),

    # ── TRACK 2: Data Analytics & Machine Learning ──
    "tool-19": (
        "trk-02", "Cloud ML Environments & Notebooks",
        "CO-DAML-01: Leverage cloud GPU/TPU accelerators for high-performance exploratory model training.",
        [
            {"title": "Google Colab Welcome & Tutorial", "url": "https://colab.research.google.com/notebooks/intro.ipynb", "source": "Google Colab"},
            {"title": "GPU Acceleration in Colab", "url": "https://colab.research.google.com/notebooks/gpu.ipynb", "source": "Google"}
        ]
    ),
    "tool-20": (
        "trk-02", "Cloud ML Environments & Notebooks",
        "CO-DAML-01: Conduct reproducible exploratory data analysis against benchmark public datasets.",
        [
            {"title": "Kaggle Learn Micro-Courses", "url": "https://www.kaggle.com/learn", "source": "Kaggle Learn"},
            {"title": "Kaggle Notebooks Documentation", "url": "https://www.kaggle.com/docs/notebooks", "source": "Kaggle"}
        ]
    ),
    "tool-21": (
        "trk-02", "Pretrained Models & Hugging Face Ecosystem",
        "CO-DAML-02: Fine-tune, evaluate, and deploy pre-trained transformer pipelines for NLP and vision.",
        [
            {"title": "Hugging Face NLP Course (Free)", "url": "https://huggingface.co/learn/nlp-course", "source": "Hugging Face"},
            {"title": "Transformers Quick Tour", "url": "https://huggingface.co/docs/transformers/quicktour", "source": "Hugging Face"}
        ]
    ),
    "tool-22": (
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Track experiment runs, compare validation metrics, and version model checkpoints.",
        [
            {"title": "Weights & Biases Quickstart Guide", "url": "https://docs.wandb.ai/quickstart", "source": "W&B Docs"},
            {"title": "Hyperparameter Sweeps with W&B", "url": "https://docs.wandb.ai/guides/sweeps", "source": "W&B"}
        ]
    ),
    "tool-23": (
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Package reproducible ML projects and manage deployment artifact staging.",
        [
            {"title": "MLflow Quickstart & Tracking Tutorial", "url": "https://mlflow.org/docs/latest/index.html", "source": "MLflow Docs"},
            {"title": "MLflow Model Registry Guide", "url": "https://mlflow.org/docs/latest/model-registry.html", "source": "MLflow"}
        ]
    ),
    "tool-24": (
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-02: Author custom neural network architectures using autograd and tensor computations.",
        [
            {"title": "Deep Learning with PyTorch: A 60 Minute Blitz", "url": "https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html", "source": "PyTorch Tutorials"},
            {"title": "NPTEL: Deep Learning (IIT Madras)", "url": "https://nptel.ac.in/courses/106106184", "source": "NPTEL"}
        ]
    ),
    "tool-25": (
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-02: Construct end-to-end deep learning pipelines for sequence and image modeling.",
        [
            {"title": "TensorFlow Core Tutorials", "url": "https://www.tensorflow.org/tutorials", "source": "TensorFlow"},
            {"title": "Keras: 30 Seconds to Keras", "url": "https://keras.io/getting_started/", "source": "Keras"}
        ]
    ),
    "tool-26": (
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-01: Build composite scikit-learn Pipelines combining preprocessing, imputation, and classification.",
        [
            {"title": "scikit-learn User Guide & Tutorials", "url": "https://scikit-learn.org/stable/user_guide.html", "source": "scikit-learn"},
            {"title": "Scaler: Machine Learning with Scikit-Learn", "url": "https://www.scaler.com/topics/scikit-learn/", "source": "Scaler"}
        ]
    ),
    "tool-27": (
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-02: Execute Bayesian hyperparameter optimization sweeps with automated pruning.",
        [
            {"title": "Optuna 10-Minute Tutorial", "url": "https://optuna.readthedocs.io/en/stable/tutorial/index.html", "source": "Optuna Docs"},
            {"title": "Pruning Unpromising Trials in Optuna", "url": "https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/003_efficient_optimization_algorithms.html", "source": "Optuna"}
        ]
    ),
    "tool-28": (
        "trk-02", "MLOps, Tracking & Lifecycle Management",
        "CO-DAML-03: Maintain Git-native data provenance, dataset versioning, and pipeline caching.",
        [
            {"title": "DVC Get Started Guide", "url": "https://dvc.org/doc/start", "source": "DVC Docs"},
            {"title": "Data and Model Versioning with DVC and Git", "url": "https://dvc.org/doc/use-cases/versioning-data-and-models", "source": "DVC"}
        ]
    ),
    "tool-29": (
        "trk-02", "Deep Learning & Classical Modeling Frameworks",
        "CO-DAML-01: Execute ultra-fast lazy evaluation queries on multi-million row datasets.",
        [
            {"title": "Polars User Guide", "url": "https://docs.pola.rs/user-guide/", "source": "Polars Docs"},
            {"title": "Polars vs Pandas Performance Guide", "url": "https://docs.pola.rs/user-guide/getting-started/", "source": "Polars"}
        ]
    ),
    "tool-30": (
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Measure LLM hallucination rates and verify RAG answer relevancy in CI.",
        [
            {"title": "DeepEval GitHub & Documentation", "url": "https://docs.confident-ai.com", "source": "DeepEval"},
            {"title": "LLM Evaluation Metrics Guide", "url": "https://www.confident-ai.com/blog/llm-evaluation-metrics", "source": "Confident AI"}
        ]
    ),
    "tool-31": (
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-04: Evaluate retrieval context precision, recall, and factual faithfulness.",
        [
            {"title": "Ragas Documentation & Concepts", "url": "https://docs.ragas.io/en/stable/", "source": "Ragas Docs"},
            {"title": "RAG Metrics: Faithfulness & Answer Relevance", "url": "https://docs.ragas.io/en/stable/concepts/metrics/index.html", "source": "Ragas"}
        ]
    ),
    "tool-32": (
        "trk-02", "Data Profiling, Validation & LLM Evaluation",
        "CO-DAML-01: Generate comprehensive data hygiene reports identifying skewness, missingness, and leakage.",
        [
            {"title": "ydata-profiling Documentation", "url": "https://docs.profiling.ydata.ai/", "source": "ydata Docs"},
            {"title": "Kaggle Learn: Data Cleaning", "url": "https://www.kaggle.com/learn/data-cleaning", "source": "Kaggle Learn"}
        ]
    ),

    # ── TRACK 3: Automation & AI Agents ──
    "tool-33": (
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-01: Construct cyclical multi-agent graph workflows with durable memory and human intervention checkpoints.",
        [
            {"title": "LangGraph Tutorials & Architecture", "url": "https://langchain-ai.github.io/langgraph/tutorials/introduction/", "source": "LangGraph"},
            {"title": "LangChain Python Conceptual Guide", "url": "https://python.langchain.com/docs/concepts/", "source": "LangChain"}
        ]
    ),
    "tool-34": (
        "trk-03", "Document Ingestion, Parsing & RAG Pipelines",
        "CO-AGN-03: Build hierarchical document indexes with semantic query routing over enterprise data.",
        [
            {"title": "LlamaIndex Starter Tutorial", "url": "https://docs.llamaindex.ai/en/stable/getting_started/starter_example/", "source": "LlamaIndex Docs"},
            {"title": "Advanced RAG Techniques with LlamaIndex", "url": "https://docs.llamaindex.ai/en/stable/optimizing/production_rag/", "source": "LlamaIndex"}
        ]
    ),
    "tool-35": (
        "trk-03", "Multi-Agent Collaboration & Role-Playing",
        "CO-AGN-02: Delegate complex tasks across structured roles (Researcher, Synthesizer, Auditor).",
        [
            {"title": "CrewAI Official Documentation", "url": "https://docs.crewai.com", "source": "CrewAI Docs"},
            {"title": "Building Collaborative Multi-Agent Crews", "url": "https://docs.crewai.com/core-concepts/Crews/", "source": "CrewAI"}
        ]
    ),
    "tool-36": (
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-02: Architect conversational multi-agent systems with code execution sandboxes.",
        [
            {"title": "Microsoft AutoGen User Guide", "url": "https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html", "source": "Microsoft AutoGen"},
            {"title": "AutoGen Multi-Agent Conversations", "url": "https://microsoft.github.io/autogen/", "source": "Microsoft"}
        ]
    ),
    "tool-37": (
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-01: Integrate enterprise LLM planning logic into strongly-typed backend microservices.",
        [
            {"title": "Semantic Kernel Overview & Architecture", "url": "https://learn.microsoft.com/en-us/semantic-kernel/overview/", "source": "Microsoft Learn"},
            {"title": "Plugins & Planners in Semantic Kernel", "url": "https://learn.microsoft.com/en-us/semantic-kernel/concepts/plugins/", "source": "Microsoft Learn"}
        ]
    ),
    "tool-38": (
        "trk-03", "Agent Orchestration & State Graphs",
        "CO-AGN-02: Deploy goal-directed autonomous agents with step-budget safety constraints.",
        [
            {"title": "AutoGPT GitHub Repository & Docs", "url": "https://github.com/Significant-Gravitas/AutoGPT", "source": "AutoGPT GitHub"},
            {"title": "Autonomous Agent Loop & Memory Architecture", "url": "https://docs.agpt.co", "source": "AutoGPT Docs"}
        ]
    ),
    "tool-39": (
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Implement zero-configuration local vector storage for contextual retrieval.",
        [
            {"title": "ChromaDB Quickstart Guide", "url": "https://docs.trychroma.com/getting-started", "source": "ChromaDB Docs"},
            {"title": "Embeddings & Collections in Chroma", "url": "https://docs.trychroma.com/guides", "source": "ChromaDB"}
        ]
    ),
    "tool-40": (
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Deploy production vector search with payload metadata filtering.",
        [
            {"title": "Qdrant Vector Database Quickstart", "url": "https://qdrant.tech/documentation/quickstart/", "source": "Qdrant Docs"},
            {"title": "Filtered Approximate Nearest Neighbors in Qdrant", "url": "https://qdrant.tech/documentation/concepts/filtering/", "source": "Qdrant"}
        ]
    ),
    "tool-41": (
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Manage serverless cloud vector indexes with low-latency search.",
        [
            {"title": "Pinecone Getting Started Guide", "url": "https://docs.pinecone.io/guides/get-started/quickstart", "source": "Pinecone Docs"},
            {"title": "Pinecone RAG Pattern Architecture", "url": "https://www.pinecone.io/learn/javascript-rag/", "source": "Pinecone Learn"}
        ]
    ),
    "tool-42": (
        "trk-03", "Vector Databases & High-Dimensional Retrieval",
        "CO-AGN-03: Implement hybrid dense-sparse search utilizing reciprocal rank fusion.",
        [
            {"title": "Weaviate Quickstart Tutorial", "url": "https://weaviate.io/developers/weaviate/quickstart", "source": "Weaviate Docs"},
            {"title": "Hybrid Search Explained (BM25 + Vector)", "url": "https://weaviate.io/developers/weaviate/search/hybrid", "source": "Weaviate"}
        ]
    ),
    "tool-43": (
        "trk-03", "Visual No-Code / Low-Code Agent Builders",
        "CO-AGN-04: Visually prototype conversational AI flows and deploy client embed widgets.",
        [
            {"title": "Flowise AI Documentation", "url": "https://docs.flowiseai.com", "source": "Flowise Docs"},
            {"title": "Connecting LangChain Agents in Flowise", "url": "https://docs.flowiseai.com/use-cases/agent-chat", "source": "Flowise"}
        ]
    ),
    "tool-44": (
        "trk-03", "Visual No-Code / Low-Code Agent Builders",
        "CO-AGN-04: Design multi-agent RAG graphs visually and export clean Python source.",
        [
            {"title": "Langflow Documentation", "url": "https://docs.langflow.org", "source": "Langflow Docs"},
            {"title": "Building and Deploying RAG with Langflow", "url": "https://docs.langflow.org/starter-projects/vector-store-rag", "source": "Langflow"}
        ]
    ),
    "tool-45": (
        "trk-03", "Document Ingestion, Parsing & RAG Pipelines",
        "CO-AGN-01: Design operational LLM workflows with role-based routing and analytics.",
        [
            {"title": "Dify.ai Quick Start Guide", "url": "https://docs.dify.ai", "source": "Dify Docs"},
            {"title": "Building Multi-Step AI Workflows in Dify", "url": "https://docs.dify.ai/guides/workflow", "source": "Dify"}
        ]
    ),

    # ── TRACK 4: Engineering & Applied Innovation ──
    "tool-81": (
        "trk-04", "Cheminformatics & Molecular Modeling",
        "CO-ENG-03: Compute physicochemical descriptors and run molecular dynamics simulations.",
        [
            {"title": "RDKit: Getting Started in Python", "url": "https://www.rdkit.org/docs/GettingStartedInPython.html", "source": "RDKit Docs"},
            {"title": "OpenMM Molecular Dynamics Simulation Guide", "url": "http://docs.openmm.org", "source": "OpenMM"}
        ]
    ),
    "tool-82": (
        "trk-04", "Cheminformatics & Molecular Modeling",
        "CO-ENG-03: Predict 3D macromolecular structures from sequence data and analyze pLDDT confidence.",
        [
            {"title": "AlphaFold Database Overview & Access", "url": "https://alphafold.ebi.ac.uk/faq", "source": "EBI AlphaFold"},
            {"title": "Nature: Highly Accurate Protein Structure Prediction", "url": "https://www.nature.com/articles/s41586-021-03819-2", "source": "Nature"}
        ]
    ),
    "tool-83": (
        "trk-04", "Embedded TinyML & Sensor Analytics",
        "CO-ENG-01: Collect multi-sensor telemetry and train edge anomaly classification models.",
        [
            {"title": "Edge Impulse Getting Started Tutorial", "url": "https://docs.edgeimpulse.com/docs/getting-started", "source": "Edge Impulse"},
            {"title": "Vibration Anomaly Detection with Edge Impulse", "url": "https://docs.edgeimpulse.com/docs/tutorials/anomaly-detection", "source": "Edge Impulse"}
        ]
    ),
    "tool-84": (
        "trk-04", "Embedded TinyML & Sensor Analytics",
        "CO-ENG-01: Quantize neural networks to INT8 precision for resource-constrained microcontrollers.",
        [
            {"title": "TensorFlow Lite Micro Guide", "url": "https://www.tensorflow.org/lite/microcontrollers", "source": "TensorFlow Docs"},
            {"title": "Post-Training Quantization Toolkit", "url": "https://www.tensorflow.org/lite/performance/post_training_quantization", "source": "TensorFlow"}
        ]
    ),
    "tool-85": (
        "trk-04", "Embedded TinyML & Sensor Analytics",
        "CO-ENG-02: Program embedded machine vision cameras for real-time edge object tracking.",
        [
            {"title": "OpenMV Cam Documentation & Examples", "url": "https://docs.openmv.io", "source": "OpenMV Docs"},
            {"title": "MicroPython Machine Vision on OpenMV", "url": "https://docs.openmv.io/library/index.html", "source": "OpenMV"}
        ]
    ),
    "tool-86": (
        "trk-04", "Edge Hardware Acceleration & Optimization",
        "CO-ENG-02: Optimize inference execution across heterogeneous CPU, GPU, and NPU hardware.",
        [
            {"title": "ONNX Runtime Python API & Tutorials", "url": "https://onnxruntime.ai/docs/get-started/with-python.html", "source": "ONNX Runtime Docs"},
            {"title": "Quantization & Performance Optimization in ONNX", "url": "https://onnxruntime.ai/docs/performance/", "source": "ONNX Runtime"}
        ]
    ),
    "tool-87": (
        "trk-04", "Physics-Informed AI & Physical Simulation",
        "CO-ENG-04: Evaluate aerodynamic and thermal simulations using physics-informed surrogate models.",
        [
            {"title": "Ansys SimAI Overview", "url": "https://www.ansys.com/products/ai-simulation/ansys-simai", "source": "Ansys"},
            {"title": "Physics-Informed Neural Networks in CAE", "url": "https://www.ansys.com/blog", "source": "Ansys Blog"}
        ]
    ),

    # ── TRACK 5: AI for Entrepreneurship & Business ──
    "tool-74": (
        "trk-05", "Product Requirements, Strategy & Knowledge Management",
        "CO-BIZ-01: Synthesize stakeholder requirements into structured Product Requirements Documents (PRDs).",
        [
            {"title": "Notion AI Product Guide", "url": "https://www.notion.so/help/guides/category/ai", "source": "Notion"},
            {"title": "Drafting PRDs with Notion AI", "url": "https://www.notion.so/templates/prd-template", "source": "Notion"}
        ]
    ),
    "tool-75": (
        "trk-05", "Pitch Decks & Automated Presentation Design",
        "CO-BIZ-02: Convert business venture hypotheses into compelling 10-slide investor decks.",
        [
            {"title": "Pitch.com Product Tour & AI Tools", "url": "https://pitch.com/product", "source": "Pitch"},
            {"title": "YC Standard Seed Pitch Deck Guidelines", "url": "https://www.ycombinator.com/library/2u-how-to-build-a-better-pitch-deck", "source": "Y Combinator"}
        ]
    ),
    "tool-76": (
        "trk-05", "Pitch Decks & Automated Presentation Design",
        "CO-BIZ-02: Generate responsive interactive product landing pages and documentation.",
        [
            {"title": "Gamma App User Guide", "url": "https://help.gamma.app", "source": "Gamma"},
            {"title": "Presenting with Gamma: Interactive Cards & Analytics", "url": "https://gamma.app", "source": "Gamma"}
        ]
    ),
    "tool-77": (
        "trk-05", "Pitch Decks & Automated Presentation Design",
        "CO-BIZ-02: Present complex unit economics and financial projections with adaptive charts.",
        [
            {"title": "Beautiful.ai Template Gallery", "url": "https://www.beautiful.ai/presentation-templates", "source": "Beautiful.ai"},
            {"title": "Designing Financial Feasibility Slides", "url": "https://www.beautiful.ai", "source": "Beautiful.ai"}
        ]
    ),
    "tool-78": (
        "trk-05", "Customer Discovery, Meetings & Analytics",
        "CO-BIZ-03: Transcribe customer discovery interviews and synthesize qualitative insights.",
        [
            {"title": "Otter.ai Help Center & Pilot Guides", "url": "https://help.otter.ai", "source": "Otter.ai"},
            {"title": "Customer Discovery Interview Best Practices (The Mom Test)", "url": "https://www.momtestbook.com", "source": "Mom Test"}
        ]
    ),
    "tool-79": (
        "trk-05", "Customer Discovery, Meetings & Analytics",
        "CO-BIZ-03: Analyze customer survey data and produce predictive churn visualizations.",
        [
            {"title": "Julius AI Data Analysis Walkthrough", "url": "https://julius.ai/docs", "source": "Julius AI"},
            {"title": "Automating Business Charts & Statistical Tests", "url": "https://julius.ai", "source": "Julius AI"}
        ]
    ),
    "tool-80": (
        "trk-05", "Product Requirements, Strategy & Knowledge Management",
        "CO-BIZ-04: Train and deploy custom customer support chatbots on institutional knowledge bases.",
        [
            {"title": "Chatbase Getting Started Tutorial", "url": "https://www.chatbase.co/docs", "source": "Chatbase"},
            {"title": "Embedding Custom AI Chatbots in Websites", "url": "https://www.chatbase.co", "source": "Chatbase"}
        ]
    ),

    # ── TRACK 6: AI for Creative Design & Digital Media ──
    "tool-57": (
        "trk-06", "UI/UX Prototyping & Scalable Vector Design",
        "CO-MED-01: Build scalable component design systems and generative responsive UI variants.",
        [
            {"title": "Figma AI Guide & Features", "url": "https://help.figma.com/hc/en-us/articles/23954854585879-AI-in-Figma", "source": "Figma Help"},
            {"title": "Figma Learn: Design Systems", "url": "https://www.figma.com/resources/learn-design/", "source": "Figma"}
        ]
    ),
    "tool-58": (
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Produce high-aesthetic visual concepts, textures, and digital product mockups.",
        [
            {"title": "Midjourney Quick Start Guide", "url": "https://docs.midjourney.com/docs/quick-start", "source": "Midjourney Docs"},
            {"title": "Prompt Crafting for Interface & Product Visuals", "url": "https://docs.midjourney.com", "source": "Midjourney"}
        ]
    ),
    "tool-59": (
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Render photorealistic campaign imagery with precise typography integration.",
        [
            {"title": "Black Forest Labs FLUX.1 Announcement & Specs", "url": "https://blackforestlabs.ai", "source": "Black Forest Labs"},
            {"title": "Hugging Face Diffusers: FLUX.1 Pipeline", "url": "https://huggingface.co/black-forest-labs", "source": "Hugging Face"}
        ]
    ),
    "tool-60": (
        "trk-06", "UI/UX Prototyping & Scalable Vector Design",
        "CO-MED-01: Generate consistent vector SVG icon sets matching strict institutional palettes.",
        [
            {"title": "Recraft.ai User Documentation", "url": "https://www.recraft.ai", "source": "Recraft"},
            {"title": "Vector Design & Style Palette Tuning in Recraft", "url": "https://www.recraft.ai", "source": "Recraft"}
        ]
    ),
    "tool-61": (
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Automate marketing collateral production and multi-format social mockups.",
        [
            {"title": "Canva Magic Studio Features", "url": "https://www.canva.com/magic/", "source": "Canva"},
            {"title": "Canva Design School (Free Tutorials)", "url": "https://www.canva.com/learn/design/", "source": "Canva"}
        ]
    ),
    "tool-62": (
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Direct cinematic camera movement trajectories and dynamic video synthesis.",
        [
            {"title": "Runway Gen-2 & Gen-3 Documentation", "url": "https://docs.runwayml.com", "source": "Runway Docs"},
            {"title": "Camera Motion Controls & Inpainting Guide", "url": "https://docs.runwayml.com", "source": "Runway"}
        ]
    ),
    "tool-63": (
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Produce physics-coherent 3D camera pan simulations from single reference images.",
        [
            {"title": "Luma Dream Machine User Guide", "url": "https://lumalabs.ai/dream-machine", "source": "Luma Labs"},
            {"title": "3D Physical Motion in AI Video Synthesis", "url": "https://lumalabs.ai", "source": "Luma Labs"}
        ]
    ),
    "tool-64": (
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Animate motion infographics with synchronized lip-sync and audio effects.",
        [
            {"title": "Pika Labs Tutorial & Features", "url": "https://pika.art", "source": "Pika"},
            {"title": "Pika Lip Sync & Regional Inpainting Guide", "url": "https://pika.art", "source": "Pika"}
        ]
    ),
    "tool-65": (
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Perform commercially safe generative fills and vector asset expansion.",
        [
            {"title": "Adobe Firefly User Guide", "url": "https://helpx.adobe.com/firefly/user-guide.html", "source": "Adobe Help"},
            {"title": "Generative Fill in Adobe Photoshop", "url": "https://helpx.adobe.com/photoshop/using/generative-fill.html", "source": "Adobe"}
        ]
    ),
    "tool-66": (
        "trk-06", "Generative Video & Cinematic Storyboarding",
        "CO-MED-03: Produce localized talking avatar tutorials in multiple Indian languages.",
        [
            {"title": "HeyGen Documentation & API", "url": "https://docs.heygen.com", "source": "HeyGen Docs"},
            {"title": "Multilingual Video Localization with Avatars", "url": "https://www.heygen.com", "source": "HeyGen"}
        ]
    ),
    "tool-67": (
        "trk-06", "Generative Image Synthesis & Concept Art",
        "CO-MED-02: Live-render industrial design and architecture concept sketches.",
        [
            {"title": "Krea AI Realtime Generation Guide", "url": "https://www.krea.ai", "source": "Krea AI"},
            {"title": "Interactive AI Painting for Hardware Concepts", "url": "https://www.krea.ai", "source": "Krea AI"}
        ]
    ),
    "tool-68": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Transcribe and timestamp multilingual audio into subtitle streams.",
        [
            {"title": "OpenAI Whisper GitHub & Model Guide", "url": "https://github.com/openai/whisper", "source": "OpenAI GitHub"},
            {"title": "Speech Recognition Tutorial with Whisper", "url": "https://huggingface.co/openai/whisper-large-v3", "source": "Hugging Face"}
        ]
    ),
    "tool-69": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Synthesize expressive, natural narration for instructional video assets.",
        [
            {"title": "ElevenLabs API & Voice Lab Documentation", "url": "https://elevenlabs.io/docs", "source": "ElevenLabs Docs"},
            {"title": "Voice Design & Emotional Intonation Tuning", "url": "https://elevenlabs.io", "source": "ElevenLabs"}
        ]
    ),
    "tool-70": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Compose tailored background soundtracks and audio identity themes.",
        [
            {"title": "Suno AI User Guide & Prompting Tips", "url": "https://suno.com", "source": "Suno"},
            {"title": "Generative Music Composition Architecture", "url": "https://suno.com/faq", "source": "Suno FAQ"}
        ]
    ),
    "tool-71": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Produce structured musical compositions matching narrative mood.",
        [
            {"title": "Udio Music Generation Guide", "url": "https://www.udio.com", "source": "Udio"},
            {"title": "Extending & Remixing AI Audio Stems", "url": "https://www.udio.com", "source": "Udio"}
        ]
    ),
    "tool-72": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Implement low-latency live speech recognition for voice applications.",
        [
            {"title": "Deepgram API Quickstart & Real-Time Streaming", "url": "https://developers.deepgram.com/docs/getting-started-with-live-streaming-audio", "source": "Deepgram Docs"},
            {"title": "Building Real-Time Voice Agents with Deepgram", "url": "https://developers.deepgram.com", "source": "Deepgram"}
        ]
    ),
    "tool-73": (
        "trk-06", "Voice AI, Speech Synthesis & Audio Composition",
        "CO-MED-04: Generate conversational audio with nonverbal emotional nuance locally.",
        [
            {"title": "Bark Audio GitHub & Colab Examples", "url": "https://github.com/suno-ai/bark", "source": "Suno Bark GitHub"},
            {"title": "Transformer-Based Audio Synthesis Tutorial", "url": "https://github.com/suno-ai/bark", "source": "Bark"}
        ]
    ),

    # ── CROSS-CUTTING: Foundation Models & Academic Research ──
    "tool-46": (
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Formulate multi-step analytical problem statements and critical assumptions.",
        [
            {"title": "OpenAI Documentation & Prompt Engineering Guide", "url": "https://platform.openai.com/docs/guides/prompt-engineering", "source": "OpenAI Docs"},
            {"title": "Reasoning Best Practices with OpenAI o1 & o3-mini", "url": "https://platform.openai.com/docs/guides/reasoning", "source": "OpenAI"}
        ]
    ),
    "tool-47": (
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Analyze complex technical documentation and conduct architectural gap analyses.",
        [
            {"title": "Anthropic Claude Prompt Engineering Interactive Tutorial", "url": "https://docs.anthropic.com/en/prompt-library/library", "source": "Anthropic Docs"},
            {"title": "Long-Context Reasoning Patterns in Claude 3.5", "url": "https://docs.anthropic.com", "source": "Anthropic"}
        ]
    ),
    "tool-48": (
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Process long-context multimodal video, audio, and codebases in unified prompts.",
        [
            {"title": "Google DeepMind: Gemini 1.5 Pro & 2.0 Docs", "url": "https://ai.google.dev/gemini-api/docs", "source": "Google AI Studio"},
            {"title": "Multimodal Prompting with Video and Audio in Gemini", "url": "https://ai.google.dev/gemini-api/docs/multimodal", "source": "Google"}
        ]
    ),
    "tool-49": (
        "trk-foundation", "Open-Weight Mathematical & Logical Reasoning",
        "CO-FND-02: Perform rigorous mathematical derivations and step-by-step logic audits.",
        [
            {"title": "DeepSeek R1 Technical Report & Architecture", "url": "https://github.com/deepseek-ai/DeepSeek-R1", "source": "DeepSeek GitHub"},
            {"title": "Inference Optimization for Reasoning Tokens (R1)", "url": "https://chat.deepseek.com", "source": "DeepSeek"}
        ]
    ),
    "tool-50": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Conduct citation-backed academic queries with real-time web grounding.",
        [
            {"title": "Perplexity AI User Documentation", "url": "https://docs.perplexity.ai", "source": "Perplexity"},
            {"title": "Academic Search & Citation Synthesis with Perplexity Pro", "url": "https://www.perplexity.ai", "source": "Perplexity"}
        ]
    ),
    "tool-51": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Map citation velocity and identify influential seminal papers in a domain.",
        [
            {"title": "Semantic Scholar API & Guide", "url": "https://www.semanticscholar.org/product/api", "source": "Semantic Scholar"},
            {"title": "Exploring Citation Graphs on Semantic Scholar", "url": "https://www.semanticscholar.org", "source": "Semantic Scholar"}
        ]
    ),
    "tool-52": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Synthesize research findings across dozens of papers into structured evidence matrices.",
        [
            {"title": "Elicit Help Center & Literature Review Workflows", "url": "https://support.elicit.com", "source": "Elicit Help"},
            {"title": "Systematic Literature Reviews with AI Assistance", "url": "https://elicit.com", "source": "Elicit"}
        ]
    ),
    "tool-53": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Quantify scientific consensus across peer-reviewed publications.",
        [
            {"title": "Consensus AI Search FAQ & Methodology", "url": "https://consensus.app/home/blog/", "source": "Consensus Blog"},
            {"title": "Evaluating Scientific Consensus with AI", "url": "https://consensus.app", "source": "Consensus"}
        ]
    ),
    "tool-54": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Evaluate supporting vs. contrasting citation contexts to assess claim validity.",
        [
            {"title": "Scite.ai Smart Citations User Guide", "url": "https://scite.ai/help", "source": "Scite Help"},
            {"title": "Assessing Research Reproducibility with Scite", "url": "https://scite.ai", "source": "Scite.ai"}
        ]
    ),
    "tool-55": (
        "trk-foundation", "Frontier Multimodal Reasoning Engines",
        "CO-FND-01: Query and synthesize uploaded source documents with grounded citations.",
        [
            {"title": "Google NotebookLM Overview & User Guide", "url": "https://notebooklm.google.com", "source": "Google"},
            {"title": "Generating Audio Overview Podcasts from PDFs", "url": "https://blog.google/technology/ai/notebooklm-audio-overviews/", "source": "Google Blog"}
        ]
    ),
    "tool-56": (
        "trk-foundation", "Academic Literature Discovery, Synthesis & Citation Graphs",
        "CO-FND-03: Visualize co-citation networks to trace historical research lineage.",
        [
            {"title": "Connected Papers FAQ & Methodological Details", "url": "https://www.connectedpapers.com/about", "source": "Connected Papers"},
            {"title": "Finding Seminal Papers with Co-Citation Graphs", "url": "https://www.connectedpapers.com", "source": "Connected Papers"}
        ]
    )
}


def run():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("=" * 70)
    print("Enriching 87 tools with Tracks, Subtopics, Course Outcomes & Resources...")
    print("=" * 70)

    updated = 0
    for tid, (trk_id, subtopic, cos, resources) in TOOL_HIERARCHY.items():
        trk_name = TRACK_METADATA.get(trk_id, "General")
        res_json = json.dumps(resources)

        cur.execute("""
            UPDATE tool_catalog SET
                track_id = ?,
                track_name = ?,
                subtopic = ?,
                course_outcomes = ?,
                learning_resources = ?
            WHERE id = ?
        """, (trk_id, trk_name, subtopic, cos, res_json, tid))
        updated += 1

    conn.commit()

    # Query breakdown
    cur.execute("""
        SELECT track_name, COUNT(*), COUNT(DISTINCT subtopic)
        FROM tool_catalog
        GROUP BY track_name
        ORDER BY COUNT(*) DESC
    """)
    rows = cur.fetchall()

    conn.close()

    print(f"\n✅ Successfully enriched {updated} tools!")
    print("\nBreakdown by Track & Subtopics:")
    for trk_name, tool_count, subtopic_count in rows:
        print(f"  • {trk_name or 'Unassigned':42s}: {tool_count:2d} tools across {subtopic_count} subtopics")


if __name__ == "__main__":
    run()
