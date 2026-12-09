# SQL Server Setup Guide

## Prerequisites

1. SQL Server installed on your machine or server
2. ODBC Driver 17 for SQL Server installed
   - Download from: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server

## Installation

### 1. Install pyodbc

```powershell
pip install pyodbc
```

### 2. Create SQL Server Database

Connect to your SQL Server instance and create the databases:

```sql
-- For Development
CREATE DATABASE traveltrack_db;

-- For Testing
CREATE DATABASE traveltrack_test_db;

-- For Production (if needed)
CREATE DATABASE traveltrack_prod_db;
```

## Configuration

### Development Environment (Windows Authentication)

The application is configured to use Windows Authentication by default. No additional configuration is needed.

1. Ensure your Windows user has access to SQL Server
2. The application will automatically connect using Windows Authentication
3. Database name: `traveltrack_db`

### Production Environment (SQL Server Authentication)

For production, update the `.env` file with your SQL Server credentials:

```env
DATABASE_URL=mssql+pyodbc://username:password@server-name/database-name?driver=ODBC+Driver+17+for+SQL+Server
```

Example:
```env
DATABASE_URL=mssql+pyodbc://prod_user:prod_password@prod-server.example.com/traveltrack_db?driver=ODBC+Driver+17+for+SQL+Server
```

## Running the Application

### Development

```powershell
uvicorn app.main:app --reload --port 8001
```

The application will:
- Use Windows Authentication to connect to SQL Server
- Create necessary tables automatically
- Connect to `traveltrack_db` database

### Production

1. Update `.env` file with production SQL Server credentials
2. Ensure SQL Server is accessible from your production server
3. Run the application:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

## Troubleshooting

### Connection Issues

If you encounter connection errors:

1. Verify SQL Server is running
2. Check firewall settings
3. Ensure ODBC Driver 17 is installed
4. Verify your user has permissions to access the database

### Windows Authentication Issues

For Windows Authentication to work:

1. Your Windows user must have SQL Server permissions
2. SQL Server must be configured to accept Windows Authentication
3. Run your terminal/IDE with appropriate permissions

### SQL Server Authentication Issues

For SQL Server Authentication:

1. Verify username and password are correct
2. Ensure the user has necessary database permissions
3. Check that SQL Server Authentication is enabled on the server
