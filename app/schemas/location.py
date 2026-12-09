from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class LocationBase(BaseModel):
    """Base location schema"""
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)
    timestamp: datetime
    speed: Optional[Decimal] = None
    heading: Optional[Decimal] = None
    accuracy: Optional[Decimal] = None


class LocationCreate(LocationBase):
    """Schema for creating a location"""
    bus_id: UUID


class LocationResponse(LocationBase):
    """Schema for location response"""
    id: UUID
    bus_id: UUID

    class Config:
        from_attributes = True


class NearbyLocationQuery(BaseModel):
    """Schema for nearby location query"""
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)
    radius_km: float = Field(default=5.0, gt=0)
    limit: int = Field(default=10, gt=0, le=100)
