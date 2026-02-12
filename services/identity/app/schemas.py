"""
Esquemas Pydantic para request/response de las APIs.
"""

from datetime import datetime
from uuid import UUID
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field

from app.models import AuthProviderType, UserRole


# ==================== SCHEMAS BASE ====================

class TimestampedSchema(BaseModel):
    """Base para todos los schemas con timestamps."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== TENANT SCHEMAS ====================

class TenantBase(BaseModel):
    """Campos base del Tenant."""
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    logo_url: Optional[str] = None


class TenantCreate(TenantBase):
    """Schema para crear un Tenant."""
    pass


class TenantUpdate(BaseModel):
    """Schema para actualizar un Tenant."""
    name: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: Optional[bool] = None


class TenantResponse(TenantBase, TimestampedSchema):
    """Schema de respuesta para Tenant."""
    is_active: bool
    subscription_tier: str
    max_users: int


class TenantDetailResponse(TenantResponse):
    """Tenant con datos relacionados."""
    users_count: int = 0


# ==================== USER SCHEMAS ====================

class UserBase(BaseModel):
    """Campos base del User."""
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None


class UserRegister(UserBase):
    """Schema para registro tradicional."""
    password: str = Field(..., min_length=8, max_length=255)


class UserGoogleRegister(BaseModel):
    """Schema para registro con Google OAuth."""
    id_token: str
    tenant_id: Optional[UUID] = None


class UserLogin(BaseModel):
    """Schema para login."""
    email: EmailStr
    password: str


class UserResponse(UserBase, TimestampedSchema):
    """Schema de respuesta para User."""
    is_active: bool
    is_email_verified: bool
    preferred_language: str
    timezone: str
    login_count: int


class UserDetailResponse(UserResponse):
    """User con datos relacionados."""
    tenants: List[TenantResponse] = []
    auth_providers: List['AuthProviderResponse'] = []


class UserUpdate(BaseModel):
    """Schema para actualizar User."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = None
    timezone: Optional[str] = None


class ChangePassword(BaseModel):
    """Schema para cambiar contraseña."""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=255)


# ==================== AUTH PROVIDER SCHEMAS ====================

class AuthProviderResponse(TimestampedSchema):
    """Schema de respuesta para AuthProvider."""
    user_id: UUID
    provider: AuthProviderType
    provider_email: Optional[str] = None
    is_primary: bool
    last_used_at: Optional[datetime] = None


# ==================== PASSWORD RESET SCHEMAS ====================

class PasswordResetRequest(BaseModel):
    """Schema para solicitar reset de contraseña."""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Schema para confirmar reset de contraseña."""
    token: str
    new_password: str = Field(..., min_length=8, max_length=255)


class PasswordResetResponse(BaseModel):
    """Response para reset de contraseña."""
    message: str
    email: str


# ==================== EMAIL VERIFICATION SCHEMAS ====================

class EmailVerificationRequest(BaseModel):
    """Schema para solicitar verificación de email."""
    email: EmailStr


class EmailVerificationConfirm(BaseModel):
    """Schema para confirmar verificación de email."""
    token: str


# ==================== TOKEN SCHEMAS ====================

class TokenResponse(BaseModel):
    """Schema de token JWT."""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Payload del token JWT."""
    user_id: UUID
    tenant_id: UUID
    role: UserRole
    email: str


# ==================== USER-TENANT SCHEMAS ====================

class UserTenantRole(BaseModel):
    """Schema para asignar rol a usuario en tenant."""
    user_id: UUID
    role: UserRole


class InviteUserRequest(BaseModel):
    """Schema para invitar usuario a tenant."""
    email: EmailStr
    role: UserRole = UserRole.USER


# ==================== ERROR SCHEMAS ====================

class ErrorResponse(BaseModel):
    """Schema de respuesta de error."""
    detail: str
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Update forward references
UserDetailResponse.model_rebuild()
