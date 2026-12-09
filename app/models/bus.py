import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Date
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Bus(Base):
    """Bus model for storing bus information"""

    __tablename__ = "buses"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    bus_number = Column(String(50), unique=True, nullable=False)
    route_id = Column(UUID, ForeignKey('routes.id'))
    driver_id = Column(UUID, ForeignKey('drivers.id'))
    capacity = Column(Integer, nullable=False)
    current_status = Column(
        String(20),
        default='offline'
    )
    department_id = Column(UUID, ForeignKey('departments.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_maintenance_date = Column(Date)

    # Relationships
    route = relationship("Route", back_populates="buses")
    driver = relationship("Driver", foreign_keys=[driver_id], uselist=False, viewonly=True)
    department = relationship("Department", back_populates="buses")
    locations = relationship("Location", back_populates="bus")
    trips = relationship("Trip", back_populates="bus")
    driver_assignments = relationship("BusAssignment", back_populates="bus")

    def __repr__(self):
        return f"<Bus(id={self.id}, bus_number={self.bus_number}, status={self.current_status})>"
