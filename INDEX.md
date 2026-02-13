# IA Platform 🚀  

**Plataforma Omnicanal de Marketing B2B - Arquitectura Microservicios**

> **Última actualización:** 2026-02-12 | **Versión:** 0.1.0 (Iteration 1 MVP)

---

## 🎯 Índice General (Punto de Entrada)

Bienvenido al hub central de documentación. Selecciona tu ruta según lo que necesites:

### 🚀 **PARA EMPEZAR RÁPIDO**

- **¿Quiero ejecutar el proyecto ahora?**  
  → Ve a [Inicio Rápido](#-inicio-rápido) abajo

- **¿Quiero entender la arquitectura?**  
  → Lee [Arquitectura del Proyecto](#-arquitectura-del-proyecto)

- **¿Necesito referencias técnicas?**  
  → Consulta [Decisiones Arquitectónicas](/.ai/ARCHITECTURE_DECISIONS.md) (12 ADRs)

---

## 📚 **DOCUMENTACIÓN POR CATEGORÍA**

### 🏗️ **Arquitectura & Diseño**

| Documento | Descripción | Tiempo |
|-----------|-------------|--------|
| [ROADMAP.md](/.ai/ROADMAP.md) | Plan de 4 iteraciones, alcance, timeline | 10 min |
| [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) | 12 ADRs con contexto y rationale | 20 min |
| [CHANGELOG.md](/.ai/CHANGELOG.md) | Histórico completo de cambios por versión | 10 min |

### 📖 **Bitácoras Históricas** (Sesiones #1-5)

Accede al histórico completo de desarrollo por sesión:

| Sesión | Tema | Archivos | Status |
|--------|------|----------|--------|
| **#1** | SQLAlchemy Identity Models | [PROMPT](/.ai/bitacora/2026-02-12_001_sqlalchemy-identity-models/PROMPT.md) \| [DELIVERABLES](/.ai/bitacora/2026-02-12_001_sqlalchemy-identity-models/DELIVERABLES.md) \| [CHANGES](/.ai/bitacora/2026-02-12_001_sqlalchemy-identity-models/CHANGES.md) \| [NOTES](/.ai/bitacora/2026-02-12_001_sqlalchemy-identity-models/NOTES.md) | ✅ |
| **#2** | Email Provider & Password Reset | [PROMPT](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/PROMPT.md) \| [DELIVERABLES](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/DELIVERABLES.md) \| [CHANGES](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/CHANGES.md) \| [NOTES](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/NOTES.md) | ✅ |
| **#3** | Memory Bank System | [PROMPT](/.ai/bitacora/2026-02-12_003_memory-bank-setup/PROMPT.md) \| [DELIVERABLES](/.ai/bitacora/2026-02-12_003_memory-bank-setup/DELIVERABLES.md) \| [CHANGES](/.ai/bitacora/2026-02-12_003_memory-bank-setup/CHANGES.md) \| [NOTES](/.ai/bitacora/2026-02-12_003_memory-bank-setup/NOTES.md) | ✅ |
| **#4** | Análisis Casos de Uso | [PROMPT](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/PROMPT.md) \| [DELIVERABLES](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/DELIVERABLES.md) \| [CHANGES](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/CHANGES.md) \| [NOTES](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md) | ✅ |
| **#5** | Iteration 1 MVP Implementation | [PROMPT](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/PROMPT.md) \| [DELIVERABLES](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/DELIVERABLES.md) \| [CHANGES](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/CHANGES.md) \| [NOTES](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/NOTES.md) | ✅ |

### 🧠 **Memory Bank** (Sistema de Documentación)

Administración centralizada de decisiones y políticas:

| Documento | Propósito | Lectura |
|-----------|-----------|---------|
| [memory-bank/MANIFEST.md](/.ai/memory-bank/MANIFEST.md) | Índice maestro de entregas | 5 min |
| [memory-bank/CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) | Políticas para cada nuevo prompt | 10 min |
| [memory-bank/STATUS.md](/.ai/memory-bank/STATUS.md) | Estado actual del proyecto | 5 min |

### 📋 **Requerimientos Originales**

| Documento | Contenido |
|-----------|-----------|
| [docs/casos de uso.md](./docs/casos%20de%20uso.md) | 10 casos de uso del proyecto |

---

## 📊 **PROGRESO DEL PROYECTO**

```
┌─────────────────────────────────────────────────────────────────┐
│                    ITERATION PROGRESS                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ITER 1 (MVP)           ████████████████████████ 100% ✅         │
│  - 5 Services           ✅ Contact, Business, WhatsApp, Campaign │
│  - 34+ Endpoints        ✅ All defined                           │
│  - React UI             ✅ Scaffold + 2 pages                    │
│  - Docker Compose       ✅ Complete                              │
│                                                                  │
│  ITER 2 (Enhancement)   ░░░░░░░░░░░░░░░░░░░░░░░░░  0% ⏳        │
│  - Multi-Channel        ⏳ Telegram, Instagram, Facebook         │
│  - Async Processing     ⏳ Redis + Celery                        │
│  - Performance          ⏳ Caching + Optimization                 │
│                                                                  │
│  ITER 3 (Enterprise)    ░░░░░░░░░░░░░░░░░░░░░░░░░  0% 🔮        │
│  - Team Collaboration   🔮 Multi-user per business              │
│  - Workflows            🔮 Custom automation                     │
│  - Payment Integration  🔮 Stripe/PayPal                         │
│                                                                  │
│  ITER 4 (AI)            ░░░░░░░░░░░░░░░░░░░░░░░░░  0% 🤖        │
│  - AI Chatbots          🤖 LLM integration                       │
│  - Predictive Targeting 🤖 ML models                             │
│  - Auto-campaigns       🤖 Intelligent generation                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**Detalles por Iteración:**

### ✅ **Iteration 1: Core MVP** (Completada 2026-02-12)

**5 Servicios Implementados:**
- **Identity Service** (~1700 LOC) - Auth, OAuth, password reset
- **Contact Service** (~450 LOC) - CRUD, CSV import, deduplicación
- **Business Service** (~200 LOC) - Multi-business support
- **WhatsApp Service** (~380 LOC) - Twilio integration
- **Campaign Service** (~250 LOC) - Campaign management

**Infrestructura:**
- React 18 UI (~1200 LOC)
- Docker Compose (8 servicios)
- PostgreSQL + Redis

**Estadísticas:**
- 34+ endpoints
- 10+ modelos de BD
- 12 ADRs aprobados
- ~9300 LOC código
- ~4500 LOC documentación

[Ver detalles completos →](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/DELIVERABLES.md)

### ⏳ **Iteration 2: Multi-Channel** (Planificado)

- Telegram, Instagram, Facebook services
- Redis caching + async processing
- Database performance optimization
- 80%+ test coverage

### 🔮 **Iteration 3: Enterprise** (Research Phase)

- Team collaboration (multi-user per business)
- Custom workflows & automation
- Payment processing integration

### 🤖 **Iteration 4: AI & Intelligence** (Research Phase)

- AI-powered chatbots (LLM integration)
- Predictive audience targeting
- Auto-campaign generation

---

## 🚀 **INICIO RÁPIDO**

### 1️⃣ **Requisitos Previos**

```bash
# Windows
- Docker & Docker Compose
- Node.js 18+ (para UI)
- Python 3.11+ (para backend, opcional)
```

### 2️⃣ **Ejecutar Localmente**

```bash
# Clonar/entrar al proyecto
cd c:\ia-dev

# Iniciar todos los servicios
docker-compose up -d

# Verificar que todo está corriendo
docker-compose ps

# Ver logs
docker-compose logs -f
```

### 3️⃣ **Acceder a las Aplicaciones**

| Servicio | URL | Puerto |
|----------|-----|--------|
| **Frontend (React)** | http://localhost:3000 | 3000 |
| **Identity Service** | http://localhost:8001 | 8001 |
| **Business Service** | http://localhost:8002 | 8002 |
| **Contact Service** | http://localhost:8003 | 8003 |
| **WhatsApp Service** | http://localhost:8004 | 8004 |
| **Campaign Service** | http://localhost:8005 | 8005 |
| **PostgreSQL** | localhost:5432 | 5432 |
| **Redis** | localhost:6379 | 6379 |

### 4️⃣ **Crear Primer Usuario**

```bash
curl -X POST http://localhost:8001/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User"
  }'
```

---

## 🏗️ **ARQUITECTURA DEL PROYECTO**

### Estructura de Carpetas

```
c:\ia-dev/
│
├── services/                          # 5 servicios
│   ├── identity/                      # (Sessions #1-3) Auth core
│   │   ├── app/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── CHANGELOG.md
│   │
│   ├── contact/                       # (Session #5) Contact management
│   │   ├── app/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── business/                      # (Session #5) Business profiles
│   │   ├── app/
│   │   └── requirements.txt
│   │
│   ├── whatsapp/                      # (Session #5) WhatsApp messaging
│   │   ├── app/
│   │   └── requirements.txt
│   │
│   ├── campaign/                      # (Session #5) Campaigns
│   │   ├── app/
│   │   └── requirements.txt
│   │
│   └── app/                           # (Session #5) React Frontend
│       ├── src/
│       ├── Dockerfile
│       ├── package.json
│       └── vite.config.ts
│
├── .ai/                               # AI Memory Bank
│   ├── ROADMAP.md                     # 4-iteration plan
│   ├── ARCHITECTURE_DECISIONS.md      # 12 ADRs
│   ├── CHANGELOG.md                   # Project changelog
│   │
│   ├── memory-bank/                   # Central documentation system
│   │   ├── MANIFEST.md                # Master index
│   │   ├── CONVENTIONS.md             # Policies
│   │   └── STATUS.md                  # Current status
│   │
│   ├── bitacora/                      # Session-by-session audit trail
│   │   ├── 2026-02-12_001_sqlalchemy-identity-models/
│   │   ├── 2026-02-12_002_email-provider-password-reset/
│   │   ├── 2026-02-12_003_memory-bank-setup/
│   │   ├── 2026-02-12_004_casos-uso-iteracion-1/
│   │   └── 2026-02-12_005_iteration-1-implementation/
│   │
│   └── deprecated/                    # Legacy documentation (reference only)
│       └── [old files]
│
├── docs/                              # Project documentation
│   ├── README.md                      # Overview breve + quick start
│   ├── QUICK_START.md                 # 30 segundos para ejecutar
│   ├── PROGRESS.md                    # Progreso iteraciones + timeline
│   ├── DOCUMENTATION_MAP.md           # Guía navegación
│   ├── SUMMARY.md                     # Resumen ejecutivo
│   ├── DOCUMENTATION_CLEANUP.md       # Cómo se reorganizó
│   └── casos de uso.md                # Original requirements (10 use cases)
│
├── docker-compose.yml                 # Service orchestration
├── INDEX.md ⭐                        # Master README (punto de entrada)
├── .env.local.example                 # Environment variables template
└── [otros archivos de config]
```

### Decisiones Arquitectónicas Principales

| Decisión | Status | Ver |
|----------|--------|-----|
| User-centric multitenancy | ✅ | [ADR-001](/.ai/ARCHITECTURE_DECISIONS.md#adr-001-user-centric-multitenancy) |
| Microservices per domain | ✅ | [ADR-002](/.ai/ARCHITECTURE_DECISIONS.md#adr-002-microservices) |
| Single PostgreSQL (Iter 1) | ✅ | [ADR-003](/.ai/ARCHITECTURE_DECISIONS.md#adr-003-single-database) |
| PostgreSQL RLS for security | ✅ | [ADR-004](/.ai/ARCHITECTURE_DECISIONS.md#adr-004-rls) |
| Twilio Sandbox for WhatsApp | ✅ | [ADR-005](/.ai/ARCHITECTURE_DECISIONS.md#adr-005-twilio) |
| React 18 + TypeScript + Vite | ✅ | [ADR-011](/.ai/ARCHITECTURE_DECISIONS.md#adr-011-react) |

**Ver todas las 12 decisiones:** [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md)

---

## 📖 **CÓMO USAR ESTA DOCUMENTACIÓN**

### 🎯 "Quiero entender la historia del proyecto"
1. Lee [ROADMAP.md](/.ai/ROADMAP.md) - El plan de 4 iteraciones
2. Revisa [CHANGELOG.md](/.ai/CHANGELOG.md) - Qué cambió en cada versión
3. Consulta [memory-bank/MANIFEST.md](/.ai/memory-bank/MANIFEST.md) - Entregas por sesión

### 🏗️ "Quiero entender las decisiones técnicas"
1. Lee [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) - Los 12 ADRs
2. Consulta las bitácoras relevantes - Detalles de cada sesión
3. Revisa [memory-bank/STATUS.md](/.ai/memory-bank/STATUS.md) - Estado actual

### 🚀 "Quiero empezar a desarrollar"
1. Lee [Inicio Rápido](#-inicio-rápido) arriba
2. Consulta [docker-compose.yml](./docker-compose.yml) - Servicios
3. Revisa [memory-bank/CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) - Políticas para nuevo trabajo

### 📝 "Quiero agregar nueva funcionalidad"
1. Lee [memory-bank/CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) - Protocolo obligatorio
2. Crea bitácora en `.ai/bitacora/FECHA_NNN_nombre/` con 4 archivos
3. Actualiza [memory-bank/STATUS.md](/.ai/memory-bank/STATUS.md)
4. Actualiza [services/{service}/CHANGELOG.md](./services/identity/CHANGELOG.md)

### 🔍 "Necesito encontrar información específica"
- **¿Cómo funciona la autenticación?** → Ver [Password Reset Implementation](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/NOTES.md)
- **¿Cómo está organizada la BD?** → Ver [Bitácora #4 - Database Design](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md)
- **¿Qué seguridad tiene?** → Ver [ARCHITECTURE_DECISIONS.md - ADR-004](/.ai/ARCHITECTURE_DECISIONS.md#adr-004-postgresql-rls)
- **¿Cómo escala?** → Ver [ROADMAP.md - Iter 2-4](/.ai/ROADMAP.md)

---

## 📋 **CONVENCIONES DEL PROYECTO**

### Memory Bank System

Todo trabajo se documenta usando el **Memory Bank System**:

```
.ai/bitacora/
└── FECHA_NNN_descripcion/
    ├── PROMPT.md          (Qué pidió el usuario)
    ├── DELIVERABLES.md    (Qué se entregó)
    ├── CHANGES.md         (Matriz de cambios)
    └── NOTES.md           (Decisiones técnicas + FAQs)
```

**Beneficios:**
- ✅ Audit trail completo por sesión
- ✅ Nada se olvida (incrementalidad)
- ✅ Fácil entender por qué se tomó cada decisión
- ✅ Escalable a 1000+ entregas

### Cómo Contribuir

**Antes de empezar:**
1. Revisa [memory-bank/CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md)
2. Crea una bitácora para tu trabajo
3. Documenta PROMPT → DELIVERABLES → CHANGES → NOTES
4. Actualiza STATUS.md y CHANGELOG.md

---

## 📊 **MÉTRICAS DEL PROYECTO**

| Métrica | Valor |
|---------|-------|
| **Servicios Completados** | 5 (Identity + 4 nuevos) |
| **Endpoints Implementados** | 34+ |
| **Líneas de Código** | ~9300 |
| **Líneas de Documentación** | ~4500 |
| **Archivos Creados** | 45+ |
| **Sesiones Completadas** | 5 |
| **Decisiones Arquitectónicas** | 12 ADRs |
| **Iteraciones Planeadas** | 4 |
| **Status Actual** | ✅ Iteration 1 MVP Ready |

---

## 🆘 **TROUBLESHOOTING**

### Docker Issues

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs {service-name}

# Restart all
docker-compose restart

# Full cleanup & rebuild
docker-compose down -v
docker-compose up -d --build
```

### Database Issues

```bash
# Access PostgreSQL
docker-compose exec postgres psql -U ia_user -d ia_dev

# Check tables
\dt

# Reset database
docker-compose exec postgres dropdb -U ia_user ia_dev
docker-compose exec postgres createdb -U ia_user ia_dev
```

---

## 📞 **REFERENCIAS RÁPIDAS**

| Necesito... | Ver... |
|------------|--------|
| Entender la visión completa | [ROADMAP.md](/.ai/ROADMAP.md) |
| Decisiones técnicas | [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) |
| Estado actual del proyecto | [STATUS.md](/.ai/memory-bank/STATUS.md) |
| Qué cambió por versión | [CHANGELOG.md](/.ai/CHANGELOG.md) |
| Historia sesión por sesión | [Bitácoras](/.ai/bitacora/) |
| Ejecutar localmente | [docker-compose.yml](./docker-compose.yml) |
| Políticas de desarrollo | [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) |
| Estructura del código | [Estructura de Carpetas](#estructura-de-carpetas) arriba |

---

## 📄 **LICENCIA & ESTADO**

**Versión:** 0.1.0 (Iteration 1 MVP)  
**Estado:** 🟢 Ready for Testing  
**Última Actualización:** 2026-02-12  
**Mantenedor:** GitHub Copilot + User  

---

**¿Preguntas?** Consulta las [bitácoras](/.ai/bitacora/) o [memory bank](/.ai/memory-bank/).  
**¿Listo para contribuir?** Lee [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md).
