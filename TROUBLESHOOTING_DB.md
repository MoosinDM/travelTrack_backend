# Database Connection Troubleshooting Guide

## Problem Description

The application is encountering a SQL Server database connection error on startup:

```
pyodbc.Error: ('HY000', "[HY000] [Microsoft][ODBC Driver 17 for SQL Server][SQL Server]The operating system returned error 21(The device is not ready.) to SQL Server during a read at offset 0x00000000118000 in file 'E:\dbTrack\traveltrack_db.mdf'. Additional messages in the SQL Server error log and system event log may provide more detail. This is a severe system-level error condition that threatens database integrity and must be corrected immediately. Complete a full database consistency check (DBCC CHECKDB). This error can be caused by many factors; for more information, see SQL Server Books Online. (823) (SQLExecDirectW)")
```

## Error Analysis

Error code 823 is a critical SQL Server error indicating:
- The operating system encountered a problem while reading the database file
- The database file is located at `E:\dbTrack	raveltrack_db.mdf`
- The error "The device is not ready" indicates that the device (E: drive) might not be connected or accessible

## Solutions

### Solution 1: Check E: Drive Connection

1. Open "My Computer" or "File Explorer"
2. Check if the E: drive is visible and accessible
3. If the E: drive is an external drive (such as a USB drive), ensure it is properly connected
4. If the E: drive is a network drive, ensure the network connection is working

### Solution 2: Check SQL Server Service

1. Open "Services" manager (Win + R, type `services.msc`)
2. Find the "SQL Server (MSSQLSERVER)" service
3. Ensure the service status is "Running"
4. If the service is not running, right-click and select "Start"

Or run the following command to check the service status:
```bash
sc query MSSQLSERVER
```

### Solution 3: Check SQL Server Error Logs

1. Open SQL Server Management Studio (SSMS)
2. Connect to the SQL Server instance
3. Expand the "Management" node
4. Double-click on "SQL Server Logs"
5. Review the "Current" and "Archive" logs for error messages

### Solution 4: Run Database Diagnostic Script

We've provided a database connection diagnostic script `test_db_connection.py` that can help you diagnose the problem:

```bash
python test_db_connection.py
```

This script will:
- Check SQL Server service status
- Test database connection
- Verify database and table existence
- Provide detailed error messages and troubleshooting suggestions

### Solution 5: Move Database Files to Another Location

If the E: drive is not accessible, you may need to:

1. Stop the SQL Server service
2. Copy the database files from the E: drive to another available drive (such as C: or D:)
3. Attach the database files in SQL Server
4. Update the application's database connection string

### Solution 6: Create a New Database

If you cannot recover the original database, you can:

1. Create a new database in SQL Server
2. Run database initialization scripts to create the table structure
3. Update the application's database connection string

## Changes Made to Fix the Issue

### 1. Updated Database Configuration (`app/core/config.py`)
- Removed `UseDeclareFetch=1` and `SQL_ATTR_ACCESS_MODE=READ_ONLY` parameters
- These parameters might have been causing connection issues

### 2. Improved Database Connection (`app/core/database.py`)
- Added connection timeout settings (30 seconds)
- Added connection pool timeout settings
- Optimized connection parameters

### 3. Added Retry Mechanism (`app/main.py`)
- Implemented automatic retry functionality (up to 3 attempts with 2-second intervals)
- Added detailed error logging
- Improved error handling logic

### 4. Created Diagnostic Tool (`test_db_connection.py`)
- Checks SQL Server service status
- Tests database connection
- Verifies database and table existence
- Provides detailed error messages and troubleshooting suggestions

## Prevention Measures

To avoid similar issues in the future:

1. **Regular Backups**: Set up a regular database backup schedule
2. **Monitor Disk Status**: Regularly check the status of storage devices
3. **Use Reliable Storage**: Avoid using unstable storage devices (like USB drives) for production databases
4. **Document Configuration**: Keep records of all database configurations and connection information

## Contact Support

If none of the above solutions resolve the issue, please contact your database administrator or SQL Server support team with the following information:

- Complete error message
- SQL Server error logs
- System event logs
- Database configuration information
- Output from the diagnostic script

## Related Files

- Database configuration: `app/core/config.py`
- Database connection: `app/core/database.py`
- Diagnostic script: `test_db_connection.py`
- SQL Server setup guide: `SQL_SERVER_SETUP.md`
