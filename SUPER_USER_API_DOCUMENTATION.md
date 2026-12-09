# Super User Module API Documentation

## Table of Contents
1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Dashboard Endpoints](#dashboard-endpoints)
4. [Department Management](#department-management)
5. [Driver Management](#driver-management)
6. [User Management](#user-management)
7. [Issue Management](#issue-management)
8. [Reporting Endpoints](#reporting-endpoints)
9. [Analytics Endpoints](#analytics-endpoints)
10. [WebSocket Endpoints](#websocket-endpoints)
11. [Error Handling](#error-handling)
12. [Rate Limiting](#rate-limiting)

---

## Overview

The Super User Module provides comprehensive administrative capabilities for managing the TravelTrack platform. It includes features for:

- Platform-wide dashboard and analytics
- Department registration and management
- Driver approval and monitoring
- User account management
- Issue tracking and resolution
- Real-time metrics via WebSocket
- Comprehensive reporting

**Base URL:** `http://your-api-domain.com/api/super-user`

**Authentication:** All endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

---

## Authentication

### Required Headers
All requests to Super User endpoints must include:

```json
{
  "Authorization": "Bearer <JWT_TOKEN>",
  "Content-Type": "application/json"
}
```

### Token Validation
- Tokens are validated against the authentication service
- Super User privileges are checked for each request
- Expired or invalid tokens will return a 401 Unauthorized response

---

## Dashboard Endpoints

### 1. Get Dashboard Overview

**Endpoint:** `GET /dashboard/overview`

**Description:** Retrieves platform-wide overview statistics including departments, drivers, users, and issues.

**Request Parameters:**
None

**Response:**
```json
{
  "total_departments": 10,
  "active_departments": 8,
  "total_drivers": 150,
  "active_drivers": 45,
  "private_drivers": 12,
  "total_users": 2000,
  "active_users": 850,
  "daily_visitors": 120,
  "total_issues": 45,
  "pending_issues": 15,
  "resolved_issues": 30,
  "live_buses": 35,
  "trips_in_progress": 28
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or missing authentication token
- `403 Forbidden`: Insufficient permissions
- `500 Internal Server Error`: Server error

---

### 2. Get Department Statistics

**Endpoint:** `GET /dashboard/departments`

**Description:** Retrieves statistics for all departments with pagination support.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "department_id": "uuid",
    "department_name": "Transport Department",
    "bus_count": 15,
    "driver_count": 30,
    "route_count": 20,
    "trip_count": 500,
    "active_users": 150,
    "total_issues": 5,
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Get Driver Statistics

**Endpoint:** `GET /dashboard/drivers`

**Description:** Retrieves statistics for all drivers with pagination support.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "driver_id": "uuid",
    "driver_name": "John Doe",
    "user_type": "Driver",
    "department_id": "uuid",
    "department_name": "Transport Department",
    "current_status": "online",
    "total_trips": 250,
    "total_hours": 1200.50,
    "is_online": true,
    "last_active": "2024-01-15T10:30:00Z"
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 4. Get User Statistics

**Endpoint:** `GET /dashboard/users`

**Description:** Retrieves statistics for all users with pagination support.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "user_id": "uuid",
    "user_name": "Jane Smith",
    "user_type": "Passenger",
    "email": "jane@example.com",
    "account_status": "active",
    "last_login": "2024-01-15T09:00:00Z",
    "created_at": "2023-06-01T00:00:00Z"
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 5. Get Issue Statistics

**Endpoint:** `GET /dashboard/issues`

**Description:** Retrieves statistics for all issues with pagination support.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "issue_id": "uuid",
    "title": "Bus Route Issue",
    "category": "Route",
    "status": "open",
    "priority": "high",
    "department_id": "uuid",
    "department_name": "Transport Department",
    "created_at": "2024-01-15T08:00:00Z",
    "resolved_at": null
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## Department Management

### 1. Register New Department

**Endpoint:** `POST /departments/register`

**Description:** Registers a new department with an admin user account.

**Request Body:**
```json
{
  "department_name": "New Transport Department",
  "admin_name": "Admin User",
  "admin_email": "admin@newdept.com",
  "admin_phone": "+1234567890",
  "admin_password": "SecurePass123",
  "department_address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "country": "USA",
  "postal_code": "10001",
  "contact_person": "John Contact",
  "contact_email": "contact@newdept.com",
  "contact_phone": "+1234567890",
  "notes": "Initial registration"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Department registered successfully",
  "department_id": "uuid",
  "admin_user_id": "uuid",
  "status": "active"
}
```

**Error Responses:**
- `400 Bad Request`: 
  - Department name already exists
  - Email already registered
  - Invalid request data
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. List All Departments

**Endpoint:** `GET /departments`

**Description:** Lists all departments with optional filtering and pagination.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)
- `status` (string, optional): Filter by status (active/inactive/suspended)

**Response:**
```json
[
  {
    "department_id": "uuid",
    "department_name": "Transport Department",
    "admin_id": "uuid",
    "admin_name": "Admin User",
    "admin_email": "admin@dept.com",
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-15T00:00:00Z",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "country": "USA",
    "postal_code": "10001",
    "contact_person": "John Contact",
    "contact_email": "contact@dept.com",
    "contact_phone": "+1234567890",
    "bus_count": 15,
    "driver_count": 30,
    "route_count": 20,
    "trip_count": 500,
    "user_count": 150,
    "issue_count": 5
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Get Department Details

**Endpoint:** `GET /departments/{department_id}`

**Description:** Retrieves detailed information about a specific department.

**Path Parameters:**
- `department_id` (UUID, required): The ID of the department

**Response:**
```json
{
  "department_id": "uuid",
  "department_name": "Transport Department",
  "admin_id": "uuid",
  "admin_name": "Admin User",
  "admin_email": "admin@dept.com",
  "status": "active",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-15T00:00:00Z",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "country": "USA",
  "postal_code": "10001",
  "contact_person": "John Contact",
  "contact_email": "contact@dept.com",
  "contact_phone": "+1234567890",
  "bus_count": 15,
  "driver_count": 30,
  "route_count": 20,
  "trip_count": 500,
  "user_count": 150,
  "issue_count": 5
}
```

**Error Responses:**
- `404 Not Found`: Department not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 4. Update Department Status

**Endpoint:** `PUT /departments/{department_id}/status`

**Description:** Updates the status of a department.

**Path Parameters:**
- `department_id` (UUID, required): The ID of the department

**Request Body:**
```json
{
  "status": "active",
  "reason": "Department activated after review"
}
```

**Valid Status Values:**
- `active`: Department is fully operational
- `inactive`: Department is temporarily disabled
- `suspended`: Department is suspended due to violations

**Response:**
```json
{
  "success": true,
  "message": "Department status updated to active",
  "department_id": "uuid",
  "status": "active"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid status value
- `404 Not Found`: Department not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## Driver Management

### 1. Get Pending Drivers

**Endpoint:** `GET /drivers/pending`

**Description:** Retrieves a list of drivers awaiting approval (private drivers not in any department).

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "driver_id": "uuid",
    "user_id": "uuid",
    "name": "John Driver",
    "email": "driver@example.com",
    "phone": "+1234567890",
    "license_number": "LIC123456",
    "license_expiry": "2025-12-31T00:00:00Z",
    "created_at": "2024-01-10T00:00:00Z",
    "department_id": null
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. Approve/Reject Driver

**Endpoint:** `POST /drivers/approve`

**Description:** Approves or rejects a pending driver registration.

**Request Body:**
```json
{
  "driver_id": "uuid",
  "approve": true,
  "notes": "Driver approved after verification"
}
```

**Response (Approval):**
```json
{
  "success": true,
  "message": "Driver approved successfully",
  "driver_id": "uuid",
  "status": "approved"
}
```

**Response (Rejection):**
```json
{
  "success": true,
  "message": "Driver rejected successfully",
  "driver_id": "uuid",
  "status": "rejected"
}
```

**Error Responses:**
- `400 Bad Request`: 
  - Driver already associated with a department
  - Invalid request data
- `404 Not Found`: Driver not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## User Management

### 1. List All Users

**Endpoint:** `GET /users`

**Description:** Lists all users with optional filtering and pagination.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)
- `user_type` (string, optional): Filter by user type (e.g., "Driver", "Passenger", "Admin")
- `account_status` (string, optional): Filter by account status (active/inactive/suspended)

**Response:**
```json
[
  {
    "user_id": "uuid",
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "user_type": "Passenger",
    "account_status": "active",
    "profile_picture_url": "https://example.com/profile.jpg",
    "created_at": "2023-06-01T00:00:00Z",
    "updated_at": "2024-01-15T00:00:00Z",
    "last_login": "2024-01-15T09:00:00Z",
    "department_id": null,
    "department_name": null
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. Get User Details

**Endpoint:** `GET /users/{user_id}`

**Description:** Retrieves detailed information about a specific user.

**Path Parameters:**
- `user_id` (UUID, required): The ID of the user

**Response:**
```json
{
  "user_id": "uuid",
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "user_type": "Passenger",
  "account_status": "active",
  "profile_picture_url": "https://example.com/profile.jpg",
  "created_at": "2023-06-01T00:00:00Z",
  "updated_at": "2024-01-15T00:00:00Z",
  "last_login": "2024-01-15T09:00:00Z",
  "department_id": null,
  "department_name": null
}
```

**Error Responses:**
- `404 Not Found`: User not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Update User Status

**Endpoint:** `PUT /users/{user_id}/status`

**Description:** Updates the status of a user account.

**Path Parameters:**
- `user_id` (UUID, required): The ID of the user

**Request Body:**
```json
{
  "status": "active",
  "reason": "Account reactivated"
}
```

**Valid Status Values:**
- `active`: Account is active and can be used
- `inactive`: Account is temporarily disabled
- `suspended`: Account is suspended due to violations

**Response:**
```json
{
  "success": true,
  "message": "User status updated to active",
  "user_id": "uuid",
  "status": "active"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid status value
- `404 Not Found`: User not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## Issue Management

### 1. List All Issues

**Endpoint:** `GET /issues`

**Description:** Lists all issues with optional filtering and pagination.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Number of records to return (default: 100, max: 1000)
- `status` (string, optional): Filter by status (open/in_progress/resolved/closed)
- `priority` (string, optional): Filter by priority (low/medium/high/critical)
- `category` (string, optional): Filter by category

**Response:**
```json
[
  {
    "issue_id": "uuid",
    "title": "Bus Route Issue",
    "description": "Detailed description of the issue",
    "category": "Route",
    "priority": "high",
    "status": "open",
    "user_id": "uuid",
    "user_name": "John Doe",
    "user_email": "john@example.com",
    "department_id": "uuid",
    "department_name": "Transport Department",
    "assigned_to": "uuid",
    "assigned_to_name": "Jane Smith",
    "created_at": "2024-01-15T08:00:00Z",
    "updated_at": "2024-01-15T09:00:00Z",
    "resolved_at": null
  }
]
```

**Error Responses:**
- `400 Bad Request`: Invalid query parameters
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. Get Issue Details

**Endpoint:** `GET /issues/{issue_id}`

**Description:** Retrieves detailed information about a specific issue.

**Path Parameters:**
- `issue_id` (UUID, required): The ID of the issue

**Response:**
```json
{
  "issue_id": "uuid",
  "title": "Bus Route Issue",
  "description": "Detailed description of the issue",
  "category": "Route",
  "priority": "high",
  "status": "open",
  "user_id": "uuid",
  "user_name": "John Doe",
  "user_email": "john@example.com",
  "department_id": "uuid",
  "department_name": "Transport Department",
  "assigned_to": "uuid",
  "assigned_to_name": "Jane Smith",
  "created_at": "2024-01-15T08:00:00Z",
  "updated_at": "2024-01-15T09:00:00Z",
  "resolved_at": null
}
```

**Error Responses:**
- `404 Not Found`: Issue not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Update Issue Status

**Endpoint:** `PUT /issues/{issue_id}/status`

**Description:** Updates the status of an issue and optionally assigns it to a user.

**Path Parameters:**
- `issue_id` (UUID, required): The ID of the issue

**Request Body:**
```json
{
  "status": "in_progress",
  "assigned_to": "uuid",
  "resolution_notes": "Working on the issue"
}
```

**Valid Status Values:**
- `open`: Issue is newly created
- `in_progress`: Issue is being worked on
- `resolved`: Issue has been resolved
- `closed`: Issue is closed after resolution

**Response:**
```json
{
  "success": true,
  "message": "Issue status updated to in_progress",
  "issue_id": "uuid",
  "status": "in_progress"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid status value
- `404 Not Found`: Issue not found
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## Reporting Endpoints

### 1. Get Daily Report

**Endpoint:** `GET /reports/daily`

**Description:** Generates a daily platform report for a specific date.

**Query Parameters:**
- `report_date` (date, optional): Date for the report (format: YYYY-MM-DD, default: today)

**Response:**
```json
{
  "date": "2024-01-15T00:00:00Z",
  "total_departments": 10,
  "active_departments": 8,
  "total_drivers": 150,
  "active_drivers": 45,
  "total_users": 2000,
  "active_users": 850,
  "daily_visitors": 120,
  "total_issues": 45,
  "pending_issues": 15,
  "resolved_issues": 30,
  "live_buses": 35,
  "trips_in_progress": 28,
  "total_trips": 150,
  "completed_trips": 122
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. Get Weekly Report

**Endpoint:** `GET /reports/weekly`

**Description:** Generates a weekly platform report.

**Query Parameters:**
- `week_start` (date, optional): Start of the week (format: YYYY-MM-DD, default: current week start)

**Response:**
```json
{
  "week_start": "2024-01-08T00:00:00Z",
  "week_end": "2024-01-14T23:59:59Z",
  "total_departments": 10,
  "active_departments": 8,
  "total_drivers": 150,
  "active_drivers": 45,
  "total_users": 2000,
  "active_users": 850,
  "total_issues": 45,
  "pending_issues": 15,
  "resolved_issues": 30,
  "total_trips": 1000,
  "completed_trips": 850
}
```

**Error Responses:**
- `400 Bad Request`: Invalid date format
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Get Monthly Report

**Endpoint:** `GET /reports/monthly`

**Description:** Generates a monthly platform report.

**Query Parameters:**
- `year` (integer, optional): Year for the report (default: current year)
- `month` (integer, optional): Month for the report (default: current month, 1-12)

**Response:**
```json
{
  "month": 1,
  "year": 2024,
  "month_start": "2024-01-01T00:00:00Z",
  "month_end": "2024-01-31T23:59:59Z",
  "total_departments": 10,
  "active_departments": 8,
  "total_drivers": 150,
  "active_drivers": 45,
  "total_users": 2000,
  "active_users": 850,
  "total_issues": 45,
  "pending_issues": 15,
  "resolved_issues": 30,
  "total_trips": 4000,
  "completed_trips": 3500
}
```

**Error Responses:**
- `400 Bad Request`: Invalid year or month
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 4. Get Custom Report

**Endpoint:** `POST /reports/custom`

**Description:** Generates a custom date range report with optional data filters.

**Request Body:**
```json
{
  "start_date": "2024-01-01T00:00:00Z",
  "end_date": "2024-01-31T23:59:59Z",
  "include_departments": true,
  "include_drivers": true,
  "include_users": true,
  "include_issues": true,
  "include_trips": true
}
```

**Response:**
```json
{
  "start_date": "2024-01-01T00:00:00Z",
  "end_date": "2024-01-31T23:59:59Z",
  "total_departments": 10,
  "active_departments": 8,
  "total_drivers": 150,
  "active_drivers": 45,
  "total_users": 2000,
  "active_users": 850,
  "total_issues": 45,
  "pending_issues": 15,
  "resolved_issues": 30,
  "total_trips": 4000,
  "completed_trips": 3500
}
```

**Error Responses:**
- `400 Bad Request`: 
  - Invalid date range
  - End date before start date
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## Analytics Endpoints

### 1. Get Platform Trends

**Endpoint:** `GET /analytics/trends`

**Description:** Retrieves platform usage trends for a specific metric over time.

**Query Parameters:**
- `metric` (string, required): Metric to track (users/drivers/trips/issues)
- `period` (string, optional): Time period (daily/weekly/monthly, default: daily)
- `days` (integer, optional): Number of days to analyze (default: 30, max: 365)

**Response:**
```json
{
  "metric": "users",
  "period": "daily",
  "data": [
    {
      "date": "2024-01-01T00:00:00Z",
      "value": 50,
      "metric": "users"
    },
    {
      "date": "2024-01-02T00:00:00Z",
      "value": 45,
      "metric": "users"
    }
  ]
}
```

**Error Responses:**
- `400 Bad Request`: 
  - Invalid metric
  - Invalid period
  - Days value out of range
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 2. Get Usage Analytics

**Endpoint:** `GET /analytics/usage`

**Description:** Retrieves platform usage analytics including session data and peak usage times.

**Query Parameters:**
- `period` (string, optional): Time period (daily/weekly/monthly, default: daily)

**Response:**
```json
{
  "period": "daily",
  "total_sessions": 1200,
  "unique_users": 850,
  "average_session_duration": 15.5,
  "peak_usage_time": "9:00 - 10:00",
  "usage_by_hour": [
    {
      "hour": 0,
      "count": 10
    },
    {
      "hour": 1,
      "count": 5
    }
  ],
  "usage_by_day": [
    {
      "date": "2024-01-15",
      "count": 150
    },
    {
      "date": "2024-01-14",
      "count": 140
    }
  ]
}
```

**Error Responses:**
- `400 Bad Request`: Invalid period
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

### 3. Get Performance Analytics

**Endpoint:** `GET /analytics/performance`

**Description:** Retrieves platform performance metrics including response times and uptime.

**Query Parameters:**
- `period` (string, optional): Time period (daily/weekly/monthly, default: daily)

**Response:**
```json
{
  "period": "daily",
  "average_response_time": 0.150,
  "peak_response_time": 0.500,
  "uptime_percentage": 99.9,
  "error_rate": 0.01,
  "total_requests": 10000,
  "successful_requests": 9990,
  "failed_requests": 10
}
```

**Error Responses:**
- `400 Bad Request`: Invalid period
- `401 Unauthorized`: Invalid authentication
- `500 Internal Server Error`: Server error

---

## WebSocket Endpoints

### 1. Live Metrics WebSocket

**Endpoint:** `WS /ws/live-metrics`

**Description:** Establishes a WebSocket connection for receiving real-time platform metrics updates.

**Connection URL:**
```
ws://your-api-domain.com/api/super-user/ws/live-metrics
```

**Authentication:** 
WebSocket connections must include the JWT token in the query parameter:
```
ws://your-api-domain.com/api/super-user/ws/live-metrics?token=<JWT_TOKEN>
```

**Message Format:**
The server sends JSON messages every 5 seconds with the following structure:

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "online_users": 120,
  "active_drivers": 45,
  "live_buses": 35,
  "trips_in_progress": 28,
  "total_active_sessions": 150
}
```

**Connection Lifecycle:**
1. **Connection**: Client initiates WebSocket connection
2. **Authentication**: Server validates JWT token
3. **Data Stream**: Server sends metrics updates every 5 seconds
4. **Disconnection**: Client or server can close the connection

**Error Handling:**
- Connection will be closed if authentication fails
- Server will attempt to reconnect automatically on temporary failures
- Client should implement reconnection logic for robust real-time updates

**Best Practices:**
- Implement exponential backoff for reconnection attempts
- Handle connection errors gracefully in the UI
- Display connection status to users
- Cache the last received metrics for display during disconnections

**Example Client Implementation (JavaScript):**
```javascript
const ws = new WebSocket('ws://your-api-domain.com/api/super-user/ws/live-metrics?token=YOUR_JWT_TOKEN');

ws.onopen = () => {
  console.log('WebSocket connected');
};

ws.onmessage = (event) => {
  const metrics = JSON.parse(event.data);
  console.log('Received metrics:', metrics);
  // Update your UI with the new metrics
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('WebSocket disconnected');
  // Implement reconnection logic
};
```

---

## Error Handling

### Standard Error Response Format

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success - Request completed successfully |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Invalid request parameters or data |
| 401 | Unauthorized - Invalid or missing authentication token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Requested resource not found |
| 422 | Unprocessable Entity - Validation error |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error - Server-side error |

### Error Response Examples

**400 Bad Request:**
```json
{
  "detail": "Department name already exists"
}
```

**401 Unauthorized:**
```json
{
  "detail": "Could not validate credentials"
}
```

**404 Not Found:**
```json
{
  "detail": "Department not found"
}
```

**422 Unprocessable Entity:**
```json
{
  "detail": [
    {
      "loc": ["body", "admin_email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```

**500 Internal Server Error:**
```json
{
  "detail": "An unexpected error occurred. Please try again later."
}
```

### Client-Side Error Handling

**JavaScript Example:**
```javascript
async function makeApiCall(endpoint, options = {}) {
  try {
    const response = await fetch(endpoint, {
      ...options,
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
        'Content-Type': 'application/json',
        ...options.headers
      }
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'API request failed');
    }

    return await response.json();
  } catch (error) {
    console.error('API Error:', error);
    // Handle error appropriately (show user notification, etc.)
    throw error;
  }
}
```

---

## Rate Limiting

### Rate Limit Policy

To ensure fair usage and system stability, the API implements rate limiting:

- **Standard Endpoints**: 100 requests per minute per user
- **WebSocket Connections**: 1 concurrent connection per user
- **Report Generation**: 10 requests per hour per user

### Rate Limit Headers

When rate limits are applied, the following headers are included in responses:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1609459200
```

### Handling Rate Limits

When the rate limit is exceeded, the API returns:

**Status Code:** 429 Too Many Requests

**Response:**
```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

**Recommended Client Handling:**
```javascript
async function makeApiCallWithRetry(endpoint, options = {}, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const response = await fetch(endpoint, options);

      if (response.status === 429) {
        const resetTime = parseInt(response.headers.get('X-RateLimit-Reset'));
        const waitTime = resetTime * 1000 - Date.now();

        if (waitTime > 0) {
          await new Promise(resolve => setTimeout(resolve, waitTime));
          continue;
        }
      }

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
    }
  }
}
```

---

## Additional Notes

### Pagination

For endpoints that support pagination, use the `skip` and `limit` query parameters:

- `skip`: Number of records to skip (for pagination)
- `limit`: Number of records to return per page (max: 1000)

**Example:**
```
GET /api/super-user/users?skip=0&limit=50
```

### Date/Time Format

All date and time fields use ISO 8601 format:
```
YYYY-MM-DDTHH:MM:SSZ
```

Example:
```
2024-01-15T10:30:00Z
```

### UUID Format

All ID fields use UUID v4 format:
```
123e4567-e89b-12d3-a456-426614174000
```

### Filtering

Most list endpoints support filtering via query parameters. Check individual endpoint documentation for available filters.

### Sorting

Currently, sorting is not directly supported via API parameters. Data is returned in default order (typically by creation date).

---

## Support and Contact

For questions or issues related to the Super User Module API:

- **Documentation**: This file
- **API Version**: v1.0
- **Last Updated**: 2024-01-15
- **Contact**: support@traveltrack.com

---

## Changelog

### Version 1.0 (2024-01-15)
- Initial release of Super User Module API documentation
- All core endpoints documented
- WebSocket connection details added
- Error handling and rate limiting documented
