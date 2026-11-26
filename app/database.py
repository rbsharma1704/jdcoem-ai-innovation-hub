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
        "modules": [
            ("roadmap_json", "TEXT DEFAULT '{}'"),
            ("target_semester", "INTEGER DEFAULT 2"),
            ("semester_label", "VARCHAR(50) DEFAULT 'Semester 2'"),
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
