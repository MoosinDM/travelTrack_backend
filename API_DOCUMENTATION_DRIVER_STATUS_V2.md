# Driver Status V2 API Documentation

## Overview

This API provides endpoints for managing driver live/offline status using only the `DriverStatus` table. This is an independent implementation designed to work with the frontend "Go Live" button.

## Base URL

```
http://localhost:8000/api/v1/driver-status
```

## Authentication

All endpoints require authentication. Include the JWT token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### 1. Go Live

Mark a driver as live and start tracking session.

**Endpoint:** `POST /api/v1/driver-status/go-live`

**Request Body:**
```json
{
  "driver_id": "uuid-of-driver",
  "vehicle_id": "uuid-of-vehicle",  // optional
  "route_id": "uuid-of-route",      // optional
  "notes": "Starting shift"         // optional
}
```

**Response:**
```json
{
  "success": true,
  "message": "Driver is now live",
  "data": {
    "driver_id": "uuid-of-driver",
    "session_id": "uuid-of-session",
    "started_at": "2024-05-02T10:30:00.000000"
  }
}
```

**Error Responses:**
- `404 Not Found`: Driver not found
- `500 Internal Server Error`: Failed to mark driver as live

### 2. Go Offline

Mark a driver as offline and end tracking session.

**Endpoint:** `POST /api/v1/driver-status/go-offline`

**Request Body:**
```json
{
  "driver_id": "uuid-of-driver",
  "end_reason": "Shift ended"  // optional
}
```

**Response:**
```json
{
  "success": true,
  "message": "Driver is now offline",
  "data": {
    "driver_id": "uuid-of-driver",
    "ended_at": "2024-05-02T14:30:00.000000"
  }
}
```

**Error Responses:**
- `400 Bad Request`: Driver is already offline
- `404 Not Found`: Driver not found or driver status not found
- `500 Internal Server Error`: Failed to mark driver as offline

### 3. Get Driver Status

Get the current status of a driver.

**Endpoint:** `GET /api/v1/driver-status/driver/{driver_id}/status`

**Path Parameters:**
- `driver_id` (string): Driver's UUID

**Response:**
```json
{
  "driver_id": "uuid-of-driver",
  "user_id": "uuid-of-user",
  "is_live": true,
  "last_update": "2024-05-02T10:30:00.000000",
  "current_location": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2024-05-02T10:35:00.000000",
    "speed": 45.5,
    "heading": 90.0
  }
}
```

**Error Responses:**
- `404 Not Found`: Driver not found
- `500 Internal Server Error`: Failed to get driver status

### 4. Get Department Status

Get the status of all drivers in a department.

**Endpoint:** `GET /api/v1/driver-status/department/{department_id}/status`

**Path Parameters:**
- `department_id` (string): Department's UUID

**Response:**
```json
{
  "department_id": "uuid-of-department",
  "department_name": "New York Operations",
  "breakdown": {
    "total_drivers": 20,
    "live_count": 12,
    "offline_count": 8,
    "live_percentage": 60.0,
    "offline_percentage": 40.0
  },
  "live_drivers": [
    {
      "driver_id": "uuid-of-driver-1",
      "driver_name": "John Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "is_live": true,
      "last_update": "2024-05-02T10:35:00.000000",
      "current_location": {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "timestamp": "2024-05-02T10:35:00.000000",
        "speed": 45.5,
        "heading": 90.0
      }
    }
    // ... more live drivers
  ],
  "offline_drivers": [
    {
      "driver_id": "uuid-of-driver-2",
      "driver_name": "Jane Smith",
      "email": "jane.smith@example.com",
      "phone": "+0987654321",
      "is_live": false,
      "last_update": "2024-05-02T08:00:00.000000",
      "current_location": null
    }
    // ... more offline drivers
  ],
  "checked_at": "2024-05-02T10:36:00.000000"
}
```

**Error Responses:**
- `404 Not Found`: Department not found
- `500 Internal Server Error`: Failed to get department status

## Integration with Frontend

### Go Live Button

When the driver clicks the "Go Live" button:

1. Frontend should call `POST /api/v1/driver-status/go-live`
2. Include the driver_id in the request body
3. Optionally include vehicle_id, route_id, and notes
4. Handle the response and update UI accordingly

Example frontend code:
```javascript
async function goLive(driverId) {
  try {
    const response = await fetch('/api/v1/driver-status/go-live', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        driver_id: driverId,
        notes: 'Starting shift'
      })
    });

    const data = await response.json();

    if (data.success) {
      // Update UI to show driver is live
      console.log('Driver is now live:', data.data);
    }
  } catch (error) {
    console.error('Failed to go live:', error);
  }
}
```

### Go Offline Button

When the driver clicks the "Go Offline" button:

1. Frontend should call `POST /api/v1/driver-status/go-offline`
2. Include the driver_id in the request body
3. Optionally include end_reason
4. Handle the response and update UI accordingly

Example frontend code:
```javascript
async function goOffline(driverId) {
  try {
    const response = await fetch('/api/v1/driver-status/go-offline', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        driver_id: driverId,
        end_reason: 'Shift ended'
      })
    });

    const data = await response.json();

    if (data.success) {
      // Update UI to show driver is offline
      console.log('Driver is now offline:', data.data);
    }
  } catch (error) {
    console.error('Failed to go offline:', error);
  }
}
```

### Department Dashboard

To display driver status on the department dashboard:

1. Call `GET /api/v1/driver-status/department/{department_id}/status`
2. Display the breakdown statistics
3. Show lists of live and offline drivers
4. Update the display periodically (e.g., every 30 seconds)

Example frontend code:
```javascript
async function getDepartmentStatus(departmentId) {
  try {
    const response = await fetch(
      `/api/v1/driver-status/department/${departmentId}/status`,
      {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      }
    );

    const data = await response.json();

    // Display breakdown statistics
    console.log('Total drivers:', data.breakdown.total_drivers);
    console.log('Live drivers:', data.breakdown.live_count);
    console.log('Offline drivers:', data.breakdown.offline_count);
    console.log('Live percentage:', data.breakdown.live_percentage);

    // Display live drivers list
    data.live_drivers.forEach(driver => {
      console.log(`${driver.driver_name} is live`);
      // Display driver information and location on map
    });

    // Display offline drivers list
    data.offline_drivers.forEach(driver => {
      console.log(`${driver.driver_name} is offline`);
      // Display driver information
    });
  } catch (error) {
    console.error('Failed to get department status:', error);
  }
}
```

## Data Models

### DriverStatus Table

The `DriverStatus` table stores the current status of each driver:

| Column | Type | Description |
|--------|------|-------------|
| user_id | UUID | User's unique identifier (primary key) |
| driver_id | UUID | Driver's unique identifier |
| is_live | Boolean | Whether the driver is currently live |
| current_session_id | UUID | Current tracking session ID |
| last_location_id | UUID | Last location update ID |
| last_update | DateTime | Last status update timestamp |

### DriverTrackingSession Table

The `DriverTrackingSession` table tracks driver sessions:

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Session's unique identifier (primary key) |
| user_id | UUID | User's unique identifier |
| driver_id | UUID | Driver's unique identifier |
| vehicle_id | UUID | Vehicle ID |
| route_id | UUID | Route ID |
| start_time | DateTime | Session start time |
| end_time | DateTime | Session end time |
| status | String | Session status (active, completed) |
| total_distance | Decimal | Total distance traveled |
| total_duration | Integer | Total duration in seconds |
| average_speed | Decimal | Average speed |
| location_count | Integer | Number of location updates |
| notes | Text | Session notes |
| end_reason | String | Reason for ending session |
| created_at | DateTime | Record creation timestamp |
| updated_at | DateTime | Record update timestamp |

## Notes

- All timestamps are in UTC
- All UUIDs are string representations
- The implementation uses only the `DriverStatus` table for status tracking
- Location updates are handled separately through the existing `/api/v1/driver/location` endpoint
- The `DriverStatus.last_location_id` is updated when location updates are received
