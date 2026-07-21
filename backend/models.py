"""
SQLAlchemy ORM Models
"""

from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    email = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    letters = relationship("Letter", back_populates="user")


class Patient(Base):
    """Patient model (synthetic test data)"""
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(20))
    insurance_name = Column(String(200))
    insurance_number = Column(String(100))
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    letters = relationship("Letter", back_populates="patient")


class Recipient(Base):
    """Recipient model (physicians, institutions)"""
    __tablename__ = "recipients"

    id = Column(Integer, primary_key=True, index=True)
    recipient_type = Column(String(50), nullable=False, index=True)  # 'physician' or 'institution'
    title = Column(String(50))
    first_name = Column(String(100))
    last_name = Column(String(100))
    institution_name = Column(String(200))
    department = Column(String(200))
    address = Column(Text)
    postal_code = Column(String(20))
    city = Column(String(100))
    phone = Column(String(50))
    fax = Column(String(50))
    email = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    letters = relationship("Letter", back_populates="recipient")


class Letter(Base):
    """Letter model (main document)"""
    __tablename__ = "letters"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"))
    recipient_id = Column(Integer, ForeignKey("recipients.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Letter metadata
    letter_date = Column(Date, nullable=False, server_default=func.current_date())
    status = Column(String(50), nullable=False, default='draft', index=True)  # 'draft', 'approved', 'sent'

    # Generated subject line
    subject = Column(Text)

    # Section content (current approved version) - stored as JSON for flexibility
    patientendaten = Column(JSON)
    empfaenger = Column(JSON)
    betreff = Column(Text)
    anamnese = Column(Text)
    diagnosen = Column(Text)
    befunde = Column(Text)
    untersuchungen = Column(Text)
    medikation = Column(Text)
    therapie = Column(Text)
    beurteilung = Column(Text)
    empfehlungen = Column(Text)
    weiterbehandlung = Column(Text)

    # File paths for generated documents
    pdf_path = Column(String(500))
    docx_path = Column(String(500))

    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    approved_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))

    # Relationships
    patient = relationship("Patient", back_populates="letters")
    recipient = relationship("Recipient", back_populates="letters")
    user = relationship("User", back_populates="letters")
    versions = relationship("LetterVersion", back_populates="letter", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="letter", cascade="all, delete-orphan")


class LetterVersion(Base):
    """Letter version model (audit trail)"""
    __tablename__ = "letter_versions"

    id = Column(Integer, primary_key=True, index=True)
    letter_id = Column(Integer, ForeignKey("letters.id", ondelete="CASCADE"), index=True)
    section_name = Column(String(100), nullable=False)  # 'anamnese', 'diagnosen', etc.
    version_type = Column(String(50), nullable=False)   # 'transcription', 'ai_suggestion', 'user_edit', 'approved'
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    letter = relationship("Letter", back_populates="versions")


class Attachment(Base):
    """Attachment model (Anlagen)"""
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    letter_id = Column(Integer, ForeignKey("letters.id", ondelete="CASCADE"), index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    description = Column(Text)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    letter = relationship("Letter", back_populates="attachments")
