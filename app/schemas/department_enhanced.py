
"""Enhanced schemas for department management with driver tracking and assignment features"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID


class DriverStatusInfo(BaseModel):
    """Schema for driver status information"""
    driver_id: UUID
    driver_name: str
    status: str  # live, offline, on_leave, available
    current_location: Optional[dict] = None
    current_route: Optional[dict] = None
    current_schedule: Optional[dict] = None
    assigned_bus: Optional[dict] = None
    last_update: Optional[datetime] = None


class DriversStats(BaseModel):
    """Schema for driver statistics"""
    total: int
    active_today: int
    on_leave: int
    without_bus: int
    without_route: int
    live_tracking: int
    offline: int


class BusesStats(BaseModel):
    """Schema for bus statistics"""
    total: int
    active: int
    offline: int


class RoutesStats(BaseModel):
    """Schema for route statistics"""
    total: int
    active: int


class DepartmentDashboardStats(BaseModel):
    """Schema for department dashboard statistics"""
    drivers: DriversStats
    buses: BusesStats
    routes: RoutesStats
    date: date


class DriverListFilter(BaseModel):
    """Schema for filtering drivers in a department"""
    status: Optional[str] = None  # live, offline, on_leave, available
    has_bus: Optional[bool] = None
    has_route: Optional[bool] = None
    date: Optional[str] = None  # YYYY-MM-DD format for route/schedule filtering


class DepartmentDriverList(BaseModel):
    """Schema for department driver list with filtering"""
    department_id: UUID
    total_count: int
    filtered_count: int
    drivers: List[DriverStatusInfo]
    filters_applied: DriverListFilter


class BusAssignmentRequest(BaseModel):
    """Schema for assigning bus to driver"""
    driver_id: UUID
    bus_id: UUID
    start_date: date
    end_date: Optional[date] = None  # None means indefinite
    notes: Optional[str] = None


class BusAssignmentResponse(BaseModel):
    """Schema for bus assignment response"""
    id: UUID
    driver_id: UUID
    bus_id: UUID
    bus_number: str
    driver_name: str
    start_date: date
    end_date: Optional[date] = None
    notes: Optional[str] = None
    status: str  # active, expired, cancelled
    created_at: datetime


class DriverDetailResponse(BaseModel):
    """Schema for detailed driver information"""
    driver_id: UUID
    name: str
    email: str
    phone: Optional[str] = None
    license_number: Optional[str] = None
    department_id: UUID
    department_name: str
    status: str  # live, offline, on_leave, available

    # Current assignment details
    current_location: Optional[dict] = None
    current_route: Optional[dict] = None
    current_schedule: Optional[dict] = None
    assigned_bus: Optional[dict] = None

    # Bus assignment history
    bus_assignments: List[BusAssignmentResponse] = []

    # Route assignments
    route_assignments: List[dict] = []

    # Statistics
    total_trips: int = 0
    completed_trips: int = 0
    cancelled_trips: int = 0
    total_distance: float = 0.0
    total_hours: float = 0.0


class DepartmentAnalytics(BaseModel):
    """Schema for department analytics"""
    department_id: UUID
    period_start: date
    period_end: date

    # Driver metrics
    driver_utilization_rate: float
    average_trips_per_driver: float
    average_hours_per_driver: float

    # Bus metrics
    bus_utilization_rate: float
    average_trips_per_bus: float

    # Route metrics
    most_used_routes: List[dict]
    least_used_routes: List[dict]

    # Performance metrics
    on_time_performance: float
    average_trip_duration: float
    total_distance_covered: float


class DriverStatusBreakdown(BaseModel):
    """Schema for driver status breakdown"""
    total_drivers: int
    online_count: int
    offline_count: int
    online_percentage: float
    offline_percentage: float


class DriverDetailedInfo(BaseModel):
    """Schema for detailed driver information"""
    driver_id: UUID
    driver_name: str
    email: str
    phone: Optional[str] = None
    status: str
    current_location: Optional[dict] = None
    assigned_bus: Optional[dict] = None
    last_update: Optional[datetime] = None
    current_route: Optional[dict] = None


class DriverStatusDetailsResponse(BaseModel):
    """Schema for driver status details response"""
    department_id: UUID
    department_name: str
    breakdown: DriverStatusBreakdown
    online_drivers: List[DriverDetailedInfo] = []
    offline_drivers: List[DriverDetailedInfo] = []
