
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..schemas.city import CityCreate, CityResponse
from ..models.city import City
from ..core.dependencies import get_current_user_id

router = APIRouter()


@router.get("/", response_model=dict)
def get_cities(
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Get all available cities

    Returns:
        dict: List of cities with success status
    """
    cities = db.query(City).all()

    return {
        "success": True,
        "data": {
            "cities": [
                {
                    "id": str(city.id),
                    "name": city.name,
                    "latitude": float(city.latitude) if city.latitude else None,
                    "longitude": float(city.longitude) if city.longitude else None,
                    "district": city.district,
                    "taluka": city.taluka,
                    "pincode": city.pincode,
                    "created_date": city.created_date.isoformat() if city.created_date else None,
                    "updated_date": city.updated_date.isoformat() if city.updated_date else None
                }
                for city in cities
            ]
        }
    }


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
def create_city(
    city_data: CityCreate,
    current_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Create a new city

    Returns:
        dict: Created city details with success status
    """
    new_city = City(
        name=city_data.name,
        latitude=city_data.latitude,
        longitude=city_data.longitude,
        district=city_data.district,
        taluka=city_data.taluka,
        pincode=city_data.pincode
    )

    db.add(new_city)
    db.commit()
    db.refresh(new_city)

    return {
        "id": str(new_city.id),
        "name": new_city.name,
        "latitude": float(new_city.latitude) if new_city.latitude else None,
        "longitude": float(new_city.longitude) if new_city.longitude else None,
        "district": new_city.district,
        "taluka": new_city.taluka,
        "pincode": new_city.pincode,
        "created_date": new_city.created_date.isoformat() if new_city.created_date else None,
        "updated_date": new_city.updated_date.isoformat() if new_city.updated_date else None
    }
