from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class Waypoint(BaseModel):
    """Schema for a route waypoint"""
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)
    name: Optional[str] = None
    order: int = Field(..., ge=0)


class RouteBase(BaseModel):
    """Base route schema"""
    route_name: str
    route_code: str
    start_latitude: Decimal = Field(..., ge=-90, le=90)
    start_longitude: Decimal = Field(..., ge=-180, le=180)
    end_latitude: Decimal = Field(..., ge=-90, le=90)
    end_longitude: Decimal = Field(..., ge=-180, le=180)
    waypoints: Optional[List[Any]] = None
    total_distance: Optional[Decimal] = None
    estimated_duration: Optional[int] = None


class RouteCreate(RouteBase):
    """Schema for creating a route"""
    department_id: Optional[UUID] = None
    
    @field_validator('waypoints', mode='before')
    @classmethod
    def parse_waypoints(cls, v):
        """Parse waypoints from JSON string if needed"""
        if v is None:
            return None
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return None
        return v


class RouteUpdate(BaseModel):
    """Schema for updating a route"""
    route_name: Optional[str] = None
    start_latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    start_longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    end_latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    end_longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    waypoints: Optional[List[Any]] = None
    total_distance: Optional[Decimal] = None
    estimated_duration: Optional[int] = None


class RouteResponse(RouteBase):
    """Schema for route response"""
    id: UUID
    from_city_id: Optional[UUID] = None
    to_city_id: Optional[UUID] = None
    via_cities: Optional[str] = None
    department_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    @field_validator('waypoints', mode='before')
    @classmethod
    def parse_waypoints(cls, v):
        """Parse waypoints from JSON string if needed"""
        if v is None:
            return None
        if isinstance(v, str):
            import json
            try:
                parsed = json.loads(v)
                # If it's a list of UUID strings, return as is
                if isinstance(parsed, list) and all(isinstance(item, str) for item in parsed):
                    return parsed
                # If it's a list of dicts, return as is
                if isinstance(parsed, list) and all(isinstance(item, dict) for item in parsed):
                    return parsed
                return None
            except (json.JSONDecodeError, TypeError):
                return None
        return v

    class Config:
        from_attributes = True


class RouteWithBuses(RouteResponse):
    """Schema for route with associated buses"""
    buses: List[Dict[str, Any]] = []


class RouteOptimization(BaseModel):
    """Schema for route optimization request"""
    waypoints: List[Waypoint]
    optimize_for: str = Field(default="distance", pattern="^(distance|time)$")
    avoid_tolls: bool = False
    avoid_highways: bool = False


class RouteCreateByCities(BaseModel):
    """Schema for creating a route using city IDs"""
    name: str
    fromCity: UUID
    toCity: UUID
    viaCities: List[UUID] = []
    waypoints: List[UUID] = []
    route_type: Optional[str] = "department"
    bus_type: Optional[str] = "Normal"
    department_id: Optional[UUID] = None


class RouteAssignmentRequest(BaseModel):
    """Schema for route assignment request matching frontend format"""
    routeId: UUID
    driverId: Optional[UUID] = None
    date: str
    startTime: datetime


class CityInfo(BaseModel):
    """Schema for city information in route details"""
    id: UUID
    name: str
    taluka: Optional[str] = None
    district: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    class Config:
        from_attributes = True


class RouteDetailsResponse(BaseModel):
    """Schema for route details with city information"""
    id: UUID
    route_name: str
    route_code: str
    route_type: Optional[str] = None
    bus_type: Optional[str] = None
    from_city: Optional[CityInfo] = None
    to_city: Optional[CityInfo] = None
    via_cities: Optional[List[CityInfo]] = []
    start_latitude: Optional[Decimal] = None
    start_longitude: Optional[Decimal] = None
    end_latitude: Optional[Decimal] = None
    end_longitude: Optional[Decimal] = None
    waypoints: Optional[List[Waypoint]] = None
    total_distance: Optional[Decimal] = None
    estimated_duration: Optional[int] = None
    status: Optional[str] = None
    department_id: Optional[UUID] = None
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
