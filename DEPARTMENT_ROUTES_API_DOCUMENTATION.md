
# Department Routes API Documentation

## Overview
This document describes the API endpoints for managing route and schedule assignments at the department level. These endpoints follow the same flow as the Driver module's route and schedule assignment functionality but are designed for department-level management.

## Base URL
```
/api/v1/department-routes
```

## Authentication
All endpoints require authentication via the `Authorization` header with a valid JWT token.

---

## Endpoints

### 1. Assign Route to Department

Assigns a specific route to a department for a given date and time.

**Endpoint:** `POST /{department_id}/assign-route`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "routeId": "uuid",
  "date": "YYYY-MM-DD",
  "startTime": "ISO-8601 datetime",
  "bus_type": "all_stops" // Optional: all_stops, non_stop, limited_stops, express
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "assignment": {
      "_id": "uuid",
      "routeId": "uuid",
      "departmentId": "uuid",
      "date": "YYYY-MM-DD",
      "startTime": "ISO-8601 datetime",
      "status": "assigned",
      "busType": "all_stops",
      "created_date": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid department ID format or invalid bus_type
- `403 Forbidden`: Route is not assigned to this department
- `404 Not Found`: Department or route not found

---

### 2. Get Department Routes

Retrieves all routes assigned to a department, optionally filtered by date.

**Endpoint:** `GET /{department_id}/routes`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Query Parameters:**
- `date` (string, optional): Date filter in YYYY-MM-DD format

**Response:**
```json
{
  "success": true,
  "data": {
    "department_id": "uuid",
    "date": "YYYY-MM-DD",
    "routes": [
      {
        "_id": "uuid",
        "name": "Route Name",
        "type": "department",
        "busType": "Normal",
        "status": "active",
        "totalDistance": 100.5,
        "estimatedDuration": 120
      }
    ]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format
- `404 Not Found`: Department not found

---

### 3. Create Department Schedule

Creates a route schedule for a department with departure times for specific cities.

**Endpoint:** `POST /{department_id}/schedules`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "route_id": "uuid",
  "driver_id": "uuid", // Optional
  "user_id": "uuid", // Optional
  "date": "YYYY-MM-DD",
  "departure_times": ["08:00", "10:00", "14:00"],
  "city_id": "uuid",
  "city_type": "from_city" // from_city, to_city, or via_city
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "schedule": {
      "id": "uuid",
      "route_id": "uuid",
      "driver_id": "uuid",
      "user_id": "uuid",
      "date": "YYYY-MM-DD",
      "departure_times": ["08:00", "10:00", "14:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "ISO-8601 datetime",
      "updated_at": "ISO-8601 datetime"
    }
  },
  "message": "Route schedule created successfully"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format, invalid city_type, or schedule already exists
- `403 Forbidden`: Route is not assigned to this department
- `404 Not Found`: Department, route, or city not found

---

### 4. Get Department Schedules

Retrieves all schedules for a department, optionally filtered by route and date.

**Endpoint:** `GET /{department_id}/schedules`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Query Parameters:**
- `route_id` (string, optional): Filter by route UUID
- `date` (string, optional): Filter by date in YYYY-MM-DD format

**Response:**
```json
{
  "success": true,
  "data": {
    "department_id": "uuid",
    "schedules": [
      {
        "id": "uuid",
        "route_id": "uuid",
        "date": "YYYY-MM-DD",
        "departure_times": ["08:00", "10:00", "14:00"],
        "city_id": "uuid",
        "city_name": "City Name",
        "city_type": "from_city",
        "status": "active"
      }
    ]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format
- `404 Not Found`: Department not found

---

### 5. Update Department Schedule

Updates an existing schedule for a department.

**Endpoint:** `PUT /{department_id}/schedules/{schedule_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `schedule_id` (string, required): The UUID of the schedule

**Request Body:**
```json
{
  "departure_times": ["09:00", "11:00", "15:00"],
  "status": "active" // Optional: active, cancelled
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "schedule": {
      "id": "uuid",
      "route_id": "uuid",
      "date": "YYYY-MM-DD",
      "departure_times": ["09:00", "11:00", "15:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "updated_at": "ISO-8601 datetime"
    }
  },
  "message": "Schedule updated successfully"
}
```

**Error Responses:**
- `404 Not Found`: Department or schedule not found

---

### 6. Delete Department Schedule

Deletes a schedule for a department.

**Endpoint:** `DELETE /{department_id}/schedules/{schedule_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `schedule_id` (string, required): The UUID of the schedule

**Response:**
```json
{
  "success": true,
  "message": "Schedule deleted successfully"
}
```

**Error Responses:**
- `404 Not Found`: Department or schedule not found

---

## Common Error Codes

| Code | Description |
|------|-------------|
| INVALID_UUID | Invalid UUID format provided |
| INVALID_DATE_FORMAT | Date must be in YYYY-MM-DD format |
| INVALID_BUS_TYPE | Invalid bus type provided |
| INVALID_CITY_TYPE | City type must be one of: from_city, to_city, via_city |
| DEPARTMENT_NOT_FOUND | Department not found |
| ROUTE_NOT_FOUND | Route not found |
| SCHEDULE_EXISTS | Schedule already exists for this route, date, and city |
| FORBIDDEN | Access denied or route not assigned to this department |

---

## Database Schema Changes

### route_assignments Table
Added the following columns:
- `department_id` (UNIQUEIDENTIFIER, nullable): Optional department ID for department-level assignments
- Modified `driver_id` to be nullable to support department-level assignments

### Indexes
Created index on `department_id` for better query performance:
```sql
CREATE INDEX idx_route_assignments_department_id ON route_assignments(department_id);
```

### Extended Properties
Added SQL Server extended properties for documentation:
```sql
EXEC sp_addextendedproperty 
    @name=N'MS_Description', 
    @value=N'Optional department ID for department-level route assignments', 
    @level0type=N'SCHEMA', @level0name=N'dbo', 
    @level1type=N'TABLE', @level1name=N'route_assignments', 
    @level2type=N'COLUMN', @level2name=N'department_id';

EXEC sp_addextendedproperty 
    @name=N'MS_Description', 
    @value=N'Optional driver ID (nullable for department-level assignments)', 
    @level0type=N'SCHEMA', @level0name=N'dbo', 
    @level1type=N'TABLE', @level1name=N'route_assignments', 
    @level2type=N'COLUMN', @level2name=N'driver_id';
```

---

## Migration

To apply the database changes, run the migration script:

```bash
python scripts/run_department_route_migration.py
```

This will:
1. Add the `department_id` column to the `route_assignments` table (SQL Server UNIQUEIDENTIFIER type)
2. Make `driver_id` nullable
3. Create necessary indexes
4. Add extended properties for documentation
5. Preserve existing data

**Note:** This migration is specifically designed for SQL Server. The script uses SQL Server-specific syntax and system views (INFORMATION_SCHEMA.COLUMNS) to check for existing columns.

---

## Usage Examples

### Example 1: Assign a route to a department
```bash
POST /api/v1/department-routes/{department_id}/assign-route
Content-Type: application/json

{
  "routeId": "550e8400-e29b-41d4-a716-446655440000",
  "date": "2024-01-15",
  "startTime": "2024-01-15T08:00:00Z",
  "bus_type": "all_stops"
}
```

### Example 2: Get all routes for a department
```bash
GET /api/v1/department-routes/{department_id}/routes?date=2024-01-15
```

### Example 3: Create a schedule for a department
```bash
POST /api/v1/department-routes/{department_id}/schedules
Content-Type: application/json

{
  "route_id": "550e8400-e29b-41d4-a716-446655440000",
  "date": "2024-01-15",
  "departure_times": ["08:00", "10:00", "14:00"],
  "city_id": "660e8400-e29b-41d4-a716-446655440000",
  "city_type": "from_city"
}
```

---

## Notes

1. All datetime values should be in ISO-8601 format
2. Department-level assignments can coexist with driver-level assignments
3. When assigning a route to a department, the route must either belong to that department or be a general route
4. Multiple routes can be assigned to a department for the same date
5. Schedules are created per route, date, and city combination
