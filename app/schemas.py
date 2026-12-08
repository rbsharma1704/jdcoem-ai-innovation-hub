"""
Pydantic Schemas for API requests and responses.
Enforces validation, data integrity, and strict response formatting.
"""
from typing import List, Optional, Any, Dict
from datetime import datetime
from pydantic import BaseModel, Field

# Base Envelopes
class MetaData(BaseModel):
    total: Optional[int] = None
    page: Optional[int] = 1
    page_size: Optional[int] = 50
    request_id: Optional[str] = None

class DataResponse(BaseModel):
    data: Any
    meta: Optional[Dict[str, Any]] = None

# Auth & User
class UserBase(BaseModel):
    id: str
    institutional_id: str
    display_name: str
    email: str
    department_id: Optional[str] = None
    status: str

class UserProfile(UserBase):
    roles: List[str] = []

# Tracks & Modules
class SpecializationOut(BaseModel):
    id: str
    track_id: str
    code: str
    name: str
    description: str
    branch_scope: List[str] = ["ALL"]
    is_default: bool = False
    target_roles: List[dict] = []
    certifications: List[dict] = []
    ai_tools_stack: List[dict] = []
    display_order: int = 1
    status: str = "published"

class SpecializationSelectRequest(BaseModel):
    track_id: Optional[str] = None
    specialization_id: str
    cohort_id: Optional[str] = None

class ModuleOut(BaseModel):
    id: str
    track_id: Optional[str] = None
    specialization_id: Optional[str] = None
    common_group: Optional[str] = None
    branch_scope: List[str] = ["ALL"]
    code: str
    title: str
    description: str
    stage: Optional[str] = "Beginner"
    target_semester: Optional[int] = 2
    semester_label: Optional[str] = "Semester 2"
    prerequisites: Optional[str] = "None — Open to all semesters and skill levels"
    estimated_duration: Optional[str] = "8-12 Hours (Self-paced)"
    learning_outcomes: Optional[str] = None
    exercise_instructions: Optional[str] = None
    evidence_requirements: Optional[str] = None
    resource_links: List[dict] = []
    curated_courses: List[dict] = []
    role_skills: List[str] = []
    ai_tools: List[dict] = []
    roadmap: Dict[str, Any] = {}
    display_order: int
    version: int
    status: str

class ModuleCreate(BaseModel):
    code: str
    title: str
    description: str
    specialization_id: Optional[str] = None
    common_group: Optional[str] = None
    branch_scope: Optional[List[str]] = ["ALL"]
    stage: Optional[str] = "Beginner"
    target_semester: Optional[int] = 2
    semester_label: Optional[str] = None
    prerequisites: Optional[str] = "None — Open to all semesters and skill levels"
    estimated_duration: Optional[str] = "8-12 Hours (Self-paced)"
    learning_outcomes: Optional[str] = None
    exercise_instructions: Optional[str] = None
    evidence_requirements: Optional[str] = None
    resource_links: Optional[List[dict]] = []
    curated_courses: Optional[List[dict]] = []
    role_skills: Optional[List[str]] = []
    ai_tools: Optional[List[dict]] = []
    display_order: Optional[int] = 1

class ModuleUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    specialization_id: Optional[str] = None
    common_group: Optional[str] = None
    branch_scope: Optional[List[str]] = None
    stage: Optional[str] = None
    target_semester: Optional[int] = None
    semester_label: Optional[str] = None
    prerequisites: Optional[str] = None
    estimated_duration: Optional[str] = None
    learning_outcomes: Optional[str] = None
    exercise_instructions: Optional[str] = None
    evidence_requirements: Optional[str] = None
    resource_links: Optional[List[dict]] = None
    curated_courses: Optional[List[dict]] = None
    role_skills: Optional[List[str]] = None
    ai_tools: Optional[List[dict]] = None
    display_order: Optional[int] = None
    status: Optional[str] = None

class ModuleProgressUpdate(BaseModel):
    status: str = "completed"  # in_progress, completed
    progress_percent: Optional[int] = 100
    evidence_url: Optional[str] = None
    evidence_notes: Optional[str] = None

class TrackOut(BaseModel):
    id: str
    name: str
    code: str
    description: str
    version: int
    status: str
    effective_from: Optional[datetime] = None
    target_roles: List[dict] = []
    certifications: List[dict] = []
    specializations: List[SpecializationOut] = []
    common_core_modules: List[ModuleOut] = []
    modules: List[ModuleOut] = []

# Tools
class ToolOut(BaseModel):
    id: str
    name: str
    category: str
    description: str
    access_tier: str
    license_status: str
    privacy_review_status: str
    suggested_practice: Optional[str] = None
    documentation_url: Optional[str] = None
    status: str

# Foundation
class FoundationSubmit(BaseModel):
    cohort_id: str
    evidence_summary: str = Field(..., min_length=10)
    evidence_url: Optional[str] = None

class TrackSelect(BaseModel):
    cohort_id: str
    track_id: str

# Projects
class ProjectKitCreate(BaseModel):
    track_id: Optional[str] = None
    specialization_id: Optional[str] = None
    branch_scope: Optional[List[str]] = ["ALL"]
    title: str
    domain: str
    beneficiary: str
    problem_statement: str
    success_metric: str
    difficulty_level: int = Field(1, ge=1, le=5)
    estimated_hours: int = 24
    source_url: Optional[str] = None
    license: Optional[str] = "MIT / Academic Free"
    recommended_tools: Optional[str] = None

class ProjectKitValidate(BaseModel):
    decision: str # "approved" or "rejected"
    validation_comments: Optional[str] = None

class ProjectKitOut(BaseModel):
    id: str
    track_id: Optional[str] = None
    specialization_id: Optional[str] = None
    branch_scope: List[str] = ["ALL"]
    title: str
    domain: str
    beneficiary: str
    problem_statement: str
    success_metric: str
    difficulty_level: int
    estimated_hours: int
    source_url: Optional[str] = None
    license: str
    recommended_tools: Optional[str] = None
    rubric_version: int
    status: str
    created_by: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    validation_comments: Optional[str] = None

class StudentProjectSelect(BaseModel):
    cohort_id: str
    project_kit_id: str
    mandatory: bool = True

class ProjectSwitchCreate(BaseModel):
    target_project_kit_id: str
    reason: str = Field(..., min_length=10)

class ProjectSwitchDecision(BaseModel):
    decision: str # "approved" or "rejected"
    decision_notes: Optional[str] = None

# Milestones & Submissions
class ArtifactIn(BaseModel):
    title: str
    artifact_type: str # repo_link, figma_link, video_link, document, dataset, presentation
    storage_url: str
    mime_type: Optional[str] = "application/octet-stream"
    byte_size: Optional[int] = 0

class SubmissionCreate(BaseModel):
    milestone_id: str
    summary: str = Field(..., min_length=10)
    artifacts: List[ArtifactIn] = []

class PreflightCheckRequest(BaseModel):
    project_id: Optional[str] = None
    milestone_number: Optional[int] = 1
    deliverable_url: str = Field(..., min_length=4)
    summary: str = Field(..., min_length=10)
    ai_tools_used: Optional[str] = None

# Review & Competency
class CompetencyDecisionCreate(BaseModel):
    decision: str # "competent", "needs_improvement", "faculty_review_required"
    competency_statement: str
    rubric_version: int = 1
    evidence_snapshot: Optional[str] = None

class AppealCreate(BaseModel):
    decision_id: str
    reason: str = Field(..., min_length=10)

class AppealResolve(BaseModel):
    status: str # "approved", "rejected"
    resolution: str

# Hackathons
class HackathonEntryCreate(BaseModel):
    hackathon_id: str
    student_project_id: str
    ai_tools_used: str
    ai_usage_evidence: str = Field(..., min_length=20)
    personal_contribution_summary: str = Field(..., min_length=20)
    deliverable_url: str

# Passports
class PassportShareToggle(BaseModel):
    share_enabled: bool
    expires_in_days: Optional[int] = 30

class ToolEvidenceSubmit(BaseModel):
    tool_id: str
    student_project_id: Optional[str] = None
    activity_description: str
    artifact_ref: Optional[str] = None

class ToolEvidenceVerify(BaseModel):
    proficiency_level: str # "demonstrated" or "faculty_verified"

# Learning Plan
class LearningTaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    resource_url: Optional[str] = None
    status: Optional[str] = None

# Club & Support
class ClubTaskCreate(BaseModel):
    team: str
    title: str
    description: str

class SupportTicketCreate(BaseModel):
    category: str # technical, academic, access, administrative
    subject: str
    message: str

# Meaningful Module Roadmap, Lab Proof-of-Work & Assessment Rigor
class ChecklistStepUpdate(BaseModel):
    phase_key: str # phase_1..phase_4 or cp_1..cp_N
    completed: bool = True

class ModuleEvidenceSubmitRequest(BaseModel):
    tool_used: str = Field(..., min_length=2)
    artifact_url: str = Field(..., min_length=10)
    prompt_log: str = Field(..., min_length=30)
    bug_caught_and_fixed: str = Field(..., min_length=30)
    output_snippet: str = Field(..., min_length=15)
    reflection: str = Field(..., min_length=50)
    hours_spent: float = Field(default=2.0, ge=0.5, le=200.0)

class FacultyModuleEvidenceReview(BaseModel):
    decision: str # verify, request_revision
    feedback: Optional[str] = None


class FacultyQuestionCreate(BaseModel):
    question: str = Field(..., min_length=15)
    options: List[str] = Field(..., min_length=3, max_length=6)
    correct_answer: str = Field(..., min_length=1)
    explanation: str = Field(..., min_length=15)
    concept_hint: Optional[str] = ""
    difficulty: str = Field(default="applied")
    question_type: str = Field(default="concept_mastery")
    tool_focus: str = Field(default="Applied Lab")
    audit_status: str = Field(default="audited_approved")
    audit_notes: Optional[str] = None
    is_active: bool = True


class FacultyQuestionUpdate(BaseModel):
    question: Optional[str] = Field(default=None, min_length=15)
    options: Optional[List[str]] = Field(default=None, min_length=3, max_length=6)
    correct_answer: Optional[str] = None
    explanation: Optional[str] = Field(default=None, min_length=10)
    concept_hint: Optional[str] = None
    difficulty: Optional[str] = None
    question_type: Optional[str] = None
    tool_focus: Optional[str] = None
    is_active: Optional[bool] = None
    audit_status: Optional[str] = None
    audit_notes: Optional[str] = None


class FacultyQuestionAuditRequest(BaseModel):
    audit_status: str # audited_approved, needs_revision, unreviewed
    audit_notes: Optional[str] = None
    is_active: Optional[bool] = None


# v4.3 Production-Ready Spec Schemas
class ChoiceSlotSelectionRequest(BaseModel):
    slot_id: str
    chosen_tool: str


class GoldWalkthroughSubmit(BaseModel):
    media_url: str = Field(..., min_length=10)
    language: str = Field(default="en")
    notes: Optional[str] = None


class HintLadderRequest(BaseModel):
    lesson_id: str = "lesson_1"
    step: int = Field(default=1, ge=1, le=3)
    student_question: Optional[str] = None


class PreFlightCheckV43Request(BaseModel):
    artifact_url: str = Field(..., min_length=8)
    reflection: str = Field(default="")
    tool_used: str = Field(default="")
    creative_manifest_complete: bool = True
    contrast_ok: bool = True
    ai_disclosure_added: bool = True


class PortfolioJurySubmitRequest(BaseModel):
    scores: dict # 5 criteria -> int 1..4
    juror_2_id: Optional[str] = None
    notes: Optional[str] = None


class BlackoutWindowCreate(BaseModel):
    title: str = Field(..., min_length=3)
    window_type: str = Field(default="cie")
    start_date: str
    end_date: str
    pause_timers: bool = True


class OnboardingPledgeSubmit(BaseModel):
    privacy_notice_accepted: bool = True
    integrity_pledge_accepted: bool = True
    preferred_language: str = Field(default="en")


class WarmUpCompleteRequest(BaseModel):
    notes: Optional[str] = None


class LessonQuizSubmitRequest(BaseModel):
    answers: dict = Field(default_factory=dict)  # {question_id: selected_option_text}
