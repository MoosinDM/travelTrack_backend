
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from uuid import UUID


# Dashboard Schemas
class DashboardOverview(BaseModel):
    """Platform overview statistics"""
    total_departments: int
    active_departments: int
    total_drivers: int
    active_drivers: int
    private_drivers: int
    total_users: int
    active_users: int
    daily_visitors: int
    total_issues: int
    pending_issues: int
    resolved_issues: int
    live_buses: int
    trips_in_progress: int


class DepartmentStats(BaseModel):
    """Department statistics"""
    department_id: UUID
    department_name: str
    bus_count: int
    driver_count: int
    route_count: int
    trip_count: int
    active_users: int
    total_issues: int
    status: str
    created_at: datetime


class DriverStats(BaseModel):
    """Driver statistics"""
    driver_id: UUID
    driver_name: str
    user_type: str
    department_id: Optional[UUID]
    department_name: Optional[str]
    current_status: str
    total_trips: int
    total_hours: Decimal
    is_online: bool
    last_active: Optional[datetime]


class UserStats(BaseModel):
    """User statistics"""
    user_id: UUID
    user_name: str
    user_type: str
    email: str
    account_status: str
    last_login: Optional[datetime]
    created_at: datetime


class IssueStats(BaseModel):
    """Issue statistics"""
    issue_id: UUID
    title: str
    category: str
    status: str
    priority: str
    department_id: Optional[UUID]
    department_name: Optional[str]
    created_at: datetime
    resolved_at: Optional[datetime]


# Department Registration Schemas
class DepartmentRegistration(BaseModel):
    """Schema for department registration"""
    department_name: str = Field(..., min_length=2, max_length=255)
    admin_name: str = Field(..., min_length=2, max_length=255)
    admin_email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    admin_phone: str = Field(..., min_length=10, max_length=20)
    admin_password: str = Field(..., min_length=8)
    department_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None


class DepartmentRegistrationResponse(BaseModel):
    """Response for department registration"""
    success: bool
    message: str
    department_id: UUID
    admin_user_id: UUID
    status: str


# Driver Approval Schemas
class DriverApprovalRequest(BaseModel):
    """Schema for driver approval"""
    driver_id: UUID
    approve: bool
    notes: Optional[str] = None


class DriverApprovalResponse(BaseModel):
    """Response for driver approval"""
    success: bool
    message: str
    driver_id: UUID
    status: str


class PendingDriver(BaseModel):
    """Pending driver information"""
    driver_id: UUID
    user_id: UUID
    name: str
    email: str
    phone: str
    license_number: Optional[str]
    license_expiry: Optional[datetime]
    created_at: datetime
    department_id: Optional[UUID]


# Live Metrics Schemas
class LiveMetrics(BaseModel):
    """Real-time platform metrics"""
    timestamp: datetime
    online_users: int
    active_drivers: int
    live_buses: int
    trips_in_progress: int
    total_active_sessions: int


class AlertConfig(BaseModel):
    """Alert configuration"""
    metric: str
    threshold: Decimal
    condition: str  # 'greater_than', 'less_than', 'equal_to'
    enabled: bool
    notification_email: Optional[str] = None


class Alert(BaseModel):
    """Alert information"""
    alert_id: UUID
    metric: str
    current_value: Decimal
    threshold: Decimal
    condition: str
    triggered_at: datetime
    acknowledged: bool
    acknowledged_by: Optional[UUID]
    acknowledged_at: Optional[datetime]


# Report Schemas
class DailyReport(BaseModel):
    """Daily platform report"""
    date: datetime
    total_departments: int
    active_departments: int
    total_drivers: int
    active_drivers: int
    total_users: int
    active_users: int
    daily_visitors: int
    total_issues: int
    pending_issues: int
    resolved_issues: int
    live_buses: int
    trips_in_progress: int
    total_trips: int
    completed_trips: int


class WeeklyReport(BaseModel):
    """Weekly platform report"""
    week_start: datetime
    week_end: datetime
    total_departments: int
    active_departments: int
    total_drivers: int
    active_drivers: int
    total_users: int
    active_users: int
    total_issues: int
    pending_issues: int
    resolved_issues: int
    total_trips: int
    completed_trips: int


class MonthlyReport(BaseModel):
    """Monthly platform report"""
    month: int
    year: int
    month_start: datetime
    month_end: datetime
    total_departments: int
    active_departments: int
    total_drivers: int
    active_drivers: int
    total_users: int
    active_users: int
    total_issues: int
    pending_issues: int
    resolved_issues: int
    total_trips: int
    completed_trips: int


class CustomReportRequest(BaseModel):
    """Custom report request"""
    start_date: datetime
    end_date: datetime
    include_departments: bool = True
    include_drivers: bool = True
    include_users: bool = True
    include_issues: bool = True
    include_trips: bool = True


class CustomReport(BaseModel):
    """Custom date range report"""
    start_date: datetime
    end_date: datetime
    total_departments: int
    active_departments: int
    total_drivers: int
    active_drivers: int
    total_users: int
    active_users: int
    total_issues: int
    pending_issues: int
    resolved_issues: int
    total_trips: int
    completed_trips: int


# Trend Analytics Schemas
class TrendData(BaseModel):
    """Trend data point"""
    date: datetime
    value: int
    metric: str


class PlatformTrends(BaseModel):
    """Platform usage trends"""
    metric: str
    period: str  # 'daily', 'weekly', 'monthly'
    data: List[TrendData]


class UsageAnalytics(BaseModel):
    """Platform usage analytics"""
    period: str
    total_sessions: int
    unique_users: int
    average_session_duration: Decimal
    peak_usage_time: str
    usage_by_hour: List[dict]
    usage_by_day: List[dict]


class PerformanceAnalytics(BaseModel):
    """Platform performance analytics"""
    period: str
    average_response_time: Decimal
    peak_response_time: Decimal
    uptime_percentage: Decimal
    error_rate: Decimal
    total_requests: int
    successful_requests: int
    failed_requests: int


# Department Management Schemas
class DepartmentDetails(BaseModel):
    """Detailed department information"""
    department_id: UUID
    department_name: str
    admin_id: UUID
    admin_name: str
    admin_email: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime]
    address: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    postal_code: Optional[str]
    contact_person: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]
    bus_count: int
    driver_count: int
    route_count: int
    trip_count: int
    user_count: int
    issue_count: int


class DepartmentUpdate(BaseModel):
    """Schema for updating department"""
    department_name: Optional[str] = None
    status: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None


class DepartmentStatusUpdate(BaseModel):
    """Schema for updating department status"""
    status: str = Field(..., pattern='^(active|inactive|suspended)$')
    reason: Optional[str] = None


# User Management Schemas
class UserDetails(BaseModel):
    """Detailed user information"""
    user_id: UUID
    name: str
    email: str
    phone: Optional[str]
    user_type: str
    account_status: str
    profile_picture_url: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]
    department_id: Optional[UUID]
    department_name: Optional[str]


class UserStatusUpdate(BaseModel):
    """Schema for updating user status"""
    status: str = Field(..., pattern='^(active|inactive|suspended)$')
    reason: Optional[str] = None


# Issue Management Schemas
class IssueDetails(BaseModel):
    """Detailed issue information"""
    issue_id: UUID
    title: str
    description: str
    category: str
    priority: str
    status: str
    user_id: UUID
    user_name: str
    user_email: str
    department_id: Optional[UUID]
    department_name: Optional[str]
    assigned_to: Optional[UUID]
    assigned_to_name: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    resolved_at: Optional[datetime]


class IssueStatusUpdate(BaseModel):
    """Schema for updating issue status"""
    status: str = Field(..., pattern='^(open|in_progress|resolved|closed)$')
    assigned_to: Optional[UUID] = None
    resolution_notes: Optional[str] = None


# Pagination Schemas
class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool
    data: List[dict]
