from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import func, and_
from ..core.database import get_db
from ..schemas.location import LocationCreate, LocationResponse, NearbyLocationQuery
from ..models.location import Location
from ..models.bus import Bus
from datetime import datetime

router = APIRouter()


@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(location_data: LocationCreate, db: Session = Depends(get_db)):
    """Create a new location entry"""
    # Check if bus exists
    bus = db.query(Bus).filter(Bus.id == location_data.bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    new_location = Location(
        bus_id=location_data.bus_id,
        latitude=location_data.latitude,
        longitude=location_data.longitude,
        timestamp=location_data.timestamp,
        speed=location_data.speed,
        heading=location_data.heading,
        accuracy=location_data.accuracy
    )

    db.add(new_location)
    db.commit()
    db.refresh(new_location)
    return new_location


@router.get("/bus/{bus_id}", response_model=List[LocationResponse])
def get_bus_locations(
    bus_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all locations for a specific bus"""
    # Check if bus exists
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    locations = db.query(Location).filter(
        Location.bus_id == bus_id
    ).order_by(Location.timestamp.desc()).offset(skip).limit(limit).all()

    return locations


@router.get("/bus/{bus_id}/latest", response_model=LocationResponse)
def get_latest_bus_location(bus_id: str, db: Session = Depends(get_db)):
    """Get the latest location for a specific bus"""
    # Check if bus exists
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    location = db.query(Location).filter(
        Location.bus_id == bus_id
    ).order_by(Location.timestamp.desc()).first()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No location data found for this bus"
        )

    return location


@router.get("/bus/{bus_id}/history", response_model=List[LocationResponse])
def get_bus_location_history(
    bus_id: str,
    start_date: datetime = None,
    end_date: datetime = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get location history for a specific bus within a date range"""
    # Check if bus exists
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )

    query = db.query(Location).filter(Location.bus_id == bus_id)

    if start_date:
        query = query.filter(Location.timestamp >= start_date)
    if end_date:
        query = query.filter(Location.timestamp <= end_date)

    locations = query.order_by(Location.timestamp.desc()).offset(skip).limit(limit).all()

    return locations


@router.post("/nearby", response_model=List[LocationResponse])
def get_nearby_locations(query_data: NearbyLocationQuery, db: Session = Depends(get_db)):
    """Get nearby locations based on latitude, longitude, and radius"""
    # Simple implementation using bounding box
    # For production, consider using PostGIS for accurate geospatial queries

    # Calculate bounding box (approximate)
    lat_delta = query_data.radius_km / 111.0  # 1 degree latitude ≈ 111 km
    lng_delta = query_data.radius_km / (111.0 * abs(float(query_data.latitude)))  # Adjust for longitude

    min_lat = float(query_data.latitude) - lat_delta
    max_lat = float(query_data.latitude) + lat_delta
    min_lng = float(query_data.longitude) - lng_delta
    max_lng = float(query_data.longitude) + lng_delta

    # Query locations within bounding box
    locations = db.query(Location).filter(
        and_(
            Location.latitude >= min_lat,
            Location.latitude <= max_lat,
            Location.longitude >= min_lng,
            Location.longitude <= max_lng
        )
    ).order_by(Location.timestamp.desc()).limit(query_data.limit).all()

    return locations
