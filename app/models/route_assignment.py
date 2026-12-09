
import uuid
from datetime import datetime, date
from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class RouteAssignment(Base):
    """RouteAssignment model for storing driver-route assignments"""

    __tablename__ = "route_assignments"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    driver_id = Column(UUID, ForeignKey('drivers.id'), nullable=True)  # Made nullable for department-level assignments
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=True)  # Added for department-level assignments
    route_id = Column(UUID, ForeignKey('routes.id'), nullable=False)
    date = Column(String(10), nullable=False)  # Format: YYYY-MM-DD
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(20), default='assigned')  # assigned, updated, completed, cancelled
    bus_type = Column(String(20), default='all_stops')  # all_stops, non_stop, limited_stops, express
    assigned_by = Column(String(10), default='self')  # 'self' or 'admin'
    assigned_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    driver = relationship("Driver", back_populates="route_assignments")
    route = relationship("Route", back_populates="route_assignments")
    department = relationship("Department", back_populates="route_assignments")

    def __repr__(self):
        return f"<RouteAssignment(id={self.id}, driver_id={self.driver_id}, route_id={self.route_id}, date={self.date})>"
