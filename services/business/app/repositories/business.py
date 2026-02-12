from sqlalchemy.orm import Session
from sqlalchemy import and_
from uuid import UUID
from typing import List, Optional, Tuple
from datetime import datetime

from ..models import Business
from ..schemas import BusinessCreate, BusinessUpdate


class BusinessRepository:
    """Repository for Business operations"""

    @staticmethod
    def create_business(db: Session, user_id: UUID, business: BusinessCreate) -> Business:
        """Create a new business"""
        db_business = Business(
            user_id=user_id,
            name=business.name,
            slug=business.slug,
            description=business.description,
            phone=business.phone,
            website=business.website,
            logo_url=business.logo_url,
        )
        db.add(db_business)
        db.commit()
        db.refresh(db_business)
        return db_business

    @staticmethod
    def get_business(db: Session, user_id: UUID, business_id: UUID) -> Optional[Business]:
        """Get business by ID (RLS: user_id)"""
        return db.query(Business).filter(
            and_(
                Business.id == business_id,
                Business.user_id == user_id,
                Business.is_deleted == False
            )
        ).first()

    @staticmethod
    def list_businesses(
        db: Session,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Business], int]:
        """List businesses with pagination (RLS: user_id)"""
        query = db.query(Business).filter(
            and_(
                Business.user_id == user_id,
                Business.is_deleted == False
            )
        )

        total = query.count()
        businesses = query.order_by(Business.created_at.desc()).offset(skip).limit(limit).all()

        return businesses, total

    @staticmethod
    def update_business(
        db: Session,
        user_id: UUID,
        business_id: UUID,
        business_update: BusinessUpdate
    ) -> Optional[Business]:
        """Update business (RLS: user_id)"""
        db_business = BusinessRepository.get_business(db, user_id, business_id)
        if not db_business:
            return None

        # Update fields
        if business_update.name is not None:
            db_business.name = business_update.name
        if business_update.slug is not None:
            db_business.slug = business_update.slug
        if business_update.description is not None:
            db_business.description = business_update.description
        if business_update.phone is not None:
            db_business.phone = business_update.phone
        if business_update.website is not None:
            db_business.website = business_update.website
        if business_update.logo_url is not None:
            db_business.logo_url = business_update.logo_url
        if business_update.is_active is not None:
            db_business.is_active = business_update.is_active

        db_business.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_business)
        return db_business

    @staticmethod
    def delete_business(db: Session, user_id: UUID, business_id: UUID) -> bool:
        """Soft delete business (RLS: user_id)"""
        db_business = BusinessRepository.get_business(db, user_id, business_id)
        if not db_business:
            return False

        db_business.is_deleted = True
        db_business.updated_at = datetime.utcnow()
        db.commit()
        return True
