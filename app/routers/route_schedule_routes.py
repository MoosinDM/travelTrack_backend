from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from uuid import UUID
import logging
import json

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..models.route_schedule import RouteSchedule
from ..models.route import Route
from ..models.driver import Driver
from ..models.city import City
from ..schemas.route_schedule import (
    RouteScheduleCreate,
    RouteScheduleUpdate,
    RouteScheduleResponse,
    RouteScheduleDetail,
    RouteScheduleListResponse,
    RouteScheduleRequest,
    SimilarScheduleRequest,
    SimilarScheduleResponse,
    SimilarScheduleListResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()


def validate_date_format(date_str: str) -> bool:
    """Validate date format is YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


@router.post("/", response_model=dict)
def create_route_schedule(
    schedule_data: RouteScheduleCreate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a new route schedule

    Args:
        schedule_data: Route schedule details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Created schedule details

    Raises:
        HTTPException: If validation fails or route/city not found
    """
    # Validate date format
    if not validate_date_format(schedule_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate city_type
    if schedule_data.city_type not in ["from_city", "to_city", "via_city"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_CITY_TYPE",
                    "message": "city_type must be one of: from_city, to_city, via_city"
                }
            }
        )

    # Check if route exists
    route = db.query(Route).filter(Route.id == schedule_data.route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found"
                }
            }
        )

    # Check if city exists
    city = db.query(City).filter(City.id == schedule_data.city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "CITY_NOT_FOUND",
                    "message": "City not found"
                }
            }
        )

    # If driver_id is provided, check if driver exists
    if schedule_data.driver_id:
        driver = db.query(Driver).filter(Driver.id == schedule_data.driver_id).first()
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "DRIVER_NOT_FOUND",
                        "message": "Driver not found"
                    }
                }
            )

    # Check if schedule already exists for this route, date, city, and city_type
    existing_schedule = db.query(RouteSchedule).filter(
        RouteSchedule.route_id == schedule_data.route_id,
        RouteSchedule.date == schedule_data.date,
        RouteSchedule.city_id == schedule_data.city_id,
        RouteSchedule.city_type == schedule_data.city_type
    ).first()

    if existing_schedule:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_EXISTS",
                    "message": "Schedule already exists for this route, date, and city"
                }
            }
        )

    # Create new route schedule
    new_schedule = RouteSchedule(
        route_id=schedule_data.route_id,
        driver_id=schedule_data.driver_id,
        user_id=schedule_data.user_id,
        date=schedule_data.date,
        departure_times=json.dumps(schedule_data.departure_times),
        city_id=schedule_data.city_id,
        city_type=schedule_data.city_type,
        created_by=UUID(current_user_id)
    )

    db.add(new_schedule)
    db.commit()
    db.refresh(new_schedule)

    return {
        "success": True,
        "data": {
            "schedule": {
                "id": str(new_schedule.id),
                "route_id": str(new_schedule.route_id),
                "driver_id": str(new_schedule.driver_id) if new_schedule.driver_id else None,
                "user_id": str(new_schedule.user_id) if new_schedule.user_id else None,
                "date": new_schedule.date,
                "departure_times": json.loads(new_schedule.departure_times),
                "city_id": str(new_schedule.city_id),
                "city_name": city.name,
                "city_type": new_schedule.city_type,
                "status": new_schedule.status,
                "created_at": new_schedule.created_at.isoformat(),
                "updated_at": new_schedule.updated_at.isoformat()
            }
        },
        "message": "Route schedule created successfully"
    }


@router.get("/{schedule_id}", response_model=dict)
def get_route_schedule(
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get a specific route schedule by ID

    Args:
        schedule_id: ID of the schedule
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Schedule details

    Raises:
        HTTPException: If schedule not found
    """
    try:
        schedule_uuid = UUID(schedule_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_SCHEDULE_ID",
                    "message": "Invalid schedule ID format"
                }
            }
        )

    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Route schedule not found"
                }
            }
        )

    # Get city information
    city = db.query(City).filter(City.id == schedule.city_id).first()

    return {
        "success": True,
        "data": {
            "schedule": {
                "id": str(schedule.id),
                "route_id": str(schedule.route_id),
                "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
                "user_id": str(schedule.user_id) if schedule.user_id else None,
                "date": schedule.date,
                "departure_times": json.loads(schedule.departure_times),
                "city_id": str(schedule.city_id),
                "city_name": city.name if city else None,
                "city_type": schedule.city_type,
                "status": schedule.status,
                "created_at": schedule.created_at.isoformat(),
                "updated_at": schedule.updated_at.isoformat()
            }
        }
    }


@router.get("/", response_model=dict)
def get_route_schedules(
    route_id: Optional[UUID] = Query(None, description="Filter by route ID"),
    driver_id: Optional[UUID] = Query(None, description="Filter by driver ID"),
    user_id: Optional[UUID] = Query(None, description="Filter by user ID"),
    date: Optional[str] = Query(None, description="Filter by date (YYYY-MM-DD)"),
    city_id: Optional[UUID] = Query(None, description="Filter by city ID"),
    city_type: Optional[str] = Query(None, description="Filter by city type (from_city, to_city, via_city)"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get route schedules with optional filters

    Args:
        route_id: Optional route ID filter
        driver_id: Optional driver ID filter
        user_id: Optional user ID filter
        date: Optional date filter
        city_id: Optional city ID filter
        city_type: Optional city type filter
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of schedules
    """
    # Build query
    query = db.query(RouteSchedule)

    # Apply filters
    if route_id:
        query = query.filter(RouteSchedule.route_id == route_id)
    if driver_id:
        query = query.filter(RouteSchedule.driver_id == driver_id)
    if user_id:
        query = query.filter(RouteSchedule.user_id == user_id)
    if date:
        if not validate_date_format(date):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_DATE_FORMAT",
                        "message": "Date must be in YYYY-MM-DD format"
                    }
                }
            )
        query = query.filter(RouteSchedule.date == date)
    if city_id:
        query = query.filter(RouteSchedule.city_id == city_id)
    if city_type:
        if city_type not in ["from_city", "to_city", "via_city"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_CITY_TYPE",
                        "message": "city_type must be one of: from_city, to_city, via_city"
                    }
                }
            )
        query = query.filter(RouteSchedule.city_type == city_type)

    # Get schedules
    schedules = query.all()

    # Format response
    formatted_schedules = []
    for schedule in schedules:
        city = db.query(City).filter(City.id == schedule.city_id).first()
        formatted_schedules.append({
            "id": str(schedule.id),
            "route_id": str(schedule.route_id),
            "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
            "user_id": str(schedule.user_id) if schedule.user_id else None,
            "date": schedule.date,
            "departure_times": json.loads(schedule.departure_times),
            "city_id": str(schedule.city_id),
            "city_name": city.name if city else None,
            "city_type": schedule.city_type,
            "status": schedule.status,
            "created_at": schedule.created_at.isoformat(),
            "updated_at": schedule.updated_at.isoformat()
        })

    return {
        "success": True,
        "data": {
            "schedules": formatted_schedules
        }
    }


@router.put("/{schedule_id}", response_model=dict)
def update_route_schedule(
    schedule_id: str,
    update_data: RouteScheduleUpdate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Update a route schedule

    Args:
        schedule_id: ID of the schedule
        update_data: Update data (departure_times, status)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Updated schedule details

    Raises:
        HTTPException: If schedule not found or validation fails
    """
    try:
        schedule_uuid = UUID(schedule_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_SCHEDULE_ID",
                    "message": "Invalid schedule ID format"
                }
            }
        )

    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Route schedule not found"
                }
            }
        )

    # Update departure_times if provided
    if update_data.departure_times is not None:
        schedule.departure_times = json.dumps(update_data.departure_times)

    # Update status if provided
    if update_data.status is not None:
        schedule.status = update_data.status

    schedule.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(schedule)

    # Get city information
    city = db.query(City).filter(City.id == schedule.city_id).first()

    return {
        "success": True,
        "data": {
            "schedule": {
                "id": str(schedule.id),
                "route_id": str(schedule.route_id),
                "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
                "user_id": str(schedule.user_id) if schedule.user_id else None,
                "date": schedule.date,
                "departure_times": json.loads(schedule.departure_times),
                "city_id": str(schedule.city_id),
                "city_name": city.name if city else None,
                "city_type": schedule.city_type,
                "status": schedule.status,
                "created_at": schedule.created_at.isoformat(),
                "updated_at": schedule.updated_at.isoformat()
            }
        },
        "message": "Route schedule updated successfully"
    }


@router.delete("/{schedule_id}", response_model=dict)
def delete_route_schedule(
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Delete a route schedule

    Args:
        schedule_id: ID of the schedule
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If schedule not found
    """
    try:
        schedule_uuid = UUID(schedule_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_SCHEDULE_ID",
                    "message": "Invalid schedule ID format"
                }
            }
        )

    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Route schedule not found"
                }
            }
        )

    db.delete(schedule)
    db.commit()

    return {
        "success": True,
        "message": "Route schedule deleted successfully"
    }


@router.get("/route/{route_id}/date/{date}", response_model=dict)
def get_route_schedule_by_route_and_date(
    route_id: str,
    date: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get route schedules for a specific route and date

    Args:
        route_id: ID of the route
        date: Date in YYYY-MM-DD format
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of schedules for the route and date

    Raises:
        HTTPException: If validation fails or route not found
    """
    # Validate date format
    if not validate_date_format(date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate route_id
    try:
        route_uuid = UUID(route_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_ROUTE_ID",
                    "message": "Invalid route ID format"
                }
            }
        )

    # Check if route exists
    route = db.query(Route).filter(Route.id == route_uuid).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found"
                }
            }
        )

    # Get schedules for the route and date
    schedules = db.query(RouteSchedule).filter(
        RouteSchedule.route_id == route_uuid,
        RouteSchedule.date == date
    ).all()

    # Format response
    formatted_schedules = []
    for schedule in schedules:
        city = db.query(City).filter(City.id == schedule.city_id).first()
        formatted_schedules.append({
            "id": str(schedule.id),
            "route_id": str(schedule.route_id),
            "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
            "user_id": str(schedule.user_id) if schedule.user_id else None,
            "date": schedule.date,
            "departure_times": json.loads(schedule.departure_times),
            "city_id": str(schedule.city_id),
            "city_name": city.name if city else None,
            "city_type": schedule.city_type,
            "status": schedule.status,
            "created_at": schedule.created_at.isoformat(),
            "updated_at": schedule.updated_at.isoformat()
        })

    return {
        "success": True,
        "data": {
            "route_id": str(route.id),
            "route_name": route.route_name,
            "date": date,
            "schedules": formatted_schedules
        }
    }


@router.get("/driver/{driver_id}/date/{date}", response_model=dict)
def get_driver_route_schedule_by_date(
    driver_id: str,
    date: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get route schedules for a specific driver and date

    Args:
        driver_id: ID of the driver
        date: Date in YYYY-MM-DD format
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of schedules for the driver and date

    Raises:
        HTTPException: If validation fails or driver not found
    """
    # Validate date format
    if not validate_date_format(date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate driver_id
    try:
        driver_uuid = UUID(driver_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DRIVER_ID",
                    "message": "Invalid driver ID format"
                }
            }
        )

    # Check if driver exists
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver not found"
                }
            }
        )

    # Get schedules for the driver and date
    schedules = db.query(RouteSchedule).filter(
        RouteSchedule.driver_id == driver_uuid,
        RouteSchedule.date == date
    ).all()

    # Format response
    formatted_schedules = []
    for schedule in schedules:
        city = db.query(City).filter(City.id == schedule.city_id).first()
        route = db.query(Route).filter(Route.id == schedule.route_id).first()
        formatted_schedules.append({
            "id": str(schedule.id),
            "route_id": str(schedule.route_id),
            "route_name": route.route_name if route else None,
            "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
            "user_id": str(schedule.user_id) if schedule.user_id else None,
            "date": schedule.date,
            "departure_times": json.loads(schedule.departure_times),
            "city_id": str(schedule.city_id),
            "city_name": city.name if city else None,
            "city_type": schedule.city_type,
            "status": schedule.status,
            "created_at": schedule.created_at.isoformat(),
            "updated_at": schedule.updated_at.isoformat()
        })

    return {
        "success": True,
        "data": {
            "driver_id": str(driver.id),
            "driver_name": driver.user.name if driver.user else None,
            "date": date,
            "schedules": formatted_schedules
        }
    }
    """
    Update a route schedule

    Args:
        schedule_id: ID of the schedule to update
        update_data: Updated schedule data
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Updated schedule details

    Raises:
        HTTPException: If schedule not found or validation fails
    """
    try:
        schedule_uuid = UUID(schedule_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_SCHEDULE_ID",
                    "message": "Invalid schedule ID format"
                }
            }
        )

    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Route schedule not found"
                }
            }
        )

    # Update fields if provided
    if update_data.departure_times is not None:
        schedule.departure_times = json.dumps(update_data.departure_times)
    if update_data.status is not None:
        schedule.status = update_data.status

    schedule.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(schedule)

    # Get city information
    city = db.query(City).filter(City.id == schedule.city_id).first()

    return {
        "success": True,
        "data": {
            "schedule": {
                "id": str(schedule.id),
                "route_id": str(schedule.route_id),
                "driver_id": str(schedule.driver_id) if schedule.driver_id else None,
                "user_id": str(schedule.user_id) if schedule.user_id else None,
                "date": schedule.date,
                "departure_times": json.loads(schedule.departure_times),
                "city_id": str(schedule.city_id),
                "city_name": city.name if city else None,
                "city_type": schedule.city_type,
                "status": schedule.status,
                "created_at": schedule.created_at.isoformat(),
                "updated_at": schedule.updated_at.isoformat()
            }
        },
        "message": "Route schedule updated successfully"
    }


@router.delete("/{schedule_id}", response_model=dict)
def delete_route_schedule(
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Delete a route schedule

    Args:
        schedule_id: ID of the schedule to delete
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If schedule not found
    """
    try:
        schedule_uuid = UUID(schedule_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_SCHEDULE_ID",
                    "message": "Invalid schedule ID format"
                }
            }
        )

    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Route schedule not found"
                }
            }
        )

    db.delete(schedule)
    db.commit()

    return {
        "success": True,
        "message": "Route schedule deleted successfully"
    }
