from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json
from ..core.database import get_db
from ..schemas.route import (
    RouteCreate, RouteUpdate, RouteResponse,
    RouteWithBuses, RouteOptimization, RouteCreateByCities,
    RouteDetailsResponse
)
from ..models.route import Route
from ..models.bus import Bus
from ..models.city import City
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[RouteResponse])
def get_routes(
    skip: int = 0,
    limit: int = 100,
    department_id: str = None,
    db: Session = Depends(get_db)
):
    """Get all routes with optional filtering"""
    query = db.query(Route)

    if department_id:
        query = query.filter(Route.department_id == department_id)

    routes = query.offset(skip).limit(limit).all()
    return routes


@router.get("/{route_id}", response_model=RouteResponse)
def get_route(route_id: str, db: Session = Depends(get_db)):
    """Get route by ID"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )
    return route


@router.get("/{route_id}/details", response_model=RouteDetailsResponse)
def get_route_details(route_id: str, db: Session = Depends(get_db)):
    """Get route details with city information"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )
    
    # Get from city
    from_city = None
    if route.from_city_id:
        from_city = db.query(City).filter(City.id == route.from_city_id).first()
    
    # Get to city
    to_city = None
    if route.to_city_id:
        to_city = db.query(City).filter(City.id == route.to_city_id).first()
    
    # Get via cities
    via_cities_list = []
    if route.via_cities:
        try:
            via_city_ids = json.loads(route.via_cities)
            if via_city_ids:
                via_cities_list = db.query(City).filter(City.id.in_(via_city_ids)).all()
        except (json.JSONDecodeError, TypeError):
            via_cities_list = []
    
    return RouteDetailsResponse(
        id=route.id,
        route_name=route.route_name,
        route_code=route.route_code,
        route_type=route.route_type,
        bus_type=route.bus_type,
        from_city=from_city,
        to_city=to_city,
        via_cities=via_cities_list,
        start_latitude=route.start_latitude,
        start_longitude=route.start_longitude,
        end_latitude=route.end_latitude,
        end_longitude=route.end_longitude,
        waypoints=json.loads(route.waypoints) if route.waypoints else None,
        total_distance=route.total_distance,
        estimated_duration=route.estimated_duration,
        status=route.status,
        department_id=route.department_id,
        created_by=route.created_by,
        created_at=route.created_at,
        updated_at=route.updated_at
    )


@router.post("/", response_model=RouteResponse, status_code=status.HTTP_201_CREATED)
def create_route(route_data: RouteCreate, db: Session = Depends(get_db)):
    """Create a new route"""
    # Check if route code already exists
    existing_route = db.query(Route).filter(Route.route_code == route_data.route_code).first()
    if existing_route:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Route code already exists"
        )

    new_route = Route(
        route_name=route_data.route_name,
        route_code=route_data.route_code,
        start_latitude=route_data.start_latitude,
        start_longitude=route_data.start_longitude,
        end_latitude=route_data.end_latitude,
        end_longitude=route_data.end_longitude,
        waypoints=json.dumps(route_data.waypoints) if route_data.waypoints else None,
        total_distance=route_data.total_distance,
        estimated_duration=route_data.estimated_duration,
        department_id=route_data.department_id
    )

    db.add(new_route)
    db.commit()
    db.refresh(new_route)
    return new_route


@router.put("/{route_id}", response_model=RouteResponse)
def update_route(route_id: str, route_update: RouteUpdate, db: Session = Depends(get_db)):
    """Update route by ID"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    # Update route fields
    update_data = route_update.model_dump(exclude_unset=True)

    # Handle waypoints separately - convert to JSON string
    if 'waypoints' in update_data and update_data['waypoints']:
        update_data['waypoints'] = json.dumps(update_data['waypoints'])

    for field, value in update_data.items():
        setattr(route, field, value)

    db.commit()
    db.refresh(route)
    return route


@router.delete("/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_route(route_id: str, db: Session = Depends(get_db)):
    """Delete route by ID"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    db.delete(route)
    db.commit()
    return None


@router.get("/department/{department_id}", response_model=List[RouteResponse])
def get_routes_by_department(department_id: str, db: Session = Depends(get_db)):
    """Get all routes for a specific department"""
    routes = db.query(Route).filter(Route.department_id == department_id).all()
    return routes


@router.get("/{route_id}/buses", response_model=RouteWithBuses)
def get_route_buses(route_id: str, db: Session = Depends(get_db)):
    """Get all buses assigned to a specific route"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Route not found"
        )

    buses = db.query(Bus).filter(Bus.route_id == route_id).all()

    return RouteWithBuses(
        **route.__dict__,
        buses=[{
            "id": bus.id,
            "bus_number": bus.bus_number,
            "capacity": bus.capacity,
            "current_status": bus.current_status,
            "driver_id": bus.driver_id
        } for bus in buses]
    )


@router.post("/optimize")
def optimize_route(optimization_data: RouteOptimization):
    """Optimize route based on waypoints"""
    # This is a placeholder for route optimization
    # In production, integrate with a routing service like Google Maps API or OSRM

    return {
        "message": "Route optimization not yet implemented",
        "waypoints": [w.model_dump() for w in optimization_data.waypoints],
        "optimize_for": optimization_data.optimize_for
    }


@router.post("/by-cities", response_model=RouteResponse, status_code=status.HTTP_201_CREATED)
def create_route_by_cities(route_data: RouteCreateByCities, db: Session = Depends(get_db)):
    """Create a new route using city IDs"""
    # Fetch cities
    from_city = db.query(City).filter(City.id == route_data.fromCity).first()
    to_city = db.query(City).filter(City.id == route_data.toCity).first()
    
    if not from_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="From city not found"
        )
    
    if not to_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To city not found"
        )
    
    # Fetch via cities if provided
    via_cities = []
    if route_data.viaCities:
        via_cities = db.query(City).filter(City.id.in_(route_data.viaCities)).all()
        if len(via_cities) != len(route_data.viaCities):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more via cities not found"
            )
    
    # Build waypoints from cities
    waypoints = []
    
    # Add from city as first waypoint
    if from_city.latitude and from_city.longitude:
        waypoints.append({
            "id": str(from_city.id),
            "name": from_city.name,
            "latitude": float(from_city.latitude),
            "longitude": float(from_city.longitude),
            "order": 0
        })
    
    # Add via cities
    for idx, city in enumerate(via_cities, start=1):
        if city.latitude and city.longitude:
            waypoints.append({
                "id": str(city.id),
                "name": city.name,
                "latitude": float(city.latitude),
                "longitude": float(city.longitude),
                "order": idx
            })
    
    # Add to city as last waypoint
    if to_city.latitude and to_city.longitude:
        waypoints.append({
            "id": str(to_city.id),
            "name": to_city.name,
            "latitude": float(to_city.latitude),
            "longitude": float(to_city.longitude),
            "order": len(via_cities) + 1
        })
    
    # Generate route code from city names
    route_code = f"{from_city.name[:3].upper()}-{to_city.name[:3].upper()}"
    
    # Check if route code already exists
    existing_route = db.query(Route).filter(Route.route_code == route_code).first()
    if existing_route:
        # Add timestamp to make it unique
        route_code = f"{route_code}-{int(datetime.utcnow().timestamp())}"
    
    # Create route
    new_route = Route(
        route_name=route_data.name,
        route_code=route_code,
        route_type=route_data.route_type,
        bus_type=route_data.bus_type,
        from_city_id=route_data.fromCity,
        to_city_id=route_data.toCity,
        via_cities=json.dumps([str(city_id) for city_id in route_data.viaCities]),
        start_latitude=from_city.latitude or 0,
        start_longitude=from_city.longitude or 0,
        end_latitude=to_city.latitude or 0,
        end_longitude=to_city.longitude or 0,
        waypoints=json.dumps(waypoints),
        department_id=route_data.department_id
    )
    
    db.add(new_route)
    db.commit()
    db.refresh(new_route)
    return new_route
