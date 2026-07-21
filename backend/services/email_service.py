"""
Email Service - For sending eArztbrief via email
"""

import os
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# SMTP Configuration
SMTP_CONFIG = {
    "host": os.getenv("SMTP_HOST", "mock"),
    "port": int(os.getenv("SMTP_PORT", "587")),
    "sender": os.getenv("SMTP_USER", "noreply@earztbrief.demo"),
}


async def send_letter_email(
    to_email: str,
    patient_name: str,
    letter_date: str,
    pdf_path: str = None,
    docx_path: str = None
) -> dict:
    """
    Send an email with the medical letter attached.
    For MVP local development, this defaults to a mock implementation that logs to console.

    Args:
        to_email: Recipient email address
        patient_name: Patient's name for the subject/body
        letter_date: Date of the letter
        pdf_path: Path to the generated PDF
        docx_path: Path to the generated DOCX

    Returns:
        dict: Success status and message
    """
    subject = f"Kardiologischer Arztbrief - {patient_name} ({letter_date})"

    html_body = f"""
    <html>
    <body>
        <h2>Kardiologischer Arztbrief</h2>
        <p>Sehr geehrte Kollegin, sehr geehrter Kollege,</p>
        <p>anbei erhalten Sie den Arztbrief für <strong>{patient_name}</strong> vom {letter_date}.</p>
        <p>Mit freundlichen Grüßen<br>Ihre Kardiologische Praxis</p>
        <hr>
        <small>Diese E-Mail wurde automatisch vom eArztbrief System generiert.</small>
    </body>
    </html>
    """

    # For local dev MVP, we just mock the email sending
    # In production, this would use smtplib to connect to an SMTP server
    logger.info("=" * 50)
    logger.info("MOCK EMAIL SENT")
    logger.info(f"From: {SMTP_CONFIG['sender']}")
    logger.info(f"To: {to_email}")
    logger.info(f"Subject: {subject}")
    if pdf_path:
        logger.info(f"Attached: {Path(pdf_path).name}")
    if docx_path:
        logger.info(f"Attached: {Path(docx_path).name}")
    logger.info("=" * 50)

    return {
        "success": True,
        "message": f"E-Mail erfolgreich an {to_email} gesendet (Mock)",
        "mock": True
    }
