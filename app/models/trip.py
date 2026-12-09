import uuid
from datetime import datetime, date
from sqlalchemy import Column, DateTime, Integer, ForeignKey, Numeric, Date, String
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Trip(Base):
    """Trip model for storing trip information"""

    __tablename__ = "trips"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    bus_id = Column(UUID, ForeignKey('buses.id'), nullable=False)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=False)
    route_id = Column(UUID, ForeignKey('routes.id'), nullable=False)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    status = Column(
        String(20),
        default='scheduled'
    )
    total_distance = Column(Numeric(10, 2))
    total_duration = Column(Integer)
    passenger_count = Column(Integer, default=0)
    date = Column(Date, nullable=False)

    # Relationships
    bus = relationship("Bus", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")
    route = relationship("Route", back_populates="trips")

    def __repr__(self):
        return f"<Trip(id={self.id}, bus_id={self.bus_id}, status={self.status}, date={self.date})>"
