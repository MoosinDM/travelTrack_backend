from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class DriverBase(BaseModel):
    """Base driver schema"""
    license_number: Optional[str] = None
    current_status: str = "offline"


class DriverCreate(DriverBase):
    """Schema for creating a driver"""
    user_id: UUID


class DriverUpdate(BaseModel):
    """Schema for updating a driver"""
    license_number: Optional[str] = None
    current_status: Optional[str] = None
    assigned_bus_id: Optional[UUID] = None


class DriverResponse(DriverBase):
    """Schema for driver response"""
    id: UUID
    user_id: UUID
    assigned_bus_id: Optional[UUID] = None
    today_working_hours: Decimal
    yesterday_working_hours: Decimal
    weekly_working_hours: Decimal
    current_latitude: Optional[Decimal] = None
    current_longitude: Optional[Decimal] = None
    last_location_update: Optional[datetime] = None

    class Config:
        from_attributes = True


class DriverStatusUpdate(BaseModel):
    """Schema for updating driver status"""
    status: str = Field(..., pattern="^(online|offline)$")


class DriverLocationUpdate(BaseModel):
    """Schema for updating driver location"""
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)


class DriverLocationResponse(BaseModel):
    """Schema for driver location response"""
    driver_id: UUID
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    last_update: Optional[datetime] = None


class DriverWorkingHours(BaseModel):
    """Schema for driver working hours"""
    driver_id: UUID
    today: Decimal
    yesterday: Decimal
    weekly: Decimal


class DriverLocation(BaseModel):
    """Schema for driver current location"""
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    last_update: Optional[datetime] = None


class DriverProfileResponse(BaseModel):
    """Schema for driver profile response"""
    id: UUID
    userId: UUID
    name: str
    licenseNumber: str
    assignedBusId: Optional[UUID] = None
    status: str
    departmentId: Optional[UUID] = None
    isPrivate: bool
    vehicleType: str
    userType: str
    todayHours: Decimal
    yesterdayHours: Decimal
    weeklyHours: Decimal
    currentLocation: DriverLocation


class Waypoint(BaseModel):
    """Schema for route waypoint"""
    id: UUID
    name: str
    latitude: Decimal
    longitude: Decimal
    stopOrder: int
    timings: List[str]


class RouteDetail(BaseModel):
    """Schema for route details"""
    id: UUID
    name: str
    type: str
    busType: str
    waypoints: List[Waypoint]
    totalDistance: Decimal
    estimatedDuration: int
    status: str
    assignedBy: Optional[str] = None
    assignedAt: Optional[datetime] = None


class ScheduleDetail(BaseModel):
    """Schema for schedule details"""
    id: UUID
    startTime: datetime
    endTime: Optional[datetime] = None
    status: str


class DriverRouteResponse(BaseModel):
    """Schema for driver route response"""
    success: bool = True
    data: dict


class AvailableRouteResponse(BaseModel):
    """Schema for available routes response"""
    success: bool = True
    data: dict


class RouteAssignmentRequest(BaseModel):
    """Schema for route assignment request"""
    routeId: UUID
    date: str
    startTime: datetime


class SelfRouteAssignmentRequest(BaseModel):
    """Schema for self-assignment request (driver assigns themselves a route)"""
    routeId: Optional[UUID] = None  # Optional - if not provided, backend will assign the first available route
    date: str
    startTime: datetime


class RouteAssignmentResponse(BaseModel):
    """Schema for route assignment response"""
    success: bool = True
    data: dict
    message: str


class RouteUpdateRequest(BaseModel):
    """Schema for route update request"""
    routeId: UUID
    date: str
    startTime: datetime


class RouteUpdateResponse(BaseModel):
    """Schema for route update response"""
    success: bool = True
    data: dict


class CustomRouteRequest(BaseModel):
    """Schema for creating a custom route for a driver"""
    name: str
    fromCity: UUID
    toCity: UUID
    viaCities: Optional[List[UUID]] = []
    waypoints: Optional[List[UUID]] = []


class CustomRouteResponse(BaseModel):
    """Schema for custom route response"""
    success: bool = True
    data: dict
    message: str
