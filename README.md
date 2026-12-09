<<<<<<< HEAD
# travelTrack_backend
=======
# TravelTrack Backend

A comprehensive bus tracking and management system backend built with FastAPI.

## Features

- Real-time bus tracking
- Route planning and management
- Driver hours tracking
- Departmental bus fleet management
- User and issue management
- Analytics and reporting
- Role-based access control (RBAC)
- JWT authentication

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt

## Project Structure

```
travelTrack_backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── driver.py
│   │   ├── bus.py
│   │   ├── location.py
│   │   ├── route.py
│   │   ├── trip.py
│   │   ├── department.py
│   │   ├── issue.py
│   │   └── request.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── driver.py
│   │   ├── bus.py
│   │   ├── location.py
│   │   ├── route.py
│   │   ├── trip.py
│   │   ├── department.py
│   │   ├── issue.py
│   │   ├── request.py
│   │   └── auth.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── drivers.py
│   │   ├── buses.py
│   │   ├── locations.py
│   │   ├── routes.py
│   │   ├── trips.py
│   │   ├── departments.py
│   │   ├── issues.py
│   │   ├── requests.py
│   │   └── analytics.py
│   └── services/
│       ├── __init__.py
│       └── security.py
├── requirements.txt
├── .env
└── README.md
```

## Installation

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd travelTrack_backend
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Set up environment variables:
   - Copy `.env` file and update the configuration values:
     ```bash
     cp .env.example .env
     ```

6. Set up the database:
   - Create a PostgreSQL database
   - Update the `DATABASE_URL` in `.env` file
   - Run migrations:
     ```bash
     alembic upgrade head
     ```

## Running the Application

Start the development server:

Activate the virtual environment and run:
PS D:\MK\fe_travelTrack\backend_TravelTrack> & d:\MK\fe_travelTrack\backend_TravelTrack\venv\Scripts\Activate.ps1

```bash
uvicorn app.main:app --reload

uvicorn app.main:app --reload --port 8001

uvicorn app.main:app --host 0.0.0.0 --reload --port 8001

```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, you can access:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication

- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `POST /api/v1/auth/refresh-token` - Refresh access token
- `POST /api/v1/auth/forgot-password` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password
- `POST /api/v1/auth/verify-email` - Verify email address

### Users

- `GET /api/v1/users` - Get all users
- `GET /api/v1/users/:id` - Get user by ID
- `GET /api/v1/users/me` - Get current user
- `PUT /api/v1/users/:id` - Update user
- `DELETE /api/v1/users/:id` - Delete user
- `GET /api/v1/users/stats` - Get user statistics
- `GET /api/v1/users/growth` - Get user growth metrics

### Drivers

- `GET /api/v1/drivers` - Get all drivers
- `GET /api/v1/drivers/:id` - Get driver by ID
- `PUT /api/v1/drivers/:id/status` - Update driver status
- `GET /api/v1/drivers/:id/working-hours` - Get driver working hours
- `GET /api/v1/drivers/:id/location` - Get driver location
- `PUT /api/v1/drivers/:id/location` - Update driver location
- `GET /api/v1/drivers/:id/trips` - Get driver trips

### Driver Routes

- `GET /api/v1/drivers/:driverId/route` - Get driver's route for a specific date
- `GET /api/v1/drivers/:driverId/available-routes` - Get available routes for self-assignment
- `POST /api/v1/drivers/:driverId/assign-route` - Assign a route to a driver (self-assignment)
- `PUT /api/v1/drivers/:driverId/route` - Update a driver's route assignment
- `GET /api/v1/drivers/:driverId/profile` - Get driver profile and type

### Buses

- `GET /api/v1/buses` - Get all buses
- `GET /api/v1/buses/:id` - Get bus by ID
- `POST /api/v1/buses` - Create a new bus
- `PUT /api/v1/buses/:id` - Update bus
- `DELETE /api/v1/buses/:id` - Delete bus
- `GET /api/v1/buses/department/:departmentId` - Get buses by department
- `GET /api/v1/buses/status/live` - Get live buses
- `GET /api/v1/buses/status/offline` - Get offline buses
- `PUT /api/v1/buses/:id/status` - Update bus status
- `PUT /api/v1/buses/:id/assign-driver` - Assign driver to bus

### Locations

- `POST /api/v1/locations` - Create a new location
- `GET /api/v1/locations/bus/:busId` - Get bus locations
- `GET /api/v1/locations/bus/:busId/latest` - Get latest bus location
- `GET /api/v1/locations/bus/:busId/history` - Get bus location history
- `GET /api/v1/locations/nearby` - Get nearby locations

### Routes

- `GET /api/v1/routes` - Get all routes
- `GET /api/v1/routes/:id` - Get route by ID
- `POST /api/v1/routes` - Create a new route
- `PUT /api/v1/routes/:id` - Update route
- `DELETE /api/v1/routes/:id` - Delete route
- `GET /api/v1/routes/department/:departmentId` - Get routes by department
- `GET /api/v1/routes/:id/buses` - Get buses on route

### Trips

- `GET /api/v1/trips` - Get all trips
- `GET /api/v1/trips/:id` - Get trip by ID
- `POST /api/v1/trips` - Create a new trip
- `PUT /api/v1/trips/:id` - Update trip
- `GET /api/v1/trips/bus/:busId` - Get trips by bus
- `GET /api/v1/trips/driver/:driverId` - Get trips by driver
- `GET /api/v1/trips/date/:date` - Get trips by date
- `GET /api/v1/trips/yesterday/running` - Get yesterday's running trips
- `GET /api/v1/trips/yesterday/not-running` - Get yesterday's not running trips
- `PUT /api/v1/trips/:id/status` - Update trip status

### Departments

- `GET /api/v1/departments` - Get all departments
- `GET /api/v1/departments/:id` - Get department by ID
- `POST /api/v1/departments` - Create a new department
- `PUT /api/v1/departments/:id` - Update department
- `DELETE /api/v1/departments/:id` - Delete department
- `GET /api/v1/departments/:id/buses` - Get department buses
- `GET /api/v1/departments/:id/drivers` - Get department drivers
- `GET /api/v1/departments/:id/stats` - Get department statistics

### Issues

- `GET /api/v1/issues` - Get all issues
- `GET /api/v1/issues/:id` - Get issue by ID
- `POST /api/v1/issues` - Create a new issue
- `PUT /api/v1/issues/:id` - Update issue
- `DELETE /api/v1/issues/:id` - Delete issue
- `GET /api/v1/issues/user/:userId` - Get issues by user
- `GET /api/v1/issues/pending` - Get pending issues
- `GET /api/v1/issues/resolved` - Get resolved issues
- `PUT /api/v1/issues/:id/status` - Update issue status
- `PUT /api/v1/issues/:id/assign` - Assign issue to user

### Requests

- `GET /api/v1/requests` - Get all requests
- `GET /api/v1/requests/:id` - Get request by ID
- `POST /api/v1/requests` - Create a new request
- `PUT /api/v1/requests/:id` - Update request
- `DELETE /api/v1/requests/:id` - Delete request
- `GET /api/v1/requests/user/:userId` - Get requests by user
- `GET /api/v1/requests/pending` - Get pending requests
- `GET /api/v1/requests/approved` - Get approved requests
- `GET /api/v1/requests/rejected` - Get rejected requests
- `PUT /api/v1/requests/:id/status` - Update request status
- `PUT /api/v1/requests/:id/approve` - Approve request
- `PUT /api/v1/requests/:id/reject` - Reject request

### Analytics

- `GET /api/v1/analytics/users` - Get user analytics
- `GET /api/v1/analytics/drivers` - Get driver analytics
- `GET /api/v1/analytics/buses` - Get bus analytics
- `GET /api/v1/analytics/trips` - Get trip analytics
- `GET /api/v1/analytics/departments` - Get department analytics
- `GET /api/v1/analytics/historical` - Get historical analytics
- `GET /api/v1/reports/daily` - Get daily report
- `GET /api/v1/reports/weekly` - Get weekly report
- `GET /api/v1/reports/monthly` - Get monthly report

## Security

- JWT-based authentication
- Role-based access control (RBAC)
- Password hashing with bcrypt
- CORS support
- Rate limiting
- Input validation

## User Roles

1. **Normal User** - Regular passengers
2. **Driver** - Bus drivers with live tracking
3. **Departmental Admin** - Manage department buses
4. **Super Admin** - Platform-wide management

## License

[Your License Here]
>>>>>>> f9b7c4c (Initial commit - TravelTrack FastAPI Backend)
