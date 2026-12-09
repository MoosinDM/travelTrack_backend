
# Quick Start Guide - Department Management Features

## Prerequisites
- SQL Server database running
- Python backend server running
- Department admin account with appropriate permissions

## Step 1: Apply Database Migration

### Option A: Using SQL Server Management Studio
1. Open SQL Server Management Studio
2. Connect to your database
3. Open `migrations/add_bus_assignments_table_sqlserver.sql`
4. Execute the script
5. Verify that `bus_assignments` table was created

### Option B: Using sqlcmd
```bash
sqlcmd -S your_server_name -d your_database_name -U your_username -i migrations/add_bus_assignments_table_sqlserver.sql
```

## Step 2: Verify API Registration

The enhanced department router is automatically registered in `app/main.py`. Verify that the following line exists:

```python
app.include_router(
    departments_enhanced.router,
    prefix=f"{settings.API_V1_PREFIX}/departments-enhanced",
    tags=["Departments Enhanced"]
)
```

## Step 3: Start the Backend Server

```bash
cd d:\MKe_travelTrackackend_TravelTrack
python -m app.main
```

## Step 4: Access API Documentation

Open your browser and navigate to:
```
http://localhost:8000/docs
```

Look for the "Departments Enhanced" section in the API documentation.

## Step 5: Test the Features

### 5.1 Get Department Dashboard
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/dashboard"   -H "Authorization: Bearer YOUR_TOKEN"
```

Expected response shows:
- Total drivers
- Active drivers today
- Drivers on leave
- Drivers without bus
- Drivers without route
- Live tracking drivers
- Offline drivers
- Bus statistics
- Route statistics

### 5.2 Get Filtered Driver List
```bash
# Get all drivers
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers"   -H "Authorization: Bearer YOUR_TOKEN"

# Get only live drivers
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers?status=live"   -H "Authorization: Bearer YOUR_TOKEN"

# Get drivers without bus assignment
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers?has_bus=false"   -H "Authorization: Bearer YOUR_TOKEN"

# Get drivers without route assignment for today
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers?has_route=false&query_date=2024-01-15"   -H "Authorization: Bearer YOUR_TOKEN"
```

### 5.3 Get Driver Details
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/details"   -H "Authorization: Bearer YOUR_TOKEN"
```

Expected response shows:
- Driver information
- Current location (if live)
- Current route details
- Current schedule details
- Assigned bus details
- Bus assignment history
- Route assignments
- Statistics

### 5.4 Assign Bus to Driver
```bash
# Assign for a week
curl -X POST "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/assign-bus"   -H "Authorization: Bearer YOUR_TOKEN"   -H "Content-Type: application/json"   -d '{
    "bus_id": "YOUR_BUS_UUID",
    "start_date": "2024-01-15",
    "end_date": "2024-01-21",
    "notes": "Weekly assignment"
  }'

# Assign indefinitely
curl -X POST "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/assign-bus"   -H "Authorization: Bearer YOUR_TOKEN"   -H "Content-Type: application/json"   -d '{
    "bus_id": "YOUR_BUS_UUID",
    "start_date": "2024-01-15",
    "end_date": null,
    "notes": "Indefinite assignment"
  }'
```

### 5.5 Unassign Bus from Driver
```bash
curl -X DELETE "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/unassign-bus"   -H "Authorization: Bearer YOUR_TOKEN"
```

### 5.6 Get Driver Bus Assignments
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/drivers/{driver_id}/bus-assignments"   -H "Authorization: Bearer YOUR_TOKEN"
```

### 5.7 Get Department Analytics
```bash
curl -X GET "http://localhost:8000/api/v1/departments-enhanced/{department_id}/analytics?period_start=2024-01-01&period_end=2024-01-31"   -H "Authorization: Bearer YOUR_TOKEN"
```

## Step 6: Integrate with Existing APIs

### 6.1 Assign Route to Driver
Use the existing route assignment API:
```bash
curl -X POST "http://localhost:8000/api/v1/driver-routes/{driver_id}/assign-route"   -H "Authorization: Bearer YOUR_TOKEN"   -H "Content-Type: application/json"   -d '{
    "routeId": "YOUR_ROUTE_UUID",
    "date": "2024-01-15",
    "startTime": "08:00:00"
  }'
```

### 6.2 Create Route Schedule
Use the existing schedule creation API:
```bash
curl -X POST "http://localhost:8000/api/v1/route-schedules/"   -H "Authorization: Bearer YOUR_TOKEN"   -H "Content-Type: application/json"   -d '{
    "route_id": "YOUR_ROUTE_UUID",
    "driver_id": "YOUR_DRIVER_UUID",
    "date": "2024-01-15",
    "departure_times": ["08:00", "10:00", "14:00"],
    "city_id": "YOUR_CITY_UUID",
    "city_type": "from_city"
  }'
```

## Common Issues and Solutions

### Issue: "Table bus_assignments already exists"
**Solution:** The migration script already ran. This is normal. Continue to Step 2.

### Issue: "Department not found"
**Solution:** Verify you have the correct department_id. Check your database or use the departments API to list all departments.

### Issue: "Driver already has an active bus assignment"
**Solution:** Unassign the current bus first using the unassign-bus endpoint, then assign the new one.

### Issue: "Bus not found in this department"
**Solution:** Ensure the bus_id belongs to the same department as the driver. Buses cannot be shared between departments.

## Next Steps

After successfully implementing these features:

1. **Frontend Integration**
   - Create department dashboard UI
   - Implement driver list with filters
   - Add driver detail view
   - Add bus assignment modal/dialog
   - Display live tracking on map

2. **Additional Features**
   - Bulk bus assignment
   - Bus assignment templates
   - Automatic assignment expiration
   - Driver availability calendar
   - Bus utilization reports
   - Driver performance metrics

3. **Testing**
   - Test all endpoints with various scenarios
   - Verify database constraints
   - Check performance with large datasets
   - Test concurrent assignments

## Support

For issues or questions:
1. Check `DEPARTMENT_MANAGEMENT.md` for detailed documentation
2. Review API documentation at `/docs`
3. Check database logs for SQL errors
4. Review application logs for Python errors
