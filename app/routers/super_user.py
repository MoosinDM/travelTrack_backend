
from fastapi import APIRouter, Depends, HTTPException, status, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, Date
from typing import List, Optional
from datetime import datetime, date, timedelta
from uuid import UUID
import json
import asyncio

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..models.user import User
from ..models.driver import Driver
from ..models.bus import Bus
from ..models.location import Location
from ..models.route import Route
from ..models.trip import Trip
from ..models.department import Department
from ..models.issue import Issue
from ..models.request import Request as RequestModel
from ..models.driver_location import DriverStatus, DriverLocation
from ..schemas.super_user import (
    DashboardOverview,
    DepartmentStats,
    DriverStats,
    UserStats,
    IssueStats,
    DepartmentRegistration,
    DepartmentRegistrationResponse,
    DriverApprovalRequest,
    DriverApprovalResponse,
    PendingDriver,
    LiveMetrics,
    AlertConfig,
    Alert,
    DailyReport,
    WeeklyReport,
    MonthlyReport,
    CustomReportRequest,
    CustomReport,
    PlatformTrends,
    UsageAnalytics,
    PerformanceAnalytics,
    DepartmentDetails,
    DepartmentUpdate,
    DepartmentStatusUpdate,
    UserDetails,
    UserStatusUpdate,
    IssueDetails,
    IssueStatusUpdate
)
from ..schemas.live_tracking import LiveTrackingRequest, LiveTrackingResponse, TrackingSession

router = APIRouter()

# WebSocket connection manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()


# Dashboard Endpoints
@router.get("/dashboard/overview", response_model=DashboardOverview)
def get_dashboard_overview(db: Session = Depends(get_db)):
    """Get platform overview statistics"""
    # Department statistics
    total_departments = db.query(func.count(Department.id)).scalar()
    active_departments = db.query(func.count(Department.id)).filter(
        Department.status == "active"
    ).scalar()

    # Driver statistics
    total_drivers = db.query(func.count(Driver.id)).scalar()
    active_drivers = db.query(func.count(Driver.id)).filter(
        Driver.current_status == "online"
    ).scalar()

    # Private drivers (not in any department)
    private_drivers = db.query(func.count(Driver.id)).filter(
        Driver.department_id.is_(None)
    ).scalar()

    # User statistics
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(
        and_(
            User.account_status == "active",
            User.last_login >= datetime.utcnow() - timedelta(days=30)
        )
    ).scalar()

    # Daily visitors (users who logged in today)
    daily_visitors = db.query(func.count(User.id)).filter(
        func.cast(User.last_login, Date) == date.today()
    ).scalar()

    # Issue statistics
    total_issues = db.query(func.count(Issue.id)).scalar()
    pending_issues = db.query(func.count(Issue.id)).filter(
        Issue.status.in_(["open", "in_progress"])
    ).scalar()
    resolved_issues = db.query(func.count(Issue.id)).filter(
        Issue.status == "resolved"
    ).scalar()

    # Live buses and trips
    live_buses = db.query(func.count(Bus.id)).filter(
        Bus.current_status == "live"
    ).scalar()
    trips_in_progress = db.query(func.count(Trip.id)).filter(
        Trip.status == "in-progress"
    ).scalar()

    return DashboardOverview(
        total_departments=total_departments,
        active_departments=active_departments,
        total_drivers=total_drivers,
        active_drivers=active_drivers,
        private_drivers=private_drivers,
        total_users=total_users,
        active_users=active_users,
        daily_visitors=daily_visitors,
        total_issues=total_issues,
        pending_issues=pending_issues,
        resolved_issues=resolved_issues,
        live_buses=live_buses,
        trips_in_progress=trips_in_progress
    )


@router.get("/dashboard/departments", response_model=List[DepartmentStats])
def get_department_stats(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get department-wise statistics"""
    departments = db.query(Department).offset(skip).limit(limit).all()

    stats = []
    for dept in departments:
        # Count buses
        bus_count = db.query(func.count(Bus.id)).filter(
            Bus.department_id == str(dept.id)
        ).scalar()

        # Count drivers
        driver_count = db.query(func.count(Driver.id)).filter(
            Driver.department_id == str(dept.id)
        ).scalar()

        # Count routes
        route_count = db.query(func.count(Route.id)).filter(
            Route.department_id == str(dept.id)
        ).scalar()

        # Count trips
        trip_count = db.query(func.count(Trip.id)).join(Bus).filter(
            Bus.department_id == str(dept.id)
        ).scalar()

        # Count active users
        active_users = db.query(func.count(User.id)).filter(
            and_(
                User.account_status == "active",
                User.last_login >= datetime.utcnow() - timedelta(days=30)
            )
        ).scalar()

        # Count issues
        issue_count = db.query(func.count(Issue.id)).filter(
            Issue.department_id == str(dept.id)
        ).scalar()

        stats.append(DepartmentStats(
            department_id=dept.id,
            department_name=dept.department_name,
            bus_count=bus_count,
            driver_count=driver_count,
            route_count=route_count,
            trip_count=trip_count,
            active_users=active_users,
            total_issues=issue_count,
            status=dept.status,
            created_at=dept.created_at
        ))

    return stats


@router.get("/dashboard/drivers", response_model=List[DriverStats])
def get_driver_stats(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get driver statistics"""
    drivers = db.query(Driver).join(User).offset(skip).limit(limit).all()

    stats = []
    for driver in drivers:
        # Get department name if exists
        dept_name = None
        if driver.department_id:
            dept = db.query(Department).filter(
                Department.id == driver.department_id
            ).first()
            if dept:
                dept_name = dept.department_name

        # Count total trips
        total_trips = db.query(func.count(Trip.id)).join(Bus).filter(
            Bus.driver_id == driver.id
        ).scalar()

        # Get driver status from DriverStatus if exists
        driver_status = db.query(DriverStatus).filter(
            DriverStatus.driver_id == driver.id
        ).first()

        is_online = driver_status.is_live if driver_status else False

        stats.append(DriverStats(
            driver_id=driver.id,
            driver_name=driver.user.name,
            user_type=driver.user.user_type,
            department_id=driver.department_id,
            department_name=dept_name,
            current_status=driver.current_status,
            total_trips=total_trips,
            total_hours=driver.total_working_hours or 0,
            is_online=is_online,
            last_active=driver_status.last_update if driver_status else None
        ))

    return stats


@router.get("/dashboard/users", response_model=List[UserStats])
def get_user_stats(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get user statistics"""
    users = db.query(User).offset(skip).limit(limit).all()

    return [
        UserStats(
            user_id=user.id,
            user_name=user.name,
            user_type=user.user_type,
            email=user.email,
            account_status=user.account_status,
            last_login=user.last_login,
            created_at=user.created_at
        )
        for user in users
    ]


@router.get("/dashboard/issues", response_model=List[IssueStats])
def get_issue_stats(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get issue statistics"""
    issues = db.query(Issue).offset(skip).limit(limit).all()

    stats = []
    for issue in issues:
        # Get department name if exists
        dept_name = None
        if issue.department_id:
            dept = db.query(Department).filter(
                Department.id == issue.department_id
            ).first()
            if dept:
                dept_name = dept.department_name

        stats.append(IssueStats(
            issue_id=issue.id,
            title=issue.title,
            category=issue.category,
            status=issue.status,
            priority=issue.priority,
            department_id=issue.department_id,
            department_name=dept_name,
            created_at=issue.created_at,
            resolved_at=issue.resolved_at
        ))

    return stats


# Department Registration
@router.post("/departments/register", response_model=DepartmentRegistrationResponse, status_code=status.HTTP_201_CREATED)
def register_department(
    registration_data: DepartmentRegistration,
    db: Session = Depends(get_db)
):
    """Register a new department with admin user"""
    # Check if department name already exists
    existing_dept = db.query(Department).filter(
        Department.department_name == registration_data.department_name
    ).first()
    if existing_dept:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department name already exists"
        )

    # Check if admin email already exists
    existing_user = db.query(User).filter(
        User.email == registration_data.admin_email
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create admin user
    from ..services.security import get_password_hash
    hashed_password = get_password_hash(registration_data.admin_password)

    admin_user = User(
        email=registration_data.admin_email,
        password_hash=hashed_password,
        name=registration_data.admin_name,
        phone=registration_data.admin_phone,
        user_type="Departmental Admin",
        account_status="active"
    )
    db.add(admin_user)
    db.flush()

    # Create department
    department = Department(
        department_name=registration_data.department_name,
        admin_id=admin_user.id,
        address=registration_data.department_address,
        city=registration_data.city,
        state=registration_data.state,
        country=registration_data.country,
        postal_code=registration_data.postal_code,
        contact_person=registration_data.contact_person,
        contact_email=registration_data.contact_email,
        contact_phone=registration_data.contact_phone,
        status="active"
    )
    db.add(department)
    db.flush()

    # Update user's department reference
    admin_user.department_id = department.id
    db.commit()

    return DepartmentRegistrationResponse(
        success=True,
        message="Department registered successfully",
        department_id=department.id,
        admin_user_id=admin_user.id,
        status="active"
    )


# Driver Approval
@router.get("/drivers/pending", response_model=List[PendingDriver])
def get_pending_drivers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get list of pending drivers (private drivers not in any department)"""
    drivers = db.query(Driver).join(User).filter(
        and_(
            Driver.department_id.is_(None),
            Driver.approval_status == "pending"
        )
    ).offset(skip).limit(limit).all()

    return [
        PendingDriver(
            driver_id=driver.id,
            user_id=driver.user_id,
            name=driver.user.name,
            email=driver.user.email,
            phone=driver.user.phone,
            license_number=driver.license_number,
            license_expiry=driver.license_expiry,
            created_at=driver.created_at,
            department_id=driver.department_id
        )
        for driver in drivers
    ]


@router.post("/drivers/approve", response_model=DriverApprovalResponse)
def approve_driver(
    approval_data: DriverApprovalRequest,
    db: Session = Depends(get_db)
):
    """Approve or reject a private driver registration"""
    driver = db.query(Driver).filter(
        Driver.id == approval_data.driver_id
    ).first()

    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )

    if driver.department_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Driver is already associated with a department"
        )

    if approval_data.approve:
        driver.approval_status = "approved"
        driver.approved_at = datetime.utcnow()
        driver.approval_notes = approval_data.notes
    else:
        driver.approval_status = "rejected"
        driver.approval_notes = approval_data.notes

    db.commit()

    return DriverApprovalResponse(
        success=True,
        message=f"Driver {'approved' if approval_data.approve else 'rejected'} successfully",
        driver_id=driver.id,
        status=driver.approval_status
    )


# Real-time Updates via WebSocket
@router.websocket("/ws/live-metrics")
async def websocket_live_metrics(websocket: WebSocket):
    """WebSocket endpoint for real-time metrics updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Get live metrics
            # This is a simplified version - in production, you'd want to optimize queries
            db = next(get_db())
            try:
                online_users = db.query(func.count(User.id)).filter(
                    User.last_login >= datetime.utcnow() - timedelta(minutes=5)
                ).scalar()

                active_drivers = db.query(func.count(Driver.id)).filter(
                    Driver.current_status == "online"
                ).scalar()

                live_buses = db.query(func.count(Bus.id)).filter(
                    Bus.current_status == "live"
                ).scalar()

                trips_in_progress = db.query(func.count(Trip.id)).filter(
                    Trip.status == "in-progress"
                ).scalar()

                total_active_sessions = db.query(func.count(DriverStatus.user_id)).filter(
                    DriverStatus.is_live == True
                ).scalar()

                metrics = LiveMetrics(
                    timestamp=datetime.utcnow(),
                    online_users=online_users,
                    active_drivers=active_drivers,
                    live_buses=live_buses,
                    trips_in_progress=trips_in_progress,
                    total_active_sessions=total_active_sessions
                )

                await manager.broadcast(metrics.dict())
            finally:
                db.close()  # Always close the connection

            await asyncio.sleep(5)  # Update every 5 seconds

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket)


# Live Driver/Bus Tracking WebSocket
# Enhanced connection manager for tracking sessions
class TrackingConnectionManager:
    def __init__(self):
        self.active_connections: List[dict] = []  # Store connection with tracking info

    async def connect(self, websocket: WebSocket, tracking_data: dict):
        await websocket.accept()
        self.active_connections.append({
            "websocket": websocket,
            "driver_id": tracking_data.get("driver_id"),
            "bus_id": tracking_data.get("bus_id"),
            "session_id": tracking_data.get("session_id")
        })
        print(f"New tracking connection: {tracking_data}")

    def disconnect(self, websocket: WebSocket):
        for i, conn in enumerate(self.active_connections):
            if conn["websocket"] == websocket:
                self.active_connections.pop(i)
                print(f"Tracking connection removed: {conn}")
                break

    async def broadcast_to_driver(self, driver_id: UUID, message: dict):
        for conn in self.active_connections:
            if conn["driver_id"] == driver_id:
                try:
                    await conn["websocket"].send_json(message)
                except:
                    pass

    async def broadcast_to_bus(self, bus_id: UUID, message: dict):
        for conn in self.active_connections:
            if conn["bus_id"] == bus_id:
                try:
                    await conn["websocket"].send_json(message)
                except:
                    pass

    def get_active_sessions(self):
        return [
            {
                "session_id": conn["session_id"],
                "driver_id": conn["driver_id"],
                "bus_id": conn["bus_id"]
            } for conn in self.active_connections
        ]

tracking_manager = TrackingConnectionManager()


@router.get("/live-location/driver/{driver_id}", response_model=dict)
async def get_driver_current_location(driver_id: str, db: Session = Depends(get_db)):
    """Get current location of a specific driver"""
    try:
        driver_uuid = UUID(driver_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid driver ID format"
        )
    
    # Get driver details
    driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Get latest location
    location = db.query(DriverLocation).filter(
        DriverLocation.driver_id == driver_uuid
    ).order_by(DriverLocation.timestamp.desc()).first()
    
    if not location:
        return {
            "success": False,
            "message": "No location data available for this driver",
            "driver_id": str(driver_uuid),
            "driver_name": driver.name
        }
    
    return {
        "success": True,
        "data": {
            "type": "driver_location",
            "driver_id": str(driver_uuid),
            "driver_name": driver.name,
            "latitude": float(location.latitude),
            "longitude": float(location.longitude),
            "timestamp": location.timestamp.isoformat(),
            "speed": float(location.speed) if location.speed else None,
            "heading": float(location.heading) if location.heading else None,
            "accuracy": float(location.accuracy) if location.accuracy else None
        }
    }


@router.get("/live-location/bus/{bus_id}", response_model=dict)
async def get_bus_current_location(bus_id: str, db: Session = Depends(get_db)):
    """Get current location of a specific bus"""
    try:
        bus_uuid = UUID(bus_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid bus ID format"
        )
    
    # Get bus details
    bus = db.query(Bus).filter(Bus.id == bus_uuid).first()
    if not bus:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bus not found"
        )
    
    # Get latest location via driver
    if bus.driver_id:
        location = db.query(DriverLocation).filter(
            DriverLocation.driver_id == bus.driver_id
        ).order_by(DriverLocation.timestamp.desc()).first()
        
        if location:
            return {
                "success": True,
                "data": {
                    "type": "bus_location",
                    "bus_id": str(bus_uuid),
                    "bus_name": bus.name,
                    "driver_id": str(bus.driver_id),
                    "driver_name": bus.driver.name if bus.driver else None,
                    "latitude": float(location.latitude),
                    "longitude": float(location.longitude),
                    "timestamp": location.timestamp.isoformat(),
                    "speed": float(location.speed) if location.speed else None,
                    "heading": float(location.heading) if location.heading else None,
                    "accuracy": float(location.accuracy) if location.accuracy else None
                }
            }
    
    return {
        "success": False,
        "message": "No location data available for this bus",
        "bus_id": str(bus_uuid),
        "bus_name": bus.name
    }


@router.websocket("/ws/live-tracking-v1")
async def websocket_live_tracking(websocket: WebSocket, driverId: str = None, busId: str = None):
    """WebSocket endpoint for live driver/bus tracking
    
    Connect to track a specific driver or bus:
    - For driver tracking: ws://yourdomain.com/ws/live-tracking?driverId=driver_uuid
    - For bus tracking: ws://yourdomain.com/ws/live-tracking?busId=bus_uuid
    """
    # Validate parameters
    if not driverId and not busId:
        await websocket.close(code=4000, reason="Either driverId or busId is required")
        return
    
    # Convert to UUID if provided
    driver_uuid = None
    bus_uuid = None
    
    try:
        if driverId:
            driver_uuid = UUID(driverId)
        if busId:
            bus_uuid = UUID(busId)
    except ValueError:
        await websocket.close(code=4001, reason="Invalid UUID format")
        return
    
    # Generate a session ID for this tracking connection
    import uuid
    session_id = uuid.uuid4()
    
    # Connect to the tracking manager
    tracking_data = {
        "driver_id": driver_uuid,
        "bus_id": bus_uuid,
        "session_id": session_id
    }
    
    await tracking_manager.connect(websocket, tracking_data)
    
    try:
        # Send initial location if available
        db = next(get_db())
        try:
            initial_location = None
            
            # Get driver location if tracking driver
            if driver_uuid:
                driver = db.query(Driver).filter(Driver.id == driver_uuid).first()
                if driver:
                    # Get latest location for this driver
                    location = db.query(DriverLocation).filter(
                        DriverLocation.driver_id == driver_uuid
                    ).order_by(DriverLocation.timestamp.desc()).first()
                    
                    if location:
                        initial_location = {
                            "type": "driver_location",
                            "driver_id": str(driver_uuid),
                            "driver_name": driver.name,
                            "latitude": float(location.latitude),
                            "longitude": float(location.longitude),
                            "timestamp": location.timestamp.isoformat(),
                            "speed": float(location.speed) if location.speed else None,
                            "heading": float(location.heading) if location.heading else None,
                            "accuracy": float(location.accuracy) if location.accuracy else None,
                            "session_id": str(session_id)
                        }
            
            # Get bus location if tracking bus
            elif bus_uuid:
                bus = db.query(Bus).filter(Bus.id == bus_uuid).first()
                if bus:
                    # Get latest location for this bus (assuming bus has a relationship to driver)
                    if bus.driver_id:
                        location = db.query(DriverLocation).filter(
                            DriverLocation.driver_id == bus.driver_id
                        ).order_by(DriverLocation.timestamp.desc()).first()
                        
                        if location:
                            initial_location = {
                                "type": "bus_location",
                                "bus_id": str(bus_uuid),
                                "bus_name": bus.name,
                                "driver_id": str(bus.driver_id),
                                "driver_name": bus.driver.name if bus.driver else None,
                                "latitude": float(location.latitude),
                                "longitude": float(location.longitude),
                                "timestamp": location.timestamp.isoformat(),
                                "speed": float(location.speed) if location.speed else None,
                                "heading": float(location.heading) if location.heading else None,
                                "accuracy": float(location.accuracy) if location.accuracy else None,
                                "session_id": str(session_id)
                            }
            
            # Send initial location if found
            if initial_location:
                await websocket.send_json(initial_location)
            else:
                # Send a message indicating no location data available
                await websocket.send_json({
                    "type": "no_location",
                    "message": "No location data available yet",
                    "session_id": str(session_id)
                })
        finally:
            db.close()
    except Exception as e:
        print(f"Error sending initial location: {str(e)}")
    
    try:
        while True:
            # Get latest location data
            db = next(get_db())
            try:
                latest_location = None
                
                # Get driver location if tracking driver
                if driver_uuid:
                    location = db.query(DriverLocation).filter(
                        DriverLocation.driver_id == driver_uuid
                    ).order_by(DriverLocation.timestamp.desc()).first()
                    
                    if location:
                        latest_location = {
                            "type": "driver_location",
                            "driver_id": str(driver_uuid),
                            "latitude": float(location.latitude),
                            "longitude": float(location.longitude),
                            "timestamp": location.timestamp.isoformat(),
                            "speed": float(location.speed) if location.speed else None,
                            "heading": float(location.heading) if location.heading else None,
                            "accuracy": float(location.accuracy) if location.accuracy else None
                        }
                
                # Get bus location if tracking bus
                elif bus_uuid:
                    bus = db.query(Bus).filter(Bus.id == bus_uuid).first()
                    if bus and bus.driver_id:
                        location = db.query(DriverLocation).filter(
                            DriverLocation.driver_id == bus.driver_id
                        ).order_by(DriverLocation.timestamp.desc()).first()
                        
                        if location:
                            latest_location = {
                                "type": "bus_location",
                                "bus_id": str(bus_uuid),
                                "driver_id": str(bus.driver_id),
                                "latitude": float(location.latitude),
                                "longitude": float(location.longitude),
                                "timestamp": location.timestamp.isoformat(),
                                "speed": float(location.speed) if location.speed else None,
                                "heading": float(location.heading) if location.heading else None,
                                "accuracy": float(location.accuracy) if location.accuracy else None
                            }
                
                # Send location update if available
                if latest_location:
                    await websocket.send_json(latest_location)
                else:
                    # Send a message indicating no location data available
                    await websocket.send_json({
                        "type": "no_location",
                        "message": "No location data available"
                    })
            finally:
                db.close()  # Always close the connection
            
            # Wait for 3 seconds before next update
            await asyncio.sleep(3)
    except WebSocketDisconnect:
        tracking_manager.disconnect(websocket)
    except Exception as e:
        print(f"Tracking WebSocket error: {str(e)}")
        tracking_manager.disconnect(websocket)


# Reporting Endpoints
@router.get("/reports/daily", response_model=DailyReport)
def get_daily_report(
    report_date: Optional[date] = Query(None, description="Date for report (default: today)"),
    db: Session = Depends(get_db)
):
    """Get daily platform report"""
    target_date = report_date or date.today()

    # Department stats
    total_departments = db.query(func.count(Department.id)).filter(
        func.cast(Department.created_at, Date) <= target_date
    ).scalar()

    active_departments = db.query(func.count(Department.id)).filter(
        and_(
            Department.status == "active",
            func.cast(Department.created_at, Date) <= target_date
        )
    ).scalar()

    # Driver stats
    total_drivers = db.query(func.count(Driver.id)).filter(
        func.cast(Driver.created_at, Date) <= target_date
    ).scalar()

    active_drivers = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.current_status == "online",
            func.cast(Driver.created_at, Date) <= target_date
        )
    ).scalar()

    # User stats
    total_users = db.query(func.count(User.id)).filter(
        func.cast(User.created_at, Date) <= target_date
    ).scalar()

    active_users = db.query(func.count(User.id)).filter(
        and_(
            User.account_status == "active",
            User.last_login >= target_date - timedelta(days=30)
        )
    ).scalar()

    # Daily visitors
    daily_visitors = db.query(func.count(User.id)).filter(
        func.cast(User.last_login, Date) == target_date
    ).scalar()

    # Issue stats
    total_issues = db.query(func.count(Issue.id)).filter(
        func.cast(Issue.created_at, Date) <= target_date
    ).scalar()

    pending_issues = db.query(func.count(Issue.id)).filter(
        and_(
            Issue.status.in_(["open", "in_progress"]),
            func.cast(Issue.created_at, Date) <= target_date
        )
    ).scalar()

    resolved_issues = db.query(func.count(Issue.id)).filter(
        and_(
            Issue.status == "resolved",
            func.cast(Issue.resolved_at, Date) == target_date
        )
    ).scalar()

    # Bus and trip stats
    live_buses = db.query(func.count(Bus.id)).filter(
        Bus.current_status == "live"
    ).scalar()

    trips_in_progress = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.status == "in-progress",
            Trip.date == target_date
        )
    ).scalar()

    total_trips = db.query(func.count(Trip.id)).filter(
        Trip.date == target_date
    ).scalar()

    completed_trips = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.status == "completed",
            Trip.date == target_date
        )
    ).scalar()

    return DailyReport(
        date=datetime.combine(target_date, datetime.min.time()),
        total_departments=total_departments,
        active_departments=active_departments,
        total_drivers=total_drivers,
        active_drivers=active_drivers,
        total_users=total_users,
        active_users=active_users,
        daily_visitors=daily_visitors,
        total_issues=total_issues,
        pending_issues=pending_issues,
        resolved_issues=resolved_issues,
        live_buses=live_buses,
        trips_in_progress=trips_in_progress,
        total_trips=total_trips,
        completed_trips=completed_trips
    )


@router.get("/reports/weekly", response_model=WeeklyReport)
def get_weekly_report(
    week_start: Optional[date] = Query(None, description="Start of week (default: current week)"),
    db: Session = Depends(get_db)
):
    """Get weekly platform report"""
    if week_start is None:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

    week_end = week_start + timedelta(days=6)

    # Similar logic to daily report but for week range
    # For brevity, showing simplified version
    total_departments = db.query(func.count(Department.id)).filter(
        Department.created_at <= datetime.combine(week_end, datetime.max.time())
    ).scalar()

    active_departments = db.query(func.count(Department.id)).filter(
        and_(
            Department.status == "active",
            Department.created_at <= datetime.combine(week_end, datetime.max.time())
        )
    ).scalar()

    # ... (similar queries for other metrics)

    return WeeklyReport(
        week_start=datetime.combine(week_start, datetime.min.time()),
        week_end=datetime.combine(week_end, datetime.max.time()),
        total_departments=total_departments,
        active_departments=active_departments,
        total_drivers=0,  # Add actual queries
        active_drivers=0,
        total_users=0,
        active_users=0,
        total_issues=0,
        pending_issues=0,
        resolved_issues=0,
        total_trips=0,
        completed_trips=0
    )


@router.get("/reports/monthly", response_model=MonthlyReport)
def get_monthly_report(
    year: Optional[int] = Query(None, description="Year for report (default: current year)"),
    month: Optional[int] = Query(None, description="Month for report (default: current month)"),
    db: Session = Depends(get_db)
):
    """Get monthly platform report"""
    if year is None or month is None:
        today = date.today()
        year = today.year
        month = today.month

    month_start = date(year, month, 1)
    if month == 12:
        month_end = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(year, month + 1, 1) - timedelta(days=1)

    # Similar logic to daily/weekly report but for month range
    total_departments = db.query(func.count(Department.id)).filter(
        Department.created_at <= datetime.combine(month_end, datetime.max.time())
    ).scalar()

    active_departments = db.query(func.count(Department.id)).filter(
        and_(
            Department.status == "active",
            Department.created_at <= datetime.combine(month_end, datetime.max.time())
        )
    ).scalar()

    # ... (similar queries for other metrics)

    return MonthlyReport(
        month=month,
        year=year,
        month_start=datetime.combine(month_start, datetime.min.time()),
        month_end=datetime.combine(month_end, datetime.max.time()),
        total_departments=total_departments,
        active_departments=active_departments,
        total_drivers=0,  # Add actual queries
        active_drivers=0,
        total_users=0,
        active_users=0,
        total_issues=0,
        pending_issues=0,
        resolved_issues=0,
        total_trips=0,
        completed_trips=0
    )


@router.post("/reports/custom", response_model=CustomReport)
def get_custom_report(
    report_request: CustomReportRequest,
    db: Session = Depends(get_db)
):
    """Get custom date range report"""
    start_date = report_request.start_date.date()
    end_date = report_request.end_date.date()

    # Department stats
    total_departments = db.query(func.count(Department.id)).filter(
        Department.created_at <= report_request.end_date
    ).scalar()

    active_departments = db.query(func.count(Department.id)).filter(
        and_(
            Department.status == "active",
            Department.created_at <= report_request.end_date
        )
    ).scalar()

    # Driver stats
    total_drivers = db.query(func.count(Driver.id)).filter(
        Driver.created_at <= report_request.end_date
    ).scalar()

    active_drivers = db.query(func.count(Driver.id)).filter(
        and_(
            Driver.current_status == "online",
            Driver.created_at <= report_request.end_date
        )
    ).scalar()

    # User stats
    total_users = db.query(func.count(User.id)).filter(
        User.created_at <= report_request.end_date
    ).scalar()

    active_users = db.query(func.count(User.id)).filter(
        and_(
            User.account_status == "active",
            User.last_login >= report_request.start_date - timedelta(days=30)
        )
    ).scalar()

    # Issue stats
    total_issues = db.query(func.count(Issue.id)).filter(
        and_(
            Issue.created_at >= report_request.start_date,
            Issue.created_at <= report_request.end_date
        )
    ).scalar()

    pending_issues = db.query(func.count(Issue.id)).filter(
        and_(
            Issue.status.in_(["open", "in_progress"]),
            Issue.created_at >= report_request.start_date,
            Issue.created_at <= report_request.end_date
        )
    ).scalar()

    resolved_issues = db.query(func.count(Issue.id)).filter(
        and_(
            Issue.status == "resolved",
            Issue.resolved_at >= report_request.start_date,
            Issue.resolved_at <= report_request.end_date
        )
    ).scalar()

    # Trip stats
    total_trips = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.date >= start_date,
            Trip.date <= end_date
        )
    ).scalar()

    completed_trips = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.status == "completed",
            Trip.date >= start_date,
            Trip.date <= end_date
        )
    ).scalar()

    return CustomReport(
        start_date=report_request.start_date,
        end_date=report_request.end_date,
        total_departments=total_departments,
        active_departments=active_departments,
        total_drivers=total_drivers,
        active_drivers=active_drivers,
        total_users=total_users,
        active_users=active_users,
        total_issues=total_issues,
        pending_issues=pending_issues,
        resolved_issues=resolved_issues,
        total_trips=total_trips,
        completed_trips=completed_trips
    )


# Analytics Endpoints
@router.get("/analytics/trends", response_model=PlatformTrends)
def get_platform_trends(
    metric: str = Query(..., description="Metric to track (users, drivers, trips, issues)"),
    period: str = Query("daily", description="Time period (daily, weekly, monthly)"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Get platform usage trends"""
    if days > 365:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum days allowed is 365"
        )

    data = []
    today = date.today()

    for i in range(days):
        current_date = today - timedelta(days=i)

        if metric == "users":
            count = db.query(func.count(User.id)).filter(
                func.cast(User.created_at, Date) == current_date
            ).scalar()
        elif metric == "drivers":
            count = db.query(func.count(Driver.id)).filter(
                func.cast(Driver.created_at, Date) == current_date
            ).scalar()
        elif metric == "trips":
            count = db.query(func.count(Trip.id)).filter(
                Trip.date == current_date
            ).scalar()
        elif metric == "issues":
            count = db.query(func.count(Issue.id)).filter(
                func.cast(Issue.created_at, Date) == current_date
            ).scalar()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid metric: {metric}"
            )

        data.append({
            "date": current_date,
            "value": count,
            "metric": metric
        })

    # Return in chronological order
    return PlatformTrends(
        metric=metric,
        period=period,
        data=data[::-1]
    )


@router.get("/analytics/usage", response_model=UsageAnalytics)
def get_usage_analytics(
    period: str = Query("daily", description="Time period (daily, weekly, monthly)"),
    db: Session = Depends(get_db)
):
    """Get platform usage analytics"""
    # Calculate date range based on period
    if period == "daily":
        start_date = date.today()
    elif period == "weekly":
        start_date = date.today() - timedelta(days=7)
    elif period == "monthly":
        start_date = date.today() - timedelta(days=30)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid period: {period}"
        )

    start_datetime = datetime.combine(start_date, datetime.min.time())

    # Get usage by hour
    usage_by_hour = []
    for hour in range(24):
        hour_start = datetime.combine(date.today(), datetime.min.time()) + timedelta(hours=hour)
        hour_end = hour_start + timedelta(hours=1)

        count = db.query(func.count(User.id)).filter(
            and_(
                User.last_login >= hour_start,
                User.last_login < hour_end
            )
        ).scalar()

        usage_by_hour.append({
            "hour": hour,
            "count": count
        })

    # Get usage by day
    usage_by_day = []
    for i in range(7):
        day_date = date.today() - timedelta(days=i)
        count = db.query(func.count(User.id)).filter(
            func.cast(User.last_login, Date) == day_date
        ).scalar()

        usage_by_day.append({
            "date": day_date.isoformat(),
            "count": count
        })

    # Calculate total sessions (simplified - in production, you'd track actual sessions)
    total_sessions = db.query(func.count(User.id)).filter(
        User.last_login >= start_datetime
    ).scalar()

    # Calculate unique users
    unique_users = db.query(func.count(User.id)).filter(
        User.last_login >= start_datetime
    ).scalar()

    # Find peak usage time
    peak_hour = max(usage_by_hour, key=lambda x: x["count"])
    peak_usage_time = f"{peak_hour['hour']}:00 - {peak_hour['hour']+1}:00"

    return UsageAnalytics(
        period=period,
        total_sessions=total_sessions,
        unique_users=unique_users,
        average_session_duration=0,  # Would need session tracking
        peak_usage_time=peak_usage_time,
        usage_by_hour=usage_by_hour,
        usage_by_day=usage_by_day[::-1]
    )


@router.get("/analytics/performance", response_model=PerformanceAnalytics)
def get_performance_analytics(
    period: str = Query("daily", description="Time period (daily, weekly, monthly)"),
    db: Session = Depends(get_db)
):
    """Get platform performance analytics"""
    # This is a simplified version - in production, you'd track actual performance metrics
    # For now, returning placeholder data

    if period == "daily":
        start_date = date.today()
    elif period == "weekly":
        start_date = date.today() - timedelta(days=7)
    elif period == "monthly":
        start_date = date.today() - timedelta(days=30)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid period: {period}"
        )

    # Placeholder values - in production, these would come from actual monitoring
    return PerformanceAnalytics(
        period=period,
        average_response_time=0.150,  # 150ms
        peak_response_time=0.500,     # 500ms
        uptime_percentage=99.9,        # 99.9% uptime
        error_rate=0.01,               # 0.01% error rate
        total_requests=10000,          # Placeholder
        successful_requests=9990,     # Placeholder
        failed_requests=10             # Placeholder
    )


# Department Management
@router.get("/departments", response_model=List[DepartmentDetails])
def list_departments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db)
):
    """List all departments"""
    query = db.query(Department)

    if status:
        query = query.filter(Department.status == status)

    departments = query.offset(skip).limit(limit).all()

    details = []
    for dept in departments:
        # Get admin user
        admin = db.query(User).filter(User.id == dept.admin_id).first()

        # Count resources
        bus_count = db.query(func.count(Bus.id)).filter(
            Bus.department_id == str(dept.id)
        ).scalar()

        driver_count = db.query(func.count(Driver.id)).filter(
            Driver.department_id == str(dept.id)
        ).scalar()

        route_count = db.query(func.count(Route.id)).filter(
            Route.department_id == str(dept.id)
        ).scalar()

        trip_count = db.query(func.count(Trip.id)).join(Bus).filter(
            Bus.department_id == str(dept.id)
        ).scalar()

        user_count = db.query(func.count(User.id)).filter(
            User.department_id == str(dept.id)
        ).scalar()

        issue_count = db.query(func.count(Issue.id)).filter(
            Issue.department_id == str(dept.id)
        ).scalar()

        details.append(DepartmentDetails(
            department_id=dept.id,
            department_name=dept.department_name,
            admin_id=dept.admin_id,
            admin_name=admin.name if admin else None,
            admin_email=admin.email if admin else None,
            status=dept.status,
            created_at=dept.created_at,
            updated_at=dept.updated_at,
            address=dept.address,
            city=dept.city,
            state=dept.state,
            country=dept.country,
            postal_code=dept.postal_code,
            contact_person=dept.contact_person,
            contact_email=dept.contact_email,
            contact_phone=dept.contact_phone,
            bus_count=bus_count,
            driver_count=driver_count,
            route_count=route_count,
            trip_count=trip_count,
            user_count=user_count,
            issue_count=issue_count
        ))

    return details


@router.get("/departments/{department_id}", response_model=DepartmentDetails)
def get_department_details(
    department_id: UUID,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific department"""
    dept = db.query(Department).filter(Department.id == department_id).first()

    if not dept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    # Get admin user
    admin = db.query(User).filter(User.id == dept.admin_id).first()

    # Count resources
    bus_count = db.query(func.count(Bus.id)).filter(
        Bus.department_id == str(dept.id)
    ).scalar()

    driver_count = db.query(func.count(Driver.id)).filter(
        Driver.department_id == str(dept.id)
    ).scalar()

    route_count = db.query(func.count(Route.id)).filter(
        Route.department_id == str(dept.id)
    ).scalar()

    trip_count = db.query(func.count(Trip.id)).join(Bus).filter(
        Bus.department_id == str(dept.id)
    ).scalar()

    user_count = db.query(func.count(User.id)).filter(
        User.department_id == str(dept.id)
    ).scalar()

    issue_count = db.query(func.count(Issue.id)).filter(
        Issue.department_id == str(dept.id)
    ).scalar()

    return DepartmentDetails(
        department_id=dept.id,
        department_name=dept.department_name,
        admin_id=dept.admin_id,
        admin_name=admin.name if admin else None,
        admin_email=admin.email if admin else None,
        status=dept.status,
        created_at=dept.created_at,
        updated_at=dept.updated_at,
        address=dept.address,
        city=dept.city,
        state=dept.state,
        country=dept.country,
        postal_code=dept.postal_code,
        contact_person=dept.contact_person,
        contact_email=dept.contact_email,
        contact_phone=dept.contact_phone,
        bus_count=bus_count,
        driver_count=driver_count,
        route_count=route_count,
        trip_count=trip_count,
        user_count=user_count,
        issue_count=issue_count
    )


@router.put("/departments/{department_id}/status")
def update_department_status(
    department_id: UUID,
    status_update: DepartmentStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update department status"""
    dept = db.query(Department).filter(Department.id == department_id).first()

    if not dept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )

    dept.status = status_update.status
    dept.updated_at = datetime.utcnow()

    db.commit()

    return {
        "success": True,
        "message": f"Department status updated to {status_update.status}",
        "department_id": str(department_id),
        "status": status_update.status
    }


# User Management
@router.get("/users", response_model=List[UserDetails])
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_type: Optional[str] = Query(None, description="Filter by user type"),
    account_status: Optional[str] = Query(None, description="Filter by account status"),
    db: Session = Depends(get_db)
):
    """List all users"""
    query = db.query(User)

    if user_type:
        query = query.filter(User.user_type == user_type)

    if account_status:
        query = query.filter(User.account_status == account_status)

    users = query.offset(skip).limit(limit).all()

    details = []
    for user in users:
        # Get department name if exists
        dept_name = None
        if user.department_id:
            dept = db.query(Department).filter(
                Department.id == user.department_id
            ).first()
            if dept:
                dept_name = dept.department_name

        details.append(UserDetails(
            user_id=user.id,
            name=user.name,
            email=user.email,
            phone=user.phone,
            user_type=user.user_type,
            account_status=user.account_status,
            profile_picture_url=user.profile_picture_url,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login,
            department_id=user.department_id,
            department_name=dept_name
        ))

    return details


@router.get("/users/{user_id}", response_model=UserDetails)
def get_user_details(
    user_id: UUID,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific user"""
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get department name if exists
    dept_name = None
    if user.department_id:
        dept = db.query(Department).filter(
            Department.id == user.department_id
        ).first()
        if dept:
            dept_name = dept.department_name

    return UserDetails(
        user_id=user.id,
        name=user.name,
        email=user.email,
        phone=user.phone,
        user_type=user.user_type,
        account_status=user.account_status,
        profile_picture_url=user.profile_picture_url,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_login=user.last_login,
        department_id=user.department_id,
        department_name=dept_name
    )


@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: UUID,
    status_update: UserStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update user status"""
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user.account_status = status_update.status
    user.updated_at = datetime.utcnow()

    db.commit()

    return {
        "success": True,
        "message": f"User status updated to {status_update.status}",
        "user_id": str(user_id),
        "status": status_update.status
    }


# Issue Management
@router.get("/issues", response_model=List[IssueDetails])
def list_issues(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    category: Optional[str] = Query(None, description="Filter by category"),
    db: Session = Depends(get_db)
):
    """List all issues"""
    query = db.query(Issue)

    if status:
        query = query.filter(Issue.status == status)

    if priority:
        query = query.filter(Issue.priority == priority)

    if category:
        query = query.filter(Issue.category == category)

    issues = query.offset(skip).limit(limit).all()

    details = []
    for issue in issues:
        # Get user information
        user = db.query(User).filter(User.id == issue.user_id).first()

        # Get department name if exists
        dept_name = None
        if issue.department_id:
            dept = db.query(Department).filter(
                Department.id == issue.department_id
            ).first()
            if dept:
                dept_name = dept.department_name

        # Get assigned user name if exists
        assigned_to_name = None
        if issue.assigned_to:
            assigned_user = db.query(User).filter(
                User.id == issue.assigned_to
            ).first()
            if assigned_user:
                assigned_to_name = assigned_user.name

        details.append(IssueDetails(
            issue_id=issue.id,
            title=issue.title,
            description=issue.description,
            category=issue.category,
            priority=issue.priority,
            status=issue.status,
            user_id=issue.user_id,
            user_name=user.name if user else None,
            user_email=user.email if user else None,
            department_id=issue.department_id,
            department_name=dept_name,
            assigned_to=issue.assigned_to,
            assigned_to_name=assigned_to_name,
            created_at=issue.created_at,
            updated_at=issue.updated_at,
            resolved_at=issue.resolved_at
        ))

    return details


@router.get("/issues/{issue_id}", response_model=IssueDetails)
def get_issue_details(
    issue_id: UUID,
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific issue"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    # Get user information
    user = db.query(User).filter(User.id == issue.user_id).first()

    # Get department name if exists
    dept_name = None
    if issue.department_id:
        dept = db.query(Department).filter(
            Department.id == issue.department_id
        ).first()
        if dept:
            dept_name = dept.department_name

    # Get assigned user name if exists
    assigned_to_name = None
    if issue.assigned_to:
        assigned_user = db.query(User).filter(
            User.id == issue.assigned_to
        ).first()
        if assigned_user:
            assigned_to_name = assigned_user.name

    return IssueDetails(
        issue_id=issue.id,
        title=issue.title,
        description=issue.description,
        category=issue.category,
        priority=issue.priority,
        status=issue.status,
        user_id=issue.user_id,
        user_name=user.name if user else None,
        user_email=user.email if user else None,
        department_id=issue.department_id,
        department_name=dept_name,
        assigned_to=issue.assigned_to,
        assigned_to_name=assigned_to_name,
        created_at=issue.created_at,
        updated_at=issue.updated_at,
        resolved_at=issue.resolved_at
    )


@router.put("/issues/{issue_id}/status")
def update_issue_status(
    issue_id: UUID,
    status_update: IssueStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update issue status"""
    issue = db.query(Issue).filter(Issue.id == issue_id).first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    issue.status = status_update.status
    issue.updated_at = datetime.utcnow()

    if status_update.assigned_to:
        issue.assigned_to = status_update.assigned_to

    if status_update.status == "resolved":
        issue.resolved_at = datetime.utcnow()

    if status_update.resolution_notes:
        issue.resolution_notes = status_update.resolution_notes

    db.commit()

    return {
        "success": True,
        "message": f"Issue status updated to {status_update.status}",
        "issue_id": str(issue_id),
        "status": status_update.status
    }


# Live Tracking WebSocket Endpoint
@router.websocket("/ws/live-tracking")
async def websocket_live_tracking(websocket: WebSocket, driverId: str = None):
    """WebSocket endpoint for real-time driver location tracking
    
    Args:
        websocket: WebSocket connection
        driverId: Optional driver ID to track specific driver
    """
    await websocket.accept()
    
    try:
        # If a specific driver ID is provided, track only that driver
        if driverId:
            driver_uuid = UUID(driverId)
            
            while True:
                # Get the latest location for the specified driver
                db = next(get_db())
                try:
                    latest_location = db.query(DriverLocation).filter(
                        DriverLocation.driver_id == driver_uuid
                    ).order_by(DriverLocation.timestamp.desc()).first()
                    
                    if latest_location:
                        # Format the location data
                        location_data = {
                            "driverId": str(latest_location.driver_id),
                            "busId": None,  # DriverLocation model doesn't have a bus_id attribute
                            "latitude": float(latest_location.latitude),
                            "longitude": float(latest_location.longitude),
                            "timestamp": latest_location.timestamp.isoformat(),
                            "speed": float(latest_location.speed) if latest_location.speed else None,
                            "heading": float(latest_location.heading) if latest_location.heading else None,
                            "accuracy": float(latest_location.accuracy) if latest_location.accuracy else None
                        }
                        
                        # Send the location data to the client
                        await websocket.send_json(location_data)
                    
                    # Wait before sending the next update (e.g., every 5 seconds)
                    await asyncio.sleep(5)
                
                finally:
                    db.close()
        
        else:
            # If no specific driver ID, broadcast all active driver locations
            while True:
                db = next(get_db())
                try:
                    # Get all active driver locations
                    active_locations = db.query(DriverLocation).join(Driver).filter(
                        Driver.current_status == "online"
                    ).order_by(DriverLocation.timestamp.desc()).all()
                    
                    # Format the location data
                    locations_data = []
                    for location in active_locations:
                        location_data = {
                            "driverId": str(location.driver_id),
                            "busId": None,  # DriverLocation model doesn't have a bus_id attribute
                            "latitude": float(location.latitude),
                            "longitude": float(location.longitude),
                            "timestamp": location.timestamp.isoformat(),
                            "speed": float(location.speed) if location.speed else None,
                            "heading": float(location.heading) if location.heading else None,
                            "accuracy": float(location.accuracy) if location.accuracy else None
                        }
                        locations_data.append(location_data)
                    
                    # Send all locations to the client
                    await websocket.send_json({"locations": locations_data})
                    
                    # Wait before sending the next update (e.g., every 10 seconds)
                    await asyncio.sleep(10)
                
                finally:
                    db.close()
    
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        await websocket.close(code=1011, reason=f"Internal server error: {str(e)}")
