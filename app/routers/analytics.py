from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, Date
from typing import List, Dict, Any
from datetime import datetime, date, timedelta
from ..core.database import get_db
from ..models.user import User
from ..models.driver import Driver
from ..models.bus import Bus
from ..models.trip import Trip
from ..models.department import Department
from ..models.issue import Issue
from ..models.request import Request as RequestModel

router = APIRouter()


@router.get("/users")
def get_user_analytics(db: Session = Depends(get_db)):
    """Get user analytics"""
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.account_status == "active").scalar()
    inactive_users = db.query(func.count(User.id)).filter(User.account_status == "inactive").scalar()
    suspended_users = db.query(func.count(User.id)).filter(User.account_status == "suspended").scalar()

    # User type distribution
    user_types = db.query(
        User.user_type,
        func.count(User.id).label('count')
    ).group_by(User.user_type).all()

    # User growth (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    new_users_30_days = db.query(func.count(User.id)).filter(
        User.created_at >= thirty_days_ago
    ).scalar()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users,
        "suspended_users": suspended_users,
        "user_type_distribution": {ut.user_type: ut.count for ut in user_types},
        "new_users_last_30_days": new_users_30_days
    }


@router.get("/drivers")
def get_driver_analytics(db: Session = Depends(get_db)):
    """Get driver analytics"""
    total_drivers = db.query(func.count(Driver.id)).scalar()
    online_drivers = db.query(func.count(Driver.id)).filter(Driver.current_status == "online").scalar()
    offline_drivers = db.query(func.count(Driver.id)).filter(Driver.current_status == "offline").scalar()

    # Average working hours
    avg_today_hours = db.query(func.avg(Driver.today_working_hours)).scalar() or 0
    avg_weekly_hours = db.query(func.avg(Driver.weekly_working_hours)).scalar() or 0

    # Drivers with assigned buses
    drivers_with_buses = db.query(func.count(Driver.id)).filter(
        Driver.assigned_bus_id.isnot(None)
    ).scalar()

    return {
        "total_drivers": total_drivers,
        "online_drivers": online_drivers,
        "offline_drivers": offline_drivers,
        "average_today_hours": float(avg_today_hours),
        "average_weekly_hours": float(avg_weekly_hours),
        "drivers_with_assigned_buses": drivers_with_buses,
        "drivers_without_buses": total_drivers - drivers_with_buses
    }


@router.get("/buses")
def get_bus_analytics(db: Session = Depends(get_db)):
    """Get bus analytics"""
    total_buses = db.query(func.count(Bus.id)).scalar()
    live_buses = db.query(func.count(Bus.id)).filter(Bus.current_status == "live").scalar()
    offline_buses = db.query(func.count(Bus.id)).filter(Bus.current_status == "offline").scalar()
    maintenance_buses = db.query(func.count(Bus.id)).filter(Bus.current_status == "maintenance").scalar()

    # Buses with assigned drivers
    buses_with_drivers = db.query(func.count(Bus.id)).filter(
        Bus.driver_id.isnot(None)
    ).scalar()

    # Department distribution
    dept_distribution = db.query(
        Bus.department_id,
        func.count(Bus.id).label('count')
    ).group_by(Bus.department_id).all()

    return {
        "total_buses": total_buses,
        "live_buses": live_buses,
        "offline_buses": offline_buses,
        "maintenance_buses": maintenance_buses,
        "buses_with_drivers": buses_with_drivers,
        "buses_without_drivers": total_buses - buses_with_drivers,
        "department_distribution": {str(dept): count for dept, count in dept_distribution}
    }


@router.get("/trips")
def get_trip_analytics(db: Session = Depends(get_db)):
    """Get trip analytics"""
    total_trips = db.query(func.count(Trip.id)).scalar()

    # Trips by status
    completed_trips = db.query(func.count(Trip.id)).filter(Trip.status == "completed").scalar()
    in_progress_trips = db.query(func.count(Trip.id)).filter(Trip.status == "in-progress").scalar()
    scheduled_trips = db.query(func.count(Trip.id)).filter(Trip.status == "scheduled").scalar()
    cancelled_trips = db.query(func.count(Trip.id)).filter(Trip.status == "cancelled").scalar()

    # Average metrics
    avg_distance = db.query(func.avg(Trip.total_distance)).scalar() or 0
    avg_duration = db.query(func.avg(Trip.total_duration)).scalar() or 0
    avg_passengers = db.query(func.avg(Trip.passenger_count)).scalar() or 0

    # Today's trips
    today = date.today()
    today_trips = db.query(func.count(Trip.id)).filter(Trip.date == today).scalar()

    # Yesterday's trips
    yesterday = date.today() - timedelta(days=1)
    yesterday_trips = db.query(func.count(Trip.id)).filter(Trip.date == yesterday).scalar()

    return {
        "total_trips": total_trips,
        "completed_trips": completed_trips,
        "in_progress_trips": in_progress_trips,
        "scheduled_trips": scheduled_trips,
        "cancelled_trips": cancelled_trips,
        "average_distance": float(avg_distance),
        "average_duration": float(avg_duration),
        "average_passengers": float(avg_passengers),
        "today_trips": today_trips,
        "yesterday_trips": yesterday_trips
    }


@router.get("/departments")
def get_department_analytics(db: Session = Depends(get_db)):
    """Get department analytics"""
    total_departments = db.query(func.count(Department.id)).scalar()

    # Get department-wise statistics
    dept_stats = []
    departments = db.query(Department).all()

    for dept in departments:
        dept_id = str(dept.id)

        # Count buses
        bus_count = db.query(func.count(Bus.id)).filter(Bus.department_id == dept_id).scalar()

        # Count drivers (assigned to buses in this department)
        buses = db.query(Bus).filter(Bus.department_id == dept_id).all()
        driver_ids = [bus.driver_id for bus in buses if bus.driver_id]
        driver_count = len(set(driver_ids))

        # Count routes
        route_count = db.query(func.count(Route.id)).filter(Route.department_id == dept_id).scalar()

        # Count trips
        trip_count = db.query(func.count(Trip.id)).join(Bus).filter(
            Bus.department_id == dept_id
        ).scalar()

        dept_stats.append({
            "department_id": dept_id,
            "department_name": dept.department_name,
            "bus_count": bus_count,
            "driver_count": driver_count,
            "route_count": route_count,
            "trip_count": trip_count
        })

    return {
        "total_departments": total_departments,
        "department_statistics": dept_stats
    }


@router.get("/historical")
def get_historical_analytics(
    days: int = 30,
    metric: str = "trips",
    db: Session = Depends(get_db)
):
    """Get historical analytics for the last N days"""
    if days > 365:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum days allowed is 365"
        )

    data = []
    today = date.today()

    for i in range(days):
        current_date = today - timedelta(days=i)

        if metric == "trips":
            count = db.query(func.count(Trip.id)).filter(
                Trip.date == current_date
            ).scalar()
        elif metric == "users":
            count = db.query(func.count(User.id)).filter(
                func.cast(User.created_at, Date) == current_date
            ).scalar()
        elif metric == "issues":
            count = db.query(func.count(Issue.id)).filter(
                func.cast(Issue.created_at, Date) == current_date
            ).scalar()
        elif metric == "requests":
            count = db.query(func.count(RequestModel.id)).filter(
                func.cast(RequestModel.created_at, Date) == current_date
            ).scalar()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid metric: {metric}"
            )

        data.append({
            "date": current_date.isoformat(),
            "count": count
        })

    # Return in chronological order
    return data[::-1]


@router.get("/reports/daily")
def get_daily_report(db: Session = Depends(get_db)):
    """Get daily report"""
    today = date.today()

    # User stats
    new_users_today = db.query(func.count(User.id)).filter(
        func.cast(User.created_at, Date) == today
    ).scalar()

    # Trip stats
    trips_today = db.query(func.count(Trip.id)).filter(Trip.date == today).scalar()
    completed_today = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.date == today,
            Trip.status == "completed"
        )
    ).scalar()

    # Bus stats
    live_buses = db.query(func.count(Bus.id)).filter(Bus.current_status == "live").scalar()

    # Issue stats
    new_issues_today = db.query(func.count(Issue.id)).filter(
        func.cast(Issue.created_at, Date) == today
    ).scalar()

    # Request stats
    new_requests_today = db.query(func.count(RequestModel.id)).filter(
        func.cast(RequestModel.created_at, Date) == today
    ).scalar()

    return {
        "date": today.isoformat(),
        "new_users": new_users_today,
        "trips": {
            "total": trips_today,
            "completed": completed_today
        },
        "live_buses": live_buses,
        "new_issues": new_issues_today,
        "new_requests": new_requests_today
    }


@router.get("/reports/weekly")
def get_weekly_report(db: Session = Depends(get_db)):
    """Get weekly report"""
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    # User stats
    new_users_week = db.query(func.count(User.id)).filter(
        User.created_at >= week_start,
        User.created_at <= week_end
    ).scalar()

    # Trip stats
    trips_week = db.query(func.count(Trip.id)).filter(
        Trip.date >= week_start,
        Trip.date <= week_end
    ).scalar()

    completed_week = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.date >= week_start,
            Trip.date <= week_end,
            Trip.status == "completed"
        )
    ).scalar()

    # Bus stats
    avg_live_buses = db.query(func.count(Bus.id)).filter(
        Bus.current_status == "live"
    ).scalar()

    # Issue stats
    new_issues_week = db.query(func.count(Issue.id)).filter(
        Issue.created_at >= week_start,
        Issue.created_at <= week_end
    ).scalar()

    # Request stats
    new_requests_week = db.query(func.count(RequestModel.id)).filter(
        RequestModel.created_at >= week_start,
        RequestModel.created_at <= week_end
    ).scalar()

    return {
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "new_users": new_users_week,
        "trips": {
            "total": trips_week,
            "completed": completed_week
        },
        "live_buses": avg_live_buses,
        "new_issues": new_issues_week,
        "new_requests": new_requests_week
    }


@router.get("/reports/monthly")
def get_monthly_report(db: Session = Depends(get_db)):
    """Get monthly report"""
    today = date.today()
    month_start = today.replace(day=1)

    # User stats
    new_users_month = db.query(func.count(User.id)).filter(
        User.created_at >= month_start
    ).scalar()

    # Trip stats
    trips_month = db.query(func.count(Trip.id)).filter(
        Trip.date >= month_start
    ).scalar()

    completed_month = db.query(func.count(Trip.id)).filter(
        and_(
            Trip.date >= month_start,
            Trip.status == "completed"
        )
    ).scalar()

    # Bus stats
    avg_live_buses = db.query(func.count(Bus.id)).filter(
        Bus.current_status == "live"
    ).scalar()

    # Issue stats
    new_issues_month = db.query(func.count(Issue.id)).filter(
        Issue.created_at >= month_start
    ).scalar()

    # Request stats
    new_requests_month = db.query(func.count(RequestModel.id)).filter(
        RequestModel.created_at >= month_start
    ).scalar()

    return {
        "month": today.month,
        "year": today.year,
        "month_start": month_start.isoformat(),
        "new_users": new_users_month,
        "trips": {
            "total": trips_month,
            "completed": completed_month
        },
        "live_buses": avg_live_buses,
        "new_issues": new_issues_month,
        "new_requests": new_requests_month
    }
