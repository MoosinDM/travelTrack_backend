
-- Migration: Reconstruct routes table to match model and frontend requirements
-- Date: 2026-04-05
-- Description: Drops and recreates routes table with proper schema

-- Drop existing table (WARNING: This will delete all existing route data)
DROP TABLE IF EXISTS routes;

-- Create routes table with proper schema
CREATE TABLE routes (
    id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    route_name NVARCHAR(255) NOT NULL,
    route_code NVARCHAR(50) NOT NULL UNIQUE,
    route_type NVARCHAR(20) DEFAULT 'department',
    bus_type NVARCHAR(20) DEFAULT 'Normal',

    -- City-based route fields
    from_city_id UNIQUEIDENTIFIER NULL,
    to_city_id UNIQUEIDENTIFIER NULL,
    via_cities NVARCHAR(MAX) NULL,

    -- Coordinate fields
    start_latitude DECIMAL(10, 8) NOT NULL,
    start_longitude DECIMAL(11, 8) NOT NULL,
    end_latitude DECIMAL(10, 8) NOT NULL,
    end_longitude DECIMAL(11, 8) NOT NULL,
    waypoints NVARCHAR(MAX) NULL,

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

-- Create indexes for better query performance
CREATE INDEX idx_routes_from_city ON routes(from_city_id);
CREATE INDEX idx_routes_to_city ON routes(to_city_id);
CREATE INDEX idx_routes_department ON routes(department_id);
CREATE INDEX idx_routes_status ON routes(status);
CREATE INDEX idx_routes_type ON routes(route_type);
CREATE INDEX idx_routes_created_by ON routes(created_by);

-- Add foreign key constraints
ALTER TABLE routes ADD CONSTRAINT fk_routes_from_city 
    FOREIGN KEY (from_city_id) REFERENCES cities(id);

ALTER TABLE routes ADD CONSTRAINT fk_routes_to_city 
    FOREIGN KEY (to_city_id) REFERENCES cities(id);

ALTER TABLE routes ADD CONSTRAINT fk_routes_department 
    FOREIGN KEY (department_id) REFERENCES departments(id);

-- Print completion message
PRINT 'Routes table reconstructed successfully';
