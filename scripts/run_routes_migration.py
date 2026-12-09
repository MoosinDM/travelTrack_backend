
"""
Script to run the routes table reconstruction migration
This will drop and recreate the routes table with proper schema
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from app.core.config import settings

def run_migration():
    """Execute the migration script"""
    print("Starting routes table reconstruction...")
    print("=" * 60)

    # Read the migration SQL file
    migration_file = Path(__file__).parent.parent / "migrations" / "reconstruct_routes_table.sql"

    if not migration_file.exists():
        print(f"ERROR: Migration file not found: {migration_file}")
        return False

    with open(migration_file, 'r') as f:
        sql_script = f.read()

    print(f"Migration file: {migration_file}")
    print(f"Database: {settings.DATABASE_URL}")
    print()

    # Warning message
    print("⚠️  WARNING: This will DELETE ALL existing route data!")
    print("⚠️  Make sure you have a backup before proceeding!")
    print()

    # Ask for confirmation
    confirm = input("Type 'YES' to confirm migration: ")

    if confirm.upper() != 'YES':
        print("Migration cancelled by user.")
        return False

    print()
    print("Executing migration...")

    try:
        # Create database engine
        engine = create_engine(settings.DATABASE_URL)

        # Execute migration
        with engine.connect() as connection:
            # Execute each statement separately
            statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]

            for i, statement in enumerate(statements, 1):
                try:
                    if statement:
                        connection.execute(text(statement))
                        print(f"✓ Statement {i} executed successfully")
                except Exception as e:
                    print(f"✗ Statement {i} failed: {e}")
                    print(f"  Statement: {statement[:100]}...")
                    raise

        print()
        print("=" * 60)
        print("✓ Migration completed successfully!")
        print("=" * 60)
        return True

    except Exception as e:
        print()
        print("=" * 60)
        print(f"✗ Migration failed: {e}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)
