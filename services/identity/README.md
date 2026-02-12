# Identity Service - Microservicio de Autenticación

Servicio de identidad, autenticación y autorización con soporte para **multitenancy** y múltiples proveedores de autenticación (Email, Google OAuth, Facebook, LinkedIn).

## 📋 Arquitectura de Modelos SQLAlchemy

### Modelos Principales

#### 1. **Tenant** (Emprendimiento/Organización)
Aislamiento de datos por tenant. Un usuario puede pertenecer a múltiples tenants.

```python
class Tenant(BaseModel):
    name: str                    # Nombre del emprendimiento
    slug: str                    # URL-friendly (unique)
    description: str             # Descripción opcional
    logo_url: str                # URL de logo
    is_active: bool              # Estado activo/inactivo
    subscription_tier: str       # free, pro, enterprise
    max_users: int               # Límite de usuarios permitidos
    created_at: datetime         # Timestamp automático
    updated_at: datetime         # Timestamp automático
```

#### 2. **User** (Usuario del Sistema)
Usuario que puede acceder a múltiples tenants.

```python
class User(BaseModel):
    # Información básica
    email: str                   # Único, index
    first_name: str              # Nombre
    last_name: str               # Apellido
    phone: str                   # Teléfono (opcional)
    
    # Autenticación
    password_hash: str           # Hash bcrypt (NULL si usa OAuth)
    is_email_verified: bool      # Si el email está verificado
    email_verified_at: datetime  # Timestamp de verificación
    
    # Estado
    is_active: bool              # Usuario activo
    last_login_at: datetime      # Último login
    login_count: int             # Contador de logins
    
    # Preferencias
    preferred_language: str      # es, en, etc.
    timezone: str                # UTC, America/Argentina/Buenos_Aires, etc.
    
    # Relaciones
    tenants: List[Tenant]        # Many-to-many (relación con tenants)
    auth_providers: List[AuthProvider]  # Múltiples proveedores de auth
    password_resets: List[PasswordReset]  # Tokens de reset
```

#### 3. **AuthProvider** (Proveedores de Autenticación)
Soporta email/password y OAuth social (Google, Facebook, LinkedIn).

```python
class AuthProvider(BaseModel):
    user_id: UUID                # FK a User
    provider: AuthProviderType   # email, google, facebook, linkedin
    provider_user_id: str        # ID del usuario en el proveedor
    provider_email: str          # Email del proveedor (puede diferir)
    provider_data: str           # JSON con datos adicionales
    is_primary: bool             # Proveedor principal
    last_used_at: datetime       # Último uso
```

#### 4. **PasswordReset** (Recuperación de Contraseña)
Tokens para reset de contraseña (expiran en 24 horas).

```python
class PasswordReset(BaseModel):
    user_id: UUID                # FK a User
    token: str                   # Token único (unique, index)
    expires_at: datetime         # Expiración (24h)
    is_used: bool                # Si fue usado
    used_at: datetime            # Timestamp de uso
```

#### 5. **EmailVerification** (Verificación de Email)
Tokens para verificación de email (expiran en 7 días).

```python
class EmailVerification(BaseModel):
    user_id: UUID                # FK a User
    email: str                   # Email a verificar
    token: str                   # Token único
    expires_at: datetime         # Expiración (7 días)
    is_used: bool                # Si fue verificado
    verified_at: datetime        # Timestamp de verificación
```

### Tabla de Asociación: user_tenant

Relación **many-to-many** entre Usuario y Tenant con rol asociado:

```python
user_tenant_association:
    user_id: UUID (FK, PK)
    tenant_id: UUID (FK, PK)
    role: UserRole               # super_admin, admin, manager, user
    created_at: datetime
    updated_at: datetime
```

## 🔐 Seguridad y Multitenancy

### Row-Level Security (RLS)
Helper para aplicar filtro de tenant automáticamente:

```python
from app.models import apply_tenant_filter

# Obtener usuarios de un tenant específico
query = session.query(User)
query = apply_tenant_filter(query, user_id, tenant_id)
users = query.all()
```

### Isolation por Tenant
- Cada consulta debe estar asociada a un `tenant_id`
- El usuario debe tener acceso al tenant solicitado
- Los tokens JWT incluyen `tenant_id` y `role`

## 📦 Estructura de Directorios

```
services/identity/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app
│   ├── database.py             # Configuración de SQLAlchemy
│   ├── schemas.py              # Schemas Pydantic
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py            # Clase base con timestamps
│   │   └── user.py            # Modelos de usuario, tenant, auth
│   ├── routes/                # Endpoints API (TODO)
│   │   ├── auth.py            # Login, Register, OAuth
│   │   ├── users.py           # Gestión de usuarios
│   │   └── tenants.py         # Gestión de tenants
│   ├── services/              # Lógica de negocio (TODO)
│   │   ├── auth_service.py    # Autenticación
│   │   ├── user_service.py    # Usuarios
│   │   └── tenant_service.py  # Tenants
│   ├── utils/                 # Utilidades (TODO)
│   │   ├── security.py        # JWT, password hashing
│   │   ├── email.py           # Envío de emails
│   │   └── oauth.py           # Clientes OAuth
│   └── deps.py                # Dependencias inyectadas (TODO)
├── alembic/                   # Migraciones de BD (TODO)
├── tests/                     # Tests (TODO)
├── requirements.txt           # Dependencias Python
├── Dockerfile                 # Image Docker
├── .env.example               # Variables de entorno
└── README.md                  # Esta documentación
```

## 🚀 Tipos de Enums

### AuthProviderType
```python
class AuthProviderType(Enum):
    EMAIL = "email"
    GOOGLE = "google"
    FACEBOOK = "facebook"
    LINKEDIN = "linkedin"
```

### UserRole
```python
class UserRole(Enum):
    SUPER_ADMIN = "super_admin"   # Full access
    ADMIN = "admin"                # Admin del tenant
    MANAGER = "manager"            # Manager del tenant
    USER = "user"                  # Usuario normal
```

## 🗄️ Índices de Base de Datos

Optimizados para queries comunes:

```sql
-- Tenant
INDEX idx_tenant_active (is_active)
INDEX idx_tenant_slug (slug)

-- User
INDEX idx_user_email (email)
INDEX idx_user_active (is_active)
INDEX idx_user_verified (is_email_verified)

-- AuthProvider
INDEX idx_provider_user (user_id)
INDEX idx_provider_type (provider)
INDEX idx_provider_id (provider_user_id)

-- PasswordReset
INDEX idx_reset_user (user_id)
INDEX idx_reset_token (token)
INDEX idx_reset_expires (expires_at)

-- EmailVerification
INDEX idx_verification_user (user_id)
INDEX idx_verification_token (token)
INDEX idx_verification_expires (expires_at)

-- user_tenant
UNIQUE CONSTRAINT uq_user_provider (user_id, provider, provider_user_id)
```

## 📝 Ejemplos de Uso

### Crear Usuario y Tenant

```python
from app.models import User, Tenant, user_tenant_association
from app.database import SessionLocal
from sqlalchemy import insert

db = SessionLocal()

# Crear tenant
tenant = Tenant(
    name="Mi Emprendimiento",
    slug="mi-emprendimiento",
    description="Descripción",
    subscription_tier="pro",
    max_users=10
)
db.add(tenant)
db.flush()

# Crear usuario
user = User(
    email="user@example.com",
    password_hash="hashed_password",
    first_name="Juan",
    last_name="Pérez"
)
db.add(user)
db.flush()

# Asociar usuario a tenant con rol
stmt = insert(user_tenant_association).values(
    user_id=user.id,
    tenant_id=tenant.id,
    role="admin"
)
db.execute(stmt)
db.commit()
```

### Agregar Proveedor OAuth

```python
from app.models import AuthProvider, AuthProviderType

provider = AuthProvider(
    user_id=user.id,
    provider=AuthProviderType.GOOGLE,
    provider_user_id="108234857329...",
    provider_email="user@gmail.com",
    is_primary=False
)
db.add(provider)
db.commit()
```

### Crear Token de Reset de Contraseña

```python
from app.models import PasswordReset
from datetime import datetime, timedelta
import secrets

token = PasswordReset(
    user_id=user.id,
    token=secrets.token_urlsafe(32),
    expires_at=datetime.utcnow() + timedelta(hours=24),
    is_used=False
)
db.add(token)
db.commit()
```

## 🔧 Configuración

Ver [.env.example](.env.example) para variables de entorno.

## 📚 Dependencias

- **FastAPI**: Framework web asincrónico
- **SQLAlchemy 2.0**: ORM y query builder
- **psycopg2**: Driver PostgreSQL
- **Pydantic**: Validación de datos
- **python-jose**: JWT
- **passlib + bcrypt**: Password hashing
- **google-auth**: OAuth de Google
- **Redis**: Caché y colas

## 🗃️ Base de Datos

PostgreSQL 15 con soporte para:
- UUID nativo
- Enums
- Índices avanzados
- Row-Level Security (RLS) - implementable a nivel de aplicación

## ✅ Próximos Pasos

- [ ] Endpoints de autenticación (login, register, logout)
- [ ] OAuth2 con Google, Facebook, LinkedIn
- [ ] Generación y validación de JWT
- [ ] Recuperación de contraseña
- [ ] Verificación de email
- [ ] Migraciones con Alembic
- [ ] Tests unitarios y de integración
- [ ] Rate limiting
- [ ] Logs y monitoreo
