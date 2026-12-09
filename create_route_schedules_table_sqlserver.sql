-- Create route_schedules table
-- This table stores departure times for different cities on a route
-- Compatible with SQL Server

CREATE TABLE route_schedules (
    id UNIQUEIDENTIFIER DEFAULT NEWID() PRIMARY KEY,
    route_id UNIQUEIDENTIFIER NOT NULL,
    driver_id UNIQUEIDENTIFIER NULL,
    user_id UNIQUEIDENTIFIER NULL,
    date VARCHAR(10) NOT NULL,  -- Format: YYYY-MM-DD
    departure_times NVARCHAR(MAX) NOT NULL,  -- JSON array of departure times in HH:MM format
    city_id UNIQUEIDENTIFIER NOT NULL,
    city_type VARCHAR(20) NOT NULL,  -- "from_city", "to_city", or "via_city"
    status VARCHAR(20) DEFAULT 'active',  -- "active" or "cancelled"
    created_by UNIQUEIDENTIFIER NULL,
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE(),

    -- Foreign key constraints
    CONSTRAINT fk_route_schedules_route 
        FOREIGN KEY (route_id) 
        REFERENCES routes(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_route_schedules_driver 
        FOREIGN KEY (driver_id) 
        REFERENCES drivers(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_route_schedules_user 
        FOREIGN KEY (user_id) 
        REFERENCES users(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_route_schedules_city 
        FOREIGN KEY (city_id) 
        REFERENCES cities(id)
        ON DELETE CASCADE
);

-- Create indexes for better query performance
CREATE INDEX idx_route_schedules_route_id ON route_schedules(route_id);
CREATE INDEX idx_route_schedules_driver_id ON route_schedules(driver_id);
CREATE INDEX idx_route_schedules_user_id ON route_schedules(user_id);
CREATE INDEX idx_route_schedules_date ON route_schedules(date);
CREATE INDEX idx_route_schedules_city_id ON route_schedules(city_id);
CREATE INDEX idx_route_schedules_city_type ON route_schedules(city_type);
CREATE INDEX idx_route_schedules_route_date ON route_schedules(route_id, date);
CREATE INDEX idx_route_schedules_driver_date ON route_schedules(driver_id, date);

-- Create trigger to automatically update updated_at timestamp
CREATE TRIGGER trigger_update_route_schedules_updated_at
ON route_schedules
AFTER UPDATE
AS
BEGIN
    UPDATE route_schedules
    SET updated_at = GETDATE()
    FROM inserted i
    WHERE route_schedules.id = i.id;
END;
