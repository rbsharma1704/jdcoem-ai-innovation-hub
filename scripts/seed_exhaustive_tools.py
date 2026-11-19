"""
Seed / Upsert script for the Exhaustive AI Tool Library (85+ tools)
Categorized across:
1. Code & Software Development
2. Data Science & MLOps
3. Autonomous Agents & Orchestration
4. Foundation Models, Reasoning & Academic Research
5. Creative Design, 3D & Digital Media
6. Audio, Speech & Voice AI
7. Business, Productivity & Strategy
8. Engineering, IoT & Scientific AI
"""
import sqlite3

DB_PATH = "ai_hub.db"

EXHAUSTIVE_TOOLS = [
    # ─────────────────────────────────────────────────────────────
    # 1. CODE & SOFTWARE DEVELOPMENT (18 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-01", "GitHub Copilot", "Code",
        "AI code completion, inline refactoring suggestions, test generation, and CLI terminal assistance.",
        "Academic License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a complete unit test suite for an existing service module using Copilot Chat.",
        "https://docs.github.com/en/copilot"
    ),
    (
        "tool-02", "Cursor IDE", "Code",
        "AI-native code editor with entire-codebase indexing, multi-file edits, and instant terminal debugging.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Perform cross-file semantic refactoring of authentication logic across 5+ source files.",
        "https://cursor.com"
    ),
    (
        "tool-03", "Claude Code (Anthropic CLI)", "Code",
        "Agentic command-line tool that navigates repositories, edits multi-file projects, and executes git workflows directly from terminal.",
        "Freemium", "Approved for Educational Use", "Data Minimization Required",
        "Run terminal agent to locate bug repro, draft fix, and verify tests via command line.",
        "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code"
    ),
    (
        "tool-04", "Aider AI Pair Programmer", "Code",
        "Open-source terminal AI pair programmer that writes git commits directly to your local git repository.",
        "Free Open Source", "Open Source - Permitted", "Approved - Fully Offline / Local Permitted",
        "Use Aider with a local Ollama model to write and commit a new feature with automatic commit messages.",
        "https://aider.chat"
    ),
    (
        "tool-05", "Tabnine", "Code",
        "Contextual AI code completion supporting local-only airgapped models and enterprise privacy controls.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Configure local model mode and benchmark completion accuracy across Python and JavaScript.",
        "https://www.tabnine.com"
    ),
    (
        "tool-06", "Amazon Q Developer", "Code",
        "AWS generative AI assistant for code completion, code transformation (Java upgrade), and security vulnerability scanning.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Run an automated security scan on an API codebase and apply suggested security fixes.",
        "https://aws.amazon.com/q/developer/"
    ),
    (
        "tool-07", "Continue.dev", "Code",
        "Open-source AI code assistant extension for VS Code and JetBrains that connects to any model or local Ollama instance.",
        "Free Open Source", "Open Source - Permitted", "Approved - Fully Offline / Local Permitted",
        "Connect Continue to a locally running Llama 3 model in VS Code with zero data leaving the machine.",
        "https://continue.dev"
    ),
    (
        "tool-08", "v0 by Vercel", "Code",
        "Generative UI system producing production-ready React, Tailwind CSS, and shadcn/ui components from natural language.",
        "Free/Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a responsive dashboard analytics interface and export clean React code into project.",
        "https://v0.dev"
    ),
    (
        "tool-09", "Bolt.new", "Code",
        "In-browser AI web development environment capable of running full-stack Node.js containers directly in browser WebContainers.",
        "Free/Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Prompt and deploy a working full-stack prototype with backend database in under 10 minutes.",
        "https://bolt.new"
    ),
    (
        "tool-10", "Replit Agent", "Code",
        "Autonomous software development agent that builds, configures dependencies, runs, and deploys full-stack apps from prompt.",
        "Freemium", "Approved for Educational Use", "Data Minimization Required",
        "Instruct Replit Agent to build a real-time event check-in app with SQLite persistence.",
        "https://replit.com"
    ),
    (
        "tool-11", "Ollama", "Code",
        "Get up and running with large language models locally: Llama 3, Mistral, Gemma, Phi-3, and DeepSeek without cloud dependencies.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Pull and run llama3:8b locally, binding REST API to port 11434 for local inference.",
        "https://ollama.com"
    ),
    (
        "tool-12", "vLLM", "Code",
        "High-throughput, memory-efficient LLM serving engine featuring PagedAttention and continuous batching for production deployments.",
        "Free Open Source", "Open Source - Permitted", "Approved - Local Execution Only",
        "Deploy a quantized Mistral-7B model with vLLM OpenAI-compatible server endpoint.",
        "https://docs.vllm.ai"
    ),
    (
        "tool-13", "LM Studio", "Code",
        "Desktop application to discover, download, and run local LLMs (GGUF format) with chat UI and local API server.",
        "Free for Personal Use", "Approved for Educational Use", "Approved - Local Execution Only",
        "Run DeepSeek-R1-Distill locally on Mac/PC and connect via standard OpenAI client SDK.",
        "https://lmstudio.ai"
    ),
    (
        "tool-14", "FastAPI", "Code",
        "High-performance modern Python web framework for building asynchronous REST/GraphQL APIs for AI microservices.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Create an asynchronous streaming inference endpoint utilizing Server-Sent Events (SSE).",
        "https://fastapi.tiangolo.com"
    ),
    (
        "tool-15", "Streamlit", "Code",
        "Open-source Python framework that turns data scripts into shareable, interactive web apps for AI/ML in minutes.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build an interactive parameter exploration dashboard for a machine learning model.",
        "https://streamlit.io"
    ),
    (
        "tool-16", "Gradio", "Code",
        "Python library to quickly create customizable UI components around ML models with one-line public sharing links.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build a multimodal image classification and text QA interface with Gradio Blocks.",
        "https://gradio.app"
    ),
    (
        "tool-17", "Semgrep", "Code",
        "Fast, lightweight static analysis and security scanning tool with AI-assisted rule writing and triage for code security.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Scan student repository for OWASP Top 10 vulnerabilities and hardcoded secrets.",
        "https://semgrep.dev"
    ),
    (
        "tool-18", "Postman AI (Postbot)", "Code",
        "API platform with AI assistant that drafts automated API test scripts, generates mock servers, and writes documentation.",
        "Free/Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a complete regression test suite with assertions from an OpenAPI 3.0 specification.",
        "https://www.postman.com"
    ),

    # ─────────────────────────────────────────────────────────────
    # 2. DATA SCIENCE, MACHINE LEARNING & MLOPS (14 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-19", "Google Colab", "Data",
        "Hosted Jupyter notebooks providing free cloud GPU/TPU accelerators, pre-installed ML libraries, and Drive integration.",
        "Free/Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Fine-tune a lightweight BERT or RoBERTa classifier on a free T4 GPU instance.",
        "https://colab.research.google.com"
    ),
    (
        "tool-20", "Kaggle Notebooks & Datasets", "Data",
        "World's largest data science community platform offering benchmark datasets, GPU computing, and competitive challenges.",
        "Free Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Publish an exploratory data analysis notebook on a public open-governance dataset.",
        "https://www.kaggle.com"
    ),
    (
        "tool-21", "Hugging Face Transformers & Hub", "Data",
        "Industry standard repository of over 500,000 pre-trained models, datasets, spaces, and inference pipelines.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Instantiate a transformer pipeline for zero-shot text classification in 3 lines of Python.",
        "https://huggingface.co"
    ),
    (
        "tool-22", "Weights & Biases (W&B)", "Data",
        "MLOps developer platform for experiment tracking, dataset versioning, hyperparameter sweeps, and model registry.",
        "Academic Free", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Log loss curves, validation metrics, and confusion matrix artifacts for multiple model runs.",
        "https://wandb.ai"
    ),
    (
        "tool-23", "MLflow", "Data",
        "Open-source platform to manage the complete ML lifecycle, including experimentation, reproducibility, and model registry.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Track hyperparameters and register a trained Scikit-learn model with autologging.",
        "https://mlflow.org"
    ),
    (
        "tool-24", "PyTorch", "Data",
        "Premier open-source deep learning framework providing seamless tensor computing and dynamic autograd computation graphs.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Implement a custom PyTorch Dataset, DataLoader, and convolutional neural network for image classification.",
        "https://pytorch.org"
    ),
    (
        "tool-25", "TensorFlow & Keras", "Data",
        "End-to-end open-source machine learning platform with high-level Keras APIs for rapid prototyping and deployment.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Construct an LSTM sequential model for multivariate sensor time-series forecasting.",
        "https://tensorflow.org"
    ),
    (
        "tool-26", "Scikit-learn", "Data",
        "Definitive Python library for classic machine learning, predictive modeling, clustering, and dimensionality reduction.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build a scikit-learn Pipeline with StandardScaler, PCA, and RandomForestClassifier with CrossValidation.",
        "https://scikit-learn.org"
    ),
    (
        "tool-27", "Optuna", "Data",
        "Hyperparameter optimization framework featuring tree-structured Parzen estimators and automated early stopping pruning.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Execute a 50-trial hyperparameter optimization study on XGBoost hyperparameters.",
        "https://optuna.org"
    ),
    (
        "tool-28", "DVC (Data Version Control)", "Data",
        "Open-source version control system for data science projects, managing massive datasets and reproducible pipelines via Git.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Version a 500MB dataset with DVC remote storage and track lineage alongside code in Git.",
        "https://dvc.org"
    ),
    (
        "tool-29", "Polars", "Data",
        "Blazingly fast DataFrame library implemented in Rust with multi-threaded lazy execution and Apache Arrow memory layout.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Benchmark Polars lazy execution queries against Pandas on a 5-million row CSV dataset.",
        "https://pola.rs"
    ),
    (
        "tool-30", "DeepEval", "Data",
        "Open-source LLM evaluation framework for measuring hallucination, answer relevancy, faithfulness, and G-Eval metrics.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Write automated CI assertion tests measuring RAG answer faithfulness and hallucination rate.",
        "https://github.com/confident-ai/deepeval"
    ),
    (
        "tool-31", "Ragas", "Data",
        "Evaluation framework for Retrieval Augmented Generation (RAG) pipelines, computing precision, recall, and context relevancy.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Evaluate a vector search retrieval pipeline and compute Faithfulness and Context Precision scores.",
        "https://docs.ragas.io"
    ),
    (
        "tool-32", "ydata-profiling", "Data",
        "Automated exploratory data analysis generating comprehensive HTML profiling reports with statistical distributions and warnings.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Generate a one-line HTML profile report for an unfamiliar institutional admissions dataset.",
        "https://github.com/ydataai/ydata-profiling"
    ),

    # ─────────────────────────────────────────────────────────────
    # 3. AUTONOMOUS AGENTS, ORCHESTRATION & VECTOR DBS (13 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-33", "LangChain & LangGraph", "Agent",
        "Framework for developing applications powered by language models with cyclical graph orchestration, state machines, and human-in-the-loop.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Construct a stateful multi-step agent with conditional branch routing and memory checkpointer.",
        "https://python.langchain.com"
    ),
    (
        "tool-34", "LlamaIndex", "Agent",
        "Data framework for LLM-based applications, specializing in ingestion, parsing, chunking, indexing, and retrieval of private enterprise data.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Index 50 PDF research papers into a hierarchical document store and query with semantic routing.",
        "https://www.llamaindex.ai"
    ),
    (
        "tool-35", "CrewAI", "Agent",
        "Framework for orchestrating role-playing autonomous AI agents that collaborate to solve complex multi-stage tasks.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Assemble a 3-agent crew (Researcher, Writer, Quality Reviewer) to draft a competitive industry brief.",
        "https://crewai.com"
    ),
    (
        "tool-36", "Microsoft AutoGen", "Agent",
        "Multi-agent conversation framework enabling next-gen LLM applications through customizable, conversable agents.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Simulate an autonomous code generator and validator pair that iteratively writes and debugs script execution.",
        "https://microsoft.github.io/autogen/"
    ),
    (
        "tool-37", "Semantic Kernel (Microsoft)", "Agent",
        "Open-source SDK that lets enterprise developers integrate LLMs with conventional programming languages (C#, Python, Java).",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Build a native plugin that exposes database queries as callable functions to an LLM planner.",
        "https://learn.microsoft.com/en-us/semantic-kernel/"
    ),
    (
        "tool-38", "AutoGPT", "Agent",
        "Pioneering autonomous open-source agent experiment that breaks high-level goals into subtasks and executes them sequentially.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Run an agent given the goal 'Research renewable microgrid cases in Maharashtra' with step-limit safety.",
        "https://github.com/Significant-Gravitas/AutoGPT"
    ),
    (
        "tool-39", "ChromaDB", "Agent",
        "Open-source AI-native embedding database designed for rapid prototyping, zero configuration, and seamless local embedding storage.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Store and semantically query 1,000 document chunks using default SentenceTransformers embeddings locally.",
        "https://www.trychroma.com"
    ),
    (
        "tool-40", "Qdrant", "Agent",
        "Production-grade vector database written in Rust offering fast approximate nearest neighbor search with payload payload-based filtering.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Deploy a Dockerized Qdrant instance and run filtered hybrid search queries (vector + keyword metadata).",
        "https://qdrant.tech"
    ),
    (
        "tool-41", "Pinecone", "Agent",
        "Fully managed, cloud-native vector database engineered for millisecond latency vector search at enterprise scale.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Index knowledge base vectors into Pinecone serverless index and implement metadata-filtered querying.",
        "https://www.pinecone.io"
    ),
    (
        "tool-42", "Weaviate", "Agent",
        "Open-source vector search engine that stores both objects and vectors, combining keyword and vector search with out-of-the-box ML modules.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Implement hybrid search (BM25 + Dense vector embeddings) with reciprocal rank fusion (RRF).",
        "https://weaviate.io"
    ),
    (
        "tool-43", "Flowise AI", "Agent",
        "Drag & drop visual user interface for designing LLM workflows, LangChain graphs, memory buffers, and vector stores.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Visually construct a customer support chatbot flow with conversational retrieval and embed on a test webpage.",
        "https://flowiseai.com"
    ),
    (
        "tool-44", "Langflow", "Agent",
        "Visual framework for building multi-agent architectures and RAG systems with instant prototyping and Python code export.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Design a multi-source document ingestion and QA flow and export it as an executable Python script.",
        "https://www.langflow.org"
    ),
    (
        "tool-45", "Dify.ai", "Agent",
        "Open-source LLM app development platform combining AI workflow orchestration, BaaS services, and LLMOps analytics.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Configure an end-to-end enterprise knowledge base assistant with role-based prompt templates.",
        "https://dify.ai"
    ),

    # ─────────────────────────────────────────────────────────────
    # 4. FOUNDATION MODELS & ACADEMIC RESEARCH (11 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-46", "ChatGPT (GPT-4o / o1)", "Research",
        "Flagship multimodal intelligence engine and reasoning model for problem formulation, code synthesis, and multi-step reasoning.",
        "Freemium", "Data Minimization Required", "Data Minimization Required",
        "Formulate a structured research methodology matrix and identify critical edge case assumptions.",
        "https://chatgpt.com"
    ),
    (
        "tool-47", "Claude 3.5 Sonnet", "Research",
        "Leading reasoning model with 200k context window, exceptional architectural analysis, code comprehension, and nuance.",
        "Freemium", "Data Minimization Required", "Data Minimization Required",
        "Ingest a 50-page technical standard specification and generate a comprehensive gap-analysis checklist.",
        "https://claude.ai"
    ),
    (
        "tool-48", "Google Gemini 1.5 Pro / 2.0 Flash", "Research",
        "Million-token multimodal model analyzing hours of audio, full code repositories, large video files, and dense research documents.",
        "Free/Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Upload a 45-minute lab lecture video and ask Gemini to extract all timestamps where equations were derived.",
        "https://gemini.google.com"
    ),
    (
        "tool-49", "DeepSeek R1 / V3", "Research",
        "Open-weight frontier reasoning model trained with large-scale reinforcement learning for math, coding, and logical derivations.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Derive a formal mathematical proof and compare step-by-step reasoning tokens against baseline models.",
        "https://chat.deepseek.com"
    ),
    (
        "tool-50", "Perplexity AI", "Research",
        "Conversational search engine delivering verifiable citations, peer-reviewed source links, and web-grounded research answers.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Execute a literature exploration query and compile 10 verified academic citations with doi links.",
        "https://www.perplexity.ai"
    ),
    (
        "tool-51", "Semantic Scholar", "Research",
        "AI-powered academic research tool developed by AI2 that indexes 200M+ scientific papers with citation velocity and influence graphs.",
        "Free Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Extract key findings and methodology summaries for the top 5 most influential papers on a given topic.",
        "https://www.semanticscholar.org"
    ),
    (
        "tool-52", "Elicit", "Research",
        "AI research assistant that automates literature review workflows, synthesizes findings across papers, and extracts data into structured tables.",
        "Free Academic Tier", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Synthesize clinical or engineering findings across 15 randomized studies into a comparative matrix.",
        "https://elicit.com"
    ),
    (
        "tool-53", "Consensus AI", "Research",
        "Search engine using AI to extract and summarize scientific consensus directly from peer-reviewed research papers.",
        "Free Academic Tier", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Query a controversial scientific question (e.g., microplastics toxicity) and analyze the Consensus Meter.",
        "https://consensus.app"
    ),
    (
        "tool-54", "Scite.ai", "Research",
        "Smart citation analysis platform showing whether scientific studies have been supported, contrasted, or mentioned by subsequent literature.",
        "Academic Free Trial", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Check Smart Citations for a seminal paper to determine how many downstream authors replicated the results.",
        "https://scite.ai"
    ),
    (
        "tool-55", "Google NotebookLM", "Research",
        "Personalized AI notebook powered by Gemini that grounds responses strictly in your uploaded PDF documents, notes, and sources.",
        "Free Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Upload 5 textbook chapters and generate an interactive Audio Overview discussion podcast explaining key concepts.",
        "https://notebooklm.google.com"
    ),
    (
        "tool-56", "Connected Papers", "Research",
        "Visual tool that generates graph networks of academic papers based on co-citation and bibliographic coupling.",
        "Free Academic Tier", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Enter a benchmark paper title to discover forgotten prior art and seminal ancestor papers in the visual graph.",
        "https://www.connectedpapers.com"
    ),

    # ─────────────────────────────────────────────────────────────
    # 5. CREATIVE DESIGN, 3D & DIGITAL MEDIA (11 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-57", "Figma AI", "Creative",
        "Generative layout, auto-renaming, prototype interaction generator, and text styling built directly into Figma.",
        "Academic Free", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Use Figma AI to generate responsive design variations and populate realistic sample data.",
        "https://www.figma.com"
    ),
    (
        "tool-58", "Midjourney", "Creative",
        "State-of-the-art generative diffusion model producing high-aesthetic conceptual art, UI mockups, and realistic imagery.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Prompt and iterate on high-fidelity design concepts for a smart campus mobile interface.",
        "https://www.midjourney.com"
    ),
    (
        "tool-59", "FLUX.1 (Black Forest Labs)", "Creative",
        "Open-weight text-to-image foundation model featuring high visual quality, photorealism, and precise typography rendering.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Run FLUX.1 locally or via API to render poster graphics with legible rendered English text.",
        "https://blackforestlabs.ai"
    ),
    (
        "tool-60", "Recraft.ai", "Creative",
        "Generative AI vector and design tool that outputs scalable SVG icons, 3D illustrations, and brand style palettes.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a coherent set of 12 vector SVG icons adhering strictly to a dual-color institutional palette.",
        "https://www.recraft.ai"
    ),
    (
        "tool-61", "Canva Magic Studio", "Creative",
        "All-in-one visual design platform featuring Magic Design, background remover, brand kit sync, and automated presentations.",
        "Academic Free", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Convert project findings into a polished 10-slide deck using Magic Presentation in 5 minutes.",
        "https://www.canva.com"
    ),
    (
        "tool-62", "Runway Gen-2 & Gen-3 Alpha", "Creative",
        "Multimodal AI video generation platform translating text, images, and camera trajectory motions into high-definition video clips.",
        "Freemium", "Data Minimization Required", "Data Minimization Required",
        "Create a 15-second cinematic product teaser video from static UI wireframe mockups.",
        "https://runwayml.com"
    ),
    (
        "tool-63", "Luma Dream Machine", "Creative",
        "High-fidelity video generative model creating realistic, coherent physical motion and dynamic camera movement from prompts.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a camera pan simulation showcasing a 3D architectural campus model from a single photo.",
        "https://lumalabs.ai/dream-machine"
    ),
    (
        "tool-64", "Pika Labs", "Creative",
        "Idea-to-video platform with precise motion control, lip sync, sound effects generation, and regional video inpainting.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Animate an educational diagram with fluid motion elements and ambient sound effects.",
        "https://pika.art"
    ),
    (
        "tool-65", "Adobe Firefly", "Creative",
        "Commercially safe generative AI models embedded across Photoshop, Illustrator, and Premiere Pro.",
        "Academic License", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Use Generative Fill to seamlessly expand photographic backgrounds and remove visual clutter in Adobe Photoshop.",
        "https://firefly.adobe.com"
    ),
    (
        "tool-66", "HeyGen", "Creative",
        "AI video generation platform transforming text scripts into photorealistic talking avatar presentations in 175+ languages.",
        "Freemium", "Approved for Educational Use", "Data Minimization Required",
        "Produce an automated bilingual instructional onboarding video for first-year engineering students.",
        "https://www.heygen.com"
    ),
    (
        "tool-67", "Krea AI", "Creative",
        "Real-time canvas AI generator that translates basic brush strokes and wireframes into photorealistic art instantaneously.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Live-sketch a hardware enclosure concept and use real-time generation to visualize materials and finishes.",
        "https://www.krea.ai"
    ),

    # ─────────────────────────────────────────────────────────────
    # 6. AUDIO, SPEECH & VOICE AI (6 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-68", "OpenAI Whisper", "Audio",
        "Robust multilingual speech recognition model trained on 680,000 hours of audio for transcription and translation.",
        "Free Open Source", "Open Source - Fully Offline", "Approved - Local Execution Only",
        "Transcribe 30 minutes of noisy audio interview recordings in Hindi/Marathi to timestamped English subtitles.",
        "https://github.com/openai/whisper"
    ),
    (
        "tool-69", "ElevenLabs", "Audio",
        "Industry-leading natural AI voice generator and text-to-speech engine with emotional intonation and voice cloning.",
        "Free Tier Available", "Approved for Educational Use", "Data Minimization Required",
        "Synthesize natural narration audio for an educational explainer video in clear Indian English accent.",
        "https://elevenlabs.io"
    ),
    (
        "tool-70", "Suno AI", "Audio",
        "Generative music model producing complete songs including lyrics, vocals, and instrumental arrangements across genres from text.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Generate a 60-second background soundtrack for a hackathon demo video matching upbeat tempo requirements.",
        "https://suno.com"
    ),
    (
        "tool-71", "Udio AI", "Audio",
        "High-fidelity music creation tool allowing fine-grained musical styling, lyric control, and audio track extension.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Compose an ambient audio track suited for focus, meditation, or technical documentation review.",
        "https://www.udio.com"
    ),
    (
        "tool-72", "Deepgram", "Audio",
        "High-accuracy, low-latency speech-to-text and text-to-speech API built specifically for real-time conversational agents.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Integrate live microphone streaming transcription into an accessibility voice assistant with < 300ms latency.",
        "https://deepgram.com"
    ),
    (
        "tool-73", "Bark Audio", "Audio",
        "Transformer-based text-to-audio model capable of generating highly realistic speech, nonverbal communication (sighs, laughs), and sound effects.",
        "Free Open Source", "Open Source - Permitted", "Approved - Fully Offline / Local Permitted",
        "Generate conversational audio responses locally with realistic human pauses and emotional intonation.",
        "https://github.com/suno-ai/bark"
    ),

    # ─────────────────────────────────────────────────────────────
    # 7. BUSINESS, PRODUCTIVITY & STRATEGY (7 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-74", "Notion AI", "Business",
        "Connected AI workspace assistant that drafts specifications, summarizes meeting notes, extracts action items, and queries company wikis.",
        "Freemium", "Approved for Educational Use", "Data Minimization Required",
        "Generate a comprehensive Product Requirements Document (PRD) with user stories and acceptance criteria.",
        "https://www.notion.so/product/ai"
    ),
    (
        "tool-75", "Pitch.com AI", "Business",
        "AI-powered presentation platform that turns written outlines into designed, beautifully typeset presentation decks instantly.",
        "Freemium", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Input a problem statement and generate a structured 8-slide venture pitch deck with custom theme.",
        "https://pitch.com"
    ),
    (
        "tool-76", "Gamma App", "Business",
        "Modern alternative to slide decks and docs that generates polished presentations, webpages, and documentation with one prompt.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Create an interactive, publishable project summary microsite complete with cards, metrics, and callouts.",
        "https://gamma.app"
    ),
    (
        "tool-77", "Beautiful.ai", "Business",
        "Presentation software with smart slide templates that adapt automatically as you add content with visual design principles.",
        "Academic Free Trial", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Design a comparative financial unit economics slide using adaptive auto-adjusting charts.",
        "https://www.beautiful.ai"
    ),
    (
        "tool-78", "Otter.ai", "Business",
        "AI meeting assistant that records audio, writes notes in real time, captures slides automatically, and generates executive summaries.",
        "Free Tier Available", "Approved for Educational Use", "Data Minimization Required",
        "Record and summarize stakeholder feedback during pilot user interviews with key takeaway bullet points.",
        "https://otter.ai"
    ),
    (
        "tool-79", "Julius AI", "Business",
        "AI data analyst that connects to Excel spreadsheets and SQL databases to create visualizations, run statistical models, and draft summaries.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Upload customer survey responses in CSV and prompt Julius to plot correlation heatmaps and churn drivers.",
        "https://julius.ai"
    ),
    (
        "tool-80", "Chatbase", "Business",
        "Build, train, and embed custom ChatGPT-style support agents on your company or department documents in under 5 minutes.",
        "Free Tier Available", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Upload the academic department handbook and embed an FAQ chatbot widget onto the department website.",
        "https://www.chatbase.co"
    ),

    # ─────────────────────────────────────────────────────────────
    # 8. ENGINEERING, IOT & SCIENTIFIC AI (7 tools)
    # ─────────────────────────────────────────────────────────────
    (
        "tool-81", "RDKit & OpenMM", "Engineering",
        "Collection of cheminformatics and molecular mechanics tools for processing molecular SMILES, conformer generation, and physical simulation.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Compute molecular descriptors, Lipinski Rule of Five parameters, and generate 2D chemical structure diagrams.",
        "https://www.rdkit.org"
    ),
    (
        "tool-82", "AlphaFold (EBI/DeepMind)", "Engineering",
        "Breakthrough artificial intelligence system predicting 3D structures of proteins from their amino acid sequences with atomic accuracy.",
        "Free Academic", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Fetch predicted pLDDT confidence scores and structure coordinates for a target enzyme from the AlphaFold Database.",
        "https://alphafold.ebi.ac.uk"
    ),
    (
        "tool-83", "Edge Impulse", "Engineering",
        "Leading development platform for embedded machine learning (TinyML), enabling developers to train and deploy models to microcontrollers.",
        "Free Community Edition", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Collect accelerometer data from a smartphone sensor and train an on-device anomaly detection model.",
        "https://www.edgeimpulse.com"
    ),
    (
        "tool-84", "TensorFlow Lite & Micro", "Engineering",
        "Framework for running machine learning models on mobile, edge devices, and embedded microcontrollers (ARM Cortex-M).",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Quantize a trained model to INT8 precision and benchmark latency on an edge processor.",
        "https://www.tensorflow.org/lite"
    ),
    (
        "tool-85", "OpenMV", "Engineering",
        "Low-power Python-programmable microcontroller vision camera platform for machine vision and real-time edge AI object tracking.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Deploy a lightweight face detection or color blob tracking script on an OpenMV Cam board.",
        "https://openmv.io"
    ),
    (
        "tool-86", "ONNX Runtime", "Engineering",
        "High-performance inference engine for accelerating machine learning models across hardware platforms, GPUs, NPUs, and CPUs.",
        "Free Open Source", "Open Source - Permitted", "Approved for Educational Use",
        "Export a PyTorch vision model to ONNX format and run optimized CPU inference with INT8 quantization.",
        "https://onnxruntime.ai"
    ),
    (
        "tool-87", "Ansys SimAI", "Engineering",
        "Physics-informed artificial intelligence simulation platform that evaluates complex aerodynamic and thermal designs in minutes instead of days.",
        "Academic Partnership", "Approved for Educational Use", "Reviewed and Approved for Pilot",
        "Evaluate computational fluid dynamics (CFD) pressure distributions using a trained physics-informed surrogate model.",
        "https://www.ansys.com"
    ),
]


def run():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("=" * 65)
    print("Populating Exhaustive AI Tool Library (87 Industry-Grade Tools)...")
    print("=" * 65)

    upserted = 0
    for t in EXHAUSTIVE_TOOLS:
        tid, name, cat, desc, tier, lic, priv, prac, doc_url = t
        cur.execute("""
            INSERT INTO tool_catalog (
                id, name, category, description, access_tier, license_status,
                privacy_review_status, suggested_practice, documentation_url, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'published')
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                category = excluded.category,
                description = excluded.description,
                access_tier = excluded.access_tier,
                license_status = excluded.license_status,
                privacy_review_status = excluded.privacy_review_status,
                suggested_practice = excluded.suggested_practice,
                documentation_url = excluded.documentation_url,
                status = excluded.status
        """, (tid, name, cat, desc, tier, lic, priv, prac, doc_url))
        upserted += 1

    conn.commit()

    # Query counts by category
    cur.execute("SELECT category, COUNT(*) FROM tool_catalog GROUP BY category ORDER BY COUNT(*) DESC")
    breakdown = cur.fetchall()

    conn.close()

    print(f"✅ Successfully seeded/updated {upserted} tools into database!")
    print("\nTool count by category:")
    for cat, count in breakdown:
        print(f"  • {cat:15s}: {count:2d} tools")


if __name__ == "__main__":
    run()
