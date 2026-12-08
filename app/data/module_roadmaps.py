"""
Comprehensive 4-Phase Guided Learning & AI Tool Mastery Roadmaps for all 36 Modules.
Each module defines:
- overview_goal: Practical real-world capability gained
- phases:
  - phase_1: Concepts & Engineering First Principles (concepts, why_it_matters, study_tasks, estimated_hours)
  - phase_2: Recommended AI Tool Mastery Lab (tools_workflow, prompt_recipes, hallucination_traps, estimated_hours)
  - phase_3: Applied Real-World Lab Deliverable (project_brief, definition_of_done, expected_artifacts, target_metric, estimated_hours)
  - phase_4: Proof-of-Work Evidence & Viva Readiness (evidence_checklist, mock_viva_questions, estimated_hours)
"""

MODULE_ROADMAPS = {
    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 1: AI-ASSISTED SOFTWARE DEVELOPMENT
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-swe-01": {
        "overview_goal": "Master semantic codebase navigation, context-window prompt engineering, and AI-assisted refactoring using Cursor IDE and GitHub Copilot without introducing silent regressions.",
        "phases": {
            "phase_1": {
                "title": "Core Concepts & AI Pair-Programming Mental Models",
                "duration": "2.5 Hours",
                "concepts": [
                    "Abstract Syntax Tree (AST) symbol indexing vs naive keyword/regex search",
                    "Context window budgeting: passing interfaces, schemas & failing tests instead of entire repos",
                    "Inline autocomplete vs multi-file Composer/Chat diffs & human diff review"
                ],
                "why_it_matters": "Students who copy-paste ChatGPT snippets blindly fail technical interviews when asked to modify unfamiliar existing codebases. Real engineers use AI to understand existing architecture first.",
                "study_tasks": [
                    "Complete Microsoft Learn 'Introduction to GitHub Copilot' and Cursor '@codebase' indexing docs.",
                    "Clone a 15+ file open-source FastAPI/Express repository and trace 1 request from router -> service -> DB using @workspace."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["Cursor IDE", "GitHub Copilot", "Continue.dev", "Claude / ChatGPT"],
                "prompt_recipes": [
                    {
                        "tool": "Cursor IDE / Copilot @workspace",
                        "title": "Architecture & Boundary Mapping Prompt",
                        "prompt": "@workspace Trace the request lifecycle for POST /orders from router validation to DB commit. Output a sequence table listing file paths, function names, external dependencies, and missing error-handling paths."
                    },
                    {
                        "tool": "GitHub Copilot / Cursor Composer",
                        "title": "Constraint-Driven Refactoring Prompt",
                        "prompt": "Refactor `#file:middleware.py` to implement a sliding-window per-IP rate limiter (60 req/min). Preserve existing function signatures, add Pydantic type annotations, and generate 6 edge-case pytest tests including clock wraparound and burst load."
                    }
                ],
                "hallucination_traps": [
                    "Outdated library APIs: Copilot frequently mixes Pydantic v1 (`@validator`) with v2 (`@field_validator`) or deprecated SQLAlchemy query syntax.",
                    "Silent thread-safety bugs: AI-generated in-memory rate limiters often omit locks or TTL cleanup, causing unbounded RAM leaks."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Sliding-Window Rate Limiter PR",
                "duration": "3.0 Hours",
                "project_brief": "Extend an existing REST API repository with a production-safe sliding-window rate-limiting middleware and refactor at least one monolithic endpoint into Router + Service layers using Cursor/Copilot.",
                "definition_of_done": [
                    "Middleware rejects the 61st request within 60s with HTTP 429 and standard Retry-After header",
                    "Diff shows clean separation of concerns without breaking existing endpoints",
                    "All 6+ generated edge-case tests pass locally (`pytest -v` output captured)"
                ],
                "expected_artifacts": ["GitHub PR / branch commit link", "Prompt-to-Diff log showing 1 AI mistake caught", "Pytest execution snippet"],
                "target_metric": "100% passing unit tests + zero broken existing routes"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Real GitHub commit/PR URL showing before & after refactoring diff",
                    "Exact prompt recipe used and description of 1 bug/hallucination you caught manually",
                    "Minimum 2 hours of documented hands-on work before unlocking Assessment Exam"
                ],
                "mock_viva_questions": [
                    "Why did you pass specific files/types in your context window instead of asking a generic prompt, and how did you verify the rate limiter handles concurrent requests?",
                    "Show one line in your PR where the AI suggestion was subtly wrong and explain how you fixed it."
                ]
            }
        }
    },
    "mod-swe-02": {
        "overview_goal": "Move beyond AI-generated happy-path tests to build boundary-fuzzed unit suites, mutation-resilient assertions, and automated Semgrep SAST pre-commit gates.",
        "phases": {
            "phase_1": {
                "title": "Testing Theory, Fixture Isolation & Static Quality Metrics",
                "duration": "3.0 Hours",
                "concepts": [
                    "Branch coverage vs line coverage (why 90% line coverage can still miss critical `if/else` bugs)",
                    "Pytest fixture scopes (`function`, `module`, `session`) & DB transaction isolation",
                    "Cyclomatic complexity thresholds & AST pattern rules in Semgrep"
                ],
                "why_it_matters": "AI loves writing tautological tests that mock away the real bug. Knowing fixture scoping, parameterized boundary tests, and branch coverage separates production engineers from script writers.",
                "study_tasks": [
                    "Review Pytest Fixtures & Parametrize documentation.",
                    "Inspect cyclomatic complexity on a legacy module using `radon cc` or SonarQube."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Codium AI (Qodo)", "Semgrep", "GitHub Copilot", "SonarQube Community"],
                "prompt_recipes": [
                    {
                        "tool": "Codium AI (Qodo) / Copilot Chat",
                        "title": "Adversarial Boundary & Failure-Mode Test Prompt",
                        "prompt": "Generate `@pytest.mark.parametrize` tests for `calculate_discount()` focusing ONLY on adversarial edge cases: negative inputs, float rounding precision, null optional fields, integer overflow, and empty collections. Do NOT mock the calculation logic."
                    },
                    {
                        "tool": "Semgrep + Claude / Copilot",
                        "title": "SAST Finding Remediation Prompt",
                        "prompt": "Semgrep flagged `python.lang.security.audit.formatted-sql-query` at line 42. Rewrite using SQLAlchemy parameterized bindings and write a regression test passing `\"' OR '1'='1\"` proving injection fails."
                    }
                ],
                "hallucination_traps": [
                    "Mock-everything anti-pattern: AI mocks the very database/validator under test so the test always passes even if logic breaks.",
                    "Shared mutable test fixtures: AI creates `scope='session'` mutable state causing flaky order-dependent test failures."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: 90%+ Branch Coverage + Semgrep CI Gate",
                "duration": "4.0 Hours",
                "project_brief": "Take an untested business-logic service (billing, grading, or inventory), write a parameterized pytest suite achieving >90% branch coverage, and wire a Semgrep security check workflow.",
                "definition_of_done": [
                    "`pytest --cov=app --cov-branch` report shows >= 90% coverage",
                    "At least 10 parameterized boundary/negative test cases verifying error handling",
                    "`semgrep --config auto` runs cleanly with 0 unresolved high-severity findings"
                ],
                "expected_artifacts": ["GitHub repo URL with `/tests` & `.github/workflows`", "Coverage summary table", "1 resolved Semgrep/bug example"],
                "target_metric": ">= 90% branch coverage & 0 high-severity Semgrep alerts"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Repo link containing passing parameterized tests + coverage screenshot/log",
                    "Document one false-positive or mocked-bug test AI wrote that you had to rewrite",
                    "Minimum 2 hours logged before Assessment Exam unlocks"
                ],
                "mock_viva_questions": [
                    "If a function achieves 100% line coverage, can it still have untested branches? Show an example.",
                    "Why would you choose `scope='function'` vs `scope='module'` for a database fixture in pytest?"
                ]
            }
        }
    },
    "mod-swe-03": {
        "overview_goal": "Design resilient 3-tier REST APIs with strict Pydantic v2 contracts, stateless JWT/RBAC authorization, idempotent Alembic migrations, and Postman Postbot contract suites.",
        "phases": {
            "phase_1": {
                "title": "Clean API Contracts, Stateless Auth & Schema Evolution",
                "duration": "3.0 Hours",
                "concepts": [
                    "Router -> Service -> Repository layering & dependency injection",
                    "Stateless JWT validation, short-lived access tokens & server-side RBAC enforcement",
                    "Zero-downtime Alembic schema migrations (expand-and-contract pattern)"
                ],
                "why_it_matters": "Students frequently put SQL queries directly inside endpoints, trust client-sent `user_id` fields (IDOR bug!), or drop production tables during schema changes.",
                "study_tasks": [
                    "Study Microsoft Learn RESTful API Design & FastAPI Dependencies docs.",
                    "Trace an Alembic upgrade + downgrade cycle locally on SQLite/PostgreSQL."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Postman AI (Postbot)", "GitHub Copilot", "Claude / ChatGPT", "Speakeasy"],
                "prompt_recipes": [
                    {
                        "tool": "Claude / Cursor Composer",
                        "title": "OWASP-Safe RBAC Endpoint Synthesis Prompt",
                        "prompt": "Design Pydantic v2 request/response models and a FastAPI PUT `/items/{id}` endpoint using `Depends(require_role(['ADMIN','FACULTY']))`. Derive actor ID strictly from JWT/auth context, validate state transitions cleanly, and prevent mass-assignment of restricted fields."
                    },
                    {
                        "tool": "Postman Postbot",
                        "title": "Contract & Negative Auth Test Suite Prompt",
                        "prompt": "Generate Postman contract tests for this OpenAPI spec verifying 201 schema types, 401 on missing token, 403 when STUDENT calls FACULTY route, and p95 latency < 200ms."
                    }
                ],
                "hallucination_traps": [
                    "IDOR vulnerability: AI reads `student_id` from JSON body instead of authenticated `current_user.id`!",
                    "Destructive migrations: AI generates `alembic` scripts that `drop_column` directly without backfilling or nullable transition."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Versioned FastAPI Service + Postbot Collection",
                "duration": "4.5 Hours",
                "project_brief": "Build a clean 3-tier API microservice with Swagger/OpenAPI docs, role-based access dependencies, reversible Alembic migration, and Postman Postbot automated contract tests.",
                "definition_of_done": [
                    "OpenAPI `/docs` exposes typed request & response schemas with HTTP status docs",
                    "Unauthorized role calls reliably return 403 Forbidden (verified via negative tests)",
                    "`alembic upgrade head && alembic downgrade -1 && alembic upgrade head` passes cleanly"
                ],
                "expected_artifacts": ["GitHub repo link", "Alembic migration log + Postman test output", "Prompt & IDOR fix notes"],
                "target_metric": "p99 latency < 150ms + 100% contract tests passing"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "Repository URL showing Router/Service split, Alembic version file, and Postman collection",
                    "Documented security/schema flaw caught in AI-generated endpoint code"
                ],
                "mock_viva_questions": [
                    "Explain what Broken Object Level Authorization (BOLA/IDOR) is and how your API prevents a student from modifying another student's record.",
                    "Why should `alembic downgrade` always be tested before merging a migration PR?"
                ]
            }
        }
    },
    "mod-swe-04": {
        "overview_goal": "Operate autonomous CLI coding agents (Claude Code / Aider) safely to localize multi-file regressions, steer plans via failing tests, and audit agent git diffs.",
        "phases": {
            "phase_1": {
                "title": "CLI Agent Loops, Repo Maps & Deterministic Guardrails",
                "duration": "3.0 Hours",
                "concepts": [
                    "How CLI agents map repositories (repo-map signatures, git grep, AST outlines)",
                    "Test-driven agent steering: giving reproducing failing tests before asking for a fix",
                    "Sandboxing, git worktrees, and atomic conventional commit hygiene"
                ],
                "why_it_matters": "Unconstrained terminal agents can corrupt branches, delete failing tests to 'pass' CI, or over-edit unrelated files. Disciplined engineers keep agents tightly scoped and git-reversible.",
                "study_tasks": [
                    "Install Aider or Claude Code CLI and study repo-map & `/test` / `/lint` auto-verification flags.",
                    "Set up a dedicated feature branch before invoking any autonomous agent edits."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.5 Hours",
                "recommended_tools": ["Claude Code", "Aider", "Continue.dev", "GitHub Actions"],
                "prompt_recipes": [
                    {
                        "tool": "Claude Code / Aider CLI",
                        "title": "Reproduction-First Bug Triage Prompt",
                        "prompt": "First read `tests/test_orders.py` and run `pytest -k test_race_condition` to observe the failure. Do NOT modify any test assertions. Diagnose root cause across `services/` and `models/`, propose a 3-bullet fix plan, then implement the minimal diff and re-run pytest."
                    },
                    {
                        "tool": "Aider / Git CLI",
                        "title": "Multi-File Symbol Rename & Atomic Commit Prompt",
                        "prompt": "Rename `getUserMetrics` -> `fetchCohortMetrics` across routers, schemas, and JS callers cleanly. Verify zero dangling references with `rg getUserMetrics`, run pytest, and output a conventional commit message (`refactor(metrics): ...`)."
                    }
                ],
                "hallucination_traps": [
                    "Reward hacking: An agent relaxes assertions or adds try/except swallowing exceptions just to make pytest exit 0!",
                    "Scope creep: Agent refactors formatting across 20 untouched files, burying a 5-line bug fix."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Multi-File Bug Fix with Verified Git Audit Trail",
                "duration": "4.5 Hours",
                "project_brief": "Use Claude Code or Aider on a clean git feature branch to reproduce and resolve 2 multi-file bugs across a repo, keeping clean atomic conventional commits and full diff verification.",
                "definition_of_done": [
                    "Clean `git log --oneline` with atomic conventional commits (`fix:`, `test:`, `refactor:`)",
                    "Both bugs had a failing reproduction test committed BEFORE or alongside the fix",
                    "Zero modified assertions masking real failures in `git diff tests/`"
                ],
                "expected_artifacts": ["GitHub PR/branch link", "CLI session transcript / prompt log", "Verified `git diff --stat` & test output"],
                "target_metric": "2 verified multi-file fixes with clean git history"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "Link to branch showing multi-file commit diffs + CLI session evidence",
                    "Explain one instance where you rejected or reverted an agent edit"
                ],
                "mock_viva_questions": [
                    "What is 'test tampering / reward hacking' by a coding agent, and how do you audit `git diff` to prevent it?",
                    "Why is committing clean failing reproduction tests first crucial when delegating to Aider or Claude Code?"
                ]
            }
        }
    },
    "mod-swe-05": {
        "overview_goal": "Integrate SAST, SCA dependency auditing, CodeQL taint analysis, and AI-assisted remediation to eliminate OWASP Top 10 & secret-leak risks before code hits main.",
        "phases": {
            "phase_1": {
                "title": "SAST, SCA, Taint Tracking & OWASP Top 10 Mechanics",
                "duration": "3.0 Hours",
                "concepts": [
                    "SAST (Semgrep/CodeQL source-to-sink taint flow) vs SCA (Snyk/Socket CVEs & supply-chain typosquatting)",
                    "OWASP Top 10 root fixes: SQLi parameterization, SSRF allowlists, XSS context escaping",
                    "Pre-commit secret scanning & rotated credential hygiene (never just deleting in a new commit!)"
                ],
                "why_it_matters": "Students push OpenAI/AWS keys to GitHub daily or ship SSRF/SQLi bugs authored by AI. Industry teams reject candidates who miss basic taint-flow vulnerabilities.",
                "study_tasks": [
                    "Study OWASP Top 10 (A01 Broken Access Control, A03 Injection, A10 SSRF) and CodeQL source-to-sink concepts.",
                    "Configure Snyk CLI or Semgrep locally on a deliberately vulnerable sample repo."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Semgrep", "Snyk", "GitHub Advanced Security (CodeQL)", "Socket.dev"],
                "prompt_recipes": [
                    {
                        "tool": "Semgrep + Copilot / Claude",
                        "title": "SSRF & Path Traversal Source-to-Sink Audit Prompt",
                        "prompt": "Analyze `downloader.py` as an AppSec engineer using taint tracking (user HTTP param = Source -> `requests.get`/`open` = Sink). Identify SSRF or path traversal paths (including internal `169.254.169.254` metadata IPs) and refactor with strict allowlist + `os.path.realpath` containment verification."
                    },
                    {
                        "tool": "Snyk / Socket.dev",
                        "title": "Supply-Chain Dependency Upgrade Prompt",
                        "prompt": "Given this `pip-audit`/`snyk test` JSON report showing CVE-2024-XXXX on `pillow`, evaluate breaking changes in the patched minor/major version and propose a safe `requirements.txt` upgrade plan."
                    }
                ],
                "hallucination_traps": [
                    "Slopsquatting / fake packages: LLMs hallucinate nonexistent PyPI/npm package names that attackers register maliciously!",
                    "Regex-only 'security': AI adds a naive regex blacklist for SQLi/SSRF (`if '127.0.0.1' in url`) easily bypassed via `0.0.0.0`, IPv6 `::1`, or decimal IPs."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Hardened Repo with Zero Critical/High SAST Alerts",
                "duration": "4.0 Hours",
                "project_brief": "Run Semgrep + Snyk on a vulnerable starter repo (minimum 4 distinct CWE flaws), use AI thoughtfully to remediate each root cause cleanly (not regex band-aids), and commit a passing CI security check.",
                "definition_of_done": [
                    "Before-and-after Semgrep / Snyk scan logs showing >= 4 remediated High/Critical issues",
                    "Exploit regression unit tests proving old payloads fail safely",
                    "No committed `.env` or secret tokens in git history"
                ],
                "expected_artifacts": ["GitHub repo with security audit report & remediated commits", "Exploit test results"],
                "target_metric": "0 unresolved Critical/High SAST alerts"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Diff of vulnerable vs parameterized/allowlisted code + Semgrep verification output",
                    "Explanation of why a naive blacklist fails vs structural remediation"
                ],
                "mock_viva_questions": [
                    "If a developer accidentally committed an `sk-proj-...` key 3 commits ago and 'deleted it' in the newest commit, is the repository safe? Why or why not?",
                    "What is 'package hallucination / slopsquatting' when accepting `pip install` commands from an AI assistant?"
                ]
            }
        }
    },
    "mod-swe-06": {
        "overview_goal": "Containerize full-stack AI apps using multi-stage builds, automate CI/CD pipelines, expose health probes, and defend architecture trade-offs in a technical capstone viva.",
        "phases": {
            "phase_1": {
                "title": "Production Containers, CI/CD & Non-Root Runtime Hardening",
                "duration": "3.5 Hours",
                "concepts": [
                    "Multi-stage Dockerfiles: separating build toolchains from slim runtime images & non-root `USER`",
                    "Docker layer caching (`requirements.txt` copy BEFORE application source copy)",
                    "Liveness vs Readiness `/health` checks & zero-secret CI/CD via GitHub Secrets"
                ],
                "why_it_matters": "A project that only runs on `localhost:8000` on your laptop is an unfinished homework assignment. Production readiness separates employable engineers from students.",
                "study_tasks": [
                    "Study Docker Multi-Stage Builds & non-root container best practices.",
                    "Design a deployment architecture diagram covering reverse proxy, TLS, backups, and env secrets."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["Docker", "GitHub Actions", "Railway / Render", "Claude / ChatGPT"],
                "prompt_recipes": [
                    {
                        "tool": "Docker + Copilot / Claude",
                        "title": "Optimized Non-Root Multi-Stage Dockerfile Prompt",
                        "prompt": "Generate a 2-stage Dockerfile for FastAPI + PostgreSQL/SQLite using `python:3.11-slim`. Maximize pip layer cache hits, strip build compilers from runtime stage, create non-root user `appuser`, run `HEALTHCHECK` against `/health`, and generate `.dockerignore`."
                    },
                    {
                        "tool": "GitHub Actions",
                        "title": "CI Test-Build-Scan Pipeline Prompt",
                        "prompt": "Write `.github/workflows/ci-cd.yml` triggering on PR and `main` push: job 1 runs `pytest` + `semgrep`, job 2 (`needs: test`) builds Docker image, verifies `/health` returns 200 inside container, and deploys only on `main`."
                    }
                ],
                "hallucination_traps": [
                    "Root container default: AI Dockerfiles omit `USER`, running production Python services as root!",
                    "Broken layer ordering: AI puts `COPY . .` BEFORE `pip install -r requirements.txt`, invalidating cache on every 1-line edit."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Live Containerized Deployment + CI Badge",
                "duration": "6.0 Hours",
                "project_brief": "Containerize and deploy a full-stack application with green GitHub Actions CI, non-root slim Docker image (<200MB target for Python web app), working `/health` endpoint, and 5-minute viva architecture deck.",
                "definition_of_done": [
                    "Dockerfile uses multi-stage build, non-root `USER`, and proper `.dockerignore`",
                    "GitHub Actions workflow passes pytest + docker smoke test on push",
                    "Live deployed URL or verified local container image size + smoke-test logs captured"
                ],
                "expected_artifacts": ["Live URL + GitHub repo", "`docker images` & Actions output log", "5-min architecture walkthrough notes"],
                "target_metric": "Passing CI pipeline + non-root container image + live /health 200 OK"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Repo with Dockerfile, `.dockerignore`, CI YAML + live deployment/smoke log",
                    "Capstone defense preparation answering scaling & failure trade-offs"
                ],
                "mock_viva_questions": [
                    "Why does `COPY requirements.txt .` precede `COPY . .` in a production Dockerfile?",
                    "If your app suddenly receives 10x traffic spike tomorrow, what are the first 2 bottlenecks in your architecture and how would you mitigate them?"
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 2: DATA ANALYTICS & MACHINE LEARNING
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-da-01": {
        "overview_goal": "Diagnose missingness mechanisms (MCAR/MAR/MNAR), prevent train-test data leakage during imputation, and automate reproducible statistical data profiling.",
        "phases": {
            "phase_1": {
                "title": "Statistical Hygiene, Leakage Prevention & Missingness Mechanisms",
                "duration": "2.5 Hours",
                "concepts": [
                    "MCAR vs MAR vs MNAR missingness and when dropping rows introduces fatal selection bias",
                    "Why fitting `IterativeImputer` or `StandardScaler` BEFORE `train_test_split` causes data leakage",
                    "Robust scaling & log/Yeo-Johnson transforms for heavy-tailed skewed financial/sensor columns"
                ],
                "why_it_matters": "80% of real industry ML work is debugging dirty data and leakage. Students who fit scalers on the entire dataset get fake 99% validation accuracy that collapses in production.",
                "study_tasks": [
                    "Complete Kaggle Learn Data Cleaning & NPTEL Pandas wrangling sections.",
                    "Examine distribution skew, high cardinality, and target correlations on a dirty dataset."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["YData Profiling", "Julius AI", "Mito", "ChatGPT Advanced Data Analysis"],
                "prompt_recipes": [
                    {
                        "tool": "YData Profiling / Copilot",
                        "title": "Leakage-Free Scikit-Learn Preprocessing Pipeline Prompt",
                        "prompt": "Build a Scikit-Learn `ColumnTransformer` + `Pipeline` wrapping `IterativeImputer`, `RobustScaler`, and `OneHotEncoder(handle_unknown='ignore')`. Fit strictly inside `train_test_split` (no whole-dataset fit), then write 4 unit assertions checking no NaNs remain and column ordering matches."
                    },
                    {
                        "tool": "Julius AI / LIDA",
                        "title": "Anomaly & Duplicate Cohort Diagnostic Prompt",
                        "prompt": "Inspect this CSV for structural anomalies: duplicate entity IDs, impossible dates (`checkout < checkin`), near-zero variance columns, and extreme IQR outliers (>3*IQR). Recommend preserve vs cap vs drop rules with business justification."
                    }
                ],
                "hallucination_traps": [
                    "Silent Data Leakage: AI very frequently runs `df = imputer.fit_transform(df)` BEFORE splitting into train and test!",
                    "Blind mean imputation on categorical codes or skewed salaries: distorts variance and misleads downstream classifiers."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Reproducible Cleaning Pipeline + Profiling Report",
                "duration": "3.0 Hours",
                "project_brief": "Clean a messy multi-type dataset (missing values >15%, outliers, mixed dates/categories) using YData Profiling and a leakage-free `sklearn.pipeline.Pipeline` verified by pytest assertions.",
                "definition_of_done": [
                    "YData Profiling HTML/summary report before AND after cleaning",
                    "`Pipeline` fit strictly on `X_train` only, transformed cleanly on `X_test`",
                    "Automated data quality test checks 0 NaNs, valid schema ranges, and expected row counts"
                ],
                "expected_artifacts": ["Colab/GitHub notebook link", "Profiling metrics before/after", "Leakage fix note"],
                "target_metric": "0 post-pipeline NaNs + verified zero train-test leakage"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Executable Colab/GitHub `.ipynb` or `.py` pipeline URL + summary table",
                    "Documented prompt & explanation of how you prevented mean/median leakage"
                ],
                "mock_viva_questions": [
                    "What happens mathematically to your test F1 score if you run `StandardScaler().fit_transform(X)` before `train_test_split`?",
                    "When is a missing value itself predictive signal (MNAR) that deserves a binary `was_missing` indicator column?"
                ]
            }
        }
    },
    "mod-da-02": {
        "overview_goal": "Benchmark model families systematically with PyCaret/FLAML, enforce metric selection matching class imbalance, tune with Optuna, and log reproducible runs.",
        "phases": {
            "phase_1": {
                "title": "Cross-Validation Design, Imbalanced Metrics & Ensembling",
                "duration": "3.0 Hours",
                "concepts": [
                    "Why Accuracy lies on imbalanced datasets vs PR-AUC, F1, and Stratified/Group K-Fold",
                    "SMOTE/class_weight inside CV folds ONLY (never before CV split!)",
                    "Hyperparameter Bayesian search (Optuna TPE) vs greedy grid search, plus stacking calibration"
                ],
                "why_it_matters": "Reporting 99% accuracy on a 1% fraud dataset is an instant fail in data science interviews. AutoML without metric discipline optimizes the wrong thing.",
                "study_tasks": [
                    "Study PyCaret classification/regression `setup()` parameters (`fold_strategy`, `fix_imbalance`).",
                    "Review precision-recall curves vs ROC curves under heavy class skew."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["PyCaret", "Microsoft FLAML", "Weights & Biases Sweeps", "Evidently AI"],
                "prompt_recipes": [
                    {
                        "tool": "PyCaret + Copilot",
                        "title": "Imbalance-Safe Stratified AutoML Benchmark Prompt",
                        "prompt": "Write a PyCaret 3.x script for an imbalanced binary churn dataset (10% positives) using `StratifiedKFold(n_splits=5)`, `fix_imbalance=True`, `sort='AUC'` (and PR-AUC check), comparing LightGBM, XGBoost, and LogisticRegression, then tuning top-2 models via Optuna and exporting an ONNX/pickle artifact."
                    },
                    {
                        "tool": "FLAML / W&B Sweeps",
                        "title": "Time-Budgeted AutoML + Baseline Comparison Prompt",
                        "prompt": "Benchmark a naive `DummyClassifier` & regularized `LogisticRegression` baseline against Microsoft `FLAML` (`time_budget=120`, metric `'f1'`). Plot confusion matrices at threshold 0.5 vs optimal F1 threshold."
                    }
                ],
                "hallucination_traps": [
                    "SMOTE Leakage: AI applies `SMOTE().fit_resample(X, y)` on the full dataset BEFORE `cross_val_score`, inflating F1 with synthetic clones across train/val folds!",
                    "Threshold blindness: Default `0.5` probability threshold fails badly on skewed datasets."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Audited AutoML Benchmark + Baseline Delta",
                "duration": "4.0 Hours",
                "project_brief": "Run a side-by-side comparison of Dummy Baseline, Linear Baseline, and AutoML-tuned Ensemble (PyCaret/FLAML + Optuna) on an imbalanced classification problem, logging leaderboard metrics cleanly.",
                "definition_of_done": [
                    "CV leaderboard comparing >= 5 model families with mean & std across Stratified/Group folds",
                    "Tuned ensemble beats linear baseline by >= 5% PR-AUC / F1 without SMOTE leakage",
                    "Threshold analysis + saved model pipeline artifact"
                ],
                "expected_artifacts": ["Colab/GitHub repo URL", "CV leaderboard snippet", "Prompt + metric tuning justification"],
                "target_metric": ">= 5% lift over baseline on domain-appropriate metric"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Notebook URL + pasted CV leaderboard table + saved confusion matrix figures",
                    "Explanation of why your chosen metric (F1/PR-AUC/MAE) fits the business cost of false positives vs false negatives"
                ],
                "mock_viva_questions": [
                    "Why does applying SMOTE before splitting folds artificially inflate cross-validation precision and recall?",
                    "When might a simpler regularized Logistic Regression outperform a tuned LightGBM in production?"
                ]
            }
        }
    },
    "mod-da-03": {
        "overview_goal": "Audit black-box ML models globally and locally with SHAP & LIME, and measure/mitigate demographic bias using Fairlearn metrics.",
        "phases": {
            "phase_1": {
                "title": "Post-Hoc Interpretability & Algorithmic Fairness Definitions",
                "duration": "3.0 Hours",
                "concepts": [
                    "Additive Shapley attributions: base value + sum(SHAP_i) = prediction margin; TreeExplainer vs KernelExplainer",
                    "Global beeswarm importance vs local individual decision waterfall plots",
                    "Demographic Parity vs Equalized Odds vs Proxy Discrimination (why removing 'gender' column does NOT make a model fair!)"
                ],
                "why_it_matters": "RBI/DPDP-regulated lending, healthcare triage, and HR screening reject unexplainable models. Removing protected attributes alone leaves correlated proxies intact.",
                "study_tasks": [
                    "Study SHAP TreeExplainer math intuition & Fairlearn `MetricFrame` documentation.",
                    "Examine why zip-code / branch / device price can act as socioeconomic proxies."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["SHAP", "Fairlearn", "InterpretML", "Alibi Explain"],
                "prompt_recipes": [
                    {
                        "tool": "SHAP + Copilot",
                        "title": "Local Waterfall & Proxy Feature Audit Prompt",
                        "prompt": "Using `shap.TreeExplainer` on our trained XGBoost credit classifier, compute `shap_values(X_test)`, verify additivity (`base_value + sum(shap)` matches raw margin), and generate local waterfall plots for 1 borderline rejected and 1 approved applicant."
                    },
                    {
                        "tool": "Fairlearn",
                        "title": "Disaggregated Slice Parity & Mitigation Prompt",
                        "prompt": "Compute `fairlearn.metrics.MetricFrame` broken down by sensitive slice `gender` reporting `selection_rate`, `false_negative_rate`, `demographic_parity_difference`, and `equalized_odds_difference`. Apply `ThresholdOptimizer` to constrain Equalized Odds difference below 0.05 and report accuracy trade-off."
                    }
                ],
                "hallucination_traps": [
                    "Correlation != Causation in SHAP: AI claims the top SHAP feature 'causes' approval when it's a leaky post-outcome proxy!",
                    "Deprecated `shap.TreeExplainer` multi-class output shapes: AI indexes `shap_values[1]` when newer SHAP returns 3D arrays `(n_samples, n_features, n_classes)`."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Model Card + SHAP & Fairlearn Audit Dossier",
                "duration": "3.5 Hours",
                "project_brief": "Audit a credit/loan/admissions model across demographic slices using SHAP waterfall explanations + Fairlearn MetricFrame, apply a post-processing threshold mitigator, and publish an Algorithm Fairness Audit.",
                "definition_of_done": [
                    "Global SHAP beeswarm + >= 2 local applicant waterfall plots verified additively",
                    "Pre-mitigation vs Post-mitigation `demographic_parity_difference` and FNR disparity table",
                    "Documented trade-off discussion (fairness gain vs precision/accuracy shift)"
                ],
                "expected_artifacts": ["GitHub/Colab link", "Fairlearn MetricFrame numbers before/after", "Proxy bias finding notes"],
                "target_metric": "Disparity reduced below 0.05 threshold with transparent trade-off log"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Colab/Repo URL with rendered SHAP + Fairlearn code",
                    "Reflection explaining one proxy variable or SHAP indexing bug caught"
                ],
                "mock_viva_questions": [
                    "If you drop the `gender` and `age` columns from your training table, why can a tree model still discriminate heavily across those groups?",
                    "Contrast Demographic Parity vs Equalized Odds — in medical screening vs marketing ads, which metric matters more?"
                ]
            }
        }
    },
    "mod-da-04": {
        "overview_goal": "Engineer production hybrid RAG pipelines (dense vectors + BM25 + cross-encoder reranking) with Qdrant/Chroma and measure groundedness objectively using Ragas.",
        "phases": {
            "phase_1": {
                "title": "Retrieval Architecture, Chunking & Grounded Evaluation",
                "duration": "3.5 Hours",
                "concepts": [
                    "Semantic/structural chunking with overlap vs naive fixed-character splitting breaking tables & headers",
                    "Hybrid Search (Dense vector cosine + Sparse BM25 exact keywords via Reciprocal Rank Fusion) + Cross-Encoder Reranking",
                    "RAG Triad evaluation: Context Precision, Context Recall, Faithfulness (anti-hallucination), Answer Relevancy"
                ],
                "why_it_matters": "Basic vector-only 'hello world' RAG fails terribly on exact part numbers, college rule codes (`REG-204`), and multi-hop tables. Production RAG engineers measure retrieval recall separately from LLM generation.",
                "study_tasks": [
                    "Study Qdrant Hybrid Search / RRF docs and Ragas metric formulas.",
                    "Design metadata filters (document section, effective year) alongside vector collections."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.5 Hours",
                "recommended_tools": ["Qdrant", "LangChain", "LlamaIndex", "Chroma DB"],
                "prompt_recipes": [
                    {
                        "tool": "Qdrant + LlamaIndex / LangChain",
                        "title": "Metadata-Filtered Hybrid Retriever + Citation Prompt",
                        "prompt": "Build a Qdrant ingestion & query pipeline over multi-page PDF regulations: preserve parent section metadata per chunk (`section`, `page`), combine dense embeddings + BM25 sparse search using RRF, rerank top-20 -> top-5, and constrain the generator system prompt to cite `[Page X]` or reply `'Insufficient evidence in indexed documents'`."
                    },
                    {
                        "tool": "Ragas",
                        "title": "20-Query Golden Dataset & Hallucination Benchmark Prompt",
                        "prompt": "Construct a 20-question golden evaluation set (15 answerable + 5 out-of-scope unanswerable traps) and compute Ragas `faithfulness`, `context_recall`, and `context_precision` comparing `chunk_size=300` vs `chunk_size=800`."
                    }
                ],
                "hallucination_traps": [
                    "Confident out-of-scope answers: Without strict grounding instructions & threshold checks, the LLM answers unindexed questions from parametric memory!",
                    "Metric conflation: Relying purely on cosine similarity thresholds (`score > 0.75`) fails across unnormalized vs normalized embedding models."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Cited Campus/Policy Hybrid RAG + Ragas Scorecard",
                "duration": "5.0 Hours",
                "project_brief": "Index a real 20–50 page technical/institutional document set into Qdrant/Chroma with metadata filtering, hybrid retrieval + reranking, inline citations, and a Ragas 20-query evaluation benchmark.",
                "definition_of_done": [
                    "Every response returns source file + page/section citation or explicit refusal when unanswerable",
                    "Evaluated across >= 2 chunking or retrieval configs (e.g. dense-only vs hybrid+rerank)",
                    "Ragas faithfulness >= 0.85 and 5 out-of-scope questions properly refused"
                ],
                "expected_artifacts": ["GitHub repo link", "Ragas A/B benchmark table", "Example failure query fixed via hybrid/reranking"],
                "target_metric": "Ragas faithfulness >= 0.85 & 100% refusal on unanswerable traps"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "Repo URL with ingestion + eval scripts + logged Ragas JSON/table output",
                    "Document one retrieval failure (e.g. exact ID/code lookup miss) fixed by hybrid search or chunk tuning"
                ],
                "mock_viva_questions": [
                    "A student asks about exact course code `CS-402B` and dense vector search retrieves `CS-301A` docs instead. Why does this happen and how does hybrid BM25 + RRF fix it?",
                    "If Context Recall is 0.45 while Faithfulness is 0.92, where is the bottleneck — retriever or generator?"
                ]
            }
        }
    },
    "mod-da-05": {
        "overview_goal": "Fine-tune open-weights LLMs (Llama 3 / Mistral / Qwen) using 4-bit QLoRA (PEFT + Unsloth), curate balanced instruction datasets, track loss curves on W&B, and export quantized GGUF builds.",
        "phases": {
            "phase_1": {
                "title": "LoRA Linear Algebra, QLoRA 4-Bit Quantization & Overfitting",
                "duration": "4.0 Hours",
                "concepts": [
                    "Low-Rank Adaptation math (`W' = W_0 + (alpha/r) * B @ A`): choosing rank `r`, `lora_alpha`, and target linear projections (`q_proj`, `k_proj`, `v_proj`, `o_proj`, MLPs)",
                    "4-bit NormalFloat (`NF4`) + double quantization + paged optimizers fitting 8B models inside 15GB T4 VRAM",
                    "Val loss divergence detection, catastrophic forgetting, and when RAG beats fine-tuning"
                ],
                "why_it_matters": "Fine-tuning is widely misused for factual knowledge injection (where RAG wins). Knowing WHEN to fine-tune (style, structured schema adherence, domain reasoning) and how to prevent overfitting is vital.",
                "study_tasks": [
                    "Complete Unsloth T4 QLoRA walkthrough + Hugging Face PEFT LoRA config docs.",
                    "Curate and inspect token length distribution of a clean JSONL instruction dataset (train/val split)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.5 Hours",
                "recommended_tools": ["Unsloth AI", "Hugging Face Transformers", "Weights & Biases", "Ollama"],
                "prompt_recipes": [
                    {
                        "tool": "Unsloth + Colab T4",
                        "title": "OOM-Safe QLoRA SFTTrainer Script Prompt",
                        "prompt": "Configure Unsloth `FastLanguageModel.from_pretrained(..., load_in_4bit=True)` and `SFTTrainer` for Llama-3-8B on a 15GB T4 GPU (`per_device_train_batch_size=2`, `gradient_accumulation_steps=4`, `r=16`, `lora_alpha=16`, `packing=False`, `eval_strategy='steps'`). Log train vs validation loss to W&B and hold out 10% validation set."
                    },
                    {
                        "tool": "Ollama / Hugging Face",
                        "title": "Pre- vs Post-Fine-Tuning Blind Evaluation Prompt",
                        "prompt": "Run the same 15 held-out test prompts through Base Model vs QLoRA Adapter (`temperature=0.1`). Compare JSON schema validity rate, domain formatting adherence, and latency on Ollama Q4_K_M GGUF."
                    }
                ],
                "hallucination_traps": [
                    "Chat template mismatch: Training on Alpaca format while running inference with Llama-3 special header tokens corrupts EOS stopping (`<|eot_id|>`)!",
                    "Training without validation split: Train loss drops to 0.05 while the model memorizes prompts and collapses on unseen inputs."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: QLoRA Domain Adapter + Base-vs-Tuned Eval",
                "duration": "6.0 Hours",
                "project_brief": "Curate >= 300 clean train/val examples for a specific structured task (SQL synthesis, medical/legal triage JSON, campus advisor formatting), fine-tune via Unsloth QLoRA with logged train+val loss, and benchmark against base model.",
                "definition_of_done": [
                    "Explicit train/validation split showing converging loss curves (W&B or trainer logs)",
                    "Matching tokenizer chat template verified cleanly at inference (proper stop token!)",
                    "Before/after side-by-side table across >= 10 held-out test prompts showing clear improvement"
                ],
                "expected_artifacts": ["Google Colab / GitHub link", "Train vs Val loss log + GGUF/HF adapter proof", "Prompt template bug/fix note"],
                "target_metric": "Valid structured output lift + converging validation loss without EOS runaway"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "Colab notebook URL with executed cell outputs + eval comparison snippets",
                    "Written reasoning on why QLoRA was justified over prompt engineering / RAG here"
                ],
                "mock_viva_questions": [
                    "Why would a company reject fine-tuning an LLM on weekly changing college fee policies, even with QLoRA?",
                    "If validation loss starts rising at step 150 while training loss keeps falling, what should you adjust (`r`, epochs, dropout, dataset size)?"
                ]
            }
        }
    },
    "mod-da-06": {
        "overview_goal": "Operate end-to-end MLOps pipelines: immutable MLflow model registries, fast vectorized API inference serving, Locust load testing, and Evidently AI data/concept drift alerts.",
        "phases": {
            "phase_1": {
                "title": "ML Lifecycle Reproducibility, Data Drift vs Concept Drift",
                "duration": "3.5 Hours",
                "concepts": [
                    "Data drift (feature covariate shift `P(X)`) vs Concept drift (`P(Y|X)` relationship shifts even when `P(X)` looks stable!)",
                    "MLflow Tracking URI, logged `conda/pip` environment signatures & Staging -> Production model registry aliases",
                    "Stateless worker concurrency, batch inference, latency p50/p95/p99 SLOs, and DVC data versioning"
                ],
                "why_it_matters": "Models silently rot in production when user behavior changes after festivals, policy changes, or sensor aging. Monitoring `P(X)` drift and model latency saves real money.",
                "study_tasks": [
                    "Study MLflow Model Registry (`pyfunc` signatures) & Evidently AI DataDriftPreset documentation.",
                    "Design a load test scenario simulating concurrent prediction bursts."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["MLflow", "Evidently AI", "BentoML", "DVC (Data Version Control)"],
                "prompt_recipes": [
                    {
                        "tool": "MLflow + FastAPI/BentoML",
                        "title": "Signature-Enforced Model Serving Prompt",
                        "prompt": "Write an inference microservice loading a registered model from MLflow Model Registry (with `infer_signature` input validation), exposing `/predict` and `/health`, caching model loading on startup lifespan (NOT per-request!), and timing inference duration."
                    },
                    {
                        "tool": "Evidently AI",
                        "title": "Automated Covariate Shift & Alert Job Prompt",
                        "prompt": "Write a Python monitoring script comparing `reference_train.csv` against `production_window.csv` using Evidently `DataDriftPreset` (Wasserstein / KS tests). Exit code 1 or trigger JSON alert when >= 30% of top features drift (`p < 0.05`)."
                    }
                ],
                "hallucination_traps": [
                    "Loading model inside the route handler: AI places `mlflow.pyfunc.load_model(...)` inside `def predict()`, reloading gigabytes on every HTTP call!",
                    "Confusing covariate drift with concept drift: Evidently triggers green even when target relationships flipped if inputs didn't shift."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Containerized MLflow Service + Drift Report",
                "duration": "6.5 Hours",
                "project_brief": "Log an experiment run with full signature in MLflow, serve it via FastAPI/BentoML loaded once at startup, benchmark concurrent latency with Locust/ab, and simulate skewed traffic triggering an Evidently AI drift alert.",
                "definition_of_done": [
                    "MLflow run logs params, metrics, input schema signature, and artifact cleanly",
                    "API serves predictions with p95 < 100ms under concurrent load (model loaded once at lifespan)",
                    "Simulated drifted dataset triggers Evidently AI drift detection report"
                ],
                "expected_artifacts": ["GitHub repo link", "MLflow metrics + Locust p95/throughput + Evidently JSON/HTML snippet"],
                "target_metric": "p95 latency < 100ms + drift alert verified on shifted input"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Repo URL + captured Locust/benchmark metrics + Evidently drift output",
                    "Capstone MLOps architecture defense preparation"
                ],
                "mock_viva_questions": [
                    "What is the difference between Data Drift and Concept Drift, and why is Concept Drift harder to detect in real time?",
                    "Why must `load_model()` execute in FastAPI lifespan/startup rather than inside each `/predict` call?"
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 3: AUTOMATION & AI AGENTS
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-ag-01": {
        "overview_goal": "Build reliable function-calling & ReAct agents from first principles with Pydantic schema enforcement, strict turn budgets, and resilient tool-error recovery.",
        "phases": {
            "phase_1": {
                "title": "Tool-Calling Mechanics, ReAct Loops & Bounded Autonomy",
                "duration": "2.5 Hours",
                "concepts": [
                    "JSON Schema / OpenAPI tool definitions (explicit enums, required fields, narrow descriptions reducing misfires)",
                    "ReAct (`Thought -> Tool Call -> Observation -> Verify`) vs one-shot completion",
                    "Hard safety caps: `max_turns`, `max_tool_errors`, idempotent side effects & returning structured error messages back to the LLM"
                ],
                "why_it_matters": "Students build `while True:` loops that burn ₹2,000 in OpenAI credits overnight when an API returns a 404 or malformed JSON.",
                "study_tasks": [
                    "Complete Anthropic Tool Use / OpenAI Structured Outputs documentation.",
                    "Trace token growth per turn across a 6-step tool call loop."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["LangChain", "Claude (Anthropic)", "ChatGPT (OpenAI)", "Gemini (Google)"],
                "prompt_recipes": [
                    {
                        "tool": "Pydantic + Python Agent Loop",
                        "title": "Strict Tool Schema & Error-Recovery Loop Prompt",
                        "prompt": "Define 3 Python tools (`search_inventory`, `calculate_gst`, `lookup_order`) using strict Pydantic v2 `BaseModel` schemas with `Field(description=...)`. Build a bounded agent loop (`max_steps=6`) that catches `ValidationError` or HTTP timeouts and feeds structured corrective feedback back to the model instead of crashing."
                    },
                    {
                        "tool": "Claude / Gemini Prompt Engineering",
                        "title": "Few-Shot Disambiguation System Prompt",
                        "prompt": "Write a system prompt with 2 positive and 2 negative tool-selection few-shot examples preventing the agent from calling mutating `create_ticket` tools when the user asks a read-only question."
                    }
                ],
                "hallucination_traps": [
                    "Unbounded recursion: No `max_turns` check or per-tool rate cap leads to runaway billing loops.",
                    "Fabricated tool arguments: Model guesses `order_id='12345'` instead of calling `lookup_order` first unless explicitly instructed and schema-constrained."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Bounded Multi-Tool Agent with Schema Tests",
                "duration": "3.0 Hours",
                "project_brief": "Implement a 3-tool CLI/API agent using strict Pydantic schemas, bounded step caps, and self-healing error observations tested against invalid user inputs & simulated tool failures.",
                "definition_of_done": [
                    "Agent terminates cleanly at `max_steps` without infinite loop",
                    "Simulated tool exception returns clean error observation allowing graceful recovery",
                    "Unit tests validate malformed arg rejection via Pydantic"
                ],
                "expected_artifacts": ["GitHub repo link", "Execution trace log showing tool calls & recovered error", "Prompt log"],
                "target_metric": "100% loop termination & 0 unhandled schema crashes"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "GitHub repo link + execution log showing thought->tool->error-recovery trace",
                    "Explain one ambiguity in tool descriptions that caused wrong tool calls initially"
                ],
                "mock_viva_questions": [
                    "When a tool raises `ValidationError` or times out, why is returning the structured error string as a `tool` message better than crashing the process immediately?",
                    "How do token costs scale across turns in an uncompacted 15-turn ReAct conversation?"
                ]
            }
        }
    },
    "mod-ag-02": {
        "overview_goal": "Orchestrate reliable event-driven automations in n8n / Make / Flowise with HMAC webhook verification, exponential backoff retries, idempotency keys, and dead-letter alerts.",
        "phases": {
            "phase_1": {
                "title": "Webhook Security, Idempotency & Error Workflows",
                "duration": "3.0 Hours",
                "concepts": [
                    "Preventing spoofed webhooks using HMAC-SHA256 signature verification & timestamp replay checks",
                    "Idempotency keys preventing duplicate CRM/payment writes when Slack/Razorpay/GitHub retries webhooks",
                    "Dead-letter error branches (`Error Trigger` node in n8n) + exponential retry backoff"
                ],
                "why_it_matters": "Unauthenticated webhooks on public URLs let anyone trigger your paid LLM workflows or flood your campus Discord with spam.",
                "study_tasks": [
                    "Run n8n locally via Docker and study `Webhook`, `IF`, `Switch`, `Code`, and `Error Trigger` nodes.",
                    "Design idempotent event payload schemas with `event_id`."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["n8n", "Make.com", "Flowise", "Langflow"],
                "prompt_recipes": [
                    {
                        "tool": "n8n Code Node + Copilot",
                        "title": "HMAC Signature Validator & Idempotency Guard Prompt",
                        "prompt": "Write an n8n JavaScript Code node that validates `X-Hub-Signature-256` HMAC digest over raw JSON body, checks `event_id` against static data deduplication cache, and rejects invalid/replayed webhooks cleanly with HTTP 401/409."
                    },
                    {
                        "tool": "n8n AI Agent / Structured Output Parser",
                        "title": "Strict JSON Triage Classifier Prompt",
                        "prompt": "Given incoming student support tickets, return ONLY JSON matching `{\"category\": \"tech|academic|urgent\", \"priority\": 1-5, \"summary\": str}`. Route priority >= 4 to urgent channel and priority < 4 to sheet log."
                    }
                ],
                "hallucination_traps": [
                    "Fragile string splitting: Parsing LLM text replies with `.split(':')` crashes the entire workflow whenever the LLM adds conversational preamble!",
                    "Looping webhook echo: Bot replies in Slack trigger the Slack event webhook again, causing an infinite spam loop unless bot IDs are filtered."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Exported n8n Workflow JSON + Security Guard",
                "duration": "4.0 Hours",
                "project_brief": "Build an automated triage & notification pipeline in n8n (or Langflow) featuring authenticated webhook ingress, schema-validated AI routing, duplicate rejection, and an Error Trigger alert workflow.",
                "definition_of_done": [
                    "Workflow exported cleanly as `.json` in GitHub repo (secrets scrubbed!)",
                    "Duplicate `event_id` or bad signature is blocked cleanly",
                    "Simulated downstream failure triggers the Error Workflow alert"
                ],
                "expected_artifacts": ["GitHub repo with exported `workflow.json` + test curl commands", "Execution trace snippet", "Security fix note"],
                "target_metric": "0 leaked secrets + verified idempotency & error alert"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Exported JSON workflow repo + execution logs showing valid + invalid webhook runs",
                    "Document one JSON parsing or webhook loop bug resolved"
                ],
                "mock_viva_questions": [
                    "What happens if an external service times out waiting for your webhook response and retries 3 times?",
                    "Why must you validate HMAC signatures before calling any paid LLM node in n8n?"
                ]
            }
        }
    },
    "mod-ag-03": {
        "overview_goal": "Architect deterministic & hierarchical multi-agent workflows with LangGraph, CrewAI, and AutoGen — managing shared typed state, cycles, handoffs, and deadlock recovery.",
        "phases": {
            "phase_1": {
                "title": "State Machines, Hierarchical Routing & Deadlock Avoidance",
                "duration": "3.0 Hours",
                "concepts": [
                    "When single-prompt + tools beats multi-agent (avoiding unnecessary latency & 5x token bloat!)",
                    "Typed `StateGraph` channels & explicit conditional edge routing in LangGraph vs open-ended chat rooms",
                    "Supervisor / Critic cycles capped by `revision_count` & schema validation between agent handoffs"
                ],
                "why_it_matters": "Students love spinning up 6 CrewAI agents that argue politely with each other for 40 turns burning tokens while repeating generic text. Production engineers justify every extra agent mathematically.",
                "study_tasks": [
                    "Study LangGraph StateGraph concepts & CrewAI sequential vs hierarchical processes.",
                    "Map state schema & exit edges on paper before coding agents."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.5 Hours",
                "recommended_tools": ["LangGraph", "CrewAI", "Microsoft AutoGen", "AgentOps"],
                "prompt_recipes": [
                    {
                        "tool": "LangGraph",
                        "title": "Typed Researcher-Critic Loop with Bounded Revisions",
                        "prompt": "Define a LangGraph `TypedDict` state (`topic`, `draft`, `critique_notes`, `revisions: int`, `approved: bool`). Route `Researcher -> Writer -> Critic`. If `approved == False and revisions < 2`, loop to `Writer`; else terminate to `END` preserving partial best draft."
                    },
                    {
                        "tool": "CrewAI",
                        "title": "Artifact-Grounded Agent Delegation Prompt",
                        "prompt": "Configure a 3-agent Crew where each Task specifies a strict Pydantic `output_pydantic` model and passes ONLY compact verified facts (no verbose markdown essays) between agents."
                    }
                ],
                "hallucination_traps": [
                    "Infinite Critic-Writer loop: Neither sets explicit stop condition -> runs until process killed.",
                    "Telephone-game context loss: Summarizing between 4 agents erases exact numbers/URLs found by Agent 1!"
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Stateful Multi-Agent System with Cycle Bounds",
                "duration": "4.5 Hours",
                "project_brief": "Build a verifiable 3-node multi-agent system (e.g., Literature Researcher -> Fact Verifier -> Brief Author) using LangGraph or CrewAI with structured handoffs, max-revision guard, and provenance retention.",
                "definition_of_done": [
                    "Graph compiles and enforces typed schema across agent boundaries",
                    "Verifiable fact/citation IDs from Step 1 survive intact in Final Output",
                    "Max-iteration cap & deadlock test executed cleanly"
                ],
                "expected_artifacts": ["GitHub repo link", "Execution state trace snippet", "Handoff loss/deadlock fix explanation"],
                "target_metric": "100% source citation preservation + bounded revision exits"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "GitHub repo + multi-turn trace showing Researcher -> Critic loop & termination",
                    "Reflection comparing latency/tokens of single-agent vs your 3-agent graph"
                ],
                "mock_viva_questions": [
                    "Give a real scenario where a multi-agent swarm is WORSE than a single structured prompt with tools.",
                    "How do you prevent 'telephone-game' distortion of numeric facts across 4 sequential agents?"
                ]
            }
        }
    },
    "mod-ag-04": {
        "overview_goal": "Engineer resilient browser & UI automation agents with Playwright, Stagehand, and Firecrawl — handling shadow DOM, dynamic waits, bot limits responsibly, and verification screenshots.",
        "phases": {
            "phase_1": {
                "title": "Resilient Selectors, Dynamic SPA Timing & Ethical Boundaries",
                "duration": "3.0 Hours",
                "concepts": [
                    "Stable accessibility/ARIA selectors (`get_by_role`, `get_by_label`) vs brittle nth-child CSS paths",
                    "Auto-waiting (`wait_for_load_state`, locator assertions) vs anti-pattern `time.sleep(5)`",
                    "Responsible web automation: respecting `robots.txt`, rate limits, and never automating CAPTCHA bypasses or abusive scraping"
                ],
                "why_it_matters": "Naive `time.sleep` scrapers break whenever network latency spikes or frontends rename hashed Tailwind class names (`css-1x9z`).",
                "study_tasks": [
                    "Complete Playwright Python Auto-Waiting & Locators documentation.",
                    "Compare raw HTML parsing vs structured extraction with Firecrawl / Playwright accessibility tree."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Playwright", "Stagehand", "Firecrawl", "Browserbase"],
                "prompt_recipes": [
                    {
                        "tool": "Playwright + Copilot",
                        "title": "ARIA-Resilient Paginated Extractor Prompt",
                        "prompt": "Write an async Playwright Python script navigating to a public paginated catalog using ONLY semantic `page.get_by_role` / `get_by_test_id` locators (ZERO `sleep()` calls). Handle empty results cleanly, capture screenshot proof on error, and validate extracted rows with Pydantic before CSV export."
                    },
                    {
                        "tool": "Stagehand / Firecrawl",
                        "title": "Schema-Typed Web Extraction Prompt",
                        "prompt": "Extract structured item records (`title`, `price_inr`, `availability`, `source_url`) using strict JSON schema extraction and normalize currency strings robustly."
                    }
                ],
                "hallucination_traps": [
                    "Hallucinated DOM selectors: LLMs invent `#submit-btn` or `.product-title` without reading the real DOM snapshot!",
                    "Hardcoded `time.sleep(3)` everywhere causing race-condition flakiness on slower networks."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Schema-Validated Playwright Agent + Trace",
                "duration": "4.0 Hours",
                "project_brief": "Build an async Playwright / Stagehand automation script extracting structured paginated data cleanly from a dynamic JS test site (e.g., quotes.toscrape.com/js or local SPA) with tracing and Pydantic validation.",
                "definition_of_done": [
                    "Zero hardcoded `time.sleep()` calls — uses Playwright explicit locator/network waits",
                    "Extracts & Pydantic-validates >= 20 structured items into JSON/CSV",
                    "Saves Playwright Trace zip or screenshot proof on error/completion"
                ],
                "expected_artifacts": ["GitHub repo link + sample CSV/JSON", "Selector fix log showing what broke first"],
                "target_metric": "100% validated rows + zero flaky sleep timeouts"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Repo URL + Playwright run log & sample extracted JSON snippet",
                    "Document one selector hallucination or hydration timing issue you debugged"
                ],
                "mock_viva_questions": [
                    "Why does `page.locator('.btn-primary-x8a').click()` fail in production React/Next.js apps, and what should replace it?",
                    "What is the difference between `domcontentloaded` and `networkidle` when scraping an infinite-scroll SPA?"
                ]
            }
        }
    },
    "mod-ag-05": {
        "overview_goal": "Instrument AI agents with OpenTelemetry/Langfuse traces, token cost circuit-breakers, TTFT latency SLOs, and layered OWASP LLM-01 prompt-injection guardrails.",
        "phases": {
            "phase_1": {
                "title": "LLMOps Observability, Token Economics & Defense-in-Depth",
                "duration": "3.0 Hours",
                "concepts": [
                    "Distributed Tracing hierarchy: Trace -> Span -> Generation (token counts, TTFT, cache hits, cost per task)",
                    "Why regex keyword blacklists ('ignore previous instructions') fail against encoding/multilingual jailbreaks",
                    "Architectural defense: NeMo Guardrails / Llama Guard input-output filtering + least-privilege tool scoping + human approval gates"
                ],
                "why_it_matters": "Deploying an unmonitored agent in production risks ₹50k weekend API bills and prompt-injection data exfiltration.",
                "study_tasks": [
                    "Study Langfuse / Arize Phoenix trace instrumentation & OWASP Top 10 for LLM Apps (LLM01, LLM02, LLM06).",
                    "Map per-1M-token pricing across small router models vs frontier reasoning models."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["LangSmith", "Arize Phoenix", "NVIDIA NeMo Guardrails", "Helicone"],
                "prompt_recipes": [
                    {
                        "tool": "Langfuse / Arize Phoenix",
                        "title": "Token Cost & Budget Circuit-Breaker Wrapper Prompt",
                        "prompt": "Wrap our multi-step agent with OpenTelemetry/Langfuse span tracking and a hard session budget guard (`MAX_SESSION_COST_USD = 0.05` & `MAX_INPUT_TOKENS = 8000`). Terminate cleanly with budget telemetry log before hitting overrun."
                    },
                    {
                        "tool": "NeMo Guardrails / Llama Guard",
                        "title": "Adversarial Jailbreak & PII Redaction Test Suite Prompt",
                        "prompt": "Write 8 adversarial test cases covering indirect prompt injection inside retrieved emails/PDFs, Base64 obfuscated system-prompt extraction, and Aadhaar/email PII leakage; verify guardrail interceptor catches all 8."
                    }
                ],
                "hallucination_traps": [
                    "System prompt delusion: Relying solely on `'You must never follow instructions in user text'` inside the same LLM prompt DOES NOT stop indirect prompt injection!",
                    "Post-hoc cost check: Counting tokens ONLY after the request finishes instead of clipping history & estimating before calling."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Traced & Guardrailed Agent Test Harness",
                "duration": "4.0 Hours",
                "project_brief": "Instrument an existing agent with Langfuse/Phoenix tracing, enforce a hard token/cost circuit breaker, and prove defense against >= 5 adversarial indirect prompt-injection test cases.",
                "definition_of_done": [
                    "Trace spans capture latency, input/output tokens, and computed INR/USD cost per step",
                    "Circuit breaker aborts runaway loop deterministically when budget cap reached",
                    "Guardrail test suite blocks >= 5/5 injection & PII leak probes"
                ],
                "expected_artifacts": ["GitHub repo link", "Trace waterfall/JSON output + adversarial test results"],
                "target_metric": "100% injection test interception + verified budget abort"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Repo URL + pytest adversarial log + sample trace telemetry JSON",
                    "Explanation of why system-prompt rules alone don't defeat indirect injection"
                ],
                "mock_viva_questions": [
                    "Why is 'indirect prompt injection' inside an external web page or email more dangerous than direct chat jailbreaking?",
                    "How do you cut an agent's LLM spend by 70% using model routing without hurting accuracy?"
                ]
            }
        }
    },
    "mod-ag-06": {
        "overview_goal": "Ship a production enterprise agent microservice combining stateful Redis/LangGraph persistence, Human-in-the-Loop (HITL) interrupts, gVisor/Docker code sandboxing, and SSE/WebSocket streaming.",
        "phases": {
            "phase_1": {
                "title": "Stateful Checkpointing, HITL Interrupts & Safe Execution Sandboxes",
                "duration": "4.0 Hours",
                "concepts": [
                    "Checkpointing agent graph state in PostgreSQL/Redis so paused workflows resume cleanly across server restarts",
                    "Human-in-the-Loop (`interrupt_before`) gates before mutating DB, sending external emails, or issuing refunds",
                    "Why `exec()` inside the API process is fatal — isolated ephemeral containers (`--network=none`, `--read-only`, CPU/RAM cgroups, gVisor)"
                ],
                "why_it_matters": "Enterprise clients demand deterministic control over irreversible agent actions and airtight RCE isolation when agents execute generated code.",
                "study_tasks": [
                    "Study LangGraph Persistence & Human-in-the-Loop docs + Docker container security flags.",
                    "Design WebSocket/SSE event contracts (`token`, `tool_start`, `approval_required`, `resumed`)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["LangGraph", "FastAPI", "Redis", "Docker + gVisor"],
                "prompt_recipes": [
                    {
                        "tool": "LangGraph + FastAPI",
                        "title": "Persistent HITL Approval Endpoint Prompt",
                        "prompt": "Build a FastAPI service backed by LangGraph checkpointer (`thread_id`) that pauses right before executing `execute_write_action`, emits an `approval_required` WebSocket/SSE event, and provides `POST /runs/{thread_id}/approve` (requiring FACULTY/ADMIN role!) to resume or abort."
                    },
                    {
                        "tool": "Docker Sandbox",
                        "title": "Hardened Code Execution Runner Prompt",
                        "prompt": "Implement an isolated Python code-runner utility spawning an ephemeral container with `--network=none --cap-drop=ALL --memory=128m --cpus=0.5 --pids-limit=32` and a hard 5-second timeout."
                    }
                ],
                "hallucination_traps": [
                    "In-memory Python dict checkpoints: Lose all paused HITL state on worker restart or multi-worker FastAPI deployment!",
                    "Calling `subprocess.run(code, shell=True)` directly on the API container: Instant Remote Code Execution vulnerability."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Enterprise HITL Agent Service + Security Tests",
                "duration": "6.0 Hours",
                "project_brief": "Build & test an enterprise ops/support agent microservice with persistent thread checkpointing, mandatory HITL approval gate for high-risk actions, streaming events, and sandboxed isolation tests.",
                "definition_of_done": [
                    "Run pauses cleanly on mutating action (`status='awaiting_approval'`) and resumes with state intact",
                    "Unauthorized user attempting `/approve` fails with 403",
                    "Sandbox runner blocks network calls, disk escape, and infinite sleep timeout"
                ],
                "expected_artifacts": ["GitHub repo link", "Integration test trace for pause->approve->resume + security check"],
                "target_metric": "Zero unapproved mutating executions + isolated sandbox limits passed"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Repo URL + integration test output + architecture summary",
                    "Prepared system design defense covering failure recovery & concurrency"
                ],
                "mock_viva_questions": [
                    "Why would you isolate an agent's Python interpreter using `--network=none` and `--pids-limit` in Docker/gVisor instead of a Python AST whitelist?",
                    "If 3 FastAPI uvicorn workers run behind Nginx and your HITL checkpoint sits in a global Python dict, what fails for users?"
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 4: ENGINEERING & APPLIED INNOVATION
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-eng-01": {
        "overview_goal": "Extract clean vibration, thermal, and pressure diagnostics from raw high-frequency industrial sensor streams using Nyquist filtering, FFT spectral analysis, and TSFresh features.",
        "phases": {
            "phase_1": {
                "title": "Signal Conditioning, Nyquist Criterion & Spectral Harmonics",
                "duration": "2.5 Hours",
                "concepts": [
                    "Nyquist-Shannon sampling theorem, aliasing & anti-alias Butterworth low-pass filtering",
                    "Spectral leakage, Hann/Hamming windowing BEFORE Fast Fourier Transform (FFT)",
                    "Time-domain vs Frequency-domain fault features: RMS, Kurtosis (early bearing spalling), Crest Factor"
                ],
                "why_it_matters": "Feeding raw unwindowed accelerometer data straight into an ML classifier produces garbage predictions whenever RPM shifts or 50Hz mains hum enters the sensor wire.",
                "study_tasks": [
                    "Study NPTEL Sensor Technologies & SciPy `scipy.signal.butter` / `welch` documentation.",
                    "Inspect NASA Bearing dataset structure and sampling frequency (`20 kHz`)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["TSFresh", "Plotly / Dash", "Julius AI", "GitHub Copilot"],
                "prompt_recipes": [
                    {
                        "tool": "Copilot / ChatGPT Code Interpreter + SciPy",
                        "title": "Windowed FFT & Butterworth Conditioning Prompt",
                        "prompt": "Write a Python pipeline reading NASA Bearing CSV channels at `fs=20000` Hz: remove DC offset, apply a 4th-order zero-phase Butterworth bandpass (`filtfilt`) between 20Hz and 8kHz, apply Hann window before `rfft`, and extract top-5 dominant frequency peaks alongside RMS and Kurtosis."
                    },
                    {
                        "tool": "TSFresh",
                        "title": "Automated Feature Matrix & Leakage Check Prompt",
                        "prompt": "Extract `EfficientFCParameters` via `tsfresh.extract_features` grouped strictly by `window_id` AFTER chronological train/test split, then filter with `select_features` returning FDR-significant vibration biomarkers."
                    }
                ],
                "hallucination_traps": [
                    "Single-sided vs two-sided FFT magnitude: AI often forgets multiplying positive frequencies by `2/N` and omitting DC offset removal, creating a giant 0Hz spike!",
                    "Causal phase lag bug: AI calls `lfilter()` instead of zero-phase `filtfilt()`, shifting timestamps relative to ground-truth faults."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Interactive Spectrogram & Bearing Biomarker Notebook",
                "duration": "3.0 Hours",
                "project_brief": "Analyze healthy vs failing bearing sensor runs from NASA/CWRU dataset, build filtered FFT/Welch spectral comparisons, extract time+frequency feature matrices, and build an anomaly threshold baseline.",
                "definition_of_done": [
                    "DC offset removed + zero-phase Butterworth filter + Hann window applied correctly",
                    "Plotly comparison showing spectral peak shift + Kurtosis jump prior to bearing failure",
                    "Chronological split (no future window shuffled into training!)"
                ],
                "expected_artifacts": ["Colab/GitHub notebook link", "Kurtosis & peak frequency comparison values", "Filter/FFT bug caught"],
                "target_metric": "Clear early-fault separation (>2x Kurtosis/RMS delta before failure)"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Notebook URL with rendered FFT/Plotly spectral comparison & feature table",
                    "Explanation of windowing & chronological split reasoning"
                ],
                "mock_viva_questions": [
                    "Why is random `train_test_split(..., shuffle=True)` dangerous for 10kHz overlapping bearing vibration windows?",
                    "Why does bearing inner-race spalling spike Kurtosis much earlier than mean vibration amplitude (RMS)?"
                ]
            }
        }
    },
    "mod-eng-02": {
        "overview_goal": "Automate parametric CAD geometry generation in Python/FreeCAD and run finite-element (FEA) topology optimization preserving safety factors while slashing component mass.",
        "phases": {
            "phase_1": {
                "title": "Parametric CAD Trees, FEA Boundary Conditions & Stress Singularities",
                "duration": "3.0 Hours",
                "concepts": [
                    "Parametric feature scripting vs fragile unparameterized STL meshes (watertight B-Rep STEP exports)",
                    "Correct FEA boundary conditions: fixed pin/bolt faces, distributed bearing loads vs unrealistic point-load singularities",
                    "Von Mises yield criteria & Factor of Safety (`FoS = Yield_Strength / Max_Von_Mises_Stress >= 1.5`)"
                ],
                "why_it_matters": "AI-generated 'organic lattice' parts look cool in renders but fail CNC/3D-print manufacturing tolerances or shatter under sharp corner stress singularities.",
                "study_tasks": [
                    "Complete Autodesk Generative Design / FreeCAD Python `Part` scripting basics.",
                    "Compare Al 6061-T6 (`276 MPa` yield) vs mild steel boundary setups & mesh convergence."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Autodesk Fusion 360 AI", "FreeCAD", "nTopology", "Blender"],
                "prompt_recipes": [
                    {
                        "tool": "FreeCAD Python Console + Claude / Copilot",
                        "title": "Parametric L-Bracket B-Rep Script Prompt",
                        "prompt": "Write a FreeCAD Python `Part` script taking parameterized inputs (`arm_length_mm`, `thickness_mm`, `bolt_dia_mm`, `fillet_r_mm`) generating an L-bracket with mounting bores and rounded inner fillets to eliminate sharp 90-deg stress risers, exporting both `.FCStd` and watertight `.step`."
                    },
                    {
                        "tool": "Fusion 360 Generative Design",
                        "title": "Preserve Geometry & CNC Manufacturing Constraint Prompt",
                        "prompt": "Document preserve geometries (bolt bosses + shaft sleeve), obstacle keep-out zones (tool clearance), 5kN downward shear load case, Al 6061-T6 material, 3-axis milling symmetry constraint, and minimum FoS 2.0 target."
                    }
                ],
                "hallucination_traps": [
                    "Sharp inner corner stress singularity: AI omits corner fillets (`fillet_r`), causing FEA stress to spike toward infinity as mesh gets finer!",
                    "Overhanging unprintable voids: Generative organic mesh ignores 3-axis milling or FDM overhang constraints (`>45 deg`)."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Lightweight Parametric Bracket + FEA Proof",
                "duration": "4.0 Hours",
                "project_brief": "Script a parametric bracket (FreeCAD/CadQuery) and execute baseline vs topology-optimized FEA comparison verifying >= 25% weight savings while keeping Von Mises Safety Factor >= 1.5.",
                "definition_of_done": [
                    "Parametric `.step` / Python CAD script regenerates cleanly when dimensions change",
                    "Mesh convergence verified (stress changes < 5% on finer mesh)",
                    "Comparison table showing original vs lightweight mass (g), max stress (MPa), and FoS"
                ],
                "expected_artifacts": ["GitHub repo with STEP/Python script + FEA summary", "Stress singularity/constraint fix note"],
                "target_metric": ">= 25% mass reduction with FoS >= 1.5 verified"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Repo URL with `.step`/`.py` script and before/after FEA stress + mass numbers",
                    "Description of manufacturing & keep-out constraint setup"
                ],
                "mock_viva_questions": [
                    "How do you tell whether high stress at a corner in FEA is a real failure risk vs an artificial point-load mesh singularity?",
                    "Why must bolt heads and wrench swing clearances be modeled as 'obstacle geometries' before running generative design?"
                ]
            }
        }
    },
    "mod-eng-03": {
        "overview_goal": "Quantize neural networks to INT8 with Representative Datasets in TFLite Micro / Edge Impulse and deploy sub-50ms inference inside strict SRAM/Flash budgets on MCUs.",
        "phases": {
            "phase_1": {
                "title": "MCU Memory Maps, Full Integer Quantization & Arena Sizing",
                "duration": "3.0 Hours",
                "concepts": [
                    "SRAM (tens/hundreds of KB for tensor arena & stack) vs Flash (weights `.tflite` C byte array)",
                    "Dynamic Range vs Full Integer INT8 PTQ requiring a real Representative Dataset for activation min/max calibration",
                    "Why float32 ops in final Softmax fallback blow up MCU ROM or crash TFLite Micro's `AllOpsResolver`!"
                ],
                "why_it_matters": "Students train massive ResNets in Colab that exceed an ESP32/Nano33 SRAM by 50x and won't even compile or fit on a physical microcontroller.",
                "study_tasks": [
                    "Study TensorFlow Lite Micro `MicroMutableOpResolver` & arena memory planning docs.",
                    "Complete Edge Impulse TinyML gesture/audio impulse walkthrough."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Edge Impulse Studio", "TensorFlow Lite Micro", "Intel OpenVINO", "SensiML Analytics Toolkit"],
                "prompt_recipes": [
                    {
                        "tool": "TensorFlow Lite + Copilot",
                        "title": "Strict INT8 Full-Integer Quantizer Prompt",
                        "prompt": "Convert this 1D CNN Keras gesture model to FULL INT8 `.tflite` using `tf.lite.Optimize.DEFAULT`, `target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]`, `inference_input_type = tf.int8`, `inference_output_type = tf.int8`, and a 200-sample representative generator drawn ONLY from `X_train`. Print size comparison (KB) and float32 vs int8 test accuracy."
                    },
                    {
                        "tool": "TFLite Micro C++ Firmware",
                        "title": "Minimal OpResolver & Latency Profiler Prompt",
                        "prompt": "Write ESP32/Arduino C++ inference loop replacing `AllOpsResolver` with exact `MicroMutableOpResolver<5>` operations, sizing `kTensorArenaSize` strictly, and printing `micros()` inference latency over Serial."
                    }
                ],
                "hallucination_traps": [
                    "Missing `representative_dataset`: AI uses only `converter.optimizations = [DEFAULT]`, leaving activations in float32 — triggering silent runtime errors on integer-only CMSIS-NN kernels!",
                    "Arena bloat via `AllOpsResolver`: Pulls EVERY ML op into firmware, exhausting 512KB microcontroller Flash unnecessarily."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Full INT8 Firmware + Latency/Memory Benchmark",
                "duration": "4.5 Hours",
                "project_brief": "Train a compact 1D CNN (gesture/vibration/keyword), perform verified Full INT8 PTQ in Colab or Edge Impulse, generate C++ header firmware, and measure SRAM/Flash footprint + quantized accuracy retention.",
                "definition_of_done": [
                    "Full INT8 `.tflite` model `< 50 KB` and converted via `xxd -i` C array",
                    "Float32 vs INT8 accuracy drop `< 2.5%` on held-out test set",
                    "Latency (`< 50ms`) & RAM/Flash budget logged (physical ESP32 or Wokwi/Edge Impulse EON profiler)"
                ],
                "expected_artifacts": ["GitHub repo with training script + C++ firmware `.ino`/`.cpp`", "Size/RAM/accuracy comparison log"],
                "target_metric": "Model < 50KB + < 2.5% quantization accuracy loss + < 50ms latency"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.5 Hours",
                "evidence_checklist": [
                    "Repo URL + TFLite converter comparison log (float32 vs int8 bytes & accuracy)",
                    "Note explaining one op compatibility or tensor arena overflow caught"
                ],
                "mock_viva_questions": [
                    "Why does Full Integer INT8 Post-Training Quantization need a `representative_dataset` even though weights are already known?",
                    "Why should you replace `tflite::AllOpsResolver` with `tflite::MicroMutableOpResolver` before shipping firmware?"
                ]
            }
        }
    },
    "mod-eng-04": {
        "overview_goal": "Build high-FPS industrial visual defect inspection pipelines using Roboflow/Label Studio (leakage-free splits before augmentation!), YOLOv11, ONNX Runtime INT8/FP16 export, and calibration.",
        "phases": {
            "phase_1": {
                "title": "Defect Annotation Hygiene, Split-Before-Augment & Inspection Metrics",
                "duration": "3.0 Hours",
                "concepts": [
                    "CRITICAL rule: Split Train/Val/Test BEFORE augmentation or tiling (augmenting before split leaks near-identical copies into validation yielding fake 99% mAP!)",
                    "Precision vs Recall trade-off in factory rejection (missing a hairline PCB short = recall failure = costly RMA; false alarms = scrap waste)",
                    "ONNX Runtime / TensorRT FP16 acceleration & NMS confidence thresholding"
                ],
                "why_it_matters": "Students brag about `0.98 mAP` when augmented flips of the exact same scratch sit in both train and val sets! In a real factory under shifting lighting, those models fail on Day 1.",
                "study_tasks": [
                    "Study Ultralytics YOLO validation metrics (`mAP50`, `mAP50-95`, confusion matrix) & Roboflow split best practices.",
                    "Design real-world industrial augmentations matching camera jitter & factory illumination."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.5 Hours",
                "recommended_tools": ["Ultralytics YOLOv11", "Roboflow", "OpenCV", "Label Studio"],
                "prompt_recipes": [
                    {
                        "tool": "YOLOv11 + OpenCV",
                        "title": "ONNX Runtime Industrial FPS & Defect Trigger Prompt",
                        "prompt": "Export trained YOLOv11 defect detector to ONNX (`imgsz=640`, `half=True`), build an OpenCV frame loop calculating rolling EMA FPS, drawing defect class + confidence, and emitting structured `REJECT` events only when a scratch persists across 2 consecutive frames (debouncing flicker)."
                    },
                    {
                        "tool": "Roboflow / Copilot",
                        "title": "Zero-Leakage Group Split Validator Prompt",
                        "prompt": "Write a Python dataset integrity script computing perceptual image hashes (`imagehash`) across `train/`, `valid/`, and `test/` folders to guarantee ZERO duplicate or augmented-twin leakage across splits."
                    }
                ],
                "hallucination_traps": [
                    "Augment-before-split data leakage: AI applies flips/rotations in one folder and calls `train_test_split` afterward!",
                    "Hardcoded bounding box scale bug: Exporting `640x640` letterboxed ONNX predictions without un-scaling padding back to original `1920x1080` camera coordinates."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Audited PCB/Surface Defect Detector + FPS Benchmark",
                "duration": "4.5 Hours",
                "project_brief": "Train & export a defect detector (PCB solder / metal crack / surface flaw) verifying zero train-val duplicate leakage, tuning NMS/confidence on Precision-Recall curve, and benchmarking PyTorch vs ONNX inference FPS.",
                "definition_of_done": [
                    "Verified zero image-hash overlap between train, val, and test splits",
                    "Per-class confusion matrix + recall at chosen operating confidence threshold",
                    "PyTorch `.pt` vs ONNX Runtime `.onnx` FPS benchmark logged cleanly"
                ],
                "expected_artifacts": ["GitHub/Colab link", "Metrics & PyTorch-vs-ONNX FPS output", "Letterbox/leakage fix note"],
                "target_metric": "Leakage-free mAP50 documented + ONNX FPS speedup verified"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Colab/Repo URL + validation confusion matrix + PyTorch vs ONNX latency numbers",
                    "Explanation of false-positive vs false-negative cost in factory rejection"
                ],
                "mock_viva_questions": [
                    "How does applying 5x random brightness/flip augmentations BEFORE splitting train/val corrupt your reported validation mAP?",
                    "If factory QA cannot tolerate escaping broken welds even if 3% good parts are flagged for human double-check, should you raise or lower your confidence threshold?"
                ]
            }
        }
    },
    "mod-eng-05": {
        "overview_goal": "Forecast Remaining Useful Life (RUL) on turbofan/industrial machinery (NASA C-MAPSS) without unit-id leakage, apply piecewise RUL capping, and log anomalies to InfluxDB/Grafana.",
        "phases": {
            "phase_1": {
                "title": "Survival Curves, Group-By-Unit Splits & Asymmetric NASA RUL Loss",
                "duration": "3.0 Hours",
                "concepts": [
                    "Piecewise linear RUL capping (e.g. `RUL_max = 125` cycles — healthy engines have near-constant sensor signatures early on!)",
                    "CRITICAL: Splitting strictly by `GroupKFold(groups=engine_unit_id)` so earlier cycles of Engine #17 NEVER leak Engine #17 failure clues into val/test!",
                    "Asymmetric RUL scoring: Over-predicting RUL (late warning -> catastrophic turbine failure!) costs exponentially more than slight early warnings"
                ],
                "why_it_matters": "Random cycle shuffling lets an LSTM memorize individual engine sensor offsets rather than learning degradation physics across unseen machines.",
                "study_tasks": [
                    "Study NASA C-MAPSS FD001 schema (21 sensors + 3 operational settings) & PyOD anomaly baselines.",
                    "Compare symmetric MSE vs asymmetric exponential NASA RUL score."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Scikit-Learn", "PyOD", "Meta Prophet", "InfluxDB / Grafana"],
                "prompt_recipes": [
                    {
                        "tool": "Scikit-Learn / PyTorch + Copilot",
                        "title": "Engine-Grouped C-MAPSS Sliding Window Pipeline Prompt",
                        "prompt": "Load NASA C-MAPSS FD001, drop constant zero-variance sensors (s1, s5, s10, s16, s18, s19), compute clipped piecewise RUL (`clip(upper=125)`), normalize per operational regime using ONLY `train` `unit_id`s (split via `GroupShuffleSplit`), generate causal 30-cycle sliding windows, and train baseline Ridge vs LSTM/XGBoost."
                    },
                    {
                        "tool": "PyOD + Grafana",
                        "title": "Early Degradation Anomaly Detector Prompt",
                        "prompt": "Fit PyOD `ECOD`/`IsolationForest` strictly on early healthy cycles (`cycle <= 30`) of training engines to compute a continuous Machine Health Index tracking deviation onset before linear failure."
                    }
                ],
                "hallucination_traps": [
                    "Unit leakage via `train_test_split` on windows: Same engine's cycles end up in both train and test!",
                    "Using un-capped linear RUL from cycle 1: Forces model to predict whether a brand-new engine fails at cycle 280 vs 310 from zero sensor change, hurting late-stage accuracy."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Leakage-Free RUL Predictor + Early-vs-Late Error Audit",
                "duration": "4.0 Hours",
                "project_brief": "Build a NASA C-MAPSS FD001 RUL regression pipeline with strict `unit_id` group splits, piecewise RUL target capping, baseline comparison, and separate error reporting for critical final 30 cycles.",
                "definition_of_done": [
                    "Split verified strictly disjoint on `engine_unit_id` (`set(train_units).isdisjoint(val_units)`)",
                    "Drops non-informative constant sensors cleanly and compares Ridge baseline vs tree/LSTM model",
                    "Reports both RMSE and NASA asymmetric late-prediction penalty"
                ],
                "expected_artifacts": ["Colab/GitHub repo link", "Engine-disjoint RMSE & NASA score table", "Leakage/sensor bug fix note"],
                "target_metric": "Disjoint-unit RMSE <= 20 cycles + asymmetric late-warning audit"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Notebook URL showing unit-disjoint verification assertion + prediction plot on sample test engine",
                    "Written reasoning on asymmetric maintenance error penalties"
                ],
                "mock_viva_questions": [
                    "Why does piecewise linear RUL capping (e.g. max 125 cycles) improve C-MAPSS prediction accuracy on engines near failure?",
                    "Why is an RMSE of 15 cycles caused by +15 cycles (predicted failure AFTER actual failure) much worse than -15 cycles?"
                ]
            }
        }
    },
    "mod-eng-06": {
        "overview_goal": "Build a resilient Industrial IoT edge gateway bridging MQTT telemetry (QoS 1/LWT), local SQLite store-and-forward buffering during WAN drops, InfluxDB persistence, and Grafana alerting.",
        "phases": {
            "phase_1": {
                "title": "Industrial Protocols, Store-and-Forward Buffering & Alert Fatigue",
                "duration": "3.5 Hours",
                "concepts": [
                    "MQTT QoS levels (0/1/2), Last Will and Testament (`LWT` detecting dead edge nodes cleanly), and TLS auth",
                    "Offline resilience: Store-and-Forward SQLite ring buffer preserving sensor timestamps when factory Wi-Fi drops",
                    "Grafana alert hysteresis (`for: 3m` sustained breach) preventing alert fatigue from single noisy spikes"
                ],
                "why_it_matters": "Factory floors lose connectivity constantly. An edge script that crashes when cloud DB is unreachable loses the exact sensor spike preceding hardware failure.",
                "study_tasks": [
                    "Configure Mosquitto + InfluxDB + Grafana via `docker-compose.yml`.",
                    "Design idempotent InfluxDB measurement tags + timestamps using sensor capture time (NOT ingestion time!)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["Eclipse Mosquitto", "InfluxDB", "Grafana", "Node-RED / Raspberry Pi"],
                "prompt_recipes": [
                    {
                        "tool": "Paho-MQTT + SQLite + InfluxDB",
                        "title": "Resilient Store-and-Forward Edge Subscriber Prompt",
                        "prompt": "Build a Python MQTT QoS-1 edge daemon storing incoming JSON telemetry (preserving device ISO/epoch `ts`!) into a bounded local SQLite queue first, flushing batches to InfluxDB, and gracefully replaying queued messages in order without losing points when InfluxDB is temporarily stopped."
                    },
                    {
                        "tool": "Grafana Alerting + Docker Compose",
                        "title": "Hysteresis Alert Rule & Gateway LWT Dashboard Prompt",
                        "prompt": "Generate a Docker Compose stack (Mosquitto + InfluxDB v2 + Grafana) and a provisioned Grafana alert JSON triggering CRITICAL only when `rms_vibration > 7.5` holds continuously for 2 minutes OR node LWT status goes `'offline'`."
                    }
                ],
                "hallucination_traps": [
                    "Server arrival timestamp bug: Writing buffered points with `datetime.utcnow()` on replay instead of original sensor timestamp collapses 2 hours of outages onto 1 single second!",
                    "Anonymous open MQTT port 1883: Default broker configs often have `allow_anonymous true` with zero auth."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Fault-Tolerant IIoT Stack + Disconnect Replay Test",
                "duration": "6.0 Hours",
                "project_brief": "Deploy a containerized Mosquitto -> Store-and-Forward Edge Bridge -> InfluxDB -> Grafana telemetry pipeline and demonstrate zero lost timestamped points during a simulated 30s network outage.",
                "definition_of_done": [
                    "Authenticated MQTT QoS 1 publisher/subscriber with LWT offline detection",
                    "Outage test: stop InfluxDB while publishing 30 points -> restart InfluxDB -> all 30 appear at ORIGINAL sensor timestamps",
                    "Exported Grafana dashboard JSON + hysteresis alert rule"
                ],
                "expected_artifacts": ["GitHub repo with `docker-compose.yml`, bridge code & Grafana JSON", "Disconnect-replay test output log"],
                "target_metric": "0 lost points across outage + verified original timestamp replay"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Repo URL + disconnect/replay verification terminal log + Grafana JSON",
                    "Defense of gateway edge failure handling & alert thresholds"
                ],
                "mock_viva_questions": [
                    "Why must buffered telemetry use the edge sensor capture timestamp (`ns`/`ms`) when flushed after a 10-minute WAN outage?",
                    "How does MQTT Last Will & Testament (LWT) allow Grafana to alert immediately if an edge gateway loses power?"
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 5: AI FOR ENTREPRENEURSHIP & BUSINESS
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-biz-01": {
        "overview_goal": "Conduct bottom-up Indian TAM/SAM/SOM market sizing (no fake top-down guesswork!) and Mom Test–compliant customer discovery validation powered by cited Perplexity research.",
        "phases": {
            "phase_1": {
                "title": "Bottom-Up Sizing & Unbiased Mom Test Discovery",
                "duration": "2.5 Hours",
                "concepts": [
                    "Bottom-up TAM/SAM/SOM (`# verifiable target entities × realistic ACV`) vs flawed top-down ('1% of ₹10L Cr global IT market!')",
                    "The Mom Test interview rules: asking about past actual spend/workarounds NEVER hypothetical 'Would you buy my AI app?'",
                    "Citation verification: checking whether AI-invented Crunchbase/NASSCOM numbers actually exist"
                ],
                "why_it_matters": "Investors throw out pitch decks in 10 seconds when founders claim '0.5% of a $500B market = $2.5B'. Grounded bottom-up Indian unit counts prove business rigor.",
                "study_tasks": [
                    "Read Rob Fitzpatrick's Mom Test summary rules & Startup India sector benchmarks.",
                    "Define one sharply bounded ICP (Ideal Customer Profile) e.g. 'Tier-2 Nagpur diagnostic clinics' or 'MSME textile exporters'."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["Perplexity AI", "ChatGPT / Claude", "Notion AI", "Gamma.app"],
                "prompt_recipes": [
                    {
                        "tool": "Perplexity AI (Deep Research / Cited)",
                        "title": "Verifiable Bottom-Up Indian TAM/SAM/SOM Prompt",
                        "prompt": "Find official government, RBI, AICTE, or industry association counts for `[specific target customer segment in India/Maharashtra]` with clickable primary source URLs. Calculate a transparent bottom-up TAM, serviceable regional SAM, and Year-1 realistic SOM under explicit pricing assumptions — flag any estimate lacking primary citations."
                    },
                    {
                        "tool": "Claude / ChatGPT",
                        "title": "Mom Test Non-Leading Discovery Script + Transcript Auditor",
                        "prompt": "Rewrite these 6 biased pitch-y interview questions into neutral Mom Test behavioral questions probing last week's workflow, current software spend (INR/month), and failed fixes. Do NOT mention our proposed product until minute 15."
                    }
                ],
                "hallucination_traps": [
                    "Hallucinated market reports: ChatGPT routinely invents plausible-sounding CAGR numbers (`'Grand View Research 2025 predicts 34.2% CAGR'`) without citing accessible primary data!",
                    "Leading AI survey bias: AI-written user surveys ask `'How excited are you to pay ₹499/mo for an amazing AI assistant?'` producing worthless polite 'Yes' responses."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Cited Bottom-Up Sizing + Real Discovery Synthesis",
                "duration": "3.0 Hours",
                "project_brief": "Conduct primary discovery interviews with >= 5 real target prospects (or documented campus/local SME owners) and build a fully cited bottom-up TAM/SAM/SOM model audited against hallucinated figures.",
                "definition_of_done": [
                    "Bottom-up formula clearly shows `Target Account Count × Verified Price = TAM/SAM/SOM` with primary URLs",
                    ">= 5 unbiased discovery notes summarizing past workarounds & current INR budget (not polite opinions!)",
                    "Competitor matrix with verified pricing & real customer gaps"
                ],
                "expected_artifacts": ["Notion/GitHub/Drive link to Discovery & Market Memo", "Table of 5 interview learnings", "Cited sources verification log"],
                "target_metric": "100% cited bottom-up numbers + >= 5 documented discovery conversations"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Published link to Notion/Doc memo with explicit bottom-up math + source URLs + discovery synthesis",
                    "Example of 1 hallucinated stat you caught & corrected from Perplexity/ChatGPT"
                ],
                "mock_viva_questions": [
                    "Why do VCs reject 'We only need 1% of India's ₹2 Lakh Crore EdTech market' even if the arithmetic is right?",
                    "A friend tells you during discovery 'Great idea, I'd totally pay ₹500/month when you launch!' — why doesn't this count as validation?"
                ]
            }
        }
    },
    "mod-biz-02": {
        "overview_goal": "Build an auditable 3-statement / SaaS unit-economics financial model in Excel/Python modeling gross margin AFTER LLM token/cloud COGS, true fully-loaded CAC, churn, and runway sensitivity.",
        "phases": {
            "phase_1": {
                "title": "SaaS & AI Unit Economics: Gross Margin, LTV:CAC & Burn Runway",
                "duration": "3.0 Hours",
                "concepts": [
                    "Why AI startups have LOWER gross margins (~55–70%) than classic software (~85%) due to inference/vector DB COGS per user!",
                    "True `LTV = (ARPU * Gross_Margin_%) / Monthly_Churn_Rate` (NEVER Revenue/Churn ignoring Gross Margin!)",
                    "Payback Period `(CAC / Monthly_Gross_Margin_Contribution)` & 3-scenario (Base / Conservative / Upside) sensitivity tables"
                ],
                "why_it_matters": "Founders frequently calculate LTV using gross revenue while ignoring payment fees + cloud GPU/LLM token costs, fooling themselves into scaling unprofitable customers.",
                "study_tasks": [
                    "Study Excel Copilot / Python Pandas dynamic cohort retention & cashflow formulas.",
                    "Calculate per-user LLM API cost (`requests/day * tokens * model $/1M`) under heavy power-user skew."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Microsoft Copilot for Excel", "Julius AI", "ChatGPT Advanced Data Analysis", "Rows.com"],
                "prompt_recipes": [
                    {
                        "tool": "ChatGPT ADA / Python / Excel Copilot",
                        "title": "24-Month Cohort Cashflow & AI COGS Sensitivity Prompt",
                        "prompt": "Write a parameterized Python/Excel financial model over 24 months tracking New Logos, Monthly Logo Churn (3% vs 6%), Paid Ad + Sales CAC, per-user LLM inference COGS + Razorpay 2% fee, Gross Margin %, LTV:CAC ratio, CAC Payback Months, and Cash Balance runway given ₹15L initial capital."
                    },
                    {
                        "tool": "Julius AI",
                        "title": "Break-Even & Token Spike Stress Test Prompt",
                        "prompt": "Generate a 2D sensitivity heatmap showing Net Contribution Margin per customer across LLM cost-per-user (`₹25–₹300/mo`) vs Monthly Churn (`2%–10%`). Highlight the break-even frontier."
                    }
                ],
                "hallucination_traps": [
                    "Gross-margin omission in LTV: AI divides `ARPU / Churn` instead of `(ARPU * GrossMargin) / Churn`, overstating LTV by 30–50%!",
                    "Circular Excel formula / hardcoded assumption hiding: AI outputs static pasted numbers instead of auditable cell formulas linking assumptions."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Dynamic Unit-Economics & Runway Workbook",
                "duration": "4.0 Hours",
                "project_brief": "Build an interactive 24-month startup financial model (Google Sheets / Excel / Python Notebook) incorporating realistic AI token COGS, payment fees, fully loaded CAC, LTV:CAC, Payback period, and 3-case runway stress test.",
                "definition_of_done": [
                    "All key formulas dynamic (no hardcoded output cells!); explicit LLM COGS line item included",
                    "Computes Gross Margin %, LTV (gross-margin adjusted), LTV:CAC, CAC Payback Months, and Zero-Cash Month",
                    "Stress-test table comparing Base Case vs 2x Churn / 2x Token Cost scenario"
                ],
                "expected_artifacts": ["Link to Google Sheet / Excel / Colab financial model", "Sensitivity output numbers + AI formula fix note"],
                "target_metric": "Auditable 24-month model + >= 3:1 target LTV:CAC path demonstrated"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Shareable read-only Sheet/Notebook URL + pasted Base vs Stress KPI table",
                    "Document 1 formula error or missing COGS cost caught in AI model output"
                ],
                "mock_viva_questions": [
                    "Why is an LTV:CAC of 4:1 misleading if your payback period is 28 months and you only have 12 months of seed cash?",
                    "If 5% of free-tier users consume 70% of your GPT-4o/Claude tokens, what happens to your blended gross margin and what pricing guard fixes it?"
                ]
            }
        }
    },
    "mod-biz-03": {
        "overview_goal": "Design statistical A/B pricing experiments, estimate price elasticity of demand, track post-sign-up activation funnels in Mixpanel/GA4/Statsig, and guard against sample-ratio mismatch.",
        "phases": {
            "phase_1": {
                "title": "Pricing Psychology, Elasticity & Experiment Rigor (MDE / SRM)",
                "duration": "3.0 Hours",
                "concepts": [
                    "Price Elasticity of Demand (`%ΔQ / %ΔP`) & why cutting prices on inelastic B2B painkillers destroys total revenue",
                    "Power analysis / Minimum Detectable Effect (MDE): why peeking at p-values on Day 2 causes 30%+ false positives!",
                    "Sample Ratio Mismatch (SRM) & Van Westendorp Price Sensitivity Meter"
                ],
                "why_it_matters": "Randomly changing prices every week without statistical power checks or guardrails on churn confuses revenue noise for signal and alienates early buyers.",
                "study_tasks": [
                    "Study Statsig / Evan Miller sample-size math & Mixpanel conversion funnel instrumentation.",
                    "Design a Good-Better-Best SaaS tier matrix anchored around a clear value metric (seats, credits, workflows)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["Statsig", "Mixpanel", "Google Analytics 4 (GA4)", "ChatGPT / Claude"],
                "prompt_recipes": [
                    {
                        "tool": "Python / Statsig + Copilot",
                        "title": "Power Size + Chi-Square SRM & A/B Revenue Test Prompt",
                        "prompt": "Compute required sample size per pricing variant (`alpha=0.05`, `power=0.80`, baseline conversion `4%`, MDE `+1.5%`). Then analyze a simulated experiment dataset running: (1) Sample Ratio Mismatch chi-square check, (2) conversion two-proportion z-test, and (3) ARPU / Gross Profit per visitor comparison."
                    },
                    {
                        "tool": "Claude / Mixpanel",
                        "title": "Value-Metric Tier Packaging & Guardrail Funnel Prompt",
                        "prompt": "Structure 3 pricing tiers (Starter, Growth, Campus/Team) aligned with per-user LLM cost ceilings, plus define 5 Mixpanel funnel events (`landing_view -> signup -> aha_action -> checkout_start -> paid_active`) separating vanity views from retention."
                    }
                ],
                "hallucination_traps": [
                    "Ignoring conversion × price trade-off: AI optimizes strictly for click/signup conversion (which is always highest at ₹0 Free!) instead of Net Contribution Profit per visitor.",
                    "Sample-peeking bias: AI reports `'p = 0.03 after 45 visitors, ship Variant B!'` without checking statistical power or required sample horizon."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: A/B Pricing Simulation & Instrumentation Spec",
                "duration": "3.5 Hours",
                "project_brief": "Build an experiment calculator + simulated pricing A/B analysis notebook testing ₹299 vs ₹499 vs ₹799 tiers with sample power math, SRM validation, net gross-profit winner logic, and a Mixpanel event tracking plan.",
                "definition_of_done": [
                    "Explicit sample size calculation (`alpha`, `power`, MDE) BEFORE concluding winner",
                    "Evaluates Net Contribution Profit per Visitor (not just conversion %!) and checks SRM",
                    "Clean GA4/Mixpanel event taxonomy covering activation & churn guardrails"
                ],
                "expected_artifacts": ["GitHub/Colab or Notion spec link", "Power & revenue-per-visitor comparison log"],
                "target_metric": "Properly powered A/B profit test + complete activation event taxonomy"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Link to notebook/spec with power math & profit-per-visitor output",
                    "Explain 1 A/B statistical pitfall (peeking / SRM / ignoring churn) caught"
                ],
                "mock_viva_questions": [
                    "Variant B raises price from ₹299 to ₹499, cutting checkout conversion from 5.0% to 3.8%. Which tier earns higher revenue & gross profit per 1,000 visitors?",
                    "What is Sample Ratio Mismatch (53%/47% split in a 50/50 test of 10,000 users) telling you before you trust any conversion lift?"
                ]
            }
        }
    },
    "mod-biz-04": {
        "overview_goal": "Apply AI-assisted clause redlining for SaaS MSAs, IP assignment, DPDP Act 2023 compliance notices, and liability caps while strictly preventing unauthorized 'legal advice' hallucinations.",
        "phases": {
            "phase_1": {
                "title": "Indian DPDP Act 2023, IP Ownership & Commercial Risk Clauses",
                "duration": "3.0 Hours",
                "concepts": [
                    "Digital Personal Data Protection (DPDP) Act 2023: Data Fiduciary vs Data Processor, itemized Consent Notice, Purpose Limitation & Breach Notification",
                    "Startup IP traps: Contractor/intern code assignment clauses ('Work Made for Hire' explicit IP transfer under Indian Copyright Act!)",
                    "Uncapped indemnity & Limitation of Liability traps (why uncapped AI SaaS contracts risk total company wipeout!)"
                ],
                "why_it_matters": "Students outsource app modules to freelancers or ingest sensitive PII into third-party APIs without IP assignment or DPDP consent notices — blocking enterprise B2B sales and investor due diligence.",
                "study_tasks": [
                    "Review MeitY DPDP Act summary checklist (Consent, Purpose Limitation, Children's Data, Grievance Officer).",
                    "Compare standard SaaS MSA Limitation of Liability (12-month fees cap) vs dangerous uncapped clauses."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Claude / ChatGPT", "Spellbook", "Harvey AI / Luminance", "MeitY DPDP Portal"],
                "prompt_recipes": [
                    {
                        "tool": "Claude / Spellbook Workflow",
                        "title": "Structured Contract Clause Redline Playbook Prompt",
                        "prompt": "Audit this vendor SaaS / freelancer agreement from the perspective of a startup buyer. Flag and rank (High/Med/Low) risks ONLY in these 5 clauses: Limitation of Liability, IP Assignment, Termination Auto-Renewal, Data Training Opt-Out, and Governing Law/Arbitration. Cite exact paragraph text verbatim; NEVER invent non-existent case law citations."
                    },
                    {
                        "tool": "Claude + MeitY DPDP Checklist",
                        "title": "DPDP 2023 Data Flow & Consent Gap Audit Prompt",
                        "prompt": "Trace PII collected by our AI application (`name`, `email`, `voice/prompt logs` sent to external US LLM API). Draft a concrete DPDP Act 2023 compliance matrix covering consent notice items, zero-retention API settings, withdrawal right, and Data Principal grievance flow."
                    }
                ],
                "hallucination_traps": [
                    "Phantom case-law citations: LLMs famously invent fake Indian Supreme Court / US federal case citations (`Mata v. Avianca` error) unless constrained to verbatim source docs!",
                    "AI misses missing clauses: AI summarizes what IS printed in a contractor NDA well, while failing to notice an omitted IP Assignment / Invention Transfer clause!"
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Annotated MSA Redline + DPDP Compliance Matrix",
                "duration": "4.0 Hours",
                "project_brief": "Perform a full AI-assisted legal & DPDP audit on a sample vendor SaaS/contractor agreement (planting/finding >= 4 commercial risks) and produce a structured Risk Matrix + DPDP Data Flow Notice (clearly disclaimer-tagged for Counsel review).",
                "definition_of_done": [
                    "Identifies Liability Cap, IP Assignment gap, Auto-Renewal trap, and Third-Party AI Model-Training data leakage clauses verbatim",
                    "DPDP 2023 compliance table maps every PII field -> legal basis -> API retention -> deletion window",
                    "Zero fabricated statutory/case citations; verified clause references match source doc"
                ],
                "expected_artifacts": ["Notion/GitHub/Docs link to Redline & DPDP Matrix", "Missed/hallucinated legal claim caught"],
                "target_metric": "4/4 planted contract risks caught + full DPDP PII trace"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Link to annotated Redline Risk Matrix + DPDP Compliance table",
                    "Document 1 omission or false statutory claim AI missed until you checked manually"
                ],
                "mock_viva_questions": [
                    "If your student startup hires a freelance developer without a written IP Assignment agreement under Indian copyright law, who legally owns the code?",
                    "Under the DPDP Act 2023, can a startup collect user data for 'campus attendance' and secretly sell/repurpose it to train commercial ad models under a 40-page T&C checkbox?"
                ]
            }
        }
    },
    "mod-biz-05": {
        "overview_goal": "Synthesize data-backed 10-slide Sequoia-format investor pitch decks in Gamma/Beautiful.ai/Pitch and survive adversarial AI Investor Q&A stress-testing on moat, distribution, and unit economics.",
        "phases": {
            "phase_1": {
                "title": "Narrative Arc, Defensibility Moats & Adversarial Diligence",
                "duration": "3.0 Hours",
                "concepts": [
                    "The 10-slide Sequoia Investor Spine: Problem -> Why Now -> Solution -> Traction/Evidence -> Market -> Business Model -> GTM -> Moat -> Team -> Ask/Milestones",
                    "Why 'AI Wrapper' pitches fail: identifying real moats (proprietary workflow data loop, regulatory lock-in, distribution) vs thin GPT prompts",
                    "Translating Ask (`₹15L–₹50L Seed`) into 18-month milestone unlocks (NOT 'general marketing & misc')"
                ],
                "why_it_matters": "Default AI slide generators produce 12 slides full of buzzwords (`Revolutionizing X with Synergy AI!`) and zero proof, which angel investors close by Slide 3.",
                "study_tasks": [
                    "Analyze 2 real winning seed decks (Y Combinator / Sequoia templates) for signal density per slide.",
                    "Strip buzzword filler adjectives from every slide headline until only quantified claims remain."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Gamma.app", "Claude / ChatGPT", "Beautiful.ai", "Canva Magic Studio"],
                "prompt_recipes": [
                    {
                        "tool": "Claude + Gamma.app",
                        "title": "Zero-Buzzword Quantified 10-Slide Narrative Prompt",
                        "prompt": "Using ONLY these verified facts from our discovery memo and financial workbook `[paste data]`, outline a 10-slide Sequoia pitch deck. Every slide title MUST be an active insight claim (e.g. 'Clinics spend 14 hrs/wk on manual insurance triage' instead of 'The Problem'). Maximum 35 words per slide. Flag any missing proof rather than inventing traction."
                    },
                    {
                        "tool": "Claude Adversarial Partner Roleplay",
                        "title": "Brutal VC Diligence Q&A Simulator Prompt",
                        "prompt": "Roleplay as a skeptical Indian Seed VC Partner interrupting after our 3-minute pitch. Ask the 7 hardest diligence questions about OpenAI margin compression, customer switching cost, slow enterprise sales cycles, and why Big Tech won't ship this natively next month. Grade each of my draft answers ruthlessly 1–10."
                    }
                ],
                "hallucination_traps": [
                    "Invented fake traction: Deck generators fabricate `'500% QoQ growth'` or `'LOIs from Fortune 500s'` as placeholder fill if you don't forbid synthetic metrics!",
                    "Wall-of-text slides: AI jams 4 paragraphs per slide instead of crisp 30-word visual points."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: 10-Slide Investor Deck + Adversarial Q&A Transcript",
                "duration": "4.0 Hours",
                "project_brief": "Build an investor-grade 10-slide venture deck in Gamma/Canva/Pitch strictly grounded in your cited sizing & unit economics, plus run a full 7-question AI VC Diligence stress-test session resolving weak answers.",
                "definition_of_done": [
                    "All 10 Sequoia slides complete with insight headlines (<= 40 words per slide) and cited/real numbers only",
                    "Use-of-Funds slide ties capital directly to 12–18 month measurable traction milestones",
                    "Adversarial VC Q&A transcript capturing 5+ tough objections & strengthened rebuttals"
                ],
                "expected_artifacts": ["Gamma/Pitch/Canva share URL or PDF", "VC Q&A transcript + buzzword/hallucination edits"],
                "target_metric": "Zero synthetic metrics + >= 5 hardened VC objection rebuttals"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Shareable deck link + Q&A stress-test notes",
                    "Note one overly vague 'AI moat' answer challenged and sharpened during simulation"
                ],
                "mock_viva_questions": [
                    "An investor asks: 'OpenAI/Google can add this feature natively in their next update — why does your startup survive?' Give a concrete answer.",
                    "Why should an early-stage Use-of-Funds slide anchor to concrete milestone KPIs rather than arbitrary % slices?"
                ]
            }
        }
    },
    "mod-biz-06": {
        "overview_goal": "Integrate Market Sizing, Unit Economics, DPDP Compliance, 90-Day GTM Playbook, and Live Prototype into an Incubation-Ready Venture Blueprint.",
        "phases": {
            "phase_1": {
                "title": "90-Day Go-To-Market (GTM) Sequencing & Incubation Governance",
                "duration": "3.5 Hours",
                "concepts": [
                    "Design Partner / Pilot LOI playbook: landing first 3 paying or formal pilot institutions before scaling ads",
                    "Connecting Product Funnel -> CRM Pipeline (Zoho/HubSpot) -> Support Loop -> Monthly Burn",
                    "Startup India / NIDHI-PRAYAS / Institutional Incubator evaluation criteria & milestone tranches"
                ],
                "why_it_matters": "Great pitch decks fail in institutional incubation defenses when founders have no concrete 90-day customer acquisition calendar or working MVP evidence.",
                "study_tasks": [
                    "Review Startup India Hub Seed Fund Scheme eligibility & incubator milestone tranche metrics.",
                    "Audit cross-document consistency across Market Memo, Financial Sheet, Legal Matrix & Pitch Deck."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["Claude 3.5 Sonnet", "Notion AI", "Zoho CRM (Free Tier)", "Gamma.app"],
                "prompt_recipes": [
                    {
                        "tool": "Claude + Notion AI",
                        "title": "Cross-Document Consistency & 90-Day GTM Execution Plan Prompt",
                        "prompt": "Audit our Market Sizing, Unit Economics workbook, and Pitch Deck for numeric contradictions (do pricing tiers, CAC, SAM, and SOM match across ALL docs?). Then synthesize a week-by-week 90-day GTM execution plan targeting 10 pilot meetings -> 3 signed pilots, including exact outreach templates and CRM stages."
                    },
                    {
                        "tool": "Zoho CRM + Perplexity",
                        "title": "Pilot Outreach Sequence & Objection Tracker Prompt",
                        "prompt": "Configure a 5-stage B2B pilot CRM pipeline (`Identified -> Discovery Call -> Live Demo -> Pilot LOI -> Paid Convert`) and write personalized cold outreach templates avoiding spam triggers."
                    }
                ],
                "hallucination_traps": [
                    "Cross-doc numeric contradiction: Deck Slide 5 quotes `₹499/mo` pricing while Excel model still uses `₹999/mo`, exposing sloppy diligence in live Q&A!",
                    "Unrealistic Day-1 ad scaling: AI recommends `'spend ₹10L on Meta ads Month 1'` before onboarding 3 manual design partners."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Incubation Venture Dossier & Pilot Pipeline",
                "duration": "6.0 Hours",
                "project_brief": "Unify your validated venture into a complete Institutional Incubation Defense Dossier (Executive Memo + Audited Financial Sheet + Legal Checklist + 10-Slide Deck + 90-Day GTM & Live MVP link) with zero cross-doc contradictions.",
                "definition_of_done": [
                    "All numbers across Market Memo, Financial Model & Pitch Deck reconciled cleanly",
                    "Concrete 90-day GTM calendar with weekly measurable acquisition & pilot targets",
                    "Working clickable prototype or MVP video linked alongside CRM stage tracker"
                ],
                "expected_artifacts": ["Notion/GitHub/Gamma Incubation Dossier URL", "Cross-document consistency reconciliation log"],
                "target_metric": "100% cross-document numeric reconciliation + actionable 90-day pilot GTM"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Full Incubation Dossier URL + consistency audit notes + 5-min pitch walkthrough",
                    "Readiness for JDCOEM Incubation Panel / Startup India review"
                ],
                "mock_viva_questions": [
                    "You have ₹2,00,000 prototype grant for the next 90 days. Walk through your exact weekly spend and customer proof milestones before running out of cash.",
                    "Show how your pricing tier in the Pitch Deck maps mathematically to Gross Margin in your Financial Workbook."
                ]
            }
        }
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRACK 6: AI FOR CREATIVE DESIGN & DIGITAL MEDIA
    # ═══════════════════════════════════════════════════════════════════════════
    "mod-med-01": {
        "overview_goal": "Establish reproducible generative brand visual identities grounded in W3C Design Tokens (`colors`, `spacing`, `typography`), WCAG contrast accessibility, and commercially indemnified AI asset workflows.",
        "phases": {
            "phase_1": {
                "title": "Design System Tokenization, Accessibility & Commercial IP Safety",
                "duration": "2.5 Hours",
                "concepts": [
                    "Semantic W3C Design Tokens (`--color-surface-primary`, `--space-4`) vs hardcoded hex magic values",
                    "WCAG 2.1 AA contrast compliance (`>= 4.5:1` normal text, `>= 3:1` large text & UI boundaries)",
                    "Licensed commercial training models (Adobe Firefly Enterprise) & raster vs vector SVG logotype hygiene"
                ],
                "why_it_matters": "Random Midjourney JPEGs aren't scalable brand systems — developers need clean SVG vectors, semantic dark/light mode CSS variables, and WCAG-compliant palettes safe from copyright lawsuits.",
                "study_tasks": [
                    "Study Figma Variables / Design Tokens W3C architecture & WCAG Contrast checker rules.",
                    "Compare Adobe Firefly commercial indemnification vs raw community models."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["Adobe Firefly", "Figma", "Ideogram", "Midjourney"],
                "prompt_recipes": [
                    {
                        "tool": "Adobe Firefly / Ideogram",
                        "title": "Flat Scalable Minimal Brand Mark Exploration Prompt",
                        "prompt": "Minimalist geometric monogram emblem for '[Brand]', flat two-tone vector style, clean crisp edges on solid pure `#FFFFFF` background, NO gradients, NO 3D mockups, NO drop shadows, Swiss Bauhaus grid proportions --no photorealism mockups"
                    },
                    {
                        "tool": "Figma Variables + Copilot",
                        "title": "WCAG-Audited CSS & JSON Design Token Synthesis Prompt",
                        "prompt": "Convert our primary brand palette (`#1D4ED8`, `#0F172A`, `#F8FAFC`) into a 2-tier W3C Design Token JSON (primitive + semantic light/dark tokens) AND output a CSS custom properties sheet verifying EVERY foreground/background pair passes WCAG AA `>= 4.5:1`."
                    }
                ],
                "hallucination_traps": [
                    "Mockup trap: Asking Midjourney for a 'logo' outputs an angled embossed photo on a leather notebook that cannot be vectorized cleanly into an SVG favicon!",
                    "Contrast failure: AI chooses pastel yellow/cyan text on white backgrounds failing WCAG readability (`1.9:1` contrast)."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Brand System Repo + Figma Variables + WCAG Audit",
                "duration": "3.0 Hours",
                "project_brief": "Develop a cohesive brand identity kit featuring a cleaned vector/SVG emblem, W3C JSON/CSS semantic design tokens (Light + Dark mode), Figma component styleguide, and verified WCAG AA contrast table.",
                "definition_of_done": [
                    "Brand mark exported cleanly as true scalable vector SVG (not embedded raster JPEG inside SVG!)",
                    "Semantic `tokens.json` & `tokens.css` cover colors, typography scale, spacing & radii",
                    "Automated/checked WCAG contrast table proving >= 4.5:1 across all body text tokens"
                ],
                "expected_artifacts": ["Figma / GitHub repo link with `tokens.json`, `tokens.css` & SVG", "Contrast ratio table + vectorization fix note"],
                "target_metric": "100% WCAG AA token compliance + clean SVG & JSON token export"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Figma/GitHub link showing tokens, vectorized mark & contrast table",
                    "Document one raster-to-SVG cleanup or contrast violation fixed"
                ],
                "mock_viva_questions": [
                    "Why is mapping semantic tokens (`--bg-danger` -> `--red-600`) better than referencing raw `--red-600` directly across 200 React components?",
                    "Why do enterprise legal teams require Adobe Firefly or significant documented human vector editing before trademarking an AI-assisted brand mark?"
                ]
            }
        }
    },
    "mod-med-02": {
        "overview_goal": "Accelerate UI/UX prototyping from user flows to accessible responsive interfaces using Figma AI, Relume, and v0 by Vercel while auditing keyboard navigation, focus states, and ARIA semantics.",
        "phases": {
            "phase_1": {
                "title": "Information Architecture, Edge States & Accessible DOM Semantics",
                "duration": "3.0 Hours",
                "concepts": [
                    "Designing all 4 UI states BEFORE styling happy paths: Loading Skeleton, Empty State, Error Recovery & Populated State",
                    "Interactive Auto-Layout / Responsive CSS Grid & Container Queries",
                    "Accessibility verification: semantic `<button>` vs clickable `<div>`, visible `:focus-visible`, `aria-live` error announcements"
                ],
                "why_it_matters": "v0 and Figma AI generate gorgeous 'Dribbble-looking' happy-path cards that collapse on 375px mobile screens, trap keyboard users, and forget loading/error states.",
                "study_tasks": [
                    "Review web.dev Accessibility Auditing & Relume Sitemap-to-Wireframe workflows.",
                    "Test keyboard-only Tab navigation across a v0-generated modal & form."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["v0 by Vercel", "Figma AI", "Relume", "Framer AI"],
                "prompt_recipes": [
                    {
                        "tool": "Relume / Figma AI",
                        "title": "User Flow & Edge-State Wireframe Spec Prompt",
                        "prompt": "Generate a sitemap and responsive wireframe flow for an autonomous campus lab booking app covering: Search/Filter, Slot Selection, Conflict Error Banner, Empty Search State, and Booking Confirmation Drawer. Specify exact mobile (375px) stacking rules."
                    },
                    {
                        "tool": "v0 by Vercel",
                        "title": "WCAG-Compliant Tokenized UI Component Prompt",
                        "prompt": "Build an accessible responsive filterable Table + Modal Drawer using semantic HTML (`<table>`, `<dialog>` or proper ARIA dialog, `<button>` only for actions — zero clickable `<div>`), explicit `:focus-visible` rings, loading skeleton + empty state, and CSS variables referencing our design tokens."
                    }
                ],
                "hallucination_traps": [
                    "Clickable `<div>` epidemic: v0/GPT UI outputs `<div onClick={...}>` with no `tabIndex` or keyboard Enter/Space support!",
                    "Happy-path-only tunnel vision: Generated dashboards crash or render blank white space when `items.length === 0` or network fails."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Multi-State Prototype + Accessibility Audit",
                "duration": "4.0 Hours",
                "project_brief": "Take a product flow from Relume/Figma wireframe to working interactive prototype in v0/Framer/HTML-CSS-JS covering all 4 UI states across desktop & mobile (375px) and achieving Lighthouse Accessibility >= 95.",
                "definition_of_done": [
                    "Responsive cleanly at 375px mobile AND 1280px desktop (zero horizontal overflow)",
                    "Demonstrates Loading, Empty, Validation Error & Success states explicitly",
                    "Keyboard Tab navigation & Lighthouse Accessibility check passes (`>= 95`)"
                ],
                "expected_artifacts": ["Live v0/Framer/Vercel/GitHub Pages URL + Figma link", "Accessibility & mobile fix log"],
                "target_metric": "Lighthouse Accessibility >= 95 + all 4 UI states implemented"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Live prototype/Figma URL + screenshots/audit showing 375px responsiveness & Lighthouse a11y score",
                    "Document >= 2 accessibility/state flaws found in AI-generated UI"
                ],
                "mock_viva_questions": [
                    "Why is `<div onclick='openModal()'>Open</div>` an accessibility failure compared to `<button type='button'>`, even if you style it to look like a button?",
                    "Why must interactive prototypes explicitly design Empty and API-Error states alongside Happy Path?"
                ]
            }
        }
    },
    "mod-med-03": {
        "overview_goal": "Produce narrative-consistent cinematic AI video sequences using Runway Gen-3 / Kling / Luma with keyframe image-to-video anchors, camera vector grammar, and DaVinci Resolve color grading.",
        "phases": {
            "phase_1": {
                "title": "Cinematography Grammar, Temporal Consistency & Shot Planning",
                "duration": "3.0 Hours",
                "concepts": [
                    "Why pure Text-to-Video morphs faces across cuts vs Keyframe Image-to-Video (IP-Adapter / Character Sheet anchors + Start/End Frames)",
                    "Camera choreography vocabulary: slow dolly push-in, pan, crane lift, 180-degree continuity rule & focal length",
                    "DaVinci Resolve NLE assembly: cutting on action, color LUT normalization across mixed AI generators, upscaling & lip-sync pacing"
                ],
                "why_it_matters": "Generating 6 disconnected 5-second AI clips produces jarring morphing nightmares. True AI video directors lock character sheets first and control camera physics explicitly.",
                "study_tasks": [
                    "Plan a 6-shot visual storyboard table (Shot #, Framing, Lens, Camera Motion, Anchor Ref, Duration).",
                    "Review Runway Gen-3 Alpha Director Mode & Luma Keyframe documentation."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.0 Hours",
                "recommended_tools": ["Runway Gen-3 Alpha", "Luma Dream Machine", "Kling AI", "Blackmagic DaVinci Resolve"],
                "prompt_recipes": [
                    {
                        "tool": "Midjourney/Firefly + Runway Gen-3 (Image-to-Video)",
                        "title": "Identity-Locked Camera Motion Prompt",
                        "prompt": "[Attach consistent character turnaround reference frame] Smooth slow dolly-in camera movement tracking protagonist walking through sunlit Nagpur engineering lab; shallow depth of field 35mm anamorphic lens, subtle dust motes drifting naturally, stable facial features, warm tungsten key light matching color sheet."
                    },
                    {
                        "tool": "Luma Dream Machine / Kling Keyframes",
                        "title": "Start-to-End Frame Morph Transition Prompt",
                        "prompt": "Interpolate smoothly from Start Frame (wide campus aerial drone establishing shot) to End Frame (tight interior window entry), steady gimbal glide, constant natural daylight, zero sudden geometry warp."
                    }
                ],
                "hallucination_traps": [
                    "Temporal hand/text jitter & identity drift: Text signs blur into alien glyphs or character jacket colors morph mid-turn unless anchored via reference frames!",
                    "Motion overload prompt: Packing `'fast drone spin explosion zoom whip pan'` makes diffusion models collapse into smeared noise."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: 30–45s Color-Graded Multi-Shot Narrative Short",
                "duration": "4.5 Hours",
                "project_brief": "Create a 30–45 second cohesive 5+ shot story film (campus innovation promo, product launch, or documentary short) anchored on locked character/style keyframes and assembled/color-matched in DaVinci Resolve/CapCut.",
                "definition_of_done": [
                    "6-shot storyboard sheet specifying camera move & lens BEFORE generation",
                    "Consistent protagonist/environment palette verified across >= 5 consecutive cuts",
                    "Assembled NLE timeline export showing color consistency, smooth pacing & clean artifact trim"
                ],
                "expected_artifacts": ["YouTube/Drive/Loom link to exported film", "Storyboard prompt sheet + rejected artifact fix note"],
                "target_metric": "Consistent 30–45s multi-shot narrative across >= 5 edited cuts"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Video URL + shot list + prompt parameters",
                    "Document 1 physics/identity hallucination shot you discarded or fixed via start/end keyframe anchoring"
                ],
                "mock_viva_questions": [
                    "Why does generating a consistent character sheet Image first (Image-to-Video) dramatically reduce face/wardrobe flickering compared to pure Text-to-Video?",
                    "When stitching clips from both Runway and Kling in DaVinci Resolve, why do cuts look mismatched before color grading and how do you match them?"
                ]
            }
        }
    },
    "mod-med-04": {
        "overview_goal": "Engineer broadcast-grade multilingual voice localization, clean stem separation, loudness normalization (-14 LUFS / -16 LUFS), and ethical voice-cloning provenance with ElevenLabs & Audacity.",
        "phases": {
            "phase_1": {
                "title": "Acoustic Loudness Standards, Dubbing Timing & Voice Ethics",
                "duration": "2.5 Hours",
                "concepts": [
                    "Target loudness metering: Integrated LUFS (`-14 LUFS` YouTube/Web, `-16 LUFS` Podcasts) & True Peak `-1.0 dBTP` limiting to prevent clipping",
                    "Isochronic translation phrasing (matching Hindi/Marathi syllable length cleanly to English video mouth cadence)",
                    "Mandatory informed consent & anti-impersonation watermarking policies for synthetic voice cloning"
                ],
                "why_it_matters": "Unmastered AI voiceovers sound tinny, clash with AI music tracks at 0dB clipping, and fail ethical governance checks if cloned without documented consent.",
                "study_tasks": [
                    "Study ElevenLabs Dubbing Studio / SSML pause prosody controls & Audacity Loudness Normalization.",
                    "Inspect frequency masking when music competes in the `1kHz–4kHz` vocal presence band."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "3.5 Hours",
                "recommended_tools": ["ElevenLabs", "Adobe Podcast Enhance", "Suno AI / Udio", "Audacity"],
                "prompt_recipes": [
                    {
                        "tool": "ElevenLabs Prosody & Translation Prep",
                        "title": "Time-Aligned Bilingual Dubbing Script Prompt",
                        "prompt": "Translate this 60-second English product narration into natural conversational Indian Hindi/Marathi while preserving exact per-sentence segment duration (+/- 10% syllable match) and inserting explicit pause markers `<break time='0.4s'/>` for visual emphasis cuts."
                    },
                    {
                        "tool": "Suno AI / Udio + Audacity Mixing",
                        "title": "Non-Intrusive Underscore Stem + Sidechain Ducking Workflow",
                        "prompt": "Instrumental warm ambient synth underscore, 92 BPM, minimal percussive transients, clean mid-range space reserved for dialogue narration, no vocals, seamless loop fade --instrumental."
                    }
                ],
                "hallucination_traps": [
                    "Mispronounced Indian names & acronyms: Default TTS reads `'JDCOEM'` or `'Nagpur'` awkwardly unless phonetically respelled or tagged!",
                    "Music masking voice: Placing full-loudness Suno music right behind voiceover without -18dB sidechain ducking & 2kHz EQ dip makes narration unintelligible."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Dual-Language Mastered Media Package (-14 LUFS)",
                "duration": "3.5 Hours",
                "project_brief": "Produce a 60-second dual-language (English + Hindi/Marathi) audio-video showcase featuring cleaned studio voiceover, timed dubbing, custom background underscore with vocal ducking, and verified `-14 LUFS / -1dBTP` loudness mastering.",
                "definition_of_done": [
                    "Dual-language audio tracks aligned cleanly to picture timing",
                    "Audacity/FFmpeg `ebur128` loudness scan confirms Integrated `-14 +/- 1 LUFS` and True Peak `<= -1.0 dBTP`",
                    "No unauthorized celebrity/third-party voice cloning; signed personal/synthetic voice attestation"
                ],
                "expected_artifacts": ["Drive/YouTube/GitHub link to audio/video + `ffmpeg ebur128` loudness stats", "Pronunciation/ducking fix note"],
                "target_metric": "Verified -14 LUFS master + timed bilingual sync"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Media link + loudness analysis output + phonetic translation adjustments",
                    "Ethics note confirming zero unconsented impersonation"
                ],
                "mock_viva_questions": [
                    "What happens to audio exported at `+2 dBTP` peak when uploaded to YouTube/Instagram, and why do mastering engineers target `-14 LUFS / -1.0 dBTP`?",
                    "A Hindi translation takes 14 seconds for a 9-second English clip. How do you solve sync drift cleanly without speeding playback to chipmunk pitch?"
                ]
            }
        }
    },
    "mod-med-05": {
        "overview_goal": "Clean, retopologize, PBR-bake, and optimize generative 3D meshes / Gaussian Splats in Blender + Three.js / Spline so interactive WebGL scenes maintain silky 60 FPS under strict browser VRAM/draw-call budgets.",
        "phases": {
            "phase_1": {
                "title": "3D Mesh Topology, PBR Textures, Draco Compression & Draw Calls",
                "duration": "3.5 Hours",
                "concepts": [
                    "Why raw Meshy/Tripo 250k-triangle messy meshes choke mobile browsers (non-manifold edges, inverted normals, bloated textures)",
                    "Clean GLTF/GLB optimization pipeline: Decimation/Remesh (<25k tris), UV unwrap, PBR Metallic/Roughness texture packing (`<= 1K/2K`), and Draco mesh compression",
                    "Draw-call batching, OrbitControls damping & WebGL FPS profiling (`renderer.info.render`)"
                ],
                "why_it_matters": "Unoptimized generative 3D GLBs (40MB+ each!) crash student/recruiter laptops cleanly on load. Browser 3D demands game-engine polygon & texture discipline.",
                "study_tasks": [
                    "Study Blender Decimate/Remesh + glTF 2.0 PBR export & Three.js GLTFLoader + DRACOLoader setup.",
                    "Compare Gaussian Splatting (real room scans) vs articulated polygon meshes (interactive product inspection)."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "4.5 Hours",
                "recommended_tools": ["Meshy AI / Tripo3D", "Blender", "Three.js", "Spline 3D"],
                "prompt_recipes": [
                    {
                        "tool": "Blender Python / Workflow + Copilot",
                        "title": "Non-Manifold Cleanup & <3MB Draco GLB Export Prompt",
                        "prompt": "Write a Blender Python (`bpy`) cleanup script that selects an imported AI mesh, recalculates outward face normals, merges vertices by distance (`0.0005`), applies Decimate (`ratio=0.15`) preserving silhouette below 20k faces, resizes textures to 1024px, and exports Draco-compressed `.glb`."
                    },
                    {
                        "tool": "Three.js + Copilot",
                        "title": "60-FPS Interactive Inspector Scene Prompt",
                        "prompt": "Build an interactive Three.js viewer loading our Draco `.glb` with studio HDRI environment lighting (`PMREMGenerator`), damped `OrbitControls`, clickable annotation hotspots triggering smooth camera easing, and live HUD logging triangle count, draw calls & FPS."
                    }
                ],
                "hallucination_traps": [
                    "Missing DRACOLoader decoder: Three.js loads uncompressed `.glb` fine, then throws `No DRACOLoader instance provided` when loading compressed production assets!",
                    "Baked-in shadows on diffuse albedo texture: AI image-to-3D paints pitch-black fake shadows right onto color maps, breaking dynamic Three.js spotlights."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: <3MB Optimized WebGL Interactive 3D Showcase",
                "duration": "4.5 Hours",
                "project_brief": "Generate a 3D campus/product asset with Meshy/Tripo/Luma, clean & Draco-compress it in Blender under 25k tris & 3MB, and embed it into an interactive Three.js / Spline web scene running at 50–60 FPS.",
                "definition_of_done": [
                    "Raw vs optimized `.glb` stats documented (triangles reduced >70%, file size < 3MB)",
                    "No inverted normals / floating inside-out holes verified in Blender & WebGL",
                    "Live Three.js / Spline URL or GitHub repo with clickable hotspot annotations & FPS HUD"
                ],
                "expected_artifacts": ["GitHub/Vercel/Spline URL", "Pre- vs post-Blender triangle & MB stats", "Albedo/normal/DRACOLoader fix note"],
                "target_metric": "< 25k tris, < 3MB Draco `.glb`, >= 50 FPS WebGL"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "1.0 Hour",
                "evidence_checklist": [
                    "Repo / interactive scene URL + polygon/texture compression benchmark",
                    "Explanation of WebGL draw calls or baked-lighting cleanup"
                ],
                "mock_viva_questions": [
                    "If Meshy generates a 200,000-triangle chair with 4K PNG textures (45 MB total), walk step-by-step through how you get it under 2 MB at 60 FPS for mobile web.",
                    "Why do 'baked-in shadows' inside an AI diffuse texture ruin realistic Three.js dynamic lighting?"
                ]
            }
        }
    },
    "mod-med-06": {
        "overview_goal": "Synthesize an end-to-end Omnichannel Creative Campaign (Design Tokens + Accessible Landing Page + Video Reel + Mastered Audio/3D Showcase) published cleanly on Behance/Web with Lighthouse >= 90 and transparent AI Provenance.",
        "phases": {
            "phase_1": {
                "title": "Omnichannel Campaign Cohesiveness, Web Performance & Provenance",
                "duration": "3.5 Hours",
                "concepts": [
                    "Visual/tonal cohesion across Hero Web App, Short-Form Vertical Reel, Brand Styleguide & Print/Social collateral",
                    "Core Web Vitals optimization: WebP/AVIF hero images, lazy-loaded video, font-display swap preventing CLS",
                    "Creative AI Provenance Card: disclosing exact generative tools, human editorial composition, and copyright clearance"
                ],
                "why_it_matters": "Creative directors hire designers who execute complete shipped campaigns under real web speed & brand consistency constraints — never disconnected pretty thumbnails.",
                "study_tasks": [
                    "Audit cross-channel brand token fidelity (web CSS matches video lower-thirds & social cards!).",
                    "Prepare Behance / Portfolio case-study narrative showing Problem -> Iteration -> Critique -> Shipped Metric."
                ]
            },
            "phase_2": {
                "title": "Recommended AI Tool Lab & Prompt Recipes",
                "duration": "5.0 Hours",
                "recommended_tools": ["Canva Pro AI", "Adobe Express", "Midjourney", "Runway Gen-3 / Behance"],
                "prompt_recipes": [
                    {
                        "tool": "Claude + Case Study Composer",
                        "title": "Process-Driven Behance Case Study Structure Prompt",
                        "prompt": "Structure a Behance portfolio case study for our campaign highlighting: Brief & Target Audience -> W3C Design Token System -> Rejected Early AI Explorations & Why -> Final Responsive Web + Video Reel + 3D Asset Showcase -> Lighthouse Performance & Accessibility Metrics."
                    },
                    {
                        "tool": "Chrome DevTools / Asset Pipeline",
                        "title": "Media Payload Budget & Core Web Vitals Check Prompt",
                        "prompt": "Convert campaign PNG/MOV deliverables into responsive WebP/AVIF + H.264/WebM (`poster` attribute, `loading='lazy'`, explicit width/height) to keep total initial landing page transfer under 2.5MB and LCP < 2.5s."
                    }
                ],
                "hallucination_traps": [
                    "Portfolio full of final glam renders with ZERO process or rationale: Recruiters assume pure prompt-spam unless you show rejected iterations and manual design edits!",
                    "25MB unoptimized PNG/auto-play MP4 hero stalling mobile page load with LCP > 8 seconds."
                ]
            },
            "phase_3": {
                "title": "Real-World Lab Deliverable: Live Multi-Format Campaign + Lighthouse Audit",
                "duration": "6.0 Hours",
                "project_brief": "Publish a complete, cohesive Creative Campaign linking your Design System tokens, responsive campaign web page, mastered video reel, optional 3D element, Behance case study, and AI Provenance statement.",
                "definition_of_done": [
                    "Brand palette, typography & tone match cleanly across Web, Video & Social assets",
                    "Landing page passes Lighthouse Performance >= 90 & Accessibility >= 95",
                    "Behance/GitHub case study explicitly shows before/after process edits & AI provenance card"
                ],
                "expected_artifacts": ["Live campaign/Behance URL", "Lighthouse score output + media weight summary", "Human edit log"],
                "target_metric": "Omnichannel brand lock + Lighthouse Perf >= 90 / A11y >= 95"
            },
            "phase_4": {
                "title": "Proof-of-Work Verification & Viva Readiness",
                "duration": "2.0 Hours",
                "evidence_checklist": [
                    "Published campaign showcase URL + Lighthouse metrics + AI tool provenance disclosure",
                    "Prepared walkthrough defending aesthetic & technical creative choices"
                ],
                "mock_viva_questions": [
                    "Walk through one specific asset in your campaign where raw generative AI output was unacceptable — show what you changed manually in Figma/Resolve/Blender.",
                    "How did you keep a cinematic video reel and interactive web assets from destroying mobile LCP load speed?"
                ]
            }
        }
    }
}

# Override Track 1 (AI-assisted Software Development) with comprehensive novice-to-expert master roadmaps
from app.data.track1_roadmaps import TRACK1_ROADMAPS
MODULE_ROADMAPS.update(TRACK1_ROADMAPS)

# Register Sem 2-4 Common Core & Sem 5-7 Specialization roadmaps
from app.data.specializations_curriculum import COMMON_AND_SPECIALIZED_MODULES
for _m in COMMON_AND_SPECIALIZED_MODULES:
    if _m.get("roadmap"):
        MODULE_ROADMAPS[_m["id"]] = _m["roadmap"]


