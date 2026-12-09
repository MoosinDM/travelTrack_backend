# Database Initialization Scripts

This directory contains scripts for initializing the driver location tracking database tables.

## Prerequisites

- SQL Server installed and running
- Database `traveltrack_db` created
- Proper permissions to create tables and indexes
- Python dependencies installed (for Python script)

## Methods to Create Tables

### Method 1: Using Python Script (Recommended)

Run the Python initialization script:

```bash
python scripts/init_driver_location_tables.py
```

This script will:

- Create all required tables (driver_locations, driver_tracking_sessions, driver_status)
- Create necessary indexes for optimal performance
- Verify that tables were created successfully

### Method 2: Using SQL Server Script

Run the SQL script in SQL Server Management Studio:

1. Open SQL Server Management Studio
2. Connect to your SQL Server instance
3. Open `scripts/create_driver_location_tables.sql`
4. Execute the script

Or use sqlcmd from command line:

```bash
sqlcmd -S localhost -d traveltrack_db -E -i scripts/create_driver_location_tables.sql
```

## Tables Created

### 1. driver_locations

Stores driver location tracking data with:

- Location coordinates (latitude, longitude, altitude)
- Movement data (speed, heading, accuracy)
- Timestamp and metadata
- Foreign keys to users, drivers, and tracking sessions

### 2. driver_tracking_sessions

Manages driver tracking sessions with:

- Session start/end times
- Status (active, completed, interrupted)
- Statistics (distance, duration, average speed)
- Associated vehicle and route information

### 3. driver_status

Tracks current driver status with:

- Live tracking status
- Current session reference
- Last known location
- Last update timestamp

## Indexes Created

The following indexes are created for optimal query performance:

### driver_locations

- idx_driver_locations_user_id
- idx_driver_locations_driver_id
- idx_driver_locations_tracking_session_id
- idx_driver_locations_timestamp
- idx_driver_locations_user_timestamp (composite)

### driver_tracking_sessions

- idx_driver_tracking_sessions_user_id
- idx_driver_tracking_sessions_driver_id
- idx_driver_tracking_sessions_status
- idx_driver_tracking_sessions_start_time

## Troubleshooting

### Connection Issues

If you encounter connection errors, verify:

- SQL Server is running
- Database `traveltrack_db` exists
- Connection string in `app/core/config.py` is correct

### Permission Issues

If you encounter permission errors:

- Ensure your SQL Server user has CREATE TABLE and CREATE INDEX permissions
- For Windows authentication, verify your user has proper permissions

### Table Already Exists

If tables already exist, the scripts will:

- Skip creating existing tables
- Only create missing indexes
- Continue without errors

## Verification

After running the scripts, verify tables were created by:

1. In SQL Server Management Studio:
   - Expand `traveltrack_db` → Tables
   - Look for: driver_locations, driver_tracking_sessions, driver_status

2. Using Python script:
   - The script automatically verifies tables after creation

3. Using SQL query:

```sql
SELECT TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
AND TABLE_NAME IN ('driver_locations', 'driver_tracking_sessions', 'driver_status')
```

## Next Steps

After creating the tables:

1. Start the FastAPI application
2. Access API documentation at `/docs`
3. Test the driver location tracking endpoints

For more information about the driver location tracking system, see [DRIVER_LOCATION_TRACKING.md](../DRIVER_LOCATION_TRACKING.md)

---

🚌 TravelTrack Backend — Project Analysis
📋 Overview
TravelTrack is a comprehensive bus tracking and management system backend built with FastAPI. It provides a full-featured REST API for managing transportation fleets, drivers, routes, and real-time GPS tracking.

🏗️ Tech Stack
Layer Technology
Framework FastAPI (v0.104.1+)
Database Microsoft SQL Server (via pyodbc)
ORM SQLAlchemy 2.0+
Auth JWT (python-jose) + bcrypt
Settings pydantic-settings + .env
Server Uvicorn
API Docs Swagger UI (/docs) + ReDoc (/redoc)
📂 Architecture (Layered)

app/
├── core/ → Config, Database, Dependencies (auth)
├── models/ → 14 SQLAlchemy ORM models
├── schemas/ → 18 Pydantic request/response schemas
├── routers/ → 22 API route modules
├── services/ → Security (JWT, password hashing)
└── main.py → App entry point, CORS, router registration
🗃️ Data Models (14 entities)
Model Purpose Key Fields
User System users email, name, user_type (Normal/Driver/Admin), department_id
Driver Driver profiles license_number, assigned_bus, approval_status, current_status, GPS coords
Bus Vehicle fleet bus_number, capacity, type, route, department
Route Travel routes route_code, from/to cities, waypoints, distance, duration
City City reference name, latitude, longitude
Location Stop points name, latitude, longitude
Trip Actual trips driver, route, bus, departure/arrival times
Department Organizations department_code, admin, address, contact info
DriverLocation GPS tracking lat/lng, speed, heading, accuracy, timestamp
DriverTrackingSession Tracking sessions start/end time, distance, duration, avg speed
DriverStatus Live status is_live, current_session, last_update
RouteAssignment Route-driver assignments route, driver, department, schedule
RouteSchedule Route schedules days, departure/arrival times, effective dates
BusAssignment Bus-driver assignments bus, driver, department, assignment type
Issue Support tickets title, priority, status, assigned_to
Request Service requests request_type, status, assigned_to
🌐 API Modules (22 routers, /api/v1 prefix)
Router Prefix Description
auth /auth Login, register, token refresh
users /users User CRUD
drivers /drivers Driver CRUD
driver_routes /driver-routes Driver-specific route operations (49KB — largest router)
driver_location /driver Real-time GPS tracking
driver_status_v2 /driver-status Enhanced driver status management
buses /buses Bus CRUD
routes /routes Route CRUD
route_schedule_routes /route-schedules Schedule management
enhanced_route_assignment /enhanced-route-assignment Advanced route assignment
trips /trips Trip management
departments /departments Department CRUD
departments_enhanced /departments-enhanced Enhanced department features
department_routes /department-routes Department-route management
department_routes_admin /department-routes-admin Admin department operations (79KB — biggest file)
cities /cities City CRUD
locations /locations Location CRUD
issues /issues Issue tracking
requests /requests Request management
analytics /analytics Data analytics
super_user /super-user Super admin operations (45KB)
user_search /search User search functionality
master (root) Master data endpoints
🔐 Authentication & Security
JWT-based auth: Access tokens (60min) + Refresh tokens (7 days)
Password hashing: bcrypt with 72-byte limit handling
Bearer token: HTTPBearer scheme via dependency injection
Two auth dependencies: get_current_user_id (returns ID) and get_current_user (returns full User object)
User types: Normal, Driver, Admin (with Super User module)
🗄️ Database Configuration
Primary: SQL Server via ODBC Driver 17 (Windows Authentication)
Connection pooling: 20 base + 20 overflow connections
Custom UUID type: Platform-independent UUID (UNIQUEIDENTIFIER on SQL Server, CHAR(32) fallback)
Retry mechanism: 3 attempts with 2-second delays on startup
SQLite fallback: traveltrack.db exists (104KB) for local development
⚠️ Notable Observations & Potential Issues
Excessive debug logging in security.py and dependencies.py — prints secret keys and token payloads to stdout (security risk in production)

Deprecated API usage: datetime.utcnow() is deprecated in Python 3.12+; should use datetime.now(timezone.utc)

Hardcoded secret key: Default "your-secret-key-here-change-in-production" in both config.py and .env — must be changed for production

Very large router files: department_routes_admin.py (79KB), driver_routes.py (49KB), super_user.py (45KB) — these could benefit from being split into smaller modules

No Alembic migrations in use: Despite Alembic being in requirements.txt, migrations are handled via raw SQL scripts in /migrations and /scripts

CORS allows all methods/headers: allow_methods=["*"] and allow_headers=["*"] — could be more restrictive

String-based enums: User types, driver status, etc. use plain strings instead of Python Enums — risk of invalid values

No rate limiting: No protection against brute-force attacks on auth endpoints

Autocommit=True in connect_args: This bypasses SQLAlchemy's transaction management

📊 Project Scale
~22 API routers with ~20+ endpoints each on average
14 database models with full relationship mapping
18 schema modules for request/response validation
Extensive documentation: 15+ markdown files covering API docs, troubleshooting, and implementation guides
This is a mature, feature-rich transportation management backend with real-time GPS tracking, multi-tenant department management, and comprehensive admin cap
