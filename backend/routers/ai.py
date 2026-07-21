"""
AI Enhancement endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional
from database import get_db
from models import User, Letter
from auth import get_current_user
from services.ai_service import (
    enhance_medical_text,
    generate_subject_line,
    check_completeness,
    check_terminology_consistency
)

router = APIRouter(prefix="/ai", tags=["ai"])


# Request/Response schemas
class EnhanceTextRequest(BaseModel):
    section: str
    raw_text: str


class EnhanceTextResponse(BaseModel):
    enhanced_text: str
    section: str


class GenerateSubjectRequest(BaseModel):
    diagnoses: str
    patient_name: str


class GenerateSubjectResponse(BaseModel):
    subject: str


class CheckCompletenessRequest(BaseModel):
    letter_id: int


class CheckCompletenessResponse(BaseModel):
    warnings: List[Dict]


class CheckTerminologyRequest(BaseModel):
    letter_id: int


class CheckTerminologyResponse(BaseModel):
    issues: List[Dict]


# Endpoints
@router.post("/enhance", response_model=EnhanceTextResponse)
async def enhance_text(
    request: EnhanceTextRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Transform raw/dictated text into professional medical German.

    Example:
    ```
    {
      "section": "anamnese",
      "raw_text": "Patient kommt mit Luftnot, seit 3 Monaten..."
    }
    ```
    """
    try:
        enhanced = await enhance_medical_text(
            raw_text=request.raw_text,
            section_name=request.section
        )
        return EnhanceTextResponse(
            enhanced_text=enhanced,
            section=request.section
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI text enhancement failed: {str(e)}"
        )


@router.post("/subject", response_model=GenerateSubjectResponse)
async def generate_subject(
    request: GenerateSubjectRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Generate a professional subject line (Betreff) based on diagnoses and patient.

    Example:
    ```
    {
      "diagnoses": "Herzinsuffizienz NYHA II, arterielle Hypertonie",
      "patient_name": "Max Mustermann"
    }
    ```
    """
    try:
        subject = await generate_subject_line(
            diagnoses=request.diagnoses,
            patient_name=request.patient_name
        )
        return GenerateSubjectResponse(subject=subject)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Subject generation failed: {str(e)}"
        )


@router.post("/check-completeness", response_model=CheckCompletenessResponse)
async def check_letter_completeness(
    request: CheckCompletenessRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Check if a letter has all necessary sections and suggest missing content.

    Returns non-blocking warnings that the doctor can review.
    """
    # Get letter from database
    letter = db.query(Letter).filter(Letter.id == request.letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {request.letter_id} not found")

    # Build letter data dict
    letter_data = {
        "anamnese": letter.anamnese or "",
        "diagnosen": letter.diagnosen or "",
        "befunde": letter.befunde or "",
        "untersuchungen": letter.untersuchungen or "",
        "medikation": letter.medikation or "",
        "therapie": letter.therapie or "",
        "beurteilung": letter.beurteilung or "",
        "empfehlungen": letter.empfehlungen or "",
        "weiterbehandlung": letter.weiterbehandlung or "",
    }

    try:
        warnings = await check_completeness(letter_data)
        return CheckCompletenessResponse(warnings=warnings)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Completeness check failed: {str(e)}"
        )


@router.post("/check-terminology", response_model=CheckTerminologyResponse)
async def check_letter_terminology(
    request: CheckTerminologyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Check terminology consistency across all sections of a letter.

    Finds mixed languages, inconsistent synonyms, etc.
    """
    # Get letter from database
    letter = db.query(Letter).filter(Letter.id == request.letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {request.letter_id} not found")

    # Build letter data dict
    letter_data = {
        "anamnese": letter.anamnese or "",
        "diagnosen": letter.diagnosen or "",
        "befunde": letter.befunde or "",
        "untersuchungen": letter.untersuchungen or "",
        "medikation": letter.medikation or "",
        "therapie": letter.therapie or "",
        "beurteilung": letter.beurteilung or "",
        "empfehlungen": letter.empfehlungen or "",
        "weiterbehandlung": letter.weiterbehandlung or "",
    }

    try:
        issues = await check_terminology_consistency(letter_data)
        return CheckTerminologyResponse(issues=issues)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Terminology check failed: {str(e)}"
        )


@router.get("/health")
async def ai_health_check():
    """
    Check if AI/LLM service is configured and reachable.
    """
    from services.llm_client import test_llm_connection
    result = await test_llm_connection()
    return result
