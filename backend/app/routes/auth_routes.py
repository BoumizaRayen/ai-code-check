"""
AI-Code-Check (ACC) — Auth Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import (
    UserRegister, UserLogin, UserResponse, UserUpdate,
    TokenResponse, APIResponse,
)
from app.auth import (
    hash_password, verify_password, create_access_token, get_current_user,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=APIResponse)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Register a new user account."""
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un compte avec cet email existe déjà",
        )

    user = User(
        email=payload.email,
        name=payload.name,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.id})
    user_resp = UserResponse.model_validate(user)

    return APIResponse(
        status="success",
        message="Inscription réussie",
        data=TokenResponse(access_token=token, user=user_resp).model_dump(),
    )


@router.post("/login", response_model=APIResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Login and receive a JWT token."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé",
        )

    token = create_access_token(data={"sub": user.id})
    user_resp = UserResponse.model_validate(user)

    return APIResponse(
        status="success",
        message="Connexion réussie",
        data=TokenResponse(access_token=token, user=user_resp).model_dump(),
    )


@router.get("/me", response_model=APIResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current authenticated user profile."""
    user_resp = UserResponse.model_validate(current_user)
    return APIResponse(status="success", data=user_resp.model_dump())


@router.put("/profile", response_model=APIResponse)
def update_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user profile."""
    if payload.name is not None:
        current_user.name = payload.name
    if payload.email is not None:
        existing = db.query(User).filter(
            User.email == payload.email, User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cet email est déjà utilisé",
            )
        current_user.email = payload.email

    db.commit()
    db.refresh(current_user)

    user_resp = UserResponse.model_validate(current_user)
    return APIResponse(
        status="success", message="Profil mis à jour", data=user_resp.model_dump()
    )
