"""
Whisper transcription service using faster-whisper.

Model is loaded once at startup and reused across requests.
Defaults to the tiny model so it works on CPU-only containers.
Override WHISPER_MODEL env var (e.g. "base", "small", "medium") for higher accuracy.
"""

import io
import os
import logging
import tempfile

logger = logging.getLogger(__name__)

# Model size: tiny (75 MB) is fast on CPU; set WHISPER_MODEL=small or medium for better accuracy.
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL", "medium")  # tiny, base, small, medium, large
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

_model = None


def _get_model():
    """Lazy-load the model once and cache it."""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel  # noqa: import-outside-toplevel
        logger.info(
            "Loading Whisper model '%s' on %s (compute=%s) …",
            WHISPER_MODEL_SIZE,
            WHISPER_DEVICE,
            WHISPER_COMPUTE_TYPE,
        )
        _model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device=WHISPER_DEVICE,
            compute_type=WHISPER_COMPUTE_TYPE,
        )
        logger.info("Whisper model loaded.")
    return _model


async def transcribe(audio_data: bytes, language: str = "de") -> str:
    """
    Transcribe raw audio bytes to text.

    Args:
        audio_data: Raw bytes of the audio file (webm, mp3, wav, …).
        language:   ISO-639-1 language code. Defaults to German ("de").

    Returns:
        The full transcribed text as a single string.

    Raises:
        RuntimeError: If the model cannot be loaded or transcription fails.
    """
    model = _get_model()

    # faster-whisper needs a file path or a file-like object that supports seek().
    # We write the bytes to a temporary file so ffmpeg (used internally) can decode it.
    with tempfile.NamedTemporaryFile(suffix=".audio", delete=True) as tmp:
        tmp.write(audio_data)
        tmp.flush()

        segments, info = model.transcribe(
            tmp.name,
            language=language,
            beam_size=5,
            vad_filter=True,           # skip silence
            vad_parameters={"min_silence_duration_ms": 500},
        )

        logger.info(
            "Detected language '%s' with probability %.2f",
            info.language,
            info.language_probability,
        )

        # Collect all segment texts into one string
        text = " ".join(segment.text.strip() for segment in segments).strip()

    return text


def model_info() -> dict:
    """Return current model configuration (no heavy load)."""
    return {
        "model": WHISPER_MODEL_SIZE,
        "device": WHISPER_DEVICE,
        "compute_type": WHISPER_COMPUTE_TYPE,
        "loaded": _model is not None,
    }
