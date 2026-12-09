
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


# ==================== Individual Driver Assignment Schemas ====================

class DriverRouteAssignmentRequest(BaseModel):
    """Schema for assigning a route to a single driver"""
    driver_id: UUID
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    start_time: datetime
    end_time: Optional[datetime] = None
    bus_type: str = Field(default="all_stops", description="Bus type: all_stops, non_stop, limited_stops, express")
    assigned_by: str = Field(default="admin", description="Who assigned this route")


class DriverScheduleAssignmentRequest(BaseModel):
    """Schema for assigning a schedule to a single driver"""
    driver_id: UUID
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    departure_times: List[str]  # List of departure times in HH:MM format
    city_id: UUID
    city_type: str = Field(..., description="City type: from_city, to_city, or via_city")


# ==================== Bulk Assignment Schemas ====================

class BulkDriverRouteAssignmentRequest(BaseModel):
    """Schema for bulk assigning routes to multiple drivers"""
    driver_ids: List[UUID] = Field(..., min_length=1, description="List of driver IDs to assign the route to")
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    start_time: datetime
    end_time: Optional[datetime] = None
    bus_type: str = Field(default="all_stops", description="Bus type: all_stops, non_stop, limited_stops, express")
    assigned_by: str = Field(default="admin", description="Who assigned these routes")


class BulkDriverScheduleAssignmentRequest(BaseModel):
    """Schema for bulk assigning schedules to multiple drivers"""
    driver_ids: List[UUID] = Field(..., min_length=1, description="List of driver IDs to assign the schedule to")
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    departure_times: List[str]  # List of departure times in HH:MM format
    city_id: UUID
    city_type: str = Field(..., description="City type: from_city, to_city, or via_city")


class BulkDriverAssignmentDeleteRequest(BaseModel):
    """Schema for bulk deleting driver assignments"""
    assignment_ids: List[UUID] = Field(..., min_length=1, description="List of assignment IDs to delete")


class BulkDriverAssignmentModifyRequest(BaseModel):
    """Schema for bulk modifying driver assignments"""
    assignment_ids: List[UUID] = Field(..., min_length=1, description="List of assignment IDs to modify")
    route_id: Optional[UUID] = None
    date: Optional[str] = None  # Format: YYYY-MM-DD
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    bus_type: Optional[str] = None
    status: Optional[str] = None


# ==================== Response Schemas ====================

class DriverAssignmentResponse(BaseModel):
    """Schema for single driver assignment response"""
    success: bool
    message: str
    data: dict


class BulkDriverAssignmentResponse(BaseModel):
    """Schema for bulk driver assignment response"""
    success: bool
    message: str
    data: dict
    summary: dict = Field(..., description="Summary of bulk operation: total, successful, failed")


class BulkAssignmentResult(BaseModel):
    """Schema for individual result in bulk operation"""
    driver_id: UUID
    success: bool
    message: str
    assignment_id: Optional[UUID] = None


class AvailableRouteResponse(BaseModel):
    """Schema for available routes response"""
    success: bool = True
    data: dict


# ==================== Master Routes Schemas ====================

class MasterRouteCreate(BaseModel):
    """Schema for creating a master route"""
    route_name: str
    route_code: str
    route_type: str = Field(default="general", description="Route type: general, department, private")
    bus_type: str = Field(default="Normal", description="Bus type: Normal, AC, Non-AC, etc.")
    from_city_id: UUID
    to_city_id: UUID
    via_cities: Optional[List[UUID]] = Field(default_factory=list)
    start_latitude: float = Field(..., ge=-90, le=90)
    start_longitude: float = Field(..., ge=-180, le=180)
    end_latitude: float = Field(..., ge=-90, le=90)
    end_longitude: float = Field(..., ge=-180, le=180)
    waypoints: Optional[List[dict]] = Field(default_factory=list)
    total_distance: Optional[float] = None
    estimated_duration: Optional[int] = None
    department_id: Optional[UUID] = None
    status: str = Field(default="active", description="Route status: active, inactive")


class MasterRouteUpdate(BaseModel):
    """Schema for updating a master route"""
    route_name: Optional[str] = None
    route_code: Optional[str] = None
    route_type: Optional[str] = None
    bus_type: Optional[str] = None
    from_city_id: Optional[UUID] = None
    to_city_id: Optional[UUID] = None
    via_cities: Optional[List[UUID]] = None
    start_latitude: Optional[float] = Field(None, ge=-90, le=90)
    start_longitude: Optional[float] = Field(None, ge=-180, le=180)
    end_latitude: Optional[float] = Field(None, ge=-90, le=90)
    end_longitude: Optional[float] = Field(None, ge=-180, le=180)
    waypoints: Optional[List[dict]] = None
    total_distance: Optional[float] = None
    estimated_duration: Optional[int] = None
    status: Optional[str] = None


class MasterRouteResponse(BaseModel):
    """Schema for master route response"""
    id: UUID
    route_name: str
    route_code: str
    route_type: str
    bus_type: str
    from_city_id: UUID
    to_city_id: UUID
    via_cities: Optional[str] = None
    start_latitude: float
    start_longitude: float
    end_latitude: float
    end_longitude: float
    waypoints: Optional[str] = None
    total_distance: Optional[float] = None
    estimated_duration: Optional[int] = None
    department_id: Optional[UUID] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MasterRouteListResponse(BaseModel):
    """Schema for master route list response"""
    success: bool
    message: str
    data: dict


# ==================== Master Schedules Schemas ====================

class MasterScheduleCreate(BaseModel):
    """Schema for creating a master schedule"""
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    departure_times: List[str]  # List of departure times in HH:MM format
    city_id: UUID
    city_type: str = Field(..., description="City type: from_city, to_city, or via_city")
    status: str = Field(default="active", description="Schedule status: active, inactive, cancelled")


class MasterScheduleUpdate(BaseModel):
    """Schema for updating a master schedule"""
    departure_times: Optional[List[str]] = None
    status: Optional[str] = None


class MasterScheduleResponse(BaseModel):
    """Schema for master schedule response"""
    id: UUID
    route_id: UUID
    date: str
    departure_times: List[str]
    city_id: UUID
    city_name: Optional[str] = None
    city_type: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MasterScheduleListResponse(BaseModel):
    """Schema for master schedule list response"""
    success: bool
    message: str
    data: dict
