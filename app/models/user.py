import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class User(Base):
    """User model for storing user information"""

    __tablename__ = "users"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    phone = Column(String(20))
    user_type = Column(
        String(12),
        nullable=False,
        default='Normal'
    )
    profile_picture_url = Column(String)
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    account_status = Column(
        String(9),
        default='active'
    )

    # Relationships
    driver_profile = relationship("Driver", back_populates="user", uselist=False)
    department = relationship("Department", foreign_keys="Department.admin_id", back_populates="admin")
    issues = relationship("Issue", foreign_keys="Issue.user_id", back_populates="user")
    assigned_issues = relationship("Issue", foreign_keys="Issue.assigned_to", back_populates="assigned_user")
    requests = relationship("Request", foreign_keys="Request.user_id", back_populates="user")
    assigned_requests = relationship("Request", foreign_keys="Request.assigned_to", back_populates="assigned_user")
    driver_locations = relationship("DriverLocation", back_populates="user")
    tracking_sessions = relationship("DriverTrackingSession", back_populates="user")
    driver_status = relationship("DriverStatus", back_populates="user", uselist=False)
    route_schedules = relationship("RouteSchedule", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, user_type={self.user_type})>"
