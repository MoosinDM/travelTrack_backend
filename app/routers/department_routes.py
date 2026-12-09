
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from uuid import UUID
import logging
import json

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..models.department import Department
from ..models.route import Route
from ..models.route_schedule import RouteSchedule
from ..models.city import City
from ..models.user import User
from ..schemas.route import RouteAssignmentRequest
from ..schemas.route_schedule import RouteScheduleCreate, RouteScheduleUpdate

logger = logging.getLogger(__name__)

router = APIRouter()


def validate_date_format(date_str: str) -> bool:
    """Validate date format is YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def to_uuid(value: str) -> UUID:
    """Convert a string to UUID with error handling"""
    if value is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_UUID",
                    "message": "UUID value is required"
                }
            })
    try:
        return UUID(value)
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_UUID",
                    "message": "Invalid UUID format"
                }
            }
        )


@router.post("/{department_id}/assign-route", response_model=dict)
def assign_route_to_department(
    department_id: str,
    assignment_data: RouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a route to a specific department

    Args:
        department_id: The ID of the department
        assignment_data: Route assignment details including routeId, date, startTime
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Assignment details

    Raises:
        HTTPException: If assignment is not allowed or route is not found
    """
    logger.info(f"Assign route to department {department_id} request body: {assignment_data}")

    # Convert department_id to UUID
    try:
        department_uuid = UUID(department_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "message": "Invalid department ID format"
                }
            }
        )

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
                }
            }
        )
    logger.info(f"Department found: {department.id}")

    # Check if route exists
    route = db.query(Route).filter(Route.id == assignment_data.routeId).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "The specified route does not exist or is not available"
                }
            }
        )

    # Verify route belongs to this department or is a general route
    if route.department_id and route.department_id != department_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "message": "This route is not assigned to this department"
                }
            }
        )

    # Extract bus_type from request (default to all_stops if not provided)
    bus_type = getattr(assignment_data, 'bus_type', 'all_stops')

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

    # Create new route assignment for department
    from ..models.route_assignment import RouteAssignment
    new_assignment = RouteAssignment(
        driver_id=None,  # Department assignment, not driver-specific
        route_id=assignment_data.routeId,
        date=assignment_data.date,
        start_time=assignment_data.startTime,
        bus_type=bus_type,
        assigned_by="admin",
        department_id=department_uuid  # Link assignment to department
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    # Format response to match frontend requirements
    assignment_detail = {
        "_id": str(new_assignment.id),
        "routeId": str(new_assignment.route_id),
        "departmentId": str(department_uuid),
        "date": new_assignment.date,
        "startTime": new_assignment.start_time.isoformat() if new_assignment.start_time else None,
        "status": new_assignment.status,
        "busType": new_assignment.bus_type,
        "created_date": new_assignment.assigned_at.isoformat() if new_assignment.assigned_at else None
    }

    return {
        "success": True,
        "data": {
            "assignment": assignment_detail
        }
    }


@router.get("/{department_id}/routes", response_model=dict)
def get_department_routes(
    department_id: str,
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get routes assigned to a department

    Args:
        department_id: The ID of the department
        date: Optional date filter in YYYY-MM-DD format
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of routes assigned to the department
    """
    # Validate department ID
    department_uuid = to_uuid(department_id)

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
                }
            }
        )

    # Build query for routes
    query = db.query(Route).filter(
        (Route.department_id == department_uuid) | (Route.route_type == "general")
    )

    # Filter by date if provided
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
        # Get route assignments for this department on the specified date
        from ..models.route_assignment import RouteAssignment
        assigned_route_ids = db.query(RouteAssignment.route_id).filter(
            RouteAssignment.department_id == department_uuid,
            RouteAssignment.date == date
        ).all()
        if assigned_route_ids:
            route_ids = [r[0] for r in assigned_route_ids]
            query = query.filter(Route.id.in_(route_ids))

    routes = query.all()

    # Format response
    formatted_routes = []
    for route in routes:
        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "type": route.route_type,
            "busType": route.bus_type,
            "status": route.status,
            "totalDistance": float(route.total_distance) if route.total_distance else 0,
            "estimatedDuration": route.estimated_duration or 0
        })

    return {
        "success": True,
        "data": {
            "department_id": str(department_uuid),
            "date": date,
            "routes": formatted_routes
        }
    }


@router.post("/{department_id}/schedules", response_model=dict)
def create_department_schedule(
    department_id: str,
    schedule_data: RouteScheduleCreate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a route schedule for a department

    Args:
        department_id: The ID of the department
        schedule_data: Route schedule details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Created schedule details

    Raises:
        HTTPException: If validation fails or route/city not found
    """
    # Validate department ID
    department_uuid = to_uuid(department_id)

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
                }
            }
        )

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

    # Verify route belongs to this department or is a general route
    if route.department_id and route.department_id != department_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "message": "This route is not assigned to this department"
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

    # Create new route schedule for department
    new_schedule = RouteSchedule(
        route_id=schedule_data.route_id,
        driver_id=None,  # Department schedule, not driver-specific
        user_id=None,  # Department schedule, not user-specific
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
                "department_id": str(department_uuid),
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
        "message": "Department route schedule created successfully"
    }


@router.get("/{department_id}/schedules", response_model=dict)
def get_department_schedules(
    department_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    route_id: Optional[str] = Query(None, description="Filter by route ID"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get schedules for a department on a specific date

    Args:
        department_id: The ID of the department
        date: Date in YYYY-MM-DD format
        route_id: Optional route ID filter
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of schedules for the department on the specified date
    """
    # Validate department ID
    department_uuid = to_uuid(department_id)

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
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

    # Build query for schedules
    query = db.query(RouteSchedule).filter(RouteSchedule.date == date)

    # Filter by route if provided
    if route_id:
        try:
            route_uuid = UUID(route_id)
            query = query.filter(RouteSchedule.route_id == route_uuid)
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

    # Get routes for this department
    department_routes = db.query(Route).filter(
        (Route.department_id == department_uuid) | (Route.route_type == "general")
    ).all()
    department_route_ids = [r.id for r in department_routes]

    # Filter schedules by department routes
    query = query.filter(RouteSchedule.route_id.in_(department_route_ids))

    schedules = query.all()

    # Format response
    formatted_schedules = []
    for schedule in schedules:
        city = db.query(City).filter(City.id == schedule.city_id).first()
        route = db.query(Route).filter(Route.id == schedule.route_id).first()
        formatted_schedules.append({
            "id": str(schedule.id),
            "route_id": str(schedule.route_id),
            "route_name": route.route_name if route else None,
            "department_id": str(department_uuid),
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
            "department_id": str(department_uuid),
            "date": date,
            "schedules": formatted_schedules
        }
    }


@router.put("/{department_id}/schedules/{schedule_id}", response_model=dict)
def update_department_schedule(
    department_id: str,
    schedule_id: str,
    schedule_data: RouteScheduleUpdate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Update a department route schedule

    Args:
        department_id: The ID of the department
        schedule_id: The ID of the schedule to update
        schedule_data: Updated schedule details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Updated schedule details

    Raises:
        HTTPException: If validation fails or schedule not found
    """
    # Validate department ID
    department_uuid = to_uuid(department_id)

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
                }
            }
        )

    # Validate schedule ID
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

    # Check if schedule exists
    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Schedule not found"
                }
            }
        )

    # Verify schedule belongs to a route in this department
    route = db.query(Route).filter(Route.id == schedule.route_id).first()
    if route and route.department_id and route.department_id != department_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "message": "This schedule is not associated with this department"
                }
            }
        )

    # Update schedule fields
    update_data = schedule_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "departure_times" and value is not None:
            setattr(schedule, field, json.dumps(value))
        else:
            setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule)

    # Get city and route details for response
    city = db.query(City).filter(City.id == schedule.city_id).first()
    route = db.query(Route).filter(Route.id == schedule.route_id).first()

    return {
        "success": True,
        "data": {
            "schedule": {
                "id": str(schedule.id),
                "route_id": str(schedule.route_id),
                "route_name": route.route_name if route else None,
                "department_id": str(department_uuid),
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
        "message": "Department route schedule updated successfully"
    }


@router.delete("/{department_id}/schedules/{schedule_id}", response_model=dict)
def delete_department_schedule(
    department_id: str,
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Delete a department route schedule

    Args:
        department_id: The ID of the department
        schedule_id: The ID of the schedule to delete
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If validation fails or schedule not found
    """
    # Validate department ID
    department_uuid = to_uuid(department_id)

    # Check if department exists
    department = db.query(Department).filter(Department.id == department_uuid).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Department not found"
                }
            }
        )

    # Validate schedule ID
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

    # Check if schedule exists
    schedule = db.query(RouteSchedule).filter(RouteSchedule.id == schedule_uuid).first()
    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Schedule not found"
                }
            }
        )

    # Verify schedule belongs to a route in this department
    route = db.query(Route).filter(Route.id == schedule.route_id).first()
    if route and route.department_id and route.department_id != department_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "message": "This schedule is not associated with this department"
                }
            }
        )

    # Delete schedule
    db.delete(schedule)
    db.commit()

    return {
        "success": True,
        "message": "Department route schedule deleted successfully"
    }
