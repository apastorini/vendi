from sqlalchemy import Column, String, DateTime, UUID, Boolean, Text, Index
from datetime import datetime
import uuid

from ..database import Base


class Business(Base):
    """Business profile model"""
    __tablename__ = "business"
    __table_args__ = (
        Index("ix_business_user_id", "user_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)  # FK to Identity Service User
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=True)  # URL-friendly name
    description = Column(Text, nullable=True)
    phone = Column(String(20), nullable=True)  # Business phone (not same as contacts)
    website = Column(String(255), nullable=True)
    logo_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)  # For soft delete or inactive toggle
    is_deleted = Column(Boolean, default=False)  # Soft delete
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Business {self.id} {self.name}>"
