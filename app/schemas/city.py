from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID

class CityBase(BaseModel):
    name: str
    taluka: Optional[str] = None
    district: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class CityCreate(CityBase):
    pass

class CityUpdate(BaseModel):
    name: Optional[str] = None
    taluka: Optional[str] = None
    district: Optional[str] = None
    pincode: Optional[str] = None

class CityResponse(CityBase):
    id: UUID
    created_date: datetime
    updated_date: datetime
    
    class Config:
        orm_mode = True
