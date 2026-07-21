"""
eArztbrief Backend - FastAPI Application
AI-Assisted Electronic Medical Letter System for German Cardiologists
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# Import routers
from routers import patients, recipients, auth, letters, ai, transcription, documents, attachments

# Application instance
app = FastAPI(
    title="eArztbrief API",
    description="AI-Assisted Electronic Medical Letter System for German Cardiologists",
    version="1.0.0"
)

# CORS middleware - allow frontend to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers (no /api prefix here - nginx already routes /api/* to backend)
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(recipients.router)
app.include_router(letters.router)
app.include_router(ai.router)
app.include_router(transcription.router)
app.include_router(documents.router)
app.include_router(attachments.router)

# ============================================================================
# Health Check Endpoint (REQUIRED)
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Health check endpoint for Docker healthcheck.
    Returns 200 OK if service is running.
    """
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "eArztbrief-backend",
            "version": "1.0.0"
        }
    )

# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint - API info"""
    return {
        "message": "eArztbrief API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# ============================================================================
# Run Application
# ============================================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=3000,
        reload=True
    )
