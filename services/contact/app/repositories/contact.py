"""
ContactRepository: CRUD operations and business logic for contacts.
"""

from datetime import datetime
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import and_, or_, func
from sqlalchemy.orm import Session

from app.models.contact import Contact, ContactTag


class ContactRepository:
    """Repository for Contact CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ============================================================================
    # CREATE
    # ============================================================================
    
    def create_contact(
        self,
        user_id: UUID,
        phone: str,
        email: Optional[str] = None,
        name: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Contact:
        """Create a new contact."""
        contact = Contact(
            user_id=user_id,
            phone=phone,
            email=email,
            name=name
        )
        self.db.add(contact)
        self.db.flush()  # Get the ID
        
        # Add tags if provided
        if tags:
            for tag_name in tags:
                self.add_tag(contact.id, user_id, tag_name)
        
        self.db.commit()
        self.db.refresh(contact)
        return contact
    
    def add_tag(self, contact_id: UUID, user_id: UUID, tag_name: str) -> ContactTag:
        """Add a tag to a contact."""
        # Check if tag already exists
        existing = self.db.query(ContactTag).filter(
            and_(
                ContactTag.contact_id == contact_id,
                ContactTag.tag_name == tag_name
            )
        ).first()
        
        if existing:
            return existing
        
        tag = ContactTag(
            contact_id=contact_id,
            user_id=user_id,
            tag_name=tag_name
        )
        self.db.add(tag)
        return tag
    
    # ============================================================================
    # READ
    # ============================================================================
    
    def get_by_id(self, contact_id: UUID, user_id: UUID) -> Optional[Contact]:
        """Get a contact by ID (with RLS)."""
        return self.db.query(Contact).filter(
            and_(
                Contact.id == contact_id,
                Contact.user_id == user_id,
                Contact.deleted_at.is_(None)
            )
        ).first()
    
    def get_by_phone(self, user_id: UUID, phone: str) -> Optional[Contact]:
        """Get a contact by phone for a user."""
        return self.db.query(Contact).filter(
            and_(
                Contact.user_id == user_id,
                Contact.phone == phone,
                Contact.deleted_at.is_(None)
            )
        ).first()
    
    def list_contacts(
        self,
        user_id: UUID,
        page: int = 1,
        page_size: int = 50,
        search: Optional[str] = None
    ) -> Tuple[List[Contact], int]:
        """
        List contacts with pagination and optional search.
        Returns (contacts, total_count)
        """
        query = self.db.query(Contact).filter(
            and_(
                Contact.user_id == user_id,
                Contact.deleted_at.is_(None)
            )
        )
        
        # Apply search filter if provided
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Contact.phone.ilike(search_term),
                    Contact.email.ilike(search_term),
                    Contact.name.ilike(search_term)
                )
            )
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * page_size
        contacts = query.order_by(Contact.created_at.desc()).offset(offset).limit(page_size).all()
        
        return contacts, total
    
    def get_all_tags(self, user_id: UUID) -> List[str]:
        """Get all unique tag names for a user."""
        tags = self.db.query(ContactTag.tag_name).filter(
            ContactTag.user_id == user_id
        ).distinct().order_by(ContactTag.tag_name).all()
        
        return [tag[0] for tag in tags]
    
    # ============================================================================
    # UPDATE
    # ============================================================================
    
    def update_contact(
        self,
        contact_id: UUID,
        user_id: UUID,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        name: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[Contact]:
        """Update a contact by ID (with RLS)."""
        contact = self.get_by_id(contact_id, user_id)
        if not contact:
            return None
        
        if phone is not None:
            contact.phone = phone
        if email is not None:
            contact.email = email
        if name is not None:
            contact.name = name
        
        contact.updated_at = datetime.utcnow()
        
        # Handle tags
        if tags is not None:
            # Remove old tags
            self.db.query(ContactTag).filter(
                ContactTag.contact_id == contact_id
            ).delete()
            
            # Add new tags
            for tag_name in tags:
                self.add_tag(contact_id, user_id, tag_name)
        
        self.db.commit()
        self.db.refresh(contact)
        return contact
    
    # ============================================================================
    # DELETE
    # ============================================================================
    
    def soft_delete_contact(self, contact_id: UUID, user_id: UUID) -> bool:
        """
        Soft delete a contact (set deleted_at).
        Returns True if successful, False if not found.
        """
        contact = self.get_by_id(contact_id, user_id)
        if not contact:
            return False
        
        contact.deleted_at = datetime.utcnow()
        self.db.commit()
        return True
    
    # ============================================================================
    # BULK OPERATIONS
    # ============================================================================
    
    def import_contacts(
        self,
        user_id: UUID,
        contacts_data: List[dict]
    ) -> dict:
        """
        Import multiple contacts from CSV data.
        
        contact_data format: [
            {"phone": "+12125551234", "email": "...", "name": "...", "tags": [...]},
            ...
        ]
        
        Returns:
            {
                "imported": int,
                "updated": int,
                "skipped": int,
                "errors": [str]
            }
        """
        imported = 0
        updated = 0
        skipped = 0
        errors = []
        
        for idx, data in enumerate(contacts_data):
            try:
                phone = data.get("phone", "").strip()
                email = data.get("email", "").strip() or None
                name = data.get("name", "").strip() or None
                tags = data.get("tags", [])
                
                # Skip if no phone
                if not phone:
                    skipped += 1
                    continue
                
                # Check if contact exists
                existing = self.get_by_phone(user_id, phone)
                
                if existing:
                    # Update existing
                    existing.email = email
                    existing.name = name
                    existing.updated_at = datetime.utcnow()
                    
                    if tags:
                        # Remove old tags
                        self.db.query(ContactTag).filter(
                            ContactTag.contact_id == existing.id
                        ).delete()
                        
                        # Add new tags
                        for tag_name in tags:
                            self.add_tag(existing.id, user_id, tag_name)
                    
                    updated += 1
                else:
                    # Create new
                    self.create_contact(user_id, phone, email, name, tags)
                    imported += 1
                
            except Exception as e:
                errors.append(f"Row {idx + 1}: {str(e)}")
                skipped += 1
        
        self.db.commit()
        
        return {
            "imported": imported,
            "updated": updated,
            "skipped": skipped,
            "errors": errors
        }
    
    def deduplicate_contacts(self, user_id: UUID) -> dict:
        """
        Find duplicate contacts (same phone) and soft-delete older ones.
        
        Returns:
            {
                "merged": int (number of duplicate groups found),
                "deleted": int (number of contacts soft-deleted)
            }
        """
        # Find phones with more than one contact
        duplicate_phones = self.db.query(Contact.phone).filter(
            and_(
                Contact.user_id == user_id,
                Contact.deleted_at.is_(None)
            )
        ).group_by(Contact.phone).having(
            func.count(Contact.id) > 1
        ).all()
        
        merged = len(duplicate_phones)
        deleted = 0
        
        for (phone,) in duplicate_phones:
            # Get all contacts with this phone, ordered by created_at (keep newest)
            duplicates = self.db.query(Contact).filter(
                and_(
                    Contact.user_id == user_id,
                    Contact.phone == phone,
                    Contact.deleted_at.is_(None)
                )
            ).order_by(Contact.created_at.asc()).all()
            
            # Keep the first (oldest, will update), delete the rest
            for old_contact in duplicates[1:]:
                old_contact.deleted_at = datetime.utcnow()
                deleted += 1
        
        self.db.commit()
        
        return {
            "merged": merged,
            "deleted": deleted
        }
