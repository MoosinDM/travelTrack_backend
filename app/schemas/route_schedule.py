from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class RouteScheduleBase(BaseModel):
    """Base schema for route schedule"""
    route_id: UUID
    driver_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
    date: str  # Format: YYYY-MM-DD
    departure_times: List[str]  # List of departure times in HH:MM format
    city_id: UUID
    city_type: str  # "from_city", "to_city", or "via_city"


class RouteScheduleCreate(RouteScheduleBase):
    """Schema for creating a route schedule"""
    pass


class RouteScheduleUpdate(BaseModel):
    """Schema for updating a route schedule"""
    departure_times: Optional[List[str]] = None
    status: Optional[str] = None


class RouteScheduleResponse(RouteScheduleBase):
    """Schema for route schedule response"""
    id: UUID
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RouteScheduleDetail(BaseModel):
    """Schema for detailed route schedule response"""
    id: UUID
    route_id: UUID
    driver_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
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


class RouteScheduleListResponse(BaseModel):
    """Schema for route schedule list response"""
    success: bool = True
    data: dict
    message: str = "Route schedules retrieved successfully"


class RouteScheduleRequest(BaseModel):
    """Schema for route schedule request"""
    route_id: UUID
    date: str  # Format: YYYY-MM-DD
    driver_id: Optional[UUID] = None
    user_id: Optional[UUID] = None


class SimilarScheduleRequest(BaseModel):
    """Schema for requesting similar schedules based on driver and cities"""
    driver_id: UUID
    from_city_id: UUID
    to_city_id: UUID
    via_city_ids: Optional[List[UUID]] = Field(default_factory=list, description="List of via city IDs")
    date: str  # Format: YYYY-MM-DD - the date for which to find similar schedules
    limit: Optional[int] = Field(default=5, ge=1, le=20, description="Maximum number of results to return")


class SimilarScheduleResponse(BaseModel):
    """Schema for similar schedule response"""
    id: UUID
    route_id: UUID
    driver_id: UUID
    date: str
    departure_times: List[dict]  # List of {city_id, city_name, city_type, times}
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SimilarScheduleListResponse(BaseModel):
    """Schema for similar schedule list response"""
    success: bool = True
    data: dict
    message: str = "Similar schedules retrieved successfully"
