-- Add indexes for driver location tables
-- These indexes improve query performance for location-based operations

-- Indexes for driver_locations table
CREATE INDEX IF NOT EXISTS idx_driver_locations_user_id ON driver_locations(user_id);
CREATE INDEX IF NOT EXISTS idx_driver_locations_driver_id ON driver_locations(driver_id);
CREATE INDEX IF NOT EXISTS idx_driver_locations_tracking_session_id ON driver_locations(tracking_session_id);
CREATE INDEX IF NOT EXISTS idx_driver_locations_timestamp ON driver_locations(timestamp);
CREATE INDEX IF NOT EXISTS idx_driver_locations_user_timestamp ON driver_locations(user_id, timestamp);

-- Indexes for driver_tracking_sessions table
CREATE INDEX IF NOT EXISTS idx_driver_tracking_sessions_user_id ON driver_tracking_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_driver_tracking_sessions_driver_id ON driver_tracking_sessions(driver_id);
CREATE INDEX IF NOT EXISTS idx_driver_tracking_sessions_status ON driver_tracking_sessions(status);
CREATE INDEX IF NOT EXISTS idx_driver_tracking_sessions_start_time ON driver_tracking_sessions(start_time);

-- Note: driver_status table uses user_id as primary key, which is automatically indexed
