from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..models.city import City
from ..schemas.city import CityCreate, CityUpdate, CityResponse

router = APIRouter(prefix="/api/v1", tags=["master"])

@router.get("/cities", response_model=List[CityResponse], status_code=status.HTTP_200_OK)
def get_all_cities(db: Session = Depends(get_db)):
    """Get all cities"""
    cities = db.query(City).all()
    return cities

@router.get("/cities/{city_id}", response_model=CityResponse, status_code=status.HTTP_200_OK)
def get_city(city_id: str, db: Session = Depends(get_db)):
    """Get a city by ID"""
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
    return city

@router.post("/cities", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
def create_city(city: CityCreate, db: Session = Depends(get_db)):
    """Create a new city"""
    new_city = City(**city.dict())
    db.add(new_city)
    db.commit()
    db.refresh(new_city)
    return new_city

@router.put("/cities/{city_id}", response_model=CityResponse, status_code=status.HTTP_200_OK)
def update_city(city_id: str, city: CityUpdate, db: Session = Depends(get_db)):
    """Update a city"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if not db_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
    
    update_data = city.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_city, key, value)
    
    db.commit()
    db.refresh(db_city)
    return db_city

@router.delete("/cities/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_city(city_id: str, db: Session = Depends(get_db)):
    """Delete a city"""
    db_city = db.query(City).filter(City.id == city_id).first()
    if not db_city:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found"
        )
    
    db.delete(db_city)
    db.commit()
    return None
