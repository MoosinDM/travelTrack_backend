from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Union
from uuid import UUID
from ..core.database import get_db
from ..schemas.driver import (
    DriverCreate, DriverUpdate, DriverResponse,
    DriverStatusUpdate, DriverLocationUpdate,
    DriverLocationResponse, DriverWorkingHours
)
from ..models.driver import Driver
from ..models.trip import Trip
from datetime import datetime

router = APIRouter()


def to_uuid(value: Union[str, UUID]) -> UUID:
    """Convert a string to UUID if necessary"""
    if isinstance(value, UUID):
        return value
    try:
        return UUID(value)
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UUID format"
        )


@router.get("/", response_model=List[DriverResponse])
def get_drivers(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    db: Session = Depends(get_db)
):
    """Get all drivers with optional filtering"""
    query = db.query(Driver)

    if status:
        query = query.filter(Driver.current_status == status)

    drivers = query.offset(skip).limit(limit).all()
    return drivers


@router.get("/{driver_id}", response_model=DriverResponse)
def get_driver(driver_id: str, db: Session = Depends(get_db)):
    """Get driver by ID"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    return driver


@router.put("/{driver_id}/status", response_model=DriverResponse)
def update_driver_status(
    driver_id: str,
    status_update: DriverStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update driver status"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    driver.current_status = status_update.status
    db.commit()
    db.refresh(driver)
    return driver


@router.get("/{driver_id}/working-hours", response_model=DriverWorkingHours)
def get_driver_working_hours(driver_id: str, db: Session = Depends(get_db)):
    """Get driver working hours"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    return DriverWorkingHours(
        driver_id=driver.id,
        today=driver.today_working_hours,
        yesterday=driver.yesterday_working_hours,
        weekly=driver.weekly_working_hours
    )


@router.get("/{driver_id}/location", response_model=DriverLocationResponse)
def get_driver_location(driver_id: str, db: Session = Depends(get_db)):
    """Get driver current location"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    return DriverLocationResponse(
        driver_id=driver.id,
        latitude=driver.current_latitude,
        longitude=driver.current_longitude,
        last_update=driver.last_location_update
    )


@router.put("/{driver_id}/location", response_model=DriverLocationResponse)
def update_driver_location(
    driver_id: str,
    location_update: DriverLocationUpdate,
    db: Session = Depends(get_db)
):
    """Update driver location"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    driver.current_latitude = location_update.latitude
    driver.current_longitude = location_update.longitude
    driver.last_location_update = datetime.utcnow()
    db.commit()
    db.refresh(driver)

    return DriverLocationResponse(
        driver_id=driver.id,
        latitude=driver.current_latitude,
        longitude=driver.current_longitude,
        last_update=driver.last_location_update
    )


@router.get("/{driver_id}/trips")
def get_driver_trips(
    driver_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get driver trips"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    trips = db.query(Trip).filter(Trip.driver_id == driver_id).offset(skip).limit(limit).all()
    return trips
