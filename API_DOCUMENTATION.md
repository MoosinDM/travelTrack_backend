# TravelTrack API Documentation

## Table of Contents
- [Authentication](#authentication)
- [Users](#users)
- [Drivers](#drivers)
- [Buses](#buses)
- [Locations](#locations)
- [Routes](#routes)
- [Route Schedules](#route-schedules)
- [Trips](#trips)
- [Departments](#departments)
- [Issues](#issues)
- [Requests](#requests)
- [Analytics](#analytics)
- [Driver Location](#driver-location)

---

## Authentication

### 1. Register User
**Endpoint:** `POST /api/v1/auth/register`

**Description:** Register a new user account

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123",
  "name": "John Doe",
  "phone": "+1234567890",
  "user_type": "Normal"
}
```

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Email already registered"
}
```

---

### 2. Login
**Endpoint:** `POST /api/v1/auth/login`

**Description:** Authenticate user and receive access tokens

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Incorrect email or password"
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "Account is inactive"
}
```

---

### 3. Logout
**Endpoint:** `POST /api/v1/auth/logout`

**Description:** Logout current user session

**Response (200 OK):**
```json
{
  "message": "Successfully logged out"
}
```

---

### 4. Refresh Token
**Endpoint:** `POST /api/v1/auth/refresh-token`

**Description:** Refresh access token using refresh token

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid refresh token"
}
```

---

### 5. Forgot Password
**Endpoint:** `POST /api/v1/auth/forgot-password`

**Description:** Request password reset email

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Response (200 OK):**
```json
{
  "message": "If email exists, password reset link has been sent"
}
```

---

### 6. Reset Password
**Endpoint:** `POST /api/v1/auth/reset-password`

**Description:** Reset password using reset token

**Request Body:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "new_password": "NewSecurePassword123"
}
```

**Response (200 OK):**
```json
{
  "message": "Password has been reset successfully"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired token"
}
```

---

### 7. Verify Email
**Endpoint:** `POST /api/v1/auth/verify-email`

**Description:** Verify user email address

**Request Body:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "message": "Email verified successfully"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired token"
}
```

---

## Users

### 1. Get All Users
**Endpoint:** `GET /api/v1/users`

**Description:** Retrieve list of all users (Admin only)

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "name": "John Doe",
    "phone": "+1234567890",
    "user_type": "Normal",
    "profile_picture_url": "https://example.com/avatar.jpg",
    "account_status": "active",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "last_login": "2024-01-01T00:00:00Z"
  }
]
```

---

### 2. Get User by ID
**Endpoint:** `GET /api/v1/users/{id}`

**Description:** Retrieve specific user details

**Path Parameters:**
- `id` (UUID, required): User ID

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "phone": "+1234567890",
  "user_type": "Normal",
  "profile_picture_url": "https://example.com/avatar.jpg",
  "account_status": "active",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T00:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "User not found"
}
```

---

### 3. Get Current User
**Endpoint:** `GET /api/v1/users/me`

**Description:** Get current authenticated user details

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "phone": "+1234567890",
  "user_type": "Normal",
  "profile_picture_url": "https://example.com/avatar.jpg",
  "account_status": "active",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update User
**Endpoint:** `PUT /api/v1/users/{id}`

**Description:** Update user information

**Path Parameters:**
- `id` (UUID, required): User ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "name": "John Updated",
  "phone": "+1234567890",
  "profile_picture_url": "https://example.com/new-avatar.jpg"
}
```

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Updated",
  "phone": "+1234567890",
  "user_type": "Normal",
  "profile_picture_url": "https://example.com/new-avatar.jpg",
  "account_status": "active",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z",
  "last_login": "2024-01-01T00:00:00Z"
}
```

---

### 5. Delete User
**Endpoint:** `DELETE /api/v1/users/{id}`

**Description:** Delete a user account (Admin only)

**Path Parameters:**
- `id` (UUID, required): User ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "User deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "User not found"
}
```

---

### 6. Get User Statistics
**Endpoint:** `GET /api/v1/users/stats`

**Description:** Get user statistics and metrics

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "total_users": 1500,
  "active_users": 1200,
  "inactive_users": 300,
  "users_by_type": {
    "Normal": 1000,
    "Driver": 300,
    "Departmental Admin": 150,
    "Super Admin": 50
  },
  "new_users_this_month": 150
}
```

---

### 7. Get User Growth
**Endpoint:** `GET /api/v1/users/growth`

**Description:** Get user growth metrics over time

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "growth_data": [
    {
      "date": "2024-01-01",
      "new_users": 50,
      "total_users": 1000
    },
    {
      "date": "2024-01-02",
      "new_users": 45,
      "total_users": 1045
    }
  ]
}
```

---

## Drivers

### 1. Get All Drivers
**Endpoint:** `GET /api/v1/drivers`

**Description:** Retrieve list of all drivers

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status (online/offline)

**Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "license_number": "DRV123456",
    "assigned_bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "current_status": "online",
    "today_working_hours": 6.5,
    "yesterday_working_hours": 8.0,
    "weekly_working_hours": 42.5,
    "current_latitude": 40.7128,
    "current_longitude": -74.0060,
    "last_location_update": "2024-01-01T12:00:00Z"
  }
]
```

---

### 2. Get Driver by ID
**Endpoint:** `GET /api/v1/drivers/{id}`

**Description:** Retrieve specific driver details

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "license_number": "DRV123456",
  "assigned_bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "current_status": "online",
  "today_working_hours": 6.5,
  "yesterday_working_hours": 8.0,
  "weekly_working_hours": 42.5,
  "current_latitude": 40.7128,
  "current_longitude": -74.0060,
  "last_location_update": "2024-01-01T12:00:00Z",
  "user": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "email": "driver@example.com",
    "name": "John Driver",
    "phone": "+1234567890"
  }
}
```

---

### 3. Update Driver Status
**Endpoint:** `PUT /api/v1/drivers/{id}/status`

**Description:** Update driver online/offline status

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "status": "online"
}
```

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "current_status": "online",
  "message": "Driver status updated successfully"
}
```

---

### 4. Get Driver Working Hours
**Endpoint:** `GET /api/v1/drivers/{id}/working-hours`

**Description:** Get driver working hours information

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Response (200 OK):**
```json
{
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "today_working_hours": 6.5,
  "yesterday_working_hours": 8.0,
  "weekly_working_hours": 42.5,
  "monthly_working_hours": 160.0,
  "last_updated": "2024-01-01T12:00:00Z"
}
```

---

### 5. Get Driver Location
**Endpoint:** `GET /api/v1/drivers/{id}/location`

**Description:** Get current driver location

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Response (200 OK):**
```json
{
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "current_latitude": 40.7128,
  "current_longitude": -74.0060,
  "last_location_update": "2024-01-01T12:00:00Z",
  "accuracy": 10.5
}
```

---

### 6. Update Driver Location
**Endpoint:** `PUT /api/v1/drivers/{id}/location`

**Description:** Update driver current location

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060,
  "accuracy": 10.5
}
```

**Response (200 OK):**
```json
{
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "current_latitude": 40.7128,
  "current_longitude": -74.0060,
  "last_location_update": "2024-01-01T12:00:00Z",
  "message": "Location updated successfully"
}
```

---

### 7. Get Driver Trips
**Endpoint:** `GET /api/v1/drivers/{id}/trips`

**Description:** Get all trips for a specific driver

**Path Parameters:**
- `id` (UUID, required): Driver ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "end_time": "2024-01-01T12:00:00Z",
    "status": "completed",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

## Buses

### 1. Get All Buses
**Endpoint:** `GET /api/v1/buses`

**Description:** Retrieve list of all buses

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status
- `department_id` (UUID, optional): Filter by department

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "capacity": 50,
    "current_status": "online",
    "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "last_maintenance_date": "2024-01-01"
  }
]
```

---

### 2. Get Bus by ID
**Endpoint:** `GET /api/v1/buses/{id}`

**Description:** Retrieve specific bus details

**Path Parameters:**
- `id` (UUID, required): Bus ID

**Response (200 OK):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "bus_number": "BUS-001",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "capacity": 50,
  "current_status": "online",
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "last_maintenance_date": "2024-01-01",
  "route": {
    "id": "990e8400-e29b-41d4-a716-446655440004",
    "route_name": "Downtown Express",
    "route_code": "RT-001"
  },
  "driver": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "license_number": "DRV123456",
    "current_status": "online"
  },
  "department": {
    "id": "aa0e8400-e29b-41d4-a716-446655440005",
    "department_name": "Central Transport",
    "department_code": "DEPT-001"
  }
}
```

---

### 3. Create Bus
**Endpoint:** `POST /api/v1/buses`

**Description:** Create a new bus

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "bus_number": "BUS-001",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "capacity": 50,
  "current_status": "offline",
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005"
}
```

**Response (201 Created):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "bus_number": "BUS-001",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "capacity": 50,
  "current_status": "offline",
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update Bus
**Endpoint:** `PUT /api/v1/buses/{id}`

**Description:** Update bus information

**Path Parameters:**
- `id` (UUID, required): Bus ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "bus_number": "BUS-001-UPDATED",
  "capacity": 55,
  "current_status": "online"
}
```

**Response (200 OK):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "bus_number": "BUS-001-UPDATED",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "capacity": 55,
  "current_status": "online",
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z",
  "last_maintenance_date": "2024-01-01"
}
```

---

### 5. Delete Bus
**Endpoint:** `DELETE /api/v1/buses/{id}`

**Description:** Delete a bus

**Path Parameters:**
- `id` (UUID, required): Bus ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "Bus deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Bus not found"
}
```

---

### 6. Get Buses by Department
**Endpoint:** `GET /api/v1/buses/department/{departmentId}`

**Description:** Get all buses belonging to a specific department

**Path Parameters:**
- `departmentId` (UUID, required): Department ID

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "capacity": 50,
    "current_status": "online",
    "department_id": "aa0e8400-e29b-41d4-a716-446655440005"
  }
]
```

---

### 7. Get Live Buses
**Endpoint:** `GET /api/v1/buses/status/live`

**Description:** Get all buses currently online

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "current_status": "online",
    "current_latitude": 40.7128,
    "current_longitude": -74.0060,
    "last_location_update": "2024-01-01T12:00:00Z"
  }
]
```

---

### 8. Get Offline Buses
**Endpoint:** `GET /api/v1/buses/status/offline`

**Description:** Get all buses currently offline

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440003",
    "bus_number": "BUS-002",
    "current_status": "offline",
    "last_location_update": "2024-01-01T08:00:00Z"
  }
]
```

---

### 9. Update Bus Status
**Endpoint:** `PUT /api/v1/buses/{id}/status`

**Description:** Update bus status

**Path Parameters:**
- `id` (UUID, required): Bus ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "status": "online"
}
```

**Response (200 OK):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "current_status": "online",
  "message": "Bus status updated successfully"
}
```

---

### 10. Assign Driver to Bus
**Endpoint:** `PUT /api/v1/buses/{id}/assign-driver`

**Description:** Assign a driver to a bus

**Path Parameters:**
- `id` (UUID, required): Bus ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "driver_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response (200 OK):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Driver assigned successfully"
}
```

---

## Locations

### 1. Create Location
**Endpoint:** `POST /api/v1/locations`

**Description:** Create a new bus location record

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2024-01-01T12:00:00Z",
  "speed": 45.5,
  "heading": 180.0,
  "accuracy": 10.5
}
```

**Response (201 Created):**
```json
{
  "id": "bb0e8400-e29b-41d4-a716-446655440006",
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2024-01-01T12:00:00Z",
  "speed": 45.5,
  "heading": 180.0,
  "accuracy": 10.5
}
```

---

### 2. Get Bus Locations
**Endpoint:** `GET /api/v1/locations/bus/{busId}`

**Description:** Get all location records for a bus

**Path Parameters:**
- `busId` (UUID, required): Bus ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "bb0e8400-e29b-41d4-a716-446655440006",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2024-01-01T12:00:00Z",
    "speed": 45.5,
    "heading": 180.0,
    "accuracy": 10.5
  }
]
```

---

### 3. Get Latest Bus Location
**Endpoint:** `GET /api/v1/locations/bus/{busId}/latest`

**Description:** Get the most recent location for a bus

**Path Parameters:**
- `busId` (UUID, required): Bus ID

**Response (200 OK):**
```json
{
  "id": "bb0e8400-e29b-41d4-a716-446655440006",
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2024-01-01T12:00:00Z",
  "speed": 45.5,
  "heading": 180.0,
  "accuracy": 10.5
}
```

---

### 4. Get Bus Location History
**Endpoint:** `GET /api/v1/locations/bus/{busId}/history`

**Description:** Get location history for a bus within a time range

**Path Parameters:**
- `busId` (UUID, required): Bus ID

**Query Parameters:**
- `start_date` (string, required): Start date (ISO 8601 format)
- `end_date` (string, required): End date (ISO 8601 format)
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "bb0e8400-e29b-41d4-a716-446655440006",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2024-01-01T12:00:00Z",
    "speed": 45.5,
    "heading": 180.0,
    "accuracy": 10.5
  }
]
```

---

### 5. Get Nearby Locations
**Endpoint:** `GET /api/v1/locations/nearby`

**Description:** Get buses near a specific location

**Query Parameters:**
- `latitude` (number, required): Center latitude
- `longitude` (number, required): Center longitude
- `radius` (number, optional): Search radius in kilometers (default: 1)

**Response (200 OK):**
```json
[
  {
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "distance": 0.5,
    "timestamp": "2024-01-01T12:00:00Z"
  }
]
```

---

## Routes

### 1. Get All Routes
**Endpoint:** `GET /api/v1/routes`

**Description:** Retrieve list of all routes

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `department_id` (UUID, optional): Filter by department

**Response (200 OK):**
```json
[
  {
    "id": "990e8400-e29b-41d4-a716-446655440004",
    "route_name": "Downtown Express",
    "route_code": "RT-001",
    "start_latitude": 40.7128,
    "start_longitude": -74.0060,
    "end_latitude": 40.7589,
    "end_longitude": -73.9851,
    "waypoints": "[{"lat":40.7200,"lng":-74.0000}]",
    "total_distance": 15.5,
    "estimated_duration": 45,
    "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 2. Get Route by ID
**Endpoint:** `GET /api/v1/routes/{id}`

**Description:** Retrieve specific route details

**Path Parameters:**
- `id` (UUID, required): Route ID

**Response (200 OK):**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440004",
  "route_name": "Downtown Express",
  "route_code": "RT-001",
  "start_latitude": 40.7128,
  "start_longitude": -74.0060,
  "end_latitude": 40.7589,
  "end_longitude": -73.9851,
  "waypoints": "[{"lat":40.7200,"lng":-74.0000}]",
  "total_distance": 15.5,
  "estimated_duration": 45,
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "department": {
    "id": "aa0e8400-e29b-41d4-a716-446655440005",
    "department_name": "Central Transport",
    "department_code": "DEPT-001"
  }
}
```

---

### 3. Create Route
**Endpoint:** `POST /api/v1/routes`

**Description:** Create a new route

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "route_name": "Downtown Express",
  "route_code": "RT-001",
  "start_latitude": 40.7128,
  "start_longitude": -74.0060,
  "end_latitude": 40.7589,
  "end_longitude": -73.9851,
  "waypoints": "[{"lat":40.7200,"lng":-74.0000}]",
  "total_distance": 15.5,
  "estimated_duration": 45,
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005"
}
```

**Response (201 Created):**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440004",
  "route_name": "Downtown Express",
  "route_code": "RT-001",
  "start_latitude": 40.7128,
  "start_longitude": -74.0060,
  "end_latitude": 40.7589,
  "end_longitude": -73.9851,
  "waypoints": "[{"lat":40.7200,"lng":-74.0000}]",
  "total_distance": 15.5,
  "estimated_duration": 45,
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update Route
**Endpoint:** `PUT /api/v1/routes/{id}`

**Description:** Update route information

**Path Parameters:**
- `id` (UUID, required): Route ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "route_name": "Downtown Express Updated",
  "total_distance": 16.0,
  "estimated_duration": 50
}
```

**Response (200 OK):**
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440004",
  "route_name": "Downtown Express Updated",
  "route_code": "RT-001",
  "start_latitude": 40.7128,
  "start_longitude": -74.0060,
  "end_latitude": 40.7589,
  "end_longitude": -73.9851,
  "waypoints": "[{"lat":40.7200,"lng":-74.0000}]",
  "total_distance": 16.0,
  "estimated_duration": 50,
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

---

### 5. Delete Route
**Endpoint:** `DELETE /api/v1/routes/{id}`

**Description:** Delete a route

**Path Parameters:**
- `id` (UUID, required): Route ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "Route deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Route not found"
}
```

---

### 6. Get Routes by Department
**Endpoint:** `GET /api/v1/routes/department/{departmentId}`

**Description:** Get all routes belonging to a specific department

**Path Parameters:**
- `departmentId` (UUID, required): Department ID

**Response (200 OK):**
```json
[
  {
    "id": "990e8400-e29b-41d4-a716-446655440004",
    "route_name": "Downtown Express",
    "route_code": "RT-001",
    "total_distance": 15.5,
    "estimated_duration": 45,
    "department_id": "aa0e8400-e29b-41d4-a716-446655440005"
  }
]
```

---

### 7. Get Buses on Route
**Endpoint:** `GET /api/v1/routes/{id}/buses`

**Description:** Get all buses currently assigned to a route

**Path Parameters:**
- `id` (UUID, required): Route ID

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "capacity": 50,
    "current_status": "online"
  }
]
```

---

## Route Schedules

### 1. Create Route Schedule
**Endpoint:** `POST /api/route-schedules/`

**Description:** Creates a new route schedule with specified departure times for a city on a particular route.

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "route_id": "uuid",
  "driver_id": "uuid (optional)",
  "user_id": "uuid (optional)",
  "date": "YYYY-MM-DD",
  "departure_times": ["08:00", "12:00", "18:00"],
  "city_id": "uuid",
  "city_type": "from_city"
}
```

**Response (200 OK):**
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
      "departure_times": ["08:00", "12:00", "18:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  },
  "message": "Route schedule created successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_DATE_FORMAT",
    "message": "Date must be in YYYY-MM-DD format"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": {
    "code": "ROUTE_NOT_FOUND",
    "message": "Route not found"
  }
}
```

---

### 2. Get Route Schedule by ID
**Endpoint:** `GET /api/route-schedules/{schedule_id}`

**Description:** Retrieves a specific route schedule by its ID.

**Path Parameters:**
- `schedule_id` (UUID, required): The ID of the schedule

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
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
      "departure_times": ["08:00", "12:00", "18:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_SCHEDULE_ID",
    "message": "Invalid schedule ID format"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": {
    "code": "SCHEDULE_NOT_FOUND",
    "message": "Route schedule not found"
  }
}
```

---

### 3. Get All Route Schedules
**Endpoint:** `GET /api/route-schedules/`

**Description:** Retrieves all route schedules with optional filtering.

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `route_id` (UUID, optional): Filter by route ID
- `driver_id` (UUID, optional): Filter by driver ID
- `user_id` (UUID, optional): Filter by user ID
- `date` (string, optional): Filter by date (YYYY-MM-DD format)
- `city_id` (UUID, optional): Filter by city ID
- `city_type` (string, optional): Filter by city type ("from_city", "to_city", or "via_city")

**Example Request:**
```
GET /api/route-schedules/?driver_id=xxx&date=2024-01-01
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "schedules": [
      {
        "id": "uuid",
        "route_id": "uuid",
        "driver_id": "uuid",
        "user_id": "uuid",
        "date": "YYYY-MM-DD",
        "departure_times": ["08:00", "12:00", "18:00"],
        "city_id": "uuid",
        "city_name": "City Name",
        "city_type": "from_city",
        "status": "active",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_DATE_FORMAT",
    "message": "Date must be in YYYY-MM-DD format"
  }
}
```

---

### 4. Update Route Schedule
**Endpoint:** `PUT /api/route-schedules/{schedule_id}`

**Description:** Updates an existing route schedule.

**Path Parameters:**
- `schedule_id` (UUID, required): The ID of the schedule to update

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "departure_times": ["09:00", "13:00", "19:00"],
  "status": "active"
}
```

**Response (200 OK):**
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
      "departure_times": ["09:00", "13:00", "19:00"],
      "city_id": "uuid",
      "city_name": "City Name",
      "city_type": "from_city",
      "status": "active",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  },
  "message": "Route schedule updated successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_SCHEDULE_ID",
    "message": "Invalid schedule ID format"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": {
    "code": "SCHEDULE_NOT_FOUND",
    "message": "Route schedule not found"
  }
}
```

---

### 5. Delete Route Schedule
**Endpoint:** `DELETE /api/route-schedules/{schedule_id}`

**Description:** Deletes a route schedule by its ID.

**Path Parameters:**
- `schedule_id` (UUID, required): The ID of the schedule to delete

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Route schedule deleted successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_SCHEDULE_ID",
    "message": "Invalid schedule ID format"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": {
    "code": "SCHEDULE_NOT_FOUND",
    "message": "Route schedule not found"
  }
}
```

---

### 6. Get Similar Schedules
**Endpoint:** `POST /api/route-schedules/similar`

**Description:** Retrieves previous schedule data based on driver, from city, to city, and via cities. This API helps users easily assign the same schedule for a new day when a driver is traveling the same route.

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "driver_id": "uuid",
  "from_city_id": "uuid",
  "to_city_id": "uuid",
  "via_city_ids": ["uuid1", "uuid2"],
  "date": "YYYY-MM-DD",
  "limit": 5
}
```

**Request Parameters:**
- `driver_id` (UUID, required): The ID of the driver
- `from_city_id` (UUID, required): The ID of the starting city
- `to_city_id` (UUID, required): The ID of the destination city
- `via_city_ids` (List[UUID], optional): List of intermediate city IDs
- `date` (string, required): The date for which to find similar schedules (YYYY-MM-DD format)
- `limit` (integer, optional): Maximum number of results to return (default: 5, range: 1-20)

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "similar_schedules": [
      {
        "id": "uuid",
        "route_id": "uuid",
        "driver_id": "uuid",
        "date": "YYYY-MM-DD",
        "departure_times": [
          {
            "city_id": "uuid",
            "city_name": "City A",
            "city_type": "from_city",
            "times": ["08:00", "12:00", "18:00"]
          },
          {
            "city_id": "uuid",
            "city_name": "City B",
            "city_type": "via_city",
            "times": ["10:00", "14:00", "20:00"]
          },
          {
            "city_id": "uuid",
            "city_name": "City C",
            "city_type": "to_city",
            "times": ["15:00", "19:00", "23:00"]
          }
        ],
        "status": "active",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
      }
    ]
  },
  "message": "Similar schedules retrieved successfully"
}
```

**Use Case Example:**
A driver previously traveled from City A to City C via City B on January 1st with specific departure times at each city. Today (January 15th), the same driver needs to travel the same route (City A → City B → City C). Using this API, you can fetch the previous schedule data and easily assign the same departure times for today's journey.

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_DATE_FORMAT",
    "message": "Date must be in YYYY-MM-DD format"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": {
    "code": "DRIVER_NOT_FOUND",
    "message": "Driver not found"
  }
}
```

---

## Route Schedule Notes

1. All date fields must be in YYYY-MM-DD format
2. All time fields must be in HH:MM format (24-hour)
3. All UUID fields must be valid UUID strings
4. The `city_type` field can only have values: "from_city", "to_city", or "via_city"
5. The `status` field can have values: "active" or "cancelled"
6. When creating schedules, you need to create separate entries for each city (from, via, and to cities) on the route
7. The similar schedules API is particularly useful for quickly assigning schedules for recurring routes
8. All API endpoints require authentication

---

## Trips

### 1. Get All Trips
**Endpoint:** `GET /api/v1/trips`

**Description:** Retrieve list of all trips

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status
- `date` (string, optional): Filter by date (YYYY-MM-DD)

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "end_time": "2024-01-01T12:00:00Z",
    "status": "completed",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

### 2. Get Trip by ID
**Endpoint:** `GET /api/v1/trips/{id}`

**Description:** Retrieve specific trip details

**Path Parameters:**
- `id` (UUID, required): Trip ID

**Response (200 OK):**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440003",
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "start_time": "2024-01-01T08:00:00Z",
  "end_time": "2024-01-01T12:00:00Z",
  "status": "completed",
  "total_distance": 25.5,
  "total_duration": 240,
  "passenger_count": 45,
  "date": "2024-01-01",
  "bus": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "capacity": 50
  },
  "driver": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "license_number": "DRV123456"
  },
  "route": {
    "id": "990e8400-e29b-41d4-a716-446655440004",
    "route_name": "Downtown Express",
    "route_code": "RT-001"
  }
}
```

---

### 3. Create Trip
**Endpoint:** `POST /api/v1/trips`

**Description:** Create a new trip

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "start_time": "2024-01-01T08:00:00Z",
  "status": "scheduled",
  "date": "2024-01-01"
}
```

**Response (201 Created):**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440003",
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "start_time": "2024-01-01T08:00:00Z",
  "status": "scheduled",
  "date": "2024-01-01"
}
```

---

### 4. Update Trip
**Endpoint:** `PUT /api/v1/trips/{id}`

**Description:** Update trip information

**Path Parameters:**
- `id` (UUID, required): Trip ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "end_time": "2024-01-01T12:00:00Z",
  "status": "completed",
  "total_distance": 25.5,
  "total_duration": 240,
  "passenger_count": 45
}
```

**Response (200 OK):**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440003",
  "bus_id": "770e8400-e29b-41d4-a716-446655440002",
  "driver_id": "550e8400-e29b-41d4-a716-446655440000",
  "route_id": "990e8400-e29b-41d4-a716-446655440004",
  "start_time": "2024-01-01T08:00:00Z",
  "end_time": "2024-01-01T12:00:00Z",
  "status": "completed",
  "total_distance": 25.5,
  "total_duration": 240,
  "passenger_count": 45,
  "date": "2024-01-01"
}
```

---

### 5. Get Trips by Bus
**Endpoint:** `GET /api/v1/trips/bus/{busId}`

**Description:** Get all trips for a specific bus

**Path Parameters:**
- `busId` (UUID, required): Bus ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "end_time": "2024-01-01T12:00:00Z",
    "status": "completed",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

### 6. Get Trips by Driver
**Endpoint:** `GET /api/v1/trips/driver/{driverId}`

**Description:** Get all trips for a specific driver

**Path Parameters:**
- `driverId` (UUID, required): Driver ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "end_time": "2024-01-01T12:00:00Z",
    "status": "completed",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

### 7. Get Trips by Date
**Endpoint:** `GET /api/v1/trips/date/{date}`

**Description:** Get all trips for a specific date

**Path Parameters:**
- `date` (string, required): Date in YYYY-MM-DD format

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "end_time": "2024-01-01T12:00:00Z",
    "status": "completed",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

### 8. Get Yesterday's Running Trips
**Endpoint:** `GET /api/v1/trips/yesterday/running`

**Description:** Get all running trips from yesterday

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "status": "running",
    "total_distance": 25.5,
    "total_duration": 240,
    "passenger_count": 45,
    "date": "2024-01-01"
  }
]
```

---

### 9. Get Yesterday's Not Running Trips
**Endpoint:** `GET /api/v1/trips/yesterday/not-running`

**Description:** Get all trips from yesterday that didn't run

**Response (200 OK):**
```json
[
  {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "bus_id": "770e8400-e29b-41d4-a716-446655440002",
    "driver_id": "550e8400-e29b-41d4-a716-446655440000",
    "route_id": "990e8400-e29b-41d4-a716-446655440004",
    "start_time": "2024-01-01T08:00:00Z",
    "status": "cancelled",
    "date": "2024-01-01"
  }
]
```

---

### 10. Update Trip Status
**Endpoint:** `PUT /api/v1/trips/{id}/status`

**Description:** Update trip status

**Path Parameters:**
- `id` (UUID, required): Trip ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "status": "running"
}
```

**Response (200 OK):**
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440003",
  "status": "running",
  "message": "Trip status updated successfully"
}
```

---

## Departments

### 1. Get All Departments
**Endpoint:** `GET /api/v1/departments`

**Description:** Retrieve list of all departments

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "aa0e8400-e29b-41d4-a716-446655440005",
    "department_name": "Central Transport",
    "department_code": "DEPT-001",
    "admin_id": "660e8400-e29b-41d4-a716-446655440001",
    "address": "123 Main St, City",
    "contact_email": "admin@centraltransport.com",
    "contact_phone": "+1234567890",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 2. Get Department by ID
**Endpoint:** `GET /api/v1/departments/{id}`

**Description:** Retrieve specific department details

**Path Parameters:**
- `id` (UUID, required): Department ID

**Response (200 OK):**
```json
{
  "id": "aa0e8400-e29b-41d4-a716-446655440005",
  "department_name": "Central Transport",
  "department_code": "DEPT-001",
  "admin_id": "660e8400-e29b-41d4-a716-446655440001",
  "address": "123 Main St, City",
  "contact_email": "admin@centraltransport.com",
  "contact_phone": "+1234567890",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "admin": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "email": "admin@centraltransport.com",
    "name": "Admin User"
  }
}
```

---

### 3. Create Department
**Endpoint:** `POST /api/v1/departments`

**Description:** Create a new department

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "department_name": "Central Transport",
  "department_code": "DEPT-001",
  "admin_id": "660e8400-e29b-41d4-a716-446655440001",
  "address": "123 Main St, City",
  "contact_email": "admin@centraltransport.com",
  "contact_phone": "+1234567890"
}
```

**Response (201 Created):**
```json
{
  "id": "aa0e8400-e29b-41d4-a716-446655440005",
  "department_name": "Central Transport",
  "department_code": "DEPT-001",
  "admin_id": "660e8400-e29b-41d4-a716-446655440001",
  "address": "123 Main St, City",
  "contact_email": "admin@centraltransport.com",
  "contact_phone": "+1234567890",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update Department
**Endpoint:** `PUT /api/v1/departments/{id}`

**Description:** Update department information

**Path Parameters:**
- `id` (UUID, required): Department ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "department_name": "Central Transport Updated",
  "address": "456 New St, City",
  "contact_email": "newemail@centraltransport.com"
}
```

**Response (200 OK):**
```json
{
  "id": "aa0e8400-e29b-41d4-a716-446655440005",
  "department_name": "Central Transport Updated",
  "department_code": "DEPT-001",
  "admin_id": "660e8400-e29b-41d4-a716-446655440001",
  "address": "456 New St, City",
  "contact_email": "newemail@centraltransport.com",
  "contact_phone": "+1234567890",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

---

### 5. Delete Department
**Endpoint:** `DELETE /api/v1/departments/{id}`

**Description:** Delete a department

**Path Parameters:**
- `id` (UUID, required): Department ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "Department deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Department not found"
}
```

---

### 6. Get Department Buses
**Endpoint:** `GET /api/v1/departments/{id}/buses`

**Description:** Get all buses belonging to a department

**Path Parameters:**
- `id` (UUID, required): Department ID

**Response (200 OK):**
```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "bus_number": "BUS-001",
    "capacity": 50,
    "current_status": "online",
    "department_id": "aa0e8400-e29b-41d4-a716-446655440005"
  }
]
```

---

### 7. Get Department Drivers
**Endpoint:** `GET /api/v1/departments/{id}/drivers`

**Description:** Get all drivers belonging to a department

**Path Parameters:**
- `id` (UUID, required): Department ID

**Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "license_number": "DRV123456",
    "current_status": "online",
    "user": {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "name": "John Driver",
      "email": "driver@example.com"
    }
  }
]
```

---

### 8. Get Department Statistics
**Endpoint:** `GET /api/v1/departments/{id}/stats`

**Description:** Get statistics for a specific department

**Path Parameters:**
- `id` (UUID, required): Department ID

**Response (200 OK):**
```json
{
  "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
  "total_buses": 50,
  "total_drivers": 45,
  "total_routes": 20,
  "active_buses": 40,
  "online_drivers": 35,
  "total_trips_today": 80,
  "total_passengers_today": 2000,
  "average_trip_duration": 45
}
```

---

## Issues

### 1. Get All Issues
**Endpoint:** `GET /api/v1/issues`

**Description:** Retrieve list of all issues

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status (pending, in_progress, resolved)
- `priority` (string, optional): Filter by priority (low, medium, high)
- `type` (string, optional): Filter by type

**Response (200 OK):**
```json
[
  {
    "id": "cc0e8400-e29b-41d4-a716-446655440007",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "maintenance",
    "description": "Bus requires maintenance",
    "status": "pending",
    "priority": "medium",
    "assigned_to": "660e8400-e29b-41d4-a716-446655440002",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "resolved_at": null
  }
]
```

---

### 2. Get Issue by ID
**Endpoint:** `GET /api/v1/issues/{id}`

**Description:** Retrieve specific issue details

**Path Parameters:**
- `id` (UUID, required): Issue ID

**Response (200 OK):**
```json
{
  "id": "cc0e8400-e29b-41d4-a716-446655440007",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "maintenance",
  "description": "Bus requires maintenance",
  "status": "pending",
  "priority": "medium",
  "assigned_to": "660e8400-e29b-41d4-a716-446655440002",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "resolved_at": null,
  "user": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "John Doe",
    "email": "user@example.com"
  },
  "assigned_user": {
    "id": "660e8400-e29b-41d4-a716-446655440002",
    "name": "Admin User",
    "email": "admin@example.com"
  }
}
```

---

### 3. Create Issue
**Endpoint:** `POST /api/v1/issues`

**Description:** Create a new issue

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "type": "maintenance",
  "description": "Bus requires maintenance",
  "priority": "medium"
}
```

**Response (201 Created):**
```json
{
  "id": "cc0e8400-e29b-41d4-a716-446655440007",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "maintenance",
  "description": "Bus requires maintenance",
  "status": "pending",
  "priority": "medium",
  "assigned_to": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update Issue
**Endpoint:** `PUT /api/v1/issues/{id}`

**Description:** Update issue information

**Path Parameters:**
- `id` (UUID, required): Issue ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "description": "Updated issue description",
  "priority": "high"
}
```

**Response (200 OK):**
```json
{
  "id": "cc0e8400-e29b-41d4-a716-446655440007",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "maintenance",
  "description": "Updated issue description",
  "status": "pending",
  "priority": "high",
  "assigned_to": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

---

### 5. Delete Issue
**Endpoint:** `DELETE /api/v1/issues/{id}`

**Description:** Delete an issue

**Path Parameters:**
- `id` (UUID, required): Issue ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "Issue deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Issue not found"
}
```

---

### 6. Get Issues by User
**Endpoint:** `GET /api/v1/issues/user/{userId}`

**Description:** Get all issues created by a specific user

**Path Parameters:**
- `userId` (UUID, required): User ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "cc0e8400-e29b-41d4-a716-446655440007",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "maintenance",
    "description": "Bus requires maintenance",
    "status": "pending",
    "priority": "medium",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 7. Get Pending Issues
**Endpoint:** `GET /api/v1/issues/pending`

**Description:** Get all pending issues

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "cc0e8400-e29b-41d4-a716-446655440007",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "maintenance",
    "description": "Bus requires maintenance",
    "status": "pending",
    "priority": "medium",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 8. Get Resolved Issues
**Endpoint:** `GET /api/v1/issues/resolved`

**Description:** Get all resolved issues

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "cc0e8400-e29b-41d4-a716-446655440007",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "maintenance",
    "description": "Bus requires maintenance",
    "status": "resolved",
    "priority": "medium",
    "resolved_at": "2024-01-01T12:00:00Z"
  }
]
```

---

### 9. Update Issue Status
**Endpoint:** `PUT /api/v1/issues/{id}/status`

**Description:** Update issue status

**Path Parameters:**
- `id` (UUID, required): Issue ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "status": "in_progress"
}
```

**Response (200 OK):**
```json
{
  "id": "cc0e8400-e29b-41d4-a716-446655440007",
  "status": "in_progress",
  "message": "Issue status updated successfully"
}
```

---

### 10. Assign Issue to User
**Endpoint:** `PUT /api/v1/issues/{id}/assign`

**Description:** Assign an issue to a user

**Path Parameters:**
- `id` (UUID, required): Issue ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "assigned_to": "660e8400-e29b-41d4-a716-446655440002"
}
```

**Response (200 OK):**
```json
{
  "id": "cc0e8400-e29b-41d4-a716-446655440007",
  "assigned_to": "660e8400-e29b-41d4-a716-446655440002",
  "message": "Issue assigned successfully"
}
```

---

## Requests

### 1. Get All Requests
**Endpoint:** `GET /api/v1/requests`

**Description:** Retrieve list of all requests

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)
- `status` (string, optional): Filter by status (pending, approved, rejected)
- `priority` (string, optional): Filter by priority (low, medium, high)
- `type` (string, optional): Filter by type

**Response (200 OK):**
```json
[
  {
    "id": "dd0e8400-e29b-41d4-a716-446655440008",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "leave",
    "description": "Request for leave",
    "status": "pending",
    "priority": "medium",
    "assigned_to": "660e8400-e29b-41d4-a716-446655440002",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "processed_at": null
  }
]
```

---

### 2. Get Request by ID
**Endpoint:** `GET /api/v1/requests/{id}`

**Description:** Retrieve specific request details

**Path Parameters:**
- `id` (UUID, required): Request ID

**Response (200 OK):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "leave",
  "description": "Request for leave",
  "status": "pending",
  "priority": "medium",
  "assigned_to": "660e8400-e29b-41d4-a716-446655440002",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "processed_at": null,
  "user": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "John Doe",
    "email": "user@example.com"
  },
  "assigned_user": {
    "id": "660e8400-e29b-41d4-a716-446655440002",
    "name": "Admin User",
    "email": "admin@example.com"
  }
}
```

---

### 3. Create Request
**Endpoint:** `POST /api/v1/requests`

**Description:** Create a new request

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "type": "leave",
  "description": "Request for leave",
  "priority": "medium"
}
```

**Response (201 Created):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "leave",
  "description": "Request for leave",
  "status": "pending",
  "priority": "medium",
  "assigned_to": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. Update Request
**Endpoint:** `PUT /api/v1/requests/{id}`

**Description:** Update request information

**Path Parameters:**
- `id` (UUID, required): Request ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "description": "Updated request description",
  "priority": "high"
}
```

**Response (200 OK):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "leave",
  "description": "Updated request description",
  "status": "pending",
  "priority": "high",
  "assigned_to": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

---

### 5. Delete Request
**Endpoint:** `DELETE /api/v1/requests/{id}`

**Description:** Delete a request

**Path Parameters:**
- `id` (UUID, required): Request ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "message": "Request deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Request not found"
}
```

---

### 6. Get Requests by User
**Endpoint:** `GET /api/v1/requests/user/{userId}`

**Description:** Get all requests created by a specific user

**Path Parameters:**
- `userId` (UUID, required): User ID

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "dd0e8400-e29b-41d4-a716-446655440008",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "leave",
    "description": "Request for leave",
    "status": "pending",
    "priority": "medium",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 7. Get Pending Requests
**Endpoint:** `GET /api/v1/requests/pending`

**Description:** Get all pending requests

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "dd0e8400-e29b-41d4-a716-446655440008",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "leave",
    "description": "Request for leave",
    "status": "pending",
    "priority": "medium",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### 8. Get Approved Requests
**Endpoint:** `GET /api/v1/requests/approved`

**Description:** Get all approved requests

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "dd0e8400-e29b-41d4-a716-446655440008",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "leave",
    "description": "Request for leave",
    "status": "approved",
    "priority": "medium",
    "processed_at": "2024-01-01T12:00:00Z"
  }
]
```

---

### 9. Get Rejected Requests
**Endpoint:** `GET /api/v1/requests/rejected`

**Description:** Get all rejected requests

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100)

**Response (200 OK):**
```json
[
  {
    "id": "dd0e8400-e29b-41d4-a716-446655440008",
    "user_id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "leave",
    "description": "Request for leave",
    "status": "rejected",
    "priority": "medium",
    "processed_at": "2024-01-01T12:00:00Z"
  }
]
```

---

### 10. Update Request Status
**Endpoint:** `PUT /api/v1/requests/{id}/status`

**Description:** Update request status

**Path Parameters:**
- `id` (UUID, required): Request ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Request Body:**
```json
{
  "status": "approved"
}
```

**Response (200 OK):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "status": "approved",
  "message": "Request status updated successfully"
}
```

---

### 11. Approve Request
**Endpoint:** `PUT /api/v1/requests/{id}/approve`

**Description:** Approve a request

**Path Parameters:**
- `id` (UUID, required): Request ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "status": "approved",
  "processed_at": "2024-01-01T12:00:00Z",
  "message": "Request approved successfully"
}
```

---

### 12. Reject Request
**Endpoint:** `PUT /api/v1/requests/{id}/reject`

**Description:** Reject a request

**Path Parameters:**
- `id` (UUID, required): Request ID

**Headers:**
- `Authorization`: Bearer {access_token}

**Response (200 OK):**
```json
{
  "id": "dd0e8400-e29b-41d4-a716-446655440008",
  "status": "rejected",
  "processed_at": "2024-01-01T12:00:00Z",
  "message": "Request rejected successfully"
}
```

---

## Analytics

### 1. Get User Analytics
**Endpoint:** `GET /api/v1/analytics/users`

**Description:** Get comprehensive user analytics

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "total_users": 1500,
  "active_users": 1200,
  "new_users": 150,
  "user_growth_rate": 10.5,
  "user_retention_rate": 85.2,
  "users_by_type": {
    "Normal": 1000,
    "Driver": 300,
    "Departmental Admin": 150,
    "Super Admin": 50
  },
  "daily_active_users": [
    {
      "date": "2024-01-01",
      "count": 45
    },
    {
      "date": "2024-01-02",
      "count": 52
    }
  ]
}
```

---

### 2. Get Driver Analytics
**Endpoint:** `GET /api/v1/analytics/drivers`

**Description:** Get comprehensive driver analytics

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "total_drivers": 300,
  "active_drivers": 250,
  "online_drivers": 180,
  "average_working_hours": 42.5,
  "total_trips": 5000,
  "average_trips_per_driver": 16.67,
  "drivers_by_status": {
    "online": 180,
    "offline": 120
  },
  "top_performers": [
    {
      "driver_id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "John Driver",
      "total_trips": 25,
      "total_hours": 48.5
    }
  ]
}
```

---

### 3. Get Bus Analytics
**Endpoint:** `GET /api/v1/analytics/buses`

**Description:** Get comprehensive bus analytics

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "total_buses": 500,
  "active_buses": 450,
  "online_buses": 380,
  "offline_buses": 120,
  "total_trips": 10000,
  "average_trips_per_bus": 20,
  "bus_utilization_rate": 90.0,
  "buses_by_status": {
    "online": 380,
    "offline": 120
  },
  "maintenance_schedule": [
    {
      "bus_id": "770e8400-e29b-41d4-a716-446655440002",
      "bus_number": "BUS-001",
      "last_maintenance": "2024-01-01",
      "next_maintenance": "2024-02-01"
    }
  ]
}
```

---

### 4. Get Trip Analytics
**Endpoint:** `GET /api/v1/analytics/trips`

**Description:** Get comprehensive trip analytics

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "total_trips": 10000,
  "completed_trips": 9500,
  "cancelled_trips": 300,
  "running_trips": 200,
  "scheduled_trips": 500,
  "total_distance": 250000,
  "average_trip_distance": 25.0,
  "average_trip_duration": 45,
  "total_passengers": 500000,
  "average_passengers_per_trip": 50,
  "trips_by_status": {
    "completed": 9500,
    "cancelled": 300,
    "running": 200,
    "scheduled": 500
  },
  "daily_trips": [
    {
      "date": "2024-01-01",
      "count": 350
    },
    {
      "date": "2024-01-02",
      "count": 380
    }
  ]
}
```

---

### 5. Get Department Analytics
**Endpoint:** `GET /api/v1/analytics/departments`

**Description:** Get comprehensive department analytics

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `period` (string, optional): Time period (default: "month")
  - Options: "week", "month", "year"

**Response (200 OK):**
```json
{
  "period": "month",
  "total_departments": 20,
  "active_departments": 18,
  "total_buses": 500,
  "total_drivers": 300,
  "total_routes": 50,
  "total_trips": 10000,
  "total_passengers": 500000,
  "top_performing_departments": [
    {
      "department_id": "aa0e8400-e29b-41d4-a716-446655440005",
      "department_name": "Central Transport",
      "total_trips": 1500,
      "total_passengers": 75000,
      "efficiency_score": 95.5
    }
  ]
}
```

---

### 6. Get Historical Analytics
**Endpoint:** `GET /api/v1/analytics/historical`

**Description:** Get historical analytics data

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `start_date` (string, required): Start date (YYYY-MM-DD)
- `end_date` (string, required): End date (YYYY-MM-DD)
- `metrics` (string, optional): Comma-separated list of metrics

**Response (200 OK):**
```json
{
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "metrics": {
    "users": {
      "total": 1500,
      "new": 150,
      "growth_rate": 10.5
    },
    "trips": {
      "total": 10000,
      "completed": 9500,
      "cancelled": 300
    },
    "buses": {
      "total": 500,
      "active": 450,
      "utilization_rate": 90.0
    },
    "drivers": {
      "total": 300,
      "active": 250,
      "average_hours": 42.5
    }
  },
  "daily_data": [
    {
      "date": "2024-01-01",
      "trips": 350,
      "passengers": 17500,
      "active_buses": 380,
      "active_drivers": 180
    }
  ]
}
```

---

### 7. Get Daily Report
**Endpoint:** `GET /api/v1/reports/daily`

**Description:** Get daily operational report

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `date` (string, optional): Date in YYYY-MM-DD format (default: today)

**Response (200 OK):**
```json
{
  "date": "2024-01-01",
  "summary": {
    "total_trips": 350,
    "completed_trips": 330,
    "cancelled_trips": 15,
    "running_trips": 5,
    "total_passengers": 17500,
    "total_distance": 8750,
    "average_trip_duration": 45
  },
  "buses": {
    "total": 500,
    "active": 450,
    "online": 380,
    "offline": 120
  },
  "drivers": {
    "total": 300,
    "active": 250,
    "online": 180,
    "offline": 120
  },
  "issues": {
    "total": 25,
    "pending": 15,
    "in_progress": 8,
    "resolved": 2
  },
  "requests": {
    "total": 30,
    "pending": 20,
    "approved": 8,
    "rejected": 2
  }
}
```

---

### 8. Get Weekly Report
**Endpoint:** `GET /api/v1/reports/weekly`

**Description:** Get weekly operational report

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `start_date` (string, optional): Start date in YYYY-MM-DD format (default: start of current week)

**Response (200 OK):**
```json
{
  "week_start": "2024-01-01",
  "week_end": "2024-01-07",
  "summary": {
    "total_trips": 2450,
    "completed_trips": 2310,
    "cancelled_trips": 105,
    "running_trips": 35,
    "total_passengers": 122500,
    "total_distance": 61250,
    "average_trip_duration": 45
  },
  "daily_breakdown": [
    {
      "date": "2024-01-01",
      "trips": 350,
      "passengers": 17500,
      "distance": 8750
    },
    {
      "date": "2024-01-02",
      "trips": 380,
      "passengers": 19000,
      "distance": 9500
    }
  ],
  "buses": {
    "total": 500,
    "average_active": 440,
    "peak_active": 450
  },
  "drivers": {
    "total": 300,
    "average_active": 240,
    "peak_active": 250
  }
}
```

---

### 9. Get Monthly Report
**Endpoint:** `GET /api/v1/reports/monthly`

**Description:** Get monthly operational report

**Headers:**
- `Authorization`: Bearer {access_token}

**Query Parameters:**
- `month` (string, optional): Month in YYYY-MM format (default: current month)

**Response (200 OK):**
```json
{
  "month": "2024-01",
  "summary": {
    "total_trips": 10000,
    "completed_trips": 9500,
    "cancelled_trips": 300,
    "running_trips": 200,
    "total_passengers": 500000,
    "total_distance": 250000,
    "average_trip_duration": 45
  },
  "weekly_breakdown": [
    {
      "week_start": "2024-01-01",
      "week_end": "2024-01-07",
      "trips": 2450,
      "passengers": 122500,
      "distance": 61250
    },
    {
      "week_start": "2024-01-08",
      "week_end": "2024-01-14",
      "trips": 2500,
      "passengers": 125000,
      "distance": 62500
    }
  ],
  "buses": {
    "total": 500,
    "average_active": 440,
    "utilization_rate": 88.0
  },
  "drivers": {
    "total": 300,
    "average_active": 240,
    "average_working_hours": 42.5
  },
  "trends": {
    "trip_growth": 5.2,
    "passenger_growth": 4.8,
    "efficiency_improvement": 2.1
  }
}
```

---

## Common Error Responses

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

- **Default Rate Limit**: 100 requests per minute per IP
- **Authenticated Users**: 200 requests per minute per user
- **Rate Limit Headers**:
  - `X-RateLimit-Limit`: Request limit per window
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Unix timestamp when limit resets

---

## Pagination

Most list endpoints support pagination via query parameters:
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 100, max: 1000)

**Response Headers:**
- `X-Total-Count`: Total number of records
- `X-Page-Size`: Number of records per page
- `X-Current-Page`: Current page number

---

## Authentication

All protected endpoints require a valid JWT access token in the Authorization header:

```
Authorization: Bearer {access_token}
```

Access tokens expire after 60 minutes. Use the refresh token endpoint to obtain a new access token.

---

## Driver Location

### 1. Update Driver Location
**Endpoint:** `POST /api/v1/driver/location`

**Description:** Store driver's current location with all tracking data

**Request Headers:**
```
Content-Type: application/json
Authorization: Bearer {access_token}
```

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

**Response (201 Created):**
```json
{
  "location_id": "loc_1234567890",
  "user_id": "user_123",
  "driver_id": "driver_123",
  "tracking_session_id": "session_123",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "altitude": 10.5,
  "speed": 25.5,
  "heading": 180.0,
  "accuracy": 10.0,
  "timestamp": "2024-01-15T10:30:00.000Z",
  "created_at": "2024-01-15T10:30:01.000Z"
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "User ID in request does not match authenticated user"
}
```

**Security Notes:**
- Backend validates userId from token and ensures it matches the request body
- All database queries filter by userId to ensure data segregation

---

### 2. Get Driver Location History
**Endpoint:** `GET /api/v1/driver/location/history`

**Description:** Retrieve driver's location history for a specific time period

**Request Headers:**
```
Authorization: Bearer {access_token}
```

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

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "userId": "user_123",
    "locations": [
      {
        "locationId": "loc_1234567890",
        "userId": "user_123",
        "driverId": "driver_123",
        "trackingSessionId": "session_123",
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

---

### 3. Get Driver Current Location
**Endpoint:** `GET /api/v1/driver/location/current`

**Description:** Get the most recent location of a driver

**Request Headers:**
```
Authorization: Bearer {access_token}
```

**Query Parameters:**
- userId (required): User identifier

**Example Request:**
```
GET /api/v1/driver/location/current?userId=user_123
```

**Response (200 OK):**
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

**Error Response (404 Not Found):**
```json
{
  "detail": "No location data found for this user"
}
```

---

### 4. Start Tracking
**Endpoint:** `POST /api/v1/driver/start-tracking`

**Description:** Mark driver as active and start tracking

**Request Headers:**
```
Content-Type: application/json
Authorization: Bearer {access_token}
```

**Request Body:**
```json
{
  "userId": "user_123",
  "vehicleId": "vehicle_123",
  "routeId": "route_456",
  "notes": "Starting morning route"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "userId": "user_123"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "User not found"
}
```

---

### 5. Stop Tracking
**Endpoint:** `POST /api/v1/driver/stop-tracking`

**Description:** Stop tracking for a driver

**Request Headers:**
```
Content-Type: application/json
Authorization: Bearer {access_token}
```

**Request Body:**
```json
{
  "userId": "user_123",
  "end_reason": "Shift completed"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "data": {
    "userId": "user_123"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "No active tracking session found"
}
```

---

### 6. Batch Location Update
**Endpoint:** `POST /api/v1/driver/location/batch`

**Description:** Accept multiple location updates in a single request (for queue syncing)

**Request Headers:**
```
Content-Type: application/json
Authorization: Bearer {access_token}
```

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
    },
    {
      "userId": "user_123",
      "latitude": 40.7130,
      "longitude": -74.0062,
      "altitude": 10.6,
      "speed": 26.0,
      "heading": 182.0,
      "accuracy": 10.0,
      "timestamp": "2024-01-15T10:31:00.000Z"
    }
  ]
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Batch location update processed successfully",
  "data": {
    "userId": "user_123",
    "processed": 2,
    "failed": 0
  }
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "User ID in request does not match authenticated user"
}
```

**Security Notes:**
- All locations in the batch must have the same userId as the authenticated user
- Each location is validated individually
- Failed locations are logged but do not prevent other locations from being processed

---

## Notes

- All timestamps are in ISO 8601 format (UTC)
- All IDs are UUID strings
- All monetary values are in USD
- All distances are in kilometers
- All durations are in minutes
- All coordinates are in decimal degrees (WGS84)
