from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class IssueBase(BaseModel):
    """Base issue schema"""
    type: str = Field(..., pattern="^(Technical|Account|Feature|Other)$")
    description: str
    priority: str = Field(default="medium", pattern="^(low|medium|high|urgent)$")


class IssueCreate(IssueBase):
    """Schema for creating an issue"""
    user_id: UUID
    assigned_to: Optional[UUID] = None


class IssueUpdate(BaseModel):
    """Schema for updating an issue"""
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(pending|in-progress|resolved|closed)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    assigned_to: Optional[UUID] = None


class IssueResponse(IssueBase):
    """Schema for issue response"""
    id: UUID
    user_id: UUID
    status: str
    assigned_to: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class IssueStatusUpdate(BaseModel):
    """Schema for updating issue status"""
    status: str = Field(..., pattern="^(pending|in-progress|resolved|closed)$")


class IssueAssign(BaseModel):
    """Schema for assigning an issue"""
    assigned_to: UUID


class IssueStats(BaseModel):
    """Schema for issue statistics"""
    total_issues: int
    pending_issues: int
    in_progress_issues: int
    resolved_issues: int
    closed_issues: int
    high_priority_issues: int
    urgent_priority_issues: int
    average_resolution_time: Optional[float] = None
