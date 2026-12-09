from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class RequestBase(BaseModel):
    """Base request schema"""
    type: str = Field(..., pattern="^(Department|Driver|Feature|Other)$")
    description: str
    priority: str = Field(default="medium", pattern="^(low|medium|high|urgent)$")


class RequestCreate(RequestBase):
    """Schema for creating a request"""
    user_id: UUID
    assigned_to: Optional[UUID] = None


class RequestUpdate(BaseModel):
    """Schema for updating a request"""
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(pending|approved|rejected|completed)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    assigned_to: Optional[UUID] = None


class RequestResponse(RequestBase):
    """Schema for request response"""
    id: UUID
    user_id: UUID
    status: str
    assigned_to: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RequestStatusUpdate(BaseModel):
    """Schema for updating request status"""
    status: str = Field(..., pattern="^(pending|approved|rejected|completed)$")


class RequestApprove(BaseModel):
    """Schema for approving a request"""
    notes: Optional[str] = None


class RequestReject(BaseModel):
    """Schema for rejecting a request"""
    reason: str


class RequestStats(BaseModel):
    """Schema for request statistics"""
    total_requests: int
    pending_requests: int
    approved_requests: int
    rejected_requests: int
    completed_requests: int
    high_priority_requests: int
    urgent_priority_requests: int
    average_processing_time: Optional[float] = None
