
# Department Routes Admin API Documentation

## Overview
This document describes the API endpoints for Department Admin to manage routes, schedules, and driver assignments. This API provides comprehensive functionality for:
- Individual driver route and schedule assignment
- Bulk assignment of routes and schedules to multiple drivers
- Master Routes management (CRUD operations)
- Master Schedules management (CRUD operations)

## Base URL
```
/api/v1/department-routes-admin
```

## Authentication
All endpoints require authentication via the `Authorization` header with a valid JWT token.

---

## Table of Contents
1. [Individual Driver Assignment](#individual-driver-assignment)
2. [Bulk Driver Assignment](#bulk-driver-assignment)
3. [Master Routes Management](#master-routes-management)
4. [Master Schedules Management](#master-schedules-management)

---

## Individual Driver Assignment

### 1. Assign Route to Driver

Assigns a specific route to a single driver in a department.

**Endpoint:** `POST /{department_id}/drivers/{driver_id}/assign-route`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `driver_id` (string, required): The UUID of the driver

**Request Body:**
```json
{
  "driver_id": "uuid",
  "route_id": "uuid",
  "date": "YYYY-MM-DD",
  "start_time": "ISO-8601 datetime",
  "end_time": "ISO-8601 datetime (optional)",
  "bus_type": "all_stops",
  "assigned_by": "admin"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Route assigned to driver successfully",
  "data": {
    "assignment": {
      "id": "uuid",
      "driver_id": "uuid",
      "route_id": "uuid",
      "date": "YYYY-MM-DD",
      "start_time": "ISO-8601 datetime",
      "end_time": "ISO-8601 datetime",
      "bus_type": "all_stops",
      "status": "assigned",
      "assigned_by": "admin",
      "created_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format, invalid date format, or invalid bus_type
- `403 Forbidden`: Driver does not belong to this department
- `404 Not Found`: Department, driver, or route not found

---

### 2. Assign Schedule to Driver

Assigns a specific schedule to a single driver in a department.

**Endpoint:** `POST /{department_id}/drivers/{driver_id}/assign-schedule`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `driver_id` (string, required): The UUID of the driver

**Request Body:**
```json
{
  "driver_id": "uuid",
  "route_id": "uuid",
  "date": "YYYY-MM-DD",
  "departure_times": ["08:00", "10:00", "14:00"],
  "city_id": "uuid",
  "city_type": "from_city"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Schedule assigned to driver successfully",
  "data": {
    "schedule": {
      "id": "uuid",
      "driver_id": "uuid",
      "route_id": "uuid",
      "date": "YYYY-MM-DD",
      "departure_times": ["08:00", "10:00", "14:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format, invalid date format, or invalid city_type
- `403 Forbidden`: Driver does not belong to this department
- `404 Not Found`: Department, driver, route, or city not found

---

## Bulk Driver Assignment

### 3. Bulk Assign Routes to Drivers

Assigns the same route to multiple drivers in a department.

**Endpoint:** `POST /{department_id}/drivers/bulk-assign-route`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "driver_ids": ["uuid1", "uuid2", "uuid3"],
  "route_id": "uuid",
  "date": "YYYY-MM-DD",
  "start_time": "ISO-8601 datetime",
  "end_time": "ISO-8601 datetime (optional)",
  "bus_type": "all_stops",
  "assigned_by": "admin"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Routes assigned to drivers successfully",
  "data": {
    "results": [
      {
        "driver_id": "uuid1",
        "success": true,
        "message": "Route assigned successfully",
        "assignment_id": "uuid"
      },
      {
        "driver_id": "uuid2",
        "success": true,
        "message": "Route assigned successfully",
        "assignment_id": "uuid"
      }
    ]
  },
  "summary": {
    "total": 2,
    "successful": 2,
    "failed": 0
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format, invalid date format, or invalid bus_type
- `403 Forbidden`: One or more drivers do not belong to this department
- `404 Not Found`: Department, route, or one or more drivers not found

---

### 4. Bulk Assign Schedules to Drivers

Assigns the same schedule to multiple drivers in a department.

**Endpoint:** `POST /{department_id}/drivers/bulk-assign-schedule`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "driver_ids": ["uuid1", "uuid2", "uuid3"],
  "route_id": "uuid",
  "date": "YYYY-MM-DD",
  "departure_times": ["08:00", "10:00", "14:00"],
  "city_id": "uuid",
  "city_type": "from_city"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Schedules assigned to drivers successfully",
  "data": {
    "results": [
      {
        "driver_id": "uuid1",
        "success": true,
        "message": "Schedule assigned successfully",
        "schedule_id": "uuid"
      },
      {
        "driver_id": "uuid2",
        "success": true,
        "message": "Schedule assigned successfully",
        "schedule_id": "uuid"
      }
    ]
  },
  "summary": {
    "total": 2,
    "successful": 2,
    "failed": 0
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format, invalid date format, or invalid city_type
- `403 Forbidden`: One or more drivers do not belong to this department
- `404 Not Found`: Department, route, city, or one or more drivers not found

---

### 5. Bulk Delete Driver Assignments

Deletes multiple driver assignments at once.

**Endpoint:** `DELETE /{department_id}/drivers/bulk-delete-assignments`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "assignment_ids": ["uuid1", "uuid2", "uuid3"]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Assignments deleted successfully",
  "data": {
    "results": [
      {
        "assignment_id": "uuid1",
        "success": true,
        "message": "Assignment deleted successfully"
      },
      {
        "assignment_id": "uuid2",
        "success": true,
        "message": "Assignment deleted successfully"
      }
    ]
  },
  "summary": {
    "total": 2,
    "successful": 2,
    "failed": 0
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department not found or one or more assignments not found

---

### 6. Bulk Modify Driver Assignments

Modifies multiple driver assignments at once.

**Endpoint:** `PUT /{department_id}/drivers/bulk-modify-assignments`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "assignment_ids": ["uuid1", "uuid2", "uuid3"],
  "route_id": "uuid (optional)",
  "date": "YYYY-MM-DD (optional)",
  "start_time": "ISO-8601 datetime (optional)",
  "end_time": "ISO-8601 datetime (optional)",
  "bus_type": "all_stops (optional)",
  "status": "assigned (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Assignments modified successfully",
  "data": {
    "results": [
      {
        "assignment_id": "uuid1",
        "success": true,
        "message": "Assignment modified successfully"
      },
      {
        "assignment_id": "uuid2",
        "success": true,
        "message": "Assignment modified successfully"
      }
    ]
  },
  "summary": {
    "total": 2,
    "successful": 2,
    "failed": 0
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format, invalid date format, or invalid bus_type
- `404 Not Found`: Department not found or one or more assignments not found

---

### 7. Get Available Routes

Gets all available routes for a department on a specific date.

**Endpoint:** `GET /{department_id}/available-routes`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Query Parameters:**
- `date` (string, required): Date in YYYY-MM-DD format
- `type` (string, optional): Route type filter - "department", "private", or "all" (default: "all")

**Response:**
```json
{
  "success": true,
  "data": {
    "routes": [
      {
        "_id": "uuid",
        "name": "Route Name",
        "fromCity": {
          "_id": "uuid",
          "name": "City Name"
        },
        "toCity": {
          "_id": "uuid",
          "name": "City Name"
        },
        "viaCities": [
          {
            "_id": "uuid",
            "name": "City Name"
          }
        ],
        "estimated_duration": 120,
        "estimated_distance": 100.5
      }
    ]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format or invalid date format
- `404 Not Found`: Department not found or no routes available

---

### 8. Get Driver Available Routes

Gets available routes for a specific driver in a department on a specific date. This endpoint returns routes that are either:
- Specifically assigned to this driver on the given date, OR
- Department routes that are available to all drivers in the department

**Endpoint:** `GET /{department_id}/drivers/{driver_id}/available-routes`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `driver_id` (string, required): The UUID of the driver

**Query Parameters:**
- `date` (string, required): Date in YYYY-MM-DD format
- `type` (string, optional): Route type filter - "department", "private", or "all" (default: "all")

**Response:**
```json
{
  "success": true,
  "data": {
    "routes": [
      {
        "_id": "uuid",
        "name": "Route Name",
        "fromCity": {
          "_id": "uuid",
          "name": "City Name"
        },
        "toCity": {
          "_id": "uuid",
          "name": "City Name"
        },
        "viaCities": [
          {
            "_id": "uuid",
            "name": "City Name"
          }
        ],
        "estimated_duration": 120,
        "estimated_distance": 100.5
      }
    ]
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format or invalid date format
- `403 Forbidden`: Driver does not belong to this department
- `404 Not Found`: Department not found, driver not found in this department, or no routes available

---

## Master Routes Management

### 7. Create Master Route

Creates a new master route.

**Endpoint:** `POST /{department_id}/master-routes`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "route_name": "Route Name",
  "route_code": "R001",
  "route_type": "general",
  "bus_type": "Normal",
  "from_city_id": "uuid",
  "to_city_id": "uuid",
  "via_cities": ["uuid1", "uuid2"],
  "start_latitude": 18.5204,
  "start_longitude": 73.8567,
  "end_latitude": 19.0760,
  "end_longitude": 72.8777,
  "waypoints": [
    {
      "id": "uuid",
      "name": "Stop Name",
      "latitude": 18.5204,
      "longitude": 73.8567,
      "order": 1
    }
  ],
  "total_distance": 100.5,
  "estimated_duration": 120,
  "department_id": "uuid (optional)",
  "status": "active"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Master route created successfully",
  "data": {
    "route": {
      "id": "uuid",
      "route_name": "Route Name",
      "route_code": "R001",
      "route_type": "general",
      "bus_type": "Normal",
      "from_city_id": "uuid",
      "to_city_id": "uuid",
      "via_cities": "uuid1,uuid2",
      "start_latitude": 18.5204,
      "start_longitude": 73.8567,
      "end_latitude": 19.0760,
      "end_longitude": 72.8777,
      "waypoints": "[...]",
      "total_distance": 100.5,
      "estimated_duration": 120,
      "department_id": "uuid",
      "status": "active",
      "created_at": "ISO-8601 datetime",
      "updated_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid data format
- `404 Not Found`: Department, from_city, or to_city not found

---

### 8. Get All Master Routes

Retrieves all master routes, optionally filtered by department.

**Endpoint:** `GET /{department_id}/master-routes`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Query Parameters:**
- `route_type` (string, optional): Filter by route type (general, department, private)
- `status` (string, optional): Filter by status (active, inactive)

**Response:**
```json
{
  "success": true,
  "message": "Master routes retrieved successfully",
  "data": {
    "routes": [
      {
        "id": "uuid",
        "route_name": "Route Name",
        "route_code": "R001",
        "route_type": "general",
        "bus_type": "Normal",
        "from_city_id": "uuid",
        "to_city_id": "uuid",
        "via_cities": "uuid1,uuid2",
        "start_latitude": 18.5204,
        "start_longitude": 73.8567,
        "end_latitude": 19.0760,
        "end_longitude": 72.8777,
        "total_distance": 100.5,
        "estimated_duration": 120,
        "status": "active",
        "created_at": "ISO-8601 datetime",
        "updated_at": "ISO-8601 datetime"
      }
    ],
    "total": 1
  }
}
```

**Error Responses:**
- `404 Not Found`: Department not found

---

### 9. Get Master Route by ID

Retrieves a specific master route by ID.

**Endpoint:** `GET /{department_id}/master-routes/{route_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `route_id` (string, required): The UUID of the route

**Response:**
```json
{
  "success": true,
  "message": "Master route retrieved successfully",
  "data": {
    "route": {
      "id": "uuid",
      "route_name": "Route Name",
      "route_code": "R001",
      "route_type": "general",
      "bus_type": "Normal",
      "from_city_id": "uuid",
      "to_city_id": "uuid",
      "via_cities": "uuid1,uuid2",
      "start_latitude": 18.5204,
      "start_longitude": 73.8567,
      "end_latitude": 19.0760,
      "end_longitude": 72.8777,
      "waypoints": "[...]",
      "total_distance": 100.5,
      "estimated_duration": 120,
      "status": "active",
      "created_at": "ISO-8601 datetime",
      "updated_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department or route not found

---

### 10. Update Master Route

Updates an existing master route.

**Endpoint:** `PUT /{department_id}/master-routes/{route_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `route_id` (string, required): The UUID of the route

**Request Body:**
```json
{
  "route_name": "Updated Route Name (optional)",
  "route_code": "R001 (optional)",
  "route_type": "general (optional)",
  "bus_type": "Normal (optional)",
  "from_city_id": "uuid (optional)",
  "to_city_id": "uuid (optional)",
  "via_cities": ["uuid1", "uuid2"] (optional),
  "start_latitude": 18.5204 (optional)",
  "start_longitude": 73.8567 (optional),
  "end_latitude": 19.0760 (optional),
  "end_longitude": 72.8777 (optional),
  "waypoints": [...] (optional),
  "total_distance": 100.5 (optional),
  "estimated_duration": 120 (optional),
  "status": "active (optional)"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Master route updated successfully",
  "data": {
    "route": {
      "id": "uuid",
      "route_name": "Updated Route Name",
      "route_code": "R001",
      "route_type": "general",
      "bus_type": "Normal",
      "from_city_id": "uuid",
      "to_city_id": "uuid",
      "via_cities": "uuid1,uuid2",
      "start_latitude": 18.5204,
      "start_longitude": 73.8567,
      "end_latitude": 19.0760,
      "end_longitude": 72.8777,
      "total_distance": 100.5,
      "estimated_duration": 120,
      "status": "active",
      "updated_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format or invalid data
- `404 Not Found`: Department or route not found

---

### 11. Delete Master Route

Deletes a master route.

**Endpoint:** `DELETE /{department_id}/master-routes/{route_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `route_id` (string, required): The UUID of the route

**Response:**
```json
{
  "success": true,
  "message": "Master route deleted successfully"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department or route not found

---

## Master Schedules Management

### 12. Create Master Schedule

Creates a new master schedule.

**Endpoint:** `POST /{department_id}/master-schedules`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Request Body:**
```json
{
  "route_id": "uuid",
  "date": "YYYY-MM-DD",
  "departure_times": ["08:00", "10:00", "14:00"],
  "city_id": "uuid",
  "city_type": "from_city",
  "status": "active"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Master schedule created successfully",
  "data": {
    "schedule": {
      "id": "uuid",
      "route_id": "uuid",
      "date": "YYYY-MM-DD",
      "departure_times": ["08:00", "10:00", "14:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "ISO-8601 datetime",
      "updated_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format or invalid city_type
- `404 Not Found`: Department, route, or city not found

---

### 13. Get All Master Schedules

Retrieves all master schedules, optionally filtered by route and date.

**Endpoint:** `GET /{department_id}/master-schedules`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department

**Query Parameters:**
- `route_id` (string, optional): Filter by route UUID
- `date` (string, optional): Filter by date in YYYY-MM-DD format
- `status` (string, optional): Filter by status (active, inactive, cancelled)

**Response:**
```json
{
  "success": true,
  "message": "Master schedules retrieved successfully",
  "data": {
    "schedules": [
      {
        "id": "uuid",
        "route_id": "uuid",
        "date": "YYYY-MM-DD",
        "departure_times": ["08:00", "10:00", "14:00"],
        "city_id": "uuid",
        "city_name": "City Name",
        "city_type": "from_city",
        "status": "active",
        "created_at": "ISO-8601 datetime",
        "updated_at": "ISO-8601 datetime"
      }
    ],
    "total": 1
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format
- `404 Not Found`: Department not found

---

### 14. Get Master Schedule by ID

Retrieves a specific master schedule by ID.

**Endpoint:** `GET /{department_id}/master-schedules/{schedule_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `schedule_id` (string, required): The UUID of the schedule

**Response:**
```json
{
  "success": true,
  "message": "Master schedule retrieved successfully",
  "data": {
    "schedule": {
      "id": "uuid",
      "route_id": "uuid",
      "date": "YYYY-MM-DD",
      "departure_times": ["08:00", "10:00", "14:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "ISO-8601 datetime",
      "updated_at": "ISO-8601 datetime"
    }
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department or schedule not found

---

### 15. Update Master Schedule

Updates an existing master schedule.

**Endpoint:** `PUT /{department_id}/master-schedules/{schedule_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `schedule_id` (string, required): The UUID of the schedule

**Request Body:**
```json
{
  "departure_times": ["09:00", "11:00", "15:00"] (optional),
  "status": "active" (optional)
}
```

**Response:**
```json
{
  "success": true,
  "message": "Master schedule updated successfully",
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
  }
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department or schedule not found

---

### 16. Delete Master Schedule

Deletes a master schedule.

**Endpoint:** `DELETE /{department_id}/master-schedules/{schedule_id}`

**Path Parameters:**
- `department_id` (string, required): The UUID of the department
- `schedule_id` (string, required): The UUID of the schedule

**Response:**
```json
{
  "success": true,
  "message": "Master schedule deleted successfully"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid UUID format
- `404 Not Found`: Department or schedule not found

---

## Common Error Codes

| Code | Description |
|------|-------------|
| INVALID_UUID | Invalid UUID format provided |
| INVALID_DATE_FORMAT | Date must be in YYYY-MM-DD format |
| INVALID_BUS_TYPE | Invalid bus type provided. Must be one of: all_stops, non_stop, limited_stops, express |
| INVALID_CITY_TYPE | City type must be one of: from_city, to_city, via_city |
| DEPARTMENT_NOT_FOUND | Department not found |
| DRIVER_NOT_FOUND | Driver not found |
| DRIVER_NOT_IN_DEPARTMENT | Driver does not belong to this department |
| ROUTE_NOT_FOUND | Route not found |
| SCHEDULE_NOT_FOUND | Schedule not found |
| CITY_NOT_FOUND | City not found |
| ASSIGNMENT_NOT_FOUND | Assignment not found |
| FORBIDDEN | Access denied or resource not accessible |

---

## Usage Examples

### Example 1: Assign a route to a single driver
```bash
POST /api/v1/department-routes-admin/{department_id}/drivers/{driver_id}/assign-route
Content-Type: application/json

{
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "660e8400-e29b-41d4-a716-446655440000",
  "date": "2024-01-15",
  "start_time": "2024-01-15T08:00:00Z",
  "bus_type": "all_stops",
  "assigned_by": "admin"
}
```

### Example 2: Bulk assign routes to multiple drivers
```bash
POST /api/v1/department-routes-admin/{department_id}/drivers/bulk-assign-route
Content-Type: application/json

{
  "driver_ids": [
    "550e8400-e29b-41d4-a716-446655440000",
    "660e8400-e29b-41d4-a716-446655440001",
    "770e8400-e29b-41d4-a716-446655440002"
  ],
  "route_id": "880e8400-e29b-41d4-a716-446655440000",
  "date": "2024-01-15",
  "start_time": "2024-01-15T08:00:00Z",
  "bus_type": "all_stops",
  "assigned_by": "admin"
}
```

### Example 3: Create a master route
```bash
POST /api/v1/department-routes-admin/{department_id}/master-routes
Content-Type: application/json

{
  "route_name": "Pune to Mumbai",
  "route_code": "PM001",
  "route_type": "general",
  "bus_type": "Normal",
  "from_city_id": "990e8400-e29b-41d4-a716-446655440000",
  "to_city_id": "a00e8400-e29b-41d4-a716-446655440000",
  "start_latitude": 18.5204,
  "start_longitude": 73.8567,
  "end_latitude": 19.0760,
  "end_longitude": 72.8777,
  "total_distance": 150.5,
  "estimated_duration": 180,
  "status": "active"
}
```

### Example 4: Create a master schedule
```bash
POST /api/v1/department-routes-admin/{department_id}/master-schedules
Content-Type: application/json

{
  "route_id": "880e8400-e29b-41d4-a716-446655440000",
  "date": "2024-01-15",
  "departure_times": ["08:00", "10:00", "14:00", "16:00"],
  "city_id": "990e8400-e29b-41d4-a716-446655440000",
  "city_type": "from_city",
  "status": "active"
}
```

---

## Notes

1. All datetime values should be in ISO-8601 format
2. Department admin can only manage routes, schedules, and assignments for their own department
3. Bulk operations provide detailed results for each individual operation
4. Master routes and schedules are reusable and can be assigned to multiple drivers
5. When assigning a route to a driver, if an assignment already exists for that date, it will be updated
6. All operations are transactional - if any part of a bulk operation fails, the entire operation will be rolled back
