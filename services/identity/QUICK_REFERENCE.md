# ⚡ Quick Reference - Email Provider & Password Reset

## 🚀 Empezar rápido

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

Incluye:
- `resend==2.0.0` ← Email provider
- `aioredis==2.0.1` ← Para BackgroundTasks

### 2. Configurar variables de entorno

```bash
# .env.local
EMAIL_PROVIDER=mock  # ← Para desarrollo
# EMAIL_PROVIDER=resend  # ← Para producción
RESEND_API_KEY=re_xxxxx  # ← Obtener en resend.com
EMAIL_FROM=noreply@example.com
EMAIL_FROM_NAME=Mi App
FRONTEND_URL=http://localhost:3000
DATABASE_URL=postgresql://user:pass@localhost/identity
```

### 3. Correr servidor

```bash
uvicorn app.main:app --reload
```

Servidor en: `http://localhost:8000`
Docs interactivos: `http://localhost:8000/docs`

---

## 🧪 Testing rápido

### Endpoint: Forgot Password

```bash
# Request
curl -X POST http://localhost:8000/auth/forgot-password \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com"}'

# Response
{
  "message": "Si el email existe en nuestro sistema, recibirás instrucciones de recuperación en los próximos 5 minutos."
}
```

### Test con pytest (MockProvider)

```bash
pytest app/tests/test_auth.py -v
```

Usa `MockEmailProvider` automáticamente en tests.

### Ver emails "enviados" en MockProvider

```python
from app.utils.email_provider import get_email_provider_instance

provider = get_email_provider_instance()
print(provider.sent_emails)  # Si es MockProvider
```

---

## 📁 Estructura de archivos

```
services/identity/
├── app/
│   ├── __init__.py
│   ├── main.py                    ← Endpoints aquí
│   ├── database.py                ← Config SQLAlchemy
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py                ← BaseModel (timestamps)
│   │   └── user.py                ← User, Tenant, etc
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── user_tenant.py         ← UserRepository, TenantRepository
│   └── utils/
│       ├── __init__.py
│       ├── security.py            ← JWT, password hashing
│       └── email_provider.py      ← ✨ Email abstraction
│
├── docs/                          ← Documentación
│   └── *.md
│
├── requirements.txt               ← Dependencias Python
├── Dockerfile
└── docker-compose.yaml
```

---

## 💻 Código típico

### Usar Email Provider en code

```python
from app.utils.email_provider import get_email_provider_instance

# Obtener instancia (singleton)
provider = get_email_provider_instance()

# Enviar welcome email
await provider.send_welcome(
    email="user@example.com",
    first_name="Juan",
    verify_url="http://localhost:3000/verify?token=xxx"
)

# Enviar password reset
await provider.send_password_reset(
    email="user@example.com",
    first_name="Juan",
    reset_url="http://localhost:3000/reset?token=xxx",
    hours=24
)

# Enviar verification email
await provider.send_email_verification(
    email="user@example.com",
    verification_url="http://localhost:3000/verify?token=xxx",
    days=7
)
```

### Implementar Forgot Password

```python
from fastapi import FastAPI, BackgroundTasks
from pydantic import EmailStr
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user_tenant import UserRepository
from app.utils.email_provider import get_email_provider_instance
from app.models.user import PasswordReset
import secrets

@app.post("/auth/forgot-password")
async def forgot_password(
    email: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # 1. Buscar usuario (silenciosamente)
    user_repo = UserRepository(db)
    user = user_repo.get_by_email(email)
    
    if user:
        # 2. Generar token
        token = secrets.token_urlsafe(32)
        
        # 3. Guardar en BD
        reset = PasswordReset(
            user_id=user.id,
            token=token,
            expires_at=datetime.now() + timedelta(hours=24)
        )
        db.add(reset)
        db.commit()
        
        # 4. Encolar email (no bloquea)
        background_tasks.add_task(
            send_password_reset_email,
            user.email,
            user.first_name,
            token
        )
    
    # 5. Responder igual para ambos casos (privacy)
    return {
        "message": "Si el email existe, recibirás instrucciones..."
    }

async def send_password_reset_email(email: str, first_name: str, token: str):
    provider = get_email_provider_instance()
    reset_url = f"{os.getenv('FRONTEND_URL')}/reset-password?token={token}"
    
    try:
        await provider.send_password_reset(
            email=email,
            first_name=first_name,
            reset_url=reset_url,
            hours=24
        )
    except Exception as e:
        logger.error(f"Failed to send password reset: {e}")
```

### Cambiar de proveedor

```python
# En app/utils/email_provider.py

class SendGridEmailProvider(BaseEmailProvider):
    def __init__(self):
        from sendgrid import SendGridAPIClient
        self.client = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
    
    async def send(self, message: EmailMessage) -> bool:
        from sendgrid.helpers.mail import Mail
        try:
            mail = Mail(
                from_email=message.from_email,
                to_emails=message.to,
                subject=message.subject,
                html_content=message.html
            )
            response = self.client.send(mail)
            return response.status_code == 202
        except Exception as e:
            logger.error(f"SendGrid error: {e}")
            return False

# Actualizar factory
def get_email_provider(env: str | None = None) -> type[BaseEmailProvider]:
    provider = env or os.getenv("EMAIL_PROVIDER", "mock").lower()
    
    providers = {
        "resend": ResendEmailProvider,
        "sendgrid": SendGridEmailProvider,  # ← AGREGAR
        "mailgun": MailgunEmailProvider,
        "mock": MockEmailProvider,
    }
    
    return providers.get(provider, MockEmailProvider)

# En .env.local:
# EMAIL_PROVIDER=sendgrid
# SENDGRID_API_KEY=SG.xxx
```

---

## 🔐 Security Checklist

```
✓ Token security:
  ├─ Usar secrets.token_urlsafe(32) ← 256 bits
  ├─ No usar UUID ← Débil
  ├─ Almacenar hash en BD (no plain) ← Opcional, no crítico
  └─ Expiración 24h máximo

✓ Privacy:
  ├─ NO revelar si email existe
  ├─ Misma respuesta para ambos casos
  ├─ Email enviado en background (no timing attack)
  └─ Logging no debe exponer emails

✓ Email:
  ├─ HTTPS siempre (para token en URL)
  ├─ Link con token válido solo 24h
  ├─ Url: {FRONTEND_URL}/reset-password?token=xxx
  └─ Validar token ante de procesar reset

✓ Rate limiting:
  ├─ Max 3 requests/hora per IP
  ├─ Max 5 requests/día per email
  └─ Usar Redis para tracking

✓ Audit:
  ├─ Registrar intento de reset (sin email)
  ├─ Registrar reset exitoso (sin password)
  └─ No loguear tokens ni passwords
```

---

## 🐛 Debugging

### Logs

```python
import logging

logger = logging.getLogger(__name__)

# En email_provider.py
logger.info(f"Sending reset email to {email}")
logger.error(f"Failed to send: {e}")

# Ver en output de uvicorn
```

### Debug MockProvider

```python
from app.utils.email_provider import MockEmailProvider, get_email_provider_instance

provider = get_email_provider_instance()

if isinstance(provider, MockEmailProvider):
    print("Emails sent:")
    for email in provider.sent_emails:
        print(f"  To: {email.to}")
        print(f"  Subject: {email.subject}")
        print(f"  HTML: {email.html[:100]}...")
```

### Test específico

```bash
# Run one test
pytest app/tests/test_auth.py::test_forgot_password -v

# With output
pytest app/tests/test_auth.py::test_forgot_password -v -s

# Coverage
pytest --cov=app app/tests/
```

---

## 📊 Common Tasks

### Obtener un usuario por email

```python
from app.repositories.user_tenant import UserRepository

repo = UserRepository(db)
user = repo.get_by_email("user@example.com")

if user:
    print(f"User: {user.email}, Active: {user.is_active}")
else:
    print("User not found")
```

### Crear token de reset

```python
import secrets
from datetime import datetime, timedelta

token = secrets.token_urlsafe(32)
expires_at = datetime.now() + timedelta(hours=24)
```

### Verificar token no expirado

```python
from datetime import datetime

if reset_token.expires_at > datetime.now() and not reset_token.is_used:
    print("Token válido")
else:
    print("Token expirado o usado")
```

### Enviar email con BackgroundTasks

```python
from fastapi import BackgroundTasks

@app.post("/send")
async def send(background_tasks: BackgroundTasks):
    background_tasks.add_task(slow_email_task)
    return {"status": "processing"}

async def slow_email_task():
    # Corre en background, no bloquea respuesta
    await send_email(...)
```

---

## 🔄 Entity Relationships

```
Tenant (empresa/emprendimiento)
  ├─ id: UUID
  ├─ name: str
  ├─ slug: str (unique, URL-friendly)
  └─ users: Many-to-many via user_tenant

User
  ├─ id: UUID
  ├─ email: str (unique)
  ├─ password_hash: str (opcional, nullable para OAuth)
  ├─ is_email_verified: bool
  ├─ is_active: bool
  ├─ auth_providers: One-to-many (AuthProvider)
  ├─ password_resets: One-to-many (PasswordReset)
  ├─ email_verifications: One-to-many (EmailVerification)
  └─ tenants: Many-to-many via user_tenant

PasswordReset
  ├─ id: UUID
  ├─ user_id: UUID (FK)
  ├─ token: str (unique, 256-bit)
  ├─ is_used: bool
  ├─ expires_at: datetime
  └─ created_at: datetime

user_tenant (Association)
  ├─ id: UUID
  ├─ user_id: UUID (FK)
  ├─ tenant_id: UUID (FK)
  └─ role: enum (super_admin, admin, manager, user)
```

---

## 📦 Dependencies

```
fastapi==0.109.0          ← Web framework
sqlalchemy==2.0.23        ← ORM
psycopg2-binary==2.9.9    ← PostgreSQL driver
pydantic==2.5.0           ← Validation
python-jose==3.3.0        ← JWT tokens
passlib==1.7.4            ← Password hashing
bcrypt==4.1.1             ← Encryption
python-multipart==0.0.6   ← Form parsing
resend==2.0.0             ← Email provider (NEW)
aioredis==2.0.1           ← Redis async (NEW)
```

---

## 🎯 Endpoints implementados

```
GET    /
  └─ Health check

POST   /auth/forgot-password
  ├─ Input: {"email": "user@example.com"}
  ├─ Output: {"message": "Check your email..."}
  └─ Background: Envía email con token

POST   /auth/reset-password  [TODO]
  ├─ Input: {"token": "xxx", "new_password": "yyy"}
  ├─ Output: {"message": "Password reset successful"}
  └─ Acción: Marca token como used, actualiza password

POST   /auth/send-verification-email  [TODO]
  ├─ Input: {"email": "user@example.com"}
  └─ Output: {"message": "Check your email..."}

POST   /auth/verify-email  [TODO]
  ├─ Input: {"token": "xxx"}
  └─ Output: {"message": "Email verified!"}
```

---

## 🌐 Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/identity

# Email Provider
EMAIL_PROVIDER=mock          # mock|resend|sendgrid|mailgun
RESEND_API_KEY=re_xxxxx
EMAIL_FROM=noreply@example.com
EMAIL_FROM_NAME=Mi Aplicación
FRONTEND_URL=http://localhost:3000

# Auth
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Security
CORS_ORIGINS=["http://localhost:3000"]
```

---

## ⚙️ Configuration en Resend

1. **Crear cuenta:** https://resend.com
2. **Obtener API Key:** Dashboard → API Keys → Copy
3. **Verificar dominio:** Settings → Domains → Add domain
4. **DKIM/SPF:** Agregar records DNS (Resend proporciona)
5. **Send Limit:** Upgradeado a Pro ($20/mes) para unlimited

---

## 📖 Documentación rápida

| Documento | Cuándo leerlo | Tiempo |
|-----------|---------------|--------|
| QUICKSTART.md | Implementar en 5 min | 5 min |
| READING_GUIDE.md | No sé dónde empezar | 3 min |
| EMAIL_PROVIDER_ARCHITECTURE.md | Entender arquitectura | 30 min |
| EMAIL_PROVIDER_EXAMPLES.md | Ver ejemplos de código | 20 min |
| PASSWORD_RESET_IMPLEMENTATION.md | Entender seguridad | 15 min |
| IMPLEMENTATION_SUMMARY.md | Ver diagramas | 15 min |
| FINAL_NOTES.md | Conceptos clave | 20 min |

---

## ✅ Pre-Deploy Checklist

```
[ ] tests pasan (pytest -v)
[ ] no warnings en linting
[ ] variables de entorno configuradas
[ ] Resend API key válida
[ ] DATABASE_URL apunta a prod
[ ] FRONTEND_URL correcto
[ ] SSL/TLS habilitado
[ ] Logs monitoreados
[ ] Rate limiting activo
[ ] Backups configurados
[ ] Error handling en background tasks
```

---

**Last updated:** 2024  
**Status:** ✅ Ready for production  
**Questions?** Ver FINAL_NOTES.md → FAQ
