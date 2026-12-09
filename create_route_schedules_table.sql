-- Create route_schedules table
-- This table stores departure times for different cities on a route

CREATE TABLE route_schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    route_id UUID NOT NULL,
    driver_id UUID,
    user_id UUID,
    date VARCHAR(10) NOT NULL,  -- Format: YYYY-MM-DD
    departure_times TEXT NOT NULL,  -- JSON array of departure times in HH:MM format
    city_id UUID NOT NULL,
    city_type VARCHAR(20) NOT NULL,  -- "from_city", "to_city", or "via_city"
    status VARCHAR(20) DEFAULT 'active',  -- "active" or "cancelled"
    created_by UUID,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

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
CREATE OR REPLACE FUNCTION update_route_schedules_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_route_schedules_updated_at
    BEFORE UPDATE ON route_schedules
    FOR EACH ROW
    EXECUTE FUNCTION update_route_schedules_updated_at();

-- Add comments to table and columns
COMMENT ON TABLE route_schedules IS 'Stores departure times for different cities on a route';
COMMENT ON COLUMN route_schedules.id IS 'Primary key';
COMMENT ON COLUMN route_schedules.route_id IS 'Foreign key to routes table';
COMMENT ON COLUMN route_schedules.driver_id IS 'Foreign key to drivers table (optional)';
COMMENT ON COLUMN route_schedules.user_id IS 'Foreign key to users table (optional)';
COMMENT ON COLUMN route_schedules.date IS 'Date in YYYY-MM-DD format';
COMMENT ON COLUMN route_schedules.departure_times IS 'JSON array of departure times in HH:MM format';
COMMENT ON COLUMN route_schedules.city_id IS 'Foreign key to cities table';
COMMENT ON COLUMN route_schedules.city_type IS 'Type of city: from_city, to_city, or via_city';
COMMENT ON COLUMN route_schedules.status IS 'Status of the schedule: active or cancelled';
COMMENT ON COLUMN route_schedules.created_by IS 'User ID who created the schedule';
COMMENT ON COLUMN route_schedules.created_at IS 'Timestamp when the schedule was created';
COMMENT ON COLUMN route_schedules.updated_at IS 'Timestamp when the schedule was last updated';
