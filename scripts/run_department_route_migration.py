
"""
Script to run the department route assignment migration
This script adds department_id support to route_assignments table
"""

import sys
import os

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import engine, Base
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_migration():
    """Run the migration to add department_id to route_assignments table for SQL Server"""
    try:
        with engine.connect() as conn:
            # Check if department_id column already exists (SQL Server)
            result = conn.execute(text("""
                SELECT COUNT(*) as count 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = 'route_assignments' 
                AND COLUMN_NAME = 'department_id'
            """))
            column_exists = result.fetchone()[0] > 0

            if column_exists:
                logger.info("department_id column already exists in route_assignments table")
                return

            # Add department_id column
            logger.info("Adding department_id column to route_assignments table...")
            conn.execute(text("""
                ALTER TABLE route_assignments 
                ADD department_id UNIQUEIDENTIFIER NULL
            """))

            # Make driver_id nullable for department-level assignments
            logger.info("Making driver_id nullable...")
            conn.execute(text("""
                ALTER TABLE route_assignments 
                ALTER COLUMN driver_id UNIQUEIDENTIFIER NULL
            """))

            # Create index
            logger.info("Creating index on department_id...")
            conn.execute(text("""
                CREATE INDEX idx_route_assignments_department_id 
                ON route_assignments(department_id)
            """))

            # Add extended properties for documentation
            logger.info("Adding extended properties for documentation...")
            try:
                conn.execute(text("""
                    EXEC sp_addextendedproperty 
                        @name=N'MS_Description', 
                        @value=N'Optional department ID for department-level route assignments', 
                        @level0type=N'SCHEMA', @level0name=N'dbo', 
                        @level1type=N'TABLE', @level1name=N'route_assignments', 
                        @level2type=N'COLUMN', @level2name=N'department_id'
                """))

                conn.execute(text("""
                    EXEC sp_addextendedproperty 
                        @name=N'MS_Description', 
                        @value=N'Optional driver ID (nullable for department-level assignments)', 
                        @level0type=N'SCHEMA', @level0name=N'dbo', 
                        @level1type=N'TABLE', @level1name=N'route_assignments', 
                        @level2type=N'COLUMN', @level2name=N'driver_id'
                """))
            except Exception as e:
                logger.warning(f"Could not add extended properties: {str(e)}")

            conn.commit()
            logger.info("Migration completed successfully!")

    except Exception as e:
        logger.error(f"Migration failed: {str(e)}")
        raise


if __name__ == "__main__":
    logger.info("Starting department route assignment migration...")
    run_migration()
    logger.info("Migration process completed!")
