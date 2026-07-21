"""
Recipient CRUD endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Recipient
from schemas import RecipientCreate, RecipientUpdate, RecipientResponse

router = APIRouter(prefix="/recipients", tags=["recipients"])


@router.get("", response_model=List[RecipientResponse])
async def list_recipients(
    search: Optional[str] = Query(None, description="Search by name, institution, or city"),
    recipient_type: Optional[str] = Query(None, description="Filter by type: physician or institution"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    List all recipients with optional filters.
    Search across names, institution_name, and city.
    """
    query = db.query(Recipient)

    if recipient_type:
        query = query.filter(Recipient.recipient_type == recipient_type)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Recipient.first_name.ilike(search_pattern)) |
            (Recipient.last_name.ilike(search_pattern)) |
            (Recipient.institution_name.ilike(search_pattern)) |
            (Recipient.city.ilike(search_pattern))
        )

    recipients = query.offset(skip).limit(limit).all()
    return recipients


@router.get("/{recipient_id}", response_model=RecipientResponse)
async def get_recipient(recipient_id: int, db: Session = Depends(get_db)):
    """Get a specific recipient by ID"""
    recipient = db.query(Recipient).filter(Recipient.id == recipient_id).first()
    if not recipient:
        raise HTTPException(status_code=404, detail=f"Recipient with ID {recipient_id} not found")
    return recipient


@router.post("", response_model=RecipientResponse, status_code=201)
async def create_recipient(recipient: RecipientCreate, db: Session = Depends(get_db)):
    """Create a new recipient"""
    # Validate recipient_type
    if recipient.recipient_type not in ["physician", "institution"]:
        raise HTTPException(
            status_code=400,
            detail="recipient_type must be either 'physician' or 'institution'"
        )

    db_recipient = Recipient(**recipient.model_dump())
    db.add(db_recipient)
    db.commit()
    db.refresh(db_recipient)
    return db_recipient


@router.put("/{recipient_id}", response_model=RecipientResponse)
async def update_recipient(
    recipient_id: int,
    recipient: RecipientUpdate,
    db: Session = Depends(get_db)
):
    """Update a recipient"""
    db_recipient = db.query(Recipient).filter(Recipient.id == recipient_id).first()
    if not db_recipient:
        raise HTTPException(status_code=404, detail=f"Recipient with ID {recipient_id} not found")

    # Update only provided fields
    update_data = recipient.model_dump(exclude_unset=True)

    # Validate recipient_type if provided
    if "recipient_type" in update_data and update_data["recipient_type"] not in ["physician", "institution"]:
        raise HTTPException(
            status_code=400,
            detail="recipient_type must be either 'physician' or 'institution'"
        )

    for field, value in update_data.items():
        setattr(db_recipient, field, value)

    db.commit()
    db.refresh(db_recipient)
    return db_recipient


@router.delete("/{recipient_id}", status_code=204)
async def delete_recipient(recipient_id: int, db: Session = Depends(get_db)):
    """Delete a recipient"""
    db_recipient = db.query(Recipient).filter(Recipient.id == recipient_id).first()
    if not db_recipient:
        raise HTTPException(status_code=404, detail=f"Recipient with ID {recipient_id} not found")

    db.delete(db_recipient)
    db.commit()
    return None
