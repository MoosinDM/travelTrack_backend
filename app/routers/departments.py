from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import func
from ..core.database import get_db
from ..schemas.department import (
    DepartmentCreate, DepartmentUpdate, DepartmentResponse,
    DepartmentWithStats, DepartmentStats
)
from ..schemas.bus import BusResponse
from ..schemas.driver import DriverResponse
from ..models.department import Department
from ..models.bus import Bus
from ..models.driver import Driver
from ..models.route import Route
from ..models.trip import Trip
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[DepartmentResponse])
def get_departments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all departments"""
    departments = db.query(Department).offset(skip).limit(limit).all()
    return departments


@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department(department_id: str, db: Session = Depends(get_db)):
    """Get department by ID"""
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    return department


@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
def create_department(department_data: DepartmentCreate, db: Session = Depends(get_db)):
    """Create a new department"""
    # Check if department code already exists
    existing_department = db.query(Department).filter(
        Department.department_code == department_data.department_code
    ).first()
    if existing_department:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department code already exists"
        )

    new_department = Department(
        department_name=department_data.department_name,
        department_code=department_data.department_code,
        admin_id=department_data.admin_id,
        address=department_data.address,
        contact_email=department_data.contact_email,
        contact_phone=department_data.contact_phone
    )

    db.add(new_department)
    db.commit()
    db.refresh(new_department)
    return new_department


@router.put("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: str,
    department_update: DepartmentUpdate,
    db: Session = Depends(get_db)
):
    """Update department by ID"""
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Update department fields
    update_data = department_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(department, field, value)

    db.commit()
    db.refresh(department)
    return department


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(department_id: str, db: Session = Depends(get_db)):
    """Delete department by ID"""
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    db.delete(department)
    db.commit()
    return None


@router.get("/{department_id}/buses", response_model=List[BusResponse])
def get_department_buses(department_id: str, db: Session = Depends(get_db)):
    """Get all buses for a specific department"""
    # Verify department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    buses = db.query(Bus).filter(Bus.department_id == department_id).all()
    return buses


@router.get("/{department_id}/drivers", response_model=List[DriverResponse])
def get_department_drivers(department_id: str, db: Session = Depends(get_db)):
    """Get all drivers for a specific department"""
    # Verify department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Get drivers assigned to buses in this department
    buses = db.query(Bus).filter(Bus.department_id == department_id).all()
    driver_ids = [bus.driver_id for bus in buses if bus.driver_id]

    drivers = db.query(Driver).filter(Driver.id.in_(driver_ids)).all()
    return drivers


@router.get("/{department_id}/stats", response_model=DepartmentStats)
def get_department_stats(department_id: str, db: Session = Depends(get_db)):
    """Get statistics for a specific department"""
    # Verify department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Count total buses
    total_buses = db.query(func.count(Bus.id)).filter(
        Bus.department_id == department_id
    ).scalar()

    # Count active buses
    active_buses = db.query(func.count(Bus.id)).filter(
        and_(Bus.department_id == department_id, Bus.current_status == "live")
    ).scalar()

    # Count total drivers (assigned to buses in this department)
    buses = db.query(Bus).filter(Bus.department_id == department_id).all()
    driver_ids = [bus.driver_id for bus in buses if bus.driver_id]
    total_drivers = len(set(driver_ids))

    # Count total routes
    total_routes = db.query(func.count(Route.id)).filter(
        Route.department_id == department_id
    ).scalar()

    # Count total trips
    total_trips = db.query(func.count(Trip.id)).join(Bus).filter(
        Bus.department_id == department_id
    ).scalar()

    # Count completed trips
    completed_trips = db.query(func.count(Trip.id)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.status == "completed"
        )
    ).scalar()

    # Count cancelled trips
    cancelled_trips = db.query(func.count(Trip.id)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.status == "cancelled"
        )
    ).scalar()

    # Calculate average trip duration
    avg_duration = db.query(func.avg(Trip.total_duration)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.total_duration.isnot(None)
        )
    ).scalar()

    # Calculate bus utilization rate (completed trips / total buses)
    bus_utilization = (completed_trips / total_buses) if total_buses > 0 else 0

    return DepartmentStats(
        department_id=department_id,
        total_buses=total_buses,
        total_drivers=total_drivers,
        active_buses=active_buses,
        total_routes=total_routes,
        total_trips=total_trips,
        completed_trips=completed_trips,
        cancelled_trips=cancelled_trips,
        average_trip_duration=float(avg_duration) if avg_duration else None,
        bus_utilization_rate=bus_utilization
    )
