"""
Database connection and session handling.
Compatible with SQLite and PostgreSQL.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_schema_columns():
    """Idempotently adds newly introduced columns to existing SQLite tables."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        return
    migrations = {
        "users": [
            ("current_semester", "INTEGER DEFAULT 3"),
        ],
        "modules": [
            ("specialization_id", "VARCHAR(36)"),
            ("common_group", "VARCHAR(50)"),
            ("branch_scope", "TEXT DEFAULT '[\"ALL\"]'"),
            ("roadmap_json", "TEXT DEFAULT '{}'"),
            ("target_semester", "INTEGER DEFAULT 2"),
            ("semester_label", "VARCHAR(50) DEFAULT 'Semester 2'"),
            ("curriculum_version_id", "VARCHAR(30) DEFAULT 'v2026.1'"),
            ("assessment_profile", "VARCHAR(30) DEFAULT 'code_exam'"),
            ("bloom_level", "VARCHAR(20) DEFAULT 'L3-L4'"),
            ("co_po_mapping", "VARCHAR(120) DEFAULT 'CO1, CO2 -> PO1, PO3, PO5'"),
            ("choice_slots_json", "TEXT DEFAULT '[]'"),
            ("plain_english_hook", "TEXT"),
            ("where_this_gets_you_hired_json", "TEXT DEFAULT '{}'"),
        ],
        "student_track_selections": [
            ("specialization_id", "VARCHAR(36)"),
        ],
        "project_kits": [
            ("specialization_id", "VARCHAR(36)"),
            ("branch_scope", "TEXT DEFAULT '[\"ALL\"]'"),
        ],
        "student_projects": [
            ("architecture_spec_json", "TEXT DEFAULT '{}'"),
        ],
        "student_module_progress": [
            ("evidence_tool_used", "VARCHAR(150)"),
            ("evidence_prompt_log", "TEXT"),
            ("evidence_output_snippet", "TEXT"),
            ("evidence_reflection", "TEXT"),
            ("evidence_hours_spent", "FLOAT DEFAULT 0.0"),
            ("evidence_score", "INTEGER"),
            ("evidence_status", "VARCHAR(30) DEFAULT 'pending'"),
            ("evidence_submitted_at", "DATETIME"),
            ("checklist_state", "TEXT DEFAULT '{}'"),
            ("attempt_count", "INTEGER DEFAULT 0"),
            ("last_attempt_at", "DATETIME"),
            ("quiz_score_last", "INTEGER"),
            ("quiz_started_at", "DATETIME"),
            ("quiz_nonce", "VARCHAR(64)"),
            ("quiz_history", "TEXT DEFAULT '[]'"),
            ("faculty_feedback", "TEXT"),
            ("verified_by", "VARCHAR(36)"),
            ("verified_at", "DATETIME"),
            ("attempt_question_snapshot_json", "TEXT"),
            ("seen_question_ids_json", "TEXT DEFAULT '[]'"),
            ("gold_status", "VARCHAR(20) DEFAULT 'not_started'"),
            ("gold_media_url", "VARCHAR(255)"),
            ("gold_submitted_at", "DATETIME"),
            ("selected_choice_slots_json", "TEXT DEFAULT '{}'"),
            ("warm_up_completed", "BOOLEAN DEFAULT 0"),
            ("audit_tier", "VARCHAR(10) DEFAULT 'A0'"),
            ("coach_state", "VARCHAR(40) DEFAULT 'draft'"),
            ("similarity_tier", "INTEGER DEFAULT 0"),
            ("similarity_signals_json", "TEXT DEFAULT '[]'"),
        ],
        "module_tool_evidences": [
            ("tool_slot_id", "VARCHAR(64)"),
            ("free_parity_used", "BOOLEAN DEFAULT 0"),
            ("preflight_json", "TEXT DEFAULT '{}'"),
            ("sha256_bundle_hash", "VARCHAR(64)"),
            ("similarity_tier", "INTEGER DEFAULT 0"),
            ("similarity_signals_json", "TEXT DEFAULT '[]'"),
        ],
        "exam_questions": [
            ("status", "VARCHAR(20) DEFAULT 'live'"),
            ("bloom_level", "VARCHAR(10) DEFAULT 'L4'"),
            ("co_po_mapping", "VARCHAR(120) DEFAULT 'CO1 -> PO1, PO3'"),
        ],
    }
    with engine.connect() as conn:
        for table, cols in migrations.items():
            existing_info = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
            if not existing_info:
                continue
            existing_cols = {row[1] for row in existing_info}
            for col_name, col_def in cols:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}"))
            conn.commit()


def get_db():
    """FastAPI dependency to yield database sessions with clean rollback and close."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
