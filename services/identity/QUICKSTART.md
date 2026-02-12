"""
Identity Service - Guía de Inicio Rápido
"""

QUICK_START = """
╔════════════════════════════════════════════════════════════════════════════╗
║                    IDENTITY SERVICE - QUICK START GUIDE                    ║
╚════════════════════════════════════════════════════════════════════════════╝

## 📦 INSTALACIÓN

1. NAVEGAR AL DIRECTORIO DEL SERVICIO
   cd services/identity

2. CREAR Y ACTIVAR VIRTUAL ENVIRONMENT
   # En Windows (PowerShell):
   python -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   
   # En macOS/Linux:
   python -m venv venv
   source venv/bin/activate

3. INSTALAR DEPENDENCIAS
   pip install -r requirements.txt

4. CONFIGURAR VARIABLES DE ENTORNO
   cp .env.local.example .env.local
   # Editar .env.local con tus valores (ver sección CONFIGURACIÓN)

5. CREAR TABLAS EN BASE DE DATOS
   python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"

   Deberías ver un mensaje como:
   ✅ Tablas creadas exitosamente


## 🚀 EJECUTAR EL SERVIDOR

# Modo desarrollo (con auto-reload)
uvicorn app.main:app --reload --port 8001

# Deberías ver:
# INFO:     Uvicorn running on http://127.0.0.1:8001
# INFO:     Application startup complete

# Abrir en navegador:
# http://localhost:8001/docs (Swagger API Documentation)
# http://localhost:8001/health (Health check)


## 🛠️ CONFIGURACIÓN MÍNIMA

### 1. Crear archivo .env.local

```
# Database
DATABASE_URL=postgresql://admin:password123@localhost:5432/vendi_main

# JWT Secret
SECRET_KEY=tu-clave-super-secreta-min-32-caracteres

# Google OAuth (opcional, necesario para Google login)
GOOGLE_CLIENT_ID=tu-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=tu-google-client-secret
```

### 2. Asegurar que PostgreSQL esté corriendo

# Opción A: Con Docker (recomendado)
docker-compose up -d db

# Opción B: PostgreSQL local
# Verificar que el servicio esté corriendo en puerto 5432


## 📚 DOCUMENTACIÓN DISPONIBLE

1. **README.md** - Documentación completa de arquitectura y modelos
2. **STRUCTURE.md** - Resumen de estructura y características
3. **SCHEMA.md** - Diagrama Entity-Relationship
4. **EXAMPLES.py** - Ejemplos prácticos de uso
5. **Este archivo** - Quick Start


## 🔑 PRIMEROS PASOS: REGISTRAR UN USUARIO

### Opción 1: Usando Python interactivo

python
>>> from app.repositories import UserRepository
>>> from app.models import User
>>> from app.database import SessionLocal
>>> 
>>> db = SessionLocal()
>>> repo = UserRepository(db, User)
>>> 
>>> # Crear usuario
>>> user = repo.create_with_password(
...     email="test@example.com",
...     password="TestPassword123",
...     first_name="Test",
...     last_name="User"
... )
>>> 
>>> print(f"Usuario creado: {user.email}")
>>> db.close()


### Opción 2: Usando el archivo de ejemplos

1. Abrir EXAMPLES.py
2. Descomentar la función que quieras ejecutar
3. Ejecutar: python EXAMPLES.py


## 🧪 VERIFICAR QUE TODO FUNCIONA

1. CREAR USUARIO
   python -c "
from app.repositories import UserRepository
from app.models import User
from app.database import SessionLocal

db = SessionLocal()
repo = UserRepository(db, User)
user = repo.create_with_password(
    email='test@example.com',
    password='Test123456',
    first_name='Test'
)
print(f'✅ Usuario creado: {user.email}')
db.close()
"

2. VERIFICAR EN BASE DE DATOS
   psql -U admin -d vendi_main -c "SELECT id, email, is_active FROM \"user\";"

   Deberías ver algo como:
   id                    | email              | is_active
   ----------------------+--------------------+-----------
   12345-67890...       | test@example.com   | t

3. LOGIN Y GENERAR TOKENS
   python -c "
from app.repositories import UserRepository
from app.models import User, Tenant, UserRole
from app.database import SessionLocal
from app.utils import verify_token, create_access_token

db = SessionLocal()
repo = UserRepository(db, User)
user = repo.get_by_email('test@example.com')

# Verificar contraseña
if repo.verify_password(user, 'Test123456'):
    print(f'✅ Login exitoso: {user.email}')
    
    # Crear token (necesita un tenant)
    if user.tenants:
        token = create_access_token(
            user_id=user.id,
            tenant_id=user.tenants[0].id,
            email=user.email,
            role=UserRole.USER
        )
        print(f'✅ Token generado: {token[:50]}...')
        
        # Verificar token
        payload = verify_token(token)
        print(f'✅ Token válido: {payload}')

db.close()
"


## 📋 ESTRUCTURA DE DIRECTORIOS

services/identity/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app
│   ├── database.py                # SQLAlchemy config
│   ├── schemas.py                 # Pydantic schemas
│   ├── repositories.py            # BaseRepository
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py               # BaseModel
│   │   └── user.py               # Modelos de auth
│   ├── utils/
│   │   ├── __init__.py
│   │   └── security.py           # JWT, password
│   └── repositories/
│       ├── __init__.py
│       └── user_tenant.py        # Repos especializados
├── requirements.txt
├── Dockerfile
├── .env.local                     # Tu config local
├── .env.local.example             # Template
├── README.md                      # Documentación
├── STRUCTURE.md                   # Resumen
├── SCHEMA.md                      # Diagrama
└── EXAMPLES.py                    # Ejemplos


## 🐳 USANDO DOCKER

### Opción 1: Ejecutar con Docker Compose desde raíz del proyecto

cd ../..  # Volver a raíz
docker-compose up identity-service

# La aplicación está disponible en http://localhost:8001


### Opción 2: Building Docker image manualmente

cd services/identity

# Build
docker build -t vendi/identity:latest .

# Run
docker run -p 8001:8000 \\
  -e DATABASE_URL=postgresql://admin:password123@host.docker.internal:5432/vendi_main \\
  -e SECRET_KEY=tu-secret-key \\
  vendi/identity:latest


## 🔄 FLUJOS DE AUTENTICACIÓN

### FLUJO 1: REGISTRO CON EMAIL/PASSWORD

POST /auth/register
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "first_name": "Juan",
  "last_name": "Pérez"
}

Response:
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "user": { ... }
}


### FLUJO 2: LOGIN CON EMAIL/PASSWORD

POST /auth/login
{
  "email": "user@example.com",
  "password": "SecurePass123"
}

Response:
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "user": { ... }
}


### FLUJO 3: LOGIN CON GOOGLE OAUTH

POST /auth/google
{
  "id_token": "eyJhbGciOiJS...",  // Token de Google
  "tenant_id": "12345-67890..."   // Optional
}

Response:
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "user": { ... }
}


### FLUJO 4: REFRESH TOKEN

POST /auth/refresh
{
  "refresh_token": "eyJhbGc..."
}

Response:
{
  "access_token": "eyJhbGM..."
}


## 🚨 TROUBLESHOOTING

### Error: "postgresql://... cannot be established"
**Solución:** PostgreSQL no está corriendo
- Iniciar PostgreSQL: `docker-compose up -d db` (desde raíz)
- O iniciar manualmente tu servicio PostgreSQL local

### Error: "ModuleNotFoundError: No module named 'sqlalchemy'"
**Solución:** Dependencias no instaladas
- Ejecutar: `pip install -r requirements.txt`

### Error: "relation \"user\" does not exist"
**Solución:** Tablas no creadas en BD
- Ejecutar: `python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"`

### Error en JWT: "NoneType object has no attribute"
**Solución:** SECRET_KEY no configurada
- Asegurar que .env.local tiene SECRET_KEY configurada
- Recargar la aplicación

### Error: "CORS policy: No 'Access-Control-Allow-Origin'"
**Solución:** CORS headers no configurados
- Frontend debe estar en lista blanca
- Ver configuración de CORS en app/main.py


## 📞 PRÓXIMOS PASOS

[ ] 1. Implementar endpoints de autenticación (routes/auth.py)
[ ] 2. Agregar OAuth2 clients (utils/oauth.py)
[ ] 3. Implementar Email sending (utils/email.py)
[ ] 4. Agregar tests (tests/)
[ ] 5. Configurar logging
[ ] 6. Setup migraciones Alembic
[ ] 7. Documentar API con swagger
[ ] 8. Rate limiting & security headers


## 📚 RECURSOS ÚTILES

- SQLAlchemy Docs: https://docs.sqlalchemy.org/
- FastAPI Docs: https://fastapi.tiangolo.com/
- Pydantic Docs: https://docs.pydantic.dev/
- PostgreSQL Docs: https://www.postgresql.org/docs/
- JWT.io: https://jwt.io/ (para decodificar tokens)


## ✅ CHECKLIST DE SETUP

- [ ] Python 3.11+ instalado
- [ ] PostgreSQL 15 corriendo
- [ ] Virtual environment creado y activado
- [ ] Dependencias instaladas (pip install -r requirements.txt)
- [ ] .env.local configurado
- [ ] Tablas creadas en BD
- [ ] Servidor iniciado sin errores
- [ ] Acceso a /docs funciona
- [ ] Usuario de prueba creado
- [ ] Login funciona y genera tokens


╔════════════════════════════════════════════════════════════════════════════╗
║                           ¡LISTO PARA COMENZAR! 🚀                        ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

if __name__ == "__main__":
    print(QUICK_START)
