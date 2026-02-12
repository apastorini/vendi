"""
Contact Service - FastAPI application with REST endpoints.
"""

import csv
import io
import logging
from typing import Optional
from uuid import UUID

from fastapi import FastAPI, Depends, HTTPException, Header, Query, UploadFile, File, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app import __version__
from app.database import Base, engine, get_db
from app.models import Contact, ContactTag
from app.repositories import ContactRepository
from app.schemas import (
    ContactCreateRequest, ContactResponse, ContactListResponse, ContactUpdateRequest,
    ImportCSVResponse, DeduplicateResponse, TagListResponse
)
from app.utils.security import extract_user_id_from_token, extract_token_from_header

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(
    title="Contact Service",
    description="Contact management service with CSV import, deduplication, and tagging",
    version=__version__,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# DEPENDENCY: Extract user_id from JWT token
# ============================================================================

def get_current_user_id(authorization: Optional[str] = Header(None)) -> UUID:
    """
    Extract user_id from JWT token in Authorization header.
    
    Raises:
        HTTPException: If token is missing or invalid
    """
    token = extract_token_from_header(authorization)
    user_id = extract_user_id_from_token(token)
    return user_id


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "contact",
        "version": __version__
    }


# ============================================================================
# 1. POST /contacts - Create single contact
# ============================================================================

@app.post("/contacts", response_model=ContactResponse, status_code=201)
async def create_contact(
    request: ContactCreateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> ContactResponse:
    """
    Create a single contact.
    
    - **phone**: E.164 format (e.g., +12125551234), required and unique per user
    - **email**: Optional email address
    - **name**: Optional contact name
    - **tags**: Optional list of tag names
    
    Returns 409 Conflict if phone already exists for user.
    """
    try:
        repo = ContactRepository(db)
        
        # Check if phone already exists for this user
        existing = repo.get_by_phone(user_id, request.phone)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Phone {request.phone} already exists for this user"
            )
        
        contact = repo.create_contact(
            user_id=user_id,
            phone=request.phone,
            email=request.email,
            name=request.name,
            tags=request.tags
        )
        
        return contact
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating contact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating contact"
        )


# ============================================================================
# 2. GET /contacts - List contacts (paginated)
# ============================================================================

@app.get("/contacts", response_model=ContactListResponse)
async def list_contacts(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(50, ge=1, le=500, description="Page size"),
    search: Optional[str] = Query(None, description="Search in phone, email, or name"),
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> ContactListResponse:
    """
    List contacts with pagination and optional search.
    
    Query parameters:
    - **page**: Page number (default 1)
    - **page_size**: Results per page (default 50, max 500)
    - **search**: Optional search term (searches phone, email, name)
    
    Returns paginated list with total count.
    """
    try:
        repo = ContactRepository(db)
        contacts, total = repo.list_contacts(
            user_id=user_id,
            page=page,
            page_size=page_size,
            search=search
        )
        
        return ContactListResponse(
            items=contacts,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Error listing contacts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error listing contacts"
        )


# ============================================================================
# 3. GET /contacts/{contact_id} - Get single contact
# ============================================================================

@app.get("/contacts/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> ContactResponse:
    """Get a single contact by ID."""
    try:
        repo = ContactRepository(db)
        contact = repo.get_by_id(contact_id, user_id)
        
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contact not found"
            )
        
        return contact
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting contact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting contact"
        )


# ============================================================================
# 4. PUT /contacts/{contact_id} - Update contact
# ============================================================================

@app.put("/contacts/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: UUID,
    request: ContactUpdateRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> ContactResponse:
    """
    Update a contact by ID.
    
    Any of the following fields can be updated:
    - **phone**: E.164 format
    - **email**: Email address
    - **name**: Contact name
    - **tags**: List of tag names (replaces existing tags)
    """
    try:
        repo = ContactRepository(db)
        
        contact = repo.update_contact(
            contact_id=contact_id,
            user_id=user_id,
            phone=request.phone,
            email=request.email,
            name=request.name,
            tags=request.tags
        )
        
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contact not found"
            )
        
        return contact
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating contact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error updating contact"
        )


# ============================================================================
# 5. DELETE /contacts/{contact_id} - Soft delete contact
# ============================================================================

@app.delete("/contacts/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Soft delete a contact (marks as deleted but keeps data).
    
    Returns 204 No Content on success.
    """
    try:
        repo = ContactRepository(db)
        success = repo.soft_delete_contact(contact_id, user_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contact not found"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting contact: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting contact"
        )


# ============================================================================
# 6. POST /contacts/import - CSV bulk import
# ============================================================================

@app.post("/contacts/import", response_model=ImportCSVResponse)
async def import_csv(
    file: UploadFile = File(..., description="CSV file with columns: phone, email (optional), name (optional), tags (optional)"),
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> ImportCSVResponse:
    """
    Bulk import contacts from CSV file.
    
    CSV format (comma-separated):
    ```
    phone,email,name,tags
    +12125551234,john@example.com,John Doe,friend,client
    +14155551234,,Jane Smith,vendor
    ```
    
    Rules:
    - **phone**: Required field (E.164 format), must not be empty
    - **email, name, tags**: Optional
    - If (user_id, phone) exists: Update contact
    - If new phone: Create contact
    - Skip rows without phone
    
    Returns import summary with imported, updated, skipped counts and error details.
    """
    try:
        repo = ContactRepository(db)
        
        # Read CSV file
        contents = await file.read()
        
        # Handle encoding
        try:
            text = contents.decode('utf-8')
        except UnicodeDecodeError:
            text = contents.decode('latin-1')
        
        # Parse CSV
        csv_reader = csv.DictReader(io.StringIO(text))
        
        if csv_reader.fieldnames is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CSV file is empty"
            )
        
        contacts_data = []
        for row in csv_reader:
            # Skip blank rows
            if not row.get("phone", "").strip():
                continue
            
            # Parse tags (split by comma or whitespace)
            tags_str = row.get("tags", "").strip()
            tags = [t.strip() for t in tags_str.split(",") if t.strip()] if tags_str else []
            
            contacts_data.append({
                "phone": row.get("phone", "").strip(),
                "email": row.get("email", "").strip() or None,
                "name": row.get("name", "").strip() or None,
                "tags": tags
            })
        
        # Import contacts
        result = repo.import_contacts(user_id, contacts_data)
        
        return ImportCSVResponse(
            imported=result["imported"],
            updated=result["updated"],
            skipped=result["skipped"],
            errors=result.get("errors", [])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error importing CSV: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing CSV: {str(e)}"
        )


# ============================================================================
# 7. GET /contacts/tags - List all unique tags
# ============================================================================

@app.get("/contacts/tags", response_model=TagListResponse)
async def get_all_tags(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> TagListResponse:
    """
    Get list of all unique tag names for current user.
    
    Returns sorted list of tags with total count.
    """
    try:
        repo = ContactRepository(db)
        tags = repo.get_all_tags(user_id)
        
        return TagListResponse(
            tags=tags,
            total=len(tags)
        )
    
    except Exception as e:
        logger.error(f"Error getting tags: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error getting tags"
        )


# ============================================================================
# 8. POST /contacts/deduplicate - Find and merge duplicates
# ============================================================================

@app.post("/contacts/deduplicate", response_model=DeduplicateResponse)
async def deduplicate_contacts(
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db)
) -> DeduplicateResponse:
    """
    Find contacts with duplicate phones and soft-delete older ones.
    
    Logic:
    - Finds all groups of contacts with the same phone
    - Within each group, keeps the newest (latest created_at)
    - Soft-deletes the older ones
    
    Returns count of merged groups and deleted contacts.
    """
    try:
        repo = ContactRepository(db)
        result = repo.deduplicate_contacts(user_id)
        
        return DeduplicateResponse(
            merged=result["merged"],
            deleted=result["deleted"]
        )
    
    except Exception as e:
        logger.error(f"Error deduplicating contacts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deduplicating contacts"
        )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return {
        "detail": exc.detail,
        "status_code": exc.status_code
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
