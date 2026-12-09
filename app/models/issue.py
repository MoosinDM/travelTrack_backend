import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Text, String
from sqlalchemy.orm import relationship
from ..core.database import Base, UUID


class Issue(Base):
    """Issue model for storing issue information"""

    __tablename__ = "issues"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False)
    title = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    type = Column(
        String(20),
        nullable=False
    )
    description = Column(Text, nullable=False)
    department_id = Column(UUID, ForeignKey('departments.id'), nullable=True)
    status = Column(
        String(20),
        default='pending'
    )
    priority = Column(
        String(10),
        default='medium'
    )
    assigned_to = Column(UUID, ForeignKey('users.id'))
    resolution_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime)

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="issues")
    assigned_user = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_issues")

    def __repr__(self):
        return f"<Issue(id={self.id}, type={self.type}, status={self.status})>"
