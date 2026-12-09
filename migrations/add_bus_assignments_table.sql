
-- Create bus_assignments table
-- This table tracks bus assignments to drivers with date ranges

CREATE TABLE IF NOT EXISTS bus_assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    driver_id UUID NOT NULL,
    bus_id UUID NOT NULL,
    department_id UUID NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,  -- NULL means indefinite assignment
    status VARCHAR(20) DEFAULT 'active',  -- 'active', 'expired', 'cancelled'
    notes TEXT,
    assigned_by UUID,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cancelled_at TIMESTAMP,
    cancelled_by UUID,
    cancel_reason TEXT,

    -- Foreign key constraints
    CONSTRAINT fk_bus_assignments_driver
        FOREIGN KEY (driver_id)
        REFERENCES drivers(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_bus_assignments_bus
        FOREIGN KEY (bus_id)
        REFERENCES buses(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_bus_assignments_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_bus_assignments_assigned_by
        FOREIGN KEY (assigned_by)
        REFERENCES users(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_bus_assignments_cancelled_by
        FOREIGN KEY (cancelled_by)
        REFERENCES users(id)
        ON DELETE SET NULL
);

-- Create indexes for better query performance
CREATE INDEX idx_bus_assignments_driver_id ON bus_assignments(driver_id);
CREATE INDEX idx_bus_assignments_bus_id ON bus_assignments(bus_id);
CREATE INDEX idx_bus_assignments_department_id ON bus_assignments(department_id);
CREATE INDEX idx_bus_assignments_dates ON bus_assignments(start_date, end_date);
CREATE INDEX idx_bus_assignments_status ON bus_assignments(status);
CREATE INDEX idx_bus_assignments_driver_date ON bus_assignments(driver_id, start_date, end_date);

-- Add comments to table and columns
COMMENT ON TABLE bus_assignments IS 'Tracks bus assignments to drivers with date ranges';
COMMENT ON COLUMN bus_assignments.id IS 'Primary key';
COMMENT ON COLUMN bus_assignments.driver_id IS 'Foreign key to drivers table';
COMMENT ON COLUMN bus_assignments.bus_id IS 'Foreign key to buses table';
COMMENT ON COLUMN bus_assignments.department_id IS 'Foreign key to departments table';
COMMENT ON COLUMN bus_assignments.start_date IS 'Start date of bus assignment';
COMMENT ON COLUMN bus_assignments.end_date IS 'End date of bus assignment (NULL means indefinite)';
COMMENT ON COLUMN bus_assignments.status IS 'Status of assignment: active, expired, cancelled';
COMMENT ON COLUMN bus_assignments.notes IS 'Additional notes about the assignment';
COMMENT ON COLUMN bus_assignments.assigned_by IS 'User ID who created the assignment';
COMMENT ON COLUMN bus_assignments.created_at IS 'Timestamp when assignment was created';
COMMENT ON COLUMN bus_assignments.updated_at IS 'Timestamp when assignment was last updated';
COMMENT ON COLUMN bus_assignments.cancelled_at IS 'Timestamp when assignment was cancelled';
COMMENT ON COLUMN bus_assignments.cancelled_by IS 'User ID who cancelled the assignment';
COMMENT ON COLUMN bus_assignments.cancel_reason IS 'Reason for cancellation';

-- Create trigger to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_bus_assignments_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_bus_assignments_updated_at
    BEFORE UPDATE ON bus_assignments
    FOR EACH ROW
    EXECUTE FUNCTION update_bus_assignments_updated_at();
