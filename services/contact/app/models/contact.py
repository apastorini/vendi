"""
SQLAlchemy models for Contact and ContactTag.
"""

from datetime import datetime
from uuid import uuid4
from sqlalchemy import (
    Column, String, DateTime, ForeignKey, UniqueConstraint, Index, Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Contact(Base):
    """
    Global contact pool: one contact per user.
    Soft-deletable with RLS enforcement on user_id.
    """
    
    __tablename__ = "contacts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Contact data
    phone = Column(String(20), nullable=False, index=True)  # E.164 format
    email = Column(String(255), nullable=True)
    name = Column(String(255), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)  # Soft delete
    
    # Relationships
    tags = relationship(
        "ContactTag",
        back_populates="contact",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    # Constraints
    __table_args__ = (
        UniqueConstraint("user_id", "phone", name="uq_user_phone"),
        Index("idx_contact_user_id", "user_id"),
        Index("idx_contact_phone", "phone"),
        Index("idx_contact_deleted_at", "deleted_at"),
    )
    
    def __repr__(self):
        return f"<Contact id={self.id} user_id={self.user_id} phone={self.phone}>"


class ContactTag(Base):
    """
    Tags for organizing contacts.
    User-specific tags with RLS enforcement.
    """
    
    __tablename__ = "contact_tags"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    contact_id = Column(UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    tag_name = Column(String(100), nullable=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    contact = relationship("Contact", back_populates="tags")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint("contact_id", "tag_name", name="uq_contact_tag"),
        Index("idx_contact_tag_user_id", "user_id"),
        Index("idx_contact_tag_name", "tag_name"),
    )
    
    def __repr__(self):
        return f"<ContactTag id={self.id} tag_name={self.tag_name}>"
