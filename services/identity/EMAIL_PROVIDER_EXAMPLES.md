"""
Ejemplos de uso del Email Provider y Password Reset endpoint.

Este archivo demuestra:
1. Cómo usar el EmailProvider en tu código
2. Cómo testear sin enviar emails reales
3. Cómo cambiar configuración del proveedor
4. Ejemplos de requests al endpoint /auth/forgot-password
"""

# ============================================================================
# EJEMPLO 1: USO BÁSICO DEL EMAIL PROVIDER
# ============================================================================

import asyncio
from app.utils.email_provider import (
    get_email_provider_instance,
    EmailMessage,
)


async def ejemplo_basico():
    """Usar el email provider para enviar un email."""
    
    # Obtener la instancia (singleton)
    email_provider = get_email_provider_instance()
    
    # Crear un mensaje de email
    message = EmailMessage(
        to="usuario@example.com",
        subject="¡Hola desde Vendi!",
        html="<h1>Bienvenido</h1><p>Este es tu primer email.</p>",
        from_name="Vendi Support"
    )
    
    # Enviar (asincrónico)
    success = await email_provider.send(message)
    
    if success:
        print("✅ Email enviado exitosamente")
    else:
        print("❌ Fallo al enviar email")


# ============================================================================
# EJEMPLO 2: USAR MÉTODOS ESPECÍFICOS
# ============================================================================

async def ejemplo_welcome_email():
    """Enviar email de bienvenida."""
    
    email_provider = get_email_provider_instance()
    
    success = await email_provider.send_welcome(
        email="nuevo@example.com",
        first_name="Juan",
        verify_email_url="https://app.vendi.com/verify?token=abc123xyz"
    )
    
    if success:
        print("✅ Email de bienvenida enviado")


async def ejemplo_password_reset_email():
    """Enviar email de password reset."""
    
    email_provider = get_email_provider_instance()
    
    success = await email_provider.send_password_reset(
        email="usuario@example.com",
        first_name="Carlos",
        reset_url="https://app.vendi.com/auth/reset-password?token=xyz789abc",
        expires_in_hours=24
    )
    
    if success:
        print("✅ Email de password reset enviado")


async def ejemplo_email_verification():
    """Enviar email de verificación."""
    
    email_provider = get_email_provider_instance()
    
    success = await email_provider.send_email_verification(
        email="usuario@example.com",
        verification_url="https://app.vendi.com/auth/verify?token=verify123",
        expires_in_days=7
    )
    
    if success:
        print("✅ Email de verificación enviado")


# ============================================================================
# EJEMPLO 3: TESTING CON MOCK PROVIDER
# ============================================================================

async def ejemplo_testing():
    """
    Para testing, establece EMAIL_PROVIDER=mock en .env.local
    
    El MockEmailProvider simula el envío sin hacer requests reales.
    """
    
    import os
    os.environ["EMAIL_PROVIDER"] = "mock"
    
    # Reinicializar para usar la env var
    from app.utils import email_provider as ep_module
    ep_module._email_provider_instance = None
    
    email_provider = get_email_provider_instance()
    
    # Usar normalmente, pero sin enviar realmente
    success = await email_provider.send_password_reset(
        email="test@example.com",
        first_name="Test User",
        reset_url="https://app.vendi.com/auth/reset?token=test123",
        expires_in_hours=24
    )
    
    print(f"✅ Testing: Email simulado ({success})")
    
    # En MockEmailProvider, puedes verificar los emails enviados
    if hasattr(email_provider, 'sent_emails'):
        print(f"Emails enviados en sesión: {len(email_provider.sent_emails)}")
        for email in email_provider.sent_emails:
            print(f"  - To: {email['to']}, Subject: {email['subject']}")


# ============================================================================
# EJEMPLO 4: USAR RESEND EN PRODUCCIÓN
# ============================================================================

"""
Para usar Resend en producción:

1. Instalar Resend SDK:
   pip install resend

2. Registrarse en https://resend.com y obtener API key

3. Configurar variables de entorno:
   EMAIL_PROVIDER=resend
   RESEND_API_KEY=re_xyz1234567890...
   EMAIL_FROM=noreply@vendi.app
   EMAIL_FROM_NAME=Vendi

4. Usar normalmente:
   email_provider = get_email_provider_instance()
   success = await email_provider.send_password_reset(...)

ResendEmailProvider:
  ✅ Envía realmente mediante API de Resend
  ✅ Soporte para múltiples recipients
  ✅ Tracking de bounces y opens
  ✅ Webhooks para eventos
  ✅ Rate limiting automático
"""


# ============================================================================
# EJEMPLO 5: REQUEST AL ENDPOINT /auth/forgot-password
# ============================================================================

"""
CONFIGURACIÓN EN POSTMAN O cURL

REQUEST:
────────

POST http://localhost:8001/auth/forgot-password
Content-Type: application/json

{
  "email": "usuario@example.com"
}


RESPONSE (200 OK):
──────────────────

{
  "message": "Si el email existe en nuestro sistema, recibirás instrucciones para recuperar tu contraseña en los próximos minutos."
}

⚠️ NOTA: La respuesta es SIEMPRE la misma, incluso si el email no existe.
   Esto es por privacidad (protection contra enumeration attacks).


CURL EXAMPLE:
─────────────

curl -X POST http://localhost:8001/auth/forgot-password \\
  -H "Content-Type: application/json" \\
  -d '{"email": "usuario@example.com"}'


PYTHON REQUESTS:
────────────────

import requests

response = requests.post(
    "http://localhost:8001/auth/forgot-password",
    json={"email": "usuario@example.com"}
)

print(response.json())
# {'message': 'Si el email existe...'}
"""


# ============================================================================
# EJEMPLO 6: TESTING DEL ENDPOINT CON PYTEST
# ============================================================================

"""
from fastapi.testclient import TestClient
from app.main import app
import os

client = TestClient(app)


def test_forgot_password_with_existing_email():
    '''Test password reset con email existente.'''
    
    # Primero crear un usuario
    # ... (crear usuario en BD)
    
    response = client.post(
        "/auth/forgot-password",
        json={"email": "existing@example.com"}
    )
    
    assert response.status_code == 200
    assert "Si el email existe" in response.json()["message"]


def test_forgot_password_with_nonexisting_email():
    '''Test password reset con email que no existe.'''
    
    response = client.post(
        "/auth/forgot-password",
        json={"email": "nonexisting@example.com"}
    )
    
    # IMPORTANTE: Mismo status code y mensaje que si existe
    assert response.status_code == 200
    assert "Si el email existe" in response.json()["message"]


def test_forgot_password_with_invalid_email():
    '''Test con formato de email inválido.'''
    
    response = client.post(
        "/auth/forgot-password",
        json={"email": "not-an-email"}
    )
    
    # Validación de Pydantic rechaza formato inválido
    assert response.status_code == 422


@pytest.fixture
def mock_email_provider(monkeypatch):
    '''Fixture para usar MockEmailProvider en tests.'''
    
    os.environ["EMAIL_PROVIDER"] = "mock"
    
    from app.utils import email_provider as ep_module
    ep_module._email_provider_instance = None
    
    yield


def test_forgot_password_sends_email(mock_email_provider):
    '''Verificar que se intenta enviar email.'''
    
    # Crear usuario primero
    # ...
    
    response = client.post(
        "/auth/forgot-password",
        json={"email": "user@example.com"}
    )
    
    assert response.status_code == 200
    
    # Verificar que token fue creado en BD
    # ... (query a tabla PasswordReset)
"""


# ============================================================================
# EJEMPLO 7: FLUJO COMPLETO DE PASSWORD RESET
# ============================================================================

"""
PASO A PASO: Implementar Password Reset desde cero

1. USUARIO HACE REQUEST A /auth/forgot-password
   ────────────────────────────────────────────
   
   POST /auth/forgot-password
   {"email": "usuario@example.com"}
   
   → El backend busca el usuario
   → Si existe: crea token PasswordReset
   → Encola email en background (async)
   → Devuelve mensaje genérico


2. USUARIO RECIBE EMAIL (async)
   ──────────────────────────────
   
   Se envía automáticamente, sin bloquear la request HTTP.
   
   Contenido:
   - Enlace: https://app.vendi.com/auth/reset-password?token=abc123xyz
   - Mensaje amigable en HTML
   - Instrucciones claras
   - Aviso: "Enlace expira en 24 horas"


3. USUARIO CLICKEA ENLACE
   ───────────────────────
   
   Frontend recibe el token de la query string
   Valida que sea válido (no esté expirado)
   Muestra formulario para nueva contraseña


4. USUARIO ENVÍA NUEVA CONTRASEÑA
   ───────────────────────────────
   
   POST /auth/reset-password
   {
     "token": "abc123xyz",
     "new_password": "nuevaContraseña456!"
   }
   
   Backend:
   ├─ Busca el PasswordReset por token
   ├─ Verifica que no esté expirado
   ├─ Actualiza password_hash del usuario
   ├─ Marca token como usado (is_used=True)
   └─ Devuelve OK


PROTECCIONES DE SEGURIDAD IMPLEMENTADAS:
─────────────────────────────────────────

✅ No revela si email existe (privacy)
✅ Token genera con secrets.token_urlsafe(32) (256 bits)
✅ Token expira en 24 horas
✅ Token no reutilizable (is_used flag)
✅ Envío async no ralentiza respuesta
✅ Hashing bcrypt para nueva contraseña
✅ Log de intentos (sin revelar detalles)
"""


# ============================================================================
# EJEMPLO 8: CAMBIAR DE PROVEEDOR
# ============================================================================

"""
CAMBIAR DE RESEND A SENDGRID (en 5 pasos)

1. INSTALAR SENDGRID SDK
   ──────────────────────
   
   pip install sendgrid


2. CREAR SendGridEmailProvider
   ───────────────────────────
   
   # En app/utils/email_provider.py, agregar:
   
   class SendGridEmailProvider(BaseEmailProvider):
       def __init__(self):
           from sendgrid import SendGridAPIClient
           self.sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
       
       async def send(self, message: EmailMessage) -> bool:
           from sendgrid.helpers.mail import Mail
           
           mail = Mail(
               from_email=message.from_email or self.from_email,
               to_emails=message.to,
               subject=message.subject,
               html_content=message.html
           )
           
           try:
               response = self.sg.send(mail)
               return response.status_code == 202
           except Exception as e:
               logger.error(f"Error en SendGrid: {e}")
               return False
       
       async def send_welcome(self, email, first_name, url):
           # ... implementar
           pass
       
       # ... resto de métodos


3. ACTUALIZAR FACTORY
   ───────────────────
   
   Agregar en get_email_provider():
   
   elif provider_name == "sendgrid":
       return SendGridEmailProvider()


4. CONFIGURAR VARIABLES
   ─────────────────────
   
   EMAIL_PROVIDER=sendgrid
   SENDGRID_API_KEY=SG.xxxxxxxxxxxxxx


5. LISTO
   ─────
   
   El resto de la app funciona sin cambios:
   
   email_provider = get_email_provider_instance()
   success = await email_provider.send_password_reset(...)
   
   Automáticamente usa SendGrid en lugar de Resend


❌ SIN ESTA ARQUITECTURA, tendrías que cambiar:
   - app/main.py
   - app/routes/auth.py
   - app/services/auth_service.py
   - Y mucho código más

✅ CON ESTA ARQUITECTURA, solo cambias:
   - app/utils/email_provider.py (una clase)
   - .env.local (una variable)
"""


# ============================================================================
# EJECUTAR EJEMPLOS
# ============================================================================

if __name__ == "__main__":
    import os
    
    # Configurar para testing
    os.environ["EMAIL_PROVIDER"] = "mock"
    
    print("=== EJEMPLOS DE EMAIL PROVIDER ===\n")
    
    # Descomentar el ejemplo que quieras ejecutar:
    # asyncio.run(ejemplo_basico())
    # asyncio.run(ejemplo_welcome_email())
    # asyncio.run(ejemplo_password_reset_email())
    # asyncio.run(ejemplo_testing())
    
    print("\n✅ Ejemplos disponibles - ver comentarios en el código")
