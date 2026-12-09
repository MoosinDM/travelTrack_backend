
# Department Module API Documentation

## Table of Contents
1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Base URL](#base-url)
4. [Common Response Format](#common-response-format)
5. [API Endpoints](#api-endpoints)
   - [Department Dashboard](#1-department-dashboard)
   - [Driver List](#2-driver-list)
   - [Driver Details](#3-driver-details)
   - [Assign Bus to Driver](#4-assign-bus-to-driver)
   - [Unassign Bus from Driver](#5-unassign-bus-from-driver)
   - [Get Driver Bus Assignments](#6-get-driver-bus-assignments)
   - [Department Analytics](#7-department-analytics)
6. [Error Codes](#error-codes)
7. [Frontend Requirements](#frontend-requirements)

---

## Overview

The Department Module API provides endpoints for department admins to manage their drivers, buses, routes, and schedules. This includes viewing statistics, managing driver assignments, and tracking driver activities.

**Key Features:**
- Dashboard with comprehensive statistics
- Filtered driver lists
- Detailed driver information
- Bus assignment with date ranges
- Integration with existing route and schedule assignment APIs

---

## Authentication

All API endpoints require authentication using a Bearer token in the Authorization header.

```http
Authorization: Bearer {access_token}
```

To obtain an access token, use the authentication endpoint:
```
POST /api/v1/auth/login
```

---

## Base URL

```
http://localhost:8000/api/v1/departments-enhanced
```

---

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful"
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Error message description",
    "details": "Additional error details (optional)"
  }
}
```

---

## API Endpoints

### 1. Department Dashboard

Get comprehensive statistics for a department.

**Endpoint:**
```
GET /{department_id}/dashboard
```

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| query_date | string | No | Date in YYYY-MM-DD format (defaults to today) |

**Request Example:**
```http
GET /api/v1/departments-enhanced/{department_id}/dashboard?query_date=2024-01-15
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "department_id": "uuid",
  "query_date": "2024-01-15",
  "drivers": {
    "total": 50,
    "active_today": 35,
    "on_leave": 5,
    "without_bus": 10,
    "without_route": 15,
    "live_tracking": 25,
    "offline": 10
  },
  "buses": {
    "total": 30,
    "active": 25,
    "offline": 5
  },
  "routes": {
    "total": 20,
    "active": 18
  }
}
```

**Error Responses:**
- `404 Not Found`: Department not found
- `403 Forbidden`: User doesn't have permission to access this department

---

### 2. Driver List

Get a filtered list of drivers in a department.

**Endpoint:**
```
GET /{department_id}/drivers
```

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| status | string | No | Filter by status: `live`, `offline`, `on_leave`, `available` |
| has_bus | boolean | No | Filter by bus assignment: `true` or `false` |
| has_route | boolean | No | Filter by route assignment: `true` or `false` |
| query_date | string | No | Date in YYYY-MM-DD format for route filtering |
| page | integer | No | Page number (default: 1) |
| page_size | integer | No | Items per page (default: 20) |

**Request Example:**
```http
GET /api/v1/departments-enhanced/{department_id}/drivers?status=live&has_bus=true&page=1&page_size=10
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "department_id": "uuid",
  "drivers": [
    {
      "id": "uuid",
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+1234567890",
      "license_number": "ABC123456",
      "license_expiry": "2025-12-31",
      "current_status": "live",
      "has_bus": true,
      "has_route": true,
      "assigned_bus": {
        "id": "uuid",
        "bus_number": "BUS-001",
        "capacity": 50
      },
      "current_route": {
        "id": "uuid",
        "route_name": "Route A",
        "route_code": "R001"
      }
    }
  ],
  "pagination": {
    "current_page": 1,
    "total_pages": 5,
    "total_items": 50,
    "page_size": 10
  }
}
```

**Error Responses:**
- `404 Not Found`: Department not found
- `400 Bad Request`: Invalid query parameters

---

### 3. Driver Details

Get detailed information about a specific driver.

**Endpoint:**
```
GET /{department_id}/drivers/{driver_id}/details
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| department_id | string | Yes | Department UUID |
| driver_id | string | Yes | Driver UUID |

**Request Example:**
```http
GET /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/details
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "license_number": "ABC123456",
  "license_expiry": "2025-12-31",
  "current_status": "live",
  "assigned_bus": {
    "id": "uuid",
    "bus_number": "BUS-001",
    "capacity": 50,
    "current_status": "on_trip"
  },
  "bus_assignments": [
    {
      "id": "uuid",
      "driver_id": "uuid",
      "bus_id": "uuid",
      "bus_number": "BUS-001",
      "driver_name": "John Doe",
      "start_date": "2024-01-01",
      "end_date": "2024-01-31",
      "notes": "Monthly assignment",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "current_location": {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2024-01-15T10:30:00Z",
    "speed": 45.5,
    "heading": 90.0
  },
  "current_route": {
    "id": "uuid",
    "route_name": "Route A",
    "route_code": "R001",
    "start_latitude": 40.7128,
    "start_longitude": -74.0060,
    "end_latitude": 40.7589,
    "end_longitude": -73.9851
  },
  "current_schedule": {
    "id": "uuid",
    "date": "2024-01-15",
    "start_time": "08:00:00",
    "end_time": "12:00:00",
    "status": "in_progress"
  },
  "route_assignments": [
    {
      "id": "uuid",
      "route_id": "uuid",
      "route_name": "Route A",
      "date": "2024-01-15",
      "start_time": "08:00:00",
      "status": "in_progress",
      "bus_type": "Normal"
    }
  ],
  "total_trips": 150,
  "completed_trips": 145,
  "total_distance": 5000.5,
  "total_hours": 300.5
}
```

**Error Responses:**
- `404 Not Found`: Department or driver not found
- `403 Forbidden`: User doesn't have permission to access this driver

---

### 4. Assign Bus to Driver

Assign a bus to a driver for a specific period.

**Endpoint:**
```
POST /{department_id}/drivers/{driver_id}/assign-bus
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| department_id | string | Yes | Department UUID |
| driver_id | string | Yes | Driver UUID |

**Request Body:**
```json
{
  "bus_id": "uuid",
  "start_date": "2024-01-15",
  "end_date": "2024-01-31",
  "notes": "Monthly assignment"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| bus_id | string | Yes | Bus UUID to assign |
| start_date | string | Yes | Start date in YYYY-MM-DD format |
| end_date | string | No | End date in YYYY-MM-DD format (null for indefinite) |
| notes | string | No | Additional notes about the assignment |

**Request Example:**
```http
POST /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/assign-bus
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "bus_id": "uuid",
  "start_date": "2024-01-15",
  "end_date": "2024-01-31",
  "notes": "Monthly assignment"
}
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "driver_id": "uuid",
  "bus_id": "uuid",
  "bus_number": "BUS-001",
  "driver_name": "John Doe",
  "start_date": "2024-01-15",
  "end_date": "2024-01-31",
  "notes": "Monthly assignment",
  "status": "active",
  "created_at": "2024-01-15T00:00:00Z"
}
```

**Error Responses:**
- `404 Not Found`: Department, driver, or bus not found
- `400 Bad Request`: Driver already has an active bus assignment
- `403 Forbidden`: User doesn't have permission to assign buses

---

### 5. Unassign Bus from Driver

Remove bus assignment from a driver.

**Endpoint:**
```
DELETE /{department_id}/drivers/{driver_id}/unassign-bus
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| department_id | string | Yes | Department UUID |
| driver_id | string | Yes | Driver UUID |

**Request Example:**
```http
DELETE /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/unassign-bus
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "message": "Bus unassigned successfully"
}
```

**Error Responses:**
- `404 Not Found`: Department or driver not found
- `400 Bad Request`: No active bus assignment found for this driver
- `403 Forbidden`: User doesn't have permission to unassign buses

---

### 6. Get Driver Bus Assignments

Get all bus assignments for a driver.

**Endpoint:**
```
GET /{department_id}/drivers/{driver_id}/bus-assignments
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| department_id | string | Yes | Department UUID |
| driver_id | string | Yes | Driver UUID |

**Request Example:**
```http
GET /api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/bus-assignments
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "assignments": [
    {
      "id": "uuid",
      "driver_id": "uuid",
      "bus_id": "uuid",
      "bus_number": "BUS-001",
      "driver_name": "John Doe",
      "start_date": "2024-01-01",
      "end_date": "2024-01-31",
      "notes": "Monthly assignment",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z"
    },
    {
      "id": "uuid",
      "driver_id": "uuid",
      "bus_id": "uuid",
      "bus_number": "BUS-002",
      "driver_name": "John Doe",
      "start_date": "2023-12-01",
      "end_date": "2023-12-31",
      "notes": "December assignment",
      "status": "expired",
      "created_at": "2023-12-01T00:00:00Z"
    }
  ]
}
```

**Error Responses:**
- `404 Not Found`: Department or driver not found
- `403 Forbidden`: User doesn't have permission to view assignments

---

### 7. Department Analytics

Get analytics data for a department for a specific period.

**Endpoint:**
```
GET /{department_id}/analytics
```

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| period_start | string | Yes | Start date in YYYY-MM-DD format |
| period_end | string | Yes | End date in YYYY-MM-DD format |

**Request Example:**
```http
GET /api/v1/departments-enhanced/{department_id}/analytics?period_start=2024-01-01&period_end=2024-01-31
Authorization: Bearer {access_token}
```

**Response (200 OK):**
```json
{
  "department_id": "uuid",
  "period": {
    "start": "2024-01-01",
    "end": "2024-01-31"
  },
  "driver_stats": {
    "total_trips": 500,
    "total_distance": 10000.5,
    "total_hours": 600.5,
    "on_time_percentage": 95.5,
    "most_active_driver": {
      "id": "uuid",
      "name": "John Doe",
      "trips": 50
    }
  },
  "bus_utilization": {
    "average_utilization": 85.5,
    "most_used_bus": {
      "id": "uuid",
      "bus_number": "BUS-001",
      "trips": 60
    },
    "least_used_bus": {
      "id": "uuid",
      "bus_number": "BUS-010",
      "trips": 20
    }
  },
  "route_stats": {
    "most_traveled_route": {
      "id": "uuid",
      "route_name": "Route A",
      "trips": 100
    },
    "least_traveled_route": {
      "id": "uuid",
      "route_name": "Route B",
      "trips": 30
    }
  }
}
```

**Error Responses:**
- `404 Not Found`: Department not found
- `400 Bad Request`: Invalid date range

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid parameters |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error |

---

## Frontend Requirements

### 1. Department Dashboard Page

**Required Components:**
- Statistics cards showing:
  - Total drivers count
  - Active drivers today count
  - Drivers on leave count
  - Drivers without bus count
  - Drivers without route count
  - Live tracking drivers count
  - Offline drivers count
  - Total and active buses count
  - Total and active routes count

**Features:**
- Auto-refresh statistics every 30 seconds
- Display query date selector
- Show trend indicators (up/down arrows with percentages)
- Click on statistics to navigate to filtered driver list

**API Integration:**
```
GET /{department_id}/dashboard?query_date={date}
```

---

### 2. Driver List Page

**Required Components:**
- Search bar for driver name/email
- Filter dropdowns:
  - Status: All, Live, Offline, On Leave, Available
  - Bus Assignment: All, With Bus, Without Bus
  - Route Assignment: All, With Route, Without Route
- Date picker for route filtering
- Pagination controls
- Driver list table/grid with:
  - Driver name and photo
  - Current status indicator (live/offline/on_trip)
  - Assigned bus number
  - Current route name
  - Action buttons (View Details, Assign Bus)

**Features:**
- Real-time status updates (live tracking)
- Sortable columns
- Responsive design for mobile
- Export to CSV/Excel

**API Integration:**
```
GET /{department_id}/drivers?status={status}&has_bus={bool}&has_route={bool}&query_date={date}&page={page}&page_size={size}
```

---

### 3. Driver Detail Page

**Required Components:**
- Driver profile section:
  - Photo, name, email, phone
  - License number and expiry
  - Current status indicator
- Live location map:
  - Show current driver location
  - Display route path
  - Update in real-time
- Assigned bus card:
  - Bus number, capacity, status
  - Assignment dates
  - Assignment history
- Current route card:
  - Route name and code
  - Start/end points
  - Estimated time
- Current schedule card:
  - Date and time
  - Status indicator
- Statistics section:
  - Total trips
  - Completed trips
  - Total distance
  - Total hours
- Route assignments list:
  - Last 7 days
  - Status indicators

**Features:**
- Real-time location updates
- Assign/Unassign bus modal
- View route details on map
- View schedule details
- Download reports

**API Integration:**
```
GET /{department_id}/drivers/{driver_id}/details
GET /{department_id}/drivers/{driver_id}/bus-assignments
```

---

### 4. Bus Assignment Modal

**Required Components:**
- Bus selection dropdown:
  - Show available buses only
  - Display bus number and capacity
- Date range picker:
  - Start date (required)
  - End date (optional - indefinite assignment)
- Notes text area
- Assignment history list

**Features:**
- Validate date ranges
- Show overlapping assignments warning
- Confirm before assignment
- Show success/error messages

**API Integration:**
```
POST /{department_id}/drivers/{driver_id}/assign-bus
DELETE /{department_id}/drivers/{driver_id}/unassign-bus
```

---

### 5. Route Assignment Integration

**Required Components:**
- Route selection dropdown
- Date picker
- Time picker
- Assignment confirmation

**Features:**
- Use existing route assignment API
- Show route details
- Validate driver availability

**API Integration:**
```
POST /api/v1/driver-routes/{driver_id}/assign-route
```

---

### 6. Schedule Assignment Integration

**Required Components:**
- Route selection
- Driver selection
- Date picker
- Multiple time slots
- City selection

**Features:**
- Use existing schedule assignment API
- Show schedule preview
- Validate conflicts

**API Integration:**
```
POST /api/v1/route-schedules/
```

---

### 7. Analytics Page

**Required Components:**
- Period selector (start/end dates)
- Charts and graphs:
  - Driver activity over time
  - Bus utilization
  - Route statistics
- Top performers:
  - Most active driver
  - Most used bus
  - Most traveled route
- Summary statistics

**Features:**
- Interactive charts
- Export reports
- Compare periods

**API Integration:**
```
GET /{department_id}/analytics?period_start={start}&period_end={end}
```

---

### 8. Common UI Components

**Status Indicators:**
- Live: Green dot with pulse animation
- Offline: Gray dot
- On Trip: Blue dot
- On Leave: Orange dot
- Available: Green checkmark

**Loading States:**
- Skeleton loaders
- Progress indicators
- Error messages

**Notifications:**
- Success messages
- Error alerts
- Warning notifications
- Info messages

---

### 9. Responsive Design

**Breakpoints:**
- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px

**Mobile Considerations:**
- Collapsible sidebar
- Touch-friendly buttons
- Simplified views
- Bottom navigation

---

### 10. Accessibility

**Requirements:**
- ARIA labels
- Keyboard navigation
- Screen reader support
- High contrast mode
- Font size adjustment

---

### 11. Performance

**Optimizations:**
- Lazy loading
- Image optimization
- API response caching
- Debounced search
- Pagination
- Virtual scrolling for long lists

---

### 12. State Management

**Required State:**
- Current department
- Current driver (for detail view)
- Filter selections
- Pagination state
- Loading states
- Error states

**Recommended Libraries:**
- Redux Toolkit or Zustand for state management
- React Query or SWR for API calls
- Axios for HTTP requests

---

### 13. Map Integration

**Requirements:**
- Display driver locations
- Show route paths
- Real-time updates
- Custom markers
- Cluster markers for multiple drivers

**Recommended Libraries:**
- Leaflet or Mapbox GL JS
- React-Leaflet or react-map-gl

---

## Testing Checklist

- [ ] All API endpoints return correct responses
- [ ] Error handling works correctly
- [ ] Loading states display properly
- [ ] Real-time updates work
- [ ] Pagination functions correctly
- [ ] Filters work as expected
- [ ] Forms validate correctly
- [ ] Responsive design works on all devices
- [ ] Accessibility requirements met
- [ ] Performance optimizations in place

---

## Support

For API-related questions or issues:
1. Check this documentation
2. Review API documentation at `/docs`
3. Contact the backend team

For frontend implementation questions:
1. Refer to this section
2. Review UI/UX specifications
3. Contact the design team

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024-01-15 | Initial API documentation |
