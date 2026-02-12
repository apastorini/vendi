"""Business Service - FastAPI application."""

import logging
from typing import Optional
from uuid import UUID

from fastapi import FastAPI, Depends, HTTPException, Header, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Business
from app.repositories import BusinessRepository
from app.schemas import (
    BusinessCreateRequest, BusinessResponse, BusinessListResponse,
    BusinessUpdateRequest
)
from app.utils.security import extract_user_id_from_token, extract_token_from_header

__version__ = "0.1.0"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Business Profile Service",
    description="Business profile management service",
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_current_user_id(authorization: Optional[str] = Header(None)) -> UUID:
    """Extract user_id from JWT token."""
    token = extract_token_from_header(authorization)
    user_id = extract_user_id_from_token(token)
    return user_id


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "business", "version": __version__}


@app.post("/businesses", response_model=BusinessResponse, status_code=201)
async def create_business(
    request: BusinessCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new business for the user."""
    repo = BusinessRepository(db)
    
    # Check if name already exists for user
    existing = repo.get_by_name(user_id, request.name)
    if existing:
        raise HTTPException(status_code=409, detail="Business name already exists")
    
    business = repo.create(
        user_id=user_id,
        name=request.name,
        description=request.description,
        phone=request.phone,
        website=request.website
    )
    return business


@app.get("/businesses", response_model=BusinessListResponse)
async def list_businesses(
    user_id: UUID = Depends(get_current_user_id),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all businesses for the user."""
    repo = BusinessRepository(db)
    items, total = repo.list_by_user(user_id, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/businesses/{business_id}", response_model=BusinessResponse)
async def get_business(
    business_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get business details."""
    repo = BusinessRepository(db)
    business = repo.get_by_id(business_id, user_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business


@app.put("/businesses/{business_id}", response_model=BusinessResponse)
async def update_business(
    business_id: UUID,
    request: BusinessUpdateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update business details."""
    repo = BusinessRepository(db)
    business = repo.get_by_id(business_id, user_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    
    business = repo.update(business_id, **request.dict(exclude_unset=True))
    return business


@app.delete("/businesses/{business_id}", status_code=204)
async def delete_business(
    business_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete (soft delete) a business."""
    repo = BusinessRepository(db)
    business = repo.get_by_id(business_id, user_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    
    repo.delete(business_id)
    return None
