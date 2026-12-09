
-- Migration script for Super User Module
-- Adds new fields to support department registration, driver approval, and enhanced tracking

-- Add approval_status to drivers table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('drivers') AND name = 'approval_status')
BEGIN
    ALTER TABLE drivers ADD approval_status VARCHAR(20) DEFAULT 'pending'
END
GO

-- Add approved_at to drivers table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('drivers') AND name = 'approved_at')
BEGIN
    ALTER TABLE drivers ADD approved_at DATETIME NULL
END
GO

-- Add approval_notes to drivers table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('drivers') AND name = 'approval_notes')
BEGIN
    ALTER TABLE drivers ADD approval_notes TEXT NULL
END
GO

-- Add city, state, country, postal_code, contact_person, status, notes to departments table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'city')
BEGIN
    ALTER TABLE departments ADD city VARCHAR(100)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'state')
BEGIN
    ALTER TABLE departments ADD state VARCHAR(100)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'country')
BEGIN
    ALTER TABLE departments ADD country VARCHAR(100)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'postal_code')
BEGIN
    ALTER TABLE departments ADD postal_code VARCHAR(20)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'contact_person')
BEGIN
    ALTER TABLE departments ADD contact_person VARCHAR(255)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'status')
BEGIN
    ALTER TABLE departments ADD status VARCHAR(20) DEFAULT 'active'
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('departments') AND name = 'notes')
BEGIN
    ALTER TABLE departments ADD notes TEXT
END
GO

-- Add department_id to users table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('users') AND name = 'department_id')
BEGIN
    ALTER TABLE users ADD department_id UNIQUEIDENTIFIER NULL
    ALTER TABLE users ADD CONSTRAINT FK_users_department FOREIGN KEY (department_id) REFERENCES departments(id)
END
GO

-- Add title, category, department_id, resolution_notes to issues table
IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('issues') AND name = 'title')
BEGIN
    ALTER TABLE issues ADD title VARCHAR(255) NOT NULL DEFAULT 'No Title'
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('issues') AND name = 'category')
BEGIN
    ALTER TABLE issues ADD category VARCHAR(50) NOT NULL DEFAULT 'general'
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('issues') AND name = 'department_id')
BEGIN
    ALTER TABLE issues ADD department_id UNIQUEIDENTIFIER NULL
    ALTER TABLE issues ADD CONSTRAINT FK_issues_department FOREIGN KEY (department_id) REFERENCES departments(id)
END
GO

IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('issues') AND name = 'resolution_notes')
BEGIN
    ALTER TABLE issues ADD resolution_notes TEXT
END
GO

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_drivers_approval_status ON drivers(approval_status)
GO

CREATE INDEX IF NOT EXISTS idx_departments_status ON departments(status)
GO

CREATE INDEX IF NOT EXISTS idx_users_department_id ON users(department_id)
GO

CREATE INDEX IF NOT EXISTS idx_issues_department_id ON issues(department_id)
GO

PRINT 'Super User Module migration completed successfully'
