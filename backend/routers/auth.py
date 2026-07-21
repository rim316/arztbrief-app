"""
Authentication endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import UserLogin, UserResponse
from auth import authenticate_user, get_current_user

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=UserResponse)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """
    Login endpoint.
    For MVP, this uses HTTP Basic Auth in subsequent requests.
    Returns user info if credentials are valid.

    NOTE: Does NOT send WWW-Authenticate header to prevent browser popup.
    """
    user = authenticate_user(db, user_login.username, user_login.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            # No WWW-Authenticate header - prevents browser auth popup
        )
    return user


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user info.
    Requires HTTP Basic Auth credentials.
    """
    return current_user


@router.post("/logout")
async def logout():
    """
    Logout endpoint (placeholder for MVP).
    In production, this would invalidate session tokens.
    For HTTP Basic Auth, client should clear credentials.
    """
    return {"message": "Logged out successfully"}
