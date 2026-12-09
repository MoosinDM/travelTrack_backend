from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..schemas.bus import (
    BusCreate, BusUpdate, BusResponse,
    BusStatusUpdate, BusDriverAssign
)
from ..models.bus import Bus
from ..models.driver import Driver
from datetime import datetime, date

router = APIRouter()


@router.get("/", response_model=List[BusResponse])
def get_buses(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    department_id: str = None,
    db: Session = Depends(get_db)
):
    """Get all buses with optional filtering"""
    query = db.query(Bus)

    if status:
        query = query.filter(Bus.current_status == status)
    if department_id:
        query = query.filter(Bus.department_id == department_id)

    buses = query.offset(skip).limit(limit).all()
    return buses


@router.get("/{bus_id}", response_model=BusResponse)
def get_bus(bus_id: str, db: Session = Depends(get_db)):
    """Get bus by ID"""
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )
    return bus


@router.post("/", response_model=BusResponse, status_code=status.HTTP_201_CREATED)
def create_bus(bus_data: BusCreate, db: Session = Depends(get_db)):
    """Create a new bus"""
    # Check if bus number already exists
    existing_bus = db.query(Bus).filter(Bus.bus_number == bus_data.bus_number).first()
    if existing_bus:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bus number already exists"
        )

    new_bus = Bus(
        bus_number=bus_data.bus_number,
        capacity=bus_data.capacity,
        current_status=bus_data.current_status,
        route_id=bus_data.route_id,
        department_id=bus_data.department_id
    )

    db.add(new_bus)
    db.commit()
    db.refresh(new_bus)
    return new_bus


@router.put("/{bus_id}", response_model=BusResponse)
def update_bus(bus_id: str, bus_update: BusUpdate, db: Session = Depends(get_db)):
    """Update bus by ID"""
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    # Update bus fields
    update_data = bus_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(bus, field, value)

    db.commit()
    db.refresh(bus)
    return bus


@router.delete("/{bus_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bus(bus_id: str, db: Session = Depends(get_db)):
    """Delete bus by ID"""
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    db.delete(bus)
    db.commit()
    return None


@router.get("/department/{department_id}", response_model=List[BusResponse])
def get_buses_by_department(department_id: str, db: Session = Depends(get_db)):
    """Get all buses for a specific department"""
    buses = db.query(Bus).filter(Bus.department_id == department_id).all()
    return buses


@router.get("/status/live", response_model=List[BusResponse])
def get_live_buses(db: Session = Depends(get_db)):
    """Get all live buses"""
    buses = db.query(Bus).filter(Bus.current_status == "live").all()
    return buses


@router.get("/status/offline", response_model=List[BusResponse])
def get_offline_buses(db: Session = Depends(get_db)):
    """Get all offline buses"""
    buses = db.query(Bus).filter(Bus.current_status == "offline").all()
    return buses


@router.put("/{bus_id}/status", response_model=BusResponse)
def update_bus_status(
    bus_id: str,
    status_update: BusStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update bus status"""
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    bus.current_status = status_update.status
    db.commit()
    db.refresh(bus)
    return bus


@router.put("/{bus_id}/assign-driver", response_model=BusResponse)
def assign_driver_to_bus(
    bus_id: str,
    assign_data: BusDriverAssign,
    db: Session = Depends(get_db)
):
    """Assign driver to bus"""
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    driver = db.query(Driver).filter(Driver.id == assign_data.driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    # Unassign driver from previous bus if any
    if driver.assigned_bus_id:
        previous_bus = db.query(Bus).filter(Bus.id == driver.assigned_bus_id).first()
        if previous_bus:
            previous_bus.driver_id = None

    # Assign driver to this bus
    bus.driver_id = assign_data.driver_id
    driver.assigned_bus_id = bus_id

    db.commit()
    db.refresh(bus)
    return bus
