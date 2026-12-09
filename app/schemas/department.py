from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID


class DepartmentBase(BaseModel):
    """Base department schema"""
    department_name: str
    department_code: str
    address: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None


class DepartmentCreate(DepartmentBase):
    """Schema for creating a department"""
    admin_id: Optional[UUID] = None


class DepartmentUpdate(BaseModel):
    """Schema for updating a department"""
    department_name: Optional[str] = None
    address: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    admin_id: Optional[UUID] = None


class DepartmentResponse(DepartmentBase):
    """Schema for department response"""
    id: UUID
    admin_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DepartmentWithStats(DepartmentResponse):
    """Schema for department with statistics"""
    total_buses: int
    total_drivers: int
    active_buses: int
    total_routes: int
    total_trips: int


class DepartmentStats(BaseModel):
    """Schema for department statistics"""
    department_id: UUID
    total_buses: int
    total_drivers: int
    active_buses: int
    total_routes: int
    total_trips: int
    completed_trips: int
    cancelled_trips: int
    average_trip_duration: Optional[float] = None
    bus_utilization_rate: Optional[float] = None
