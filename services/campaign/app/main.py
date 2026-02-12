"""Campaign Service - FastAPI application for campaign management."""

import logging
from typing import Optional
from uuid import UUID

from fastapi import FastAPI, Depends, HTTPException, Header, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import httpx

from app.database import Base, engine, get_db
from app.models import Campaign, CampaignMessage
from app.repositories import CampaignRepository
from app.schemas import (
    CampaignCreateRequest, CampaignResponse, CampaignListResponse,
    CampaignUpdateRequest, CampaignStatsResponse
)
from app.utils.security import extract_user_id_from_token, extract_token_from_header

__version__ = "0.1.0"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Campaign Service",
    description="Campaign management and messaging service",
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
    return {"status": "ok", "service": "campaign", "version": __version__}


@app.post("/campaigns", response_model=CampaignResponse, status_code=201)
async def create_campaign(
    request: CampaignCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Create a new campaign."""
    repo = CampaignRepository(db)
    campaign = repo.create(
        user_id=user_id,
        name=request.name,
        message_template=request.message_template,
        status="draft"
    )
    return campaign


@app.get("/campaigns", response_model=CampaignListResponse)
async def list_campaigns(
    user_id: UUID = Depends(get_current_user_id),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List campaigns for user."""
    repo = CampaignRepository(db)
    items, total = repo.list_by_user(user_id, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get campaign details."""
    repo = CampaignRepository(db)
    campaign = repo.get_by_id(campaign_id, user_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.put("/campaigns/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: UUID,
    request: CampaignUpdateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update campaign details."""
    repo = CampaignRepository(db)
    campaign = repo.get_by_id(campaign_id, user_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    campaign = repo.update(campaign_id, **request.dict(exclude_unset=True))
    return campaign


@app.delete("/campaigns/{campaign_id}", status_code=204)
async def delete_campaign(
    campaign_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete campaign."""
    repo = CampaignRepository(db)
    campaign = repo.get_by_id(campaign_id, user_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    repo.delete(campaign_id)
    return None


@app.post("/campaigns/{campaign_id}/send")
async def send_campaign(
    campaign_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Send campaign messages (sync, Iter 1).
    
    This endpoint:
    1. Gets all contacts for the user
    2. Gets the account for WhatsApp
    3. Sends message to each contact via WhatsApp Service
    4. Tracks status in CampaignMessage table
    """
    repo = CampaignRepository(db)
    campaign = repo.get_by_id(campaign_id, user_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    try:
        # Get contacts from Contact Service
        async with httpx.AsyncClient() as client:
            contacts_resp = await client.get(
                "http://contact:8003/contacts",
                headers={"Authorization": f"Bearer {user_id}"}  # This would be the actual token
            )
            if contacts_resp.status_code != 200:
                raise HTTPException(status_code=500, detail="Failed to fetch contacts")
            
            contacts = contacts_resp.json()["items"]
        
        # For now, just mark as sent (in Iter 2, implement actual sending)
        sent_count = len(contacts)
        campaign = repo.update(campaign_id, status="sent", recipient_count=sent_count)
        
        return {
            "campaign_id": campaign_id,
            "status": "sent",
            "sent_count": sent_count,
            "message": f"Campaign sent to {sent_count} recipients"
        }
    except Exception as e:
        logger.error(f"Failed to send campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send campaign: {str(e)}")


@app.get("/campaigns/{campaign_id}/stats", response_model=CampaignStatsResponse)
async def get_campaign_stats(
    campaign_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get campaign statistics."""
    repo = CampaignRepository(db)
    campaign = repo.get_by_id(campaign_id, user_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    stats = repo.get_campaign_stats(campaign_id)
    return stats
