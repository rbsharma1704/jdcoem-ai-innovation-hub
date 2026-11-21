"""
Automated Track Competency Assessment Router.
Generates automated in-browser competency quizzes per module, evaluates submissions,
calculates objective mastery, and unlocks verified badges directly into the Skill Passport.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Module, StudentModuleProgress, ToolUseEvidence, User
from app.security import get_current_user

router = APIRouter(prefix="/api/v1/assessments", tags=["Automated Competency Assessments"])

# Curated question banks mapped by module category / code
DEFAULT_QUESTIONS_BY_STAGE = {
    "SWE": [
        {
            "id": "q1",
            "question": "When refactoring code with GitHub Copilot Chat '@workspace', what is the primary benefit of Abstract Syntax Tree (AST) indexing over basic regex search?",
            "options": [
                "It enables semantic symbol resolution across imported modules rather than raw keyword matches.",
                "It automatically compiles the code into binary assembly.",
                "It hides private keys and secrets from the context window.",
                "It replaces the need for any unit test assertions."
            ],
            "correct_index": 0,
            "explanation": "AST indexing parses language tokens into a structural tree, allowing semantic resolution across callers, callees, and interfaces."
        },
        {
            "id": "q2",
            "question": "In Test-Driven Development (TDD) using pytest, which fixture scope should be used for expensive database schema setups that must persist across all tests in a module?",
            "options": [
                "scope='function'",
                "scope='module'",
                "scope='session'",
                "scope='class'"
            ],
            "correct_index": 1,
            "explanation": "scope='module' runs the fixture once per test file/module, caching expensive database setups while isolating test suites."
        },
        {
            "id": "q3",
            "question": "To satisfy OWASP LLM-01 (Prompt Injection Prevention) when building an agent with external tool execution, which pattern is mandatory?",
            "options": [
                "Allowing the model to execute raw shell strings directly without sandboxing.",
                "Human-in-the-Loop (HITL) approval gates and strictly typed function parameter schemas.",
                "Increasing the temperature parameter to 1.0.",
                "Disabling logging to save disk space."
            ],
            "correct_index": 1,
            "explanation": "HITL approval gates and typed schema validation prevent prompt injections from triggering malicious unreviewed side effects."
        }
    ],
    "DAML": [
        {
            "id": "q1",
            "question": "What is the key advantage of Low-Rank Adaptation (LoRA) over full parameter fine-tuning of an LLM?",
            "options": [
                "It freezes base weights and trains lightweight rank-decomposition matrices, cutting GPU memory by up to 80%.",
                "It removes all attention heads from the transformer.",
                "It prevents the model from generating any text.",
                "It requires training from scratch with 1 trillion tokens."
            ],
            "correct_index": 0,
            "explanation": "LoRA freezes the foundational model and only trains adapter matrices $W = W_0 + B \\times A$, drastically reducing VRAM requirements."
        },
        {
            "id": "q2",
            "question": "When evaluating explainability with SHAP (SHapley Additive exPlanations), a positive SHAP value for a feature indicates that:",
            "options": [
                "The feature increased the model's prediction relative to the base value.",
                "The feature was missing and imputed with the median.",
                "The feature contains high multicollinearity.",
                "The feature caused a division by zero error."
            ],
            "correct_index": 0,
            "explanation": "SHAP values attribute additive contributions; a positive value pushes the model output higher than the expected baseline."
        },
        {
            "id": "q3",
            "question": "In Retrieval-Augmented Generation (RAG), which metric evaluates whether the retrieved documents were actually relevant to the user query?",
            "options": [
                "Context Recall and Precision",
                "Perplexity score of the tokenizer",
                "Baud rate of the serial bus",
                "Floating point operations per second (FLOPS)"
            ],
            "correct_index": 0,
            "explanation": "Context Precision and Context Recall evaluate the quality of the retriever before text generation occurs."
        }
    ],
    "AGENTS": [
        {
            "id": "q1",
            "question": "In multi-agent frameworks like CrewAI or AutoGen, what is the primary role of the 'Router/Manager' agent pattern?",
            "options": [
                "It delegates user requests to specialized sub-agents based on their personas and aggregates their intermediate outputs.",
                "It compiles Python source code into native machine assembly.",
                "It deletes all execution logs after every turn to save memory.",
                "It prevents agents from executing external API calls."
            ],
            "correct_index": 0,
            "explanation": "Router/Manager agents orchestrate multi-agent workflows by breaking broad goals into specialized sub-tasks and delegating them to expert personas."
        },
        {
            "id": "q2",
            "question": "Which mechanism ensures deterministic, schema-safe tool calling in LLM agent workflows?",
            "options": [
                "Structured function calling with strict Pydantic / JSON Schema validation.",
                "Prompting the model in freeform conversational text without typing.",
                "Increasing the temperature parameter to 1.5.",
                "Disabling HTTP response validation."
            ],
            "correct_index": 0,
            "explanation": "Structured tool calling backed by JSON schema/Pydantic validation guarantees that parameters conform to expected types before execution."
        },
        {
            "id": "q3",
            "question": "In production agent observability (e.g. LangSmith, LangFuse), what distinguishes a 'Trace' from a 'Span'?",
            "options": [
                "A Trace represents the end-to-end request lifecycle, while a Span represents an individual sub-step or tool call within it.",
                "A Trace is an image and a Span is a text document.",
                "A Trace only runs on CPU while a Span executes on GPU.",
                "There is no architectural difference between them."
            ],
            "correct_index": 0,
            "explanation": "OpenTelemetry standards define a Trace as the entire invocation journey, composed of child Spans representing discrete operations."
        }
    ],
    "ENG": [
        {
            "id": "q1",
            "question": "When optimizing a deep learning model for microcontroller deployment (TinyML) using TensorFlow Lite Micro, which technique converts 32-bit floating point weights into 8-bit integers?",
            "options": [
                "Post-Training Quantization (PTQ) or Quantization-Aware Training (QAT).",
                "Overclocking the microcontroller clock frequency.",
                "Increasing the hidden layer dimensions by 4x.",
                "Converting the weights into an audio stream."
            ],
            "correct_index": 0,
            "explanation": "INT8 quantization compresses neural network models by up to 75% and accelerates integer arithmetic on low-power edge microcontrollers."
        },
        {
            "id": "q2",
            "question": "In generative design and topology optimization for mechanical components, what is the primary computational objective?",
            "options": [
                "Maximizing structural stiffness while minimizing material mass and volume under given boundary load constraints.",
                "Maximizing the raw physical weight of the manufactured part.",
                "Removing all CAD constraints and safety factors.",
                "Converting the 3D model into an MP3 audio file."
            ],
            "correct_index": 0,
            "explanation": "Topology optimization algorithms iteratively redistribute material within a design space to achieve maximum stiffness under load."
        },
        {
            "id": "q3",
            "question": "When deploying computer vision models (e.g. YOLOv8) on edge gateways for real-time manufacturing defect inspection, which metric measures throughput?",
            "options": [
                "Frames Per Second (FPS) and end-to-end inference latency in milliseconds.",
                "The RGB color code of the gateway aluminum enclosure.",
                "The number of pixels in the camera brand logo.",
                "The filesystem cluster block size."
            ],
            "correct_index": 0,
            "explanation": "Automated visual inspection requires high FPS (>30-60 FPS) and sub-50ms latency to detect and divert defective units on high-speed industrial assembly lines."
        }
    ],
    "BIZ": [
        {
            "id": "q1",
            "question": "When conducting AI-assisted market sizing for an early-stage venture, what do the acronyms TAM, SAM, and SOM represent?",
            "options": [
                "Total Addressable Market, Serviceable Addressable Market, and Serviceable Obtainable Market.",
                "Technical Architecture Metric, Software Automation Module, and System Output Model.",
                "Time-Averaged Measurement, Serial Access Memory, and Synchronous Operation Mode.",
                "Tax Assessment Method, Standard Accounting Metric, and Sales Order Management."
            ],
            "correct_index": 0,
            "explanation": "TAM represents global market demand, SAM is the target segment within reach, and SOM is the realistic share captured by the business."
        },
        {
            "id": "q2",
            "question": "In unit economics analysis for AI SaaS products, what ratio of Customer Lifetime Value (LTV) to Customer Acquisition Cost (CAC) is considered healthy for sustainable scale?",
            "options": [
                "LTV : CAC >= 3 : 1 with a CAC payback period under 12 months.",
                "LTV : CAC <= 0.5 : 1 (spending twice what customers pay over their lifetime).",
                "LTV must always equal zero.",
                "CAC should be 100 times greater than LTV."
            ],
            "correct_index": 0,
            "explanation": "An LTV:CAC ratio of 3:1 or higher ensures that customer revenue comfortably amortizes acquisition, cloud infrastructure, and operational costs."
        },
        {
            "id": "q3",
            "question": "In AI-driven dynamic pricing algorithms, what economic principle measures the percentage change in quantity demanded resulting from a percentage change in price?",
            "options": [
                "Price Elasticity of Demand.",
                "Marginal Cloud Compute Cost.",
                "Gross Domestic Product (GDP).",
                "Compound Annual Growth Rate (CAGR)."
            ],
            "correct_index": 0,
            "explanation": "Price elasticity of demand determines whether raising or lowering pricing optimizes overall gross revenue based on consumer price sensitivity."
        }
    ],
    "MEDIA": [
        {
            "id": "q1",
            "question": "In generative UI/UX workflows, what is the role of 'Design Tokens' when translating AI-synthesized wireframes into production web code?",
            "options": [
                "They define atomic design variables (colors, typography, spacing, border radii) that maintain brand consistency across platforms.",
                "They act as cryptocurrency tokens for purchasing graphics.",
                "They compress video files into ZIP archives.",
                "They replace all CSS stylesheets with raw pixel bitmaps."
            ],
            "correct_index": 0,
            "explanation": "Design tokens are platform-agnostic design decisions (e.g., --color-primary, --space-4) that sync design tools (Figma) with frontend codebases."
        },
        {
            "id": "q2",
            "question": "When generating cinematic video with diffusion-based AI video generators (e.g. Runway, Sora, Luma), what technique maintains consistent subject identity across shots?",
            "options": [
                "Conditioning on reference image embeddings (IP-Adapter) and keyframe motion control.",
                "Generating completely random seeds for every single frame.",
                "Increasing the frame rate to 1000 FPS without conditioning.",
                "Lowering the resolution to 16x16 pixels."
            ],
            "correct_index": 0,
            "explanation": "IP-Adapters and reference-conditioned embeddings preserve character facial features, styling, and clothing across varied camera angles and movements."
        },
        {
            "id": "q3",
            "question": "Under commercial copyright regulations for AI-generated visual media, what is a crucial requirement for institutional and enterprise campaigns?",
            "options": [
                "Verifying that commercial generation models were trained on licensed datasets and documenting significant human creative authorship.",
                "Assuming all internet images are in the public domain without licensing.",
                "Watermarking the image with competitor logos.",
                "Removing all artist attribution from the contract."
            ],
            "correct_index": 0,
            "explanation": "Commercial copyright protection and legal indemnity require models trained on lawful assets and substantial human editorial intervention."
        }
    ],
    "GENERIC": [
        {
            "id": "q1",
            "question": "In production AI systems, what is the primary role of an observability proxy like LangSmith or Helicone?",
            "options": [
                "Tracking token expenditures, latency distribution, and execution traces across LLM calls.",
                "Hosting static HTML webpages.",
                "Replacing the GPU hardware entirely.",
                "Generating random marketing images."
            ],
            "correct_index": 0,
            "explanation": "LLMOps observability platforms trace spans, record latency, capture errors, and monitor token economics in real-time."
        },
        {
            "id": "q2",
            "question": "Which of the following describes the ReAct (Reason + Act) agent loop pattern?",
            "options": [
                "The model interleaves Thought, Action (Tool Call), and Observation steps until a final answer is reached.",
                "The model runs an infinite while loop without stopping.",
                "The model refuses all user prompts.",
                "The model only generates static SQL queries."
            ],
            "correct_index": 0,
            "explanation": "ReAct combines verbal reasoning with external tool calls, observing results dynamically to inform subsequent reasoning steps."
        },
        {
            "id": "q3",
            "question": "Under the Indian Digital Personal Data Protection (DPDP) Act, what is required before processing user data with third-party cloud AI APIs?",
            "options": [
                "Explicit consent, purpose limitation, and strict data minimization measures.",
                "No precautions are needed.",
                "Selling the user data to advertisers immediately.",
                "Publishing the user's password publicly."
            ],
            "correct_index": 0,
            "explanation": "DPDP requires clear consent notice, specified purpose limitation, data minimization, and reasonable security safeguards."
        }
    ]
}


class QuizSubmission(BaseModel):
    answers: Dict[str, Any]  # question_id -> selected_index or option string


def _get_track_category(mod: Module) -> str:
    """Resolves module to its designated track question bank category."""
    code = (mod.code or "").upper()
    track_id = (mod.track_id or "").lower()

    if "SWE" in code or "trk-01" in track_id:
        return "SWE"
    elif "DA" in code or "DAML" in code or "trk-02" in track_id:
        return "DAML"
    elif "AGN" in code or "AGENT" in code or "trk-03" in track_id:
        return "AGENTS"
    elif "ENG" in code or "trk-04" in track_id:
        return "ENG"
    elif "BIZ" in code or "trk-05" in track_id:
        return "BIZ"
    elif "MED" in code or "MEDIA" in code or "trk-06" in track_id:
        return "MEDIA"
    return "GENERIC"


@router.get("/modules/{module_id}/quiz")
def get_module_quiz(module_id: str, db: Session = Depends(get_db)):
    """Returns the competency quiz questions for the specified module (without correct answers)."""
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    category = _get_track_category(mod)
    raw_questions = DEFAULT_QUESTIONS_BY_STAGE.get(category, DEFAULT_QUESTIONS_BY_STAGE["GENERIC"])

    # Return questions sanitized of correct_index
    sanitized = [
        {
            "id": q["id"],
            "question": q["question"],
            "options": q["options"]
        }
        for q in raw_questions
    ]

    return {
        "data": {
            "module_id": mod.id,
            "module_code": mod.code,
            "module_title": mod.title,
            "passing_score_percent": 80,
            "questions": sanitized
        }
    }


@router.post("/modules/{module_id}/quiz-submit")
def submit_module_quiz(
    module_id: str,
    payload: QuizSubmission,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Evaluates student quiz answers. If score >= 80%, marks module as verified and records in Skill Passport.
    """
    mod = db.query(Module).filter(Module.id == module_id).first()
    if not mod:
        raise HTTPException(status_code=404, detail="Module not found")

    category = _get_track_category(mod)
    master_questions = DEFAULT_QUESTIONS_BY_STAGE.get(category, DEFAULT_QUESTIONS_BY_STAGE["GENERIC"])

    total = len(master_questions)
    correct_count = 0
    feedback = []

    for q in master_questions:
        user_choice = payload.answers.get(q["id"])
        correct_idx = q["correct_index"]
        correct_text = q["options"][correct_idx]
        
        is_correct = False
        if isinstance(user_choice, int):
            is_correct = (user_choice == correct_idx)
        elif isinstance(user_choice, str):
            is_correct = (user_choice.strip() == correct_text.strip() or user_choice.strip() == str(correct_idx))

        if is_correct:
            correct_count += 1

        feedback.append({
            "question_id": q["id"],
            "question": q["question"],
            "your_choice": user_choice,
            "correct_choice": correct_idx,
            "is_correct": is_correct,
            "explanation": q["explanation"]
        })

    score_percent = round((correct_count / total) * 100)
    passed = score_percent >= 80

    # If passed, update StudentModuleProgress & SkillPassport
    if passed:
        now = datetime.utcnow()
        prog = db.query(StudentModuleProgress).filter(
            StudentModuleProgress.student_id == current_user.id,
            StudentModuleProgress.module_id == module_id
        ).first()

        if not prog:
            prog = StudentModuleProgress(
                student_id=current_user.id,
                module_id=module_id,
                status="completed",
                progress_percent=100,
                evidence_notes=f"Automated Competency Quiz Passed ({score_percent}%) on {now.strftime('%d %b %Y')}",
                completed_at=now
            )
            db.add(prog)
        else:
            prog.status = "completed"
            prog.progress_percent = 100
            prog.evidence_notes = f"Automated Competency Quiz Passed ({score_percent}%) on {now.strftime('%d %b %Y')}"
            prog.completed_at = now

        # Record verified evidence in Skill Passport
        evidence = ToolUseEvidence(
            student_id=current_user.id,
            tool_id="tool-01",
            activity_description=f"[{mod.code}: {mod.title}] Automated Competency Examination ({score_percent}% Score)",
            artifact_ref="https://jdcoem.ac.in/verify/quiz/" + mod.code,
            proficiency_level="faculty_verified",
            verified_at=now
        )
        db.add(evidence)
        db.commit()

    next_mod = None
    if passed:
        next_mod = db.query(Module).filter(
            Module.track_id == mod.track_id,
            Module.display_order > mod.display_order,
            Module.status == "published"
        ).order_by(Module.display_order).first()

    return {
        "message": f"Quiz Completed! Score: {score_percent}% ({'PASSED & VERIFIED' if passed else 'NEEDS RETAKE - Pass mark is 80%'})",
        "data": {
            "score_percent": score_percent,
            "correct_count": correct_count,
            "total_questions": total,
            "passed": passed,
            "feedback": feedback,
            "next_milestone_unlocked": {
                "module_id": next_mod.id,
                "code": next_mod.code,
                "title": next_mod.title
            } if next_mod else None
        }
    }
