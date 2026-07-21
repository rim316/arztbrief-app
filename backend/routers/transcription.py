"""
Transcription endpoints — powered by faster-whisper.
"""

import logging

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from models import User, LetterVersion, Letter
from auth import get_current_user
from database import get_db
from sqlalchemy.orm import Session
from services import whisper_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/transcribe", tags=["transcription"])

# Allowed MIME-type prefixes for audio uploads
_ALLOWED_CONTENT_TYPES = ("audio/", "video/webm")


@router.post("")
async def transcribe_audio(
    letter_id: int = Form(...),
    section_name: str = Form(...),
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Transcribe an audio recording to German text using faster-whisper.

    Args:
        letter_id:    ID of the letter this transcription belongs to.
        section_name: Letter section (e.g. "anamnese", "diagnosen").
        audio:        Audio file uploaded by the client (webm, mp3, wav, …).

    Returns:
        JSON with the transcribed text and metadata.
    """
    content_type = audio.content_type or ""
    if not any(content_type.startswith(t) for t in _ALLOWED_CONTENT_TYPES):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{content_type}'. Please upload an audio file.",
        )

    audio_data = await audio.read()
    if len(audio_data) == 0:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    logger.info(
        "[Transcription] section='%s', size=%d bytes, user=%s",
        section_name,
        len(audio_data),
        current_user.id,
    )

    try:
        transcription = await whisper_service.transcribe(audio_data, language="de")
    except Exception as exc:
        logger.exception("[Transcription] faster-whisper failed: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="Transcription failed. Please try again or check the service logs.",
        ) from exc

    # Persist the transcription as a letter version
    try:
        letter = db.query(Letter).filter(Letter.id == letter_id).first()
        if letter:
            version = LetterVersion(
                letter_id=letter_id,
                section_name=section_name,
                version_type="transcription",
                content=transcription,
                created_by=current_user.id,
            )
            db.add(version)
            db.commit()
    except Exception as exc:
        logger.warning("[Transcription] Failed to save version to DB: %s", exc)

    return {
        "text": transcription,
        "section": section_name,
        "audio_size": len(audio_data),
    }


@router.get("/health")
async def transcription_health():
    """Return the current transcription service status and model info."""
    info = whisper_service.model_info()
    return {
        "status": "ok",
        "engine": "faster-whisper",
        **info,
    }
