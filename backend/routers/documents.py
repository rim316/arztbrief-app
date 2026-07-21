"""
Document generation endpoints (PDF, DOCX)
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from database import get_db
from models import User, Letter, Patient, Recipient
from auth import get_current_user
from services.pdf_service import generate_pdf
from services.docx_service import generate_docx
import os

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("/letters/{letter_id}/pdf")
async def generate_letter_pdf(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate PDF for a letter.

    Returns PDF file for download.
    """
    # Get letter
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    # Get patient
    patient = db.query(Patient).filter(Patient.id == letter.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get recipient (optional)
    recipient = None
    if letter.recipient_id:
        recipient = db.query(Recipient).filter(Recipient.id == letter.recipient_id).first()

    # Prepare data
    letter_data = {
        'letter_date': str(letter.letter_date),
        'betreff': letter.betreff or '',
        'anamnese': letter.anamnese or '',
        'diagnosen': letter.diagnosen or '',
        'befunde': letter.befunde or '',
        'untersuchungen': letter.untersuchungen or '',
        'medikation': letter.medikation or '',
        'therapie': letter.therapie or '',
        'beurteilung': letter.beurteilung or '',
        'empfehlungen': letter.empfehlungen or '',
        'weiterbehandlung': letter.weiterbehandlung or '',
    }

    patient_data = {
        'first_name': patient.first_name,
        'last_name': patient.last_name,
        'date_of_birth': patient.date_of_birth,
        'patient_id': patient.patient_id,
    }

    recipient_data = None
    if recipient:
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

    try:
        # Generate PDF
        pdf_bytes = generate_pdf(letter_data, patient_data, recipient_data, current_user.username)

        # Save path to database (optional)
        # letter.pdf_path = f"/data/generated/letter_{letter_id}.pdf"
        # db.commit()

        # Return PDF
        filename = f"Arztbrief_{patient.last_name}_{letter.letter_date}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


@router.get("/letters/{letter_id}/docx")
async def generate_letter_docx(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate DOCX for a letter.

    Returns DOCX file for download.
    """
    # Get letter
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    # Get patient
    patient = db.query(Patient).filter(Patient.id == letter.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get recipient (optional)
    recipient = None
    if letter.recipient_id:
        recipient = db.query(Recipient).filter(Recipient.id == letter.recipient_id).first()

    # Prepare data
    letter_data = {
        'letter_date': str(letter.letter_date),
        'betreff': letter.betreff or '',
        'anamnese': letter.anamnese or '',
        'diagnosen': letter.diagnosen or '',
        'befunde': letter.befunde or '',
        'untersuchungen': letter.untersuchungen or '',
        'medikation': letter.medikation or '',
        'therapie': letter.therapie or '',
        'beurteilung': letter.beurteilung or '',
        'empfehlungen': letter.empfehlungen or '',
        'weiterbehandlung': letter.weiterbehandlung or '',
    }

    patient_data = {
        'first_name': patient.first_name,
        'last_name': patient.last_name,
        'date_of_birth': patient.date_of_birth,
        'patient_id': patient.patient_id,
    }

    recipient_data = None
    if recipient:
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

    try:
        # Generate DOCX
        docx_bytes = generate_docx(letter_data, patient_data, recipient_data, current_user.username)

        # Return DOCX
        filename = f"Arztbrief_{patient.last_name}_{letter.letter_date}.docx"
        return Response(
            content=docx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DOCX generation failed: {str(e)}")
