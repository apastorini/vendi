"""
Email Provider - Abstracción pluggable para diferentes servicios de email.

Arquitectura:
- BaseEmailProvider: Clase abstracta que define la interfaz
- ResendEmailProvider: Implementación con Resend SDK
- EmailTemplates: Enums y funciones para templates de email
- get_email_provider(): Factory function que retorna el proveedor configurado

Ventaja: Fácil cambiar a otro proveedor (SendGrid, Mailgun, etc.)
simplemente creando una nueva clase que extienda BaseEmailProvider.
"""

import os
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


# ============================================================================
# TIPOS Y ENUMS
# ============================================================================

class EmailTemplate(Enum):
    """Tipos de plantillas de email disponibles."""
    WELCOME = "welcome"
    PASSWORD_RESET = "password_reset"
    EMAIL_VERIFICATION = "email_verification"
    INVITE_USER = "invite_user"
    PASSWORD_CHANGED = "password_changed"


@dataclass
class EmailMessage:
    """Estructura para enviar un email."""
    to: str
    subject: str
    html: str
    text: Optional[str] = None
    from_email: Optional[str] = None
    from_name: Optional[str] = None
    reply_to: Optional[str] = None
    tags: Optional[Dict[str, str]] = None


# ============================================================================
# INTERFAZ ABSTRACTA
# ============================================================================

class BaseEmailProvider(ABC):
    """
    Clase abstracta para proveedores de email.
    
    Cualquier nuevo proveedor debe extender esta clase e implementar
    los métodos abstractos.
    """
    
    @abstractmethod
    async def send(self, message: EmailMessage) -> bool:
        """
        Enviar un email.
        
        Args:
            message: EmailMessage con datos del email
        
        Returns:
            True si se envió exitosamente, False en caso contrario
        """
        pass
    
    @abstractmethod
    async def send_welcome(
        self,
        email: str,
        first_name: str,
        verify_email_url: str
    ) -> bool:
        """Enviar email de bienvenida."""
        pass
    
    @abstractmethod
    async def send_password_reset(
        self,
        email: str,
        first_name: str,
        reset_url: str,
        expires_in_hours: int = 24
    ) -> bool:
        """Enviar email de recuperación de contraseña."""
        pass
    
    @abstractmethod
    async def send_email_verification(
        self,
        email: str,
        verification_url: str,
        expires_in_days: int = 7
    ) -> bool:
        """Enviar email de verificación."""
        pass


# ============================================================================
# IMPLEMENTACIÓN CON RESEND
# ============================================================================

class ResendEmailProvider(BaseEmailProvider):
    """
    Implementación del Email Provider usando Resend SDK.
    
    Resend es un servicio de email transaccional moderno, simple y confiable.
    Documentación: https://resend.com/docs
    
    Requiere:
    - pip install resend
    - RESEND_API_KEY en variables de entorno
    """
    
    def __init__(self):
        """Inicializar el proveedor de Resend."""
        self.api_key = os.getenv("RESEND_API_KEY")
        self.from_email = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
        self.from_name = os.getenv("EMAIL_FROM_NAME", "Vendi")
        self.frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        
        if not self.api_key:
            logger.warning(
                "⚠️ RESEND_API_KEY no configurada. "
                "Los emails no se enviarán. "
                "Configura la variable de entorno RESEND_API_KEY."
            )
        
        # Importar Resend SDK solo si se usa (lazy import)
        try:
            from resend import Resend
            self.resend_client = Resend(api_key=self.api_key) if self.api_key else None
        except ImportError:
            logger.error(
                "❌ Resend SDK no instalado. "
                "Instala con: pip install resend"
            )
            self.resend_client = None
    
    async def send(self, message: EmailMessage) -> bool:
        """
        Enviar email mediante Resend API.
        
        Args:
            message: EmailMessage con datos del email
        
        Returns:
            True si se envió exitosamente
        """
        if not self.resend_client:
            logger.error("❌ Resend client no disponible")
            return False
        
        try:
            response = self.resend_client.emails.send({
                "from": f"{message.from_name or self.from_name} <{message.from_email or self.from_email}>",
                "to": message.to,
                "subject": message.subject,
                "html": message.html,
                "text": message.text or self._html_to_text(message.html),
                "reply_to": message.reply_to or self.from_email,
                "tags": message.tags or {}
            })
            
            if response and response.get("id"):
                logger.info(
                    f"✅ Email enviado exitosamente a {message.to}",
                    extra={"email_id": response["id"]}
                )
                return True
            else:
                logger.error(
                    f"❌ Error al enviar email a {message.to}: {response}"
                )
                return False
        
        except Exception as e:
            logger.error(
                f"❌ Excepción al enviar email a {message.to}: {str(e)}"
            )
            return False
    
    async def send_welcome(
        self,
        email: str,
        first_name: str,
        verify_email_url: str
    ) -> bool:
        """Enviar email de bienvenida."""
        html_content = self._get_welcome_template(first_name, verify_email_url)
        
        message = EmailMessage(
            to=email,
            subject=f"¡Bienvenido a Vendi, {first_name}! 🚀",
            html=html_content,
            tags={"type": "welcome"}
        )
        
        return await self.send(message)
    
    async def send_password_reset(
        self,
        email: str,
        first_name: str,
        reset_url: str,
        expires_in_hours: int = 24
    ) -> bool:
        """Enviar email de recuperación de contraseña."""
        html_content = self._get_password_reset_template(
            first_name,
            reset_url,
            expires_in_hours
        )
        
        message = EmailMessage(
            to=email,
            subject="Recupera tu contraseña de Vendi",
            html=html_content,
            tags={"type": "password_reset"}
        )
        
        return await self.send(message)
    
    async def send_email_verification(
        self,
        email: str,
        verification_url: str,
        expires_in_days: int = 7
    ) -> bool:
        """Enviar email de verificación."""
        html_content = self._get_email_verification_template(
            verification_url,
            expires_in_days
        )
        
        message = EmailMessage(
            to=email,
            subject="Verifica tu email en Vendi",
            html=html_content,
            tags={"type": "email_verification"}
        )
        
        return await self.send(message)
    
    # ========================================================================
    # TEMPLATES (HTML)
    # ========================================================================
    
    @staticmethod
    def _get_welcome_template(first_name: str, verify_url: str) -> str:
        """Template HTML para email de bienvenida."""
        return f"""
        <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px; }}
                    .button {{ background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 20px; }}
                    .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>¡Bienvenido a Vendi! 🚀</h1>
                    </div>
                    <div class="content">
                        <h2>Hola {first_name},</h2>
                        <p>Nos alegra mucho tenerte aquí. Tu cuenta ha sido creada exitosamente.</p>
                        
                        <p>Para comenzar, verifica tu email haciendo clic en el botón de abajo:</p>
                        
                        <center>
                            <a href="{verify_url}" class="button">Verificar Email</a>
                        </center>
                        
                        <p style="color: #999; font-size: 12px; margin-top: 30px;">
                            Este enlace expira en 7 días.
                        </p>
                        
                        <hr style="border: none; border-top: 1px solid #eee; margin-top: 30px;">
                        
                        <p>¿Preguntas? <a href="mailto:soporte@vendi.app">Contáctanos</a></p>
                    </div>
                    <div class="footer">
                        <p>© 2026 Vendi. Todos los derechos reservados.</p>
                    </div>
                </div>
            </body>
        </html>
        """
    
    @staticmethod
    def _get_password_reset_template(
        first_name: str,
        reset_url: str,
        expires_in_hours: int
    ) -> str:
        """Template HTML para email de password reset."""
        return f"""
        <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #ff6b6b; color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px; }}
                    .button {{ background: #ff6b6b; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 20px; }}
                    .warning {{ border-left: 4px solid #ff6b6b; padding-left: 15px; margin: 20px 0; color: #d32f2f; }}
                    .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Recuperar Contraseña</h1>
                    </div>
                    <div class="content">
                        <h2>Hola {first_name},</h2>
                        <p>Recibimos una solicitud para recuperar tu contraseña en Vendi.</p>
                        
                        <p>Haz clic en el botón de abajo para establecer una nueva contraseña:</p>
                        
                        <center>
                            <a href="{reset_url}" class="button">Recuperar Contraseña</a>
                        </center>
                        
                        <div class="warning">
                            <strong>⚠️ Importante:</strong> Este enlace expira en {expires_in_hours} horas.
                            Si no solicitaste este cambio, ignora este correo.
                        </div>
                        
                        <p style="color: #999; font-size: 12px;">
                            Si el botón no funciona, copia y pega este enlace en tu navegador:<br>
                            <code>{reset_url}</code>
                        </p>
                        
                        <hr style="border: none; border-top: 1px solid #eee; margin-top: 30px;">
                        
                        <p>¿Preguntas? <a href="mailto:soporte@vendi.app">Contáctanos</a></p>
                    </div>
                    <div class="footer">
                        <p>© 2026 Vendi. Todos los derechos reservados.</p>
                    </div>
                </div>
            </body>
        </html>
        """
    
    @staticmethod
    def _get_email_verification_template(
        verification_url: str,
        expires_in_days: int
    ) -> str:
        """Template HTML para email de verificación."""
        return f"""
        <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #4CAF50; color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px; }}
                    .button {{ background: #4CAF50; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 20px; }}
                    .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Verifica tu Email</h1>
                    </div>
                    <div class="content">
                        <h2>¡Casi listo!</h2>
                        <p>Haz clic en el botón de abajo para verificar tu email y completar el registro:</p>
                        
                        <center>
                            <a href="{verification_url}" class="button">Verificar Email</a>
                        </center>
                        
                        <p style="color: #999; font-size: 12px; margin-top: 30px;">
                            Este enlace expira en {expires_in_days} días.
                        </p>
                        
                        <hr style="border: none; border-top: 1px solid #eee; margin-top: 30px;">
                        
                        <p>¿Preguntas? <a href="mailto:soporte@vendi.app">Contáctanos</a></p>
                    </div>
                    <div class="footer">
                        <p>© 2026 Vendi. Todos los derechos reservados.</p>
                    </div>
                </div>
            </body>
        </html>
        """
    
    @staticmethod
    def _html_to_text(html: str) -> str:
        """Convertir HTML simple a texto plano."""
        import re
        # Remover tags HTML
        text = re.sub(r'<[^>]+>', '', html)
        # Remover espacios múltiples
        text = re.sub(r'\s+', ' ', text)
        return text.strip()


# ============================================================================
# NOPACK EMAIL PROVIDER (para testing sin enviar realmente)
# ============================================================================

class MockEmailProvider(BaseEmailProvider):
    """
    Mock provider para testing que simula el envío sin hacer requests reales.
    """
    
    def __init__(self):
        self.sent_emails = []
        logger.info("📧 MockEmailProvider inicializado (modo testing)")
    
    async def send(self, message: EmailMessage) -> bool:
        """Simular envío de email."""
        self.sent_emails.append({
            "to": message.to,
            "subject": message.subject,
            "timestamp": datetime.utcnow()
        })
        logger.info(f"📧 [MOCK] Email enviado a {message.to}: {message.subject}")
        return True
    
    async def send_welcome(
        self,
        email: str,
        first_name: str,
        verify_email_url: str
    ) -> bool:
        """Simular email de bienvenida."""
        message = EmailMessage(
            to=email,
            subject=f"¡Bienvenido a Vendi, {first_name}!",
            html="<p>Bienvenido</p>",
            tags={"type": "welcome"}
        )
        return await self.send(message)
    
    async def send_password_reset(
        self,
        email: str,
        first_name: str,
        reset_url: str,
        expires_in_hours: int = 24
    ) -> bool:
        """Simular email de password reset."""
        message = EmailMessage(
            to=email,
            subject="Recupera tu contraseña",
            html="<p>Reset password</p>",
            tags={"type": "password_reset"}
        )
        return await self.send(message)
    
    async def send_email_verification(
        self,
        email: str,
        verification_url: str,
        expires_in_days: int = 7
    ) -> bool:
        """Simular email de verificación."""
        message = EmailMessage(
            to=email,
            subject="Verifica tu email",
            html="<p>Verify email</p>",
            tags={"type": "email_verification"}
        )
        return await self.send(message)


# ============================================================================
# FACTORY FUNCTION
# ============================================================================

def get_email_provider() -> BaseEmailProvider:
    """
    Factory function que retorna el proveedor de email configurado.
    
    Se elige según la variable de entorno EMAIL_PROVIDER:
    - "resend": Usa ResendEmailProvider (producción)
    - "mock": Usa MockEmailProvider (testing/desarrollo)
    
    Default: Resend en producción, Mock en desarrollo
    """
    provider_name = os.getenv("EMAIL_PROVIDER", "mock").lower()
    
    if provider_name == "resend":
        logger.info("📧 Usando ResendEmailProvider")
        return ResendEmailProvider()
    elif provider_name == "mock":
        logger.info("📧 Usando MockEmailProvider (solo testing)")
        return MockEmailProvider()
    else:
        logger.warning(
            f"❌ EMAIL_PROVIDER '{provider_name}' no reconocido. "
            f"Usando MockEmailProvider."
        )
        return MockEmailProvider()


# ============================================================================
# SINGLETON (Global Instance)
# ============================================================================

_email_provider_instance: Optional[BaseEmailProvider] = None


def init_email_provider() -> BaseEmailProvider:
    """Inicializar el proveedor de email global."""
    global _email_provider_instance
    if _email_provider_instance is None:
        _email_provider_instance = get_email_provider()
    return _email_provider_instance


def get_email_provider_instance() -> BaseEmailProvider:
    """Obtener la instancia global del proveedor de email."""
    global _email_provider_instance
    if _email_provider_instance is None:
        _email_provider_instance = init_email_provider()
    return _email_provider_instance
