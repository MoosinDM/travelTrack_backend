
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class LiveTrackingRequest(BaseModel):
    """Schema for live tracking request"""
    driverId: Optional[UUID] = Field(None, description="Driver identifier to track")
    busId: Optional[UUID] = Field(None, description="Bus identifier to track")

    class Config:
        from_attributes = True


class LiveTrackingResponse(BaseModel):
    """Schema for live tracking response"""
    driverId: Optional[UUID] = None
    busId: Optional[UUID] = None
    latitude: float
    longitude: float
    timestamp: datetime
    speed: Optional[float] = None
    heading: Optional[float] = None
    accuracy: Optional[float] = None

    class Config:
        from_attributes = True


class TrackingSession(BaseModel):
    """Schema for tracking session information"""
    sessionId: UUID
    driverId: Optional[UUID] = None
    busId: Optional[UUID] = None
    startTime: datetime
    lastUpdate: datetime
    isActive: bool

    class Config:
        from_attributes = True
