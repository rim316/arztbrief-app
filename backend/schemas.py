"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime


# ============================================================================
# User Schemas
# ============================================================================

class UserLogin(BaseModel):
    """Login request"""
    username: str
    password: str


class UserResponse(BaseModel):
    """User response (without password)"""
    id: int
    username: str
    email: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Patient Schemas
# ============================================================================

class PatientBase(BaseModel):
    """Base patient schema"""
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: Optional[str] = None
    insurance_name: Optional[str] = None
    insurance_number: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class PatientCreate(PatientBase):
    """Schema for creating a patient"""
    pass


class PatientUpdate(BaseModel):
    """Schema for updating a patient (all fields optional)"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    insurance_name: Optional[str] = None
    insurance_number: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class PatientResponse(PatientBase):
    """Schema for patient response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Recipient Schemas
# ============================================================================

class RecipientBase(BaseModel):
    """Base recipient schema"""
    recipient_type: str  # 'physician' or 'institution'
    title: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    institution_name: Optional[str] = None
    department: Optional[str] = None
    address: Optional[str] = None
    postal_code: Optional[str] = None
    city: Optional[str] = None
    phone: Optional[str] = None
    fax: Optional[str] = None
    email: Optional[str] = None


class RecipientCreate(RecipientBase):
    """Schema for creating a recipient"""
    pass


class RecipientUpdate(BaseModel):
    """Schema for updating a recipient (all fields optional)"""
    recipient_type: Optional[str] = None
    title: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    institution_name: Optional[str] = None
    department: Optional[str] = None
    address: Optional[str] = None
    postal_code: Optional[str] = None
    city: Optional[str] = None
    phone: Optional[str] = None
    fax: Optional[str] = None
    email: Optional[str] = None


class RecipientResponse(RecipientBase):
    """Schema for recipient response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Letter Schemas
# ============================================================================

class LetterBase(BaseModel):
    """Base letter schema"""
    patient_id: int
    recipient_id: Optional[int] = None
    letter_date: Optional[date] = None
    subject: Optional[str] = None
    betreff: Optional[str] = None
    anamnese: Optional[str] = None
    diagnosen: Optional[str] = None
    befunde: Optional[str] = None
    untersuchungen: Optional[str] = None
    medikation: Optional[str] = None
    therapie: Optional[str] = None
    beurteilung: Optional[str] = None
    empfehlungen: Optional[str] = None
    weiterbehandlung: Optional[str] = None


class LetterCreate(LetterBase):
    """Schema for creating a letter"""
    pass


class LetterUpdate(BaseModel):
    """Schema for updating a letter (all fields optional)"""
    patient_id: Optional[int] = None
    recipient_id: Optional[int] = None
    letter_date: Optional[date] = None
    status: Optional[str] = None
    subject: Optional[str] = None
    betreff: Optional[str] = None
    anamnese: Optional[str] = None
    diagnosen: Optional[str] = None
    befunde: Optional[str] = None
    untersuchungen: Optional[str] = None
    medikation: Optional[str] = None
    therapie: Optional[str] = None
    beurteilung: Optional[str] = None
    empfehlungen: Optional[str] = None
    weiterbehandlung: Optional[str] = None


class LetterResponse(LetterBase):
    """Schema for letter response"""
    id: int
    user_id: Optional[int] = None
    status: str
    pdf_path: Optional[str] = None
    docx_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    approved_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============================================================================
# Letter Version Schemas
# ============================================================================

class LetterVersionResponse(BaseModel):
    """Schema for letter version response"""
    id: int
    section_name: Optional[str] = None
    version_type: str
    content: Optional[str] = None
    created_at: datetime
    created_by: Optional[int] = None

    class Config:
        from_attributes = True


# ============================================================================
# Generic Responses
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    version: str


class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = False
    error: str
