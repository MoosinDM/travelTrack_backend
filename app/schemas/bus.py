from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from uuid import UUID


class BusBase(BaseModel):
    """Base bus schema"""
    bus_number: str
    capacity: int = Field(..., gt=0)
    current_status: str = "offline"


class BusCreate(BusBase):
    """Schema for creating a bus"""
    route_id: Optional[UUID] = None
    department_id: Optional[UUID] = None


class BusUpdate(BaseModel):
    """Schema for updating a bus"""
    bus_number: Optional[str] = None
    route_id: Optional[UUID] = None
    driver_id: Optional[UUID] = None
    capacity: Optional[int] = Field(None, gt=0)
    current_status: Optional[str] = None
    department_id: Optional[UUID] = None
    last_maintenance_date: Optional[date] = None


class BusResponse(BusBase):
    """Schema for bus response"""
    id: UUID
    route_id: Optional[UUID] = None
    driver_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    last_maintenance_date: Optional[date] = None

    class Config:
        from_attributes = True


class BusStatusUpdate(BaseModel):
    """Schema for updating bus status"""
    status: str = Field(..., pattern="^(live|offline|maintenance)$")


class BusDriverAssign(BaseModel):
    """Schema for assigning driver to bus"""
    driver_id: UUID
