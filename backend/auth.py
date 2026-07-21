"""
Authentication utilities
"""

import bcrypt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from database import get_db
from models import User
import base64

# HTTP Basic Auth (with auto_error=False to prevent browser popup)
security = HTTPBasic(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')


def authenticate_user(db: Session, username: str, password: str) -> User:
    """
    Authenticate a user by username and password.
    Returns User object if valid, None otherwise.
    """
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user.
    Uses HTTP Basic Auth for simplicity (MVP).

    NOTE: auto_error=False prevents browser auth popup.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            # No WWW-Authenticate header - prevents browser popup
        )

    user = authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            # No WWW-Authenticate header - prevents browser popup
        )
    return user


# Optional dependency - returns None if not authenticated
def get_current_user_optional(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Optional authentication - returns None if not authenticated.
    Used for endpoints that work with or without authentication.
    """
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None
