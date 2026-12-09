from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import and_, func
from ..core.database import get_db
from ..schemas.trip import (
    TripCreate, TripUpdate, TripResponse,
    TripStatusUpdate, TripStats, DailyTripStatus
)
from ..models.trip import Trip
from ..models.bus import Bus
from ..models.driver import Driver
from ..models.route import Route
from datetime import datetime, date, timedelta

router = APIRouter()


@router.get("/", response_model=List[TripResponse])
def get_trips(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    start_date: date = None,
    end_date: date = None,
    db: Session = Depends(get_db)
):
    """Get all trips with optional filtering"""
    query = db.query(Trip)

    if status:
        query = query.filter(Trip.status == status)
    if start_date:
        query = query.filter(Trip.date >= start_date)
    if end_date:
        query = query.filter(Trip.date <= end_date)

    trips = query.order_by(Trip.date.desc()).offset(skip).limit(limit).all()
    return trips


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: str, db: Session = Depends(get_db)):
    """Get trip by ID"""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )
    return trip


@router.post("/", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def create_trip(trip_data: TripCreate, db: Session = Depends(get_db)):
    """Create a new trip"""
    # Verify bus exists
    bus = db.query(Bus).filter(Bus.id == trip_data.bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    # Verify driver exists
    driver = db.query(Driver).filter(Driver.id == trip_data.driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    # Verify route exists
    route = db.query(Route).filter(Route.id == trip_data.route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    new_trip = Trip(
        bus_id=trip_data.bus_id,
        driver_id=trip_data.driver_id,
        route_id=trip_data.route_id,
        date=trip_data.date,
        passenger_count=trip_data.passenger_count,
        start_time=trip_data.start_time,
        status="scheduled"
    )

    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)
    return new_trip


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(trip_id: str, trip_update: TripUpdate, db: Session = Depends(get_db)):
    """Update trip by ID"""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    # Update trip fields
    update_data = trip_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(trip, field, value)

    db.commit()
    db.refresh(trip)
    return trip


@router.get("/bus/{bus_id}", response_model=List[TripResponse])
def get_trips_by_bus(
    bus_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all trips for a specific bus"""
    # Verify bus exists
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    trips = db.query(Trip).filter(
        Trip.bus_id == bus_id
    ).order_by(Trip.date.desc()).offset(skip).limit(limit).all()

    return trips


@router.get("/driver/{driver_id}", response_model=List[TripResponse])
def get_trips_by_driver(
    driver_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all trips for a specific driver"""
    # Verify driver exists
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    trips = db.query(Trip).filter(
        Trip.driver_id == driver_id
    ).order_by(Trip.date.desc()).offset(skip).limit(limit).all()

    return trips


@router.get("/date/{trip_date}", response_model=List[TripResponse])
def get_trips_by_date(trip_date: date, db: Session = Depends(get_db)):
    """Get all trips for a specific date"""
    trips = db.query(Trip).filter(Trip.date == trip_date).all()
    return trips


@router.get("/yesterday/running", response_model=List[TripResponse])
def get_yesterday_running_trips(db: Session = Depends(get_db)):
    """Get trips that were running yesterday"""
    yesterday = date.today() - timedelta(days=1)
    trips = db.query(Trip).filter(
        and_(
            Trip.date == yesterday,
            Trip.status.in_(["in-progress", "completed"])
        )
    ).all()
    return trips


@router.get("/yesterday/not-running", response_model=List[TripResponse])
def get_yesterday_not_running_trips(db: Session = Depends(get_db)):
    """Get trips that were not running yesterday"""
    yesterday = date.today() - timedelta(days=1)
    trips = db.query(Trip).filter(
        and_(
            Trip.date == yesterday,
            Trip.status.in_(["scheduled", "cancelled"])
        )
    ).all()
    return trips


@router.put("/{trip_id}/status", response_model=TripResponse)
def update_trip_status(
    trip_id: str,
    status_update: TripStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update trip status"""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trip not found"
        )

    trip.status = status_update.status

    # Update timestamps based on status
    now = datetime.utcnow()
    if status_update.status == "in-progress" and not trip.start_time:
        trip.start_time = now
    elif status_update.status == "completed" and not trip.end_time:
        trip.end_time = now

    db.commit()
    db.refresh(trip)
    return trip
