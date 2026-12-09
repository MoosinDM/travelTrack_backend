from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from uuid import UUID
from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..schemas.driver_location import (
    DriverLocationCreate,
    DriverLocationResponse,
    LocationHistoryResponse,
    CurrentLocationResponse,
    StartTrackingRequest,
    StopTrackingRequest,
    BatchLocationUpdate,
    TrackingSessionResponse
)
from ..models.driver_location import DriverLocation, DriverTrackingSession, DriverStatus
from ..models.user import User
from ..models.driver import Driver

router = APIRouter()


def validate_user_id(token_user_id: str, request_user_id: str = None) -> None:
    """Validate that the user ID from token matches the request body
    
    If request_user_id is None, skip validation (use token_user_id)
    """
    print(f"Validating user ID: token_user_id={token_user_id}, request_user_id={request_user_id}")
    if request_user_id and token_user_id != request_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID in request does not match authenticated user"
        )


@router.post("/location", response_model=DriverLocationResponse, status_code=status.HTTP_201_CREATED)
def create_driver_location(
    location_data: DriverLocationCreate,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Store driver's current location with all tracking data
    Validates userId from token and ensures it matches the request body
    """
    # Validate user ID
    validate_user_id(token_user_id, str(location_data.userId))

    # Ensure userId is a UUID object
    if not isinstance(location_data.userId, UUID):
        user_id = UUID(str(location_data.userId))
    else:
        user_id = location_data.userId

    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check and populate driver_id and department_id if they are null
    driver_id = location_data.driverId
    department_id = location_data.departmentId

    if not driver_id or not department_id:
        # Query Driver table to get driver_id and department_id based on user_id
        driver = db.query(Driver).filter(Driver.user_id == user_id).first()
        print(f"Queried driver: {driver}")
        if driver:
            if not driver_id:
                driver_id = driver.id
                # print(f"Populated driver_id: {driver_id}")
            if not department_id:
                # print(f"Driver's department_id before population: {driver.department_id}")
                department_id = driver.department_id
                # print(f"Populated department_id: {department_id}")

    # Create new location entry
    new_location = DriverLocation(
        user_id=user_id,
        driver_id=driver_id,
        department_id=department_id,
        latitude=location_data.latitude,
        longitude=location_data.longitude,
        altitude=location_data.altitude,
        speed=location_data.speed,
        heading=location_data.heading,
        accuracy=location_data.accuracy,
        timestamp=location_data.timestamp
    )
    print(f"request body: {location_data}")
    db.add(new_location)
    db.commit()
    db.refresh(new_location)

    # Update driver status if exists
    driver_status = db.query(DriverStatus).filter(
        DriverStatus.user_id == user_id
    ).first()

    if driver_status:
        driver_status.last_location_id = new_location.id
        driver_status.last_update = datetime.utcnow()
        db.commit()

    return DriverLocationResponse(
        locationId=new_location.id,
        userId=new_location.user_id,
        driverId=new_location.driver_id,
        trackingSessionId=new_location.tracking_session_id,
        latitude=new_location.latitude,
        longitude=new_location.longitude,
        altitude=new_location.altitude,
        speed=new_location.speed,
        heading=new_location.heading,
        accuracy=new_location.accuracy,
        timestamp=new_location.timestamp,
        createdAt=new_location.created_at
    )


@router.get("/location/history", response_model=LocationHistoryResponse)
def get_driver_location_history(
    user_id: str = Query(..., description="User identifier"),
    start_date: datetime = Query(..., description="Start date in ISO 8601 format"),
    end_date: datetime = Query(..., description="End date in ISO 8601 format"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Retrieve driver's location history for a specific time period
    All queries are filtered by userId to ensure data segregation
    """
    # Validate user ID
    validate_user_id(token_user_id, user_id)

    # Query locations with user_id filter
    query = db.query(DriverLocation).filter(
        DriverLocation.user_id == user_id,
        DriverLocation.timestamp >= start_date,
        DriverLocation.timestamp <= end_date
    )

    # Get total count for pagination
    total = query.count()

    # Get paginated results
    locations = query.order_by(
        DriverLocation.timestamp.desc()
    ).offset(offset).limit(limit).all()

    # Build response
    location_responses = [
        {
            "locationId": str(loc.id),
            "userId": str(loc.user_id),
            "driverId": str(loc.driver_id) if loc.driver_id else None,
            "trackingSessionId": str(loc.tracking_session_id) if loc.tracking_session_id else None,
            "latitude": float(loc.latitude),
            "longitude": float(loc.longitude),
            "altitude": float(loc.altitude) if loc.altitude else None,
            "speed": float(loc.speed) if loc.speed else None,
            "heading": float(loc.heading) if loc.heading else None,
            "accuracy": float(loc.accuracy) if loc.accuracy else None,
            "timestamp": loc.timestamp.isoformat(),
            "createdAt": loc.created_at.isoformat()
        }
        for loc in locations
    ]

    has_more = offset + limit < total

    return LocationHistoryResponse(
        success=True,
        data={
            "userId": user_id,
            "locations": location_responses,
            "pagination": {
                "total": total,
                "limit": limit,
                "offset": offset,
                "hasMore": has_more
            }
        }
    )


@router.get("/location/current", response_model=CurrentLocationResponse)
def get_driver_current_location(
    user_id: str = Query(..., description="User identifier"),
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Get the most recent location of a driver
    Query is filtered by userId to ensure data segregation
    """
    # Validate user ID
    validate_user_id(token_user_id, user_id)

    # Get the most recent location
    location = db.query(DriverLocation).filter(
        DriverLocation.user_id == user_id
    ).order_by(DriverLocation.timestamp.desc()).first()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No location data found for this user"
        )

    return CurrentLocationResponse(
        success=True,
        data={
            "userId": str(location.user_id),
            "driverId": str(location.driver_id) if location.driver_id else None,
            "latitude": float(location.latitude),
            "longitude": float(location.longitude),
            "altitude": float(location.altitude) if location.altitude else None,
            "speed": float(location.speed) if location.speed else None,
            "heading": float(location.heading) if location.heading else None,
            "accuracy": float(location.accuracy) if location.accuracy else None,
            "timestamp": location.timestamp.isoformat(),
            "updatedAt": location.created_at.isoformat()
        }
    )


@router.post("/start-tracking", response_model=TrackingSessionResponse)
def start_tracking(
    tracking_data: StartTrackingRequest,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Mark driver as active and start tracking
    Creates a new tracking session and updates driver status
    """
    # Validate user ID
    validate_user_id(token_user_id, str(tracking_data.userId))

    # Check if user exists and is a driver
    user = db.query(User).filter(User.id == tracking_data.userId).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Create new tracking session
    new_session = DriverTrackingSession(
        user_id=tracking_data.userId,
        driver_id=tracking_data.userId,  # Assuming userId is also driver_id for now
        vehicle_id=tracking_data.vehicleId,
        route_id=tracking_data.routeId,
        start_time=datetime.utcnow(),
        status='active',
        notes=tracking_data.notes
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    # Update or create driver status
    driver_status = db.query(DriverStatus).filter(
        DriverStatus.user_id == tracking_data.userId
    ).first()

    if driver_status:
        driver_status.is_live = True
        driver_status.current_session_id = new_session.id
        driver_status.last_update = datetime.utcnow()
    else:
        driver_status = DriverStatus(
            user_id=tracking_data.userId,
            driver_id=tracking_data.userId,
            is_live=True,
            current_session_id=new_session.id,
            last_update=datetime.utcnow()
        )
        db.add(driver_status)

    db.commit()

    return TrackingSessionResponse(
        success=True,
        data={"userId": str(tracking_data.userId)}
    )


@router.post("/stop-tracking", response_model=TrackingSessionResponse)
def stop_tracking(
    tracking_data: StopTrackingRequest,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Stop tracking for a driver
    Updates the tracking session status and driver status
    """
    # Validate user ID
    validate_user_id(token_user_id, str(tracking_data.userId))

    # Get current active session
    driver_status = db.query(DriverStatus).filter(
        DriverStatus.user_id == tracking_data.userId
    ).first()

    if not driver_status or not driver_status.current_session_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active tracking session found"
        )

    # Update tracking session
    session = db.query(DriverTrackingSession).filter(
        DriverTrackingSession.id == driver_status.current_session_id
    ).first()

    if session:
        session.end_time = datetime.utcnow()
        session.status = 'completed'
        session.end_reason = tracking_data.end_reason

        # Calculate total duration
        if session.start_time:
            duration = (session.end_time - session.start_time).total_seconds()
            session.total_duration = int(duration)

        db.commit()

    # Update driver status
    driver_status.is_live = False
    driver_status.current_session_id = None
    driver_status.last_update = datetime.utcnow()
    db.commit()

    return TrackingSessionResponse(
        success=True,
        data={"userId": str(tracking_data.userId)}
    )


@router.post("/location/batch", response_model=dict)
def batch_update_locations(
    batch_data: BatchLocationUpdate,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Accept multiple location updates in a single request (for queue syncing)
    All locations are validated to ensure user ID matches the authenticated user
    """
    # Validate user ID
    validate_user_id(token_user_id, str(batch_data.userId))

    # Check if user exists
    user = db.query(User).filter(User.id == batch_data.userId).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Create location entries
    locations = []
    for loc_data in batch_data.locations:
        # Validate each location's user ID
        if str(loc_data.userId) != str(batch_data.userId):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All locations must have the same user ID as the batch request"
            )

        new_location = DriverLocation(
            user_id=loc_data.userId,
            driver_id=loc_data.driverId,
            department_id=loc_data.departmentId,
            latitude=loc_data.latitude,
            longitude=loc_data.longitude,
            altitude=loc_data.altitude,
            speed=loc_data.speed,
            heading=loc_data.heading,
            accuracy=loc_data.accuracy,
            timestamp=loc_data.timestamp
        )

        db.add(new_location)
        locations.append(new_location)

    db.commit()

    # Update driver status with the most recent location
    if locations:
        driver_status = db.query(DriverStatus).filter(
            DriverStatus.user_id == batch_data.userId
        ).first()

        if driver_status:
            # Sort locations by timestamp to get the most recent
            locations.sort(key=lambda x: x.timestamp, reverse=True)
            driver_status.last_location_id = locations[0].id
            driver_status.last_update = datetime.utcnow()
            db.commit()

    return {
        "success": True,
        "data": {
            "userId": str(batch_data.userId),
            "processed": len(locations)
        }
    }
