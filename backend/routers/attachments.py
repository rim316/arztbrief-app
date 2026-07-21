"""
Attachment endpoints
"""

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path
from database import get_db
from models import User, Letter, Attachment
from auth import get_current_user
import os
import uuid

router = APIRouter(prefix="/attachments", tags=["attachments"])

# Attachment storage directory
ATTACHMENT_DIR = Path("/data/attachments")
ATTACHMENT_DIR.mkdir(parents=True, exist_ok=True)


@router.post("")
async def upload_attachment(
    letter_id: int = Form(...),
    description: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload an attachment for a letter.

    Args:
        letter_id: Letter ID
        description: Optional description
        file: File to upload

    Returns:
        Attachment metadata
    """
    # Verify letter exists
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    # Generate unique filename
    file_extension = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = ATTACHMENT_DIR / str(letter_id) / unique_filename

    # Create directory if needed
    file_path.parent.mkdir(parents=True, exist_ok=True)

    # Save file
    try:
        contents = await file.read()
        with open(file_path, 'wb') as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Create database record
    attachment = Attachment(
        letter_id=letter_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        file_size=len(contents),
        mime_type=file.content_type,
        description=description
    )

    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return {
        "id": attachment.id,
        "letter_id": attachment.letter_id,
        "filename": attachment.original_filename,
        "file_size": attachment.file_size,
        "mime_type": attachment.mime_type,
        "description": attachment.description,
        "uploaded_at": attachment.uploaded_at
    }


@router.get("/letter/{letter_id}")
async def list_attachments(
    letter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all attachments for a letter.
    """
    # Verify letter exists
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail=f"Letter with ID {letter_id} not found")

    attachments = db.query(Attachment).filter(Attachment.letter_id == letter_id).all()

    return [
        {
            "id": a.id,
            "letter_id": a.letter_id,
            "filename": a.original_filename,
            "file_size": a.file_size,
            "mime_type": a.mime_type,
            "description": a.description,
            "uploaded_at": a.uploaded_at
        }
        for a in attachments
    ]


@router.get("/{attachment_id}")
async def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Download an attachment.
    """
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail=f"Attachment with ID {attachment_id} not found")

    file_path = Path(attachment.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    return FileResponse(
        path=str(file_path),
        filename=attachment.original_filename,
        media_type=attachment.mime_type or "application/octet-stream"
    )


@router.delete("/{attachment_id}")
async def delete_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete an attachment.
    """
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail=f"Attachment with ID {attachment_id} not found")

    # Delete file from disk
    file_path = Path(attachment.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception as e:
            print(f"Warning: Failed to delete file {file_path}: {e}")

    # Delete database record
    db.delete(attachment)
    db.commit()

    return {"message": "Attachment deleted successfully"}
