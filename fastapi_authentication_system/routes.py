"""
Authentication Routes
=====================

Exposes 3 endpoints under `/auth`:
1. `POST /auth/register` -> Create a new user account in SQLite
2. `POST /auth/login`    -> Verify credentials and return a custom JWT
3. `GET  /auth/profile`  -> Return the authenticated user's profile (JWT protected)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    hash_password,
    verify_password,
)
from dependencies import get_current_user, get_db
from models import User
from schema import TokenResponse, UserLogin, UserProfileResponse, UserRegister

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Register a new user after checking for duplicate email or username."""
    existing_user = (
        db.query(User)
        .filter(
            or_(
                User.email == payload.email,
                User.username == payload.username,
            )
        )
        .first()
    )
    if existing_user:
        if existing_user.email == payload.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is already taken",
        )

    new_user = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Authenticate user credentials and issue a signed custom HS256 JWT."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    access_token = create_access_token(
        subject=str(user.id),
        extra_claims={"username": user.username, "email": user.email},
    )
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/profile", response_model=UserProfileResponse)
async def profile(current_user: User = Depends(get_current_user)):
    """Protected endpoint returning the currently authenticated user's profile."""
    return current_user
