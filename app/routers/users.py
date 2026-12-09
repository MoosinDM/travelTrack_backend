from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ..core.database import get_db
from ..schemas.user import UserCreate, UserUpdate, UserResponse, UserStats, UserGrowth
from ..models.user import User
from ..models.driver import Driver
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 100,
    user_type: str = None,
    account_status: str = None,
    db: Session = Depends(get_db)
):
    """Get all users with optional filtering"""
    query = db.query(User)

    if user_type:
        query = query.filter(User.user_type == user_type)
    if account_status:
        query = query.filter(User.account_status == account_status)

    users = query.offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get("/me", response_model=UserResponse)
def get_current_user(db: Session = Depends(get_db)):
    """Get current user (placeholder - needs authentication)"""
    # TODO: Implement proper authentication dependency
    # For now, return first user as placeholder
    user = db.query(User).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: str, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update user fields
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: str, db: Session = Depends(get_db)):
    """Delete user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(user)
    db.commit()
    return None


@router.get("/stats", response_model=UserStats)
def get_user_stats(db: Session = Depends(get_db)):
    """Get user statistics"""
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.account_status == "active").count()
    inactive_users = db.query(User).filter(User.account_status == "inactive").count()
    suspended_users = db.query(User).filter(User.account_status == "suspended").count()

    return UserStats(
        total_users=total_users,
        active_users=active_users,
        inactive_users=inactive_users,
        suspended_users=suspended_users
    )


@router.get("/growth", response_model=List[UserGrowth])
def get_user_growth(days: int = 30, db: Session = Depends(get_db)):
    """Get user growth metrics for the last N days"""
    growth_data = []
    today = datetime.utcnow().date()

    for i in range(days):
        date = today - timedelta(days=i)
        total_users = db.query(User).filter(User.created_at <= date).count()
        new_users = db.query(User).filter(
            User.created_at >= date,
            User.created_at < date + timedelta(days=1)
        ).count()
        active_users = db.query(User).filter(
            User.created_at <= date,
            User.account_status == "active"
        ).count()

        growth_data.append(UserGrowth(
            date=datetime.combine(date, datetime.min.time()),
            total_users=total_users,
            new_users=new_users,
            active_users=active_users
        ))

    return growth_data[::-1]  # Return in chronological order


@router.get("/{user_id}/driver", response_model=dict)
def get_driver_by_user_id(user_id: str, db: Session = Depends(get_db)):
    """
    Get driver ID associated with a user ID

    Args:
        user_id: The ID of the user
        db: Database session

    Returns:
        dict: Driver information including driver_id

    Raises:
        HTTPException: If user or driver profile not found
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "USER_NOT_FOUND",
                    "message": "User not found"
                }
            }
        )

    # Get driver profile associated with this user
    driver = db.query(Driver).filter(Driver.user_id == user_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_PROFILE_NOT_FOUND",
                    "message": "Driver profile not found for this user"
                }
            }
        )

    return {
        "success": True,
        "data": {
            "driver_id": str(driver.id),
            "user_id": str(user.id)
        }
    }
