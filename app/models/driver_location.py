
import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, Numeric, String, Integer, ForeignKey, Boolean, Text, Enum
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class DriverLocation(Base):
    """Model for storing driver location tracking data"""

    __tablename__ = "driver_locations"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False, index=True)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=True, index=True)
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=True, index=True)
    tracking_session_id = Column(UUID, ForeignKey('driver_tracking_sessions.id'), nullable=True, index=True)
    latitude = Column(Numeric(10, 8), nullable=False)
    longitude = Column(Numeric(11, 8), nullable=False)
    altitude = Column(Numeric(10, 2), nullable=True)
    speed = Column(Numeric(6, 2), nullable=True)
    heading = Column(Numeric(5, 2), nullable=True)
    accuracy = Column(Numeric(8, 2), nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    queued_at = Column(DateTime, nullable=True)
    retry_count = Column(Integer, default=0)

    # Relationships
    user = relationship("User", back_populates="driver_locations")
    driver = relationship("Driver", back_populates="locations")
    tracking_session = relationship("DriverTrackingSession", back_populates="locations")

    def __repr__(self):
        return f"<DriverLocation(id={self.id}, user_id={self.user_id}, lat={self.latitude}, lng={self.longitude})>"


class DriverTrackingSession(Base):
    """Model for driver tracking sessions"""

    __tablename__ = "driver_tracking_sessions"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False, index=True)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=False, index=True)
    vehicle_id = Column(UUID, nullable=True)
    route_id = Column(UUID, nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default='active', index=True)
    total_distance = Column(Numeric(10, 2), nullable=True)
    total_duration = Column(Integer, nullable=True)
    average_speed = Column(Numeric(6, 2), nullable=True)
    location_count = Column(Integer, default=0)
    notes = Column(Text, nullable=True)
    end_reason = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="tracking_sessions")
    driver = relationship("Driver", back_populates="tracking_sessions")
    locations = relationship("DriverLocation", back_populates="tracking_session")

    def __repr__(self):
        return f"<DriverTrackingSession(id={self.id}, user_id={self.user_id}, status={self.status})>"


class DriverStatus(Base):
    """Model for driver current status"""

    __tablename__ = "driver_status"

    user_id = Column(UUID, ForeignKey('users.id'), primary_key=True)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=False)
    is_live = Column(Boolean, default=False)
    current_session_id = Column(UUID, ForeignKey('driver_tracking_sessions.id'), nullable=True)
    last_location_id = Column(UUID, ForeignKey('driver_locations.id'), nullable=True)
    last_update = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="driver_status")
    driver = relationship("Driver", back_populates="status")
    current_session = relationship("DriverTrackingSession")
    last_location = relationship("DriverLocation")

    def __repr__(self):
        return f"<DriverStatus(user_id={self.user_id}, is_live={self.is_live})>"
