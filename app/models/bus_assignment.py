
"""
Bus Assignment Model for tracking bus assignments to drivers with date ranges
"""
import uuid
from datetime import datetime, date
from sqlalchemy import Column, DateTime, ForeignKey, String, Text, Date
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class BusAssignment(Base):
    """Model for tracking bus assignments to drivers with date ranges"""

    __tablename__ = "bus_assignments"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=False, index=True)
    bus_id = Column(UUID, ForeignKey('buses.id'), nullable=False, index=True)
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=False, index=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)  # None means indefinite assignment
    status = Column(String(20), default='active')  # active, expired, cancelled
    notes = Column(Text, nullable=True)
    assigned_by = Column(UUID, ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    cancelled_at = Column(DateTime, nullable=True)
    cancelled_by = Column(UUID, ForeignKey('users.id'), nullable=True)
    cancel_reason = Column(Text, nullable=True)

    # Relationships
    driver = relationship("Driver", back_populates="bus_assignments")
    bus = relationship("Bus", back_populates="driver_assignments")
    department = relationship("Department", back_populates="bus_assignments")
    assigned_by_user = relationship("User", foreign_keys=[assigned_by])
    cancelled_by_user = relationship("User", foreign_keys=[cancelled_by])

    def __repr__(self):
        return f"<BusAssignment(id={self.id}, driver_id={self.driver_id}, bus_id={self.bus_id}, status={self.status})>"
