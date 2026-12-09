
# 🚌 User Search Module — API Documentation

> **Base URL**: `/api/v1/search`  
> **Authentication**: All endpoints require a valid JWT Bearer token in the `Authorization` header.  
> **Header**: `Authorization: Bearer <access_token>`

---

## 📌 Endpoint 1: City Suggestions (Autocomplete)

Get city suggestions as the user types in the "From" or "To" search fields.

### Request

```
GET /api/v1/search/cities/suggestions
```

### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `search` | string | ✅ Yes | — | Search term (min 1 character) |
| `limit` | integer | No | 10 | Max results (1–50) |

### Example Request

```
GET /api/v1/search/cities/suggestions?search=Mum&limit=5
```

### Success Response (200)

```json
{
  "success": true,
  "data": {
    "suggestions": [
      {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "name": "Mumbai",
        "district": "Mumbai",
        "taluka": "Mumbai City",
        "latitude": 19.076,
        "longitude": 72.8777
      },
      {
        "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
        "name": "Mumbai Suburban",
        "district": "Mumbai Suburban",
        "taluka": "Andheri",
        "latitude": 19.1197,
        "longitude": 72.8464
      }
    ],
    "total": 2
  },
  "message": "City suggestions retrieved successfully"
}
```

### Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| **401** | Missing or invalid token | `{"detail": "Invalid authentication credentials"}` |
| **422** | `search` param missing or empty | `{"success": false, "error": {"code": "VALIDATION_ERROR", "message": "Request validation failed", "details": [...]}}` |
| **500** | Server error | `{"detail": "Failed to fetch city suggestions: <error message>"}` |

---

## 📌 Endpoint 2: Popular Routes

Get popular routes for quick-pick suggestions on the home screen.

### Request

```
GET /api/v1/search/popular-routes
```

### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | No | 10 | Max results (1–50) |

### Example Request

```
GET /api/v1/search/popular-routes?limit=5
```

### Success Response (200)

```json
{
  "success": true,
  "data": {
    "popular_routes": [
      {
        "route_id": "11111111-2222-3333-4444-555555555555",
        "route_name": "Mumbai to Pune Express",
        "route_code": "MUM-PUN-001",
        "from_city": {
          "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
          "name": "Mumbai",
          "district": "Mumbai",
          "latitude": 19.076,
          "longitude": 72.8777
        },
        "to_city": {
          "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
          "name": "Pune",
          "district": "Pune",
          "latitude": 18.5204,
          "longitude": 73.8567
        },
        "total_distance": 150.50,
        "estimated_duration": 180,
        "bus_type": "Normal",
        "route_type": "department"
      }
    ],
    "total": 1
  },
  "message": "Popular routes retrieved successfully"
}
```

### Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| **401** | Missing or invalid token | `{"detail": "Invalid authentication credentials"}` |
| **500** | Server error | `{"detail": "Failed to fetch popular routes: <error message>"}` |

---

## 📌 Endpoint 3: Search Transports (Main Search)

The **primary search endpoint** — users search for available transports from one city to another on a specific date.

### Request

```
POST /api/v1/search/search
```

### Request Body

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `from_city_id` | UUID (string) | ✅ Yes | City ID for departure |
| `to_city_id` | UUID (string) | ✅ Yes | City ID for destination |
| `travel_date` | string | ✅ Yes | Travel date in `YYYY-MM-DD` format |

### Example Request Body

```json
{
  "from_city_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "to_city_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "travel_date": "2025-01-20"
}
```

### Success Response (200) — Results Found

```json
{
  "success": true,
  "data": {
    "transports": [
      {
        "route_id": "11111111-2222-3333-4444-555555555555",
        "route_name": "Mumbai to Pune Express",
        "route_code": "MUM-PUN-001",
        "route_type": "department",
        "bus_type": "Normal",
        "is_direct": true,
        "from_city": {
          "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
          "name": "Mumbai",
          "district": "Mumbai",
          "taluka": "Mumbai City",
          "latitude": 19.076,
          "longitude": 72.8777
        },
        "to_city": {
          "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
          "name": "Pune",
          "district": "Pune",
          "taluka": "Haveli",
          "latitude": 18.5204,
          "longitude": 73.8567
        },
        "via_cities": [
          {
            "id": "d4e5f6a7-b8c9-0123-defa-234567890123",
            "name": "Lonavala",
            "district": "Pune",
            "taluka": "Maval",
            "latitude": 18.7546,
            "longitude": 73.4062
          }
        ],
        "total_distance": 150.50,
        "estimated_duration": 180,
        "departure_info": [
          {
            "city_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "city_name": "Mumbai",
            "city_type": "from_city",
            "departure_times": ["06:00", "08:30", "10:00", "14:00", "18:00"]
          },
          {
            "city_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
            "city_name": "Lonavala",
            "city_type": "via_city",
            "departure_times": ["07:15", "09:45", "11:15", "15:15", "19:15"]
          },
          {
            "city_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
            "city_name": "Pune",
            "city_type": "to_city",
            "departure_times": ["08:30", "11:00", "12:30", "16:30", "20:30"]
          }
        ],
        "earliest_departure": "06:00",
        "driver": {
          "id": "22222222-3333-4444-5555-666666666666",
          "name": "Rajesh Kumar",
          "phone": "+919876543210",
          "vehicle_type": "bus",
          "is_private": false,
          "current_status": "online"
        },
        "bus": {
          "id": "33333333-4444-5555-6666-777777777777",
          "bus_number": "MH-01-AB-1234",
          "capacity": 50,
          "current_status": "live"
        },
        "available_seats": 42,
        "status": "active",
        "has_schedule": true,
        "has_driver_assigned": true
      },
      {
        "route_id": "44444444-5555-6666-7777-888888888888",
        "route_name": "Mumbai to Pune Non-Stop",
        "route_code": "MUM-PUN-NS-001",
        "route_type": "department",
        "bus_type": "Non Stop",
        "is_direct": true,
        "from_city": {
          "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
          "name": "Mumbai",
          "district": "Mumbai",
          "taluka": "Mumbai City",
          "latitude": 19.076,
          "longitude": 72.8777
        },
        "to_city": {
          "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
          "name": "Pune",
          "district": "Pune",
          "taluka": "Haveli",
          "latitude": 18.5204,
          "longitude": 73.8567
        },
        "via_cities": [],
        "total_distance": 148.00,
        "estimated_duration": 150,
        "departure_info": [
          {
            "city_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "city_name": "Mumbai",
            "city_type": "from_city",
            "departure_times": ["07:00", "12:00", "17:00"]
          }
        ],
        "earliest_departure": "07:00",
        "driver": null,
        "bus": null,
        "available_seats": null,
        "status": "active",
        "has_schedule": true,
        "has_driver_assigned": false
      }
    ],
    "total": 2,
    "from_city": {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "name": "Mumbai",
      "district": "Mumbai",
      "taluka": "Mumbai City",
      "latitude": 19.076,
      "longitude": 72.8777
    },
    "to_city": {
      "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
      "name": "Pune",
      "district": "Pune",
      "taluka": "Haveli",
      "latitude": 18.5204,
      "longitude": 73.8567
    },
    "travel_date": "2025-01-20"
  },
  "message": "Found 2 available transport(s)"
}
```

### Success Response (200) — No Results Found

```json
{
  "success": true,
  "data": {
    "transports": [],
    "total": 0,
    "from_city": {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "name": "Mumbai",
      "district": "Mumbai",
      "taluka": "Mumbai City",
      "latitude": 19.076,
      "longitude": 72.8777
    },
    "to_city": {
      "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
      "name": "Pune",
      "district": "Pune",
      "taluka": "Haveli",
      "latitude": 18.5204,
      "longitude": 73.8567
    },
    "travel_date": "2025-01-20"
  },
  "message": "No transports found for the given search criteria"
}
```

### Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| **400** | `from_city_id` same as `to_city_id` | `{"detail": "From city and To city cannot be the same"}` |
| **400** | Invalid `travel_date` format | `{"detail": "Invalid travel_date format. Use YYYY-MM-DD."}` |
| **401** | Missing or invalid token | `{"detail": "Invalid authentication credentials"}` |
| **404** | `from_city_id` not found | `{"detail": "From city not found"}` |
| **404** | `to_city_id` not found | `{"detail": "To city not found"}` |
| **422** | Missing required fields | `{"success": false, "error": {"code": "VALIDATION_ERROR", "message": "Request validation failed", "details": [{"loc": ["body","from_city_id"], "msg": "field required", "type": "value_error.missing"}]}}` |
| **422** | Invalid UUID format | `{"success": false, "error": {"code": "VALIDATION_ERROR", "message": "Request validation failed", "details": [{"loc": ["body","from_city_id"], "msg": "Input should be a valid UUID", "type": "uuid_parsing"}]}}` |
| **500** | Server error | `{"detail": "Failed to search transports: <error message>"}` |

---

## 📌 Endpoint 4: Route Details

Get full details about a specific route on a given date. Use this when the user taps on a search result.

### Request

```
GET /api/v1/search/route-details/{route_id}
```

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `route_id` | UUID (string) | ✅ Yes | The route ID from search results |

### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `travel_date` | string | ✅ Yes | Travel date in `YYYY-MM-DD` format |

### Example Request

```
GET /api/v1/search/route-details/11111111-2222-3333-4444-555555555555?travel_date=2025-01-20
```

### Success Response (200)

```json
{
  "success": true,
  "data": {
    "route": {
      "id": "11111111-2222-3333-4444-555555555555",
      "route_name": "Mumbai to Pune Express",
      "route_code": "MUM-PUN-001",
      "route_type": "department",
      "bus_type": "Normal",
      "from_city": {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "name": "Mumbai",
        "district": "Mumbai",
        "taluka": "Mumbai City",
        "latitude": 19.076,
        "longitude": 72.8777
      },
      "to_city": {
        "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
        "name": "Pune",
        "district": "Pune",
        "taluka": "Haveli",
        "latitude": 18.5204,
        "longitude": 73.8567
      },
      "via_cities": [
        {
          "id": "d4e5f6a7-b8c9-0123-defa-234567890123",
          "name": "Lonavala",
          "district": "Pune",
          "taluka": "Maval",
          "latitude": 18.7546,
          "longitude": 73.4062
        }
      ],
      "start_latitude": 19.076,
      "start_longitude": 72.8777,
      "end_latitude": 18.5204,
      "end_longitude": 73.8567,
      "waypoints": [
        {"latitude": 19.05, "longitude": 72.90, "name": "Stop A", "order": 1},
        {"latitude": 18.85, "longitude": 73.20, "name": "Stop B", "order": 2}
      ],
      "total_distance": 150.50,
      "estimated_duration": 180,
      "status": "active"
    },
    "departure_info": [
      {
        "city_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "city_name": "Mumbai",
        "city_type": "from_city",
        "departure_times": ["06:00", "08:30", "10:00", "14:00", "18:00"],
        "schedule_id": "55555555-6666-7777-8888-999999999999"
      },
      {
        "city_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
        "city_name": "Lonavala",
        "city_type": "via_city",
        "departure_times": ["07:15", "09:45", "11:15", "15:15", "19:15"],
        "schedule_id": "66666666-7777-8888-9999-000000000000"
      },
      {
        "city_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
        "city_name": "Pune",
        "city_type": "to_city",
        "departure_times": ["08:30", "11:00", "12:30", "16:30", "20:30"],
        "schedule_id": "77777777-8888-9999-0000-111111111111"
      }
    ],
    "drivers": [
      {
        "id": "22222222-3333-4444-5555-666666666666",
        "name": "Rajesh Kumar",
        "phone": "+919876543210",
        "vehicle_type": "bus",
        "is_private": false,
        "current_status": "online",
        "bus_type": "all_stops",
        "assigned_by": "admin"
      }
    ],
    "buses": [
      {
        "id": "33333333-4444-5555-6666-777777777777",
        "bus_number": "MH-01-AB-1234",
        "capacity": 50,
        "current_status": "live",
        "available_seats": 42,
        "trip_status": "in_progress"
      }
    ],
    "travel_date": "2025-01-20"
  },
  "message": "Route details retrieved successfully"
}
```

### Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| **400** | Invalid `travel_date` format | `{"detail": "Invalid travel_date format. Use YYYY-MM-DD."}` |
| **401** | Missing or invalid token | `{"detail": "Invalid authentication credentials"}` |
| **404** | Route not found | `{"detail": "Route not found"}` |
| **422** | Missing `travel_date` query param | `{"success": false, "error": {"code": "VALIDATION_ERROR", "message": "Request validation failed", "details": [...]}}` |
| **500** | Server error | `{"detail": "Failed to fetch route details: <error message>"}` |

---

## 📌 Endpoint 5: Recent Searches

Get recent/popular search suggestions for the user's home screen.

### Request

```
GET /api/v1/search/recent-searches
```

### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | No | 5 | Max results (1–20) |

### Example Request

```
GET /api/v1/search/recent-searches?limit=5
```

### Success Response (200)

```json
{
  "success": true,
  "data": {
    "recent_searches": [
      {
        "from_city": {
          "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
          "name": "Mumbai",
          "district": "Mumbai",
          "taluka": "Mumbai City",
          "latitude": 19.076,
          "longitude": 72.8777
        },
        "to_city": {
          "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
          "name": "Pune",
          "district": "Pune",
          "taluka": "Haveli",
          "latitude": 18.5204,
          "longitude": 73.8567
        },
        "route_name": "Mumbai to Pune Express",
        "route_code": "MUM-PUN-001"
      }
    ],
    "total": 1
  },
  "message": "Recent searches retrieved successfully"
}
```

### Error Responses

| Status | Condition | Response |
|--------|-----------|----------|
| **401** | Missing or invalid token | `{"detail": "Invalid authentication credentials"}` |
| **500** | Server error | `{"detail": "Failed to fetch recent searches: <error message>"}` |

---

## 🔑 Common Error Response Format

All errors follow a consistent format:

### Authentication Errors (401)
```json
{
  "detail": "Invalid authentication credentials"
}
```

### Validation Errors (422)
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "loc": ["body", "from_city_id"],
        "msg": "field required",
        "type": "value_error.missing"
      }
    ]
  }
}
```

### Business Logic Errors (400, 404)
```json
{
  "detail": "From city and To city cannot be the same"
}
```

### Server Errors (500)
```json
{
  "detail": "Failed to search transports: <error message>"
}
```

---

## 🔄 Frontend Integration Flow

```
┌─────────────────────────────────────────────────────┐
│                    HOME SCREEN                       │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐                 │
│  │  Popular      │  │  Recent      │                 │
│  │  Routes       │  │  Searches    │                 │
│  │  GET /popular │  │  GET /recent │                 │
│  │  -routes      │  │  -searches   │                 │
│  └──────────────┘  └──────────────┘                 │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │  🔍 From: [Type city name...                 │   │
│  │     → GET /cities/suggestions?search=...     │   │
│  │                                              │   │
│  │  🔍 To:   [Type city name...                 │   │
│  │     → GET /cities/suggestions?search=...     │   │
│  │                                              │   │
│  │  📅 Date: [Select date]                      │   │
│  │                                              │   │
│  │  [ 🔍 Search ]                               │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
         POST /search/search
         { from_city_id, to_city_id, travel_date }
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│                 SEARCH RESULTS                       │
│                                                      │
│  Mumbai → Pune  |  20 Jan 2025  |  2 found          │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │ 🚌 Mumbai to Pune Express                    │   │
│  │    Normal | Departure: 06:00                  │   │
│  │    Duration: 3h | Distance: 150.5 km         │   │
│  │    Seats: 42/50 | Driver: Rajesh K.          │   │
│  │    Status: 🟢 Live                            │   │
│  │    [View Details →]                           │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │ 🚌 Mumbai to Pune Non-Stop                   │   │
│  │    Non Stop | Departure: 07:00                │   │
│  │    Duration: 2h 30m | Distance: 148 km       │   │
│  │    No driver assigned yet                     │   │
│  │    [View Details →]                           │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
    GET /route-details/{route_id}?travel_date=...
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│                ROUTE DETAILS                         │
│                                                      │
│  Mumbai to Pune Express (MUM-PUN-001)               │
│                                                      │
│  📍 Stops & Timings:                                │
│     Mumbai (From)   → 06:00, 08:30, 10:00, ...     │
│     Lonavala (Via)  → 07:15, 09:45, 11:15, ...     │
│     Pune (To)       → 08:30, 11:00, 12:30, ...     │
│                                                      │
│  🚍 Bus: MH-01-AB-1234 | 42 seats available         │
│  👨‍✈️ Driver: Rajesh Kumar | 🟢 Online               │
│  📏 Distance: 150.5 km | ⏱ Duration: 3h            │
│                                                      │
│  [Book Now]  [Track Live]                            │
└─────────────────────────────────────────────────────┘
```

---

## 📝 Important Notes for Frontend

1. **All endpoints require authentication** — Pass the JWT token in the `Authorization: Bearer <token>` header.

2. **City IDs are UUIDs** — Use the `/cities/suggestions` endpoint to get valid city IDs before calling the search endpoint.

3. **`is_direct` field** — In search results, `is_direct: true` means the route goes directly from the searched from_city to to_city. `is_direct: false` means the route passes through those cities as via stops.

4. **Null values** — `driver`, `bus`, and `available_seats` can be `null` if no driver is assigned to the route for that date. Show "Driver not assigned yet" in the UI.

5. **`has_schedule` and `has_driver_assigned`** — Use these boolean flags for quick filtering:
   - `has_schedule: false` → Route exists but no schedule for this date
   - `has_driver_assigned: false` → No driver assigned yet

6. **`departure_info`** — This is an array of departure times grouped by city. Each entry has `city_type` which can be `"from_city"`, `"to_city"`, or `"via_city"`.

7. **Sorting** — Search results are sorted: direct routes first, then by earliest departure time.

8. **`estimated_duration`** — In minutes. Display as `Xh Ym` format (e.g., 180 → "3h 0m").

9. **`available_seats`** — Can be `null` (no bus assigned) or a number. If `0`, show "Full" / "No seats available".
