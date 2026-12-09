"""
Router for Driver Status V2 - Using only DriverStatus table
This is an independent implementation for managing driver live/offline status
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..schemas.driver_status_v2 import (
    GoLiveRequest,
    GoLiveResponse,
    GoOfflineRequest,
    GoOfflineResponse,
    DriverLocationInfo,
    DriverStatusInfo,
    DepartmentDriverStatus,
    DepartmentStatusBreakdown,
    DepartmentStatusResponse
)
from ..models.driver_location import DriverStatus, DriverLocation, DriverTrackingSession
from ..models.driver import Driver
from ..models.department import Department
from ..models.user import User

router = APIRouter()


@router.post("/go-live", response_model=GoLiveResponse)
def go_live(
    request: GoLiveRequest,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Mark a driver as live and start tracking session.

    This endpoint should be called when the driver clicks the "Go Live" button.
    It creates or updates the DriverStatus record with is_live=True.

    Args:
        request: GoLiveRequest containing driver_id, vehicle_id, route_id, and notes
        db: Database session
        token_user_id: User ID from authentication token

    Returns:
        GoLiveResponse with success status and session information
    """
    try:
        print(f"Received go-live request: {request}")
        # Validate driver exists
        driver = db.query(Driver).filter(Driver.id == request.driver_id).first()

        if not driver:
            driver = db.query(Driver).filter(Driver.user_id == request.driver_id).first()
            
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Driver not found"
            )

        # Validate user exists
        user = db.query(User).filter(User.id == driver.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Create tracking session
        new_session = DriverTrackingSession(
            user_id=driver.user_id,
            driver_id=driver.id,
            vehicle_id=request.vehicle_id,
            route_id=request.route_id,
            start_time=datetime.utcnow(),
            status='active',
            notes=request.notes
        )

        db.add(new_session)
        db.commit()
        db.refresh(new_session)

        # Create or update driver status
        driver_status = db.query(DriverStatus).filter(
            DriverStatus.user_id == driver.user_id
        ).first()

        if driver_status:
            # Update existing status
            driver_status.is_live = True
            driver_status.current_session_id = new_session.id
            driver_status.last_update = datetime.utcnow()
        else:
            # Create new status record
            driver_status = DriverStatus(
                user_id=driver.user_id,
                driver_id=driver.id,
                is_live=True,
                current_session_id=new_session.id,
                last_update=datetime.utcnow()
            )
            db.add(driver_status)

        db.commit()

        return GoLiveResponse(
            success=True,
            message="Driver is now live",
            data={
                "driver_id": str(driver.id),
                "session_id": str(new_session.id),
                "started_at": new_session.start_time.isoformat()
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark driver as live: {str(e)}"
        )


@router.post("/go-offline", response_model=GoOfflineResponse)
def go_offline(
    request: GoOfflineRequest,
    db: Session = Depends(get_db),
    token_user_id: str = Depends(get_current_user_id)
):
    """
    Mark a driver as offline and end tracking session.

    This endpoint should be called when the driver clicks the "Go Offline" button.
    It updates the DriverStatus record with is_live=False and ends the current session.

    Args:
        request: GoOfflineRequest containing driver_id and end_reason
        db: Database session
        token_user_id: User ID from authentication token

    Returns:
        GoOfflineResponse with success status and session information
    """
    try:
        # Mn
        # print(f"Received go-offline request: {request}")
        # request.driver_id is already the driver's UUID, no need to query by user_id
        # driverdetails = db.query(Driver).filter(Driver.user_id == request.driver_id).first()
        # print(f"Queried driver: {driverdetails.id if driverdetails else 'None'}")

        # if driverdetails and driverdetails.id:
        #     request.driver_id = driverdetails.id

        # print(f"Updated request with driver ID: {request.driver_id}")
        
        # Validate driver exists - try by driver_id first, then by user_id
        driver = db.query(Driver).filter(Driver.id == request.driver_id).first()
        
        # If not found by driver_id, try by user_id
        if not driver:
            driver = db.query(Driver).filter(Driver.user_id == request.driver_id).first()
            
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Driver not found"
            )

        # Get driver status
        driver_status = db.query(DriverStatus).filter(
            DriverStatus.user_id == driver.user_id
        ).first()
        
        if not driver_status:
            print(f"No existing driver status found for user_id: {driver.user_id}. Creating new offline status.")
            # Create new status record with offline status
            driver_status = DriverStatus(
                user_id=driver.user_id,
                driver_id=driver.id,
                is_live=False,
                current_session_id=None,
                last_update=datetime.utcnow()
            )
            db.add(driver_status)
            db.commit()

            return GoOfflineResponse(
                success=True,
                message="Driver is now offline",
                data={
                    "driver_id": str(driver.id),
                    "ended_at": datetime.utcnow().isoformat()
                }
            )

        if not driver_status.is_live:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Driver is already offline"
            )

        # End current tracking session if exists
        if driver_status.current_session_id:
            session = db.query(DriverTrackingSession).filter(
                DriverTrackingSession.id == driver_status.current_session_id
            ).first()

            if session:
                session.end_time = datetime.utcnow()
                session.status = 'completed'
                session.end_reason = request.end_reason

        # Update driver status
        driver_status.is_live = False
        driver_status.current_session_id = None
        driver_status.last_update = datetime.utcnow()

        db.commit()

        return GoOfflineResponse(
            success=True,
            message="Driver is now offline",
            data={
                "driver_id": str(driver.id),
                "ended_at": datetime.utcnow().isoformat()
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark driver as offline: {str(e)}"
        )


@router.get("/driver/{driver_id}/status", response_model=DriverStatusInfo)
def get_driver_status(
    driver_id: str,
    db: Session = Depends(get_db)
):
    """
    Get the current status of a driver.

    Args:
        driver_id: Driver's UUID
        db: Database session

    Returns:
        DriverStatusInfo with current status and location information
    """
    try:
        # Validate driver exists
        driver = db.query(Driver).filter(Driver.id == driver_id).first()
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Driver not found"
            )

        # Get driver status
        driver_status = db.query(DriverStatus).filter(
            DriverStatus.user_id == driver.user_id
        ).first()

        if not driver_status:
            # Driver has no status record, consider as offline
            return DriverStatusInfo(
                driver_id=driver.id,
                user_id=driver.user_id,
                is_live=False,
                last_update=None,
                current_location=None
            )

        # Get current location if available
        current_location = None
        if driver_status.last_location_id:
            location = db.query(DriverLocation).filter(
                DriverLocation.id == driver_status.last_location_id
            ).first()

            if location:
                current_location = DriverLocationInfo(
                    latitude=float(location.latitude),
                    longitude=float(location.longitude),
                    timestamp=location.timestamp,
                    speed=float(location.speed) if location.speed else None,
                    heading=float(location.heading) if location.heading else None
                )

        return DriverStatusInfo(
            driver_id=driver.id,
            user_id=driver.user_id,
            is_live=driver_status.is_live,
            last_update=driver_status.last_update,
            current_location=current_location
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get driver status: {str(e)}"
        )


@router.get("/department/{department_id}/status", response_model=DepartmentStatusResponse)
def get_department_status(
    department_id: str,
    db: Session = Depends(get_db)
):
    """
    Get the status of all drivers in a department.

    This endpoint provides:
    - Total number of drivers in department
    - Number of live drivers
    - Number of offline drivers
    - Percentage of live/offline drivers
    - Details for each driver with their status and location

    Args:
        department_id: Department's UUID
        db: Database session

    Returns:
        DepartmentStatusResponse with department driver statistics and details
    """
    try:
        # Validate department exists
        department = db.query(Department).filter(Department.id == department_id).first()
        if not department:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found"
            )

        # Get all drivers in the department
        drivers = db.query(Driver).filter(Driver.department_id == department_id).all()

        live_drivers = []
        offline_drivers = []

        for driver in drivers:
            # Get user information
            user = db.query(User).filter(User.id == driver.user_id).first()
            if not user:
                continue

            # Get driver status
            driver_status = db.query(DriverStatus).filter(
                DriverStatus.user_id == driver.user_id
            ).first()

            # Determine if driver is live
            is_live = False
            last_update = None
            current_location = None

            if driver_status:
                is_live = driver_status.is_live
                last_update = driver_status.last_update

                # Get current location if available
                if driver_status.last_location_id:
                    location = db.query(DriverLocation).filter(
                        DriverLocation.id == driver_status.last_location_id
                    ).first()

                    if location:
                        current_location = DriverLocationInfo(
                            latitude=float(location.latitude),
                            longitude=float(location.longitude),
                            timestamp=location.timestamp,
                            speed=float(location.speed) if location.speed else None,
                            heading=float(location.heading) if location.heading else None
                        )

            # Create driver status info
            driver_info = DepartmentDriverStatus(
                driver_id=driver.id,
                driver_name=user.name,
                email=user.email,
                phone=user.phone,
                is_live=is_live,
                last_update=last_update,
                current_location=current_location
            )

            # Add to appropriate list
            if is_live:
                live_drivers.append(driver_info)
            else:
                offline_drivers.append(driver_info)

        # Calculate statistics
        total_drivers = len(live_drivers) + len(offline_drivers)
        live_count = len(live_drivers)
        offline_count = len(offline_drivers)
        live_percentage = (live_count / total_drivers * 100) if total_drivers > 0 else 0.0
        offline_percentage = (offline_count / total_drivers * 100) if total_drivers > 0 else 0.0

        # Create breakdown
        breakdown = DepartmentStatusBreakdown(
            total_drivers=total_drivers,
            live_count=live_count,
            offline_count=offline_count,
            live_percentage=live_percentage,
            offline_percentage=offline_percentage
        )

        return DepartmentStatusResponse(
            department_id=department.id,
            department_name=department.department_name,
            breakdown=breakdown,
            live_drivers=live_drivers,
            offline_drivers=offline_drivers,
            checked_at=datetime.utcnow()
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get department status: {str(e)}"
        )
