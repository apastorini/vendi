"""WhatsApp Service - FastAPI application with Twilio integration."""

import logging
import json
from typing import Optional
from uuid import UUID
from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException, Header, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import httpx
from twilio.rest import Client as TwilioClient
from twilio.request_validator import RequestValidator

from app.database import Base, engine, get_db
from app.models import WhatsAppAccount, WhatsAppMessage
from app.repositories import WhatsAppRepository
from app.schemas import (
    WhatsAppAccountCreateRequest, WhatsAppAccountResponse, WhatsAppAccountListResponse,
    WhatsAppMessageCreateRequest, WhatsAppMessageResponse, WhatsAppMessageListResponse,
    WebhookMessageRequest
)
from app.utils.security import extract_user_id_from_token, extract_token_from_header
from app.config import settings

__version__ = "0.1.0"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WhatsApp Service",
    description="WhatsApp messaging service with Twilio integration",
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Twilio client (initialized in startup)
twilio_client = None


@app.on_event("startup")
async def startup_event():
    """Initialize Twilio client on startup."""
    global twilio_client
    if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
        twilio_client = TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        logger.info("Twilio client initialized")


def get_current_user_id(authorization: Optional[str] = Header(None)) -> UUID:
    """Extract user_id from JWT token."""
    token = extract_token_from_header(authorization)
    user_id = extract_user_id_from_token(token)
    return user_id


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "whatsapp", "version": __version__}


# ============================================================================
# ACCOUNTS ENDPOINTS
# ============================================================================

@app.post("/accounts", response_model=WhatsAppAccountResponse, status_code=201)
async def create_account(
    request: WhatsAppAccountCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Register a WhatsApp account (Twilio Sandbox)."""
    repo = WhatsAppRepository(db)
    
    # Validate phone is E.164
    if not request.phone.startswith("+"):
        raise HTTPException(status_code=400, detail="Phone must be in E.164 format")
    
    # Check if phone already exists for user
    existing = repo.get_account_by_phone(user_id, request.phone)
    if existing:
        raise HTTPException(status_code=409, detail="Phone already registered")
    
    account = repo.create_account(
        user_id=user_id,
        phone=request.phone,
        twilio_account_sid=request.twilio_account_sid,
        twilio_auth_token=request.twilio_auth_token,
        is_active=True
    )
    return account


@app.get("/accounts", response_model=WhatsAppAccountListResponse)
async def list_accounts(
    user_id: UUID = Depends(get_current_user_id),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List WhatsApp accounts for user."""
    repo = WhatsAppRepository(db)
    items, total = repo.list_accounts_by_user(user_id, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/accounts/{account_id}", response_model=WhatsAppAccountResponse)
async def get_account(
    account_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get account details."""
    repo = WhatsAppRepository(db)
    account = repo.get_account_by_id(account_id, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@app.put("/accounts/{account_id}", response_model=WhatsAppAccountResponse)
async def update_account(
    account_id: UUID,
    request: WhatsAppAccountCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update account details."""
    repo = WhatsAppRepository(db)
    account = repo.get_account_by_id(account_id, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    account = repo.update_account(
        account_id,
        phone=request.phone,
        twilio_account_sid=request.twilio_account_sid,
        twilio_auth_token=request.twilio_auth_token
    )
    return account


@app.delete("/accounts/{account_id}", status_code=204)
async def delete_account(
    account_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Delete an account."""
    repo = WhatsAppRepository(db)
    account = repo.get_account_by_id(account_id, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    repo.delete_account(account_id)
    return None


# ============================================================================
# MESSAGES ENDPOINTS
# ============================================================================

@app.post("/messages", response_model=WhatsAppMessageResponse, status_code=201)
async def send_message(
    request: WhatsAppMessageCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Send a WhatsApp message via Twilio."""
    if not twilio_client:
        raise HTTPException(status_code=500, detail="Twilio not configured")
    
    repo = WhatsAppRepository(db)
    
    # Validate account exists and belongs to user
    account = repo.get_account_by_id(request.account_id, user_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Validate phone format
    if not request.to_phone.startswith("+"):
        raise HTTPException(status_code=400, detail="to_phone must be in E.164 format")
    
    try:
        # Send via Twilio
        twilio_msg = twilio_client.messages.create(
            from_=f"whatsapp:{account.phone}",
            to=f"whatsapp:{request.to_phone}",
            body=request.message_body
        )
        
        # Store in database
        message = repo.create_message(
            user_id=user_id,
            from_phone=account.phone,
            to_phone=request.to_phone,
            message_body=request.message_body,
            direction="outbound",
            status="sent",
            twilio_sid=twilio_msg.sid
        )
        return message
    except Exception as e:
        logger.error(f"Failed to send WhatsApp message: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send message: {str(e)}")


@app.get("/messages", response_model=WhatsAppMessageListResponse)
async def list_messages(
    user_id: UUID = Depends(get_current_user_id),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List messages for user."""
    repo = WhatsAppRepository(db)
    items, total = repo.list_messages_by_user(user_id, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/messages/{message_id}", response_model=WhatsAppMessageResponse)
async def get_message(
    message_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get message details."""
    repo = WhatsAppRepository(db)
    message = repo.get_message_by_id(message_id, user_id)
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return message


# ============================================================================
# WEBHOOK ENDPOINT - Receive Twilio callbacks
# ============================================================================

@app.post("/webhooks/messages")
async def receive_message_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Receive incoming WhatsApp messages from Twilio.
    
    Validates request signature to prevent unauthorized calls.
    Stores incoming messages in database.
    """
    body = await request.body()
    signature = request.headers.get("X-Twilio-Signature", "")
    
    # Validate Twilio signature
    if settings.TWILIO_AUTH_TOKEN:
        validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
        url = str(request.url)
        if not validator.validate(url, body, signature):
            logger.warning("Invalid Twilio webhook signature")
            raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Parse message
    form_data = await request.form()
    from_phone = form_data.get("From", "").replace("whatsapp:", "")
    to_phone = form_data.get("To", "").replace("whatsapp:", "")
    message_body = form_data.get("Body", "")
    twilio_sid = form_data.get("MessageSid", "")
    
    if not all([from_phone, to_phone, message_body]):
        raise HTTPException(status_code=400, detail="Missing required fields")
    
    repo = WhatsAppRepository(db)
    
    # Find account by phone (to_phone is the account's phone)
    account = repo.get_account_by_phone_any_user(to_phone)
    if not account:
        logger.warning(f"Received message for unknown account: {to_phone}")
        return {"status": "ignored"}
    
    # Store incoming message
    message = repo.create_message(
        user_id=account.user_id,
        from_phone=from_phone,
        to_phone=to_phone,
        message_body=message_body,
        direction="inbound",
        status="received",
        twilio_sid=twilio_sid
    )
    
    logger.info(f"Stored incoming message {twilio_sid}")
    return {"status": "ok"}
