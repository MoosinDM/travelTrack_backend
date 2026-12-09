
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from uuid import UUID
import logging
import json

from ..core.database import get_db
from ..core.dependencies import get_current_user_id
from ..models.department import Department
from ..models.driver import Driver
from ..models.route import Route
from ..models.route_assignment import RouteAssignment
from ..models.route_schedule import RouteSchedule
from ..models.city import City
from ..schemas.department_routes_admin import (
    # Individual Driver Assignment
    DriverRouteAssignmentRequest,
    DriverScheduleAssignmentRequest,
    # Bulk Assignment
    BulkDriverRouteAssignmentRequest,
    BulkDriverScheduleAssignmentRequest,
    BulkDriverAssignmentDeleteRequest,
    BulkDriverAssignmentModifyRequest,
    # Responses
    DriverAssignmentResponse,
    BulkDriverAssignmentResponse,
    BulkAssignmentResult,
    AvailableRouteResponse,
    # Master Routes
    MasterRouteCreate,
    MasterRouteUpdate,
    MasterRouteResponse,
    MasterRouteListResponse,
    # Master Schedules
    MasterScheduleCreate,
    MasterScheduleUpdate,
    MasterScheduleResponse,
    MasterScheduleListResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ==================== Helper Functions ====================

def validate_date_format(date_str: str) -> bool:
    """Validate date format is YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def to_uuid(value: str) -> UUID:
    """Convert a string to UUID with error handling"""
    if value is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_UUID",
                    "message": "UUID value is required"
                }
            })
    try:
        return UUID(value)
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_UUID",
                    "message": "Invalid UUID format"
                }
            }
        )


def validate_department_access(department_id: UUID, user_id: str, db: Session) -> Department:
    """Validate that the user has access to the department"""
    # Check if department exists
    department = db.query(Department).filter(Department.id == department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DEPARTMENT_NOT_FOUND",
                    "message": "Department not found"
                }
            }
        )

    # TODO: Add authorization check here to verify user is admin of this department
    # For now, we'll allow any authenticated user

    return department


def validate_driver_in_department(driver_id: UUID, department_id: UUID, db: Session) -> Driver:
    """Validate that the driver belongs to the department"""
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver not found"
                }
            }
        )

    if driver.department_id != department_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_IN_DEPARTMENT",
                    "message": "Driver does not belong to this department"
                }
            }
        )

    return driver


# ==================== Individual Driver Assignment Endpoints ====================

@router.post("/{department_id}/drivers/{driver_id}/assign-route", response_model=DriverAssignmentResponse)
def assign_route_to_driver(
    department_id: str,
    driver_id: str,
    assignment_data: DriverRouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a route to a specific driver in a department

    Args:
        department_id: The ID of the department
        driver_id: The ID of the driver
        assignment_data: Route assignment details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        DriverAssignmentResponse: Assignment details
    """
    logger.info(f"Assigning route to driver {driver_id} in department {department_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    driver_uuid = to_uuid(driver_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate driver belongs to department
    driver = validate_driver_in_department(driver_uuid, department_uuid, db)

    # Validate route exists
    route = db.query(Route).filter(Route.id == assignment_data.route_id).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found or not active"
                }
            }
        )

    # Validate date format
    if not validate_date_format(assignment_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate bus_type
    valid_bus_types = ['all_stops', 'non_stop', 'limited_stops', 'express']
    if assignment_data.bus_type not in valid_bus_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_BUS_TYPE",
                    "message": f"Invalid bus_type. Must be one of: {', '.join(valid_bus_types)}"
                }
            }
        )

    # Check for existing assignment
    existing_assignment = db.query(RouteAssignment).filter(
        RouteAssignment.driver_id == driver_uuid,
        RouteAssignment.date == assignment_data.date,
        RouteAssignment.status.in_(['assigned', 'updated'])
    ).first()

    if existing_assignment:
        # Update existing assignment
        existing_assignment.route_id = assignment_data.route_id
        existing_assignment.start_time = assignment_data.start_time
        existing_assignment.end_time = assignment_data.end_time
        existing_assignment.bus_type = assignment_data.bus_type
        existing_assignment.assigned_by = assignment_data.assigned_by
        existing_assignment.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(existing_assignment)

        return DriverAssignmentResponse(
            success=True,
            message="Route assignment updated successfully",
            data={
                "assignment": {
                    "id": str(existing_assignment.id),
                    "driver_id": str(driver_uuid),
                    "route_id": str(existing_assignment.route_id),
                    "date": existing_assignment.date,
                    "start_time": existing_assignment.start_time.isoformat() if existing_assignment.start_time else None,
                    "end_time": existing_assignment.end_time.isoformat() if existing_assignment.end_time else None,
                    "bus_type": existing_assignment.bus_type,
                    "status": existing_assignment.status,
                    "assigned_by": existing_assignment.assigned_by,
                    "updated_at": existing_assignment.updated_at.isoformat() if existing_assignment.updated_at else None
                }
            }
        )

    # Create new assignment
    new_assignment = RouteAssignment(
        driver_id=driver_uuid,
        route_id=assignment_data.route_id,
        date=assignment_data.date,
        start_time=assignment_data.start_time,
        end_time=assignment_data.end_time,
        bus_type=assignment_data.bus_type,
        assigned_by=assignment_data.assigned_by,
        department_id=department_uuid
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    return DriverAssignmentResponse(
        success=True,
        message="Route assigned to driver successfully",
        data={
            "assignment": {
                "id": str(new_assignment.id),
                "driver_id": str(driver_uuid),
                "route_id": str(new_assignment.route_id),
                "date": new_assignment.date,
                "start_time": new_assignment.start_time.isoformat() if new_assignment.start_time else None,
                "end_time": new_assignment.end_time.isoformat() if new_assignment.end_time else None,
                "bus_type": new_assignment.bus_type,
                "status": new_assignment.status,
                "assigned_by": new_assignment.assigned_by,
                "created_at": new_assignment.assigned_at.isoformat() if new_assignment.assigned_at else None
            }
        }
    )


@router.post("/{department_id}/drivers/{driver_id}/assign-schedule", response_model=DriverAssignmentResponse)
def assign_schedule_to_driver(
    department_id: str,
    driver_id: str,
    assignment_data: DriverScheduleAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Assign a schedule to a specific driver in a department

    Args:
        department_id: The ID of the department
        driver_id: The ID of the driver
        assignment_data: Schedule assignment details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        DriverAssignmentResponse: Assignment details
    """
    logger.info(f"Assigning schedule to driver {driver_id} in department {department_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    driver_uuid = to_uuid(driver_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate driver belongs to department
    driver = validate_driver_in_department(driver_uuid, department_uuid, db)

    # Validate route exists
    route = db.query(Route).filter(Route.id == assignment_data.route_id).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found or not active"
                }
            }
        )

    # Validate city exists
    city = db.query(City).filter(City.id == assignment_data.city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "CITY_NOT_FOUND",
                    "message": "City not found"
                }
            }
        )

    # Validate date format
    if not validate_date_format(assignment_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate city_type
    valid_city_types = ['from_city', 'to_city', 'via_city']
    if assignment_data.city_type not in valid_city_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_CITY_TYPE",
                    "message": f"Invalid city_type. Must be one of: {', '.join(valid_city_types)}"
                }
            }
        )

    # Check for existing schedule
    existing_schedule = db.query(RouteSchedule).filter(
        RouteSchedule.driver_id == driver_uuid,
        RouteSchedule.route_id == assignment_data.route_id,
        RouteSchedule.date == assignment_data.date,
        RouteSchedule.city_id == assignment_data.city_id,
        RouteSchedule.city_type == assignment_data.city_type
    ).first()

    if existing_schedule:
        # Update existing schedule
        existing_schedule.departure_times = assignment_data.departure_times
        existing_schedule.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(existing_schedule)

        return DriverAssignmentResponse(
            success=True,
            message="Schedule updated successfully",
            data={
                "schedule": {
                    "id": str(existing_schedule.id),
                    "driver_id": str(driver_uuid),
                    "route_id": str(existing_schedule.route_id),
                    "date": existing_schedule.date,
                    "departure_times": existing_schedule.departure_times,
                    "city_id": str(existing_schedule.city_id),
                    "city_name": city.name,
                    "city_type": existing_schedule.city_type,
                    "status": existing_schedule.status,
                    "updated_at": existing_schedule.updated_at.isoformat() if existing_schedule.updated_at else None
                }
            }
        )

    # Create new schedule
    new_schedule = RouteSchedule(
        driver_id=driver_uuid,
        route_id=assignment_data.route_id,
        date=assignment_data.date,
        departure_times=assignment_data.departure_times,
        city_id=assignment_data.city_id,
        city_type=assignment_data.city_type,
        status="active"
    )

    db.add(new_schedule)
    db.commit()
    db.refresh(new_schedule)

    return DriverAssignmentResponse(
        success=True,
        message="Schedule assigned to driver successfully",
        data={
            "schedule": {
                "id": str(new_schedule.id),
                "driver_id": str(driver_uuid),
                "route_id": str(new_schedule.route_id),
                "date": new_schedule.date,
                "departure_times": new_schedule.departure_times,
                "city_id": str(new_schedule.city_id),
                "city_name": city.name,
                "city_type": new_schedule.city_type,
                "status": new_schedule.status,
                "created_at": new_schedule.created_at.isoformat() if new_schedule.created_at else None
            }
        }
    )


# ==================== Bulk Assignment Endpoints ====================

@router.post("/{department_id}/drivers/bulk-assign-route", response_model=BulkDriverAssignmentResponse)
def bulk_assign_route_to_drivers(
    department_id: str,
    assignment_data: BulkDriverRouteAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Bulk assign a route to multiple drivers in a department

    Args:
        department_id: The ID of the department
        assignment_data: Bulk assignment details including list of driver IDs
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        BulkDriverAssignmentResponse: Summary of bulk assignment operation
    """
    logger.info(f"Bulk assigning route to drivers in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate route exists
    route = db.query(Route).filter(Route.id == assignment_data.route_id).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found or not active"
                }
            }
        )

    # Validate date format
    if not validate_date_format(assignment_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate bus_type
    valid_bus_types = ['all_stops', 'non_stop', 'limited_stops', 'express']
    if assignment_data.bus_type not in valid_bus_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_BUS_TYPE",
                    "message": f"Invalid bus_type. Must be one of: {', '.join(valid_bus_types)}"
                }
            }
        )

    # Process bulk assignment
    results = []
    successful_count = 0
    failed_count = 0

    for driver_id in assignment_data.driver_ids:
        try:
            # Validate driver belongs to department
            driver = validate_driver_in_department(driver_id, department_uuid, db)

            # Check for existing assignment
            existing_assignment = db.query(RouteAssignment).filter(
                RouteAssignment.driver_id == driver_id,
                RouteAssignment.date == assignment_data.date,
                RouteAssignment.status.in_(['assigned', 'updated'])
            ).first()

            if existing_assignment:
                # Update existing assignment
                existing_assignment.route_id = assignment_data.route_id
                existing_assignment.start_time = assignment_data.start_time
                existing_assignment.end_time = assignment_data.end_time
                existing_assignment.bus_type = assignment_data.bus_type
                existing_assignment.assigned_by = assignment_data.assigned_by
                existing_assignment.updated_at = datetime.utcnow()

                db.commit()
                db.refresh(existing_assignment)

                results.append(BulkAssignmentResult(
                    driver_id=driver_id,
                    success=True,
                    message="Route assignment updated successfully",
                    assignment_id=existing_assignment.id
                ))
            else:
                # Create new assignment
                new_assignment = RouteAssignment(
                    driver_id=driver_id,
                    route_id=assignment_data.route_id,
                    date=assignment_data.date,
                    start_time=assignment_data.start_time,
                    end_time=assignment_data.end_time,
                    bus_type=assignment_data.bus_type,
                    assigned_by=assignment_data.assigned_by,
                    department_id=department_uuid
                )

                db.add(new_assignment)
                db.commit()
                db.refresh(new_assignment)

                results.append(BulkAssignmentResult(
                    driver_id=driver_id,
                    success=True,
                    message="Route assigned successfully",
                    assignment_id=new_assignment.id
                ))

            successful_count += 1
        except Exception as e:
            logger.error(f"Error assigning route to driver {driver_id}: {str(e)}")
            results.append(BulkAssignmentResult(
                driver_id=driver_id,
                success=False,
                message=str(e)
            ))
            failed_count += 1

    return BulkDriverAssignmentResponse(
        success=True,
        message=f"Bulk route assignment completed: {successful_count} successful, {failed_count} failed",
        data={"results": [r.dict() for r in results]},
        summary={
            "total": len(assignment_data.driver_ids),
            "successful": successful_count,
            "failed": failed_count
        }
    )


@router.post("/{department_id}/drivers/bulk-assign-schedule", response_model=BulkDriverAssignmentResponse)
def bulk_assign_schedule_to_drivers(
    department_id: str,
    assignment_data: BulkDriverScheduleAssignmentRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Bulk assign a schedule to multiple drivers in a department

    Args:
        department_id: The ID of the department
        assignment_data: Bulk assignment details including list of driver IDs
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        BulkDriverAssignmentResponse: Summary of bulk assignment operation
    """
    logger.info(f"Bulk assigning schedule to drivers in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate route exists
    route = db.query(Route).filter(Route.id == assignment_data.route_id).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found or not active"
                }
            }
        )

    # Validate city exists
    city = db.query(City).filter(City.id == assignment_data.city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "CITY_NOT_FOUND",
                    "message": "City not found"
                }
            }
        )

    # Validate date format
    if not validate_date_format(assignment_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate city_type
    valid_city_types = ['from_city', 'to_city', 'via_city']
    if assignment_data.city_type not in valid_city_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_CITY_TYPE",
                    "message": f"Invalid city_type. Must be one of: {', '.join(valid_city_types)}"
                }
            }
        )

    # Process bulk assignment
    results = []
    successful_count = 0
    failed_count = 0

    for driver_id in assignment_data.driver_ids:
        try:
            # Validate driver belongs to department
            driver = validate_driver_in_department(driver_id, department_uuid, db)

            # Check for existing schedule
            existing_schedule = db.query(RouteSchedule).filter(
                RouteSchedule.driver_id == driver_id,
                RouteSchedule.route_id == assignment_data.route_id,
                RouteSchedule.date == assignment_data.date,
                RouteSchedule.city_id == assignment_data.city_id,
                RouteSchedule.city_type == assignment_data.city_type
            ).first()

            if existing_schedule:
                # Update existing schedule
                existing_schedule.departure_times = assignment_data.departure_times
                existing_schedule.updated_at = datetime.utcnow()

                db.commit()
                db.refresh(existing_schedule)

                results.append(BulkAssignmentResult(
                    driver_id=driver_id,
                    success=True,
                    message="Schedule updated successfully",
                    assignment_id=existing_schedule.id
                ))
            else:
                # Create new schedule
                new_schedule = RouteSchedule(
                    driver_id=driver_id,
                    route_id=assignment_data.route_id,
                    date=assignment_data.date,
                    departure_times=assignment_data.departure_times,
                    city_id=assignment_data.city_id,
                    city_type=assignment_data.city_type,
                    status="active"
                )

                db.add(new_schedule)
                db.commit()
                db.refresh(new_schedule)

                results.append(BulkAssignmentResult(
                    driver_id=driver_id,
                    success=True,
                    message="Schedule assigned successfully",
                    assignment_id=new_schedule.id
                ))

            successful_count += 1
        except Exception as e:
            logger.error(f"Error assigning schedule to driver {driver_id}: {str(e)}")
            results.append(BulkAssignmentResult(
                driver_id=driver_id,
                success=False,
                message=str(e)
            ))
            failed_count += 1

    return BulkDriverAssignmentResponse(
        success=True,
        message=f"Bulk schedule assignment completed: {successful_count} successful, {failed_count} failed",
        data={"results": [r.dict() for r in results]},
        summary={
            "total": len(assignment_data.driver_ids),
            "successful": successful_count,
            "failed": failed_count
        }
    )


@router.delete("/{department_id}/drivers/bulk-delete-assignments", response_model=BulkDriverAssignmentResponse)
def bulk_delete_driver_assignments(
    department_id: str,
    delete_data: BulkDriverAssignmentDeleteRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Bulk delete driver route assignments in a department

    Args:
        department_id: The ID of the department
        delete_data: List of assignment IDs to delete
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        BulkDriverAssignmentResponse: Summary of bulk delete operation
    """
    logger.info(f"Bulk deleting assignments in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Process bulk delete
    results = []
    successful_count = 0
    failed_count = 0

    for assignment_id in delete_data.assignment_ids:
        try:
            # Get assignment
            assignment = db.query(RouteAssignment).filter(RouteAssignment.id == assignment_id).first()

            if not assignment:
                results.append(BulkAssignmentResult(
                    driver_id=UUID('00000000-0000-0000-0000-000000000000'),
                    success=False,
                    message="Assignment not found"
                ))
                failed_count += 1
                continue

            # Verify assignment belongs to this department
            if assignment.department_id != department_uuid:
                results.append(BulkAssignmentResult(
                    driver_id=assignment.driver_id if assignment.driver_id else UUID('00000000-0000-0000-0000-000000000000'),
                    success=False,
                    message="Assignment does not belong to this department"
                ))
                failed_count += 1
                continue

            # Delete assignment
            db.delete(assignment)
            db.commit()

            results.append(BulkAssignmentResult(
                driver_id=assignment.driver_id if assignment.driver_id else UUID('00000000-0000-0000-0000-000000000000'),
                success=True,
                message="Assignment deleted successfully",
                assignment_id=assignment_id
            ))
            successful_count += 1
        except Exception as e:
            logger.error(f"Error deleting assignment {assignment_id}: {str(e)}")
            results.append(BulkAssignmentResult(
                driver_id=UUID('00000000-0000-0000-0000-000000000000'),
                success=False,
                message=str(e)
            ))
            failed_count += 1

    return BulkDriverAssignmentResponse(
        success=True,
        message=f"Bulk delete completed: {successful_count} successful, {failed_count} failed",
        data={"results": [r.dict() for r in results]},
        summary={
            "total": len(delete_data.assignment_ids),
            "successful": successful_count,
            "failed": failed_count
        }
    )


@router.put("/{department_id}/drivers/bulk-modify-assignments", response_model=BulkDriverAssignmentResponse)
def bulk_modify_driver_assignments(
    department_id: str,
    modify_data: BulkDriverAssignmentModifyRequest,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Bulk modify driver route assignments in a department

    Args:
        department_id: The ID of the department
        modify_data: Assignment IDs and fields to modify
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        BulkDriverAssignmentResponse: Summary of bulk modify operation
    """
    logger.info(f"Bulk modifying assignments in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate bus_type if provided
    if modify_data.bus_type:
        valid_bus_types = ['all_stops', 'non_stop', 'limited_stops', 'express']
        if modify_data.bus_type not in valid_bus_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_BUS_TYPE",
                        "message": f"Invalid bus_type. Must be one of: {', '.join(valid_bus_types)}"
                    }
                }
            )

    # Validate date format if provided
    if modify_data.date and not validate_date_format(modify_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate route if provided
    if modify_data.route_id:
        route = db.query(Route).filter(Route.id == modify_data.route_id).first()
        if not route or route.status != "active":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "ROUTE_NOT_FOUND",
                        "message": "Route not found or not active"
                    }
                }
            )

    # Process bulk modify
    results = []
    successful_count = 0
    failed_count = 0

    for assignment_id in modify_data.assignment_ids:
        try:
            # Get assignment
            assignment = db.query(RouteAssignment).filter(RouteAssignment.id == assignment_id).first()

            if not assignment:
                results.append(BulkAssignmentResult(
                    driver_id=UUID('00000000-0000-0000-0000-000000000000'),
                    success=False,
                    message="Assignment not found"
                ))
                failed_count += 1
                continue

            # Verify assignment belongs to this department
            if assignment.department_id != department_uuid:
                results.append(BulkAssignmentResult(
                    driver_id=assignment.driver_id if assignment.driver_id else UUID('00000000-0000-0000-0000-000000000000'),
                    success=False,
                    message="Assignment does not belong to this department"
                ))
                failed_count += 1
                continue

            # Update assignment fields
            if modify_data.route_id:
                assignment.route_id = modify_data.route_id
            if modify_data.date:
                assignment.date = modify_data.date
            if modify_data.start_time:
                assignment.start_time = modify_data.start_time
            if modify_data.end_time:
                assignment.end_time = modify_data.end_time
            if modify_data.bus_type:
                assignment.bus_type = modify_data.bus_type
            if modify_data.status:
                assignment.status = modify_data.status

            assignment.updated_at = datetime.utcnow()

            db.commit()
            db.refresh(assignment)

            results.append(BulkAssignmentResult(
                driver_id=assignment.driver_id if assignment.driver_id else UUID('00000000-0000-0000-0000-000000000000'),
                success=True,
                message="Assignment modified successfully",
                assignment_id=assignment_id
            ))
            successful_count += 1
        except Exception as e:
            logger.error(f"Error modifying assignment {assignment_id}: {str(e)}")
            results.append(BulkAssignmentResult(
                driver_id=UUID('00000000-0000-0000-0000-000000000000'),
                success=False,
                message=str(e)
            ))
            failed_count += 1

    return BulkDriverAssignmentResponse(
        success=True,
        message=f"Bulk modify completed: {successful_count} successful, {failed_count} failed",
        data={"results": [r.dict() for r in results]},
        summary={
            "total": len(modify_data.assignment_ids),
            "successful": successful_count,
            "failed": failed_count
        }
    )


# ==================== Master Routes Management Endpoints ====================

@router.post("/{department_id}/master-routes", response_model=MasterRouteResponse)
def create_master_route(
    department_id: str,
    route_data: MasterRouteCreate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a new master route

    Args:
        department_id: The ID of the department
        route_data: Route details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterRouteResponse: Created route details
    """
    logger.info(f"Creating master route in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate cities exist
    from_city = db.query(City).filter(City.id == route_data.from_city_id).first()
    if not from_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "FROM_CITY_NOT_FOUND",
                    "message": "From city not found"
                }
            }
        )

    to_city = db.query(City).filter(City.id == route_data.to_city_id).first()
    if not to_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "TO_CITY_NOT_FOUND",
                    "message": "To city not found"
                }
            }
        )

    # Validate via cities if provided
    if route_data.via_cities:
        for city_id in route_data.via_cities:
            city = db.query(City).filter(City.id == city_id).first()
            if not city:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail={
                        "success": False,
                        "error": {
                            "code": "VIA_CITY_NOT_FOUND",
                            "message": f"Via city {city_id} not found"
                        }
                    }
                )

    # Create route
    new_route = Route(
        route_name=route_data.route_name,
        route_code=route_data.route_code,
        route_type=route_data.route_type,
        bus_type=route_data.bus_type,
        from_city_id=route_data.from_city_id,
        to_city_id=route_data.to_city_id,
        via_cities=json.dumps(route_data.via_cities) if route_data.via_cities else None,
        start_latitude=route_data.start_latitude,
        start_longitude=route_data.start_longitude,
        end_latitude=route_data.end_latitude,
        end_longitude=route_data.end_longitude,
        waypoints=json.dumps(route_data.waypoints) if route_data.waypoints else None,
        total_distance=route_data.total_distance,
        estimated_duration=route_data.estimated_duration,
        department_id=route_data.department_id,
        status=route_data.status
    )

    db.add(new_route)
    db.commit()
    db.refresh(new_route)

    return MasterRouteResponse(
        id=new_route.id,
        route_name=new_route.route_name,
        route_code=new_route.route_code,
        route_type=new_route.route_type,
        bus_type=new_route.bus_type,
        from_city_id=new_route.from_city_id,
        to_city_id=new_route.to_city_id,
        via_cities=new_route.via_cities,
        start_latitude=float(new_route.start_latitude) if new_route.start_latitude else 0,
        start_longitude=float(new_route.start_longitude) if new_route.start_longitude else 0,
        end_latitude=float(new_route.end_latitude) if new_route.end_latitude else 0,
        end_longitude=float(new_route.end_longitude) if new_route.end_longitude else 0,
        waypoints=new_route.waypoints,
        total_distance=float(new_route.total_distance) if new_route.total_distance else None,
        estimated_duration=new_route.estimated_duration,
        department_id=new_route.department_id,
        status=new_route.status,
        created_at=new_route.created_at,
        updated_at=new_route.updated_at
    )


@router.get("/{department_id}/master-routes", response_model=MasterRouteListResponse)
def get_master_routes(
    department_id: str,
    route_type: Optional[str] = Query(None, description="Filter by route type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get all master routes with optional filtering

    Args:
        department_id: The ID of the department
        route_type: Optional filter by route type
        status: Optional filter by status
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterRouteListResponse: List of routes
    """
    logger.info(f"Getting master routes for department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Build query
    query = db.query(Route)

    # Apply filters
    if route_type:
        query = query.filter(Route.route_type == route_type)
    if status:
        query = query.filter(Route.status == status)

    # Get routes
    routes = query.all()

    # Format response
    route_list = []
    for route in routes:
        route_list.append({
            "id": str(route.id),
            "route_name": route.route_name,
            "route_code": route.route_code,
            "route_type": route.route_type,
            "bus_type": route.bus_type,
            "from_city_id": str(route.from_city_id) if route.from_city_id else None,
            "to_city_id": str(route.to_city_id) if route.to_city_id else None,
            "via_cities": route.via_cities,
            "start_latitude": float(route.start_latitude) if route.start_latitude else 0,
            "start_longitude": float(route.start_longitude) if route.start_longitude else 0,
            "end_latitude": float(route.end_latitude) if route.end_latitude else 0,
            "end_longitude": float(route.end_longitude) if route.end_longitude else 0,
            "waypoints": route.waypoints,
            "total_distance": float(route.total_distance) if route.total_distance else None,
            "estimated_duration": route.estimated_duration,
            "department_id": str(route.department_id) if route.department_id else None,
            "status": route.status,
            "created_at": route.created_at.isoformat() if route.created_at else None,
            "updated_at": route.updated_at.isoformat() if route.updated_at else None
        })

    return MasterRouteListResponse(
        success=True,
        message="Master routes retrieved successfully",
        data={
            "routes": route_list,
            "total": len(route_list)
        }
    )


@router.get("/{department_id}/master-routes/{route_id}", response_model=MasterRouteResponse)
def get_master_route(
    department_id: str,
    route_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get a specific master route by ID

    Args:
        department_id: The ID of the department
        route_id: The ID of the route
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterRouteResponse: Route details
    """
    logger.info(f"Getting master route {route_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    route_uuid = to_uuid(route_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get route
    route = db.query(Route).filter(Route.id == route_uuid).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found"
                }
            }
        )

    return MasterRouteResponse(
        id=route.id,
        route_name=route.route_name,
        route_code=route.route_code,
        route_type=route.route_type,
        bus_type=route.bus_type,
        from_city_id=route.from_city_id,
        to_city_id=route.to_city_id,
        via_cities=route.via_cities,
        start_latitude=float(route.start_latitude) if route.start_latitude else 0,
        start_longitude=float(route.start_longitude) if route.start_longitude else 0,
        end_latitude=float(route.end_latitude) if route.end_latitude else 0,
        end_longitude=float(route.end_longitude) if route.end_longitude else 0,
        waypoints=route.waypoints,
        total_distance=float(route.total_distance) if route.total_distance else None,
        estimated_duration=route.estimated_duration,
        department_id=route.department_id,
        status=route.status,
        created_at=route.created_at,
        updated_at=route.updated_at
    )


@router.put("/{department_id}/master-routes/{route_id}", response_model=MasterRouteResponse)
def update_master_route(
    department_id: str,
    route_id: str,
    route_data: MasterRouteUpdate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Update a master route

    Args:
        department_id: The ID of the department
        route_id: The ID of the route
        route_data: Fields to update
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterRouteResponse: Updated route details
    """
    logger.info(f"Updating master route {route_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    route_uuid = to_uuid(route_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get route
    route = db.query(Route).filter(Route.id == route_uuid).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found"
                }
            }
        )

    # Validate cities if provided
    if route_data.from_city_id:
        from_city = db.query(City).filter(City.id == route_data.from_city_id).first()
        if not from_city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "FROM_CITY_NOT_FOUND",
                        "message": "From city not found"
                    }
                }
            )

    if route_data.to_city_id:
        to_city = db.query(City).filter(City.id == route_data.to_city_id).first()
        if not to_city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error": {
                        "code": "TO_CITY_NOT_FOUND",
                        "message": "To city not found"
                    }
                }
            )

    # Validate via cities if provided
    if route_data.via_cities:
        for city_id in route_data.via_cities:
            city = db.query(City).filter(City.id == city_id).first()
            if not city:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail={
                        "success": False,
                        "error": {
                            "code": "VIA_CITY_NOT_FOUND",
                            "message": f"Via city {city_id} not found"
                        }
                    }
                )

    # Update route fields
    if route_data.route_name:
        route.route_name = route_data.route_name
    if route_data.route_code:
        route.route_code = route_data.route_code
    if route_data.route_type:
        route.route_type = route_data.route_type
    if route_data.bus_type:
        route.bus_type = route_data.bus_type
    if route_data.from_city_id:
        route.from_city_id = route_data.from_city_id
    if route_data.to_city_id:
        route.to_city_id = route_data.to_city_id
    if route_data.via_cities is not None:
        route.via_cities = json.dumps(route_data.via_cities) if route_data.via_cities else None
    if route_data.start_latitude is not None:
        route.start_latitude = route_data.start_latitude
    if route_data.start_longitude is not None:
        route.start_longitude = route_data.start_longitude
    if route_data.end_latitude is not None:
        route.end_latitude = route_data.end_latitude
    if route_data.end_longitude is not None:
        route.end_longitude = route_data.end_longitude
    if route_data.waypoints is not None:
        route.waypoints = json.dumps(route_data.waypoints) if route_data.waypoints else None
    if route_data.total_distance is not None:
        route.total_distance = route_data.total_distance
    if route_data.estimated_duration is not None:
        route.estimated_duration = route_data.estimated_duration
    if route_data.status:
        route.status = route_data.status

    route.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(route)

    return MasterRouteResponse(
        id=route.id,
        route_name=route.route_name,
        route_code=route.route_code,
        route_type=route.route_type,
        bus_type=route.bus_type,
        from_city_id=route.from_city_id,
        to_city_id=route.to_city_id,
        via_cities=route.via_cities,
        start_latitude=float(route.start_latitude) if route.start_latitude else 0,
        start_longitude=float(route.start_longitude) if route.start_longitude else 0,
        end_latitude=float(route.end_latitude) if route.end_latitude else 0,
        end_longitude=float(route.end_longitude) if route.end_longitude else 0,
        waypoints=route.waypoints,
        total_distance=float(route.total_distance) if route.total_distance else None,
        estimated_duration=route.estimated_duration,
        department_id=route.department_id,
        status=route.status,
        created_at=route.created_at,
        updated_at=route.updated_at
    )


@router.delete("/{department_id}/master-routes/{route_id}")
def delete_master_route(
    department_id: str,
    route_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Delete a master route

    Args:
        department_id: The ID of the department
        route_id: The ID of the route
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Success message
    """
    logger.info(f"Deleting master route {route_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    route_uuid = to_uuid(route_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get route
    route = db.query(Route).filter(Route.id == route_uuid).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found"
                }
            }
        )

    # Check for active assignments
    active_assignments = db.query(RouteAssignment).filter(
        RouteAssignment.route_id == route_uuid,
        RouteAssignment.status.in_(['assigned', 'updated'])
    ).count()

    if active_assignments > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_HAS_ACTIVE_ASSIGNMENTS",
                    "message": f"Cannot delete route with {active_assignments} active assignments"
                }
            }
        )

    # Delete route
    db.delete(route)
    db.commit()

    return {
        "success": True,
        "message": "Route deleted successfully"
    }


# ==================== Master Schedules Management Endpoints ====================

@router.post("/{department_id}/master-schedules", response_model=MasterScheduleResponse)
def create_master_schedule(
    department_id: str,
    schedule_data: MasterScheduleCreate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a new master schedule

    Args:
        department_id: The ID of the department
        schedule_data: Schedule details
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterScheduleResponse: Created schedule details
    """
    logger.info(f"Creating master schedule in department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Validate route exists
    route = db.query(Route).filter(Route.id == schedule_data.route_id).first()
    if not route or route.status != "active":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "ROUTE_NOT_FOUND",
                    "message": "Route not found or not active"
                }
            }
        )

    # Validate city exists
    city = db.query(City).filter(City.id == schedule_data.city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "CITY_NOT_FOUND",
                    "message": "City not found"
                }
            }
        )

    # Validate date format
    if not validate_date_format(schedule_data.date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate city_type
    valid_city_types = ['from_city', 'to_city', 'via_city']
    if schedule_data.city_type not in valid_city_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_CITY_TYPE",
                    "message": f"Invalid city_type. Must be one of: {', '.join(valid_city_types)}"
                }
            }
        )

    # Check for existing schedule
    existing_schedule = db.query(RouteSchedule).filter(
        RouteSchedule.route_id == schedule_data.route_id,
        RouteSchedule.date == schedule_data.date,
        RouteSchedule.city_id == schedule_data.city_id,
        RouteSchedule.city_type == schedule_data.city_type,
        RouteSchedule.driver_id.is_(None)  # Master schedule has no driver
    ).first()

    if existing_schedule:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_EXISTS",
                    "message": "Schedule already exists for this route, date, and city"
                }
            }
        )

    # Create schedule
    new_schedule = RouteSchedule(
        route_id=schedule_data.route_id,
        date=schedule_data.date,
        departure_times=schedule_data.departure_times,
        city_id=schedule_data.city_id,
        city_type=schedule_data.city_type,
        status=schedule_data.status
    )

    db.add(new_schedule)
    db.commit()
    db.refresh(new_schedule)

    return MasterScheduleResponse(
        id=new_schedule.id,
        route_id=new_schedule.route_id,
        date=new_schedule.date,
        departure_times=new_schedule.departure_times,
        city_id=new_schedule.city_id,
        city_name=city.name,
        city_type=new_schedule.city_type,
        status=new_schedule.status,
        created_at=new_schedule.created_at,
        updated_at=new_schedule.updated_at
    )


@router.get("/{department_id}/master-schedules", response_model=MasterScheduleListResponse)
def get_master_schedules(
    department_id: str,
    route_id: Optional[str] = Query(None, description="Filter by route ID"),
    date: Optional[str] = Query(None, description="Filter by date (YYYY-MM-DD)"),
    status: Optional[str] = Query(None, description="Filter by status"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get all master schedules with optional filtering

    Args:
        department_id: The ID of the department
        route_id: Optional filter by route ID
        date: Optional filter by date
        status: Optional filter by status
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterScheduleListResponse: List of schedules
    """
    logger.info(f"Getting master schedules for department {department_id}")

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Build query
    query = db.query(RouteSchedule).filter(RouteSchedule.driver_id.is_(None))

    # Apply filters
    if route_id:
        try:
            route_uuid = UUID(route_id)
            query = query.filter(RouteSchedule.route_id == route_uuid)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_ROUTE_ID",
                        "message": "Invalid route ID format"
                    }
                }
            )

    if date:
        if not validate_date_format(date):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_DATE_FORMAT",
                        "message": "Date must be in YYYY-MM-DD format"
                    }
                }
            )
        query = query.filter(RouteSchedule.date == date)

    if status:
        query = query.filter(RouteSchedule.status == status)

    # Get schedules
    schedules = query.all()

    # Format response
    schedule_list = []
    for schedule in schedules:
        # Get city name
        city = db.query(City).filter(City.id == schedule.city_id).first()
        city_name = city.name if city else None

        schedule_list.append({
            "id": str(schedule.id),
            "route_id": str(schedule.route_id),
            "date": schedule.date,
            "departure_times": schedule.departure_times,
            "city_id": str(schedule.city_id),
            "city_name": city_name,
            "city_type": schedule.city_type,
            "status": schedule.status,
            "created_at": schedule.created_at.isoformat() if schedule.created_at else None,
            "updated_at": schedule.updated_at.isoformat() if schedule.updated_at else None
        })

    return MasterScheduleListResponse(
        success=True,
        message="Master schedules retrieved successfully",
        data={
            "schedules": schedule_list,
            "total": len(schedule_list)
        }
    )


@router.get("/{department_id}/master-schedules/{schedule_id}", response_model=MasterScheduleResponse)
def get_master_schedule(
    department_id: str,
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get a specific master schedule by ID

    Args:
        department_id: The ID of the department
        schedule_id: The ID of the schedule
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterScheduleResponse: Schedule details
    """
    logger.info(f"Getting master schedule {schedule_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    schedule_uuid = to_uuid(schedule_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get schedule
    schedule = db.query(RouteSchedule).filter(
        RouteSchedule.id == schedule_uuid,
        RouteSchedule.driver_id.is_(None)
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Master schedule not found"
                }
            }
        )

    # Get city name
    city = db.query(City).filter(City.id == schedule.city_id).first()
    city_name = city.name if city else None

    return MasterScheduleResponse(
        id=schedule.id,
        route_id=schedule.route_id,
        date=schedule.date,
        departure_times=schedule.departure_times,
        city_id=schedule.city_id,
        city_name=city_name,
        city_type=schedule.city_type,
        status=schedule.status,
        created_at=schedule.created_at,
        updated_at=schedule.updated_at
    )


@router.put("/{department_id}/master-schedules/{schedule_id}", response_model=MasterScheduleResponse)
def update_master_schedule(
    department_id: str,
    schedule_id: str,
    schedule_data: MasterScheduleUpdate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Update a master schedule

    Args:
        department_id: The ID of the department
        schedule_id: The ID of the schedule
        schedule_data: Fields to update
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        MasterScheduleResponse: Updated schedule details
    """
    logger.info(f"Updating master schedule {schedule_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    schedule_uuid = to_uuid(schedule_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get schedule
    schedule = db.query(RouteSchedule).filter(
        RouteSchedule.id == schedule_uuid,
        RouteSchedule.driver_id.is_(None)
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Master schedule not found"
                }
            }
        )

    # Update schedule fields
    if schedule_data.departure_times:
        schedule.departure_times = schedule_data.departure_times
    if schedule_data.status:
        schedule.status = schedule_data.status

    schedule.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(schedule)

    # Get city name
    city = db.query(City).filter(City.id == schedule.city_id).first()
    city_name = city.name if city else None

    return MasterScheduleResponse(
        id=schedule.id,
        route_id=schedule.route_id,
        date=schedule.date,
        departure_times=schedule.departure_times,
        city_id=schedule.city_id,
        city_name=city_name,
        city_type=schedule.city_type,
        status=schedule.status,
        created_at=schedule.created_at,
        updated_at=schedule.updated_at
    )


@router.delete("/{department_id}/master-schedules/{schedule_id}")
def delete_master_schedule(
    department_id: str,
    schedule_id: str,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Delete a master schedule

    Args:
        department_id: The ID of the department
        schedule_id: The ID of the schedule
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        dict: Success message
    """
    logger.info(f"Deleting master schedule {schedule_id}")

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    schedule_uuid = to_uuid(schedule_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Get schedule
    schedule = db.query(RouteSchedule).filter(
        RouteSchedule.id == schedule_uuid,
        RouteSchedule.driver_id.is_(None)
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "SCHEDULE_NOT_FOUND",
                    "message": "Master schedule not found"
                }
            }
        )

    # Delete schedule
    db.delete(schedule)
    db.commit()

    return {
        "success": True,
        "message": "Schedule deleted successfully"
    }


@router.get("/{department_id}/available-routes", response_model=AvailableRouteResponse)
def get_available_routes(
    department_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    type: Optional[str] = Query("all", description="Route type: department, private, or all"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get available routes for a department

    Args:
        department_id: The ID of the department
        date: Date in YYYY-MM-DD format
        type: Route type filter (department, private, or all)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        AvailableRouteResponse: List of available routes

    Raises:
        HTTPException: If date format is invalid or no routes available
    """
    # Validate date format
    if not validate_date_format(date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate UUID
    department_uuid = to_uuid(department_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Build query for available routes
    query = db.query(Route).filter(Route.status == "active")

    # Filter by route type if specified
    if type != "all":
        query = query.filter(Route.route_type == type)

    # For department admin, only show department routes
    query = query.filter(Route.route_type == "department")

    # Get available routes
    routes = query.all()

    if not routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "NO_ROUTES_AVAILABLE",
                    "message": "No routes available for this date"
                }
            }
        )

    # Format response to match frontend requirements
    formatted_routes = []
    for route in routes:
        # Get city information
        from_city = None
        if route.from_city_id:
            from_city = db.query(City).filter(City.id == route.from_city_id).first()

        to_city = None
        if route.to_city_id:
            to_city = db.query(City).filter(City.id == route.to_city_id).first()

        via_cities = []
        if route.via_cities:
            via_city_ids = json.loads(route.via_cities)
            via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()

        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "fromCity": {
                "_id": str(from_city.id),
                "name": from_city.name
            } if from_city else None,
            "toCity": {
                "_id": str(to_city.id),
                "name": to_city.name
            } if to_city else None,
            "viaCities": [
                {
                    "_id": str(city.id),
                    "name": city.name
                }
                for city in via_cities
            ],
            "estimated_duration": route.estimated_duration or 0,
            "estimated_distance": float(route.total_distance) if route.total_distance else 0
        })

    return {
        "success": True,
        "data": {
            "routes": formatted_routes
        }
    }


@router.get("/{department_id}/drivers/{driver_id}/available-routes", response_model=AvailableRouteResponse)
def get_driver_available_routes(
    department_id: str,
    driver_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    type: Optional[str] = Query("all", description="Route type: department, private, or all"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get available routes for a specific driver in a department

    Args:
        department_id: The ID of the department
        driver_id: The ID of the driver
        date: Date in YYYY-MM-DD format
        type: Route type filter (department, private, or all)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        AvailableRouteResponse: List of available routes for the driver

    Raises:
        HTTPException: If date format is invalid, driver not found, or no routes available
    """
    # Validate date format
    if not validate_date_format(date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    driver_uuid = to_uuid(driver_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Check if driver exists and belongs to the department
    driver = db.query(Driver).filter(
        Driver.id == driver_uuid,
        Driver.department_id == department_uuid
    ).first()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver not found in this department"
                }
            }
        )

    # Build query for available routes
    query = db.query(Route).filter(Route.status == "active")

    # Filter by route type if specified
    if type != "all":
        query = query.filter(Route.route_type == type)

    # Get routes assigned to this specific driver on the given date
    from app.models import RouteAssignment
    assigned_route_ids = db.query(RouteAssignment.route_id).filter(
        RouteAssignment.driver_id == driver_uuid,
        RouteAssignment.date == date
    ).all()
    
    assigned_route_ids = [r[0] for r in assigned_route_ids]
    
    # Filter routes: either assigned to this driver OR department routes available to all
    if assigned_route_ids:
        query = query.filter(
            (Route.id.in_(assigned_route_ids)) | 
            ((Route.route_type == "department") & (Route.department_id == department_uuid))
        )
    else:
        # If no specific assignments, show only department routes
        query = query.filter(
            (Route.route_type == "department") & (Route.department_id == department_uuid)
        )

    # Get available routes
    routes = query.all()

    if not routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "NO_ROUTES_AVAILABLE",
                    "message": "No routes available for this driver on this date"
                }
            }
        )

    # Format response to match frontend requirements
    formatted_routes = []
    for route in routes:
        # Get city information
        from_city = None
        if route.from_city_id:
            from_city = db.query(City).filter(City.id == route.from_city_id).first()

        to_city = None
        if route.to_city_id:
            to_city = db.query(City).filter(City.id == route.to_city_id).first()

        via_cities = []
        if route.via_cities:
            via_city_ids = json.loads(route.via_cities)
            via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()

        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "fromCity": {
                "_id": str(from_city.id),
                "name": from_city.name
            } if from_city else None,
            "toCity": {
                "_id": str(to_city.id),
                "name": to_city.name
            } if to_city else None,
            "viaCities": [
                {
                    "_id": str(city.id),
                    "name": city.name
                }
                for city in via_cities
            ],
            "estimated_duration": route.estimated_duration or 0,
            "estimated_distance": float(route.total_distance) if route.total_distance else 0
        })

    return {
        "success": True,
        "data": {
            "routes": formatted_routes
        }
    }


@router.get("/{department_id}/drivers/{driver_id}/available-routes", response_model=AvailableRouteResponse)
def get_driver_available_routes(
    department_id: str,
    driver_id: str,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    type: Optional[str] = Query("all", description="Route type: department, private, or all"),
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get available routes for a specific driver in a department

    Args:
        department_id: The ID of the department
        driver_id: The ID of the driver
        date: Date in YYYY-MM-DD format
        type: Route type filter (department, private, or all)
        current_user_id: ID of the authenticated user
        db: Database session

    Returns:
        AvailableRouteResponse: List of available routes for the driver

    Raises:
        HTTPException: If date format is invalid, driver not found, or no routes available
    """
    # Validate date format
    if not validate_date_format(date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_DATE_FORMAT",
                    "message": "Date must be in YYYY-MM-DD format"
                }
            }
        )

    # Validate UUIDs
    department_uuid = to_uuid(department_id)
    driver_uuid = to_uuid(driver_id)

    # Validate department access
    department = validate_department_access(department_uuid, current_user_id, db)

    # Check if driver exists and belongs to the department
    driver = db.query(Driver).filter(
        Driver.id == driver_uuid,
        Driver.department_id == department_uuid
    ).first()
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "DRIVER_NOT_FOUND",
                    "message": "Driver not found in this department"
                }
            }
        )

    # Build query for available routes
    query = db.query(Route).filter(Route.status == "active")

    # Filter by route type if specified
    if type != "all":
        query = query.filter(Route.route_type == type)

    # For department admin, show both department and private routes
    # If type is not specified or is "all", show all active routes
    if type == "all":
        # Show all active routes for the driver
        pass
    else:
        # Filter by the specified type
        query = query.filter(Route.route_type == type)

    # Get available routes
    routes = query.all()

    if not routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": {
                    "code": "NO_ROUTES_AVAILABLE",
                    "message": "No routes available for this driver on this date"
                }
            }
        )

    # Format response to match frontend requirements
    formatted_routes = []
    for route in routes:
        # Get city information
        from_city = None
        if route.from_city_id:
            from_city = db.query(City).filter(City.id == route.from_city_id).first()

        to_city = None
        if route.to_city_id:
            to_city = db.query(City).filter(City.id == route.to_city_id).first()

        via_cities = []
        if route.via_cities:
            via_city_ids = json.loads(route.via_cities)
            via_cities = db.query(City).filter(City.id.in_(via_city_ids)).all()

        formatted_routes.append({
            "_id": str(route.id),
            "name": route.route_name,
            "fromCity": {
                "_id": str(from_city.id),
                "name": from_city.name
            } if from_city else None,
            "toCity": {
                "_id": str(to_city.id),
                "name": to_city.name
            } if to_city else None,
            "viaCities": [
                {
                    "_id": str(city.id),
                    "name": city.name
                }
                for city in via_cities
            ],
            "estimated_duration": route.estimated_duration or 0,
            "estimated_distance": float(route.total_distance) if route.total_distance else 0
        })

    return {
        "success": True,
        "data": {
            "routes": formatted_routes
        }
    }
