from pydantic import BaseModel, Field, HttpUrl, validator
from typing import Optional, UUID4
from datetime import datetime


class BusinessBase(BaseModel):
    """Base business schema"""
    name: str = Field(..., min_length=1, max_length=255)
    slug: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    phone: Optional[str] = Field(None, min_length=7, max_length=20)
    website: Optional[str] = None
    logo_url: Optional[str] = None


class BusinessCreate(BusinessBase):
    """Create business request"""
    pass


class BusinessUpdate(BaseModel):
    """Update business request"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    slug: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    phone: Optional[str] = Field(None, min_length=7, max_length=20)
    website: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: Optional[bool] = None


class BusinessResponse(BusinessBase):
    """Business response"""
    id: UUID4
    user_id: UUID4
    is_active: bool
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BusinessListResponse(BaseModel):
    """Paginated business list"""
    items: list[BusinessResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
