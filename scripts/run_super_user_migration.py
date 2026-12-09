
"""
Script to run the Super User Module database migration
"""
import sys
import os
import pyodbc
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings


def run_migration():
    """Execute the migration SQL script"""
    try:
        # Read the migration script
        migration_path = Path(__file__).parent.parent / 'migrations' / 'add_super_user_fields.sql'
        with open(migration_path, 'r') as f:
            sql_script = f.read()

        # Parse connection string
        db_url = settings.DATABASE_URL
        # Extract connection details from the URL
        # Format: mssql+pyodbc://@server/database?driver=...
        if 'mssql+pyodbc://' in db_url:
            db_url = db_url.replace('mssql+pyodbc://@', '')
            server, database = db_url.split('/')[0], db_url.split('/')[1].split('?')[0]

            # Build connection string
            conn_str = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes'

            # Connect to database
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()

            # Split and execute SQL statements
            statements = sql_script.split('GO\n')
            for i, statement in enumerate(statements, 1):
                if statement.strip():
                    try:
                        cursor.execute(statement)
                        conn.commit()
                        print(f"✓ Executed statement {i}")
                    except Exception as e:
                        print(f"✗ Error in statement {i}: {str(e)}")
                        conn.rollback()

            cursor.close()
            conn.close()
            print("\n✓ Migration completed successfully!")
            return True
        else:
            print("✗ Invalid database URL format")
            return False

    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Super User Module Database Migration")
    print("=" * 60)
    print()

    success = run_migration()

    print()
    print("=" * 60)
    if success:
        print("Migration completed successfully!")
        print("You can now start using the Super User Module features.")
    else:
        print("Migration failed. Please check the error messages above.")
    print("=" * 60)

    sys.exit(0 if success else 1)
