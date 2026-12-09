"""
Script to execute the database migration for adding city and route columns.
"""
import pyodbc
from app.core.config import settings

def execute_migration():
    """Execute the migration SQL script"""

    # Parse the database URL to get connection parameters
    # Format: mssql+pyodbc://@localhost/traveltrack_db?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes
    db_url = settings.DATABASE_URL

    # Extract server and database name
    # For trusted connection, we use Windows Authentication
    server = 'localhost'
    database = 'traveltrack_db'

    # Create connection string
    connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

    try:
        # Connect to the database
        print("Connecting to database...")
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print("Executing migration script...")

        # Read the migration SQL file
        with open('migrations/add_city_and_route_columns.sql', 'r') as f:
            sql_script = f.read()

        # Split the script into individual statements
        statements = [stmt.strip() for stmt in sql_script.split('GO') if stmt.strip()]

        # Execute each statement
        for i, statement in enumerate(statements, 1):
            print(f"Executing statement {i}/{len(statements)}...")
            cursor.execute(statement)
            conn.commit()
            print(f"Statement {i} executed successfully.")

        print("
Migration completed successfully!")
        print("
New columns added:")
        print("- cities table: latitude, longitude")
        print("- routes table: from_city_id, to_city_id, via_cities")

    except Exception as e:
        print(f"
Error executing migration: {str(e)}")
        conn.rollback()
        raise
    finally:
        if 'conn' in locals():
            conn.close()
            print("
Database connection closed.")

if __name__ == "__main__":
    execute_migration()
