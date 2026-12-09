import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, String, Integer, Text
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class RouteSchedule(Base):
    """RouteSchedule model for storing route departure times"""

    __tablename__ = "route_schedules"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    route_id = Column(UUID, ForeignKey('routes.id'), nullable=False)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=True)  # Optional - can be null for general route schedules
    user_id = Column(UUID, ForeignKey('users.id'), nullable=True)  # Optional - can be null for general route schedules
    date = Column(String(10), nullable=False)  # Format: YYYY-MM-DD
    departure_times = Column(Text, nullable=False)  # Store JSON array of departure times as text
    city_id = Column(UUID, ForeignKey('cities.id'), nullable=False)  # City for which departure times are defined
    city_type = Column(String(20), nullable=False)  # "from_city" or "to_city" or "via_city"
    status = Column(String(20), default='active')  # active, cancelled
    created_by = Column(UUID, nullable=True)  # User ID who created the schedule
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    route = relationship("Route", back_populates="route_schedules")
    driver = relationship("Driver", back_populates="route_schedules")
    user = relationship("User", back_populates="route_schedules")
    city = relationship("City", back_populates="route_schedules")

    def __repr__(self):
        return f"<RouteSchedule(id={self.id}, route_id={self.route_id}, date={self.date})>"
