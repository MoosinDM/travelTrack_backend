from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from .core.database import Base, engine
import logging
import sys
from .core.config import settings


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
from .models import (
    User, Driver, Bus, Location, Route, Trip,
    Department, Issue, Request, DriverLocation,
    DriverTrackingSession, DriverStatus, RouteAssignment, RouteSchedule, BusAssignment
)
from .routers import (
    auth, users, drivers, buses, locations,
    routes, trips, departments, departments_enhanced, issues, requests, analytics, driver_location, driver_routes, cities, route_schedule_routes, enhanced_route_assignment, super_user, department_routes, department_routes_admin, driver_status_v2, user_search
)
from app.routers import master

# Create database tables with error handling
def create_database_tables():
    """Create database tables with retry mechanism"""
    import time
    from sqlalchemy.exc import OperationalError, DBAPIError

    max_retries = 3
    retry_delay = 2  # seconds

    for attempt in range(max_retries):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables created successfully")
            return
        except (OperationalError, DBAPIError) as e:
            if attempt < max_retries - 1:
                logger.warning(f"Database connection attempt {attempt + 1} failed. Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            else:
                logger.error(f"Failed to connect to database after {max_retries} attempts: {str(e)}")
                raise

create_database_tables()

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A comprehensive bus tracking and management system",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error on {request.url.path}: {exc.body}")
    logger.error(f"Validation errors: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors()
            }
        }
    )

# Include routers
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_PREFIX}/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix=f"{settings.API_V1_PREFIX}/users",
    tags=["Users"]
)

app.include_router(
    driver_routes.router,
    prefix=f"{settings.API_V1_PREFIX}/driver-routes",
    tags=["Driver Routes"]
)

app.include_router(
    drivers.router,
    prefix=f"{settings.API_V1_PREFIX}/drivers",
    tags=["Drivers"]
)

app.include_router(
    driver_location.router,
    prefix=f"{settings.API_V1_PREFIX}/driver",
    tags=["Driver Location"]
)

app.include_router(
    driver_status_v2.router,
    prefix=f"{settings.API_V1_PREFIX}/driver-status",
    tags=["Driver Status V2"]
)

app.include_router(
    buses.router,
    prefix=f"{settings.API_V1_PREFIX}/buses",
    tags=["Buses"]
)

app.include_router(
    locations.router,
    prefix=f"{settings.API_V1_PREFIX}/locations",
    tags=["Locations"]
)

app.include_router(
    cities.router,
    prefix=f"{settings.API_V1_PREFIX}/cities",
    tags=["Cities"]
)

app.include_router(
    routes.router,
    prefix=f"{settings.API_V1_PREFIX}/routes",
    tags=["Routes"]
)

app.include_router(
    route_schedule_routes.router,
    prefix=f"{settings.API_V1_PREFIX}/route-schedules",
    tags=["Route Schedules"]
)

app.include_router(
    enhanced_route_assignment.router,
    prefix=f"{settings.API_V1_PREFIX}/enhanced-route-assignment",
    tags=["Enhanced Route Assignment"]
)

app.include_router(
    trips.router,
    prefix=f"{settings.API_V1_PREFIX}/trips",
    tags=["Trips"]
)

app.include_router(
    departments.router,
    prefix=f"{settings.API_V1_PREFIX}/departments",
    tags=["Departments"]
)

app.include_router(
    departments_enhanced.router,
    prefix=f"{settings.API_V1_PREFIX}/departments-enhanced",
    tags=["Departments Enhanced"]
)

app.include_router(
    department_routes.router,
    prefix=f"{settings.API_V1_PREFIX}/department-routes",
    tags=["Department Routes"]
)

app.include_router(
    department_routes_admin.router,
    prefix=f"{settings.API_V1_PREFIX}/department-routes-admin",
    tags=["Department Routes Admin"]
)

app.include_router(
    issues.router,
    prefix=f"{settings.API_V1_PREFIX}/issues",
    tags=["Issues"]
)

app.include_router(
    requests.router,
    prefix=f"{settings.API_V1_PREFIX}/requests",
    tags=["Requests"]
)

app.include_router(
    analytics.router,
    prefix=f"{settings.API_V1_PREFIX}/analytics",
    tags=["Analytics"]
)

app.include_router(
    super_user.router,
    prefix=f"{settings.API_V1_PREFIX}/super-user",
    tags=["Super User"]
)

app.include_router(
    user_search.router,
    prefix=f"{settings.API_V1_PREFIX}/search",
    tags=["User Search"]
)

app.include_router(
    master.router
)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to TravelTrack API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
