from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from uuid import UUID
import logging
import json

from ..core.database import get_db
from ..core.dependencies import get_current_user_id, get_current_user
from ..models.route_schedule import RouteSchedule
from ..models.route import Route
from ..models.driver import Driver
from ..models.user import User
from ..models.city import City
from ..models.department import Department
from ..models.route_assignment import RouteAssignment
from ..schemas.route_schedule import RouteScheduleCreate, RouteScheduleResponse
from ..schemas.driver import SelfRouteAssignmentRequest

logger = logging.getLogger(__name__)

router = APIRouter()


def validate_date_format(date_str: str) -> bool:
    """Validate date format is YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def check_user_authorization(
    current_user: User,
    db: Session,
    target_driver_id: Optional[UUID] = None,
    target_department_id: Optional[UUID] = None
) -> bool:
    """
    Check if user is authorized to perform the action

    Args:
        current_user: The authenticated user
        db: Database session
        target_driver_id: The driver ID being targeted (optional)
        target_department_id: The department ID being targeted (optional)

    Returns:
        bool: True if authorized, False otherwise

    Raises:
        HTTPException: If not authorized
    """
    # Admin users have full access
    if current_user.user_type == "Admin":
        return True

    # Department Admin can assign routes to drivers in their department
    if current_user.user_type == "DepartmentAdmin":
        department = db.query(Department).filter(Department.admin_id == current_user.id).first()
        if not department:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "success": False,
                    "error": {
                        "code": "NOT_DEPARTMENT_ADMIN",
                        "message": "User is not a department admin"
                    }
                }
            )

        # If target_driver_id is provided, check if driver belongs to this department
        if target_driver_id:
            driver = db.query(Driver).filter(Driver.id == target_driver_id).first()
            if not driver or driver.department_id != department.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "success": False,
                        "error": {
                            "code": "DRIVER_NOT_IN_DEPARTMENT",
                            "message": "Driver does not belong to your department"
                        }
                    }
                )

        # If target_department_id is provided, check if it matches the admin's department
        if target_department_id and target_department_id != department.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "success": False,
                    "error": {
                        "code": "NOT_YOUR_DEPARTMENT",
                        "message": "You can only assign routes in your department"
                    }
                }
            )

        return True

    # Drivers can only assign routes to themselves
    if current_user.user_type == "Driver":
        if target_driver_id:
            driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
            if not driver or driver.id != target_driver_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "success": False,
                        "error": {
                            "code": "NOT_YOUR_PROFILE",
                            "message": "Drivers can only assign routes to themselves"
                        }
                    }
                )
        return True

    # Normal users cannot assign routes
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={
            "success": False,
            "error": {
                "code": "INSUFFICIENT_PERMISSIONS",
                "message": "You don't have permission to perform this action"
            }
        }
    )


@router.post("/assign-route-with-schedule", response_model=dict)
def assign_route_with_schedule(
    assignment_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Assign a route with schedules to a driver

    This endpoint supports both scenarios:
    1. Driver assigning route to themselves (Private or Department driver)
    2. Department Admin assigning route with schedules to their drivers

    Args:
        assignment_data: Dictionary containing:
            - driver_id (optional): The driver ID (if not provided, use current user's driver profile)
            - route_id (optional): The route ID (if not provided, auto-assign first available)
            - date: The date in YYYY-MM-DD format
            - start_time: The start time for the assignment
            - schedules: List of schedule objects containing:
                - city_id: The city ID
                - city_type: "from_city", "to_city", or "via_city"
                - departure_times: List of departure times in HH:MM format
        current_user: The authenticated user
        db: Database session

    Returns:
        dict: Assignment and schedule details

    Raises:
        HTTPException: If validation fails or not authorized
    """
    # Extract data from request
    driver_id = assignment_data.get('driver_id')
    route_id = assignment_data.get('route_id')
    date = assignment_data.get('date')
    start_time = assignment_data.get('start_time')
    schedules = assignment_data.get('schedules', [])

    # Validate required fields
    if not date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "MISSING_REQUIRED_FIELD",
                    "message": "Date is required"
                }
            }
        )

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

    # If driver_id is not provided, get it from current user
    if not driver_id:
        driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "DRIVER_PROFILE_NOT_FOUND",
                        "message": "Driver profile not found for current user"
                    }
                }
            )
        driver_id = driver.id
    else:
        driver_id = UUID(driver_id)

    # Check authorization
    check_user_authorization(current_user, driver_id)

    # Get driver
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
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

    # If route_id is not provided, get the first available route
    if not route_id:
        query = db.query(Route).filter(Route.status == "active")

        # If driver is a department driver, only show department routes
        if driver.department_id:
            query = query.filter(Route.route_type == "department")
        # If driver is private, only show private routes
        elif driver.is_private == "true":
            query = query.filter(Route.route_type == "private")

        route = query.first()
        if not route:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "NO_ROUTES_AVAILABLE",
                        "message": "No routes available for this driver"
                    }
                }
            )
        route_id = route.id
    else:
        route_id = UUID(route_id)
        route = db.query(Route).filter(Route.id == route_id).first()
        if not route or route.status != "active":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "ROUTE_NOT_FOUND",
                        "message": "The specified route does not exist or is not available"
                    }
                }
            )

    # Note: Multiple routes per day are now allowed to support route changes

    # Extract bus_type from request (default to all_stops if not provided)
    bus_type = assignment_data.get('bus_type', 'all_stops')
    
    # Validate bus_type
    valid_bus_types = ['all_stops', 'non_stop', 'limited_stops', 'express']
    if bus_type not in valid_bus_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_BUS_TYPE",
                    "message": f"Invalid bus_type. Must be one of: {', '.join(valid_bus_types)}"
                }
            }
        )

    # Create new route assignment
    new_assignment = RouteAssignment(
        driver_id=driver.id,
        route_id=route_id,
        date=date,
        start_time=datetime.fromisoformat(start_time) if start_time else datetime.now(),
        bus_type=bus_type,
        assigned_by=current_user.user_type
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    # Create schedules if provided
    created_schedules = []
    for schedule_data in schedules:
        city_id = schedule_data.get('city_id')
        city_type = schedule_data.get('city_type')
        departure_times = schedule_data.get('departure_times', [])

        # Validate city_type
        if city_type not in ["from_city", "to_city", "via_city"]:
            continue

        # Check if city exists
        city = db.query(City).filter(City.id == city_id).first()
        if not city:
            continue

        # Check if schedule already exists
        existing_schedule = db.query(RouteSchedule).filter(
            RouteSchedule.route_id == route_id,
            RouteSchedule.driver_id == driver.id,
            RouteSchedule.date == date,
            RouteSchedule.city_id == city_id,
            RouteSchedule.city_type == city_type
        ).first()

        if existing_schedule:
            continue

        # Create new schedule
        new_schedule = RouteSchedule(
            route_id=route_id,
            driver_id=driver.id,
            user_id=current_user.id,
            date=date,
            departure_times=json.dumps(departure_times),
            city_id=city_id,
            city_type=city_type,
            created_by=current_user.id
        )

        db.add(new_schedule)
        db.commit()
        db.refresh(new_schedule)

        created_schedules.append({
            "id": str(new_schedule.id),
            "city_id": str(new_schedule.city_id),
            "city_name": city.name,
            "city_type": new_schedule.city_type,
            "departure_times": json.loads(new_schedule.departure_times)
        })

    return {
        "success": True,
        "data": {
            "assignment": {
                "id": str(new_assignment.id),
                "route_id": str(new_assignment.route_id),
                "route_name": route.route_name,
                "driver_id": str(new_assignment.driver_id),
                "driver_name": driver.user.name if driver.user else None,
                "date": new_assignment.date,
                "start_time": new_assignment.start_time.isoformat() if new_assignment.start_time else None,
                "status": new_assignment.status
            },
            "schedules": created_schedules
        },
        "message": "Route assigned with schedules successfully"
    }


@router.get("/driver/{driver_id}/assignments-with-schedules", response_model=dict)
def get_driver_assignments_with_schedules(
    driver_id: str,
    date: Optional[str] = Query(None, description="Filter by date (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get driver assignments with schedules

    This endpoint supports both scenarios:
    1. Driver viewing their own assignments
    2. Department Admin viewing assignments of their drivers

    Args:
        driver_id: The driver ID
        date: Optional date filter
        current_user: The authenticated user
        db: Database session

    Returns:
        dict: List of assignments with schedules

    Raises:
        HTTPException: If not authorized
    """
    driver_uuid = UUID(driver_id)

    # Check authorization
    check_user_authorization(current_user, driver_uuid)

    # Get driver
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

    # Build query for assignments
    query = db.query(RouteAssignment).filter(RouteAssignment.driver_id == driver_uuid)

    # Apply date filter if provided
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
        query = query.filter(RouteAssignment.date == date)

    # Get assignments
    assignments = query.all()

    # Format response
    formatted_assignments = []
    for assignment in assignments:
        route = db.query(Route).filter(Route.id == assignment.route_id).first()

        # Get schedules for this assignment
        schedules = db.query(RouteSchedule).filter(
            RouteAssignment.driver_id == driver_uuid,
            RouteSchedule.date == assignment.date,
            RouteSchedule.route_id == assignment.route_id
        ).all()

        formatted_schedules = []
        for schedule in schedules:
            city = db.query(City).filter(City.id == schedule.city_id).first()
            formatted_schedules.append({
                "id": str(schedule.id),
                "city_id": str(schedule.city_id),
                "city_name": city.name if city else None,
                "city_type": schedule.city_type,
                "departure_times": json.loads(schedule.departure_times)
            })

        formatted_assignments.append({
            "id": str(assignment.id),
            "route_id": str(assignment.route_id),
            "route_name": route.route_name if route else None,
            "date": assignment.date,
            "start_time": assignment.start_time.isoformat() if assignment.start_time else None,
            "status": assignment.status,
            "schedules": formatted_schedules
        })

    return {
        "success": True,
        "data": {
            "driver_id": str(driver.id),
            "driver_name": driver.user.name if driver.user else None,
            "assignments": formatted_assignments
        }
    }
