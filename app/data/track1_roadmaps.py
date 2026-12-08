"""
Track 1 (AI-assisted Software Development) Comprehensive Novice-to-Expert Roadmaps.
Contains starter code, guided hands-on lab sessions, copy-paste prompt recipes,
and proof-of-work submission criteria for mod-swe-01 through mod-swe-06.
"""

TRACK1_ROADMAPS = {
    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 1: NOVICE
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-01": {
        "overview_goal": "Use Cursor / Codeium as your AI co-pilot to navigate real codebases, spot floating-point and null-safety bugs, and ship a refactored service — without starting from a blank file.",
        "student_friendly_title": "Your AI Coding Co-Pilot — Fix Real Bugs 3x Faster",
        "difficulty_level": "Novice (Basic Python required)",
        "estimated_time": "5–7 Hours (Self-paced)",
        "industry_skills_taught": [
            "Semantic codebase navigation with @codebase / AST indexing",
            "Context budgeting: pass failing tests + types, not entire repos",
            "Inline vs Composer diff review and accepting AI suggestions safely",
            "Spotting AI hallucinations: deprecated APIs, floating-point rounding bugs"
        ],
        "mandatory_tools": [
            {"name": "Cursor IDE", "tier": "Free Tier", "url": "https://www.cursor.com", "purpose": "AI-first code editor with AST @codebase indexing and Cmd+K inline editing"},
            {"name": "Codeium for VS Code", "tier": "100% Free", "url": "https://codeium.com", "purpose": "Alternative free AI pair programming extension with Windsurf/Chat capability"}
        ],
        "curated_resources": [
            {"type": "video", "title": "Cursor AI for Beginners (Full Tutorial)", "url": "https://www.youtube.com/watch?v=yk9lXobJ95E", "source": "YouTube"},
            {"type": "docs", "title": "Cursor @codebase Indexing Docs", "url": "https://docs.cursor.com/context/codebase-indexing", "source": "Cursor Docs"},
            {"type": "docs", "title": "Microsoft Learn: GitHub Copilot Fundamentals", "url": "https://learn.microsoft.com/en-us/training/modules/introduction-to-github-copilot/", "source": "Microsoft Learn"},
            {"type": "cheatsheet", "title": "Python Decimal Module — Monetary Precision", "url": "https://docs.python.org/3/library/decimal.html", "source": "Python Docs"}
        ],
        "starter_code": {
            "filename": "order_pricing_service.py",
            "description": "Order pricing service with 3 intentional bugs: floating-point precision, null-crash on missing key, and case-sensitive discount code.",
            "code": '''"""
Order Pricing & Tax Calculation Service (JDCOEM E-Commerce Lab)
Contains intentional edge-case bugs: floating-point rounding, missing null check,
and unhandled currency format.
"""
from typing import List, Dict, Any, Optional

def calculate_order_total(
    items: List[Dict[str, Any]],
    discount_code: Optional[str] = None,
    tax_rate: float = 0.18
) -> Dict[str, Any]:
    subtotal = 0.0
    for item in items:
        # BUG 1: Crashes with KeyError if 'price' or 'qty' is missing
        subtotal += item["price"] * item["qty"]

    # BUG 2: Fragile discount logic — case-sensitive, crashes on unknown codes
    discount_amount = 0.0
    if discount_code == "DIWALI50":
        discount_amount = subtotal * 0.50
    elif discount_code == "WELCOME10":
        discount_amount = subtotal * 0.10

    discounted_subtotal = subtotal - discount_amount

    # BUG 3: IEEE-754 floating point: 19.99 * 0.18 == 3.5982000000000004
    tax_amount = discounted_subtotal * tax_rate
    final_total = discounted_subtotal + tax_amount

    return {
        "subtotal": subtotal,
        "discount_applied": discount_amount,
        "tax": tax_amount,
        "final_total": final_total
    }

if __name__ == "__main__":
    test_cart = [
        {"id": "item_1", "name": "Arduino Starter Kit", "price": 1499.99, "qty": 2},
        {"id": "item_2", "name": "USB-C Cable", "price": 299.50, "qty": 1}
    ]
    # Try lowercase — discount won't apply (BUG 2)
    print(calculate_order_total(test_cart, discount_code="diwali50"))
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — AI Pair-Programming Concepts",
                "duration": "2.0 Hours",
                "concepts": [
                    "What is AST (Abstract Syntax Tree) indexing and why @codebase beats Ctrl+F",
                    "Context window budgeting: pass failing tests + type signatures, not full files",
                    "Inline autocomplete vs Composer/Chat multi-file diffs — when to use each",
                    "How to review a green/red diff before hitting Accept (critical skill!)"
                ],
                "why_it_matters": "Students who blindly paste ChatGPT output fail tech interviews. Real engineers use AI to understand existing code first, then ask targeted refactoring questions.",
                "study_tasks": [
                    "Watch: 'Cursor AI for Beginners (Full Tutorial)' on YouTube",
                    "Read: Cursor @codebase Indexing Docs (5 min read)",
                    "Read: Microsoft Learn 'Introduction to GitHub Copilot'"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Fix the Buggy Pricing Service",
                "duration": "2.5 Hours",
                "recommended_tools": ["Cursor IDE", "Codeium in VS Code"],
                "prompt_recipes": [
                    {
                        "tool": "Cursor / Codeium (Cmd+K)",
                        "title": "Step 1: Run & Observe the Bug First",
                        "prompt": "Open order_pricing_service.py and run it in terminal: python order_pricing_service.py\nObserve: 'diwali50' lowercase does NOT apply the 50% discount! That is Bug #2."
                    },
                    {
                        "tool": "Cursor Composer / Cmd+K",
                        "title": "Step 2: Paste This Exact Prompt to Fix All 3 Bugs",
                        "prompt": "Refactor this function to be robust and production-ready:\n1. Handle missing/null keys gracefully using dict.get() with default values (fix KeyError crash).\n2. Make discount code checking case-insensitive using .upper() or .casefold().\n3. Fix floating-point precision by wrapping all monetary values with round(..., 2).\n4. Add clean Python type annotations and a one-line docstring.\nDo NOT add any external dependencies beyond the Python standard library."
                    },
                    {
                        "tool": "Cursor / VS Code",
                        "title": "Step 3: Inspect the Diff — Catch AI Mistakes",
                        "prompt": "Review the green/red diff the AI proposed:\n- Did it use round() on EVERY monetary output field?\n- Did it use dict.get() correctly with a default of 0?\n- Did it add any imports you didn't ask for?\nAccept (Cmd+Enter) only after you personally verify all 3 fixes are correct."
                    },
                    {
                        "tool": "Terminal",
                        "title": "Step 4: Edge Case Test — Make Sure It Won't Crash",
                        "prompt": "Add this test at the bottom of the file and run it:\n\nempty_item = [{\"id\": \"item_3\", \"qty\": 1}]  # Missing 'price' key!\nprint(calculate_order_total(empty_item, discount_code=\"DIWALI50\"))\n\nExpected: Should NOT crash. Should return 0.0 subtotal gracefully."
                    }
                ],
                "hallucination_traps": [
                    "AI sometimes uses Decimal() everywhere instead of simple round() — overkill for this lab, creates import dependency",
                    "AI may not apply case-insensitivity to ALL discount codes — manually check the elif branch too",
                    "AI sometimes adds unnecessary try/except blocks that swallow real errors silently"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — Push Fixed Service to GitHub",
                "duration": "1.5 Hours",
                "project_brief": "Push your refactored order_pricing_service.py to a public GitHub repository. The file must handle all 3 bugs and include at least 1 comment explaining why floating-point arithmetic causes financial bugs.",
                "definition_of_done": [
                    "Running python order_pricing_service.py with 'diwali50' (lowercase) correctly applies 50% discount",
                    "Running with a missing 'price' key does NOT raise KeyError — returns 0.0 subtotal",
                    "All monetary output values are rounded to exactly 2 decimal places",
                    "Public GitHub repository URL exists with the fixed file"
                ],
                "expected_artifacts": ["GitHub repository URL", "Prompt log (copy-paste the prompt you used)", "Screenshot of terminal output with the edge-case test"],
                "target_metric": "Zero crashes + correct discount + 2-decimal rounding"
            },
            "phase_4": {
                "title": "🎓 Submit Proof & Unlock Exam",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "AI Tool Used: Cursor or Codeium (state which one)",
                    "Prompt Log: Paste the exact prompt you submitted to the AI",
                    "GitHub Repository URL with refactored order_pricing_service.py",
                    "Reflection (3–5 sentences): How does IEEE-754 floating point cause bugs in financial software? How did your fix address it?"
                ],
                "mock_viva_questions": [
                    "Show me one line in the AI's suggestion that was subtly wrong and how you caught it.",
                    "Why does 19.99 * 0.18 not equal exactly 3.5982 in Python? What's the root cause?",
                    "When would you use Python's decimal.Decimal module instead of round()?"
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 2: ADVANCED BEGINNER
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-02": {
        "overview_goal": "Write a comprehensive pytest test suite with parameterized boundary tests, mocking, and ≥90% code coverage for a real campus grading service — using AI to generate tests then fixing what AI misses.",
        "student_friendly_title": "Writing Bug-Free Code — TDD & AI-Generated Tests with Pytest",
        "difficulty_level": "Advanced Beginner",
        "estimated_time": "6–8 Hours",
        "industry_skills_taught": [
            "Test-Driven Development (TDD) workflow: write test → see it fail → write code → see it pass",
            "Pytest parameterization (@pytest.mark.parametrize) for boundary value testing",
            "Mocking external services with unittest.mock.patch",
            "Code coverage reports with pytest-cov (target ≥90%)"
        ],
        "mandatory_tools": [
            {"name": "Cursor Composer", "tier": "Free Tier", "url": "https://www.cursor.com", "purpose": "Multi-file AI code generation for test suites and implementation sync"},
            {"name": "Pytest & pytest-cov", "tier": "Free / Open Source", "url": "https://docs.pytest.org", "purpose": "Industry standard Python test runner and coverage measurement framework"}
        ],
        "curated_resources": [
            {"type": "video", "title": "Python Testing with Pytest — Full Tutorial", "url": "https://www.youtube.com/watch?v=cHYq1MRoyI0", "source": "YouTube"},
            {"type": "docs", "title": "Pytest Official Docs — Parametrize", "url": "https://docs.pytest.org/en/stable/how-to/parametrize.html", "source": "Pytest Docs"},
            {"type": "docs", "title": "NPTEL: Software Engineering & Testing (IIT Kharagpur)", "url": "https://nptel.ac.in/courses/106105182", "source": "NPTEL / IIT"},
            {"type": "cheatsheet", "title": "unittest.mock Cheatsheet", "url": "https://docs.python.org/3/library/unittest.mock.html", "source": "Python Docs"}
        ],
        "starter_code": {
            "filename": "student_grade_service.py",
            "description": "JDCOEM CIE marks calculation service. Fully working — your job is to write the TESTS, not fix the code.",
            "code": '''"""
Student Continuous Internal Evaluation (CIE) Mark Service
JDCOEM — Calculates semester grade and exam eligibility.
"""
from typing import Dict, Any

class GradeComputationError(Exception):
    pass

def compute_student_cie_result(
    theory_marks: float,
    lab_marks: float,
    attendance_pct: float
) -> Dict[str, Any]:
    """Compute CIE result, grade, and exam eligibility for a student."""
    if not (0.0 <= theory_marks <= 60.0):
        raise GradeComputationError("Theory marks must be between 0 and 60")
    if not (0.0 <= lab_marks <= 40.0):
        raise GradeComputationError("Lab marks must be between 0 and 40")
    if not (0.0 <= attendance_pct <= 100.0):
        raise GradeComputationError("Attendance percentage must be between 0 and 100")

    total_marks = theory_marks + lab_marks
    is_eligible_for_exam = attendance_pct >= 75.0

    grade = "F"
    if is_eligible_for_exam:
        if total_marks >= 80: grade = "A+"
        elif total_marks >= 70: grade = "A"
        elif total_marks >= 60: grade = "B"
        elif total_marks >= 50: grade = "C"
        elif total_marks >= 40: grade = "P"

    return {
        "total_cie_marks": round(total_marks, 2),
        "attendance_pct": attendance_pct,
        "is_eligible": is_eligible_for_exam,
        "grade": grade,
        "status": "PASS" if grade != "F" else "FAIL"
    }
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — Why Tests Save Your Career",
                "duration": "2.0 Hours",
                "concepts": [
                    "TDD cycle: Red (failing test) → Green (write code) → Refactor",
                    "Boundary Value Analysis: test at 74.9%, 75.0%, 75.1% attendance — not random numbers",
                    "Branch coverage vs line coverage: 90% line coverage can still miss critical else-branches",
                    "Pytest fixtures and @pytest.mark.parametrize for clean test tables"
                ],
                "why_it_matters": "AI loves writing tautological tests that mock away the real bug. Knowing boundary testing separates production engineers from script writers.",
                "study_tasks": [
                    "Watch: 'Python Testing with Pytest — Full Tutorial' on YouTube",
                    "Install pytest: pip install pytest pytest-cov",
                    "Read the NPTEL Software Engineering module on test strategies (30 min)"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Generate & Harden the Test Suite",
                "duration": "3.0 Hours",
                "recommended_tools": ["Cursor Composer", "GitHub Copilot Chat"],
                "prompt_recipes": [
                    {
                        "tool": "Cursor Composer / Copilot Chat",
                        "title": "Step 1: Generate Full Test Suite",
                        "prompt": "Generate a comprehensive pytest test suite for compute_student_cie_result in student_grade_service.py:\n1. Use @pytest.mark.parametrize to test all 5 grade bands (A+, A, B, C, P) with valid inputs.\n2. Test attendance boundary: 75.0% → eligible, 74.9% → NOT eligible (grade must be 'F').\n3. Test that a student with 90/100 marks but 60% attendance gets grade 'F' and status 'FAIL'.\n4. Use pytest.raises(GradeComputationError) for: theory_marks=-1, theory_marks=61, lab_marks=41.\n5. Test exact boundary values: theory_marks=0, theory_marks=60, lab_marks=0, lab_marks=40.\nOutput ONLY the test file contents, no explanations."
                    },
                    {
                        "tool": "Terminal",
                        "title": "Step 2: Run Tests & Check Coverage",
                        "prompt": "Run in terminal:\npytest tests/test_student_grade_service.py -v --cov=. --cov-report=term-missing\n\nYou need:\n- All tests PASSING (green)\n- Coverage >= 90%\nIf coverage < 90%, look at the 'Missing' column and add a test for that line."
                    },
                    {
                        "tool": "Cursor / Manual Fix",
                        "title": "Step 3: Find the Gap AI Always Misses",
                        "prompt": "AI-generated tests almost always miss this case:\nWhat happens when theory=55, lab=35, attendance=75.0 exactly?\nAdd this parametrized case manually and explain in a comment why 75.0 is the exact threshold."
                    }
                ],
                "hallucination_traps": [
                    "AI generates tests that import from wrong path — check your import statement matches your file location",
                    "AI sometimes writes assertions like assert result == True instead of assert result is True",
                    "AI often forgets the 'attendance < 75% → grade F regardless of marks' edge case — add it manually"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — Test Suite + Coverage Report",
                "duration": "2.0 Hours",
                "project_brief": "Push both student_grade_service.py and tests/test_student_grade_service.py to GitHub. Must show ≥90% pytest-cov coverage and all tests green.",
                "definition_of_done": [
                    "All pytest tests pass (exit code 0)",
                    "Coverage report shows ≥90% for student_grade_service.py",
                    "At least one test covers the 74.9% attendance boundary (grade='F')",
                    "GitHub repository URL accessible publicly"
                ],
                "expected_artifacts": ["GitHub repo URL", "Terminal screenshot showing pytest -v + coverage ≥90%", "Prompt log showing AI prompt used"],
                "target_metric": "100% tests green + ≥90% branch coverage"
            },
            "phase_4": {
                "title": "🎓 Submit Proof & Unlock Exam",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repository URL containing both service and test files",
                    "Terminal screenshot showing pytest output: all tests PASSED + coverage ≥90%",
                    "Reflection: Describe 1 boundary case the AI missed and why it matters in the real grading system"
                ],
                "mock_viva_questions": [
                    "What is the difference between line coverage and branch coverage? Give an example from this module.",
                    "Why should a student with marks=90/100 but attendance=60% get grade 'F'? Walk me through the code path.",
                    "Show me the parametrize decorator in your test file and explain why it's better than copy-pasting 5 test functions."
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 3: INTERMEDIATE
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-03": {
        "overview_goal": "Build a fully functional, database-backed FastAPI microservice from a scaffold — adding SQLAlchemy persistence, Pydantic v2 validation, and paginated queries using AI-assisted development.",
        "student_friendly_title": "Building Production Backend APIs — FastAPI, Pydantic v2 & SQLAlchemy",
        "difficulty_level": "Intermediate",
        "estimated_time": "8–10 Hours",
        "industry_skills_taught": [
            "FastAPI route design: request → validation → service → DB → response",
            "Pydantic v2 @field_validator for enum-safe input validation",
            "SQLAlchemy 2.0 async session management and transactions",
            "OpenAPI / Swagger auto-documentation"
        ],
        "mandatory_tools": [
            {"name": "FastAPI & Uvicorn", "tier": "Free / Open Source", "url": "https://fastapi.tiangolo.com", "purpose": "High-performance Python web framework with auto OpenAPI 3.1 generation"},
            {"name": "SQLAlchemy 2.0", "tier": "Free / Open Source", "url": "https://www.sqlalchemy.org", "purpose": "Enterprise Python ORM and async SQL toolkit"},
            {"name": "Cursor Composer", "tier": "Free Tier", "url": "https://www.cursor.com", "purpose": "Generating database migrations and API endpoint contracts"}
        ],
        "curated_resources": [
            {"type": "video", "title": "FastAPI Full Course for Beginners", "url": "https://www.youtube.com/watch?v=0sOvCWFmrtA", "source": "YouTube"},
            {"type": "docs", "title": "FastAPI Official Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/", "source": "FastAPI Docs"},
            {"type": "docs", "title": "Pydantic v2 Validators Guide", "url": "https://docs.pydantic.dev/latest/concepts/validators/", "source": "Pydantic Docs"},
            {"type": "cheatsheet", "title": "SQLAlchemy 2.0 Quick Reference", "url": "https://docs.sqlalchemy.org/en/20/orm/quickstart.html", "source": "SQLAlchemy Docs"}
        ],
        "starter_code": {
            "filename": "main_scaffold.py",
            "description": "JDCOEM Campus Grievance API — currently uses in-memory mock. Your job: add SQLite persistence, proper validation, and pagination.",
            "code": '''"""
JDCOEM Campus Grievance API Scaffold
Currently broken: Missing input validation, unhandled exceptions, and no DB.
Your job: Expand this into a complete production microservice.
"""
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional

app = FastAPI(title="Campus Grievance Redressal API", version="1.0.0")

class GrievanceCreate(BaseModel):
    student_roll: str = Field(..., pattern=r"^[A-Z0-9]{8,12}$")
    # TODO: Add @field_validator to restrict to valid categories
    category: str  # Should be: ACADEMIC, HOSTEL, INFRASTRUCTURE, EXAMINATION
    description: str = Field(..., min_length=15, max_length=1000)
    contact_email: EmailStr

class GrievanceResponse(BaseModel):
    id: str
    student_roll: str
    category: str
    description: str
    status: str = "PENDING"
    created_at: str

@app.post("/api/v1/grievances", response_model=GrievanceResponse,
          status_code=status.HTTP_201_CREATED)
async def create_grievance(payload: GrievanceCreate):
    # TODO: Replace mock with real SQLAlchemy DB insert
    return {
        "id": "GRV-001",
        "student_roll": payload.student_roll,
        "category": payload.category,
        "description": payload.description,
        "status": "PENDING",
        "created_at": "2026-01-01T10:00:00Z"
    }

@app.get("/api/v1/grievances")
async def list_grievances(
    category: Optional[str] = None,
    limit: int = 10,
    offset: int = 0
):
    # TODO: Replace with real paginated DB query
    return {"data": [], "total": 0}
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — FastAPI + Database Architecture",
                "duration": "2.5 Hours",
                "concepts": [
                    "FastAPI request lifecycle: Router → Pydantic validation → Dependency injection → Service → DB",
                    "SQLAlchemy 2.0: Session management, async_sessionmaker, and commit/rollback",
                    "Pydantic v2 @field_validator: how to restrict string fields to enum values",
                    "OpenAPI Swagger UI: auto-generated interactive docs at /docs"
                ],
                "why_it_matters": "Every production backend at Google, Flipkart, Swiggy uses these patterns. Knowing FastAPI + SQLAlchemy is a direct requirement in 70% of Python backend job descriptions.",
                "study_tasks": [
                    "Watch: 'FastAPI Full Course for Beginners' on YouTube (focus on DB sections)",
                    "Run the scaffold: uvicorn main_scaffold:app --reload → open http://127.0.0.1:8000/docs",
                    "Read: Pydantic v2 Validators Guide (15 min)"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Expand the Scaffold with AI",
                "duration": "4.0 Hours",
                "recommended_tools": ["Cursor Composer", "FastAPI Swagger UI"],
                "prompt_recipes": [
                    {
                        "tool": "Cursor Composer",
                        "title": "Step 1: Add SQLAlchemy Database Layer",
                        "prompt": "Expand main_scaffold.py into a complete FastAPI microservice:\n1. Add SQLite database with SQLAlchemy 2.0 ORM.\n   Model: Grievance(id=UUID, student_roll=str, category=str, description=str, status='PENDING', created_at=datetime)\n2. Create async database session dependency: async def get_db() -> AsyncSession\n3. Update POST /api/v1/grievances to INSERT into the DB and commit the transaction.\n4. Update GET /api/v1/grievances to SELECT with optional ?category= filter and ?limit=10&offset=0 pagination.\n5. Add Pydantic @field_validator on category to only allow: ACADEMIC, HOSTEL, EXAMINATION, INFRASTRUCTURE.\nKeep all existing routes. Add if __name__ == '__main__': uvicorn.run() at the bottom."
                    },
                    {
                        "tool": "Browser / Postman",
                        "title": "Step 2: Test Your API in Swagger UI",
                        "prompt": "Open http://127.0.0.1:8000/docs\n1. Use POST /api/v1/grievances to submit 3 different grievances (1 ACADEMIC, 1 HOSTEL, 1 EXAMINATION)\n2. Use GET /api/v1/grievances?category=ACADEMIC to verify filtering works\n3. Restart the server (Ctrl+C then uvicorn main_scaffold:app --reload) and check GET still returns data\n   (This proves DB persistence across restarts)"
                    },
                    {
                        "tool": "Cursor",
                        "title": "Step 3: Try to Break Validation",
                        "prompt": "In Swagger UI POST /api/v1/grievances, try these invalid inputs:\n1. student_roll = 'abc' (lowercase — should fail regex)\n2. category = 'PERSONAL' (not in allowed list — should fail validator)\n3. description = 'Short' (< 15 chars — should fail min_length)\nAll three MUST return HTTP 422 Unprocessable Entity. If they don't, ask AI to fix the validator."
                    }
                ],
                "hallucination_traps": [
                    "AI often uses SQLAlchemy 1.x syntax (session.query()) instead of 2.0 (select() statement) — check the version",
                    "AI sometimes forgets await before db.commit() in async functions — causes runtime errors",
                    "AI may generate synchronous def endpoints instead of async def — always use async for DB operations"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — Working API + Swagger Screenshot",
                "duration": "2.5 Hours",
                "project_brief": "Push the completed Grievance API to GitHub. Must have real SQLite persistence, Pydantic validation, and paginated GET endpoint.",
                "definition_of_done": [
                    "POST /api/v1/grievances creates real records (not mock GRV-001)",
                    "GET /api/v1/grievances?category=ACADEMIC returns only ACADEMIC grievances",
                    "Data persists after server restart (proves DB is working, not in-memory)",
                    "Swagger UI screenshot shows successful POST and GET with real IDs"
                ],
                "expected_artifacts": ["GitHub repo URL", "Swagger UI screenshot (POST + GET working)", "Prompt log used to generate DB layer"],
                "target_metric": "Real DB persistence + category filtering + Pydantic validation"
            },
            "phase_4": {
                "title": "🎓 Submit Proof & Unlock Exam",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repository URL with the complete FastAPI + SQLAlchemy service",
                    "Swagger UI screenshot showing: 3 grievances submitted + filtered GET + no mock data",
                    "Prompt log: paste the exact Cursor Composer prompt used to build the DB layer",
                    "Reflection: What is the difference between Pydantic v1 @validator and v2 @field_validator? Why does it matter?"
                ],
                "mock_viva_questions": [
                    "What happens if you forget await before db.commit()? Will Python raise an error immediately or silently?",
                    "Why use UUID for grievance IDs instead of auto-increment integers in a production system?",
                    "Show me how your @field_validator ensures category is only one of the 4 allowed values."
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 4: UPPER INTERMEDIATE
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-04": {
        "overview_goal": "Install Claude Code CLI, run it against a real multi-file buggy codebase, and let the autonomous agent locate a concurrency race condition, propose a fix, and re-run tests — while you govern each step.",
        "student_friendly_title": "Autonomous Terminal Agents — Multi-File Bug Hunting with Claude Code",
        "difficulty_level": "Upper Intermediate",
        "estimated_time": "8–10 Hours",
        "industry_skills_taught": [
            "Installing and running Claude Code CLI as a terminal-native autonomous agent",
            "Multi-file bug localization: agent reads tracebacks, diffs, and 5+ files autonomously",
            "Agent governance: reviewing diffs before accepting, controlling write permissions",
            "Autonomous test-and-repair loop: agent runs tests → reads errors → edits code → retests"
        ],
        "mandatory_tools": [
            {"name": "Claude Code CLI", "tier": "Free Tier Available", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code", "purpose": "Terminal agent that reads codebases, runs commands, and creates git diffs"},
            {"name": "Aider AI", "tier": "100% Free / Open Source", "url": "https://aider.chat", "purpose": "Terminal AI pair programming tool with git auto-commits"}
        ],
        "curated_resources": [
            {"type": "video", "title": "Claude Code — Full Tutorial for Beginners", "url": "https://www.youtube.com/watch?v=ntDIxaeo3Wg", "source": "YouTube · Tech With Tim"},
            {"type": "docs", "title": "Anthropic Claude Code Official Docs", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview", "source": "Anthropic"},
            {"type": "docs", "title": "Aider AI Pair Programmer Guide", "url": "https://aider.chat/docs/usage/commands.html", "source": "Aider Docs"},
            {"type": "cheatsheet", "title": "Python threading.Lock() Reference", "url": "https://docs.python.org/3/library/threading.html#lock-objects", "source": "Python Docs"}
        ],
        "starter_code": {
            "filename": "buggy_inventory/service.py",
            "description": "Multi-file inventory system with a race condition bug. The test_suite.py FAILS. Your job: let the terminal agent find and fix it.",
            "code": '''# File structure to create:
# buggy_inventory/
# ├── models.py
# ├── service.py   ← BUGGY (race condition)
# ├── api.py
# └── test_suite.py  ← FAILING

# ---- models.py ----
from dataclasses import dataclass, field
from typing import Dict

@dataclass
class InventorySnapshot:
    stock: Dict[str, int] = field(default_factory=lambda: {
        "LAPTOP-01": 5,
        "MOUSE-02": 10
    })

# ---- service.py (BUGGY) ----
"""Inventory deduction service with an intentional race condition.
BUG: Checks stock availability, but does NOT atomically lock and deduct.
Result: Concurrent requests can overdraw inventory to negative stock.
"""
from models import InventorySnapshot

class InventoryManager:
    def __init__(self):
        self.snapshot = InventorySnapshot()

    def reserve_items(self, item_id: str, quantity: int) -> bool:
        # BUG: Check and deduct are NOT atomic — race condition window here!
        if self.snapshot.stock.get(item_id, 0) >= quantity:
            import time
            time.sleep(0.01)  # Simulates real-world processing delay
            self.snapshot.stock[item_id] -= quantity
            return True
        return False

# ---- test_suite.py (FAILING) ----
import pytest
from service import InventoryManager

def test_overdraw_prevention():
    """Stock = 5 laptops. Try to reserve 4 then 2. Second must fail."""
    mgr = InventoryManager()
    success_1 = mgr.reserve_items("LAPTOP-01", 4)
    success_2 = mgr.reserve_items("LAPTOP-01", 2)
    assert success_1 is True
    assert success_2 is False   # FAILS: returns True, stock drops to -1!
    assert mgr.snapshot.stock["LAPTOP-01"] >= 0  # Stock cannot go negative!

def test_exact_stock_reservation():
    """Reserve exactly all remaining stock — should succeed once, fail next."""
    mgr = InventoryManager()
    assert mgr.reserve_items("MOUSE-02", 10) is True
    assert mgr.reserve_items("MOUSE-02", 1) is False
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — What Terminal Agents Can Do",
                "duration": "2.0 Hours",
                "concepts": [
                    "Claude Code architecture: how it reads files, diffs, executes shell commands, and writes code autonomously",
                    "HITL (Human-in-the-Loop): reviewing agent diffs before accepting — the agent proposes, you decide",
                    "Race conditions: check-then-act pattern and why threading.Lock() solves it",
                    "git diff and git log: how to audit what an agent changed"
                ],
                "why_it_matters": "In 2024, Anthropic's Claude Code passed 70% of real SWE-bench software engineering tasks autonomously. This is the tool that engineers at Google, Meta and startups are using to 10x their output.",
                "study_tasks": [
                    "Watch: 'Claude Code CLI — Getting Started' on YouTube",
                    "Read: Anthropic Claude Code Official Docs (Installation + first run)",
                    "Create the buggy_inventory/ folder structure and paste the starter code — verify the test FAILS"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Let the Agent Hunt the Bug",
                "duration": "4.0 Hours",
                "recommended_tools": ["Claude Code CLI", "Aider (alternative)"],
                "prompt_recipes": [
                    {
                        "tool": "Terminal",
                        "title": "Step 1: Install Claude Code or Aider",
                        "prompt": "# Option A: Claude Code (requires Anthropic API key — free tier available)\nnpm install -g @anthropic-ai/claude-code\nclaude  # Launches interactive agent\n\n# Option B: Aider (simpler setup, works with Claude/GPT)\npip install aider-chat\ncd buggy_inventory\naider --model claude-3-5-sonnet-20241022 service.py test_suite.py models.py"
                    },
                    {
                        "tool": "Claude Code CLI",
                        "title": "Step 2: Give the Agent Its Mission",
                        "prompt": "Run 'pytest test_suite.py -v' in the terminal. Read the failing test output carefully. Locate exactly why test_overdraw_prevention fails — trace the execution through service.py and explain the race condition. Then propose a minimal fix using threading.Lock() to make reservation atomic. After patching service.py, re-run pytest to confirm both tests pass. Show me the git diff before finishing."
                    },
                    {
                        "tool": "Terminal",
                        "title": "Step 3: Inspect What the Agent Did",
                        "prompt": "After the agent finishes:\n1. Run: git diff  → Review every line changed\n2. Run: pytest test_suite.py -v  → Confirm BOTH tests pass\n3. Run: git add -A && git commit -m 'fix: atomic inventory reservation using Lock'\n4. Push to GitHub: git push origin main"
                    }
                ],
                "hallucination_traps": [
                    "Agent may add threading.Thread() usage instead of just Lock() — overkill for this single-threaded test",
                    "Agent may delete the time.sleep() entirely — it must stay to simulate real processing delay",
                    "Always run git diff BEFORE accepting any AI-proposed file changes"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — Agent Session Log + Fixed Repo",
                "duration": "2.5 Hours",
                "project_brief": "Push the fixed buggy_inventory/ to GitHub. Include the full Claude Code or Aider terminal session log showing the autonomous test-and-repair loop.",
                "definition_of_done": [
                    "pytest test_suite.py runs both tests GREEN (exit code 0)",
                    "Stock never goes below 0 after the fix",
                    "GitHub commit exists created during the agent session",
                    "Terminal session log shows agent reading traceback → proposing fix → re-running tests"
                ],
                "expected_artifacts": ["GitHub commit/PR URL", "Terminal session log (copy-paste from Claude Code / Aider)", "git diff output showing the fix"],
                "target_metric": "Both tests GREEN + stock >= 0 invariant maintained"
            },
            "phase_4": {
                "title": "🎓 Submit Proof & Unlock Exam",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repository URL with both tests passing (include pytest output screenshot)",
                    "Terminal session log: copy the full Claude Code / Aider session showing autonomous repair",
                    "git diff: paste the exact lines changed by the agent",
                    "Reflection: How is a terminal agent different from copy-pasting from ChatGPT browser? Name 2 specific differences."
                ],
                "mock_viva_questions": [
                    "What is a race condition? Draw the exact sequence of two concurrent calls to reserve_items() that causes stock to go negative.",
                    "What does threading.Lock() do? Why does acquiring a lock before the if-check fix the race condition?",
                    "Show me the git diff your agent produced and explain each changed line."
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 5: ADVANCED
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-05": {
        "overview_goal": "Build a custom Model Context Protocol (MCP) server using FastMCP, expose real campus data tools to an AI agent, and watch it autonomously call your tools to answer student queries.",
        "student_friendly_title": "Supercharging AI with Custom Tools — Building Your Own MCP Server",
        "difficulty_level": "Advanced",
        "estimated_time": "10–12 Hours",
        "industry_skills_taught": [
            "What Model Context Protocol (MCP) is and why it is the open standard for AI tool access",
            "Building MCP servers with FastMCP (Python): @mcp.tool() decorator pattern",
            "Connecting custom tools to Claude Desktop / Claude Code for live agent testing",
            "Designing read-only vs read-write tool permission boundaries for security"
        ],
        "mandatory_tools": [
            {"name": "FastMCP (Python)", "tier": "Free / Open Source", "url": "https://gofastmcp.com", "purpose": "High-level framework to build standard Model Context Protocol servers in Python"},
            {"name": "MCP Inspector", "tier": "Free / Open Source", "url": "https://github.com/modelcontextprotocol/inspector", "purpose": "Interactive web tester for debugging MCP tools, prompts, and resources"},
            {"name": "Claude Desktop / Claude Code", "tier": "Free Tier", "url": "https://claude.ai/download", "purpose": "AI client that natively connects to MCP servers for agent tool calling"}
        ],
        "curated_resources": [
            {"type": "video", "title": "Intro to MCP Servers — Model Context Protocol with Python", "url": "https://www.youtube.com/watch?v=DosHnyq78xY", "source": "YouTube · freeCodeCamp"},
            {"type": "docs", "title": "FastMCP Official Documentation", "url": "https://gofastmcp.com/getting-started/welcome", "source": "FastMCP Docs"},
            {"type": "docs", "title": "Anthropic MCP Specification", "url": "https://docs.anthropic.com/en/docs/agents-and-tools/mcp", "source": "Anthropic"},
            {"type": "cheatsheet", "title": "MCP Inspector Tool Guide", "url": "https://github.com/modelcontextprotocol/inspector", "source": "MCP GitHub"}
        ],
        "starter_code": {
            "filename": "campus_mcp_server.py",
            "description": "JDCOEM Campus Directory MCP Server — exposes faculty cabin lookup and course details as tools AI agents can call. Extend it to add 2 more tools.",
            "code": '''"""
JDCOEM Campus Directory MCP Server (FastMCP)
Exposes tools for AI agents to query course timetables and faculty locations.
Install: pip install "mcp[cli]"
Run inspector: mcp dev campus_mcp_server.py
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("JDCOEM Campus Directory")

# Mock database (replace with real DB in production)
FACULTY_DIRECTORY = {
    "dr_sharma": {
        "name": "Dr. Suresh Sharma",
        "department": "CSE",
        "cabin": "Room 304, Academic Block A",
        "office_hours": "2:00 PM – 4:00 PM"
    },
    "prof_verma": {
        "name": "Dr. Amit Verma",
        "department": "AI&DS",
        "cabin": "Room 412, Innovation Block",
        "office_hours": "11:00 AM – 1:00 PM"
    }
}

COURSE_CATALOG = {
    "CS301": {"title": "Database Management Systems", "credits": 4, "instructor": "dr_sharma"},
    "AI401": {"title": "Autonomous Agents & Multi-Agent Systems", "credits": 4, "instructor": "prof_verma"}
}

@mcp.tool()
def search_faculty_cabin(faculty_id: str) -> str:
    """Look up a faculty member\'s cabin location and office hours by faculty ID.
    Example: search_faculty_cabin("dr_sharma") → cabin + office hours
    """
    info = FACULTY_DIRECTORY.get(faculty_id.lower().strip())
    if not info:
        return f"Faculty \'{faculty_id}\' not found. Available IDs: {list(FACULTY_DIRECTORY.keys())}"
    return (f"{info[\'name\']} ({info[\'department\']}) is in {info[\'cabin\']}. "
            f"Office Hours: {info[\'office_hours\']}.")

@mcp.tool()
def get_course_details(course_code: str) -> str:
    """Retrieve course title, credits, and instructor name by course code.
    Example: get_course_details("AI401") → course info + instructor
    """
    course = COURSE_CATALOG.get(course_code.upper().strip())
    if not course:
        return f"Course \'{course_code}\' not found. Available: {list(COURSE_CATALOG.keys())}"
    instructor = FACULTY_DIRECTORY.get(course["instructor"], {}).get("name", "Staff")
    return f"{course_code}: {course[\'title\']} ({course[\'credits\']} Credits) – Instructor: {instructor}."

# TODO: Add 2 more tools:
# 1. list_departments() → returns all departments
# 2. get_courses_by_department(department: str) → returns courses for a dept

if __name__ == "__main__":
    mcp.run()
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — What is MCP and Why It Matters",
                "duration": "2.5 Hours",
                "concepts": [
                    "MCP (Model Context Protocol): an open standard for giving AI agents structured access to external tools and data",
                    "Why MCP beats RAG for real-time data: agents call tools live instead of retrieving from stale embeddings",
                    "@mcp.tool() decorator: how FastMCP converts a Python function into an AI-callable tool",
                    "MCP permission model: read-only tools vs destructive tools and sandboxing"
                ],
                "why_it_matters": "MCP is backed by Anthropic and adopted by Google, Microsoft, and AWS. Every senior AI engineer in 2025+ needs to know how to build MCP servers. This is the skill that separates AI tool builders from AI tool users.",
                "study_tasks": [
                    "Watch: 'Model Context Protocol Explained — Build Your First MCP Server' on YouTube",
                    "Install: pip install 'mcp[cli]'",
                    "Read: FastMCP Getting Started (10 min read)"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Build & Test Your MCP Server",
                "duration": "5.0 Hours",
                "recommended_tools": ["FastMCP", "MCP Inspector", "Claude Desktop / Claude Code"],
                "prompt_recipes": [
                    {
                        "tool": "Terminal — MCP Inspector",
                        "title": "Step 1: Run & Test Your Server in Inspector",
                        "prompt": "Start the MCP Inspector (interactive browser-based tool tester):\nmcp dev campus_mcp_server.py\n\nOpen http://localhost:5173 in browser.\nTest: Call search_faculty_cabin with input 'dr_sharma' → Should return cabin + office hours\nTest: Call get_course_details with 'AI401' → Should return course + instructor name\nTest: Call search_faculty_cabin with 'xyz' → Should return helpful error, NOT crash"
                    },
                    {
                        "tool": "Cursor / Claude",
                        "title": "Step 2: Add 2 New Tools with AI Help",
                        "prompt": "Add two new @mcp.tool() functions to campus_mcp_server.py:\n\n1. list_departments() → Returns a list of all unique department names from FACULTY_DIRECTORY\n2. get_courses_by_department(department: str) → Returns all courses whose instructor belongs to that department\n   - Case-insensitive matching (e.g. 'cse' matches 'CSE')\n   - If no courses found, return a helpful message listing available departments\n\nEach tool must have a detailed docstring explaining what it does and an example call."
                    },
                    {
                        "tool": "Claude Desktop / Claude Code",
                        "title": "Step 3: Connect to Claude — Live Tool Calling",
                        "prompt": "Add server to Claude Desktop config:\n# Edit ~/Library/Application Support/Claude/claude_desktop_config.json\n{\n  \"mcpServers\": {\n    \"campus-directory\": {\n      \"command\": \"python3\",\n      \"args\": [\"/path/to/campus_mcp_server.py\"]\n    }\n  }\n}\n\nRestart Claude Desktop. Then ask Claude:\n'Which faculty member teaches AI401, and when and where can I meet them?'\n\nWatch Claude autonomously:\n1. Call get_course_details('AI401') → extract instructor ID\n2. Call search_faculty_cabin('prof_verma') → get location\n3. Synthesize the answer in natural language"
                    }
                ],
                "hallucination_traps": [
                    "AI may generate tools without docstrings — MCP requires docstrings for the agent to understand tool purpose",
                    "AI sometimes uses mcp.run(transport='stdio') which breaks the Inspector — keep mcp.run() with no args for dev",
                    "AI may add async def tools — FastMCP works with both sync and async, but keep it sync for simplicity in this lab"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — MCP Server + Agent Trace Log",
                "duration": "3.0 Hours",
                "project_brief": "Push campus_mcp_server.py with all 4 tools (original 2 + your 2 new ones) to GitHub. Include a screenshot or log showing Claude calling your tools and synthesizing an answer.",
                "definition_of_done": [
                    "All 4 tools work correctly in MCP Inspector (no crashes)",
                    "Claude Desktop or Claude Code successfully calls get_course_details AND search_faculty_cabin in one query",
                    "Agent trace log shows tool call → tool result → synthesized answer",
                    "GitHub repo with campus_mcp_server.py and a README explaining how to run it"
                ],
                "expected_artifacts": ["GitHub repo URL", "MCP Inspector screenshot (all 4 tools tested)", "Claude agent trace log (tool calls visible)"],
                "target_metric": "4 working tools + live agent calling them + synthesized response"
            },
            "phase_4": {
                "title": "🎓 Submit Proof & Unlock Exam",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repository URL with 4 MCP tools + README with setup instructions",
                    "MCP Inspector screenshot showing all 4 tools successfully called",
                    "Agent trace: screenshot of Claude calling your tools and giving the synthesized answer",
                    "Reflection: How does MCP differ from RAG (Retrieval Augmented Generation)? When would you use each?"
                ],
                "mock_viva_questions": [
                    "What happens if you forget to add a docstring to an @mcp.tool() function? How does the agent know what the tool does?",
                    "If a student asks Claude 'Book me a meeting with Dr. Sharma tomorrow', should your MCP server allow that? What security concern does this raise?",
                    "MCP uses a stdio transport by default. What does that mean? Name one alternative transport."
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MODULE 6: INDUSTRY-READY CAPSTONE
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-06": {
        "overview_goal": "Containerize a FastAPI application with a production multi-stage Dockerfile, automate CI/CD with GitHub Actions, run Snyk security scanning, and defend the full 7-Artifact Portfolio in a live viva — emerging as an industry-ready AI software engineer.",
        "student_friendly_title": "Ship It to Production — Docker, CI/CD & Your Portfolio Defense",
        "difficulty_level": "Industry-Ready / Job Standard",
        "estimated_time": "10–14 Hours",
        "industry_skills_taught": [
            "Multi-stage Dockerfiles: slim non-root production images (<200MB)",
            "GitHub Actions CI/CD: auto-test, build, scan on every git push",
            "Snyk / Semgrep security scanning in CI pipeline",
            "7-Artifact Portfolio Defense: HLD, LLD, ADR, threat model, perf baseline, runbook, demo"
        ],
        "mandatory_tools": [
            {"name": "Docker Desktop", "tier": "Free Community Edition", "url": "https://www.docker.com", "purpose": "Industry standard containerization engine for packaging and deploying microservices"},
            {"name": "GitHub Actions", "tier": "Free Tier", "url": "https://github.com/features/actions", "purpose": "Automated cloud CI/CD pipelines running tests and security scans on push"},
            {"name": "Snyk CLI", "tier": "Free Tier", "url": "https://snyk.io", "purpose": "Developer security scanner identifying known CVE vulnerabilities in pip dependencies"}
        ],
        "curated_resources": [
            {"type": "video", "title": "Docker Tutorial for Beginners — Full Course", "url": "https://www.youtube.com/watch?v=3c-iBn73dDE", "source": "YouTube · TechWorld with Nana"},
            {"type": "docs", "title": "Docker Multi-Stage Build Best Practices", "url": "https://docs.docker.com/build/building/multi-stage/", "source": "Docker Docs"},
            {"type": "docs", "title": "GitHub Actions — Getting Started", "url": "https://docs.github.com/en/actions/quickstart", "source": "GitHub Docs"},
            {"type": "cheatsheet", "title": "Snyk CLI Security Scanning Reference", "url": "https://docs.snyk.io/snyk-cli/cli-commands-and-options-summary", "source": "Snyk Docs"}
        ],
        "starter_code": {
            "filename": "Dockerfile + .github/workflows/ci.yml",
            "description": "Production Dockerfile and GitHub Actions CI pipeline. Run docker build, verify non-root, then push to trigger the CI workflow.",
            "code": '''# ---- Dockerfile (multi-stage production build) ----
FROM python:3.11-slim AS builder
WORKDIR /app
# Copy requirements FIRST (layer cache optimization)
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11-slim AS runner
WORKDIR /app
# Security: Never run production containers as root
RUN useradd -u 1000 -m appuser
USER appuser
COPY --from=builder /root/.local /home/appuser/.local
COPY --chown=appuser:appuser . .
ENV PATH=/home/appuser/.local/bin:$PATH
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD curl -f http://localhost:8000/health || exit 1
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# ---- .github/workflows/ci.yml ----
name: Production CI Pipeline
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install dependencies
        run: pip install -r requirements.txt pytest pytest-cov
      - name: Run Test Suite
        run: pytest -v --cov=. --cov-fail-under=80
      - name: Snyk Security Scan
        uses: snyk/actions/python@master
        continue-on-error: true
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}

  docker-build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build Docker Image
        run: docker build -t student-api:${{ github.sha }} .
      - name: Smoke Test Container
        run: |
          docker run -d -p 8000:8000 --name test-api student-api:${{ github.sha }}
          sleep 5
          curl -f http://localhost:8000/health
          docker stop test-api
'''
        },
        "phases": {
            "phase_1": {
                "title": "📘 Learn — Docker, CI/CD & Security Fundamentals",
                "duration": "3.0 Hours",
                "concepts": [
                    "Multi-stage Docker builds: separate build (compiler) stage from slim runtime stage",
                    "Layer caching: COPY requirements.txt BEFORE COPY . . (critical for fast builds)",
                    "Non-root containers: running as USER appuser prevents privilege escalation exploits",
                    "GitHub Actions jobs: test → docker-build (needs: test ensures sequential gating)"
                ],
                "why_it_matters": "A project that only runs on 'localhost:8000 on my laptop' is an unfinished homework assignment. Every employer asks: 'Is it deployed? Does it have CI?'",
                "study_tasks": [
                    "Watch: 'Docker Tutorial for Beginners — Full Course' on YouTube (focus on multi-stage builds)",
                    "Install Docker Desktop",
                    "Read: GitHub Actions Quickstart (20 min)"
                ]
            },
            "phase_2": {
                "title": "🤖 Lab — Build, Containerize & Ship",
                "duration": "6.0 Hours",
                "recommended_tools": ["Docker Desktop", "GitHub Actions", "Snyk CLI", "Cursor"],
                "prompt_recipes": [
                    {
                        "tool": "Terminal — Docker",
                        "title": "Step 1: Build & Verify Container Locally",
                        "prompt": "# Build the container image\ndocker build -t campus-api:v1 .\n\n# Check image size (target < 200MB)\ndocker images campus-api:v1\n\n# Run container locally\ndocker run -p 8000:8000 campus-api:v1\n\n# In another terminal — verify health endpoint\ncurl http://localhost:8000/health\n\n# Verify it runs as non-root (should NOT say 'root')\ndocker exec -it $(docker ps -q) whoami"
                    },
                    {
                        "tool": "GitHub",
                        "title": "Step 2: Push Code → Trigger CI Pipeline",
                        "prompt": "1. Create .github/workflows/ci.yml with the starter code above\n2. Add SNYK_TOKEN secret in GitHub repo Settings → Secrets\n   (Get free Snyk token at: https://app.snyk.io/account)\n3. Push to GitHub:\n   git add Dockerfile .github/workflows/ci.yml\n   git commit -m 'feat: add production Dockerfile and CI pipeline'\n   git push origin main\n4. Watch GitHub Actions tab → both 'test' and 'docker-build' jobs must turn GREEN"
                    },
                    {
                        "tool": "Cursor / Claude",
                        "title": "Step 3: Fill Your 7 Portfolio Artifacts",
                        "prompt": "Open the Platform's 'Systems Architecture & Foundation Studio' tab.\nFill in all 7 required artifacts for your Capstone:\n\nART-01: HLD Diagram — draw your system showing: Client → FastAPI → SQLite → (future: PostgreSQL)\nART-02: LLD Schema — paste your SQLAlchemy model definitions\nART-03: ADR (Architecture Decision Record) — explain: 'Why SQLite now → PostgreSQL later'\nART-04: Threat Model — list top 3 security risks and your mitigations\nART-05: Performance Baseline — curl response time for POST and GET endpoints\nART-06: Runbook — step-by-step: 'How to restart the service if it crashes at 2am'\nART-07: Live Demo — 2-minute video walkthrough of your running containerized service\n\nAll 7 must show ✓ 100% Production Verified badge."
                    }
                ],
                "hallucination_traps": [
                    "AI Dockerfiles almost always omit the USER instruction — running as root is a critical security failure",
                    "AI puts COPY . . BEFORE pip install — this breaks Docker layer caching (slow builds on every code change)",
                    "AI may generate deprecated 'docker-compose' (v1) syntax instead of 'docker compose' (v2 plugin)"
                ]
            },
            "phase_3": {
                "title": "🛠️ Deliverable — Live CI Badge + 7 Portfolio Artifacts",
                "duration": "4.0 Hours",
                "project_brief": "GitHub repository must show a green GitHub Actions CI badge. Docker image must be non-root and <200MB. All 7 portfolio artifacts must be complete in the platform.",
                "definition_of_done": [
                    "GitHub Actions CI pipeline passes on main branch (green badge on README)",
                    "docker run with non-root user confirmed (whoami returns 'appuser', not 'root')",
                    "docker images shows image size < 200MB",
                    "All 7 Platform Portfolio Artifacts verified (100% Production badge)",
                    "curl http://localhost:8000/health returns HTTP 200"
                ],
                "expected_artifacts": ["GitHub repo URL with green CI badge", "docker images output screenshot (non-root + size)", "Platform 7-artifact spec screenshot (100% verified)", "2-min demo recording"],
                "target_metric": "Green CI + non-root Docker + 7 artifacts = Industry Ready"
            },
            "phase_4": {
                "title": "🎓 Capstone Viva — Defend Your Work",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repo URL with passing CI pipeline badge embedded in README.md",
                    "Docker image size proof: screenshot of 'docker images' output (< 200MB)",
                    "7-Artifact Architecture Specification verified in the platform (100% badge)",
                    "2-minute demo video: show docker run → health check → one API call → GitHub Actions green",
                    "Reflection: What is the single most important thing you learned in Track 1 that you will use in your first job?"
                ],
                "mock_viva_questions": [
                    "Walk me through your Dockerfile. Why does COPY requirements.txt come before COPY . .?",
                    "What happens if you don't add USER appuser? What security attack does that enable?",
                    "Your CI pipeline has 'continue-on-error: true' on the Snyk step. When would you remove that and make it fail the build?",
                    "If your FastAPI service suddenly gets 1000 concurrent requests, what is the first bottleneck you'd hit and how would you fix it?"
                ]
            }
        }
    }
}
