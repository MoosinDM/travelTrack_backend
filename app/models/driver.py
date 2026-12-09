import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Numeric, ForeignKey, Text
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Driver(Base):
    """Driver model for storing driver information"""

    __tablename__ = "drivers"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False)
    license_number = Column(String(100), nullable=True)
    assigned_bus_id = Column(UUID, ForeignKey('buses.id'))
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=True)
    is_private = Column(String(5), default='false')
    approval_status = Column(String(20), default='pending')
    approved_at = Column(DateTime)
    approval_notes = Column(Text)
    vehicle_type = Column(String(20), default='bus')
    current_status = Column(
        String(10),
        default='offline'
    )
    today_working_hours = Column(Numeric(5, 2), default=0)
    yesterday_working_hours = Column(Numeric(5, 2), default=0)
    weekly_working_hours = Column(Numeric(5, 2), default=0)
    current_latitude = Column(Numeric(10, 8))
    current_longitude = Column(Numeric(11, 8))
    last_location_update = Column(DateTime)

    # Relationships
    user = relationship("User", back_populates="driver_profile")
    assigned_bus = relationship("Bus", foreign_keys=[assigned_bus_id], uselist=False)
    trips = relationship("Trip", back_populates="driver")
    locations = relationship("DriverLocation", back_populates="driver")
    tracking_sessions = relationship("DriverTrackingSession", back_populates="driver")
    status = relationship("DriverStatus", back_populates="driver", uselist=False)
    route_assignments = relationship("RouteAssignment", back_populates="driver")
    route_schedules = relationship("RouteSchedule", back_populates="driver")
    bus_assignments = relationship("BusAssignment", back_populates="driver")

    def __repr__(self):
        return f"<Driver(id={self.id}, user_id={self.user_id}, status={self.current_status})>"
