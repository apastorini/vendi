"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr, field_validator


class ContactTagSchema(BaseModel):
    """Schema for a contact tag."""
    
    id: UUID
    tag_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ContactCreateRequest(BaseModel):
    """Request schema for creating a single contact."""
    
    phone: str = Field(..., description="Phone number in E.164 format (e.g., +12125551234)")
    email: Optional[EmailStr] = Field(None, description="Optional email address")
    name: Optional[str] = Field(None, description="Optional contact name")
    tags: Optional[List[str]] = Field(None, description="Optional list of tag names")
    
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        """Validate phone is E.164 format."""
        if not v.startswith("+") or not v[1:].isdigit():
            raise ValueError("Phone must be in E.164 format (e.g., +12125551234)")
        if len(v) < 10 or len(v) > 15:
            raise ValueError("Phone must be 10-15 digits after + sign")
        return v


class ContactResponse(BaseModel):
    """Response schema for a contact."""
    
    id: UUID
    user_id: UUID
    phone: str
    email: Optional[str] = None
    name: Optional[str] = None
    tags: List[ContactTagSchema] = []
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ContactUpdateRequest(BaseModel):
    """Request schema for updating a contact."""
    
    phone: Optional[str] = Field(None, description="Phone number in E.164 format")
    email: Optional[EmailStr] = Field(None, description="Email address")
    name: Optional[str] = Field(None, description="Contact name")
    tags: Optional[List[str]] = Field(None, description="List of tag names")
    
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v):
        """Validate phone is E.164 format."""
        if v is None:
            return v
        if not v.startswith("+") or not v[1:].isdigit():
            raise ValueError("Phone must be in E.164 format (e.g., +12125551234)")
        if len(v) < 10 or len(v) > 15:
            raise ValueError("Phone must be 10-15 digits after + sign")
        return v


class ContactListResponse(BaseModel):
    """Response schema for paginated contact list."""
    
    items: List[ContactResponse]
    total: int
    page: int
    page_size: int


class ImportCSVResponse(BaseModel):
    """Response schema for CSV import."""
    
    imported: int = Field(..., description="Number of contacts imported")
    updated: int = Field(..., description="Number of contacts updated")
    skipped: int = Field(..., description="Number of rows skipped")
    errors: List[str] = Field(default_factory=list, description="Error messages")


class DeduplicateResponse(BaseModel):
    """Response schema for deduplication."""
    
    merged: int = Field(..., description="Number of duplicate groups found")
    deleted: int = Field(..., description="Number of old duplicates soft-deleted")


class TagListResponse(BaseModel):
    """Response schema for list of unique tags."""
    
    tags: List[str]
    total: int


class ErrorResponse(BaseModel):
    """Standard error response."""
    
    detail: str
    error_code: Optional[str] = None
