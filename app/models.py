"""
Relational models for the AI Innovation Hub.
Implements the 19 November 2026 change control and PostgreSQL-ready schema.
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey, Enum, JSON
)
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Department(Base):
    __tablename__ = "departments"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    code = Column(String(20), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    institutional_id = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    department_id = Column(String(36), ForeignKey("departments.id"), nullable=True)
    moodle_user_id = Column(String(50), nullable=True, unique=True)
    status = Column(String(20), default="active") # active, inactive, suspended
    created_at = Column(DateTime, default=datetime.utcnow)

    roles = relationship("RoleAssignment", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("StudentProject", back_populates="student", cascade="all, delete-orphan")

class RoleAssignment(Base):
    __tablename__ = "role_assignments"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    role = Column(String(50), nullable=False) 
    # STUDENT, CLUB_MEMBER, CLUB_LEAD, HUB_COORDINATOR, PROJECT_EDITOR, 
    # DEPARTMENT_VALIDATOR, FACULTY_ASSESSOR, TIL_ADMIN, IT_SECURITY, ACADEMIC_AUTHORITY
    scope_type = Column(String(50), default="global") # global, department, cohort
    scope_id = Column(String(36), nullable=True)
    starts_at = Column(DateTime, default=datetime.utcnow)
    ends_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="roles")

class Cohort(Base):
    __tablename__ = "cohorts"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    academic_year = Column(String(20), nullable=False) # e.g. 2026-2027
    semester_number = Column(Integer, nullable=False) # 3..8
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    selection_cutoff_date = Column(DateTime, nullable=False) # End of selection window (e.g. Week 4 or Week 6)
    min_difficulty_level = Column(Integer, nullable=False, default=1) # Sem 3->1, 4->2, 5->3, 6->4, 7->5
    status = Column(String(20), default="active") # active, completed, archived

class Track(Base):
    """Exactly six centrally curated, published, versioned learning tracks (19 Nov 2026 Change Control)."""
    __tablename__ = "tracks"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    code = Column(String(30), unique=True, nullable=False)
    description = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    status = Column(String(20), default="published") # draft, pending_approval, published, retired
    effective_from = Column(DateTime, default=datetime.utcnow)
    target_roles = Column(Text, default="[]") # JSON array of {title, salary_lpa, description, key_differentiator}
    certifications = Column(Text, default="[]") # JSON array of {name, issuer, url, level}

    modules = relationship("Module", back_populates="track", cascade="all, delete-orphan", order_by="Module.display_order")

class Module(Base):
    __tablename__ = "modules"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    track_id = Column(String(36), ForeignKey("tracks.id"), nullable=False)
    code = Column(String(30), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    stage = Column(String(50), default="Beginner")  # Beginner, Intermediate, Advanced, Industry-Ready
    target_semester = Column(Integer, default=2)  # Semester 2 through Semester 7
    semester_label = Column(String(50), default="Semester 2")  # e.g. "Semester 2 (Year 1, Spring)"
    prerequisites = Column(Text, default="None — Open to all semesters and skill levels")
    estimated_duration = Column(String(50), default="8-12 Hours (Self-paced)")
    learning_outcomes = Column(Text, nullable=True)
    exercise_instructions = Column(Text, nullable=True)
    evidence_requirements = Column(Text, nullable=True)
    resource_links = Column(Text, default="[]")  # JSON array of {title, url, source}
    curated_courses = Column(Text, default="[]")  # JSON array of {title, platform, url, type} e.g. NPTEL, SWAYAM
    role_skills = Column(Text, default="[]")  # JSON array of strings e.g. ["Python fluency", "JWT auth", ...]
    ai_tools = Column(Text, default="[]")  # JSON array of {name, url, purpose, tier}
    roadmap_json = Column(Text, default="{}")  # Comprehensive 4-phase guided roadmap JSON
    display_order = Column(Integer, default=1)
    version = Column(Integer, default=1)
    status = Column(String(20), default="published")

    track = relationship("Track", back_populates="modules")

class StudentModuleProgress(Base):
    """Self-paced student progress tracking across track modules (independent of semester)."""
    __tablename__ = "student_module_progress"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    module_id = Column(String(36), ForeignKey("modules.id"), nullable=False)
    status = Column(String(30), default="not_started") # not_started, in_progress, evidence_submitted, completed, needs_revision
    progress_percent = Column(Integer, default=0)
    evidence_url = Column(String(255), nullable=True)
    evidence_notes = Column(Text, nullable=True)
    evidence_tool_used = Column(String(150), nullable=True)
    evidence_prompt_log = Column(Text, nullable=True)
    evidence_output_snippet = Column(Text, nullable=True)
    evidence_reflection = Column(Text, nullable=True)
    evidence_hours_spent = Column(Float, default=0.0)
    evidence_score = Column(Integer, nullable=True)
    evidence_status = Column(String(30), default="pending")  # pending, submitted, needs_revision, faculty_verified
    evidence_submitted_at = Column(DateTime, nullable=True)
    checklist_state = Column(Text, default="{}")
    attempt_count = Column(Integer, default=0)
    last_attempt_at = Column(DateTime, nullable=True)
    quiz_score_last = Column(Integer, nullable=True)
    quiz_started_at = Column(DateTime, nullable=True)
    quiz_nonce = Column(String(64), nullable=True)
    quiz_history = Column(Text, default="[]")
    faculty_feedback = Column(Text, nullable=True)
    verified_by = Column(String(36), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ToolCatalog(Base):
    """Curated AI Tool Library (20–25 tools for pilot) with category, licensing, and privacy status."""
    __tablename__ = "tool_catalog"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False) # Code, Data, Creative, Agent, Research, Business
    description = Column(Text, nullable=False)
    access_tier = Column(String(50), default="Free/Freemium") # Free, Freemium, Academic License
    license_status = Column(String(50), default="Approved for Educational Use")
    privacy_review_status = Column(String(50), default="Reviewed - Data Minimization Required")
    suggested_practice = Column(Text, nullable=True)
    documentation_url = Column(String(255), nullable=True)
    track_id = Column(String(36), nullable=True)
    track_name = Column(String(100), nullable=True)
    subtopic = Column(String(100), nullable=True)
    course_outcomes = Column(Text, nullable=True)
    learning_resources = Column(Text, default="[]")
    status = Column(String(20), default="published")

class FoundationAttempt(Base):
    """Compulsory common self-paced AI foundation completed at semester start."""
    __tablename__ = "foundation_attempts"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    module_version = Column(Integer, default=1)
    evidence_summary = Column(Text, nullable=False)
    evidence_url = Column(String(255), nullable=True)
    status = Column(String(20), default="verified") # submitted, verified, needs_improvement
    verified_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, default=datetime.utcnow)

class StudentTrackSelection(Base):
    """Primary track selection per student per semester; historical records preserved on switch."""
    __tablename__ = "student_track_selections"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    track_id = Column(String(36), ForeignKey("tracks.id"), nullable=False)
    selected_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="active") # active, superseded

class ProjectKit(Base):
    __tablename__ = "project_kits"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    track_id = Column(String(36), ForeignKey("tracks.id"), nullable=True)
    title = Column(String(150), nullable=False)
    domain = Column(String(50), nullable=False) # Software, Data, Automation, Engineering, Business, Creative
    beneficiary = Column(String(150), nullable=False)
    problem_statement = Column(Text, nullable=False)
    success_metric = Column(Text, nullable=False)
    difficulty_level = Column(Integer, nullable=False, default=1) # 1 to 5
    estimated_hours = Column(Integer, default=24) # ~24 structured hours minimum
    source_url = Column(String(255), nullable=True)
    license = Column(String(100), default="MIT / Academic Free")
    recommended_tools = Column(String(255), nullable=True)
    track_modules = Column(String(255), default="")   # e.g. "DAML-101, DAML-102"
    track_tools = Column(String(255), default="")     # curated tool names for this kit
    rubric_version = Column(Integer, default=1)
    status = Column(String(30), default="published") # draft, pending_validation, published, archived
    created_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    approved_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    validation_comments = Column(Text, nullable=True)

class StudentProject(Base):
    __tablename__ = "student_projects"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    project_kit_id = Column(String(36), ForeignKey("project_kits.id"), nullable=True)
    title = Column(String(150), nullable=False)
    mandatory = Column(Boolean, default=True)
    difficulty_level = Column(Integer, default=1)
    status = Column(String(20), default="active") # active, at_risk, completed, dropped
    selected_at = Column(DateTime, default=datetime.utcnow)
    locked_at = Column(DateTime, nullable=True)
    approved_exception_id = Column(String(36), nullable=True)
    missed_milestones_count = Column(Integer, default=0)
    architecture_spec_json = Column(Text, default="{}")

    student = relationship("User", back_populates="projects")
    project_kit = relationship("ProjectKit")
    learning_plan = relationship("LearningPlan", uselist=False, back_populates="student_project", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="student_project", cascade="all, delete-orphan")

class ProjectSwitchRequest(Base):
    __tablename__ = "project_switch_requests"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    target_project_kit_id = Column(String(36), ForeignKey("project_kits.id"), nullable=False)
    reason = Column(Text, nullable=False)
    is_post_cutoff = Column(Boolean, default=False)
    status = Column(String(20), default="pending") # pending, approved, rejected
    requested_at = Column(DateTime, default=datetime.utcnow)
    decided_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    decided_at = Column(DateTime, nullable=True)
    decision_notes = Column(Text, nullable=True)

class LearningPlan(Base):
    __tablename__ = "learning_plans"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    version = Column(Integer, default=1)
    horizon_weeks = Column(Integer, default=4)
    status = Column(String(20), default="active")
    generated_at = Column(DateTime, default=datetime.utcnow)

    student_project = relationship("StudentProject", back_populates="learning_plan")
    tasks = relationship("LearningTask", back_populates="plan", cascade="all, delete-orphan")

class LearningTask(Base):
    __tablename__ = "learning_tasks"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    plan_id = Column(String(36), ForeignKey("learning_plans.id"), nullable=False)
    week_number = Column(Integer, nullable=False) # 1..4 in rolling window
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    resource_url = Column(String(255), nullable=True)
    is_optional = Column(Boolean, default=True)
    status = Column(String(20), default="pending") # pending, completed

    plan = relationship("LearningPlan", back_populates="tasks")

class Milestone(Base):
    __tablename__ = "milestones"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    number = Column(Integer, nullable=False) # 1..4 (M1: Problem/Plan, M2: Prototype, M3: Testing/Improvement, M4: Final Demonstration)
    title = Column(String(100), nullable=False)
    due_at = Column(DateTime, nullable=False)
    requirements_summary = Column(Text, nullable=False)
    rubric_version = Column(Integer, default=1)

class Submission(Base):
    __tablename__ = "submissions"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    milestone_id = Column(String(36), ForeignKey("milestones.id"), nullable=False)
    attempt_number = Column(Integer, default=1)
    summary = Column(Text, nullable=False)
    status = Column(String(30), default="submitted") # submitted, evaluated, flagged, resubmission_required, completed
    submitted_at = Column(DateTime, default=datetime.utcnow)

    student_project = relationship("StudentProject", back_populates="submissions")
    artifacts = relationship("Artifact", back_populates="submission", cascade="all, delete-orphan")
    assessment_run = relationship("AssessmentRun", uselist=False, back_populates="submission", cascade="all, delete-orphan")

class Artifact(Base):
    __tablename__ = "artifacts"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    submission_id = Column(String(36), ForeignKey("submissions.id"), nullable=False)
    title = Column(String(150), nullable=False)
    artifact_type = Column(String(50), nullable=False) # repo_link, figma_link, video_link, document, presentation, dataset
    storage_url = Column(String(255), nullable=False)
    mime_type = Column(String(100), default="application/octet-stream")
    byte_size = Column(Integer, default=0)
    sha256_hash = Column(String(64), nullable=True)
    scan_status = Column(String(20), default="clean") # clean, quarantined, pending

    submission = relationship("Submission", back_populates="artifacts")

class AssessmentRun(Base):
    __tablename__ = "assessment_runs"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    submission_id = Column(String(36), ForeignKey("submissions.id"), nullable=False)
    objective_score = Column(Float, default=0.0)
    max_objective_score = Column(Float, default=70.0) # Target 70% objective
    automated_checks_passed = Column(Boolean, default=True)
    check_details = Column(JSON, nullable=True)
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(Text, nullable=True)
    completed_at = Column(DateTime, default=datetime.utcnow)

    submission = relationship("Submission", back_populates="assessment_run")

class ReviewCase(Base):
    __tablename__ = "review_cases"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    submission_id = Column(String(36), ForeignKey("submissions.id"), nullable=False)
    trigger_type = Column(String(30), default="flagged") # flagged, audit_sample, appeal
    status = Column(String(20), default="open") # open, in_review, resolved
    assigned_reviewer_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    opened_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)

class CompetencyDecision(Base):
    __tablename__ = "competency_decisions"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    competency_statement = Column(String(255), nullable=False)
    decision = Column(String(30), nullable=False) # competent, needs_improvement, faculty_review_required
    decided_by = Column(String(36), ForeignKey("users.id"), nullable=False) # Must be authorized faculty
    rubric_version = Column(Integer, default=1)
    evidence_snapshot = Column(Text, nullable=True)
    decided_at = Column(DateTime, default=datetime.utcnow)

class ResubmissionWindow(Base):
    """14-calendar-day improvement window for Needs Improvement decisions."""
    __tablename__ = "resubmission_windows"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    submission_id = Column(String(36), ForeignKey("submissions.id"), nullable=False)
    opened_at = Column(DateTime, default=datetime.utcnow)
    closes_at = Column(DateTime, nullable=False) # 14 calendar days from opened_at
    status = Column(String(20), default="active") # active, fulfilled, expired

class Appeal(Base):
    __tablename__ = "appeals"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("competency_decisions.id"), nullable=False)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(20), default="pending") # pending, under_review, resolved
    reviewer_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    resolution = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)

class Hackathon(Base):
    """Two hackathons each semester: Mid-semester (developmental) and End-semester (final)."""
    __tablename__ = "hackathons"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    kind = Column(String(20), nullable=False) # mini, final
    title = Column(String(100), nullable=False)
    starts_at = Column(DateTime, nullable=False)
    ends_at = Column(DateTime, nullable=False)
    status = Column(String(20), default="active") # upcoming, active, completed

class HackathonEntry(Base):
    __tablename__ = "hackathon_entries"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    hackathon_id = Column(String(36), ForeignKey("hackathons.id"), nullable=False)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=False)
    ai_tools_used = Column(String(255), nullable=False)
    ai_usage_evidence = Column(Text, nullable=False)
    personal_contribution_summary = Column(Text, nullable=False)
    deliverable_url = Column(String(255), nullable=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="verified") # submitted, verified, needs_revision

class SkillPassport(Base):
    __tablename__ = "skill_passports"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    baseline_assessment = Column(Text, nullable=True)
    growth_notes = Column(Text, nullable=True)
    share_token = Column(String(64), nullable=True, unique=True)
    share_enabled = Column(Boolean, default=False)
    share_expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class ToolUseEvidence(Base):
    """AI Tool Passport entries tracking claimed vs demonstrated and verified tool proficiency."""
    __tablename__ = "tool_use_evidence"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    tool_id = Column(String(36), ForeignKey("tool_catalog.id"), nullable=False)
    student_project_id = Column(String(36), ForeignKey("student_projects.id"), nullable=True)
    activity_description = Column(Text, nullable=False)
    artifact_ref = Column(String(255), nullable=True)
    proficiency_level = Column(String(30), default="claimed") # claimed, demonstrated, faculty_verified
    verified_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, nullable=True)

class ClubTask(Base):
    __tablename__ = "club_tasks"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    team = Column(String(50), nullable=False) # project_bank, technical_support, student_support, events
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(20), default="todo") # todo, in_progress, completed
    assigned_to = Column(String(36), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class SupportTicket(Base):
    __tablename__ = "support_tickets"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    student_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    category = Column(String(50), nullable=False) # technical, academic, access, administrative
    subject = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), default="open") # open, in_progress, resolved
    assigned_team = Column(String(50), default="student_support")
    resolution = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    actor_id = Column(String(36), nullable=False)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(String(36), nullable=False)
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class MoodleSyncJob(Base):
    __tablename__ = "moodle_sync_jobs"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    operation = Column(String(50), nullable=False) # grade_sync, enrollment_sync, roster_reconciliation
    status = Column(String(20), default="success") # queued, success, retry, dead_letter
    attempts = Column(Integer, default=1)
    payload = Column(JSON, nullable=True)
    last_error = Column(Text, nullable=True)
    reconciled_at = Column(DateTime, default=datetime.utcnow)

class CostUsageRecord(Base):
    __tablename__ = "cost_usage_records"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    cohort_id = Column(String(36), ForeignKey("cohorts.id"), nullable=False)
    service = Column(String(50), nullable=False) # Moodle Hosting, AI Mock, Cloud Storage
    usage_units = Column(Float, default=1.0)
    cost_inr = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow)
