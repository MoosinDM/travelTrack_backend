"""
Script to initialize driver location tracking tables in SQL Server database
"""
import sys
import os

# Add the parent directory to the path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import text
from app.core.database import engine, Base
from app.models import (
    DriverLocation,
    DriverTrackingSession,
    DriverStatus
)


def create_tables():
    """Create all driver location tracking tables"""
    try:
        print("Creating driver location tracking tables...")

        # Create tables using SQLAlchemy
        Base.metadata.create_all(bind=engine, tables=[
            DriverLocation.__table__,
            DriverTrackingSession.__table__,
            DriverStatus.__table__
        ])

        print("✓ Tables created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating tables: {str(e)}")
        return False


def create_indexes():
    """Create indexes for better query performance"""
    try:
        print("
Creating indexes...")

        with engine.connect() as conn:
            # Indexes for driver_locations table
            indexes = [
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_user_id' AND object_id = OBJECT_ID('driver_locations')) CREATE INDEX idx_driver_locations_user_id ON driver_locations(user_id)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_driver_id' AND object_id = OBJECT_ID('driver_locations')) CREATE INDEX idx_driver_locations_driver_id ON driver_locations(driver_id)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_tracking_session_id' AND object_id = OBJECT_ID('driver_locations')) CREATE INDEX idx_driver_locations_tracking_session_id ON driver_locations(tracking_session_id)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_timestamp' AND object_id = OBJECT_ID('driver_locations')) CREATE INDEX idx_driver_locations_timestamp ON driver_locations(timestamp)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_locations_user_timestamp' AND object_id = OBJECT_ID('driver_locations')) CREATE INDEX idx_driver_locations_user_timestamp ON driver_locations(user_id, timestamp)",

                # Indexes for driver_tracking_sessions table
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_user_id' AND object_id = OBJECT_ID('driver_tracking_sessions')) CREATE INDEX idx_driver_tracking_sessions_user_id ON driver_tracking_sessions(user_id)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_driver_id' AND object_id = OBJECT_ID('driver_tracking_sessions')) CREATE INDEX idx_driver_tracking_sessions_driver_id ON driver_tracking_sessions(driver_id)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_status' AND object_id = OBJECT_ID('driver_tracking_sessions')) CREATE INDEX idx_driver_tracking_sessions_status ON driver_tracking_sessions(status)",
                "IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_driver_tracking_sessions_start_time' AND object_id = OBJECT_ID('driver_tracking_sessions')) CREATE INDEX idx_driver_tracking_sessions_start_time ON driver_tracking_sessions(start_time)"
            ]

            for index_sql in indexes:
                conn.execute(text(index_sql))
                conn.commit()

        print("✓ Indexes created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating indexes: {str(e)}")
        return False


def verify_tables():
    """Verify that tables were created successfully"""
    try:
        print("
Verifying tables...")

        with engine.connect() as conn:
            tables_to_check = [
                'driver_locations',
                'driver_tracking_sessions',
                'driver_status'
            ]

            for table_name in tables_to_check:
                result = conn.execute(text(f"""
                    SELECT COUNT(*) as count 
                    FROM information_schema.tables 
                    WHERE table_name = '{table_name}'
                """))
                count = result.fetchone()[0]
                if count > 0:
                    print(f"  ✓ {table_name} exists")
                else:
                    print(f"  ✗ {table_name} not found")
                    return False

        return True
    except Exception as e:
        print(f"✗ Error verifying tables: {str(e)}")
        return False


def main():
    """Main execution function"""
    print("=" * 60)
    print("Driver Location Tracking - Database Initialization")
    print("=" * 60)

    # Create tables
    if not create_tables():
        print("
✗ Table creation failed. Exiting.")
        sys.exit(1)

    # Create indexes
    if not create_indexes():
        print("
✗ Index creation failed. Exiting.")
        sys.exit(1)

    # Verify tables
    if not verify_tables():
        print("
✗ Table verification failed. Exiting.")
        sys.exit(1)

    print("
" + "=" * 60)
    print("✓ Database initialization completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
