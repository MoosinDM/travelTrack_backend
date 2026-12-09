from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal
from uuid import UUID


class TripBase(BaseModel):
    """Base trip schema"""
    date: date
    passenger_count: int = Field(default=0, ge=0)


class TripCreate(TripBase):
    """Schema for creating a trip"""
    bus_id: UUID
    driver_id: UUID
    route_id: UUID
    start_time: Optional[datetime] = None


class TripUpdate(BaseModel):
    """Schema for updating a trip"""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[str] = None
    total_distance: Optional[Decimal] = None
    total_duration: Optional[int] = None
    passenger_count: Optional[int] = Field(None, ge=0)


class TripResponse(TripBase):
    """Schema for trip response"""
    id: UUID
    bus_id: UUID
    driver_id: UUID
    route_id: UUID
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: str
    total_distance: Optional[Decimal] = None
    total_duration: Optional[int] = None

    class Config:
        from_attributes = True


class TripStatusUpdate(BaseModel):
    """Schema for updating trip status"""
    status: str = Field(..., pattern="^(scheduled|in-progress|completed|cancelled)$")


class TripStats(BaseModel):
    """Schema for trip statistics"""
    total_trips: int
    completed_trips: int
    cancelled_trips: int
    in_progress_trips: int
    scheduled_trips: int
    average_distance: Optional[Decimal] = None
    average_duration: Optional[int] = None
    total_passengers: int


class DailyTripStatus(BaseModel):
    """Schema for daily trip status"""
    date: date
    total_buses: int
    running_buses: int
    not_running_buses: int
    completed_trips: int
    cancelled_trips: int
