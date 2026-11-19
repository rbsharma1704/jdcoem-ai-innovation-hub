"""
Skill Passport and AI Tool Passport Router.
Implements Rule #7:
- Skill Passport tracking baseline skill, measured growth, and faculty-verified competencies
- AI Tool Passport tracking claimed use versus faculty-verified proficiency
- Preserves history across track changes
- Students and club cannot certify themselves
- Public share is off by default, time-limited, and instantly revocable
"""
import uuid
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    SkillPassport, ToolUseEvidence, CompetencyDecision, StudentProject,
    ToolCatalog, User, StudentTrackSelection, Track
)
from app.schemas import PassportShareToggle, ToolEvidenceSubmit, ToolEvidenceVerify
from app.security import (
    get_current_user, require_role, log_audit_event,
    ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN, ROLE_STUDENT
)

router = APIRouter(prefix="/api/v1", tags=["Skill & Tool Passports"])

@router.get("/me/skill-passport")
def get_my_passport(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns the comprehensive Skill Passport & AI Tool Passport for the current student.
    Distinguishes unverified participation, claimed tool use, and faculty-verified competency.
    """
    # 1. Skill Passport record
    passport = db.query(SkillPassport).filter(SkillPassport.student_id == current_user.id).first()
    if not passport:
        passport = SkillPassport(
            student_id=current_user.id,
            baseline_assessment="Semester 3 Baseline: Fundamental programming, introductory algorithms, basic Git literacy.",
            growth_notes="Demonstrating applied AI tool integration, verification discipline, and modular system design."
        )
        db.add(passport)
        db.commit()

    # 2. Verified Competencies
    verified_competencies = db.query(CompetencyDecision).filter(
        CompetencyDecision.student_id == current_user.id,
        CompetencyDecision.decision == "competent"
    ).all()

    # 3. AI Tool Passport (claimed vs demonstrated vs verified)
    tool_evidence = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == current_user.id
    ).all()

    tool_items = []
    for te in tool_evidence:
        tool = db.query(ToolCatalog).filter(ToolCatalog.id == te.tool_id).first()
        verifier = db.query(User).filter(User.id == te.verified_by).first() if te.verified_by else None
        tool_items.append({
            "id": te.id,
            "tool_name": tool.name if tool else "Custom Tool",
            "category": tool.category if tool else "General",
            "activity_description": te.activity_description,
            "artifact_ref": te.artifact_ref,
            "proficiency_level": te.proficiency_level, # claimed, demonstrated, faculty_verified
            "verified_by": verifier.display_name if verifier else None,
            "verified_at": te.verified_at.isoformat() if te.verified_at else None
        })

    # 4. Track Enrollment History
    track_selections = db.query(StudentTrackSelection).filter(
        StudentTrackSelection.student_id == current_user.id
    ).order_by(StudentTrackSelection.selected_at).all()

    track_history = []
    for ts in track_selections:
        t = db.query(Track).filter(Track.id == ts.track_id).first()
        if t:
            track_history.append({
                "track_name": t.name,
                "selected_at": ts.selected_at.isoformat(),
                "status": ts.status
            })

    return {
        "data": {
            "student_name": current_user.display_name,
            "institutional_id": current_user.institutional_id,
            "baseline_assessment": passport.baseline_assessment,
            "growth_notes": passport.growth_notes,
            "share_status": {
                "share_enabled": passport.share_enabled,
                "share_token": passport.share_token,
                "share_expires_at": passport.share_expires_at.isoformat() if passport.share_expires_at else None,
                "public_url": f"/api/v1/public/passport/{passport.share_token}" if passport.share_enabled and passport.share_token else None
            },
            "verified_competencies": [
                {
                    "id": vc.id,
                    "statement": vc.competency_statement,
                    "decision": vc.decision,
                    "decided_by": vc.decided_by,
                    "decided_at": vc.decided_at.isoformat(),
                    "evidence_snapshot": vc.evidence_snapshot
                }
                for vc in verified_competencies
            ],
            "ai_tool_passport": tool_items,
            "track_history": track_history
        }
    }

@router.post("/me/skill-passport/share")
def enable_passport_share(
    payload: PassportShareToggle,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    PASS-01: Enables public share link for Skill Passport with optional expiration.
    Off by default.
    """
    passport = db.query(SkillPassport).filter(SkillPassport.student_id == current_user.id).first()
    if not passport:
        passport = SkillPassport(student_id=current_user.id)
        db.add(passport)

    if payload.share_enabled:
        token = str(uuid.uuid4()).replace("-", "")[:24]
        days = payload.expires_in_days or 30
        passport.share_token = token
        passport.share_enabled = True
        passport.share_expires_at = datetime.utcnow() + timedelta(days=days)
    else:
        passport.share_enabled = False
        passport.share_token = None
        passport.share_expires_at = None

    passport.updated_at = datetime.utcnow()
    db.commit()

    log_audit_event(db, current_user.id, "PASSPORT_SHARE_TOGGLED", "skill_passports", passport.id, {
        "enabled": payload.share_enabled
    })

    return {
        "data": {
            "share_enabled": passport.share_enabled,
            "share_token": passport.share_token,
            "share_expires_at": passport.share_expires_at.isoformat() if passport.share_expires_at else None,
            "public_url": f"/api/v1/public/passport/{passport.share_token}" if passport.share_enabled else None
        }
    }

@router.delete("/me/skill-passport/share")
def revoke_passport_share(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    PASS-02: Instantly revokes public share link for Skill Passport.
    """
    passport = db.query(SkillPassport).filter(SkillPassport.student_id == current_user.id).first()
    if not passport or not passport.share_enabled:
        return {"data": {"share_enabled": False, "message": "Share link is already inactive."}}

    passport.share_enabled = False
    passport.share_token = None
    passport.share_expires_at = None
    passport.updated_at = datetime.utcnow()
    db.commit()

    log_audit_event(db, current_user.id, "PASSPORT_SHARE_REVOKED", "skill_passports", passport.id)
    return {"data": {"share_enabled": False, "message": "Public share link revoked successfully."}}

@router.get("/public/passport/{token}")
def get_public_passport(token: str, db: Session = Depends(get_db)):
    """
    Public view of student Skill Passport.
    Returns 404/410 if link is disabled or expired.
    Sanitizes private student contact details and internal disciplinary notes.
    """
    passport = db.query(SkillPassport).filter(
        SkillPassport.share_token == token,
        SkillPassport.share_enabled == True
    ).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Skill Passport share link not found or has been revoked.")

    if passport.share_expires_at and datetime.utcnow() > passport.share_expires_at:
        raise HTTPException(status_code=410, detail="Skill Passport share link has expired.")

    student = db.query(User).filter(User.id == passport.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student record not found.")

    verified_competencies = db.query(CompetencyDecision).filter(
        CompetencyDecision.student_id == student.id,
        CompetencyDecision.decision == "competent"
    ).all()

    tool_evidence = db.query(ToolUseEvidence).filter(
        ToolUseEvidence.student_id == student.id,
        ToolUseEvidence.proficiency_level == "faculty_verified"
    ).all()

    return {
        "data": {
            "student_display_name": student.display_name,
            "department": student.department_id,
            "baseline_assessment": passport.baseline_assessment,
            "growth_notes": passport.growth_notes,
            "verified_competencies": [
                {
                    "statement": vc.competency_statement,
                    "verified_at": vc.decided_at.isoformat()
                }
                for vc in verified_competencies
            ],
            "verified_tools": [
                {
                    "tool_id": te.tool_id,
                    "activity": te.activity_description,
                    "verified_at": te.verified_at.isoformat() if te.verified_at else None
                }
                for te in tool_evidence
            ]
        }
    }

@router.post("/tools/evidence", status_code=status.HTTP_201_CREATED)
def submit_tool_evidence(
    payload: ToolEvidenceSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Student submits practical evidence of AI tool usage for Tool Passport."""
    tool = db.query(ToolCatalog).filter(ToolCatalog.id == payload.tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found in catalog")

    evidence = ToolUseEvidence(
        student_id=current_user.id,
        tool_id=tool.id,
        student_project_id=payload.student_project_id,
        activity_description=payload.activity_description,
        artifact_ref=payload.artifact_ref,
        proficiency_level="claimed" # Claimed until faculty verification
    )
    db.add(evidence)
    db.commit()

    log_audit_event(db, current_user.id, "TOOL_EVIDENCE_SUBMITTED", "tool_use_evidence", evidence.id, {"tool": tool.name})
    return {"data": {"id": evidence.id, "proficiency_level": evidence.proficiency_level, "message": "Tool use evidence recorded."}}

@router.post("/tools/evidence/{evidence_id}/verify")
def verify_tool_proficiency(
    evidence_id: str,
    payload: ToolEvidenceVerify,
    current_user: User = Depends(require_role([ROLE_FACULTY_ASSESSOR, ROLE_TIL_ADMIN])),
    db: Session = Depends(get_db)
):
    """
    Authorized faculty verifies demonstrated tool proficiency.
    Rule #7: Students and club cannot certify themselves.
    """
    evidence = db.query(ToolUseEvidence).filter(ToolUseEvidence.id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Tool evidence record not found")

    evidence.proficiency_level = payload.proficiency_level
    evidence.verified_by = current_user.id
    evidence.verified_at = datetime.utcnow()
    db.commit()

    log_audit_event(db, current_user.id, "TOOL_PROFICIENCY_VERIFIED", "tool_use_evidence", evidence.id, {
        "level": payload.proficiency_level,
        "student_id": evidence.student_id
    })

    return {"data": {"id": evidence.id, "proficiency_level": evidence.proficiency_level, "message": "Tool proficiency verified by faculty."}}
