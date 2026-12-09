
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from uuid import UUID


class TransportSearchRequest(BaseModel):
    """Schema for user search request - search available transports from city to city"""
    from_city_id: UUID = Field(..., description="City ID for departure")
    to_city_id: UUID = Field(..., description="City ID for destination")
    travel_date: Optional[str] = Field(None, description="Single travel date in YYYY-MM-DD format (deprecated)")
    start_date: Optional[str] = Field(None, description="Start date in YYYY-MM-DD format")
    end_date: Optional[str] = Field(None, description="End date in YYYY-MM-DD format")

    @validator('start_date', 'end_date', 'travel_date', pre=True)
    def validate_dates(cls, v):
        if v is not None:
            try:
                datetime.strptime(v, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Invalid date format. Use YYYY-MM-DD.")
        return v

    @validator('start_date', 'end_date')
    def validate_date_range(cls, v, values):
        travel_date = values.get('travel_date')
        start_date = values.get('start_date')
        end_date = values.get('end_date')

        # If using travel_date (old format), set start_date and end_date to the same value
        if travel_date and not start_date and not end_date:
            start_date = travel_date
            end_date = travel_date

        # Validate start_date and end_date
        if start_date and end_date:
            if datetime.strptime(start_date, "%Y-%m-%d") > datetime.strptime(end_date, "%Y-%m-%d"):
                raise ValueError("Start date must be before or equal to end date")

        return v

    class Config:
        json_schema_extra = {
            "example": {
                "from_city_id": "123e4567-e89b-12d3-a456-426614174000",
                "to_city_id": "123e4567-e89b-12d3-a456-426614174001",
                "travel_date": "2025-01-15"  # Old format
            },
            "example_new": {
                "from_city_id": "123e4567-e89b-12d3-a456-426614174000",
                "to_city_id": "123e4567-e89b-12d3-a456-426614174001",
                "start_date": "2025-01-15",
                "end_date": "2025-01-17"
            }
        }


class CityBrief(BaseModel):
    """Brief city info for search results"""
    id: UUID
    name: str
    district: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class DepartureTimeInfo(BaseModel):
    """Departure time info for a specific city"""
    city_id: UUID
    city_name: str
    city_type: str  # "from_city", "to_city", "via_city"
    departure_times: List[str]  # List of HH:MM format times


class DriverBrief(BaseModel):
    """Brief driver info for search results"""
    id: UUID
    name: str
    phone: Optional[str] = None
    vehicle_type: Optional[str] = None
    is_private: Optional[bool] = None
    current_status: Optional[str] = None


class BusBrief(BaseModel):
    """Brief bus info for search results"""
    id: UUID
    bus_number: str
    capacity: int
    current_status: Optional[str] = None


class AvailableTransport(BaseModel):
    """Schema for a single available transport in search results"""
    route_id: UUID
    route_name: str
    route_code: str
    route_type: Optional[str] = None  # "department" or "private"
    bus_type: Optional[str] = None  # "Normal" or "Non Stop"
    from_city: CityBrief
    to_city: CityBrief
    via_cities: List[CityBrief] = []
    total_distance: Optional[Decimal] = None
    estimated_duration: Optional[int] = None  # in minutes
    departure_info: List[DepartureTimeInfo] = []  # Departure times per city
    driver: Optional[DriverBrief] = None
    bus: Optional[BusBrief] = None
    status: Optional[str] = None
    available_seats: Optional[int] = None


class TransportSearchResponse(BaseModel):
    """Schema for transport search results"""
    success: bool = True
    data: dict
    message: str = "Search results retrieved successfully"


class CitySearchSuggestion(BaseModel):
    """Schema for city search suggestions (autocomplete)"""
    id: UUID
    name: str
    district: Optional[str] = None
    taluka: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class CitySearchSuggestionsResponse(BaseModel):
    """Schema for city search suggestions response"""
    success: bool = True
    data: dict
    message: str = "City suggestions retrieved successfully"
