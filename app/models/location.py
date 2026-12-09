import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Location(Base):
    """Location model for storing bus location information"""

    __tablename__ = "locations"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    bus_id = Column(UUID, ForeignKey('buses.id'), nullable=False)
    latitude = Column(Numeric(10, 8), nullable=False)
    longitude = Column(Numeric(11, 8), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    speed = Column(Numeric(6, 2))
    heading = Column(Numeric(5, 2))
    accuracy = Column(Numeric(6, 2))

    # Relationships
    bus = relationship("Bus", back_populates="locations")

    def __repr__(self):
        return f"<Location(id={self.id}, bus_id={self.bus_id}, lat={self.latitude}, lng={self.longitude})>"
