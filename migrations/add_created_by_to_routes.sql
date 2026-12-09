
-- Add created_by column to routes table
ALTER TABLE routes
ADD created_by UNIQUEIDENTIFIER NULL;
