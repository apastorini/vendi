"""
Modelos de usuario, tenant y autenticación.
Soporta multitenancy y múltiples proveedores de autenticación.
"""

from datetime import datetime, timedelta
from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Integer,
    UniqueConstraint, Index, Table, Enum, Text
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from enum import Enum as PyEnum

from app.database import Base
from app.models.base import BaseModel


class AuthProviderType(PyEnum):
    """Tipos de proveedores de autenticación."""
    EMAIL = "email"
    GOOGLE = "google"
    FACEBOOK = "facebook"
    LINKEDIN = "linkedin"


class UserRole(PyEnum):
    """Roles de usuario dentro de un tenant."""
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


# Tabla de asociación many-to-many: Usuario -> Tenant
user_tenant_association = Table(
    'user_tenant',
    Base.metadata,
    Column('user_id', UUID(as_uuid=True), ForeignKey('user.id', ondelete='CASCADE'), primary_key=True),
    Column('tenant_id', UUID(as_uuid=True), ForeignKey('tenant.id', ondelete='CASCADE'), primary_key=True),
    Column('role', Enum(UserRole), default=UserRole.USER, nullable=False),
    Column('created_at', DateTime, default=datetime.utcnow),
    Column('updated_at', DateTime, default=datetime.utcnow, onupdate=datetime.utcnow),
    Index('idx_user_tenant', 'user_id', 'tenant_id'),
)


class Tenant(BaseModel):
    """
    Representa un emprendimiento u organización.
    Cada tenant es aislado de los demás (multitenancy).
    """
    
    __tablename__ = 'tenant'
    
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    logo_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    subscription_tier = Column(String(50), default='free', nullable=False)  # free, pro, enterprise
    max_users = Column(Integer, default=5, nullable=False)
    
    # Relaciones
    users = relationship(
        "User",
        secondary=user_tenant_association,
        back_populates="tenants",
        cascade="all, delete"
    )
    
    __table_args__ = (
        Index('idx_tenant_active', 'is_active'),
        Index('idx_tenant_slug', 'slug'),
    )
    
    def __repr__(self):
        return f"<Tenant id={self.id} name={self.name}>"


class User(BaseModel):
    """
    Representa un usuario del sistema.
    Un usuario puede estar asociado a múltiples tenants (emprendimientos).
    """
    
    __tablename__ = 'user'
    
    # Información básica
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    
    # Autenticación
    password_hash = Column(String(255), nullable=True)  # NULL si usa OAuth
    is_email_verified = Column(Boolean, default=False, nullable=False)
    email_verified_at = Column(DateTime, nullable=True)
    
    # Estado
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    last_login_at = Column(DateTime, nullable=True)
    login_count = Column(Integer, default=0)
    
    # Preferencias
    preferred_language = Column(String(10), default='es', nullable=False)
    timezone = Column(String(50), default='UTC', nullable=False)
    
    # Relaciones
    tenants = relationship(
        "Tenant",
        secondary=user_tenant_association,
        back_populates="users",
        cascade="all, delete"
    )
    auth_providers = relationship(
        "AuthProvider",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    password_resets = relationship(
        "PasswordReset",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        Index('idx_user_email', 'email'),
        Index('idx_user_active', 'is_active'),
        Index('idx_user_verified', 'is_email_verified'),
    )
    
    def __repr__(self):
        return f"<User id={self.id} email={self.email}>"


class AuthProvider(BaseModel):
    """
    Almacena información de múltiples proveedores de autenticación
    para un usuario (email, Google, Facebook, LinkedIn).
    """
    
    __tablename__ = 'auth_provider'
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    provider = Column(Enum(AuthProviderType), nullable=False)
    provider_user_id = Column(String(255), nullable=False)  # ID del usuario en el proveedor
    provider_email = Column(String(255), nullable=True)
    provider_data = Column(Text, nullable=True)  # JSON con datos adicionales
    is_primary = Column(Boolean, default=False, nullable=False)
    last_used_at = Column(DateTime, nullable=True)
    
    # Relación
    user = relationship("User", back_populates="auth_providers")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'provider', 'provider_user_id', name='uq_user_provider'),
        Index('idx_provider_user', 'user_id'),
        Index('idx_provider_type', 'provider'),
        Index('idx_provider_id', 'provider_user_id'),
    )
    
    def __repr__(self):
        return f"<AuthProvider user_id={self.user_id} provider={self.provider}>"


class PasswordReset(BaseModel):
    """
    Tokens de recuperación de contraseña.
    Se eliminan automáticamente después de 24 horas.
    """
    
    __tablename__ = 'password_reset'
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    token = Column(String(255), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    used_at = Column(DateTime, nullable=True)
    
    # Relación
    user = relationship("User", back_populates="password_resets")
    
    __table_args__ = (
        Index('idx_reset_user', 'user_id'),
        Index('idx_reset_token', 'token'),
        Index('idx_reset_expires', 'expires_at'),
    )
    
    def is_valid(self) -> bool:
        """Verificar si el token sigue siendo válido."""
        return (
            not self.is_used
            and self.expires_at > datetime.utcnow()
        )
    
    def __repr__(self):
        return f"<PasswordReset user_id={self.user_id} expires_at={self.expires_at}>"


class EmailVerification(BaseModel):
    """
    Tokens para verificación de email.
    Se eliminan automáticamente después de 7 días.
    """
    
    __tablename__ = 'email_verification'
    
    user_id = Column(UUID(as_uuid=True), ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    email = Column(String(255), nullable=False)
    token = Column(String(255), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_verification_user', 'user_id'),
        Index('idx_verification_token', 'token'),
        Index('idx_verification_expires', 'expires_at'),
    )
    
    def is_valid(self) -> bool:
        """Verificar si el token sigue siendo válido."""
        return (
            not self.is_used
            and self.expires_at > datetime.utcnow()
        )
    
    def __repr__(self):
        return f"<EmailVerification user_id={self.user_id} email={self.email}>"


# Alias para Row-Level Security (RLS) - usado en consultas
def apply_tenant_filter(query, user_id: str, tenant_id: str):
    """
    Helper para aplicar filtro de tenant en consultas.
    Asegura aislamiento de datos por tenant (multitenancy).
    
    Uso:
        query = apply_tenant_filter(session.query(User), user_id, tenant_id)
    """
    from sqlalchemy.orm import aliased
    
    user_tenant = aliased(user_tenant_association)
    return (
        query
        .join(user_tenant, User.id == user_tenant.c.user_id)
        .filter(user_tenant.c.tenant_id == tenant_id)
    )
