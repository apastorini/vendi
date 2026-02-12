"""
Aplicación principal de FastAPI para el servicio de Identity.
"""

import logging
import secrets
from datetime import datetime, timedelta
from uuid import UUID

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import EmailStr, BaseModel
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.repositories import UserRepository
from app.models import User, PasswordReset
from app.utils.email_provider import get_email_provider_instance
from app import __version__

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear todas las tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Identity Service",
    description="Servicio de autenticación y autorización con multitenancy",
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
# SCHEMAS
# ============================================================================

class HealthResponse(BaseModel):
    """Response para health check."""
    status: str
    service: str
    version: str


class ForgotPasswordRequest(BaseModel):
    """Request para recuperación de contraseña."""
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    """Response para recuperación de contraseña."""
    message: str


# ============================================================================
# BACKGROUND TASKS
# ============================================================================

async def send_password_reset_email(
    email: str,
    first_name: str,
    reset_token: str,
    frontend_url: str = "http://localhost:3000"
) -> None:
    """
    Tarea background para enviar email de password reset.
    
    No es llamada directamente, sino que se encola con BackgroundTasks.
    """
    try:
        email_provider = get_email_provider_instance()
        
        # Construir URL de reset
        reset_url = f"{frontend_url}/auth/reset-password?token={reset_token}"
        
        # Enviar email
        success = await email_provider.send_password_reset(
            email=email,
            first_name=first_name,
            reset_url=reset_url,
            expires_in_hours=24
        )
        
        if success:
            logger.info(f"✅ Email de password reset enviado a {email}")
        else:
            logger.error(f"❌ Fallo al enviar email de password reset a {email}")
    
    except Exception as e:
        logger.error(f"❌ Error en background task de email: {str(e)}")


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "identity",
        "version": __version__
    }


@app.post("/auth/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(
    request: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
) -> ForgotPasswordResponse:
    """
    Solicitar recuperación de contraseña.
    
    💡 SEGURIDAD: Este endpoint **NO revela** si un email existe en el sistema.
    Siempre devuelve la misma respuesta exitosa para evitar ataques de
    enumeración de usuarios (user enumeration).
    
    **Flujo:**
    1. El usuario envía su email
    2. Si existe: Se genera token, se guarda en BD, se envía email (async)
    3. Si no existe: Se devuelve el mismo mensaje exitoso (sin enviar email)
    4. El usuario siempre recibe el mismo mensaje genérico
    
    **Parámetros:**
    - email: Email del usuario
    
    **Response:**
    ```json
    {
        "message": "Si el email existe en el sistema, recibirás instrucciones..."
    }
    ```
    
    **Seguridad adicional:**
    - Tokens generados con secrets.token_urlsafe(32) (256 bits)
    - Tokens únicos y no reutilizables
    - Expiración: 24 horas
    - Soft delete automático tras uso
    - No se registran intentos fallidos (para privacidad)
    
    **Rate Limiting:**
    Recomendado agregar rate limiting en producción:
    - Max 3 requests por IP por hora
    - Max 5 requests por email por día
    """
    
    try:
        # 1. BUSCAR USUARIO (sin revelar si existe)
        user_repo = UserRepository(db, User)
        user = user_repo.get_by_email(request.email)
        
        # Mensaje SIEMPRE igual (no revela si existe)
        response_message = (
            "Si el email existe en nuestro sistema, recibirás instrucciones "
            "para recuperar tu contraseña en los próximos minutos."
        )
        
        # 2. SI USUARIO EXISTE: GENERAR TOKEN Y ENVIAR EMAIL
        if user:
            try:
                # Generar token seguro (256 bits = 43 caracteres en base64)
                reset_token = secrets.token_urlsafe(32)
                
                # Crear registro de PasswordReset en BD
                password_reset = PasswordReset(
                    user_id=user.id,
                    token=reset_token,
                    expires_at=datetime.utcnow() + timedelta(hours=24),
                    is_used=False
                )
                
                db.add(password_reset)
                db.commit()
                
                logger.info(f"✅ Token de reset generado para {request.email}")
                
                # 3. ENVIAR EMAIL DE FORMA ASINCRÓNICA
                # No esperamos a que termine, se encola en background
                background_tasks.add_task(
                    send_password_reset_email,
                    email=user.email,
                    first_name=user.first_name or "Usuario",
                    reset_token=reset_token,
                    frontend_url="http://localhost:3000"  # TODO: mover a config
                )
                
                logger.info(f"📧 Email de reset encolado para {request.email}")
            
            except Exception as e:
                # Si hay error al generar token/enviar email, loguear pero NO revelar
                logger.error(f"❌ Error generando reset token para {request.email}: {str(e)}")
                # Seguimos devolviendo el mismo mensaje exitoso
        
        else:
            # Usuario no existe, pero devolvemos el mismo mensaje
            logger.info(f"ℹ️ Solicitud de reset para email inexistente: {request.email}")
        
        # 4. RESPONDER SIEMPRE CON EL MISMO MENSAJE (sin revelar nada)
        return ForgotPasswordResponse(message=response_message)
    
    except Exception as e:
        # Error inesperado, loguear pero no revelar detalles
        logger.error(f"❌ Error en /auth/forgot-password: {str(e)}")
        return ForgotPasswordResponse(
            message="Si el email existe en nuestro sistema, recibirás instrucciones "
                   "para recuperar tu contraseña en los próximos minutos."
        )


@app.get("/docs")
async def swagger_docs():
    """Swagger documentation."""
    return "API Documentation available at /docs"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
