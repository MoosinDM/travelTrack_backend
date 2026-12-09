
-- Create bus_assignments table for SQL Server
-- This table tracks bus assignments to drivers with date ranges

-- ============================================
-- Create bus_assignments Table
-- ============================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'bus_assignments')
BEGIN
    CREATE TABLE bus_assignments (
        id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
        driver_id UNIQUEIDENTIFIER NOT NULL,
        bus_id UNIQUEIDENTIFIER NOT NULL,
        department_id UNIQUEIDENTIFIER NOT NULL,
        start_date DATE NOT NULL,
        end_date DATE NULL,  -- NULL means indefinite assignment
        status NVARCHAR(20) DEFAULT 'active',  -- 'active', 'expired', 'cancelled'
        notes NVARCHAR(MAX) NULL,
        assigned_by UNIQUEIDENTIFIER NULL,
        created_at DATETIME DEFAULT GETUTCDATE(),
        updated_at DATETIME DEFAULT GETUTCDATE(),
        cancelled_at DATETIME NULL,
        cancelled_by UNIQUEIDENTIFIER NULL,
        cancel_reason NVARCHAR(MAX) NULL
    );

    -- Create indexes for better query performance
    CREATE INDEX idx_bus_assignments_driver_id ON bus_assignments(driver_id);
    CREATE INDEX idx_bus_assignments_bus_id ON bus_assignments(bus_id);
    CREATE INDEX idx_bus_assignments_department_id ON bus_assignments(department_id);
    CREATE INDEX idx_bus_assignments_dates ON bus_assignments(start_date, end_date);
    CREATE INDEX idx_bus_assignments_status ON bus_assignments(status);
    CREATE INDEX idx_bus_assignments_driver_date ON bus_assignments(driver_id, start_date, end_date);

    PRINT 'Table bus_assignments created successfully';
END
ELSE
BEGIN
    PRINT 'Table bus_assignments already exists';
END

-- ============================================
-- Add Foreign Key Constraints
-- ============================================

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_bus_assignments_driver')
BEGIN
    ALTER TABLE bus_assignments ADD CONSTRAINT fk_bus_assignments_driver
        FOREIGN KEY (driver_id)
        REFERENCES drivers(id)
        ON DELETE CASCADE;
    PRINT 'Foreign key fk_bus_assignments_driver created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_bus_assignments_bus')
BEGIN
    ALTER TABLE bus_assignments ADD CONSTRAINT fk_bus_assignments_bus
        FOREIGN KEY (bus_id)
        REFERENCES buses(id)
        ON DELETE CASCADE;
    PRINT 'Foreign key fk_bus_assignments_bus created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_bus_assignments_department')
BEGIN
    ALTER TABLE bus_assignments ADD CONSTRAINT fk_bus_assignments_department
        FOREIGN KEY (department_id)
        REFERENCES departments(id)
        ON DELETE CASCADE;
    PRINT 'Foreign key fk_bus_assignments_department created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_bus_assignments_assigned_by')
BEGIN
    ALTER TABLE bus_assignments ADD CONSTRAINT fk_bus_assignments_assigned_by
        FOREIGN KEY (assigned_by)
        REFERENCES users(id)
        ON DELETE NO ACTION;
    PRINT 'Foreign key fk_bus_assignments_assigned_by created';
END

IF NOT EXISTS (SELECT * FROM sys.foreign_keys WHERE name = 'fk_bus_assignments_cancelled_by')
BEGIN
    ALTER TABLE bus_assignments ADD CONSTRAINT fk_bus_assignments_cancelled_by
        FOREIGN KEY (cancelled_by)
        REFERENCES users(id)
        ON DELETE NO ACTION;
    PRINT 'Foreign key fk_bus_assignments_cancelled_by created';
END

-- ============================================
-- Create Trigger for updated_at
-- ============================================

IF NOT EXISTS (SELECT * FROM sys.triggers WHERE name = 'tr_bus_assignments_updated_at')
BEGIN
    EXEC('
    CREATE TRIGGER tr_bus_assignments_updated_at
    ON bus_assignments
    AFTER UPDATE
    AS
    BEGIN
        SET NOCOUNT ON;
        UPDATE bus_assignments
        SET updated_at = GETUTCDATE()
        WHERE id IN (SELECT id FROM inserted);
    END
    ');
    PRINT 'Trigger tr_bus_assignments_updated_at created';
END
ELSE
BEGIN
    PRINT 'Trigger tr_bus_assignments_updated_at already exists';
END
