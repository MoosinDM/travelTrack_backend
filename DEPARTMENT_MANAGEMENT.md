
# Department Management Features

## Overview
This document describes the enhanced Department Management features that allow department admins to manage their drivers, buses, routes, and schedules.

## Features Implemented

### 1. Bus Assignment with Date Ranges
- Assign buses to drivers for specific periods (days, months, or years)
- Support for indefinite assignments (no end date)
- Track assignment history (active, expired, cancelled)
- Prevent overlapping assignments

### 2. Department Dashboard
Comprehensive dashboard showing:
- Total number of drivers
- Active drivers today
- Drivers on leave
- Drivers without bus assignment
- Drivers without route assignment
- Drivers live on tracking
- Offline drivers
- Total and active buses
- Total and active routes

### 3. Driver List with Filtering
Fetch drivers under a department with filters for:
- All drivers
- Active drivers
- Live tracking drivers
- On leave drivers
- Available drivers (not assigned any route)
- Drivers with/without bus assignment
- Drivers with/without route assignment

### 4. Driver Detail View
Click on any driver to see:
- Basic information (name, email, phone, license)
- Current location (if live tracking)
- Current route details
- Current schedule details
- Assigned bus details
- Bus assignment history
- Route assignments (last 7 days)
- Statistics (trips, distance, hours)

## Database Changes

### New Table: bus_assignments
```sql
CREATE TABLE bus_assignments (
    id UUID PRIMARY KEY,
    driver_id UUID NOT NULL,
    bus_id UUID NOT NULL,
    department_id UUID NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,  -- NULL means indefinite
    status VARCHAR(20) DEFAULT 'active',  -- active, expired, cancelled
    notes TEXT,
    assigned_by UUID,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    cancelled_at TIMESTAMP,
    cancelled_by UUID,
    cancel_reason TEXT
);
```

## API Endpoints

### Department Dashboard
```
GET /api/v1/departments-enhanced/{department_id}/dashboard
Query Parameters:
  - query_date: Optional date in YYYY-MM-DD format (defaults to today)

Response: DepartmentDashboardStats
```

### Driver List
```
GET /api/v1/departments-enhanced/{department_id}/drivers
Query Parameters:
  - status: Optional filter by driver status (live, offline, on_leave, available)
  - has_bus: Optional filter by bus assignment (true/false)
  - has_route: Optional filter by route assignment (true/false)
  - query_date: Optional date in YYYY-MM-DD format for route filtering

Response: DepartmentDriverList
```

### Driver Details
```
GET /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/details

Response: DriverDetailResponse
```

### Assign Bus to Driver
```
POST /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/assign-bus
Request Body:
{
  "driver_id": UUID,
  "bus_id": UUID,
  "start_date": DATE,
  "end_date": DATE (optional, null for indefinite),
  "notes": TEXT (optional)
}

Response: BusAssignmentResponse
```

### Unassign Bus from Driver
```
DELETE /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/unassign-bus

Response: {"message": "Bus unassigned successfully"}
```

### Get Driver Bus Assignments
```
GET /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/bus-assignments

Response: List[BusAssignmentResponse]
```

### Department Analytics
```
GET /api/v1/departments-enhanced/{department_id}/analytics
Query Parameters:
  - period_start: Start date in YYYY-MM-DD format (required)
  - period_end: End date in YYYY-MM-DD format (required)

Response: DepartmentAnalytics
```

## Integration with Existing APIs

### Route Assignment
The existing route assignment API (`/api/v1/driver-routes/{driver_id}/assign-route`) is used by department admins to assign routes to their drivers. No changes needed - the existing functionality is leveraged.

### Schedule Assignment
The existing schedule assignment API (`/api/v1/route-schedules/`) is used by department admins to create schedules for their drivers. No changes needed - the existing functionality is leveraged.

## Model Relationships

### BusAssignment
- Belongs to: Driver, Bus, Department, User (assigned_by), User (cancelled_by)
- Tracks: Date-range based assignments with status tracking

### Department
- Has many: Buses, Routes, BusAssignments
- Has one: Admin (User)

### Driver
- Belongs to: Department, User
- Has many: BusAssignments, RouteAssignments, RouteSchedules
- Has one: AssignedBus

### Bus
- Belongs to: Department, Route, Driver (current)
- Has many: BusAssignments, Trips, Locations

## Usage Examples

### Assign a bus to a driver for a week
```bash
curl -X POST "http://localhost:8000/api/v1/departments-enhanced/{dept_id}/drivers/{driver_id}/assign-bus"   -H "Authorization: Bearer {token}"   -H "Content-Type: application/json"   -d '{
    "bus_id": "{bus_uuid}",
    "start_date": "2024-01-01",
    "end_date": "2024-01-07",
    "notes": "Weekly assignment"
  }'
```

### Get department dashboard
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{dept_id}/dashboard"   -H "Authorization: Bearer {token}"
```

### Get filtered driver list
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{dept_id}/drivers?status=live&has_bus=true"   -H "Authorization: Bearer {token}"
```

### Get driver details
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{dept_id}/drivers/{driver_id}/details"   -H "Authorization: Bearer {token}"
```

## Migration

To apply the database changes for SQL Server:

```bash
# Run the migration script using SQL Server Management Studio or sqlcmd
sqlcmd -S your_server -d your_database -U your_username -i migrations/add_bus_assignments_table_sqlserver.sql


# Or execute directly in SQL Server Management Studio
-- Open the file and execute the script
```

## Notes

1. **No Breaking Changes**: All existing APIs remain unchanged. New features are additive.

2. **Backward Compatible**: The system maintains compatibility with existing driver-bus relationships while adding enhanced tracking.

3. **Data Integrity**: Foreign key constraints ensure referential integrity across all tables.

4. **Performance**: Indexes are added on frequently queried columns for optimal performance.

5. **Audit Trail**: All assignments track who created/cancelled them and when.

## Future Enhancements

Potential future improvements:
- Bulk bus assignment
- Bus assignment templates
- Automatic assignment expiration handling
- Assignment conflict resolution UI
- Driver availability calendar
- Bus utilization reports
- Driver performance metrics
