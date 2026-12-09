# Driver Status Tracking API Documentation

## Overview
This API provides detailed information about online/live and offline drivers in a department. It helps track driver availability and status in real-time.

---

## Get Driver Status Details

### Endpoint
```
GET /api/departments/{department_id}/drivers/status-details
```

### Description
Retrieves detailed information about all drivers in a department, categorized by their online/live and offline status. This endpoint provides comprehensive data including driver counts, percentages, and detailed information for each driver.

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| department_id | string (UUID) | Yes | The unique identifier of the department |

### Query Parameters
None

### Request Headers

| Header | Type | Required | Description |
|--------|------|----------|-------------|
| Content-Type | string | Yes | Must be "application/json" |
| Authorization | string | Yes | Bearer token for authentication |

### Request Body
None

### Example Request

#### Using cURL
```bash
curl -X GET "http://localhost:8000/api/departments/123e4567-e89b-12d3-a456-426614174000/drivers/status-details"   -H "Content-Type: application/json"   -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Using JavaScript/Fetch
```javascript
const response = await fetch(
  'http://localhost:8000/api/departments/123e4567-e89b-12d3-a456-426614174000/drivers/status-details',
  {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer YOUR_ACCESS_TOKEN'
    }
  }
);

const data = await response.json();
console.log(data);
```

#### Using Axios
```javascript
import axios from 'axios';

const response = await axios.get(
  'http://localhost:8000/api/departments/123e4567-e89b-12d3-a456-426614174000/drivers/status-details',
  {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer YOUR_ACCESS_TOKEN'
    }
  }
);

console.log(response.data);
```

### Response Format

#### Success Response (200 OK)

```json
{
  "department_id": "123e4567-e89b-12d3-a456-426614174000",
  "department_name": "Transport Department A",
  "breakdown": {
    "total_drivers": 25,
    "online_count": 18,
    "offline_count": 7,
    "online_percentage": 72.0,
    "offline_percentage": 28.0
  },
  "online_drivers": [
    {
      "driver_id": "driver-uuid-1",
      "driver_name": "John Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "status": "live",
      "current_location": {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "timestamp": "2024-01-15T10:30:00Z",
        "speed": 45.5,
        "heading": 90.0
      },
      "assigned_bus": {
        "id": "bus-uuid-1",
        "bus_number": "BUS-001",
        "capacity": 45,
        "current_status": "live"
      },
      "last_update": "2024-01-15T10:30:00Z",
      "current_route": {
        "id": "route-uuid-1",
        "name": "Downtown Express",
        "code": "R-001",
        "type": "express"
      }
    }
  ],
  "offline_drivers": [
    {
      "driver_id": "driver-uuid-2",
      "driver_name": "Jane Smith",
      "email": "jane.smith@example.com",
      "phone": "+0987654321",
      "status": "offline",
      "current_location": null,
      "details": {
        "assigned_bus": {
          "id": "bus-uuid-2",
          "bus_number": "BUS-002",
          "capacity": 50,
          "current_status": "offline"
        }
      },
      "last_update": "2024-01-15T08:00:00Z",
      "current_route": null
    }
  ]
}
```

#### Error Response (404 Not Found)

```json
{
  "detail": "Department not found"
}
```

#### Error Response (401 Unauthorized)

```json
{
  "detail": "Not authenticated"
}
```

### Response Fields

#### Department Information

| Field | Type | Description |
|-------|------|-------------|
| department_id | string (UUID) | Unique identifier of the department |
| department_name | string | Name of the department |

#### Breakdown

| Field | Type | Description |
|-------|------|-------------|
| total_drivers | integer | Total number of drivers in the department |
| online_count | integer | Number of online/live drivers |
| offline_count | integer | Number of offline drivers |
| online_percentage | float | Percentage of online drivers (0-100) |
| offline_percentage | float | Percentage of offline drivers (0-100) |

#### Driver Information (in online_drivers and offline_drivers arrays)

| Field | Type | Description |
|-------|------|-------------|
| driver_id | string (UUID) | Unique identifier of the driver |
| driver_name | string | Full name of the driver |
| email | string | Email address of the driver |
| phone | string (nullable) | Phone number of the driver |
| status | string | Current status of the driver (live, offline, working, on_leave) |
| current_location | object (nullable) | Current GPS location of the driver (only for online drivers) |
| assigned_bus | object (nullable) | Bus assigned to the driver |
| last_update | datetime (nullable) | Timestamp of last status update |
| current_route | object (nullable) | Current route assignment |

#### Current Location Object

| Field | Type | Description |
|-------|------|-------------|
| latitude | float | GPS latitude coordinate |
| longitude | float | GPS longitude coordinate |
| timestamp | string (ISO 8601) | When the location was recorded |
| speed | float (nullable) | Current speed in km/h |
| heading | float (nullable) | Current heading in degrees (0-360) |

#### Assigned Bus Object

| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Unique identifier of the bus |
| bus_number | string | Bus number/plate |
| capacity | integer | Seating capacity of the bus |
| current_status | string | Current status of the bus (live, offline) |

#### Current Route Object

| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Unique identifier of the route |
| name | string | Name of the route |
| code | string | Route code |
| type | string | Type of route (express, local, etc.) |

### Status Codes

| Code | Description |
|------|-------------|
| 200 | Success - Driver status details retrieved |
| 401 | Unauthorized - Invalid or missing authentication token |
| 404 | Not Found - Department not found |
| 500 | Internal Server Error - Server error occurred |

### Notes

1. **Driver Status Determination**: A driver is considered "online/live" if:
   - Their `is_live` flag in the DriverStatus table is True, OR
   - Their `current_status` in the Driver table is 'live' or 'working'

2. **Location Data**: Current location is only available for online/live drivers. Offline drivers will have `current_location` as null.

3. **Route Assignment**: The current route assignment is based on today's date. Drivers without a route assignment for today will have `current_route` as null.

4. **Auto-refresh**: For real-time tracking, it's recommended to poll this endpoint every 30-60 seconds.

5. **Pagination**: Currently, this endpoint returns all drivers in a single response. For departments with many drivers, consider implementing client-side filtering or pagination.

### Use Cases

1. **Real-time Dashboard**: Display live driver status on a department dashboard
2. **Driver Management**: Track which drivers are available for assignment
3. **Fleet Monitoring**: Monitor the status of all drivers in real-time
4. **Analytics**: Analyze driver availability patterns over time
5. **Dispatch Planning**: Make informed decisions about driver assignments

### Example Integration

```javascript
// React Component Example
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const DriverStatusDashboard = ({ departmentId }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDriverStatus = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await axios.get(
        `http://localhost:8000/api/departments/${departmentId}/drivers/status-details`,
        {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        }
      );
      setData(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch driver status');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDriverStatus();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchDriverStatus, 30000);
    return () => clearInterval(interval);
  }, [departmentId]);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!data) return null;

  return (
    <div>
      <h2>{data.department_name} - Driver Status</h2>
      <div>
        <p>Total Drivers: {data.breakdown.total_drivers}</p>
        <p>Online: {data.breakdown.online_count} ({data.breakdown.online_percentage.toFixed(1)}%)</p>
        <p>Offline: {data.breakdown.offline_count} ({data.breakdown.offline_percentage.toFixed(1)}%)</p>
      </div>
      {/* Display driver lists as needed */}
    </div>
  );
};

export default DriverStatusDashboard;
```

### Testing the API

You can test this API using:

1. **Swagger UI**: Access the interactive API documentation at `http://localhost:8000/docs`
2. **Postman**: Create a new GET request with the endpoint URL and add the Authorization header
3. **cURL**: Use the cURL command provided in the example above
4. **Browser**: Directly access the endpoint URL (if no authentication is required for testing)

### Rate Limiting

Currently, there is no rate limiting implemented on this endpoint. However, for production use:
- Recommended polling interval: 30-60 seconds
- Implement exponential backoff for failed requests
- Cache responses to reduce server load

### Security Considerations

1. Always include the Authorization header with a valid JWT token
2. Ensure the department_id is validated on the client side
3. Implement proper error handling for authentication failures
4. Consider adding role-based access control if needed

### Support

For issues or questions about this API:
- Check the server logs for detailed error messages
- Verify the department_id is correct
- Ensure your authentication token is valid and not expired
- Contact the backend development team for further assistance
