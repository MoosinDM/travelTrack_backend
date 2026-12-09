import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Text, String
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Request(Base):
    """Request model for storing request information"""

    __tablename__ = "requests"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False)
    type = Column(
        String(20),
        nullable=False
    )
    description = Column(Text, nullable=False)
    status = Column(
        String(20),
        default='pending'
    )
    priority = Column(
        String(10),
        default='medium'
    )
    assigned_to = Column(UUID, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_at = Column(DateTime)

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="requests")
    assigned_user = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_requests")

    def __repr__(self):
        return f"<Request(id={self.id}, type={self.type}, status={self.status})>"
