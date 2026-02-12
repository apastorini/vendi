"""
Utilidades de seguridad: JWT, password hashing, etc.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import os
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import ValidationError

from app.models import UserRole

# Configuración
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


# ==================== PASSWORD UTILITIES ====================

def hash_password(password: str) -> str:
    """Hashear contraseña con bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verificar contraseña contra hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ==================== JWT UTILITIES ====================

def create_access_token(
    user_id: UUID,
    tenant_id: UUID,
    email: str,
    role: UserRole,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Crear token JWT de acceso.
    
    Args:
        user_id: ID del usuario
        tenant_id: ID del tenant
        email: Email del usuario
        role: Rol del usuario en el tenant
        expires_delta: Tiempo de expiración (default: 30 minutos)
    
    Returns:
        Token JWT
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    expire = datetime.now(timezone.utc) + expires_delta
    
    payload = {
        "user_id": str(user_id),
        "tenant_id": str(tenant_id),
        "email": email,
        "role": role.value,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    }
    
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(
    user_id: UUID,
    tenant_id: UUID,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Crear token JWT de refresco.
    
    Args:
        user_id: ID del usuario
        tenant_id: ID del tenant
        expires_delta: Tiempo de expiración (default: 7 días)
    
    Returns:
        Token JWT de refresco
    """
    if expires_delta is None:
        expires_delta = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    expire = datetime.now(timezone.utc) + expires_delta
    
    payload = {
        "user_id": str(user_id),
        "tenant_id": str(tenant_id),
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "refresh"
    }
    
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """
    Verificar y decodificar token JWT.
    
    Args:
        token: Token JWT
        token_type: Tipo de token esperado ("access" o "refresh")
    
    Returns:
        Payload decodificado o None si es inválido
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Verificar tipo de token
        if payload.get("type") != token_type:
            return None
        
        return payload
    
    except JWTError:
        return None


def decode_token_insecure(token: str) -> Optional[Dict[str, Any]]:
    """
    Decodificar token sin verificar firma (solo para debugging).
    ¡NO USAR EN PRODUCCIÓN!
    """
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        return payload
    except JWTError:
        return None


# ==================== VALIDATION UTILITIES ====================

def is_token_expired(payload: Dict[str, Any]) -> bool:
    """Verificar si token está expirado."""
    exp = payload.get("exp")
    if not exp:
        return True
    
    exp_datetime = datetime.fromtimestamp(exp, tz=timezone.utc)
    return datetime.now(timezone.utc) > exp_datetime


def validate_token_payload(payload: Dict[str, Any]) -> bool:
    """Validar que el token tenga todos los campos requeridos."""
    required_fields = {"user_id", "tenant_id", "exp", "iat", "type"}
    return required_fields.issubset(payload.keys())


# ==================== TOKEN REFRESH UTILITIES ====================

def refresh_access_token(refresh_token: str) -> Optional[str]:
    """
    Generar nuevo access token desde un refresh token válido.
    
    Args:
        refresh_token: Token de refresco
    
    Returns:
        Nuevo access token o None si el refresh token es inválido
    """
    payload = verify_token(refresh_token, token_type="refresh")
    if not payload:
        return None
    
    try:
        user_id = UUID(payload["user_id"])
        tenant_id = UUID(payload["tenant_id"])
        
        # El email no está en el refresh token, se debería obtener de BD
        # Por ahora retornamos None y el cliente debe re-autenticar
        return None
    
    except (ValueError, KeyError):
        return None


# ==================== SECURITY HEADERS ====================

def get_security_headers() -> Dict[str, str]:
    """
    Obtener headers de seguridad para respuestas HTTP.
    """
    return {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Content-Security-Policy": "default-src 'self'",
    }
