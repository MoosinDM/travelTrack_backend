
"""
Enhanced Department Router with driver tracking, assignment, and dashboard features
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID
import logging

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..schemas.department_enhanced import (
    DriverStatusInfo,
    DepartmentDashboardStats,
    DriversStats,
    BusesStats,
    RoutesStats,
    DriverListFilter,
    DepartmentDriverList,
    BusAssignmentRequest,
    BusAssignmentResponse,
    DriverDetailResponse,
    DepartmentAnalytics,
    DriverStatusBreakdown,
    DriverDetailedInfo,
    DriverStatusDetailsResponse
)
from ..models.department import Department
from ..models.driver import Driver
from ..models.bus import Bus
from ..models.route import Route
from ..models.trip import Trip
from ..models.driver_location import DriverStatus, DriverLocation, DriverTrackingSession
from ..models.route_assignment import RouteAssignment
from ..models.route_schedule import RouteSchedule
from ..models.bus_assignment import BusAssignment
from ..models.user import User

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/{department_id}/dashboard", response_model=DepartmentDashboardStats)
def get_department_dashboard(
    department_id: str,
    query_date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """
    Get department dashboard statistics including:
    - Total number of drivers
    - Active drivers today
    - Drivers on leave
    - Drivers without bus assignment
    - Drivers without route assignment
    - Live tracking drivers
    - Offline drivers
    - Total and active buses
    - Total and active routes
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Use provided date or today's date
    target_date = datetime.strptime(query_date, "%Y-%m-%d").date() if query_date else date.today()

    # Total drivers in department
    total_drivers = db.query(func.count(Driver.id)).filter(
        Driver.department_id == department_id
    ).scalar() or 0

    # Active drivers today (drivers with active tracking sessions or trips today)
    active_drivers_today = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            or_(
                Driver.current_status == 'live',
                Driver.current_status == 'working'
            )
        )
    ).scalar() or 0

    # Drivers on leave (status = 'on_leave')
    drivers_on_leave = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            Driver.current_status == 'on_leave'
        )
    ).scalar() or 0

    # Drivers without bus assignment
    drivers_without_bus = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            or_(
                Driver.assigned_bus_id.is_(None),
                Driver.assigned_bus_id == ''
            )
        )
    ).scalar() or 0

    # Drivers without route assignment for the target date
    target_date_str = target_date.strftime("%Y-%m-%d")
    drivers_with_route = db.query(RouteAssignment.driver_id).filter(
        RouteAssignment.date == target_date_str
    ).distinct().subquery()

    drivers_without_route = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            ~Driver.id.in_(drivers_with_route)
        )
    ).scalar() or 0

    # Live tracking drivers (from DriverStatus table)
    live_tracking_drivers = db.query(func.count(DriverStatus.user_id)).join(Driver).filter(
        and_(
            Driver.department_id == department_id,
            DriverStatus.is_live == True
        )
    ).scalar() or 0

    # Offline drivers (not live and not on leave)
    offline_drivers = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            Driver.current_status == 'offline'
        )
    ).scalar() or 0

    # Total and active buses
    total_buses = db.query(func.count(Bus.id)).filter(
        Bus.department_id == department_id
    ).scalar() or 0

    active_buses = db.query(func.count(Bus.id)).filter(
        and_(
            Bus.department_id == department_id,
            Bus.current_status == 'live'
        )
    ).scalar() or 0

    # Total and active routes
    total_routes = db.query(func.count(Route.id)).filter(
        Route.department_id == department_id
    ).scalar() or 0

    active_routes = db.query(func.count(Route.id)).filter(
        and_(
            Route.department_id == department_id,
            Route.status == 'active'
        )
    ).scalar() or 0

    return DepartmentDashboardStats(
        drivers=DriversStats(
            total=total_drivers,
            active_today=active_drivers_today,
            on_leave=drivers_on_leave,
            without_bus=drivers_without_bus,
            without_route=drivers_without_route,
            live_tracking=live_tracking_drivers,
            offline=offline_drivers
        ),
        buses=BusesStats(
            total=total_buses,
            active=active_buses,
            offline=total_buses - active_buses
        ),
        routes=RoutesStats(
            total=total_routes,
            active=active_routes
        ),
        date=target_date
    )


@router.get("/{department_id}/drivers", response_model=DepartmentDriverList)
def get_department_drivers(
    department_id: str,
    status: Optional[str] = Query(None, description="Filter by driver status: live, offline, on_leave, available"),
    has_bus: Optional[bool] = Query(None, description="Filter by bus assignment"),
    has_route: Optional[bool] = Query(None, description="Filter by route assignment"),
    query_date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format for route filtering"),
    db: Session = Depends(get_db)
):
    """
    Get drivers under a department with optional filtering:
    - All drivers
    - Active drivers
    - Live tracking drivers
    - On leave drivers
    - Available but not assigned any route drivers
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Build base query
    query = db.query(Driver).filter(Driver.department_id == department_id)

    # Apply status filter
    if status:
        query = query.filter(Driver.current_status == status)

    # Apply bus assignment filter
    if has_bus is not None:
        if has_bus:
            query = query.filter(Driver.assigned_bus_id.isnot(None))
        else:
            query = query.filter(Driver.assigned_bus_id.is_(None))

    # Apply route assignment filter
    if has_route is not None and query_date:
        target_date_str = query_date
        if has_route:
            drivers_with_route = db.query(RouteAssignment.driver_id).filter(
                RouteAssignment.date == target_date_str
            ).subquery()
            query = query.filter(Driver.id.in_(drivers_with_route))
        else:
            drivers_with_route = db.query(RouteAssignment.driver_id).filter(
                RouteAssignment.date == target_date_str
            ).subquery()
            query = query.filter(~Driver.id.in_(drivers_with_route))

    # Get filtered drivers
    drivers = query.all()

    # Get total count (before filtering)
    total_count = db.query(func.count(Driver.id)).filter(
        Driver.department_id == department_id
    ).scalar() or 0

    # Build driver status info list
    drivers_info = []
    for driver in drivers:
        # Get user information
        user = db.query(User).filter(User.id == driver.user_id).first()
        driver_name = user.name if user else "Unknown"

        # Determine driver status
        driver_status = driver.current_status

        # Get current location if live
        current_location = None
        if driver_status == 'live':
            driver_status_record = db.query(DriverStatus).filter(
                DriverStatus.driver_id == driver.id
            ).first()
            if driver_status_record and driver_status_record.last_location_id:
                location = db.query(DriverLocation).filter(
                    DriverLocation.id == driver_status_record.last_location_id
                ).first()
                if location:
                    current_location = {
                        "latitude": float(location.latitude),
                        "longitude": float(location.longitude),
                        "timestamp": location.timestamp.isoformat() if location.timestamp else None
                    }

        # Get current route assignment
        current_route = None
        today_date_str = date.today().strftime("%Y-%m-%d")
        route_assignment = db.query(RouteAssignment).filter(
            and_(
                RouteAssignment.driver_id == driver.id,
                RouteAssignment.date == today_date_str
            )
        ).first()

        if route_assignment:
            route = db.query(Route).filter(Route.id == route_assignment.route_id).first()
            if route:
                current_route = {
                    "id": str(route.id),
                    "name": route.route_name,
                    "code": route.route_code,
                    "type": route.route_type
                }

        # Get current schedule
        current_schedule = None
        if route_assignment:
            schedule = db.query(RouteSchedule).filter(
                and_(
                    RouteSchedule.route_id == route_assignment.route_id,
                    RouteSchedule.date == today_date_str
                )
            ).first()
            if schedule:
                current_schedule = {
                    "id": str(schedule.id),
                    "date": schedule.date,
                    "status": schedule.status
                }

        # Get assigned bus
        assigned_bus = None
        if driver.assigned_bus_id:
            bus = db.query(Bus).filter(Bus.id == driver.assigned_bus_id).first()
            if bus:
                assigned_bus = {
                    "id": str(bus.id),
                    "bus_number": bus.bus_number,
                    "capacity": bus.capacity
                }

        # Get last update time
        last_update = None
        driver_status_record = db.query(DriverStatus).filter(
            DriverStatus.driver_id == driver.id
        ).first()
        if driver_status_record:
            last_update = driver_status_record.last_update

        drivers_info.append(DriverStatusInfo(
            driver_id=driver.id,
            driver_name=driver_name,
            status=driver_status,
            current_location=current_location,
            current_route=current_route,
            current_schedule=current_schedule,
            assigned_bus=assigned_bus,
            last_update=last_update
        ))

    # Build filter info
    filters_applied = DriverListFilter(
        status=status,
        has_bus=has_bus,
        has_route=has_route,
        date=query_date
    )

    return DepartmentDriverList(
        department_id=UUID(department_id),
        total_count=total_count,
        filtered_count=len(drivers),
        drivers=drivers_info,
        filters_applied=filters_applied
    )


@router.get("/{department_id}/drivers/{driver_id}/details", response_model=DriverDetailResponse)
def get_driver_details(
    department_id: str,
    driver_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific driver including:
    - Basic information
    - Current location (if live)
    - Current route details
    - Current schedule details
    - Assigned bus details
    - Bus assignment history
    - Route assignments
    - Statistics (trips, distance, hours)
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Get driver
    driver = db.query(Driver).filter(
        and_(Driver.id == driver_id, Driver.department_id == department_id)
    ).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found in this department"
        )

    # Get user information
    user = db.query(User).filter(User.id == driver.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get current location if live
    current_location = None
    if driver.current_status == 'live':
        driver_status_record = db.query(DriverStatus).filter(
            DriverStatus.driver_id == driver.id
        ).first()
        if driver_status_record and driver_status_record.last_location_id:
            location = db.query(DriverLocation).filter(
                DriverLocation.id == driver_status_record.last_location_id
            ).first()
            if location:
                current_location = {
                    "latitude": float(location.latitude),
                    "longitude": float(location.longitude),
                    "timestamp": location.timestamp.isoformat() if location.timestamp else None,
                    "speed": float(location.speed) if location.speed else None,
                    "heading": float(location.heading) if location.heading else None
                }

    # Get current route assignment
    current_route = None
    today_date_str = date.today().strftime("%Y-%m-%d")
    route_assignment = db.query(RouteAssignment).filter(
        and_(
            RouteAssignment.driver_id == driver.id,
            RouteAssignment.date == today_date_str
        )
    ).first()

    if route_assignment:
        route = db.query(Route).filter(Route.id == route_assignment.route_id).first()
        if route:
            current_route = {
                "id": str(route.id),
                "name": route.route_name,
                "code": route.route_code,
                "type": route.route_type,
                "bus_type": route.bus_type,
                "start_latitude": float(route.start_latitude) if route.start_latitude else None,
                "start_longitude": float(route.start_longitude) if route.start_longitude else None,
                "end_latitude": float(route.end_latitude) if route.end_latitude else None,
                "end_longitude": float(route.end_longitude) if route.end_longitude else None,
                "total_distance": float(route.total_distance) if route.total_distance else None,
                "estimated_duration": route.estimated_duration
            }

    # Get current schedule
    current_schedule = None
    if route_assignment:
        schedule = db.query(RouteSchedule).filter(
            and_(
                RouteSchedule.route_id == route_assignment.route_id,
                RouteSchedule.date == today_date_str
            )
        ).first()
        if schedule:
            import json
            current_schedule = {
                "id": str(schedule.id),
                "date": schedule.date,
                "departure_times": json.loads(schedule.departure_times) if schedule.departure_times else [],
                "status": schedule.status
            }

    # Get assigned bus
    assigned_bus = None
    if driver.assigned_bus_id:
        bus = db.query(Bus).filter(Bus.id == driver.assigned_bus_id).first()
        if bus:
            assigned_bus = {
                "id": str(bus.id),
                "bus_number": bus.bus_number,
                "capacity": bus.capacity,
                "current_status": bus.current_status
            }

    # Get route assignments (last 7 days)
    from datetime import timedelta
    seven_days_ago = (date.today() - timedelta(days=7)).strftime("%Y-%m-%d")
    route_assignments = db.query(RouteAssignment).filter(
        and_(
            RouteAssignment.driver_id == driver.id,
            RouteAssignment.date >= seven_days_ago
        )
    ).all()

    route_assignments_list = []
    for assignment in route_assignments:
        route = db.query(Route).filter(Route.id == assignment.route_id).first()
        if route:
            route_assignments_list.append({
                "id": str(assignment.id),
                "route_id": str(assignment.route_id),
                "route_name": route.route_name,
                "date": assignment.date,
                "start_time": assignment.start_time.isoformat() if assignment.start_time else None,
                "status": assignment.status,
                "bus_type": assignment.bus_type
            })

    # Get bus assignments
    bus_assignments = db.query(BusAssignment).filter(
        and_(
            BusAssignment.driver_id == driver.id,
            BusAssignment.department_id == department_id
        )
    ).order_by(BusAssignment.created_at.desc()).all()

    bus_assignments_list = []
    for assignment in bus_assignments:
        bus = db.query(Bus).filter(Bus.id == assignment.bus_id).first()
        if bus:
            bus_assignments_list.append(BusAssignmentResponse(
                id=assignment.id,
                driver_id=assignment.driver_id,
                bus_id=assignment.bus_id,
                bus_number=bus.bus_number,
                driver_name=user.name if user else "Unknown",
                start_date=assignment.start_date,
                end_date=assignment.end_date,
                notes=assignment.notes,
                status=assignment.status,
                created_at=assignment.created_at
            ))

    # Get statistics
    total_trips = db.query(func.count(Trip.id)).filter(Trip.driver_id == driver.id).scalar() or 0
    completed_trips = db.query(func.count(Trip.id)).filter(
        and_(Trip.driver_id == driver.id, Trip.status == 'completed')
    ).scalar() or 0
    cancelled_trips = db.query(func.count(Trip.id)).filter(
        and_(Trip.driver_id == driver.id, Trip.status == 'cancelled')
    ).scalar() or 0
    total_distance = db.query(func.sum(Trip.total_distance)).filter(
        and_(Trip.driver_id == driver.id, Trip.total_distance.isnot(None))
    ).scalar() or 0.0
    total_hours = float(driver.weekly_working_hours or 0)

    return DriverDetailResponse(
        driver_id=driver.id,
        name=user.name,
        email=user.email,
        phone=user.phone,
        license_number=driver.license_number,
        department_id=UUID(department_id),
        department_name=department.department_name,
        status=driver.current_status,
        current_location=current_location,
        current_route=current_route,
        current_schedule=current_schedule,
        assigned_bus=assigned_bus,
        bus_assignments=bus_assignments_list,
        route_assignments=route_assignments_list,
        total_trips=total_trips,
        completed_trips=completed_trips,
        cancelled_trips=cancelled_trips,
        total_distance=float(total_distance),
        total_hours=total_hours
    )


@router.get("/{department_id}/analytics", response_model=DepartmentAnalytics)
def get_department_analytics(
    department_id: str,
    period_start: str = Query(..., description="Start date in YYYY-MM-DD format"),
    period_end: str = Query(..., description="End date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """
    Get department analytics for a specific period including:
    - Driver utilization rate
    - Average trips per driver
    - Average hours per driver
    - Bus utilization rate
    - Average trips per bus
    - Most/least used routes
    - On-time performance
    - Average trip duration
    - Total distance covered
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Parse dates
    start_date = datetime.strptime(period_start, "%Y-%m-%d").date()
    end_date = datetime.strptime(period_end, "%Y-%m-%d").date()

    # Get total drivers and buses
    total_drivers = db.query(func.count(Driver.id)).filter(
        Driver.department_id == department_id
    ).scalar() or 0

    total_buses = db.query(func.count(Bus.id)).filter(
        Bus.department_id == department_id
    ).scalar() or 0

    # Calculate driver utilization rate (active drivers / total drivers)
    active_drivers = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.department_id == department_id,
            Driver.current_status.in_(['live', 'working'])
        )
    ).scalar() or 0

    driver_utilization_rate = (active_drivers / total_drivers) if total_drivers > 0 else 0.0

    # Calculate average trips per driver
    total_trips = db.query(func.count(Trip.id)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date
        )
    ).scalar() or 0

    average_trips_per_driver = (total_trips / total_drivers) if total_drivers > 0 else 0.0

    # Calculate average hours per driver
    total_hours = db.query(func.sum(Driver.weekly_working_hours)).filter(
        Driver.department_id == department_id
    ).scalar() or 0.0

    average_hours_per_driver = (total_hours / total_drivers) if total_drivers > 0 else 0.0

    # Calculate bus utilization rate (active buses / total buses)
    active_buses = db.query(func.count(Bus.id)).filter(
        and_(
            Bus.department_id == department_id,
            Bus.current_status == 'live'
        )
    ).scalar() or 0

    bus_utilization_rate = (active_buses / total_buses) if total_buses > 0 else 0.0

    # Calculate average trips per bus
    average_trips_per_bus = (total_trips / total_buses) if total_buses > 0 else 0.0

    # Get most used routes
    most_used_routes = db.query(
        Route.id,
        Route.route_name,
        func.count(Trip.id).label('trip_count')
    ).join(Trip).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date
        )
    ).group_by(Route.id, Route.route_name).order_by(
        func.count(Trip.id).desc()
    ).limit(5).all()

    most_used_routes_list = [
        {
            "id": str(route.id),
            "name": route.route_name,
            "trip_count": route.trip_count
        }
        for route in most_used_routes
    ]

    # Get least used routes
    least_used_routes = db.query(
        Route.id,
        Route.route_name,
        func.count(Trip.id).label('trip_count')
    ).join(Trip).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date
        )
    ).group_by(Route.id, Route.route_name).order_by(
        func.count(Trip.id).asc()
    ).limit(5).all()

    least_used_routes_list = [
        {
            "id": str(route.id),
            "name": route.route_name,
            "trip_count": route.trip_count
        }
        for route in least_used_routes
    ]

    # Calculate on-time performance (completed trips / total trips)
    completed_trips = db.query(func.count(Trip.id)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date,
            Trip.status == 'completed'
        )
    ).scalar() or 0

    on_time_performance = (completed_trips / total_trips) if total_trips > 0 else 0.0

    # Calculate average trip duration
    avg_trip_duration = db.query(func.avg(Trip.total_duration)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date,
            Trip.total_duration.isnot(None)
        )
    ).scalar() or 0.0

    # Calculate total distance covered
    total_distance_covered = db.query(func.sum(Trip.total_distance)).join(Bus).filter(
        and_(
            Bus.department_id == department_id,
            Trip.date >= start_date,
            Trip.date <= end_date,
            Trip.total_distance.isnot(None)
        )
    ).scalar() or 0.0

    return DepartmentAnalytics(
        department_id=UUID(department_id),
        period_start=start_date,
        period_end=end_date,
        driver_utilization_rate=driver_utilization_rate,
        average_trips_per_driver=average_trips_per_driver,
        average_hours_per_driver=average_hours_per_driver,
        bus_utilization_rate=bus_utilization_rate,
        average_trips_per_bus=average_trips_per_bus,
        most_used_routes=most_used_routes_list,
        least_used_routes=least_used_routes_list,
        on_time_performance=on_time_performance,
        average_trip_duration=float(avg_trip_duration),
        total_distance_covered=float(total_distance_covered)
    )


@router.get("/{department_id}/drivers/status-details", response_model=DriverStatusDetailsResponse)
def get_driver_status_details(
    department_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about online/live and offline drivers in a department.
    Returns:
    - Total count of drivers
    - Count and percentage of online/live drivers
    - Count and percentage of offline drivers
    - Detailed information for each online driver (name, email, phone, current location, assigned bus, last update, current route)
    - Detailed information for each offline driver (name, email, phone, assigned bus, last update)
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Get all drivers in the department
    drivers = db.query(Driver).filter(Driver.department_id == department_id).all()
    total_drivers = len(drivers)

    # Separate drivers into online and offline
    online_drivers = []
    offline_drivers = []

    for driver in drivers:
        # Get user information
        user = db.query(User).filter(User.id == driver.user_id).first()
        if not user:
            continue

        # Get driver status from DriverStatus table
        driver_status_record = db.query(DriverStatus).filter(
            DriverStatus.driver_id == driver.id
        ).first()

        # Determine if driver is online/live
        is_online = False
        if driver_status_record and driver_status_record.is_live:
            is_online = True
        elif driver.current_status == 'live' or driver.current_status == 'working':
            is_online = True

        # Get current location if available
        current_location = None
        if driver_status_record and driver_status_record.last_location_id:
            location = db.query(DriverLocation).filter(
                DriverLocation.id == driver_status_record.last_location_id
            ).first()
            if location:
                current_location = {
                    "latitude": float(location.latitude),
                    "longitude": float(location.longitude),
                    "timestamp": location.timestamp.isoformat() if location.timestamp else None,
                    "speed": float(location.speed) if location.speed else None,
                    "heading": float(location.heading) if location.heading else None
                }

        # Get assigned bus
        assigned_bus = None
        if driver.assigned_bus_id:
            bus = db.query(Bus).filter(Bus.id == driver.assigned_bus_id).first()
            if bus:
                assigned_bus = {
                    "id": str(bus.id),
                    "bus_number": bus.bus_number,
                    "capacity": bus.capacity,
                    "current_status": bus.current_status
                }

        # Get current route assignment
        current_route = None
        today_date_str = date.today().strftime("%Y-%m-%d")
        route_assignment = db.query(RouteAssignment).filter(
            and_(
                RouteAssignment.driver_id == driver.id,
                RouteAssignment.date == today_date_str
            )
        ).first()

        if route_assignment:
            route = db.query(Route).filter(Route.id == route_assignment.route_id).first()
            if route:
                current_route = {
                    "id": str(route.id),
                    "name": route.route_name,
                    "code": route.route_code,
                    "type": route.route_type
                }

        # Get last update time
        last_update = None
        if driver_status_record:
            last_update = driver_status_record.last_update
        elif driver.last_location_update:
            last_update = driver.last_location_update

        # Create driver detailed info
        driver_info = DriverDetailedInfo(
            driver_id=driver.id,
            driver_name=user.name,
            email=user.email,
            phone=user.phone,
            status=driver.current_status,
            current_location=current_location,
            assigned_bus=assigned_bus,
            last_update=last_update,
            current_route=current_route
        )

        # Add to appropriate list
        if is_online:
            online_drivers.append(driver_info)
        else:
            offline_drivers.append(driver_info)

    # Calculate counts and percentages
    online_count = len(online_drivers)
    offline_count = len(offline_drivers)
    online_percentage = (online_count / total_drivers * 100) if total_drivers > 0 else 0.0
    offline_percentage = (offline_count / total_drivers * 100) if total_drivers > 0 else 0.0

    # Create breakdown
    breakdown = DriverStatusBreakdown(
        total_drivers=total_drivers,
        online_count=online_count,
        offline_count=offline_count,
        online_percentage=online_percentage,
        offline_percentage=offline_percentage
    )

    return DriverStatusDetailsResponse(
        department_id=UUID(department_id),
        department_name=department.department_name,
        breakdown=breakdown,
        online_drivers=online_drivers,
        offline_drivers=offline_drivers
    )


@router.post("/{department_id}/drivers/{driver_id}/assign-bus", response_model=BusAssignmentResponse)
def assign_bus_to_driver(
    department_id: str,
    driver_id: str,
    assignment_data: BusAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a bus to a driver for a specific period.
    Admin can assign bus to driver for:
    - Single day (start_date == end_date)
    - Multiple days (start_date < end_date)
    - Indefinite period (end_date is None)
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Validate driver exists and belongs to department
    driver = db.query(Driver).filter(
        and_(Driver.id == driver_id, Driver.department_id == department_id)
    ).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found in this department"
        )

    # Validate bus exists and belongs to department
    bus = db.query(Bus).filter(
        and_(Bus.id == assignment_data.bus_id, Bus.department_id == department_id)
    ).first()

    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found in this department"
        )

    # Check for overlapping assignments
    today = date.today()
    overlapping_assignments = db.query(BusAssignment).filter(
        and_(
            BusAssignment.driver_id == driver_id,
            BusAssignment.status == "active",
            BusAssignment.end_date.is_(None) | (BusAssignment.end_date >= today)
        )
    ).all()

    if overlapping_assignments:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Driver already has an active bus assignment"
        )

    # Create new bus assignment
    new_assignment = BusAssignment(
        driver_id=driver.id,
        bus_id=bus.id,
        department_id=department.id,
        start_date=assignment_data.start_date,
        end_date=assignment_data.end_date,
        notes=assignment_data.notes,
        assigned_by=UUID(current_user_id),
        status="active"
    )

    # Update driver's assigned bus
    driver.assigned_bus_id = bus.id
    
    # Update bus's driver_id
    bus.driver_id = driver.id

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)
    db.refresh(driver)
    db.refresh(bus)

    # Get user information for driver name
    user = db.query(User).filter(User.id == driver.user_id).first()
    driver_name = user.name if user else "Unknown"

    return BusAssignmentResponse(
        id=new_assignment.id,
        driver_id=driver.id,
        bus_id=bus.id,
        bus_number=bus.bus_number,
        driver_name=driver_name,
        start_date=assignment_data.start_date,
        end_date=assignment_data.end_date,
        notes=assignment_data.notes,
        status="active",
        created_at=new_assignment.created_at
    )


@router.delete("/{department_id}/drivers/{driver_id}/unassign-bus")
def unassign_bus_from_driver(
    department_id: str,
    driver_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Remove bus assignment from a driver.
    This sets the driver's assigned_bus_id to None and the bus's driver_id to None.
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Validate driver exists and belongs to department
    driver = db.query(Driver).filter(
        and_(Driver.id == driver_id, Driver.department_id == department_id)
    ).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found in this department"
        )

    # Get active bus assignment
    active_assignment = db.query(BusAssignment).filter(
        and_(
            BusAssignment.driver_id == driver_id,
            BusAssignment.department_id == department_id,
            BusAssignment.status == "active"
        )
    ).first()

    if not active_assignment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active bus assignment found for this driver"
        )

    # Get assigned bus
    bus = db.query(Bus).filter(Bus.id == active_assignment.bus_id).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assigned bus not found"
        )

    # Cancel the assignment
    active_assignment.status = "cancelled"
    active_assignment.cancelled_at = datetime.utcnow()
    active_assignment.cancelled_by = UUID(current_user_id)
    active_assignment.cancel_reason = "Unassigned by department admin"

    # Update driver and bus records
    driver.assigned_bus_id = None
    bus.driver_id = None

    db.commit()

    return {"message": "Bus unassigned successfully"}


@router.get("/{department_id}/drivers/{driver_id}/bus-assignments", response_model=List[BusAssignmentResponse])
def get_driver_bus_assignments(
    department_id: str,
    driver_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all bus assignments for a driver including active, expired, and cancelled assignments.
    """
    # Validate department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Validate driver exists and belongs to department
    driver = db.query(Driver).filter(
        and_(Driver.id == driver_id, Driver.department_id == department_id)
    ).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found in this department"
        )

    # Get all bus assignments for this driver
    assignments = db.query(BusAssignment).filter(
        and_(
            BusAssignment.driver_id == driver_id,
            BusAssignment.department_id == department_id
        )
    ).order_by(BusAssignment.created_at.desc()).all()

    # Build response list
    assignments_list = []
    for assignment in assignments:
        bus = db.query(Bus).filter(Bus.id == assignment.bus_id).first()
        if bus:
            user = db.query(User).filter(User.id == driver.user_id).first()
            driver_name = user.name if user else "Unknown"

            assignments_list.append(BusAssignmentResponse(
                id=assignment.id,
                driver_id=assignment.driver_id,
                bus_id=assignment.bus_id,
                bus_number=bus.bus_number,
                driver_name=driver_name,
                start_date=assignment.start_date,
                end_date=assignment.end_date,
                notes=assignment.notes,
                status=assignment.status,
                created_at=assignment.created_at
            ))

    return assignments_list
