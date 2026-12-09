
-- Master script to create all tables for TravelTrack
-- Date: 2026-04-05
-- Description: Creates all tables with proper schema for SQL Server

-- ============================================
-- Departments Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'departments')
BEGIN
    CREATE TABLE departments (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        name NVARCHAR(255) NOT NULL,
        code NVARCHAR(50) NOT NULL UNIQUE,
        description NVARCHAR(MAX) NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE()
    );
    PRINT 'Table departments created successfully';
END
ELSE
BEGIN
    PRINT 'Table departments already exists';
END

-- ============================================
-- Cities Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'cities')
BEGIN
    CREATE TABLE cities (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        name NVARCHAR(100) NOT NULL,
        taluka NVARCHAR(100) NULL,
        district NVARCHAR(100) NULL,
        pincode NVARCHAR(10) NULL,
        latitude DECIMAL(10, 8) NULL,
        longitude DECIMAL(11, 8) NULL,
        created_date DATETIME DEFAULT GETUTCDATE(),
        updated_date DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_cities_name ON cities(name);
    CREATE INDEX idx_cities_district ON cities(district);

    PRINT 'Table cities created successfully';
END
ELSE
BEGIN
    PRINT 'Table cities already exists';
END

-- ============================================
-- Users Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'users')
BEGIN
    CREATE TABLE users (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        email NVARCHAR(255) NOT NULL UNIQUE,
        password_hash NVARCHAR(255) NOT NULL,
        name NVARCHAR(255) NOT NULL,
        phone NVARCHAR(20) NULL,
        user_type NVARCHAR(20) NOT NULL, -- 'Admin', 'Driver', 'Passenger'
        department_id UNIQUEIDENTIFIER NULL,
        is_active BIT DEFAULT 1,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_users_email ON users(email);
    CREATE INDEX idx_users_type ON users(user_type);
    CREATE INDEX idx_users_department ON users(department_id);

    PRINT 'Table users created successfully';
END
ELSE
BEGIN
    PRINT 'Table users already exists';
END

-- ============================================
-- Drivers Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'drivers')
BEGIN
    CREATE TABLE drivers (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        user_id UNIQUEIDENTIFIER NOT NULL UNIQUE,
        license_number NVARCHAR(50) NOT NULL UNIQUE,
        license_expiry DATE NOT NULL,
        experience_years INT DEFAULT 0,
        current_status NVARCHAR(20) DEFAULT 'offline', -- 'online', 'offline', 'on_trip'
        department_id UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_drivers_user ON drivers(user_id);
    CREATE INDEX idx_drivers_status ON drivers(current_status);
    CREATE INDEX idx_drivers_department ON drivers(department_id);

    PRINT 'Table drivers created successfully';
END
ELSE
BEGIN
    PRINT 'Table drivers already exists';
END

-- ============================================
-- Buses Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'buses')
BEGIN
    CREATE TABLE buses (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        bus_number NVARCHAR(50) NOT NULL UNIQUE,
        route_id UNIQUEIDENTIFIER NULL,
        driver_id UNIQUEIDENTIFIER NULL,
        capacity INT NOT NULL,
        current_status NVARCHAR(20) DEFAULT 'offline', -- 'offline', 'online', 'on_trip'
        department_id UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE(),
        last_maintenance_date DATE NULL
    );

    CREATE INDEX idx_buses_number ON buses(bus_number);
    CREATE INDEX idx_buses_route ON buses(route_id);
    CREATE INDEX idx_buses_driver ON buses(driver_id);
    CREATE INDEX idx_buses_status ON buses(current_status);
    CREATE INDEX idx_buses_department ON buses(department_id);

    PRINT 'Table buses created successfully';
END
ELSE
BEGIN
    PRINT 'Table buses already exists';
END

-- ============================================
-- Routes Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'routes')
BEGIN
    CREATE TABLE routes (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        route_name NVARCHAR(255) NOT NULL,
        route_code NVARCHAR(50) NOT NULL UNIQUE,
        route_type NVARCHAR(20) DEFAULT 'department', -- 'department' or 'custom'
        bus_type NVARCHAR(20) DEFAULT 'Normal', -- 'Normal' or 'Non Stop'

        -- City-based route fields
        from_city_id UNIQUEIDENTIFIER NULL,
        to_city_id UNIQUEIDENTIFIER NULL,
        via_cities NVARCHAR(MAX) NULL, -- JSON array of city IDs

        -- Coordinate fields
        start_latitude DECIMAL(10, 8) NOT NULL,
        start_longitude DECIMAL(11, 8) NOT NULL,
        end_latitude DECIMAL(10, 8) NOT NULL,
        end_longitude DECIMAL(11, 8) NOT NULL,
        waypoints NVARCHAR(MAX) NULL, -- JSON array of waypoints

        -- Route metrics
        total_distance DECIMAL(10, 2) NULL,
        estimated_duration INT NULL,
        status NVARCHAR(20) DEFAULT 'active',

        -- Department and audit fields
        department_id UNIQUEIDENTIFIER NULL,
        created_by UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_routes_from_city ON routes(from_city_id);
    CREATE INDEX idx_routes_to_city ON routes(to_city_id);
    CREATE INDEX idx_routes_department ON routes(department_id);
    CREATE INDEX idx_routes_status ON routes(status);
    CREATE INDEX idx_routes_type ON routes(route_type);
    CREATE INDEX idx_routes_created_by ON routes(created_by);

    PRINT 'Table routes created successfully';
END
ELSE
BEGIN
    PRINT 'Table routes already exists';
END

-- ============================================
-- Route Assignments Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'route_assignments')
BEGIN
    CREATE TABLE route_assignments (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        driver_id UNIQUEIDENTIFIER NOT NULL,
        route_id UNIQUEIDENTIFIER NOT NULL,
        date NVARCHAR(10) NOT NULL, -- Format: YYYY-MM-DD
        start_time DATETIME NOT NULL,
        end_time DATETIME NULL,
        status NVARCHAR(20) DEFAULT 'assigned', -- 'assigned', 'updated', 'completed', 'cancelled'
        assigned_by NVARCHAR(10) DEFAULT 'self', -- 'self' or 'admin'
        assigned_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_route_assignments_driver ON route_assignments(driver_id);
    CREATE INDEX idx_route_assignments_route ON route_assignments(route_id);
    CREATE INDEX idx_route_assignments_date ON route_assignments(date);
    CREATE INDEX idx_route_assignments_status ON route_assignments(status);

    PRINT 'Table route_assignments created successfully';
END
ELSE
BEGIN
    PRINT 'Table route_assignments already exists';
END

-- ============================================
-- Trips Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'trips')
BEGIN
    CREATE TABLE trips (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        bus_id UNIQUEIDENTIFIER NOT NULL,
        driver_id UNIQUEIDENTIFIER NOT NULL,
        route_id UNIQUEIDENTIFIER NOT NULL,
        start_time DATETIME NULL,
        end_time DATETIME NULL,
        status NVARCHAR(20) DEFAULT 'scheduled', -- 'scheduled', 'in_progress', 'completed', 'cancelled'
        total_distance DECIMAL(10, 2) NULL,
        total_duration INT NULL,
        passenger_count INT DEFAULT 0,
        date DATE NOT NULL
    );

    CREATE INDEX idx_trips_bus ON trips(bus_id);
    CREATE INDEX idx_trips_driver ON trips(driver_id);
    CREATE INDEX idx_trips_route ON trips(route_id);
    CREATE INDEX idx_trips_date ON trips(date);
    CREATE INDEX idx_trips_status ON trips(status);

    PRINT 'Table trips created successfully';
END
ELSE
BEGIN
    PRINT 'Table trips already exists';
END

-- ============================================
-- Locations Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'locations')
BEGIN
    CREATE TABLE locations (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        bus_id UNIQUEIDENTIFIER NOT NULL,
        latitude DECIMAL(10, 8) NOT NULL,
        longitude DECIMAL(11, 8) NOT NULL,
        speed DECIMAL(6, 2) NULL,
        heading DECIMAL(6, 2) NULL,
        timestamp DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_locations_bus ON locations(bus_id);
    CREATE INDEX idx_locations_timestamp ON locations(timestamp);

    PRINT 'Table locations created successfully';
END
ELSE
BEGIN
    PRINT 'Table locations already exists';
END

-- ============================================
-- Driver Locations Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_locations')
BEGIN
    CREATE TABLE driver_locations (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        driver_id UNIQUEIDENTIFIER NOT NULL,
        latitude DECIMAL(10, 8) NOT NULL,
        longitude DECIMAL(11, 8) NOT NULL,
        speed DECIMAL(6, 2) NULL,
        heading DECIMAL(6, 2) NULL,
        accuracy DECIMAL(6, 2) NULL,
        timestamp DATETIME DEFAULT GETUTCDATE(),
        created_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_driver_locations_driver ON driver_locations(driver_id);
    CREATE INDEX idx_driver_locations_timestamp ON driver_locations(timestamp);

    PRINT 'Table driver_locations created successfully';
END
ELSE
BEGIN
    PRINT 'Table driver_locations already exists';
END

-- ============================================
-- Driver Status Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_status')
BEGIN
    CREATE TABLE driver_status (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        driver_id UNIQUEIDENTIFIER NOT NULL UNIQUE,
        status NVARCHAR(20) NOT NULL, -- 'online', 'offline', 'on_trip'
        current_trip_id UNIQUEIDENTIFIER NULL,
        last_location_latitude DECIMAL(10, 8) NULL,
        last_location_longitude DECIMAL(11, 8) NULL,
        last_location_time DATETIME NULL,
        updated_at DATETIME DEFAULT GETUTCDATE()
    );

    CREATE INDEX idx_driver_status_driver ON driver_status(driver_id);
    CREATE INDEX idx_driver_status_status ON driver_status(status);

    PRINT 'Table driver_status created successfully';
END
ELSE
BEGIN
    PRINT 'Table driver_status already exists';
END

-- ============================================
-- Driver Tracking Sessions Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_tracking_sessions')
BEGIN
    CREATE TABLE driver_tracking_sessions (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        driver_id UNIQUEIDENTIFIER NOT NULL,
        trip_id UNIQUEIDENTIFIER NULL,
        session_start DATETIME DEFAULT GETUTCDATE(),
        session_end DATETIME NULL,
        total_distance DECIMAL(10, 2) NULL,
        total_duration INT NULL,
        status NVARCHAR(20) DEFAULT 'active' -- 'active', 'completed', 'cancelled'
    );

    CREATE INDEX idx_driver_tracking_sessions_driver ON driver_tracking_sessions(driver_id);
    CREATE INDEX idx_driver_tracking_sessions_trip ON driver_tracking_sessions(trip_id);
    CREATE INDEX idx_driver_tracking_sessions_status ON driver_tracking_sessions(status);

    PRINT 'Table driver_tracking_sessions created successfully';
END
ELSE
BEGIN
    PRINT 'Table driver_tracking_sessions already exists';
END

-- ============================================
-- Issues Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'issues')
BEGIN
    CREATE TABLE issues (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        title NVARCHAR(255) NOT NULL,
        description NVARCHAR(MAX) NULL,
        severity NVARCHAR(20) DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
        status NVARCHAR(20) DEFAULT 'open', -- 'open', 'in_progress', 'resolved', 'closed'
        reported_by UNIQUEIDENTIFIER NULL,
        assigned_to UNIQUEIDENTIFIER NULL,
        bus_id UNIQUEIDENTIFIER NULL,
        route_id UNIQUEIDENTIFIER NULL,
        department_id UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE(),
        resolved_at DATETIME NULL
    );

    CREATE INDEX idx_issues_status ON issues(status);
    CREATE INDEX idx_issues_severity ON issues(severity);
    CREATE INDEX idx_issues_reported_by ON issues(reported_by);
    CREATE INDEX idx_issues_assigned_to ON issues(assigned_to);
    CREATE INDEX idx_issues_bus ON issues(bus_id);
    CREATE INDEX idx_issues_route ON issues(route_id);
    CREATE INDEX idx_issues_department ON issues(department_id);

    PRINT 'Table issues created successfully';
END
ELSE
BEGIN
    PRINT 'Table issues already exists';
END

-- ============================================
-- Requests Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'requests')
BEGIN
    CREATE TABLE requests (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        title NVARCHAR(255) NOT NULL,
        description NVARCHAR(MAX) NULL,
        type NVARCHAR(50) NOT NULL, -- 'route_change', 'schedule_change', 'bus_change', etc.
        status NVARCHAR(20) DEFAULT 'pending', -- 'pending', 'approved', 'rejected'
        requested_by UNIQUEIDENTIFIER NULL,
        approved_by UNIQUEIDENTIFIER NULL,
        bus_id UNIQUEIDENTIFIER NULL,
        route_id UNIQUEIDENTIFIER NULL,
        department_id UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE(),
        approved_at DATETIME NULL,
        rejection_reason NVARCHAR(MAX) NULL
    );

    CREATE INDEX idx_requests_status ON requests(status);
    CREATE INDEX idx_requests_type ON requests(type);
    CREATE INDEX idx_requests_requested_by ON requests(requested_by);
    CREATE INDEX idx_requests_approved_by ON requests(approved_by);
    CREATE INDEX idx_requests_bus ON requests(bus_id);
    CREATE INDEX idx_requests_route ON requests(route_id);
    CREATE INDEX idx_requests_department ON requests(department_id);

    PRINT 'Table requests created successfully';
END
ELSE
BEGIN
    PRINT 'Table requests already exists';
END

-- ============================================
-- Add Foreign Key Constraints
-- ============================================

-- Users foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_users_department')
BEGIN
    ALTER TABLE users ADD CONSTRAINT fk_users_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_users_department created';
END

-- Drivers foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_drivers_user')
BEGIN
    ALTER TABLE drivers ADD CONSTRAINT fk_drivers_user 
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    PRINT 'Foreign key fk_drivers_user created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_drivers_department')
BEGIN
    ALTER TABLE drivers ADD CONSTRAINT fk_drivers_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_drivers_department created';
END

-- Buses foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_buses_route')
BEGIN
    ALTER TABLE buses ADD CONSTRAINT fk_buses_route 
        FOREIGN KEY (route_id) REFERENCES routes(id);
    PRINT 'Foreign key fk_buses_route created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_buses_driver')
BEGIN
    ALTER TABLE buses ADD CONSTRAINT fk_buses_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id);
    PRINT 'Foreign key fk_buses_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_buses_department')
BEGIN
    ALTER TABLE buses ADD CONSTRAINT fk_buses_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_buses_department created';
END

-- Routes foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_routes_from_city')
BEGIN
    ALTER TABLE routes ADD CONSTRAINT fk_routes_from_city 
        FOREIGN KEY (from_city_id) REFERENCES cities(id);
    PRINT 'Foreign key fk_routes_from_city created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_routes_to_city')
BEGIN
    ALTER TABLE routes ADD CONSTRAINT fk_routes_to_city 
        FOREIGN KEY (to_city_id) REFERENCES cities(id);
    PRINT 'Foreign key fk_routes_to_city created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_routes_department')
BEGIN
    ALTER TABLE routes ADD CONSTRAINT fk_routes_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_routes_department created';
END

-- Route Assignments foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_route_assignments_driver')
BEGIN
    ALTER TABLE route_assignments ADD CONSTRAINT fk_route_assignments_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id);
    PRINT 'Foreign key fk_route_assignments_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_route_assignments_route')
BEGIN
    ALTER TABLE route_assignments ADD CONSTRAINT fk_route_assignments_route 
        FOREIGN KEY (route_id) REFERENCES routes(id);
    PRINT 'Foreign key fk_route_assignments_route created';
END

-- Trips foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_trips_bus')
BEGIN
    ALTER TABLE trips ADD CONSTRAINT fk_trips_bus 
        FOREIGN KEY (bus_id) REFERENCES buses(id);
    PRINT 'Foreign key fk_trips_bus created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_trips_driver')
BEGIN
    ALTER TABLE trips ADD CONSTRAINT fk_trips_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id);
    PRINT 'Foreign key fk_trips_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_trips_route')
BEGIN
    ALTER TABLE trips ADD CONSTRAINT fk_trips_route 
        FOREIGN KEY (route_id) REFERENCES routes(id);
    PRINT 'Foreign key fk_trips_route created';
END

-- Locations foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_locations_bus')
BEGIN
    ALTER TABLE locations ADD CONSTRAINT fk_locations_bus 
        FOREIGN KEY (bus_id) REFERENCES buses(id);
    PRINT 'Foreign key fk_locations_bus created';
END

-- Driver Locations foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_driver_locations_driver')
BEGIN
    ALTER TABLE driver_locations ADD CONSTRAINT fk_driver_locations_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id);
    PRINT 'Foreign key fk_driver_locations_driver created';
END

-- Driver Status foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_driver_status_driver')
BEGIN
    ALTER TABLE driver_status ADD CONSTRAINT fk_driver_status_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE;
    PRINT 'Foreign key fk_driver_status_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_driver_status_trip')
BEGIN
    ALTER TABLE driver_status ADD CONSTRAINT fk_driver_status_trip 
        FOREIGN KEY (current_trip_id) REFERENCES trips(id);
    PRINT 'Foreign key fk_driver_status_trip created';
END

-- Driver Tracking Sessions foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_driver_tracking_sessions_driver')
BEGIN
    ALTER TABLE driver_tracking_sessions ADD CONSTRAINT fk_driver_tracking_sessions_driver 
        FOREIGN KEY (driver_id) REFERENCES drivers(id);
    PRINT 'Foreign key fk_driver_tracking_sessions_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_driver_tracking_sessions_trip')
BEGIN
    ALTER TABLE driver_tracking_sessions ADD CONSTRAINT fk_driver_tracking_sessions_trip 
        FOREIGN KEY (trip_id) REFERENCES trips(id);
    PRINT 'Foreign key fk_driver_tracking_sessions_trip created';
END

-- Issues foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_issues_reported_by')
BEGIN
    ALTER TABLE issues ADD CONSTRAINT fk_issues_reported_by 
        FOREIGN KEY (reported_by) REFERENCES users(id);
    PRINT 'Foreign key fk_issues_reported_by created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_issues_assigned_to')
BEGIN
    ALTER TABLE issues ADD CONSTRAINT fk_issues_assigned_to 
        FOREIGN KEY (assigned_to) REFERENCES users(id);
    PRINT 'Foreign key fk_issues_assigned_to created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_issues_bus')
BEGIN
    ALTER TABLE issues ADD CONSTRAINT fk_issues_bus 
        FOREIGN KEY (bus_id) REFERENCES buses(id);
    PRINT 'Foreign key fk_issues_bus created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_issues_route')
BEGIN
    ALTER TABLE issues ADD CONSTRAINT fk_issues_route 
        FOREIGN KEY (route_id) REFERENCES routes(id);
    PRINT 'Foreign key fk_issues_route created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_issues_department')
BEGIN
    ALTER TABLE issues ADD CONSTRAINT fk_issues_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_issues_department created';
END

-- Requests foreign keys
IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_requests_requested_by')
BEGIN
    ALTER TABLE requests ADD CONSTRAINT fk_requests_requested_by 
        FOREIGN KEY (requested_by) REFERENCES users(id);
    PRINT 'Foreign key fk_requests_requested_by created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_requests_approved_by')
BEGIN
    ALTER TABLE requests ADD CONSTRAINT fk_requests_approved_by 
        FOREIGN KEY (approved_by) REFERENCES users(id);
    PRINT 'Foreign key fk_requests_approved_by created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_requests_bus')
BEGIN
    ALTER TABLE requests ADD CONSTRAINT fk_requests_bus 
        FOREIGN KEY (bus_id) REFERENCES buses(id);
    PRINT 'Foreign key fk_requests_bus created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_requests_route')
BEGIN
    ALTER TABLE requests ADD CONSTRAINT fk_requests_route 
        FOREIGN KEY (route_id) REFERENCES routes(id);
    PRINT 'Foreign key fk_requests_route created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_requests_department')
BEGIN
    ALTER TABLE requests ADD CONSTRAINT fk_requests_department 
        FOREIGN KEY (department_id) REFERENCES departments(id);
    PRINT 'Foreign key fk_requests_department created';
END

PRINT '';
PRINT '============================================';
PRINT 'All tables and foreign keys created successfully!';
PRINT '============================================';
