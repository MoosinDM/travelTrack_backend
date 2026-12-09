# Route Schedule API Documentation

## Overview
This API provides endpoints for managing route departure times for different cities on a route. It allows you to maintain departure times for each city (from_city, to_city, via_city) on a specific route for a specific date.

## Database Table Structure

### route_schedules Table

| Column Name | Type | Description |
|-------------|------|-------------|
| id | UUID | Primary key |
| route_id | UUID | Foreign key to routes table |
| driver_id | UUID (Optional) | Foreign key to drivers table - can be null for general route schedules |
| user_id | UUID (Optional) | Foreign key to users table - can be null for general route schedules |
| date | String (10) | Date in YYYY-MM-DD format |
| departure_times | Text | JSON array of departure times in HH:MM format (e.g., ["08:00", "10:15", "12:30"]) |
| city_id | UUID | Foreign key to cities table |
| city_type | String (20) | Type of city: "from_city", "to_city", or "via_city" |
| status | String (20) | Status of the schedule: "active" or "cancelled" |
| created_by | UUID (Optional) | User ID who created the schedule |
| created_at | DateTime | Timestamp when the schedule was created |
| updated_at | DateTime | Timestamp when the schedule was last updated |

## API Endpoints

### Base URL
`/api/v1/route-schedules`

### 0. Get Route Details
**Endpoint:** `GET /api/routes/{route_id}/details`

**Description:**
Gets detailed information about a route including all cities (from_city, to_city, and via_cities) on the route.

**Why needed:**
This endpoint is needed to know which cities are on a route to create schedules for each city.

**Response:**
```json
{
  "id": "uuid-of-route",
  "route_name": "City A to City D",
  "route_code": "CTY-CTY",
  "route_type": "department",
  "bus_type": "Normal",
  "from_city": {
    "id": "uuid-of-city-a",
    "name": "City A",
    "taluka": "Taluka A",
    "district": "District A",
    "pincode": "123456",
    "latitude": 18.5204,
    "longitude": 73.8567
  },
  "to_city": {
    "id": "uuid-of-city-d",
    "name": "City D",
    "taluka": "Taluka D",
    "district": "District D",
    "pincode": "654321",
    "latitude": 19.0760,
    "longitude": 72.8777
  },
  "via_cities": [
    {
      "id": "uuid-of-city-b",
      "name": "City B",
      "taluka": "Taluka B",
      "district": "District B",
      "pincode": "234567",
      "latitude": 18.9647,
      "longitude": 72.8258
    },
    {
      "id": "uuid-of-city-c",
      "name": "City C",
      "taluka": "Taluka C",
      "district": "District C",
      "pincode": "345678",
      "latitude": 19.0176,
      "longitude": 72.8562
    }
  ],
  "start_latitude": 18.5204,
  "start_longitude": 73.8567,
  "end_latitude": 19.0760,
  "end_longitude": 72.8777,
  "waypoints": [
    {
      "latitude": 18.5204,
      "longitude": 73.8567,
      "name": "City A",
      "order": 0
    },
    {
      "latitude": 18.9647,
      "longitude": 72.8258,
      "name": "City B",
      "order": 1
    },
    {
      "latitude": 19.0176,
      "longitude": 72.8562,
      "name": "City C",
      "order": 2
    },
    {
      "latitude": 19.0760,
      "longitude": 72.8777,
      "name": "City D",
      "order": 3
    }
  ],
  "total_distance": 150.5,
  "estimated_duration": 240,
  "status": "active",
  "department_id": "uuid-of-department",
  "created_by": "uuid-of-user",
  "created_at": "2026-04-06T10:00:00",
  "updated_at": "2026-04-06T10:00:00"
}
```

**Error Response:**
```json
{
  "detail": "Route not found"
}
```

**Use Case:**
When creating a route schedule, first call this endpoint to get all cities on the route, then create schedules for each city using the city information.

### 1. Create Route Schedule
**Endpoint:** `POST /api/v1/route-schedules/`

**Request Body:**
```json
{
  "route_id": "uuid-of-route",
  "driver_id": "uuid-of-driver",  // Optional
  "user_id": "uuid-of-user",      // Optional
  "date": "2026-04-06",
  "departure_times": ["08:00", "10:15", "12:30", "15:00"],
  "city_id": "uuid-of-city",
  "city_type": "from_city"  // or "to_city" or "via_city"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "schedule": {
      "id": "uuid-of-schedule",
      "route_id": "uuid-of-route",
      "driver_id": "uuid-of-driver",  // null if not provided
      "user_id": "uuid-of-user",      // null if not provided
      "date": "2026-04-06",
      "departure_times": ["08:00", "10:15", "12:30", "15:00"],
      "city_id": "uuid-of-city",
      "city_name": "City A",
      "city_type": "from_city",
      "status": "active",
      "created_at": "2026-04-06T10:00:00",
      "updated_at": "2026-04-06T10:00:00"
    }
  },
  "message": "Route schedule created successfully"
}
```

### 2. Get Route Schedule by ID
**Endpoint:** `GET /api/v1/route-schedules/{schedule_id}`

**Response:**
```json
{
  "success": true,
  "data": {
    "schedule": {
      "id": "uuid-of-schedule",
      "route_id": "uuid-of-route",
      "driver_id": "uuid-of-driver",  // null if not provided
      "user_id": "uuid-of-user",      // null if not provided
      "date": "2026-04-06",
      "departure_times": ["08:00", "10:15", "12:30", "15:00"],
      "city_id": "uuid-of-city",
      "city_name": "City A",
      "city_type": "from_city",
      "status": "active",
      "created_at": "2026-04-06T10:00:00",
      "updated_at": "2026-04-06T10:00:00"
    }
  }
}
```

### 3. Get All Route Schedules (with optional filters)
**Endpoint:** `GET /api/v1/route-schedules/`

**Query Parameters:**
- `route_id` (Optional): Filter by route ID
- `driver_id` (Optional): Filter by driver ID
- `user_id` (Optional): Filter by user ID
- `date` (Optional): Filter by date (YYYY-MM-DD format)
- `city_id` (Optional): Filter by city ID
- `city_type` (Optional): Filter by city type (from_city, to_city, via_city)

**Response:**
```json
{
  "success": true,
  "data": {
    "schedules": [
      {
        "id": "uuid-of-schedule",
        "route_id": "uuid-of-route",
        "driver_id": "uuid-of-driver",  // null if not provided
        "user_id": "uuid-of-user",      // null if not provided
        "date": "2026-04-06",
        "departure_times": ["08:00", "10:15", "12:30", "15:00"],
        "city_id": "uuid-of-city",
        "city_name": "City A",
        "city_type": "from_city",
        "status": "active",
        "created_at": "2026-04-06T10:00:00",
        "updated_at": "2026-04-06T10:00:00"
      }
    ]
  }
}
```

### 4. Update Route Schedule
**Endpoint:** `PUT /api/v1/route-schedules/{schedule_id}`

**Request Body:**
```json
{
  "departure_times": ["09:00", "11:15", "13:30", "16:00"],  // Optional
  "status": "cancelled"  // Optional
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "schedule": {
      "id": "uuid-of-schedule",
      "route_id": "uuid-of-route",
      "driver_id": "uuid-of-driver",
      "user_id": "uuid-of-user",
      "date": "2026-04-06",
      "departure_times": ["09:00", "11:15", "13:30", "16:00"],
      "city_id": "uuid-of-city",
      "city_name": "City A",
      "city_type": "from_city",
      "status": "cancelled",
      "created_at": "2026-04-06T10:00:00",
      "updated_at": "2026-04-06T11:00:00"
    }
  },
  "message": "Route schedule updated successfully"
}
```

### 5. Delete Route Schedule
**Endpoint:** `DELETE /api/v1/route-schedules/{schedule_id}`

**Response:**
```json
{
  "success": true,
  "message": "Route schedule deleted successfully"
}
```

### 6. Get Route Schedules by Route and Date
**Endpoint:** `GET /api/v1/route-schedules/route/{route_id}/date/{date}`

**Response:**
```json
{
  "success": true,
  "data": {
    "route_id": "uuid-of-route",
    "route_name": "City A to City D",
    "date": "2026-04-06",
    "schedules": [
      {
        "id": "uuid-of-schedule-1",
        "route_id": "uuid-of-route",
        "driver_id": null,
        "user_id": null,
        "date": "2026-04-06",
        "departure_times": ["08:00", "10:15", "12:30", "15:00"],
        "city_id": "uuid-of-city-a",
        "city_name": "City A",
        "city_type": "from_city",
        "status": "active",
        "created_at": "2026-04-06T10:00:00",
        "updated_at": "2026-04-06T10:00:00"
      },
      {
        "id": "uuid-of-schedule-2",
        "route_id": "uuid-of-route",
        "driver_id": null,
        "user_id": null,
        "date": "2026-04-06",
        "departure_times": ["09:05", "11:10", "14:00"],
        "city_id": "uuid-of-city-d",
        "city_name": "City D",
        "city_type": "to_city",
        "status": "active",
        "created_at": "2026-04-06T10:00:00",
        "updated_at": "2026-04-06T10:00:00"
      }
    ]
  }
}
```

### 7. Get Driver Route Schedules by Date
**Endpoint:** `GET /api/v1/route-schedules/driver/{driver_id}/date/{date}`

**Response:**
```json
{
  "success": true,
  "data": {
    "driver_id": "uuid-of-driver",
    "driver_name": "John Doe",
    "date": "2026-04-06",
    "schedules": [
      {
        "id": "uuid-of-schedule",
        "route_id": "uuid-of-route",
        "route_name": "City A to City D",
        "driver_id": "uuid-of-driver",
        "user_id": "uuid-of-user",
        "date": "2026-04-06",
        "departure_times": ["08:00", "10:15", "12:30", "15:00"],
        "city_id": "uuid-of-city-a",
        "city_name": "City A",
        "city_type": "from_city",
        "status": "active",
        "created_at": "2026-04-06T10:00:00",
        "updated_at": "2026-04-06T10:00:00"
      }
    ]
  }
}
```

## Use Cases

### 1. Creating a Route Schedule for a Specific Route
When you want to define departure times for a route on a specific date:

1. Get the route ID from the routes API
2. Get the city IDs for from_city, to_city, and via_cities from the cities API
3. Create a schedule for each city with its departure times:
   - For City A (from_city): POST with city_type="from_city" and departure_times=["08:00", "10:15", "12:30", "15:00"]
   - For City D (to_city): POST with city_type="to_city" and departure_times=["09:05", "11:10", "14:00"]

### 2. Creating a Driver-Specific Schedule
When you want to assign specific departure times for a driver:

1. Get the driver ID from the drivers API
2. Create a schedule with the driver_id parameter included
3. The system will use this schedule for the specific driver

### 3. Getting Schedules for a Route and Date
When you want to display all departure times for a route on a specific date:

1. Call GET /api/v1/route-schedules/route/{route_id}/date/{date}
2. The response will include schedules for all cities on that route
3. Display the departure times for each city in your UI

### 4. Getting Schedules for a Driver and Date
When you want to display departure times for a specific driver on a specific date:

1. Call GET /api/v1/route-schedules/driver/{driver_id}/date/{date}
2. The response will include all schedules for that driver
3. Display the departure times in your UI

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "success": false,
  "error": {
    "code": "INVALID_DATE_FORMAT",
    "message": "Date must be in YYYY-MM-DD format"
  }
}
```

### 404 Not Found
```json
{
  "success": false,
  "error": {
    "code": "ROUTE_NOT_FOUND",
    "message": "Route not found"
  }
}
```

### 422 Unprocessable Entity
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [...]
  }
}
```

## Frontend Implementation Requirements

### 1. Route Schedule Management Page
Create a page where administrators can:
- View all route schedules
- Create new route schedules
- Edit existing route schedules
- Delete route schedules
- Filter schedules by route, driver, date, city, and city type

### 2. Driver Schedule View
Create a page where drivers can:
- View their assigned route schedules
- See departure times for each city on their route
- Filter schedules by date

### 3. Route Detail Page
Enhance the route detail page to:
- Display departure times for each city on the route
- Show schedules for different dates
- Allow administrators to manage schedules for the route

### 4. Date Selection
Implement a date picker component that:
- Allows selecting dates in YYYY-MM-DD format
- Validates the date format before making API calls
- Shows available schedules for the selected date

### 5. City Type Selection
Implement a dropdown or radio buttons for selecting city type:
- from_city
- to_city
- via_city

### 6. Departure Times Input
Implement a component for entering departure times:
- Allow adding multiple departure times
- Validate time format (HH:MM)
- Sort departure times in ascending order
- Allow removing departure times

### 7. Error Handling
Implement proper error handling for:
- Invalid date format
- Invalid time format
- Missing required fields
- Not found errors
- Validation errors

### 8. Loading States
Show loading indicators while:
- Creating, updating, or deleting schedules
- Fetching schedule data
- Processing API requests

### 9. Success Messages
Display success messages after:
- Creating a schedule
- Updating a schedule
- Deleting a schedule

## Example Workflow

### Creating a Complete Route Schedule

1. **Select Route**: User selects a route from a dropdown (e.g., "City A to City D")
2. **Select Date**: User picks a date using a date picker (e.g., "2026-04-06")
3. **Enter Departure Times**:
   - For City A (from_city): User enters ["08:00", "10:15", "12:30", "15:00"]
   - For City D (to_city): User enters ["09:05", "11:10", "14:00"]
4. **Submit**: User clicks "Create Schedule" button
5. **API Calls**:
   - POST /api/v1/route-schedules/ with city_type="from_city"
   - POST /api/v1/route-schedules/ with city_type="to_city"
6. **Display**: Show success message and display the created schedules

### Viewing Driver's Schedule

1. **Select Driver**: User selects a driver from a dropdown
2. **Select Date**: User picks a date using a date picker
3. **Fetch**: Call GET /api/v1/route-schedules/driver/{driver_id}/date/{date}
4. **Display**: Show the driver's schedules with departure times for each city

## Notes

- All date fields must be in YYYY-MM-DD format
- All time fields must be in HH:MM format (24-hour format)
- driver_id and user_id are optional - they can be null for general route schedules
- city_type must be one of: "from_city", "to_city", or "via_city"
- departure_times is stored as a JSON array in the database
- status can be "active" or "cancelled"
- All endpoints require authentication (valid JWT token)
