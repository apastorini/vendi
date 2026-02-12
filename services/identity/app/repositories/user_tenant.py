"""
Servicio de usuario con lógica de negocio.
"""

from uuid import UUID
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models import User, AuthProvider, AuthProviderType, Tenant
from app.repositories import BaseRepository
from app.utils import hash_password, verify_password


class UserRepository(BaseRepository[User]):
    """Repositorio especializado para Usuario."""
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Obtener usuario por email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_by_email_or_none(self, email: str) -> Optional[User]:
        """Obtener usuario por email (alias)."""
        return self.get_by_email(email)
    
    def list_active(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Listar solo usuarios activos."""
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Listar usuarios de un tenant específico."""
        from app.models import user_tenant_association
        
        return (
            self.db.query(User)
            .join(user_tenant_association)
            .filter(user_tenant_association.c.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def email_exists(self, email: str) -> bool:
        """Verificar si email existe."""
        return self.db.query(User).filter(User.email == email).first() is not None
    
    def verify_password(self, user: User, password: str) -> bool:
        """Verificar contraseña de usuario."""
        if not user.password_hash:
            return False
        return verify_password(password, user.password_hash)
    
    def create_with_password(
        self,
        email: str,
        password: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        **kwargs
    ) -> User:
        """Crear usuario con contraseña hasheada."""
        user = User(
            email=email,
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            **kwargs
        )
        return self.create(user)
    
    def create_oauth_user(
        self,
        email: str,
        provider: AuthProviderType,
        provider_user_id: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        **kwargs
    ) -> User:
        """
        Crear usuario desde OAuth sin contraseña.
        """
        user = User(
            email=email,
            password_hash=None,  # OAuth no requiere password
            is_email_verified=True,  # OAuth verifica email
            first_name=first_name,
            last_name=last_name,
            **kwargs
        )
        user = self.create(user)
        
        # Crear AuthProvider asociado
        auth_provider = AuthProvider(
            user_id=user.id,
            provider=provider,
            provider_user_id=provider_user_id,
            provider_email=email,
            is_primary=True
        )
        self.db.add(auth_provider)
        self.db.commit()
        
        return user
    
    def get_with_tenants(self, user_id: UUID) -> Optional[User]:
        """Obtener usuario con sus tenants cargados."""
        user = self.get_by_id(user_id)
        if user:
            # Cargar relación de tenants
            _ = user.tenants
        return user
    
    def get_with_auth_providers(self, user_id: UUID) -> Optional[User]:
        """Obtener usuario con sus auth providers."""
        user = self.get_by_id(user_id)
        if user:
            _ = user.auth_providers
        return user


class TenantRepository(BaseRepository[Tenant]):
    """Repositorio especializado para Tenant."""
    
    def get_by_slug(self, slug: str) -> Optional[Tenant]:
        """Obtener tenant por slug."""
        return self.db.query(Tenant).filter(Tenant.slug == slug).first()
    
    def list_active(self, skip: int = 0, limit: int = 100) -> List[Tenant]:
        """Listar solo tenants activos."""
        return (
            self.db.query(Tenant)
            .filter(Tenant.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def list_by_user(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Tenant]:
        """Listar tenants de un usuario específico."""
        from app.models import user_tenant_association
        
        return (
            self.db.query(Tenant)
            .join(user_tenant_association)
            .filter(user_tenant_association.c.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def slug_exists(self, slug: str, exclude_id: Optional[UUID] = None) -> bool:
        """Verificar si slug existe."""
        query = self.db.query(Tenant).filter(Tenant.slug == slug)
        if exclude_id:
            query = query.filter(Tenant.id != exclude_id)
        return query.first() is not None
    
    def get_user_count(self, tenant_id: UUID) -> int:
        """Contar usuarios en un tenant."""
        from app.models import user_tenant_association
        
        return (
            self.db.query(user_tenant_association)
            .filter(user_tenant_association.c.tenant_id == tenant_id)
            .count()
        )
    
    def is_at_user_limit(self, tenant_id: UUID) -> bool:
        """Verificar si tenant está en límite de usuarios."""
        tenant = self.get_by_id(tenant_id)
        if not tenant:
            return True
        
        user_count = self.get_user_count(tenant_id)
        return user_count >= tenant.max_users
    
    def get_with_users(self, tenant_id: UUID) -> Optional[Tenant]:
        """Obtener tenant con usuarios cargados."""
        tenant = self.get_by_id(tenant_id)
        if tenant:
            _ = tenant.users
        return tenant
