# ============================================================================
# eArztbrief Backend - FastAPI + Faster Whisper + LaTeX
# ============================================================================
# Python 3.11 with:
# - FastAPI for REST API
# - Faster Whisper for German speech-to-text (tiny model by default)
# - TeXLive for PDF generation
# - Non-root user for security
# ============================================================================

FROM python:3.11-slim

# ============================================
# Install system dependencies
# ============================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    # TeXLive for PDF generation (full installation ~2GB)
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-lang-german \
    # FFmpeg required by faster-whisper for audio decoding
    ffmpeg \
    # Tools for health checks and debugging
    curl \
    # Build tools for Python packages
    gcc \
    g++ \
    make \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# ============================================
# SECURITY: Create non-root user
# ============================================
RUN groupadd -g 1001 appgroup && \
    useradd -u 1001 -g appgroup -s /bin/bash -m appuser

WORKDIR /app

# ============================================
# Install Python dependencies
# ============================================
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ============================================
# Copy application code
# ============================================
COPY --chown=appuser:appgroup . .

# ============================================
# Create data directories for file storage
# ============================================
RUN mkdir -p /data/attachments /data/generated /data/audio && \
    chown -R appuser:appgroup /data

# ============================================
# Switch to non-root user
# ============================================
USER appuser

EXPOSE 3000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000", "--reload"]
