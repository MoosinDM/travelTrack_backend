
# Live Driver/Bus Tracking Documentation

This document explains how to use the live tracking functionality in the TravelTrack application.

## Overview

The live tracking feature allows end users to track the real-time location of specific drivers or buses through WebSocket connections.

## API Endpoints

### WebSocket Endpoint for Live Tracking

**Endpoint**: `ws://yourdomain.com/ws/live-tracking`

**Parameters**:
- `driverId` (optional): UUID of the driver to track
- `busId` (optional): UUID of the bus to track

**Usage**:
- For driver tracking: `ws://yourdomain.com/ws/live-tracking?driverId=driver_uuid`
- For bus tracking: `ws://yourdomain.com/ws/live-tracking?busId=bus_uuid`

### REST API Endpoints

#### Get Current Driver Location

**Endpoint**: `GET /live-location/driver/{driver_id}`

**Response**:
```json
{
  "success": true,
  "data": {
    "type": "driver_location",
    "driver_id": "driver_uuid",
    "driver_name": "Driver Name",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2023-07-21T12:34:56.789Z",
    "speed": 45.5,
    "heading": 90.0,
    "accuracy": 5.2
  }
}
```

#### Get Current Bus Location

**Endpoint**: `GET /live-location/bus/{bus_id}`

**Response**:
```json
{
  "success": true,
  "data": {
    "type": "bus_location",
    "bus_id": "bus_uuid",
    "bus_name": "Bus Name",
    "driver_id": "driver_uuid",
    "driver_name": "Driver Name",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2023-07-21T12:34:56.789Z",
    "speed": 45.5,
    "heading": 90.0,
    "accuracy": 5.2
  }
}
```

## WebSocket Message Format

### Initial Location Message
```json
{
  "type": "driver_location" | "bus_location",
  "driver_id": "driver_uuid",
  "driver_name": "Driver Name",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2023-07-21T12:34:56.789Z",
  "speed": 45.5,
  "heading": 90.0,
  "accuracy": 5.2,
  "session_id": "session_uuid"
}
```

### Location Update Message
```json
{
  "type": "driver_location" | "bus_location",
  "driver_id": "driver_uuid",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2023-07-21T12:34:56.789Z",
  "speed": 45.5,
  "heading": 90.0,
  "accuracy": 5.2
}
```

### No Location Available Message
```json
{
  "type": "no_location",
  "message": "No location data available",
  "session_id": "session_uuid"
}
```

## Frontend Implementation Example

### JavaScript WebSocket Connection Example

```javascript
// Connect to driver tracking WebSocket
const driverId = 'driver-uuid-here';
const ws = new WebSocket(`ws://yourdomain.com/ws/live-tracking?driverId=${driverId}`);

ws.onopen = () => {
  console.log('Connected to live tracking');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);

  if (data.type === 'driver_location') {
    // Update map with new location
    updateDriverLocation(data);
  } else if (data.type === 'no_location') {
    // Show no location message
    showNoLocationMessage(data.message);
  }
};

ws.onclose = () => {
  console.log('Disconnected from live tracking');
  // Implement reconnection logic here
};
```

### Error Handling

The WebSocket may close with the following error codes:
- 4000: Missing required parameters (either driverId or busId)
- 4001: Invalid UUID format

## Performance Considerations

- WebSocket connections update every 3 seconds
- Database connections are properly closed after each query
- Only one database connection is used per update cycle
- The system handles disconnections gracefully

## Security Notes

- Ensure proper authentication is implemented in production
- Validate all incoming data
- Consider rate limiting for WebSocket connections
