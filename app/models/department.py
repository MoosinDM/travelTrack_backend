import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Department(Base):
    """Department model for storing department information"""

    __tablename__ = "departments"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    department_name = Column(String(255), nullable=False)
    department_code = Column(String(50), unique=True, nullable=False)
    admin_id = Column(UUID, ForeignKey('users.id'))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    contact_person = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(20))
    status = Column(String(20), default='active')
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    admin = relationship("User", foreign_keys=[admin_id], back_populates="department")
    buses = relationship("Bus", back_populates="department")
    routes = relationship("Route", back_populates="department")
    bus_assignments = relationship("BusAssignment", back_populates="department")
    route_assignments = relationship("RouteAssignment", back_populates="department")

    def __repr__(self):
        return f"<Department(id={self.id}, name={self.department_name}, code={self.department_code})>"
