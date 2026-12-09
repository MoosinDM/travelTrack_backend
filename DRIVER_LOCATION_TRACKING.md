# Driver Location Tracking System

## Overview
This module provides comprehensive driver location tracking capabilities with user ID validation for data segregation and security.

## Features

### 1. Location Update Endpoint
**Endpoint:** `POST /api/v1/driver/location`

Store driver's current location with all tracking data.

**Request Headers:**
- Content-Type: application/json
- Authorization: Bearer {token}

**Request Body:**
```json
{
  "userId": "user_123",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "altitude": 10.5,
  "speed": 25.5,
  "heading": 180.0,
  "accuracy": 10.0,
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

**Validation Rules:**
- userId: Required, string, valid user identifier
- latitude: Required, number, -90 to 90
- longitude: Required, number, -180 to 180
- altitude: Optional, number
- speed: Optional, number, 0 to 1000 km/h
- heading: Optional, number
- accuracy: Optional, number

**Security:**
- Backend validates userId from token and ensures it matches the request body
- All database queries filter by userId to ensure data segregation

### 2. Get Driver's Location History
**Endpoint:** `GET /api/v1/driver/location/history`

Retrieve driver's location history for a specific time period.

**Query Parameters:**
- userId (required): User identifier
- startDate (required): ISO 8601 format
- endDate (required): ISO 8601 format
- limit (optional): Number of records to return (default: 100, max: 1000)
- offset (optional): Pagination offset (default: 0)

**Example Request:**
```
GET /api/v1/driver/location/history?userId=user_123&startDate=2024-01-15T00:00:00.000Z&endDate=2024-01-15T23:59:59.999Z&limit=100
```

**Response:**
```json
{
  "success": true,
  "data": {
    "userId": "user_123",
    "locations": [
      {
        "locationId": "loc_1234567890",
        "userId": "user_123",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "altitude": 10.5,
        "speed": 25.5,
        "heading": 180.0,
        "accuracy": 10.0,
        "timestamp": "2024-01-15T10:30:00.000Z",
        "createdAt": "2024-01-15T10:30:01.000Z"
      }
    ],
    "pagination": {
      "total": 500,
      "limit": 100,
      "offset": 0,
      "hasMore": true
    }
  }
}
```

### 3. Get Driver's Current Location
**Endpoint:** `GET /api/v1/driver/location/current`

Get the most recent location of a driver.

**Query Parameters:**
- userId (required): User identifier

**Example Request:**
```
GET /api/v1/driver/location/current?userId=user_123
```

**Response:**
```json
{
  "success": true,
  "data": {
    "userId": "user_123",
    "driverId": "driver_123",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "altitude": 10.5,
    "speed": 25.5,
    "heading": 180.0,
    "accuracy": 10.0,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "updatedAt": "2024-01-15T10:30:01.000Z"
  }
}
```

### 4. Start/Stop Tracking Endpoints

#### Start Tracking
**Endpoint:** `POST /api/v1/driver/start-tracking`

Mark driver as active and start tracking.

**Request Body:**
```json
{
  "userId": "user_123",
  "vehicleId": "vehicle_123",
  "routeId": "route_456",
  "notes": "Starting morning route"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "userId": "user_123"
  }
}
```

#### Stop Tracking
**Endpoint:** `POST /api/v1/driver/stop-tracking`

Stop tracking for a driver.

**Request Body:**
```json
{
  "userId": "user_123",
  "end_reason": "Shift completed"
}
```

### 5. Batch Location Update Endpoint
**Endpoint:** `POST /api/v1/driver/location/batch`

Accept multiple location updates in a single request (for queue syncing).

**Request Body:**
```json
{
  "userId": "user_123",
  "locations": [
    {
      "userId": "user_123",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "altitude": 10.5,
      "speed": 25.5,
      "heading": 180.0,
      "accuracy": 10.0,
      "timestamp": "2024-01-15T10:30:00.000Z"
    }
  ]
}
```

## Database Schema

### driver_locations Table
```sql
CREATE TABLE driver_locations (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  driver_id VARCHAR(36),
  tracking_session_id VARCHAR(36),
  latitude DECIMAL(10, 8) NOT NULL,
  longitude DECIMAL(11, 8) NOT NULL,
  altitude DECIMAL(10, 2),
  speed DECIMAL(6, 2),
  heading DECIMAL(5, 2),
  accuracy DECIMAL(8, 2),
  timestamp TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  queued_at TIMESTAMP,
  retry_count INT DEFAULT 0,
  INDEX idx_user_id (user_id),
  INDEX idx_driver_id (driver_id),
  INDEX idx_tracking_session_id (tracking_session_id),
  INDEX idx_timestamp (timestamp),
  INDEX idx_user_timestamp (user_id, timestamp)
);
```

### driver_tracking_sessions Table
```sql
CREATE TABLE driver_tracking_sessions (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  driver_id VARCHAR(36) NOT NULL,
  vehicle_id VARCHAR(36),
  route_id VARCHAR(36),
  start_time TIMESTAMP NOT NULL,
  end_time TIMESTAMP,
  status ENUM('active', 'completed', 'interrupted') NOT NULL,
  total_distance DECIMAL(10, 2),
  total_duration INT,
  average_speed DECIMAL(6, 2),
  location_count INT DEFAULT 0,
  notes TEXT,
  end_reason VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_user_id (user_id),
  INDEX idx_driver_id (driver_id),
  INDEX idx_status (status),
  INDEX idx_start_time (start_time)
);
```

### driver_status Table
```sql
CREATE TABLE driver_status (
  user_id VARCHAR(36) PRIMARY KEY,
  driver_id VARCHAR(36) NOT NULL,
  is_live BOOLEAN DEFAULT FALSE,
  current_session_id VARCHAR(36),
  last_location_id VARCHAR(36),
  last_update TIMESTAMP,
  FOREIGN KEY (current_session_id) REFERENCES driver_tracking_sessions(id),
  FOREIGN KEY (last_location_id) REFERENCES driver_locations(id)
);
```

## Implementation Notes

### Security
- **User ID in All Requests:** All API endpoints require userId in the request body or query parameters
- **Token Validation:** Backend extracts userId from JWT token and validates it against the request
- **Data Segregation:** All database queries filter by userId to ensure users can only access their own data
- **Authorization:** Always validate that the userId in the request matches the authenticated user's ID from the token

### Performance
- **Indexing:** Composite indexes on (user_id, timestamp) for efficient querying
- **Batch Operations:** Support for batch location updates to reduce API calls
- **Pagination:** Location history endpoints support pagination for large datasets

### Frontend Integration
- Update the frontend to include userId in all location data sent to the server
- Implement proper error handling for validation failures
- Use batch endpoint for syncing queued location updates

## Files Modified/Created

### Models
- `app/models/driver_location.py` - Driver location tracking models
- `app/models/user.py` - Added driver location relationships
- `app/models/driver.py` - Added tracking relationships

### Schemas
- `app/schemas/driver_location.py` - Request/response schemas

### Routers
- `app/routers/driver_location.py` - API endpoints

### Migrations
- `migrations/add_driver_location_indexes.sql` - Database indexes

## Setup Instructions

1. Run the database migration script to create necessary indexes:
```bash
sqlite3 traveltrack.db < migrations/add_driver_location_indexes.sql
```

2. Restart the application to load the new models and routes:
```bash
python -m uvicorn app.main:app --reload
```

3. Test the endpoints using the API documentation at `/docs`
