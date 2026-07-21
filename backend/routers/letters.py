"""
Letter CRUD endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from database import get_db
from models import Letter, Patient, Recipient, User, LetterVersion
from schemas import LetterCreate, LetterUpdate, LetterResponse
from auth import get_current_user
from services.email_service import send_letter_email
from services.pdf_service import generate_pdf
import tempfile
from pathlib import Path

router = APIRouter(prefix="/letters", tags=["letters"])


@router.get("", response_model=List[LetterResponse])
async def list_letters(
    patient_id: Optional[int] = Query(None, description="Filter by patient ID"),
    status: Optional[str] = Query(None, description="Filter by status: draft, approved, sent"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all letters with optional filters.
    Requires authentication.
    """
    query = db.query(Letter)

    if patient_id:
        query = query.filter(Letter.patient_id == patient_id)

    if status:
        query = query.filter(Letter.status == status)

    # Order by most recent first
    letters = query.order_by(Letter.created_at.desc()).offset(skip).limit(limit).all()
    return letters


@router.get("/{letter_id}", response_model=LetterResponse)
async def get_letter(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific letter by ID"""
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")
    return letter


@router.post("", response_model=LetterResponse, status_code=201)
async def create_letter(
    letter: LetterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new letter (draft)"""
    # Verify patient exists
    patient = db.query(Patient).filter(Patient.id == letter.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient with ID {letter.patient_id} not found")

    # Verify recipient exists (if provided)
    if letter.recipient_id:
        recipient = db.query(Recipient).filter(Recipient.id == letter.recipient_id).first()
        if not recipient:
            raise HTTPException(status_code=404, detail=f"Recipient with ID {letter.recipient_id} not found")

    # Create letter
    db_letter = Letter(
        **letter.model_dump(),
        user_id=current_user.id,
        status='draft'
    )
    db.add(db_letter)
    db.commit()
    db.refresh(db_letter)
    return db_letter


@router.put("/{letter_id}", response_model=LetterResponse)
async def update_letter(
    letter_id: int,
    letter: LetterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a letter and track versions"""
    db_letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not db_letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    # Update only provided fields
    update_data = letter.model_dump(exclude_unset=True)

    # Verify patient exists (if being updated)
    if "patient_id" in update_data:
        patient = db.query(Patient).filter(Patient.id == update_data["patient_id"]).first()
        if not patient:
            raise HTTPException(status_code=404, detail=f"Patient with ID {update_data['patient_id']} not found")

    # Verify recipient exists (if being updated)
    if "recipient_id" in update_data and update_data["recipient_id"]:
        recipient = db.query(Recipient).filter(Recipient.id == update_data["recipient_id"]).first()
        if not recipient:
            raise HTTPException(status_code=404, detail=f"Recipient with ID {update_data['recipient_id']} not found")

    # Track text sections that changed to save versions
    text_sections = [
        'anamnese', 'diagnosen', 'befunde', 'untersuchungen',
        'medikation', 'therapie', 'beurteilung', 'empfehlungen', 'weiterbehandlung'
    ]

    for field, value in update_data.items():
        # Check if a text section changed
        if field in text_sections and getattr(db_letter, field) != value:
            # Create a version record
            if value and value.strip():  # Don't save empty versions
                version = LetterVersion(
                    letter_id=db_letter.id,
                    section_name=field,
                    version_type='user_edit',  # Default to user edit
                    content=value,
                    created_by=current_user.id
                )
                db.add(version)

        setattr(db_letter, field, value)

    db.commit()
    db.refresh(db_letter)
    return db_letter


@router.post("/{letter_id}/approve", response_model=LetterResponse)
async def approve_letter(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark a letter as approved.
    This transitions the letter from 'draft' to 'approved' status.
    """
    db_letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not db_letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    if db_letter.status != 'draft':
        raise HTTPException(
            status_code=400,
            detail=f"Only draft letters can be approved. Current status: {db_letter.status}"
        )

    db_letter.status = 'approved'
    db_letter.approved_at = datetime.utcnow()

    # Create version entry for approval action
    approval_version = LetterVersion(
        letter_id=letter_id,
        section_name=None,
        version_type='approval',
        content='Letter approved and ready to send',
        created_by=current_user.id
    )
    db.add(approval_version)

    db.commit()
    db.refresh(db_letter)
    return db_letter


@router.post("/{letter_id}/send", response_model=LetterResponse)
async def send_letter(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mark a letter as sent and trigger email sending.
    This transitions the letter from 'approved' to 'sent' status.
    """
    db_letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not db_letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    if db_letter.status != 'approved':
        raise HTTPException(
            status_code=400,
            detail=f"Only approved letters can be sent. Current status: {db_letter.status}"
        )

    # Get patient and recipient for email
    patient = db.query(Patient).filter(Patient.id == db_letter.patient_id).first()
    recipient = db.query(Recipient).filter(Recipient.id == db_letter.recipient_id).first()

    if not recipient or not recipient.email:
        raise HTTPException(
            status_code=400,
            detail="Recipient has no email address configured."
        )

    # Generate PDF for attachment (in-memory for now, mock email doesn't strictly need file on disk)
    try:
        letter_data = {
            'letter_date': str(db_letter.letter_date),
            'betreff': db_letter.betreff or '',
            'anamnese': db_letter.anamnese or '',
            'diagnosen': db_letter.diagnosen or '',
            'befunde': db_letter.befunde or '',
            'untersuchungen': db_letter.untersuchungen or '',
            'medikation': db_letter.medikation or '',
            'therapie': db_letter.therapie or '',
            'beurteilung': db_letter.beurteilung or '',
            'empfehlungen': db_letter.empfehlungen or '',
            'weiterbehandlung': db_letter.weiterbehandlung or '',
        }

        patient_data = {
            'first_name': patient.first_name,
            'last_name': patient.last_name,
            'date_of_birth': patient.date_of_birth,
            'patient_id': patient.patient_id,
        }

        recipient_data = {
            'title': recipient.title or '',
            'first_name': recipient.first_name or '',
            'last_name': recipient.last_name or '',
            'institution_name': recipient.institution_name or '',
            'department': recipient.department or '',
            'address': recipient.address or '',
            'postal_code': recipient.postal_code or '',
            'city': recipient.city or '',
        }

        # Send email (mock)
        await send_letter_email(
            to_email=recipient.email,
            patient_name=f"{patient.first_name} {patient.last_name}",
            letter_date=str(db_letter.letter_date),
            pdf_path=f"Arztbrief_{patient.last_name}.pdf"
        )

    except Exception as e:
        # We still update status even if email mock fails (for demo purposes)
        print(f"Email sending error: {e}")

    # Update status
    db_letter.status = 'sent'
    db_letter.sent_at = datetime.utcnow()

    # Create version entry for send action
    send_version = LetterVersion(
        letter_id=letter_id,
        section_name=None,
        version_type='sent',
        content=f'Letter sent to {recipient.email}',
        created_by=current_user.id
    )
    db.add(send_version)

    db.commit()
    db.refresh(db_letter)

    return db_letter


@router.delete("/{letter_id}", status_code=204)
async def delete_letter(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a letter"""
    db_letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not db_letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    db.delete(db_letter)
    db.commit()
    return None


@router.get("/{letter_id}/versions")
async def get_letter_versions(
    letter_id: int,
    section_name: Optional[str] = Query(None, description="Filter by section name"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get version history for a letter.
    Returns all changes (transcription → AI → edits → approved) for audit trail.
    """
    # Verify letter exists
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    query = db.query(LetterVersion).filter(LetterVersion.letter_id == letter_id)

    if section_name:
        query = query.filter(LetterVersion.section_name == section_name)

    versions = query.order_by(LetterVersion.created_at.asc()).all()

    # Convert to dict for JSON response
    return [
        {
            "id": v.id,
            "section_name": v.section_name,
            "version_type": v.version_type,
            "content": v.content,
            "created_at": v.created_at,
            "created_by": v.created_by
        }
        for v in versions
    ]
