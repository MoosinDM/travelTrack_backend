# Frontend Integration Changes

## Overview
This document describes the changes made to support the frontend data formats for city and route management.

## Changes Made

### 1. Route Model Updates (app/models/route.py)
- Added `from_city_id` field (UUID, ForeignKey to cities)
- Added `to_city_id` field (UUID, ForeignKey to cities)
- Added `via_cities` field (Text, stores JSON array of city IDs)
- Added relationships for `from_city` and `to_city`

### 2. City Model Updates (app/models/city.py)
- Added `latitude` field (Numeric(10, 8))
- Added `longitude` field (Numeric(11, 8))

### 3. City Schema Updates (app/schemas/city.py)
- Added `latitude` field (Optional[float]) to CityBase
- Added `longitude` field (Optional[float]) to CityBase

### 4. Route Schema Updates (app/schemas/route.py)
- Added `from_city_id` field to RouteResponse
- Added `to_city_id` field to RouteResponse
- Added `via_cities` field to RouteResponse
- Created new `RouteCreateByCities` schema for city-based route creation
- Created new `RouteAssignmentRequest` schema matching frontend format

### 5. Routes Router Updates (app/routers/routes.py)
- Added import for City model
- Added import for json module
- Added import for RouteCreateByCities schema
- Created new endpoint `POST /api/v1/routes/by-cities` for creating routes using city IDs

## New API Endpoints

### Create Route by Cities
**Endpoint:** `POST /api/v1/routes/by-cities`

**Request Body:**
```json
{
  "name": "From Location to To Location",
  "fromCity": "city_id_1",
  "toCity": "city_id_2",
  "viaCities": ["city_id_3", "city_id_4"],
  "waypoints": ["city_id_1", "city_id_3", "city_id_4", "city_id_2"],
  "route_type": "department",
  "bus_type": "Normal",
  "department_id": "department_id"
}
```

**Response:** RouteResponse object with all route details including computed waypoints

## Existing API Endpoints (Already Compatible)

### 1. Save City
**Endpoint:** `POST /api/v1/cities`

**Request Body:**
```json
{
  "name": "City Name"
}
```

**Response:** CityResponse object

### 2. Assign Route to Driver
**Endpoint:** `POST /api/v1/drivers/{driver_id}/assign-route`

**Request Body:**
```json
{
  "routeId": "route_id",
  "date": "2026-04-05",
  "startTime": "2026-04-05T11:00:00.000Z"
}
```

**Response:** RouteAssignmentResponse object

## Database Migration Required

After implementing these changes, you'll need to run a database migration to add the new fields to the existing tables:

1. Add `latitude` and `longitude` columns to `cities` table
2. Add `from_city_id`, `to_city_id`, and `via_cities` columns to `routes` table

## Notes

- The new `/by-cities` endpoint automatically generates route codes based on city names
- Waypoints are automatically computed from city coordinates
- The system validates that all referenced cities exist before creating the route
- Route codes are made unique by appending a timestamp if necessary
- The existing route assignment endpoint is already compatible with the frontend format
