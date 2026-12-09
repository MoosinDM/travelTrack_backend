import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Numeric, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Route(Base):
    """Route model for storing route information"""

    __tablename__ = "routes"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    route_name = Column(String(255), nullable=False)
    route_code = Column(String(50), unique=True, nullable=False)
    route_type = Column(String(20), default='department')  # "department" or "private"
    bus_type = Column(String(20), default='Normal')  # "Normal" or "Non Stop"
    
    # City-based route fields
    from_city_id = Column(UUID, ForeignKey('cities.id'), nullable=True)
    to_city_id = Column(UUID, ForeignKey('cities.id'), nullable=True)
    via_cities = Column(Text)  # Store JSON array of city IDs as text for SQL Server
    
    # Coordinate fields (computed from cities)
    start_latitude = Column(Numeric(10, 8), nullable=False)
    start_longitude = Column(Numeric(11, 8), nullable=False)
    end_latitude = Column(Numeric(10, 8), nullable=False)
    end_longitude = Column(Numeric(11, 8), nullable=False)
    waypoints = Column(Text)  # Store JSON as text for SQL Server
    total_distance = Column(Numeric(10, 2))
    estimated_duration = Column(Integer)
    status = Column(String(20), default='active')
    department_id = Column(UUID, ForeignKey('departments.id'))
    created_by = Column(UUID, nullable=True)  # User ID who created the route
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    from_city = relationship("City", foreign_keys=[from_city_id])
    to_city = relationship("City", foreign_keys=[to_city_id])
    department = relationship("Department", back_populates="routes")
    buses = relationship("Bus", back_populates="route")
    trips = relationship("Trip", back_populates="route")
    route_assignments = relationship("RouteAssignment", back_populates="route")
    route_schedules = relationship("RouteSchedule", back_populates="route")

    def __repr__(self):
        return f"<Route(id={self.id}, route_name={self.route_name}, route_code={self.route_code})>"
