from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class DriverLocationBase(BaseModel):
    """Base driver location schema"""
    userId: UUID = Field(..., description="User identifier")
    driverId: Optional[UUID] = Field(None, description="Driver identifier")
    departmentId: Optional[UUID] = Field(None, description="Department identifier")
    latitude: Decimal = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: Decimal = Field(..., ge=-180, le=180, description="Longitude coordinate")
    altitude: Optional[Decimal] = Field(None, description="Altitude in meters")
    speed: Optional[Decimal] = Field(None, ge=0, le=1000, description="Speed in km/h")
    heading: Optional[Decimal] = Field(None, ge=0, le=360, description="Heading in degrees")
    accuracy: Optional[Decimal] = Field(None, ge=0, description="Accuracy in meters")
    timestamp: datetime = Field(..., description="Location timestamp")


class DriverLocationCreate(DriverLocationBase):
    """Schema for creating a driver location"""
    pass


class DriverLocationResponse(DriverLocationBase):
    """Schema for driver location response"""
    locationId: UUID
    driverId: Optional[UUID] = None
    trackingSessionId: Optional[UUID] = None
    createdAt: datetime

    class Config:
        from_attributes = True


class LocationHistoryResponse(BaseModel):
    """Schema for location history response"""
    success: bool = True
    data: dict

    class Config:
        from_attributes = True


class CurrentLocationResponse(BaseModel):
    """Schema for current location response"""
    success: bool = True
    data: dict

    class Config:
        from_attributes = True


class StartTrackingRequest(BaseModel):
    """Schema for start tracking request"""
    userId: UUID
    vehicleId: Optional[UUID] = None
    routeId: Optional[UUID] = None
    notes: Optional[str] = None


class StopTrackingRequest(BaseModel):
    """Schema for stop tracking request"""
    userId: UUID
    endReason: Optional[str] = None


class BatchLocationUpdate(BaseModel):
    """Schema for batch location update"""
    userId: UUID
    locations: List[DriverLocationCreate]


class TrackingSessionResponse(BaseModel):
    """Schema for tracking session response"""
    success: bool = True
    data: dict

    class Config:
        from_attributes = True
