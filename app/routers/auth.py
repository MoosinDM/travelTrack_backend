from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..schemas.auth import (
    UserRegister, UserLogin, Token, TokenData,
    PasswordReset, PasswordResetConfirm, EmailVerification, RefreshTokenRequest
)
from ..models.user import User
from ..models.driver import Driver
from ..models.department import Department
from ..services.security import (
    verify_password, get_password_hash,
    create_access_token, create_refresh_token, decode_token
)
from datetime import datetime

router = APIRouter()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register a new user"""
    # Log incoming request data
    import logging
    import json
    logger = logging.getLogger(__name__)
    
    # Convert to dict and handle UUID serialization
    request_data = user_data.dict()
    logger.info(f"Registration request received: {json.dumps(request_data, default=str)}")
    # Also print for immediate visibility
    print(f"[REGISTRATION] Request received: {json.dumps(request_data, default=str)}")
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new department for Departmental users
    department_id = user_data.department_id
    if user_data.user_type == "Departmental":
        # If department_id is not provided, create a new department
        if not department_id:
            # Generate unique department code based on user name
            department_code = f"DEPT-{user_data.name[:10].upper().replace(' ', '')}-{datetime.utcnow().strftime('%Y%m%d')}"
            new_department = Department(
                department_name=f"{user_data.name}'s Department",
                department_code=department_code,
                admin_id=None  # Will be set after user is created
            )
            db.add(new_department)
            db.commit()
            db.refresh(new_department)
            department_id = str(new_department.id)
        else:
            # Validate that provided department exists
            department = db.query(Department).filter(Department.id == department_id).first()
            if not department:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Department not found"
                )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    print(f"[DEBUG] Registration - user_type: {user_data.user_type}, department_id: {department_id}")
    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        name=user_data.name,
        phone=user_data.phone,
        user_type=user_data.user_type,
        department_id=department_id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Set the new user as admin of the newly created department
    if user_data.user_type == "Departmental" and not user_data.department_id:
        new_department.admin_id = new_user.id
        db.commit()
        db.refresh(new_department)

    # Create driver profile if user_type is Driver
    if new_user.user_type == "Driver":
        new_driver = Driver(
            user_id=new_user.id,
            department_id=department_id
        )
        db.add(new_driver)
        db.commit()
        db.refresh(new_driver)

    # Create tokens
    access_token = create_access_token(data={
        "sub": str(new_user.id), 
        "email": new_user.email, 
        "user_type": new_user.user_type,
        "name": new_user.name,
        "phone": new_user.phone,
        "department_id": str(new_user.department_id) if new_user.department_id else None
    })
    refresh_token = create_refresh_token(data={"sub": str(new_user.id)})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """User login"""
    # Find user by email
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check account status
    if user.account_status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is {user.account_status}"
        )

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    # Create tokens
    access_token = create_access_token(data={
        "sub": str(user.id), 
        "email": user.email, 
        "user_type": user.user_type, 
        "name": user.name, 
        "phone": user.phone,
        "department_id": str(user.department_id) if user.department_id else None
    })
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/logout")
def logout():
    """User logout"""
    return {"message": "Successfully logged out"}


@router.post("/refresh-token", response_model=Token)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token"""
    # Decode refresh token
    payload = decode_token(request.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Create new tokens
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email, "user_type": user.user_type})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post("/forgot-password")
def forgot_password(request: PasswordReset, db: Session = Depends(get_db)):
    """Request password reset"""
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        # Don't reveal if email exists
        return {"message": "If email exists, password reset link has been sent"}

    # In production, send email with reset token
    # For now, just return a message
    return {"message": "Password reset link has been sent to your email"}


@router.post("/reset-password")
def reset_password(request: PasswordResetConfirm, db: Session = Depends(get_db)):
    """Reset password with token"""
    # Decode token
    payload = decode_token(request.token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update password
    user.password_hash = get_password_hash(request.new_password)
    db.commit()

    return {"message": "Password has been reset successfully"}


@router.post("/verify-email")
def verify_email(request: EmailVerification, db: Session = Depends(get_db)):
    """Verify email address"""
    # Decode token
    payload = decode_token(request.token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # In production, update email verification status
    # For now, just return a message
    return {"message": "Email verified successfully"}
