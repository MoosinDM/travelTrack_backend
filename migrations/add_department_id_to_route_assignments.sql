
-- Migration: Add department_id column to route_assignments table
-- This migration supports department-level route assignments
-- Compatible with SQL Server

-- Add department_id column (nullable for backward compatibility)
ALTER TABLE route_assignments 
ADD department_id UNIQUEIDENTIFIER NULL;

-- Make driver_id nullable for department-level assignments
ALTER TABLE route_assignments 
ALTER COLUMN driver_id UNIQUEIDENTIFIER NULL;

-- Create index on department_id for better query performance
CREATE INDEX idx_route_assignments_department_id ON route_assignments(department_id);

-- Add extended property to document the change (SQL Server equivalent of comments)
EXEC sp_addextendedproperty 
    @name=N'MS_Description', 
    @value=N'Optional department ID for department-level route assignments', 
    @level0type=N'SCHEMA', @level0name=N'dbo', 
    @level1type=N'TABLE', @level1name=N'route_assignments', 
    @level2type=N'COLUMN', @level2name=N'department_id';

EXEC sp_addextendedproperty 
    @name=N'MS_Description', 
    @value=N'Optional driver ID (nullable for department-level assignments)', 
    @level0type=N'SCHEMA', @level0name=N'dbo', 
    @level1type=N'TABLE', @level1name=N'route_assignments', 
    @level2type=N'COLUMN', @level2name=N'driver_id';
