-- SQL Server script to create driver location tracking tables
-- Run this script in SQL Server Management Studio or via sqlcmd

USE traveltrack_db;
GO

-- Create driver_locations table
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_locations')
BEGIN
    CREATE TABLE driver_locations (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        user_id UNIQUEIDENTIFIER NOT NULL,
        driver_id UNIQUEIDENTIFIER NULL,
        tracking_session_id UNIQUEIDENTIFIER NULL,
        latitude DECIMAL(10, 8) NOT NULL,
        longitude DECIMAL(11, 8) NOT NULL,
        altitude DECIMAL(10, 2) NULL,
        speed DECIMAL(6, 2) NULL,
        heading DECIMAL(5, 2) NULL,
        accuracy DECIMAL(8, 2) NULL,
        timestamp DATETIME NOT NULL,
        created_at DATETIME DEFAULT GETDATE(),
        queued_at DATETIME NULL,
        retry_count INT DEFAULT 0,

        -- Foreign keys
        CONSTRAINT fk_driver_locations_user FOREIGN KEY (user_id) REFERENCES users(id),
        CONSTRAINT fk_driver_locations_driver FOREIGN KEY (driver_id) REFERENCES drivers(id),
        CONSTRAINT fk_driver_locations_session FOREIGN KEY (tracking_session_id) REFERENCES driver_tracking_sessions(id)
    );

    PRINT '✓ driver_locations table created';
END
ELSE
BEGIN
    PRINT '✓ driver_locations table already exists';
END
GO

-- Create indexes for driver_locations
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_user_id' AND object_id = OBJECT_ID('driver_locations'))
    CREATE INDEX idx_driver_locations_user_id ON driver_locations(user_id);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_driver_id' AND object_id = OBJECT_ID('driver_locations'))
    CREATE INDEX idx_driver_locations_driver_id ON driver_locations(driver_id);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_tracking_session_id' AND object_id = OBJECT_ID('driver_locations'))
    CREATE INDEX idx_driver_locations_tracking_session_id ON driver_locations(tracking_session_id);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_timestamp' AND object_id = OBJECT_ID('driver_locations'))
    CREATE INDEX idx_driver_locations_timestamp ON driver_locations(timestamp);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_user_timestamp' AND object_id = OBJECT_ID('driver_locations'))
    CREATE INDEX idx_driver_locations_user_timestamp ON driver_locations(user_id, timestamp);
GO

PRINT '✓ driver_locations indexes created';
GO

-- Create driver_tracking_sessions table
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_tracking_sessions')
BEGIN
    CREATE TABLE driver_tracking_sessions (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        user_id UNIQUEIDENTIFIER NOT NULL,
        driver_id UNIQUEIDENTIFIER NOT NULL,
        vehicle_id UNIQUEIDENTIFIER NULL,
        route_id UNIQUEIDENTIFIER NULL,
        start_time DATETIME NOT NULL,
        end_time DATETIME NULL,
        status VARCHAR(20) NOT NULL DEFAULT 'active',
        total_distance DECIMAL(10, 2) NULL,
        total_duration INT NULL,
        average_speed DECIMAL(6, 2) NULL,
        location_count INT DEFAULT 0,
        notes NVARCHAR(MAX) NULL,
        end_reason VARCHAR(50) NULL,
        created_at DATETIME DEFAULT GETDATE(),
        updated_at DATETIME DEFAULT GETDATE(),

        -- Foreign keys
        CONSTRAINT fk_driver_tracking_sessions_user FOREIGN KEY (user_id) REFERENCES users(id),
        CONSTRAINT fk_driver_tracking_sessions_driver FOREIGN KEY (driver_id) REFERENCES drivers(id)
    );

    PRINT '✓ driver_tracking_sessions table created';
END
ELSE
BEGIN
    PRINT '✓ driver_tracking_sessions table already exists';
END
GO

-- Create indexes for driver_tracking_sessions
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_user_id' AND object_id = OBJECT_ID('driver_tracking_sessions'))
    CREATE INDEX idx_driver_tracking_sessions_user_id ON driver_tracking_sessions(user_id);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_driver_id' AND object_id = OBJECT_ID('driver_tracking_sessions'))
    CREATE INDEX idx_driver_tracking_sessions_driver_id ON driver_tracking_sessions(driver_id);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_status' AND object_id = OBJECT_ID('driver_tracking_sessions'))
    CREATE INDEX idx_driver_tracking_sessions_status ON driver_tracking_sessions(status);
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_start_time' AND object_id = OBJECT_ID('driver_tracking_sessions'))
    CREATE INDEX idx_driver_tracking_sessions_start_time ON driver_tracking_sessions(start_time);
GO

PRINT '✓ driver_tracking_sessions indexes created';
GO

-- Create driver_status table
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'driver_status')
BEGIN
    CREATE TABLE driver_status (
        user_id UNIQUEIDENTIFIER PRIMARY KEY,
        driver_id UNIQUEIDENTIFIER NOT NULL,
        is_live BIT DEFAULT 0,
        current_session_id UNIQUEIDENTIFIER NULL,
        last_location_id UNIQUEIDENTIFIER NULL,
        last_update DATETIME NULL,

        -- Foreign keys
        CONSTRAINT fk_driver_status_user FOREIGN KEY (user_id) REFERENCES users(id),
        CONSTRAINT fk_driver_status_driver FOREIGN KEY (driver_id) REFERENCES drivers(id),
        CONSTRAINT fk_driver_status_session FOREIGN KEY (current_session_id) REFERENCES driver_tracking_sessions(id),
        CONSTRAINT fk_driver_status_location FOREIGN KEY (last_location_id) REFERENCES driver_locations(id)
    );

    PRINT '✓ driver_status table created';
END
ELSE
BEGIN
    PRINT '✓ driver_status table already exists';
END
GO

PRINT '';
PRINT '==========================================';
PRINT 'Driver location tracking tables created successfully!';
PRINT '==========================================';
