"""
Schemas for Driver Status V2 - Using only DriverStatus table
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class GoLiveRequest(BaseModel):
    """Request model for marking driver as live"""
    driver_id: UUID = Field(..., description="Driver's unique identifier")
    vehicle_id: Optional[UUID] = Field(None, description="Vehicle ID if applicable")
    route_id: Optional[UUID] = Field(None, description="Route ID if applicable")
    notes: Optional[str] = Field(None, description="Optional notes for the session")


class GoLiveResponse(BaseModel):
    """Response model for go live request"""
    success: bool
    message: str
    data: Optional[dict] = None


class GoOfflineRequest(BaseModel):
    """Request model for marking driver as offline"""
    driver_id: Optional[UUID] = Field(None, description="Driver's unique identifier")
    end_reason: Optional[str] = Field(None, description="Reason for going offline")


class GoOfflineResponse(BaseModel):
    """Response model for go offline request"""
    success: bool
    message: str
    data: Optional[dict] = None


class DriverLocationInfo(BaseModel):
    """Model for driver location information"""
    latitude: float
    longitude: float
    timestamp: datetime
    speed: Optional[float] = None
    heading: Optional[float] = None


class DriverStatusInfo(BaseModel):
    """Model for driver status information"""
    driver_id: UUID
    user_id: UUID
    is_live: bool
    last_update: Optional[datetime] = None
    current_location: Optional[DriverLocationInfo] = None


class DepartmentDriverStatus(BaseModel):
    """Model for department driver status"""
    driver_id: UUID
    driver_name: str
    email: str
    phone: Optional[str] = None
    is_live: bool
    last_update: Optional[datetime] = None
    current_location: Optional[DriverLocationInfo] = None


class DepartmentStatusBreakdown(BaseModel):
    """Model for department status breakdown"""
    total_drivers: int
    live_count: int
    offline_count: int
    live_percentage: float
    offline_percentage: float


class DepartmentStatusResponse(BaseModel):
    """Response model for department status"""
    department_id: UUID
    department_name: str
    breakdown: DepartmentStatusBreakdown
    live_drivers: List[DepartmentDriverStatus]
    offline_drivers: List[DepartmentDriverStatus]
    checked_at: datetime
