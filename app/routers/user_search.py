
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import text
from typing import Optional, List
from datetime import datetime, date, timedelta
from uuid import UUID
import json
import logging

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..models.route import Route
from ..models.city import City
from ..models.route_schedule import RouteSchedule
from ..models.route_assignment import RouteAssignment
from ..models.driver import Driver
from ..models.bus import Bus
from ..models.trip import Trip
from ..models.user import User
from ..schemas.user_search import (
    TransportSearchRequest,
    AvailableTransport,
    CityBrief,
    DepartureTimeInfo,
    DriverBrief,
    BusBrief,
    CitySearchSuggestion,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/cities/suggestions", response_model=dict)
def get_city_suggestions(
    search: str = Query(..., min_length=1, description="Search term for city name"),
    limit: int = Query(default=10, ge=1, le=50, description="Maximum number of results"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get city suggestions for autocomplete search.
    Users can type a city name and get matching suggestions.
    """
    try:
        search_term = f"%{search}%"
        cities = db.query(City).filter(
            City.name.ilike(search_term)
        ).order_by(City.name).limit(limit).all()

        suggestions = []
        for city in cities:
            suggestions.append({
                "id": str(city.id),
                "name": city.name,
                "district": city.district,
                "taluka": city.taluka,
                "latitude": float(city.latitude) if city.latitude else None,
                "longitude": float(city.longitude) if city.longitude else None,
            })

        return {
            "success": True,
            "data": {
                "suggestions": suggestions,
                "total": len(suggestions)
            },
            "message": "City suggestions retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching city suggestions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch city suggestions: {str(e)}"
        )


@router.get("/popular-routes", response_model=dict)
def get_popular_routes(
    limit: int = Query(default=10, ge=1, le=50, description="Maximum number of results"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get popular routes (most frequently used from-to city combinations).
    Useful for showing quick search options on the home screen.
    """
    try:
        # Get active routes with city information
        routes = db.query(Route).filter(
            Route.status == 'active',
            Route.from_city_id.isnot(None),
            Route.to_city_id.isnot(None)
        ).options(
            joinedload(Route.from_city),
            joinedload(Route.to_city)
        ).limit(limit).all()

        popular_routes = []
        for route in routes:
            from_city = route.from_city
            to_city = route.to_city

            popular_routes.append({
                "route_id": str(route.id),
                "route_name": route.route_name,
                "route_code": route.route_code,
                "from_city": {
                    "id": str(from_city.id),
                    "name": from_city.name,
                    "district": from_city.district,
                    "latitude": float(from_city.latitude) if from_city.latitude else None,
                    "longitude": float(from_city.longitude) if from_city.longitude else None,
                } if from_city else None,
                "to_city": {
                    "id": str(to_city.id),
                    "name": to_city.name,
                    "district": to_city.district,
                    "latitude": float(to_city.latitude) if to_city.latitude else None,
                    "longitude": float(to_city.longitude) if to_city.longitude else None,
                } if to_city else None,
                "total_distance": float(route.total_distance) if route.total_distance else None,
                "estimated_duration": route.estimated_duration,
                "bus_type": route.bus_type,
                "route_type": route.route_type,
            })

        return {
            "success": True,
            "data": {
                "popular_routes": popular_routes,
                "total": len(popular_routes)
            },
            "message": "Popular routes retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching popular routes: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch popular routes: {str(e)}"
        )


@router.post("/search", response_model=dict)
def search_transports(
    search_request: TransportSearchRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Search for available transports between two cities on a specific date.

    This is the main search endpoint for normal users:
    - User selects "From City" and "To City" and a travel date
    - Returns all matching routes with schedules, departure times, driver info, bus info
    - Includes via cities and available seats info
    """
    try:
        # Validate travel_date format
        try:
            travel_date_parsed = datetime.strptime(search_request.travel_date, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid travel_date format. Use YYYY-MM-DD."
            )

        # Validate that from_city and to_city exist
        from_city = db.query(City).filter(City.id == search_request.from_city_id).first()
        if not from_city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="From city not found"
            )

        to_city = db.query(City).filter(City.id == search_request.to_city_id).first()
        if not to_city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="To city not found"
            )

        if search_request.from_city_id == search_request.to_city_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="From city and To city cannot be the same"
            )

        # Find routes that match from_city and to_city
        # Direct routes: from_city_id matches AND to_city_id matches
        direct_routes = db.query(Route).filter(
            Route.from_city_id == search_request.from_city_id,
            Route.to_city_id == search_request.to_city_id,
            Route.status == 'active'
        ).all()

        # Also find routes where from/to cities are in via_cities
        # This handles routes that pass through the requested cities
        all_active_routes = db.query(Route).filter(
            Route.status == 'active',
            Route.from_city_id.isnot(None),
            Route.to_city_id.isnot(None)
        ).all()

        via_routes = []
        for route in all_active_routes:
            if route in direct_routes:
                continue
            # Check if from_city and to_city are in the route's via_cities
            via_city_ids = _parse_via_cities(route.via_cities)
            from_city_id_str = str(search_request.from_city_id)
            to_city_id_str = str(search_request.to_city_id)

            # Case 1: Route starts at from_city and to_city is in via_cities
            if (str(route.from_city_id) == from_city_id_str and
                    to_city_id_str in via_city_ids):
                via_routes.append(route)
            # Case 2: Route ends at to_city and from_city is in via_cities
            elif (str(route.to_city_id) == to_city_id_str and
                  from_city_id_str in via_city_ids):
                via_routes.append(route)
            # Case 3: Both cities are in via_cities (in correct order)
            elif (from_city_id_str in via_city_ids and
                  to_city_id_str in via_city_ids):
                from_idx = via_city_ids.index(from_city_id_str)
                to_idx = via_city_ids.index(to_city_id_str)
                if from_idx < to_idx:
                    via_routes.append(route)

        # Combine all matching routes
        matching_routes = direct_routes + via_routes

        if not matching_routes:
            return {
                "success": True,
                "data": {
                    "transports": [],
                    "total": 0,
                    "from_city": _format_city_brief(from_city),
                    "to_city": _format_city_brief(to_city),
                    "travel_date": search_request.travel_date
                },
                "message": "No transports found for the given search criteria"
            }

        print(f"Length Routes found: {len(matching_routes)}")  # Debugging log
        print(f"Routes found: {matching_routes}")  # Debugging log

        # Build transport results
        transports = []
        for route in matching_routes:
            transport = _build_transport_info(
                route=route,
                travel_date=search_request.travel_date,
                travel_date_parsed=travel_date_parsed,
                db=db
            )
            if transport:
                transports.append(transport)

        # Sort transports: direct routes first, then by departure time
        transports.sort(key=lambda t: (
            0 if t.get("is_direct") else 1,
            # t.get("earliest_departure", "99:99")
            t.get("earliest_departure") or "99:99"
        ))

        print(f"Found Routes: {transports}")  # Debugging log

        return {
            "success": True,
            "data": {
                "transports": transports,
                "total": len(transports),
                "from_city": _format_city_brief(from_city),
                "to_city": _format_city_brief(to_city),
                "travel_date": search_request.travel_date
            },
            "message": f"Found {len(transports)} available transport(s)"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching transports: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search transports: {str(e)}"
        )


@router.get("/route-details/{route_id}", response_model=dict)
def get_route_details_for_user(
    route_id: str,
    travel_date: str = Query(..., description="Travel date in YYYY-MM-DD format"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific route for a given date.
    Includes full schedule, all stops, driver info, bus info, and live tracking status.
    """
    try:
        # Validate date
        try:
            travel_date_parsed = datetime.strptime(travel_date, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid travel_date format. Use YYYY-MM-DD."
            )

        route = db.query(Route).filter(Route.id == route_id).first()
        if not route:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Route not found"
            )

        # Build detailed route info
        from_city = db.query(City).filter(City.id == route.from_city_id).first() if route.from_city_id else None
        to_city = db.query(City).filter(City.id == route.to_city_id).first() if route.to_city_id else None

        # Parse via cities
        via_city_ids = _parse_via_cities(route.via_cities)
        via_cities = []
        for city_id_str in via_city_ids:
            try:
                city = db.query(City).filter(City.id == city_id_str).first()
                if city:
                    via_cities.append(_format_city_brief(city))
            except Exception:
                continue

        # Get schedules for this route on the given date
        schedules = db.query(RouteSchedule).filter(
            RouteSchedule.route_id == route.id,
            RouteSchedule.date == travel_date,
            RouteSchedule.status == 'active'
        ).all()

        # Build departure info grouped by city
        departure_info = []
        for schedule in schedules:
            city = db.query(City).filter(City.id == schedule.city_id).first()
            departure_times = _parse_departure_times(schedule.departure_times)
            departure_info.append({
                "city_id": str(schedule.city_id),
                "city_name": city.name if city else "Unknown",
                "city_type": schedule.city_type,
                "departure_times": departure_times,
                "schedule_id": str(schedule.id),
            })

        # Get route assignments for this date
        assignments = db.query(RouteAssignment).filter(
            RouteAssignment.route_id == route.id,
            RouteAssignment.date == travel_date,
            RouteAssignment.status.in_(['assigned', 'updated'])
        ).all()

        # Get driver and bus info from assignments
        assigned_drivers = []
        assigned_buses = []
        for assignment in assignments:
            if assignment.driver_id:
                driver = db.query(Driver).filter(Driver.id == assignment.driver_id).first()
                if driver:
                    driver_user = db.query(User).filter(User.id == driver.user_id).first()
                    assigned_drivers.append({
                        "id": str(driver.id),
                        "name": driver_user.name if driver_user else "Unknown",
                        "phone": driver_user.phone if driver_user else None,
                        "vehicle_type": driver.vehicle_type,
                        "is_private": driver.is_private == 'true',
                        "current_status": driver.current_status,
                        "bus_type": assignment.bus_type,
                        "assigned_by": assignment.assigned_by,
                    })
                # Added live status check for driver on 06-06-2026 by Mosin
                if driver.user_id:
                    status = db.execute(
                        text("SELECT is_live FROM driver_status WHERE user_id = :user_id"),
                        {"user_id": driver.user_id}
                    ).first()
                    if status and status[0] is True:
                        assigned_drivers[-1]["current_status"] = "online"

            # Find bus assigned to this driver
            if assignment.driver_id:
                bus = db.query(Bus).filter(Bus.driver_id == assignment.driver_id).first()
                if bus:
                    # Check for trips on this date to get passenger count
                    trip = db.query(Trip).filter(
                        Trip.bus_id == bus.id,
                        Trip.date == travel_date_parsed,
                        Trip.route_id == route.id
                    ).first()

                    available_seats = bus.capacity
                    if trip and trip.passenger_count:
                        available_seats = bus.capacity - trip.passenger_count

                    assigned_buses.append({
                        "id": str(bus.id),
                        "bus_number": bus.bus_number,
                        "capacity": bus.capacity,
                        "current_status": bus.current_status,
                        "available_seats": max(0, available_seats),
                        "trip_status": trip.status if trip else None,
                    })

        # Parse waypoints
        waypoints = _parse_waypoints(route.waypoints)

        return {
            "success": True,
            "data": {
                "route": {
                    "id": str(route.id),
                    "route_name": route.route_name,
                    "route_code": route.route_code,
                    "route_type": route.route_type,
                    "bus_type": route.bus_type,
                    "from_city": _format_city_brief(from_city) if from_city else None,
                    "to_city": _format_city_brief(to_city) if to_city else None,
                    "via_cities": via_cities,
                    "start_latitude": float(route.start_latitude) if route.start_latitude else None,
                    "start_longitude": float(route.start_longitude) if route.start_longitude else None,
                    "end_latitude": float(route.end_latitude) if route.end_latitude else None,
                    "end_longitude": float(route.end_longitude) if route.end_longitude else None,
                    "waypoints": waypoints,
                    "total_distance": float(route.total_distance) if route.total_distance else None,
                    "estimated_duration": route.estimated_duration,
                    "status": route.status,
                },
                "departure_info": departure_info,
                "drivers": assigned_drivers,
                "buses": assigned_buses,
                "travel_date": travel_date,
            },
            "message": "Route details retrieved successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching route details: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch route details: {str(e)}"
        )


@router.get("/recent-searches", response_model=dict)
def get_recent_searches(
    limit: int = Query(default=5, ge=1, le=20, description="Maximum number of results"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get recent search history for the current user.
    Returns the user's recent from-to city search combinations.
    Note: This is a placeholder that returns popular routes as suggestions.
    For full functionality, a search_history table would need to be created.
    """
    try:
        # Since we don't have a search_history table, return popular routes as suggestions
        routes = db.query(Route).filter(
            Route.status == 'active',
            Route.from_city_id.isnot(None),
            Route.to_city_id.isnot(None)
        ).options(
            joinedload(Route.from_city),
            joinedload(Route.to_city)
        ).limit(limit).all()

        recent = []
        for route in routes:
            from_city = route.from_city
            to_city = route.to_city
            recent.append({
                "from_city": _format_city_brief(from_city) if from_city else None,
                "to_city": _format_city_brief(to_city) if to_city else None,
                "route_name": route.route_name,
                "route_code": route.route_code,
            })

        return {
            "success": True,
            "data": {
                "recent_searches": recent,
                "total": len(recent)
            },
            "message": "Recent searches retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching recent searches: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch recent searches: {str(e)}"
        )


# ============ Helper Functions ============

def _parse_via_cities(via_cities_str: str) -> List[str]:
    """Parse via_cities JSON text field into a list of city ID strings"""
    if not via_cities_str:
        return []
    try:
        if isinstance(via_cities_str, str):
            parsed = json.loads(via_cities_str)
            if isinstance(parsed, list):
                return [str(cid) for cid in parsed]
    except (json.JSONDecodeError, TypeError):
        pass
    return []


def _parse_departure_times(departure_times_str: str) -> List[str]:
    """Parse departure_times JSON text field into a list of time strings"""
    if not departure_times_str:
        return []
    try:
        if isinstance(departure_times_str, str):
            parsed = json.loads(departure_times_str)
            if isinstance(parsed, list):
                return parsed
    except (json.JSONDecodeError, TypeError):
        pass
    return []


def _parse_waypoints(waypoints_str: str) -> List[dict]:
    """Parse waypoints JSON text field into a list of waypoint dicts"""
    if not waypoints_str:
        return []
    try:
        if isinstance(waypoints_str, str):
            parsed = json.loads(waypoints_str)
            if isinstance(parsed, list):
                return parsed
    except (json.JSONDecodeError, TypeError):
        pass
    return []


def _format_city_brief(city: City) -> dict:
    """Format a City model into a brief dict for API responses"""
    return {
        "id": str(city.id),
        "name": city.name,
        "district": city.district,
        "taluka": city.taluka,
        "latitude": float(city.latitude) if city.latitude else None,
        "longitude": float(city.longitude) if city.longitude else None,
    }


def _build_transport_info(
    route: Route,
    travel_date: str,
    travel_date_parsed: date,
    db: Session
) -> dict:
    """Build a full transport info dict for a route on a given date"""

    from_city = db.query(City).filter(City.id == route.from_city_id).first() if route.from_city_id else None
    to_city = db.query(City).filter(City.id == route.to_city_id).first() if route.to_city_id else None

    # Parse via cities
    via_city_ids = _parse_via_cities(route.via_cities)
    via_cities = []
    for city_id_str in via_city_ids:
        try:
            city = db.query(City).filter(City.id == city_id_str).first()
            if city:
                via_cities.append(_format_city_brief(city))
        except Exception:
            continue

    # Get schedules for this route on the given date
    schedules = db.query(RouteSchedule).filter(
        RouteSchedule.route_id == route.id,
        RouteSchedule.date == travel_date,
        RouteSchedule.status == 'active'
    ).all()

    # Build departure info
    departure_info = []
    all_departure_times = []
    for schedule in schedules:
        city = db.query(City).filter(City.id == schedule.city_id).first()
        times = _parse_departure_times(schedule.departure_times)
        departure_info.append({
            "city_id": str(schedule.city_id),
            "city_name": city.name if city else "Unknown",
            "city_type": schedule.city_type,
            "departure_times": times,
        })
        all_departure_times.extend(times)

    # Find earliest departure time for sorting
    earliest_departure = None
    if all_departure_times:
        try:
            sorted_times = sorted(all_departure_times)
            earliest_departure = sorted_times[0]
        except Exception:
            earliest_departure = "99:99"

    # Get route assignments for this date
    assignments = db.query(RouteAssignment).filter(
        RouteAssignment.route_id == route.id,
        RouteAssignment.date == travel_date,
        RouteAssignment.status.in_(['assigned', 'updated'])
    ).all()

    # Get driver and bus info
    driver_info = None
    bus_info = None
    available_seats = None

    if assignments:
        # Use the first assignment to get driver/bus info
        assignment = assignments[0]
        if assignment.driver_id:
            driver = db.query(Driver).filter(Driver.id == assignment.driver_id).first()
            if driver:
                driver_user = db.query(User).filter(User.id == driver.user_id).first()
                driver_info = {
                    "id": str(driver.id),
                    "name": driver_user.name if driver_user else "Unknown",
                    "phone": driver_user.phone if driver_user else None,
                    "vehicle_type": driver.vehicle_type,
                    "is_private": driver.is_private == 'true',
                    "current_status": driver.current_status,
                }

                # Get assigned bus
                bus = db.query(Bus).filter(Bus.driver_id == driver.id).first()
                if bus:
                    trip = db.query(Trip).filter(
                        Trip.bus_id == bus.id,
                        Trip.date == travel_date_parsed,
                        Trip.route_id == route.id
                    ).first()

                    available_seats = bus.capacity
                    if trip and trip.passenger_count:
                        available_seats = bus.capacity - trip.passenger_count

                    bus_info = {
                        "id": str(bus.id),
                        "bus_number": bus.bus_number,
                        "capacity": bus.capacity,
                        "current_status": bus.current_status,
                    }

    # Determine if this is a direct route
    is_direct = (str(route.from_city_id) == str(from_city.id if from_city else '') and
                 str(route.to_city_id) == str(to_city.id if to_city else ''))

    # Return the transport info even if only schedules or assignments are present
    return {
        "route_id": str(route.id),
        "route_name": route.route_name,
        "route_code": route.route_code,
        "route_type": route.route_type,
        "bus_type": route.bus_type,
        "is_direct": is_direct,
        "from_city": _format_city_brief(from_city) if from_city else None,
        "to_city": _format_city_brief(to_city) if to_city else None,
        "via_cities": via_cities,
        "total_distance": float(route.total_distance) if route.total_distance else None,
        "estimated_duration": route.estimated_duration,
        "departure_info": departure_info,
        "earliest_departure": earliest_departure,
        "driver": driver_info,
        "bus": bus_info,
        "available_seats": max(0, available_seats) if available_seats is not None else None,
        "status": route.status,
        "has_schedule": len(schedules) > 0,
        "has_driver_assigned": len(assignments) > 0,
        "is_available": len(schedules) > 0 or len(assignments) > 0
    }
