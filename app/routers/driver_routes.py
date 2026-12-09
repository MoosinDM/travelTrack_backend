
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from uuid import UUID
import random
import logging
from ..core.database import get_db
from ..core.dependencies import get_current_user_id

logger = logging.getLogger(__name__)
from ..schemas.driver import (
    DriverRouteResponse, AvailableRouteResponse, 
    RouteAssignmentResponse,
    RouteUpdateRequest, RouteUpdateResponse,
    DriverProfileResponse, Waypoint, RouteDetail, ScheduleDetail, DriverLocation
)
from ..models.driver import Driver
from ..models.route import Route
from ..models.city import City
from ..schemas.route import RouteAssignmentRequest
from ..schemas.driver import SelfRouteAssignmentRequest
from ..models.route_assignment import RouteAssignment
from ..models.user import User
from ..models.trip import Trip
import json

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


def parse_waypoints(waypoints_text: Optional[str]) -> list:
    """Parse waypoints from JSON text"""
    if not waypoints_text:
        return []
    try:
        return json.loads(waypoints_text)
    except json.JSONDecodeError:
        return []


def format_route_detail(route: Route, assignment: Optional[RouteAssignment] = None) -> dict:
    """Format route detail for API response"""
    waypoints = parse_waypoints(route.waypoints)

    formatted_waypoints = []
    for wp in waypoints:
        # Handle case where wp might be a string instead of a dictionary
        if isinstance(wp, str):
            # Try to parse the string as JSON
            try:
                wp = json.loads(wp)
            except json.JSONDecodeError:
                logger.warning(f"Invalid waypoint format (string): {wp}")
                continue

        # Ensure wp is a dictionary before accessing its keys
        if not isinstance(wp, dict):
            logger.warning(f"Invalid waypoint format (not a dict): {wp}")
            continue

        formatted_waypoints.append({
            "id": wp.get("id", ""),
            "name": wp.get("name", ""),
            "latitude": wp.get("latitude", 0),
            "longitude": wp.get("longitude", 0),
            "stopOrder": wp.get("order", 0),
            "timings": wp.get("timings", [])
        })

    route_detail = {
        "id": str(route.id),
        "name": route.route_name,
        "type": route.route_type,
        "busType": route.bus_type,
        "waypoints": formatted_waypoints,
        "totalDistance": float(route.total_distance) if route.total_distance else 0,
        "estimatedDuration": route.estimated_duration or 0,
        "status": route.status,
    }

    if assignment:
        route_detail["assignedBy"] = assignment.assigned_by
        route_detail["assignedAt"] = assignment.assigned_at

    return route_detail


@router.post("/{driver_id}/assign-route", response_model=dict)
def assign_route_to_driver(
    driver_id: str,
    assignment_data: SelfRouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a route to a specific driver

    Args:
        driver_id: The ID of the driver
        assignment_data: Route assignment details including routeId (optional), date, startTime
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Assignment details

    Raises:
        HTTPException: If assignment is not allowed or route is not found
    """
    # Log the incoming request body
    logger.info(f"Assign route to driver {driver_id} request body: {assignment_data}")

    # Convert driver_id to UUID
    try:
        driver_uuid = UUID(driver_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "message": "Invalid driver ID format"
                }
            }
        )

    # Check if driver exists - try both Driver.id and Driver.user_id
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        logger.info(f"Driver not found by id, trying user_id")
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Driver profile not found"
                }
            }
        )
    logger.info(f"Driver found: {driver.id}")

    # If routeId is not provided, get the first available route
    route_id = assignment_data.routeId
    if not route_id:
        logger.info(f"No routeId provided, getting first available route")
        # Build query for available routes
        query = db.query(Route).filter(Route.status == "active")

        # If driver is a department driver, only show department routes
        if driver.department_id:
            query = query.filter(Route.route_type == "department")
        # If driver is private, only show private routes
        elif driver.is_private == "true":
            query = query.filter(Route.route_type == "private")

        # Get the first available route
        route = query.first()
        if not route:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "message": "No routes available for this driver"
                    }
                }
            )
        route_id = route.id
        logger.info(f"Auto-assigned route: {route_id}")
    else:
        # Check if the specified route exists
        route = db.query(Route).filter(Route.id == route_id).first()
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

    # Note: Multiple routes per day are now allowed to support route changes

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

    # Create new route assignment
    new_assignment = RouteAssignment(
        driver_id=driver.id,
        route_id=route_id,
        date=assignment_data.date,
        start_time=assignment_data.startTime,
        bus_type=bus_type,
        assigned_by="admin"
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    # Format response to match frontend requirements
    assignment_detail = {
        "_id": str(new_assignment.id),
        "routeId": str(new_assignment.route_id),
        "driverId": str(new_assignment.driver_id),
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


@router.post("/assign-route", response_model=dict)
def assign_route(
    assignment_data: RouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a route to a driver

    Args:
        assignment_data: Route assignment details including routeId, driverId, date, startTime
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Assignment details

    Raises:
        HTTPException: If assignment is not allowed or route is not found
    """
    # Log the incoming request body
    logger.info(f"Assign route request body: {assignment_data}")

    # Use the authenticated user's ID if driverId is not provided
    driver_uuid = assignment_data.driverId if assignment_data.driverId else UUID(current_user_id)
    logger.info(f"Using driver_uuid: {driver_uuid}")

    # Check if driver exists - try both Driver.id and Driver.user_id
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        logger.info(f"Driver not found by id, trying user_id")
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Driver profile not found"
                }
            }
        )
    logger.info(f"Driver found: {driver.id}")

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

    # Note: Multiple routes per day are now allowed to support route changes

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

    # Create new route assignment
    new_assignment = RouteAssignment(
        driver_id=driver.id,
        route_id=assignment_data.routeId,
        date=assignment_data.date,
        start_time=assignment_data.startTime,
        bus_type=bus_type,
        assigned_by="admin"
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    # Format response to match frontend requirements
    assignment_detail = {
        "_id": str(new_assignment.id),
        "routeId": str(new_assignment.route_id),
        "driverId": str(new_assignment.driver_id),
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


@router.get("/{driver_id}/latest-route", response_model=DriverRouteResponse)
def get_latest_driver_route(
    driver_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get driver's most recent route assignment

    Args:
        driver_id: The ID of the driver
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        DriverRouteResponse: Driver's most recent route and schedule details

    Raises:
        HTTPException: If driver not found or no route assigned
    """
    print(f"DEBUG: get_latest_driver_route called with driver_id={driver_id}")
    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    print(f"DEBUG: Looking for driver with UUID: {driver_uuid}")
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        print(f"DEBUG: Driver not found by id, trying user_id")
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    print(f"DEBUG: Driver found: {driver}")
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

    # Get the most recent route assignment
    # Note: RouteAssignment.driver_id references drivers.id (driver record ID), not drivers.user_id
    print(f"DEBUG: Looking for route assignments for driver.id={driver.id}")
    print(f"DEBUG: driver.id type: {type(driver.id)}, value: {driver.id}")
    
    # First, let's check all route assignments in the database
    all_route_assignments = db.query(RouteAssignment).all()
    print(f"DEBUG: Total route assignments in database: {len(all_route_assignments)}")
    if all_route_assignments:
        for i, assignment in enumerate(all_route_assignments):
            print(f"DEBUG: All Assignment {i+1}: id={assignment.id}, driver_id={assignment.driver_id}, route_id={assignment.route_id}, date={assignment.date}")
    
    # Now query for this specific driver
    all_assignments = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver.id
    ).all()
    print(f"DEBUG: Total route assignments found for this driver: {len(all_assignments)}")
    if all_assignments:
        for i, assignment in enumerate(all_assignments):
            print(f"DEBUG: Assignment {i+1}: id={assignment.id}, route_id={assignment.route_id}, date={assignment.date}, assigned_at={assignment.assigned_at}")
    
    latest_assignment = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver.id
    ).order_by(RouteAssignment.assigned_at.desc()).first()

    print(f"DEBUG: Latest assignment: {latest_assignment}")
    if not latest_assignment:
        # Return empty response instead of 404 error
        return {
            "success": True,
            "data": {
                "route": None,
                "schedule": None
            }
        }

    # Get the route details
    route = db.query(Route).filter(Route.id == latest_assignment.route_id).first()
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

    # Format the response
    route_detail = format_route_detail(route, latest_assignment)
    schedule_detail = {
        "date": latest_assignment.date if latest_assignment.date else "",
        "startTime": latest_assignment.start_time.strftime("%Y-%m-%dT%H:%M:%S.000Z") if latest_assignment.start_time else "",
        "endTime": latest_assignment.end_time.strftime("%Y-%m-%dT%H:%M:%S.000Z") if latest_assignment.end_time else "",
        "status": latest_assignment.status,
        "busType": latest_assignment.bus_type if latest_assignment.bus_type else "all_stops",
    }

    return {
        "success": True,
        "data": {
            "driver": {
                "id": str(driver.id),
                "name": driver.user.name if driver.user else "",
                "phoneNumber": driver.user.phone if driver.user else "",
                "licenseNumber": driver.license_number,
                "status": driver.current_status,
            },
            "route": route_detail,
            "schedule": schedule_detail,
        }
    }


@router.get("/{driver_id}/route", response_model=DriverRouteResponse)
def get_driver_route(
    driver_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get driver's route for a specific date

    Args:
        driver_id: The ID of the driver
        date: Date in YYYY-MM-DD format
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        DriverRouteResponse: Driver's route and schedule details

    Raises:
        HTTPException: If route not assigned or access denied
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

    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    print(f"DEBUG: Looking for driver with UUID: {driver_uuid}")

    # Check if there are any drivers in the database
    all_drivers = db.query(Driver).all()
    print(f"DEBUG: Total drivers in database: {len(all_drivers)}")
    if all_drivers:
        print(f"DEBUG: First driver ID: {all_drivers[0].id}, user_id: {all_drivers[0].user_id}")

    # First try to find driver by id, if not found try by user_id
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        print(f"DEBUG: Driver not found by id, trying user_id")
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    print(f"DEBUG: Driver found: {driver}")
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver profile not found"
                }
            }
        )

    # Check access permissions
    user = db.query(User).filter(User.id == current_user_id).first()
    if not user or (user.user_type not in ["Admin", "Driver"] and user.id != driver.user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "code": "FORBIDDEN",
                    "message": "Access denied to this driver's routes"
                }
            }
        )

    # Get route assignment for the specified date
    # assignment = db.query(RouteAssignment).filter(
    #     RouteAssignment.driver_id == driver_id,
    #     RouteAssignment.date == date
    # ).first()

    # if not assignment:
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail={
    #             "success": False,
    #             "error": {
    #                 "code": "ROUTE_NOT_ASSIGNED",
    #                 "message": "No route assigned for this date"
    #             }
    #         }
    #     )

    # Get route assignment for the specified date
    # Note: RouteAssignment.driver_id references drivers.id (driver record ID), not drivers.user_id
    print(f"DEBUG: Looking for route assignment for driver.id={driver.id}, date={date}")
    all_assignments = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver.id
    ).all()
    print(f"DEBUG: Total route assignments found for this driver: {len(all_assignments)}")
    if all_assignments:
        for i, assignment in enumerate(all_assignments):
            print(f"DEBUG: Assignment {i+1}: id={assignment.id}, route_id={assignment.route_id}, date={assignment.date}, assigned_at={assignment.assigned_at}")
    
    # Get the most recent route assignment for the specified date
    assignment = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver.id,
        RouteAssignment.date == date
    ).order_by(RouteAssignment.assigned_at.desc()).first()
    print(f"DEBUG: Assignment for date {date}: {assignment}")

    if not assignment:
        # Return empty response instead of 404 error
        return {
            "success": True,
            "data": {
                "route": None,
                "schedule": None
            }
        }


    # Get route details
    route = db.query(Route).filter(Route.id == assignment.route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "The specified route does not exist"
                }
            }
        )

    # Format response to match frontend requirements
    # Get city information
    from_city = None
    if route.from_city_id:
        from_city = db.query(City).filter(City.id == route.from_city_id).first()
    
    to_city = None
    if route.to_city_id:
        to_city = db.query(City).filter(City.id == route.to_city_id).first()
    
    via_cities = []
    if route.via_cities:
        via_city_ids = json.loads(route.via_cities)
        via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()
    
    waypoints = []
    if route.waypoints:
        waypoints = json.loads(route.waypoints)
    
    route_detail = {
        "_id": str(route.id),
        "name": route.route_name,
        "fromCity": {
            "_id": str(from_city.id),
            "name": from_city.name,
            "latitude": float(from_city.latitude) if from_city.latitude else None,
            "longitude": float(from_city.longitude) if from_city.longitude else None
        } if from_city else None,
        "toCity": {
            "_id": str(to_city.id),
            "name": to_city.name,
            "latitude": float(to_city.latitude) if to_city.latitude else None,
            "longitude": float(to_city.longitude) if to_city.longitude else None
        } if to_city else None,
        "viaCities": [
            {
                "_id": str(city.id),
                "name": city.name,
                "latitude": float(city.latitude) if city.latitude else None,
                "longitude": float(city.longitude) if city.longitude else None
            }
            for city in via_cities
        ],
        "waypoints": waypoints,
        "assigned_date": assignment.date,
        "start_time": assignment.start_time.isoformat() if assignment.start_time else None,
        "end_time": assignment.end_time.isoformat() if assignment.end_time else None,
        "status": assignment.status,
        "busType": assignment.bus_type if assignment.bus_type else "all_stops"
    }

    return {
        "success": True,
        "data": {
            "route": route_detail
        }
    }


@router.get("/{driver_id}/scheduled-routes", response_model=dict)
def get_scheduled_routes(
    driver_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get scheduled routes for a driver on a particular date

    Args:
        driver_id: The ID of the driver
        date: Date in YYYY-MM-DD format
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: List of scheduled routes for the driver on the specified date
    Raises:
        HTTPException: If date format is invalid or driver not found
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

    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver profile not found"
                }
            }
        )

    # Get route assignments for the driver and date
    assignments = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver.id,
        RouteAssignment.date == date
    ).all()

    # Format response
    formatted_routes = []
    for assignment in assignments:
        route = db.query(Route).filter(Route.id == assignment.route_id).first()
        if route:
            formatted_routes.append({
                "_id": str(assignment.id),
                "routeId": str(assignment.route_id),
                "driverId": str(assignment.driver_id),
                "date": assignment.date,
                "startTime": assignment.start_time.isoformat() if assignment.start_time else None,
                "endTime": assignment.end_time.isoformat() if assignment.end_time else None,
                "status": assignment.status,
                "busType": assignment.bus_type if assignment.bus_type else "all_stops",
                "assignedBy": assignment.assigned_by,
                "assignedAt": assignment.assigned_at.isoformat() if assignment.assigned_at else None,
                "route": {
                    "_id": str(route.id),
                    "name": route.route_name,
                    "type": route.route_type,
                    "busType": route.bus_type,
                    "status": route.status
                }
            })

    return {
        "success": True,
        "data": {
            "driver_id": str(driver.id),
            "date": date,
            "routes": formatted_routes
        }
    }



@router.get("/{driver_id}/available-routes", response_model=AvailableRouteResponse)
def get_available_routes(
    driver_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    type: Optional[str] = Query("all", description="Route type: department, private, or all"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get available routes for self-assignment

    Args:
        driver_id: The ID of the driver
        date: Date in YYYY-MM-DD format
        type: Route type filter (department, private, or all)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        AvailableRouteResponse: List of available routes

    Raises:
        HTTPException: If date format is invalid or no routes available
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

    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver profile not found"
                }
            }
        )

    # Note: Multiple routes per day are now allowed, so we don't check for existing assignments

    # Build query for available routes
    query = db.query(Route).filter(Route.status == "active")

    # Filter by route type if specified
    if type != "all":
        query = query.filter(Route.route_type == type)

    # If driver is a department driver, only show department routes
    if driver.department_id:
        query = query.filter(Route.route_type == "department")
    # If driver is private, only show private routes
    elif driver.is_private == "true":
        query = query.filter(Route.route_type == "private")

    # Get available routes
    routes = query.all()

    if not routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "NO_ROUTES_AVAILABLE",
                    "message": "No routes available for this date"
                }
            }
        )

    # Format response to match frontend requirements
    formatted_routes = []
    for route in routes:
        # Get city information
        from_city = None
        if route.from_city_id:
            from_city = db.query(City).filter(City.id == route.from_city_id).first()
        
        to_city = None
        if route.to_city_id:
            to_city = db.query(City).filter(City.id == route.to_city_id).first()
        
        via_cities = []
        if route.via_cities:
            via_city_ids = json.loads(route.via_cities)
            via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()
        
        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "fromCity": {
                "_id": str(from_city.id),
                "name": from_city.name
            } if from_city else None,
            "toCity": {
                "_id": str(to_city.id),
                "name": to_city.name
            } if to_city else None,
            "viaCities": [
                {
                    "_id": str(city.id),
                    "name": city.name
                }
                for city in via_cities
            ],
            "estimated_duration": route.estimated_duration or 0,
            "estimated_distance": float(route.total_distance) if route.total_distance else 0
        })

    return {
        "success": True,
        "data": {
            "routes": formatted_routes
        }
    }


@router.get("/{driver_id}/route-history", response_model=dict)
def get_route_history(
    driver_id: str,
    start_date: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format"),
    end_date: Optional[str] = Query(None, description="End date in YYYY-MM-DD format"),
    limit: int = Query(10, description="Number of results to return"),
    offset: int = Query(0, description="Number of results to skip"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get driver's route history

    Args:
        driver_id: The ID of the driver
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
        limit: Number of results to return (default: 10)
        offset: Number of results to skip (default: 0)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Driver's route history

    Raises:
        HTTPException: If driver not found
    """
    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Driver profile not found"
                }
            }
        )

    # Build query for route assignments
    query = db.query(RouteAssignment).filter(RouteAssignment.driver_id == driver.id)

    # Filter by date range if provided
    if start_date:
        query = query.filter(RouteAssignment.date >= start_date)
    if end_date:
        query = query.filter(RouteAssignment.date <= end_date)

    # Get total count for pagination
    total = query.count()
    pages = (total + limit - 1) // limit if limit > 0 else 0
    page = (offset // limit) + 1 if limit > 0 else 1

    # Get route assignments with pagination
    assignments = query.order_by(RouteAssignment.date.desc()).offset(offset).limit(limit).all()

    # Format response
    formatted_routes = []
    for assignment in assignments:
        route = db.query(Route).filter(Route.id == assignment.route_id).first()
        if not route:
            continue

        # Get city information
        from_city = None
        if route.from_city_id:
            from_city = db.query(City).filter(City.id == route.from_city_id).first()
        
        to_city = None
        if route.to_city_id:
            to_city = db.query(City).filter(City.id == route.to_city_id).first()
        
        via_cities = []
        if route.via_cities:
            via_city_ids = json.loads(route.via_cities)
            via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()

        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "fromCity": {
                "_id": str(from_city.id),
                "name": from_city.name
            } if from_city else None,
            "toCity": {
                "_id": str(to_city.id),
                "name": to_city.name
            } if to_city else None,
            "viaCities": [
                {
                    "_id": str(city.id),
                    "name": city.name
                }
                for city in via_cities
            ],
            "assigned_date": assignment.date,
            "start_time": assignment.start_time.isoformat() if assignment.start_time else None,
            "end_time": assignment.end_time.isoformat() if assignment.end_time else None,
            "status": assignment.status,
            "distance_traveled": float(route.total_distance) if route.total_distance else None,
            "duration": route.estimated_duration or None
        })

    return {
        "success": True,
        "data": {
            "routes": formatted_routes,
            "total": total,
            "page": page,
            "pages": pages
        }
    }


@router.post("/assign-route", response_model=dict)
def assign_route(
    assignment_data: RouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a route to a driver

    Args:
        assignment_data: Route assignment details including routeId, driverId, date, startTime
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Assignment details

    Raises:
        HTTPException: If assignment is not allowed or route is not found
    """
    # Log the incoming request body
    logger.info(f"Assign route request body: {assignment_data}")

    # Use the authenticated user's ID if driverId is not provided
    driver_uuid = assignment_data.driverId if assignment_data.driverId else UUID(current_user_id)
    logger.info(f"Using driver_uuid: {driver_uuid}")
    
    # Check if driver exists
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Driver profile not found"
                }
            }
        )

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

    # Check if driver already has a route assigned for this date
    existing_assignment = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver_uuid,
        RouteAssignment.date == assignment_data.date
    ).first()

    if existing_assignment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "message": "Driver already has a route assigned for this date"
                }
            }
        )

    # Create new route assignment
    new_assignment = RouteAssignment(
        driver_id=driver_uuid,
        route_id=assignment_data.routeId,
        date=assignment_data.date,
        start_time=assignment_data.startTime,
        assigned_by="admin"
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    # Format response to match frontend requirements
    assignment_detail = {
        "_id": str(new_assignment.id),
        "routeId": str(new_assignment.route_id),
        "driverId": str(new_assignment.driver_id),
        "date": new_assignment.date,
        "startTime": new_assignment.start_time.isoformat() if new_assignment.start_time else None,
        "status": new_assignment.status,
        "created_date": new_assignment.assigned_at.isoformat() if new_assignment.assigned_at else None
    }

    return {
        "success": True,
        "data": {
            "assignment": assignment_detail
        }
    }


@router.put("/update-route", response_model=dict)
def update_route(
    update_data: dict,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Update a driver's route assignment

    Args:
        driver_id: The ID of the driver
        update_data: Route update details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        RouteUpdateResponse: Updated assignment details

    Raises:
        HTTPException: If update is not allowed or assignment is not found
    """
    # Check if route exists
    route = db.query(Route).filter(Route.id == update_data.get("routeId")).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Route not found"
                }
            }
        )

    # Check if route assignment exists
    assignment = db.query(RouteAssignment).filter(
        RouteAssignment.route_id == update_data.get("routeId")
    ).first()

    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ASSIGNMENT_NOT_FOUND",
                    "message": "No route assignment found for this date"
                }
            }
        )

    # Update assignment
    assignment.status = update_data.get("status")
    if update_data.get("endTime"):
        assignment.end_time = update_data.get("endTime")
    assignment.updated_at = datetime.utcnow()

    # Update route if distance traveled is provided
    if update_data.get("distanceTraveled"):
        route.total_distance = update_data.get("distanceTraveled")

    db.commit()
    db.refresh(assignment)
    db.refresh(route)

    # Format response to match frontend requirements
    route_detail = {
        "_id": str(route.id),
        "status": assignment.status,
        "end_time": assignment.end_time.isoformat() if assignment.end_time else None,
        "distance_traveled": float(route.total_distance) if route.total_distance else None,
        "notes": update_data.get("notes"),
        "updated_date": route.updated_at.isoformat() if route.updated_at else None
    }

    return {
        "success": True,
        "data": {
            "route": route_detail
        }
    }


@router.get("/{driver_id}/profile", response_model=dict)
def get_driver_profile(
    driver_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get driver profile and type

    Args:
        driver_id: The ID of the driver
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Driver profile details

    Raises:
        HTTPException: If driver profile is not found
    """
    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    print(f"DEBUG: Looking for driver with UUID: {driver_uuid}")

    # Check if there are any drivers in the database
    all_drivers = db.query(Driver).all()
    print(f"DEBUG: Total drivers in database: {len(all_drivers)}")
    if all_drivers:
        print(f"DEBUG: First driver ID: {all_drivers[0].id}, user_id: {all_drivers[0].user_id}")

    # First try to find driver by id, if not found try by user_id
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        print(f"DEBUG: Driver not found by id, trying user_id")
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    print(f"DEBUG: Driver found: {driver}")
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver profile not found"
                }
            }
        )

    # Get user information
    user = db.query(User).filter(User.id == driver.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "USER_NOT_FOUND",
                    "message": "User profile not found"
                }
            }
        )

    # Determine user type
    user_type = "Driver" if driver.is_private == "true" else "Departmental"

    # Format current location
    current_location = {
        "latitude": float(driver.current_latitude) if driver.current_latitude else None,
        "longitude": float(driver.current_longitude) if driver.current_longitude else None,
        "lastUpdate": driver.last_location_update
    }

    # Format response
    return {
        "success": True,
        "data": {
            "driver": {
                "id": str(driver.id),
                "userId": str(driver.user_id),
                "name": user.name,
                "licenseNumber": driver.license_number or "",
                "assignedBusId": str(driver.assigned_bus_id) if driver.assigned_bus_id else None,
                "status": driver.current_status,
                "departmentId": str(driver.department_id) if driver.department_id else None,
                "isPrivate": driver.is_private == "true",
                "vehicleType": driver.vehicle_type,
                "userType": user_type,
                "todayHours": float(driver.today_working_hours) if driver.today_working_hours else 0,
                "yesterdayHours": float(driver.yesterday_working_hours) if driver.yesterday_working_hours else 0,
                "weeklyHours": float(driver.weekly_working_hours) if driver.weekly_working_hours else 0,
                "currentLocation": current_location
            }
        }
    }


@router.post("/{driver_id}/custom-routes", response_model=dict)
def create_custom_route(
    driver_id: str,
    route_data: dict,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a custom route for a driver

    Args:
        driver_id: The ID of the driver
        route_data: Custom route details including fromCity, toCity, viaCities, waypoints
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Created route details

    Raises:
        HTTPException: If driver not found or route creation fails
    """
    # Check if driver exists
    driver_uuid = to_uuid(driver_id)
    # First try to find driver by id, if not found try by user_id
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        driver = db.query(Driver).filter(Driver.user_id == driver_uuid).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "Driver profile not found"
                }
            }
        )

    # Get city information
    from_city = db.query(City).filter(City.id == route_data.get("fromCity")).first()
    if not from_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "From city not found"
                }
            }
        )

    to_city = db.query(City).filter(City.id == route_data.get("toCity")).first()
    if not to_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "message": "To city not found"
                }
            }
        )

    # Get via cities if provided
    via_cities = []
    if route_data.get("viaCities"):
        via_cities = db.query(City).filter(City.id.in_(route_data.get("viaCities"))).all()
        if len(via_cities) != len(route_data.get("viaCities")):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "message": "One or more via cities not found"
                    }
                }
            )

    # Create a new route with type "custom"
    new_route = Route(
        route_name=route_data.get("name"),
        route_code=f"CR-{str(driver_uuid)[:8]}-{random.randint(10000, 99999)}",
        route_type="custom",
        bus_type="Normal",
        from_city_id=from_city.id,
        to_city_id=to_city.id,
        via_cities=json.dumps([str(city.id) for city in via_cities]),
        start_latitude=from_city.latitude or 0,
        start_longitude=from_city.longitude or 0,
        end_latitude=to_city.latitude or 0,
        end_longitude=to_city.longitude or 0,
        waypoints=json.dumps(route_data.get("waypoints", [])),
        status="active",
        created_by=current_user_id
    )

    db.add(new_route)
    db.commit()
    db.refresh(new_route)

    # Format response
    route_detail = {
        "_id": str(new_route.id),
        "name": new_route.route_name,
        "fromCity": {
            "_id": str(from_city.id),
            "name": from_city.name
        },
        "toCity": {
            "_id": str(to_city.id),
            "name": to_city.name
        },
        "viaCities": [
            {
                "_id": str(city.id),
                "name": city.name
            }
            for city in via_cities
        ],
        "waypoints": route_data.get("waypoints", []),
        "created_by": current_user_id,
        "created_date": new_route.created_at.isoformat() if new_route.created_at else None,
        "updated_date": new_route.updated_at.isoformat() if new_route.updated_at else None
    }

    return {
        "success": True,
        "data": {
            "route": route_detail
        }
    }
    