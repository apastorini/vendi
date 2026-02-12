"""
EMAIL PROVIDER ARCHITECTURE - Guía de Extensión y Cambio de Proveedor

╔═════════════════════════════════════════════════════════════════════════════╗
║                  ARQUITECTURA PLUGGABLE DEL EMAIL PROVIDER                   ║
║                                                                               ║
║  ¿Por qué esta arquitectura?                                                 ║
║  - Desacoplamiento: El resto de la aplicación no depende de Resend          ║
║  - Extensibilidad: Fácil agregar nuevos proveedores (SendGrid, Mailgun)     ║
║  - Testabilidad: Mock provider para testing sin enviar realmente emails     ║
║  - Flexibilidad: Cambiar de proveedor con solo una variable de entorno      ║
╚═════════════════════════════════════════════════════════════════════════════╝
"""

# ============================================================================
# ESTRUCTURA ACTUAL
# ============================================================================

"""
app/utils/email_provider.py contiene:

1. INTERFAZ ABSTRACTA (BaseEmailProvider)
   ├── Métodos abstractos que todo proveedor DEBE implementar
   ├── send(message: EmailMessage) -> bool
   ├── send_welcome(email, first_name, url) -> bool
   ├── send_password_reset(email, first_name, url, hours) -> bool
   └── send_email_verification(email, url, days) -> bool

2. IMPLEMENTACIÓN CONCRETA (ResendEmailProvider, MockEmailProvider)
   ├── ResendEmailProvider: Implementa la interfaz usando Resend SDK
   ├── MockEmailProvider: Mock para testing
   └── Cada una implementa todos los métodos abstractos

3. FACTORY FUNCTION (get_email_provider)
   └── Retorna la implementación según variable de entorno EMAIL_PROVIDER

4. SINGLETON GLOBAL
   └── get_email_provider_instance() reutiliza la misma instancia
"""

# ============================================================================
# CÓMO FUNCIONA ACTUALMENTE
# ============================================================================

"""
FLUJO 1: Selección de Proveedor (en app/main.py)
─────────────────────────────────────────────────

from app.utils.email_provider import get_email_provider_instance

# Se ejecuta UNA VEZ al iniciar la app
email_provider = get_email_provider_instance()

Según la variable de entorno EMAIL_PROVIDER:
  - "resend" -> Instancia ResendEmailProvider (producción)
  - "mock"   -> Instancia MockEmailProvider (testing)


FLUJO 2: Usar el Proveedor (en cualquier endpoint)
───────────────────────────────────────────────────

email_provider = get_email_provider_instance()

# El código NO sabe qué proveedor se está usando
# Solo llama a los métodos de la interfaz
success = await email_provider.send_password_reset(
    email=user.email,
    first_name=user.first_name,
    reset_url=reset_url,
    expires_in_hours=24
)
"""

# ============================================================================
# CÓMO AGREGAR NUEVO PROVEEDOR (6 PASOS)
# ============================================================================

"""
EJEMPLO: Cambiar de Resend a SendGrid

1. CREAR LA CLASE QUE EXTIENDA BaseEmailProvider
   ──────────────────────────────────────────────

   from app.utils.email_provider import BaseEmailProvider, EmailMessage

   class SendGridEmailProvider(BaseEmailProvider):
       '''Implementación con SendGrid SDK.'''
       
       def __init__(self):
           import sendgrid
           self.sg = sendgrid.SendGridAPIClient(
               os.getenv("SENDGRID_API_KEY")
           )
           self.from_email = os.getenv("EMAIL_FROM")
       
       async def send(self, message: EmailMessage) -> bool:
           '''Implementar envío con SendGrid API.'''
           # ... lógica específica de SendGrid
           pass
       
       async def send_welcome(self, email, first_name, verify_url) -> bool:
           '''Implementar email de bienvenida.'''
           # ... usar template de SendGrid
           pass
       
       async def send_password_reset(self, email, first_name, reset_url, hours) -> bool:
           '''Implementar email de password reset.'''
           # ... usar template de SendGrid
           pass
       
       async def send_email_verification(self, email, verify_url, days) -> bool:
           '''Implementar email de verificación.'''
           # ... usar template de SendGrid
           pass


2. ACTUALIZAR LA FACTORY FUNCTION
   ──────────────────────────────

   def get_email_provider() -> BaseEmailProvider:
       provider_name = os.getenv("EMAIL_PROVIDER", "mock").lower()
       
       if provider_name == "resend":
           logger.info("📧 Usando ResendEmailProvider")
           return ResendEmailProvider()
       elif provider_name == "sendgrid":  # ← AGREGAR ESTE
           logger.info("📧 Usando SendGridEmailProvider")
           return SendGridEmailProvider()  # ← NUEVA CLASE
       elif provider_name == "mock":
           logger.info("📧 Usando MockEmailProvider (testing)")
           return MockEmailProvider()
       else:
           logger.warning("❌ EMAIL_PROVIDER no reconocido")
           return MockEmailProvider()


3. ACTUALIZAR .env.local
   ────────────────────

   EMAIL_PROVIDER=sendgrid
   SENDGRID_API_KEY=tu-api-key-aqui
   EMAIL_FROM=noreply@vendi.app


4. INSTALAR DEPENDENCIAS
   ──────────────────────

   pip install sendgrid


5. TESTEAR LA CONFIGURACIÓN
   ────────────────────────

   python -c "
from app.utils.email_provider import get_email_provider_instance
provider = get_email_provider_instance()
print(f'Proveedor: {provider.__class__.__name__}')
"


6. EL RESTO DE LA APLICACIÓN NO CAMBIA
   ───────────────────────────────────

   # En app/main.py, en app/routes/auth.py, etc.
   # El código sigue siendo EXACTAMENTE IGUAL
   
   email_provider = get_email_provider_instance()
   success = await email_provider.send_password_reset(...)
   
   # Funciona con SendGrid, Resend, o cualquier otro proveedor
"""

# ============================================================================
# VENTAJAS DE ESTA ARQUITECTURA
# ============================================================================

"""
1. PRINCIPIO DE ABIERTO/CERRADO (Open/Closed Principle)
   ─────────────────────────────────────────────────────
   ✅ Abierto para extensión: Agregar nuevos proveedores es fácil
   ✅ Cerrado para modificación: No necesitas cambiar código existente
   
   Comparar:
   ❌ MAL: if email_provider == "resend": ... elif == "sendgrid": ...
      (Si agregas un proveedor, tienes que modificar todo el código)
   
   ✅ BIEN: Usar polimorfismo con interfaz BaseEmailProvider
      (Solo creas la nueva clase, el resto funciona igual)


2. INVERSIÓN DE DEPENDENCIAS (Dependency Inversion Principle)
   ───────────────────────────────────────────────────────────
   ✅ El código depende de la ABSTRACCIÓN (BaseEmailProvider)
   ✅ No depende de implementaciones concretas
   ✅ Fácil cambiar implementación sin tocar el resto de la app

   Comparar:
   ❌ MAL: from app.utils.resend_email import ResendEmailProvider
           provider = ResendEmailProvider()  # Acoplado a Resend
   
   ✅ BIEN: from app.utils.email_provider import get_email_provider
            provider = get_email_provider()  # Desacoplado


3. INYECCIÓN DE DEPENDENCIAS
   ──────────────────────────
   El get_email_provider_instance() es un Singleton que se crea UNA SOLA VEZ:
   
   Primera llamada:
   >>> provider = get_email_provider_instance()
   → Crea la instancia según EMAIL_PROVIDER
   
   Llamadas posteriores:
   >>> provider = get_email_provider_instance()
   → Devuelve la misma instancia (sin crear de nuevo)


4. TESTABILIDAD
   ─────────────
   Para testing, simplemente establece:
   
   EMAIL_PROVIDER=mock
   
   Y todos los tests usan MockEmailProvider que NO envía emails reales.
   
   También puedes hacer un override en tests:
   
   @pytest.fixture
   def email_provider():
       return MockEmailProvider()


5. SEGURIDAD Y PRIVACIDAD
   ──────────────────────
   💡 Nota especial sobre /auth/forgot-password:
   
   El endpoint está diseñado para NO revelar si un email existe
   (protection contra user enumeration):
   
   1. Buscar usuario
   2. Si existe → generar token, guardar, enviar email (ASYNC)
   3. Si NO existe → hacer nada (pero no lo revelar)
   4. SIEMPRE responder con: "Si el email existe, recibirás..."
   
   El envío del email es ASINCRÓNICO (BackgroundTasks) para que:
   - No ralentice la respuesta HTTP
   - No revele tiempos de respuesta diferentes (timing attacks)
   - El usuario nunca sepa si el email existía o no
"""

# ============================================================================
# OTROS PROVEEDORES POPULARES Y CÓMO ADAPTARLOS
# ============================================================================

"""
SENDGRID
────────
Librería: pip install sendgrid
URL: https://sendgrid.com/

Características:
  ✅ Gratuito hasta 100 emails/día
  ✅ Templates dinámicos
  ✅ Analytics
  ✅ Excelente soporte

Clase base necesaria:
  class SendGridEmailProvider(BaseEmailProvider):
      def __init__(self):
          from sendgrid import SendGridAPIClient
          self.sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))


MAILGUN
───────
Librería: pip install mailgun-python
URL: https://www.mailgun.com/

Características:
  ✅ Gratuito hasta 5000 emails/mes
  ✅ HTML validation
  ✅ DKIM, SPF pre-configurado
  ✅ Event tracking

Clase base necesaria:
  class MailgunEmailProvider(BaseEmailProvider):
      def __init__(self):
          import mailgun.Mailgun as Mailgun
          self.mg = Mailgun(os.getenv("MAILGUN_API_KEY"))


POSTMARK
────────
Librería: pip install postmarkemail
URL: https://postmarkapp.com/

Características:
  ✅ Especializado en transaccionales
  ✅ Bounce detection
  ✅ Excelente entregabilidad
  ✅ Templates templates

Clase base necesaria:
  class PostmarkEmailProvider(BaseEmailProvider):
      from postmarkemail import PostmarkClient
      self.client = PostmarkClient(token=os.getenv("POSTMARK_API_KEY"))


MAILERSEND
──────────
Librería: pip install python-mailersend
URL: https://www.mailersend.com/

Características:
  ✅ Moderno y rápido
  ✅ API simple
  ✅ Transaccional y marketing
  ✅ Pricing justo

Clase base necesaria:
  from mailersend import Mailersend
  ms = Mailersend(api_key=os.getenv("MAILERSEND_API_KEY"))
"""

# ============================================================================
# CONFIGURACIÓN DEL EMAIL PROVIDER EN PRODUCCIÓN
# ============================================================================

"""
CONFIGURACIÓN RECOMENDADA POR ENTORNO
──────────────────────────────────────

DESARROLLO (development):
  EMAIL_PROVIDER=mock
  
  Ventaja: No consumimos cuota, testing rápido, no dependemos de API

STAGING (pre-producción):
  EMAIL_PROVIDER=resend      # O el proveedor que uses
  RESEND_API_KEY=re_test_...
  FRONTEND_URL=https://staging.vendi.com
  
  Ventaja: Testing real con datos verdaderos, pero en sandbox

PRODUCCIÓN:
  EMAIL_PROVIDER=resend
  RESEND_API_KEY=re_prod_...
  FRONTEND_URL=https://app.vendi.com
  EMAIL_FROM=noreply@vendi.app
  EMAIL_FROM_NAME=Vendi
  
  Recomendaciones:
  - Usa una cuenta separada para producción
  - Copia de seguridad: Configura fallback a otro proveedor
  - Monitoring: Monitorea deliverability y bounces
  - Rate limiting: Previene abuse en endpoints de email
"""

# ============================================================================
# PRÓXIMAS MEJORAS
# ============================================================================

"""
MEJORAS FUTURAS POSIBLES
─────────────────────────

1. FALLBACK AUTOMÁTICO
   ────────────────────
   Si email_provider A falla, intentar con email_provider B:
   
   class EmailProviderChain(BaseEmailProvider):
       def __init__(self, providers):
           self.providers = providers
       
       async def send(self, message):
           for provider in self.providers:
               if await provider.send(message):
                   return True
           return False  # Todos fallaron


2. RATE LIMITING
   ──────────────
   Agregar límites de emails por usuario/IP:
   
   class RateLimitedEmailProvider(BaseEmailProvider):
       async def send(self, message):
           if not self.is_allowed(message.to):
               logger.warning(f"Rate limit exceeded for {message.to}")
               return False
           return await self.inner_provider.send(message)


3. RETRY CON BACKOFF EXPONENCIAL
   ──────────────────────────────
   Reintentar automáticamente si falla:
   
   async def send_with_retry(self, message, max_retries=3):
       for attempt in range(max_retries):
           try:
               return await self.send(message)
           except Exception as e:
               wait_time = 2 ** attempt
               await asyncio.sleep(wait_time)


4. EVENT HOOKS
   ───────────
   Ejecutar código cuando emails se envíen/fallen:
   
   email_provider.on_send(callback=log_email_sent)
   email_provider.on_failure(callback=log_email_failed)


5. TEMPLATES DINÁMICOS
   ────────────────────
   Mover templates a base de datos o archivo de config:
   
   class TemplatedEmailProvider(BaseEmailProvider):
       def __init__(self):
           self.templates = load_templates("email_templates.json")
"""

# ============================================================================
# DIAGRAMA DE FLUJO
# ============================================================================

"""
REQUEST HTTP (POST /auth/forgot-password)
    ↓
app/main.py: forgot_password()
    ├─ Buscar usuario (query a BD)
    ├─ Generar token de reset
    ├─ Guardar en tabla PasswordReset
    └─ Encolar tarea background
         ↓
    BackgroundTasks.add_task()
         ↓
    send_password_reset_email()
         ├─ get_email_provider_instance()
         │  (retorna proveedor según ENV var)
         │  ├─ ResendEmailProvider (producción)
         │  ├─ SendGridEmailProvider (alternativa)
         │  └─ MockEmailProvider (testing)
         ↓
    provider.send_password_reset(...)
         ├─ Construir HTML template
         ├─ Renderizar token/link
         └─ Enviar mediante SDK específico
              ├─ ResendEmailProvider → Resend API
              ├─ SendGridEmailProvider → SendGrid API
              └─ MockEmailProvider → Log simulado


VENTAJA: El resto del código NO sabe cuál proveedor se usa.
         Solo llama a los métodos de la interfaz.
"""

if __name__ == "__main__":
    print(__doc__)
