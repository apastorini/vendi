# 🗺️ Mapa de Documentación

**Guía orientativa para encontrar lo que necesitas en el proyecto**

> 🎯 **Comienza siempre por [INDEX.md](./INDEX.md)** - Es el punto de entrada principal.

---

## 🚀 Según Tu Necesidad

### 🎯 "Quiero empezar rápido"

1. Instala Docker + Docker Compose
2. Ejecuta: `docker-compose up -d`
3. Abre: http://localhost:3000
4. Lee: [Inicio Rápido en INDEX.md](./INDEX.md#-inicio-rápido)

**Docs:** 
- [docker-compose.yml](./docker-compose.yml) - Servicios
- [README.md](./README.md) - Overview rápido

---

### 📚 "Quiero entender todo"

1. Lee: [INDEX.md](./INDEX.md) - Punto de entrada
2. Lee: [ROADMAP.md](/.ai/ROADMAP.md) - Plan 4-iteraciones
3. Lee: [PROGRESS.md](./PROGRESS.md) - Status actual
4. Revisa: [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) - Las 12 decisiones clave

**Duración:** ~1 hora de lectura

---

### 🏗️ "Quiero entender las decisiones técnicas"

**Para decisión específica:**

| Decisión | ADR | Ubicación |
|----------|-----|-----------|
| Multitenancy | ADR-001 | [ARCHITECTURE_DECISIONS.md#adr-001](/.ai/ARCHITECTURE_DECISIONS.md#adr-001-user-centric-multitenancy) |
| Microservices | ADR-002 | [ARCHITECTURE_DECISIONS.md#adr-002](/.ai/ARCHITECTURE_DECISIONS.md#adr-002-microservices-architecture) |
| Single Database | ADR-003 | [ARCHITECTURE_DECISIONS.md#adr-003](/.ai/ARCHITECTURE_DECISIONS.md#adr-003-single-postgresql-database) |
| RLS Security | ADR-004 | [ARCHITECTURE_DECISIONS.md#adr-004](/.ai/ARCHITECTURE_DECISIONS.md#adr-004-postgresql-rls-for-data-isolation) |
| Twilio WhatsApp | ADR-005 | [ARCHITECTURE_DECISIONS.md#adr-005](/.ai/ARCHITECTURE_DECISIONS.md#adr-005-twilio-sandbox-for-whatsapp) |
| React Stack | ADR-011 | [ARCHITECTURE_DECISIONS.md#adr-011](/.ai/ARCHITECTURE_DECISIONS.md#adr-011-react-18-typescript-vite) |
| Docker Deploy | ADR-009 | [ARCHITECTURE_DECISIONS.md#adr-009](/.ai/ARCHITECTURE_DECISIONS.md#adr-009-docker-compose-for-local-development) |

**Todos los 12 ADRs:** [Ver ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md)

---

### 📖 "Quiero entender cómo se desarrolló"

**Por sesión:**

| Sesión | Tema | Bitácora | Entregas |
|--------|------|----------|----------|
| #1 | SQLAlchemy Models | [Ver](/.ai/bitacora/2026-02-12_001_sqlalchemy-identity-models/) | Identity models (~1000 LOC) |
| #2 | Email & Password Reset | [Ver](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/) | Resend integration (~723 LOC) |
| #3 | Memory Bank | [Ver](/.ai/bitacora/2026-02-12_003_memory-bank-setup/) | MANIFEST + CONVENTIONS |
| #4 | Análisis & ADRs | [Ver](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/) | ROADMAP + 12 ADRs |
| #5 | Iter 1 MVP | [Ver](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/) | 4 servicios + UI + Docker |

**Acceso a todas:** [.ai/bitacora/INDEX.md](/.ai/bitacora/INDEX.md)

---

### 💻 "Quiero desarrollo local"

**Setup:**
```bash
cd c:\ia-dev
docker-compose up -d
```

**Después:**
- Código frontend: `services/app/src/`
- Código backend: `services/{service}/app/`
- Config: `docker-compose.yml`

**Docs:**
- [services/identity/README.md](./services/identity/README.md) - Identity Service
- [services/contact/README.md](./services/contact/README.md) - Contact Service
- [docker-compose.yml](./docker-compose.yml) - Orquestación

---

### ✍️ "Quiero agregar una feature nueva"

**Protocolo obligatorio:**

1. Lee: [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) (10 minutos)
2. Crea bitácora en: `.ai/bitacora/FECHA_NNN_descripcion/`
3. Archivo 1: `PROMPT.md` (qué se pidió)
4. Archivo 2: `DELIVERABLES.md` (qué se entregó)
5. Archivo 3: `CHANGES.md` (matriz de cambios)
6. Archivo 4: `NOTES.md` (decisiones + FAQs)
7. Actualiza: [STATUS.md](/.ai/memory-bank/STATUS.md)
8. Actualiza: [CHANGELOG.md](/.ai/CHANGELOG.md)

**Docs:**
- [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) - Política de trabajo
- [Ejemplo Bitácora #5](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/) - Ver estructura

---

### 🔍 "Necesito encontrar algo específico"

**Busca por tema:**

| Tema | Dónde buscar |
|------|-------------|
| Autenticación JWT | [ARCHITECTURE_DECISIONS.md#adr-006](/.ai/ARCHITECTURE_DECISIONS.md#adr-006) |
| Email (Resend SDK) | [Bitácora #2](/.ai/bitacora/2026-02-12_002_email-provider-password-reset/) |
| Multitenancy RLS | [ARCHITECTURE_DECISIONS.md#adr-004](/.ai/ARCHITECTURE_DECISIONS.md#adr-004) |
| WhatsApp Twilio | [ARCHITECTURE_DECISIONS.md#adr-005](/.ai/ARCHITECTURE_DECISIONS.md#adr-005) |
| React Setup | [ARCHITECTURE_DECISIONS.md#adr-011](/.ai/ARCHITECTURE_DECISIONS.md#adr-011) |
| Database Schema | [Bitácora #4 NOTES](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md) |
| API Endpoints | [Bitácora #5 DELIVERABLES](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/DELIVERABLES.md) |
| Roadmap Future | [ROADMAP.md](/.ai/ROADMAP.md) |
| Progress Status | [PROGRESS.md](./PROGRESS.md) |
| Memory Bank | [memory-bank/](/.ai/memory-bank/) |

---

### 🐛 "Encontré un bug o issue"

1. Reproduce localmente: `docker-compose up -d`
2. Revisa logs: `docker-compose logs {servicio}`
3. Consulta archivo `.md` del servicio
4. Revisa bitácora relevante
5. Crea nueva bitácora documentando fix

**Docs:**
- [Troubleshooting en INDEX.md](./INDEX.md#-troubleshooting)
- Logs: `docker-compose logs`

---

### 🔄 "Quiero ver el historial completo"

**Opciones:**

1. **Por sesión:** [.ai/bitacora/INDEX.md](/.ai/bitacora/INDEX.md)
2. **Por cambio:** `git log --oneline`
3. **Por feature:** [CHANGELOG.md](/.ai/CHANGELOG.md)
4. **Por servicio:** `services/{service}/CHANGELOG.md`
5. **Por decisión:** Busca ADR en [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md)

---

### 📊 "Quiero entender el progreso"

**Documentos clave:**

1. [PROGRESS.md](./PROGRESS.md) - Meter de iteraciones + timeline
2. [STATUS.md](/.ai/memory-bank/STATUS.md) - Estado actual
3. [ROADMAP.md](/.ai/ROADMAP.md) - Plan futuro
4. [CHANGELOG.md](/.ai/CHANGELOG.md) - Qué cambió en cada versión

**Todos los documentos:** [INDEX.md](./INDEX.md)

---

## 📂 Mapa de Carpetas

```
c:\ia-dev/
│
├── 📄 INDEX.md ⭐
│   └─ MASTER README - Punto de entrada total
│
├── 📄 README.md
│   └─ Overview breve + Quick start
│
├── 📄 PROGRESS.md
│   └─ Progreso iteraciones + timeline
│
├── 📄 DOCUMENTATION_MAP.md (Este archivo)
│   └─ Guía de navegación
│
├── docker-compose.yml
│   └─ Orquestación of 8 servicios
│
├── .ai/
│   │
│   ├── ROADMAP.md (700 líneas)
│   │   └─ Plan 4-iteraciones detallado
│   │
│   ├── ARCHITECTURE_DECISIONS.md (1200 líneas)
│   │   └─ 12 ADRs + contexto + rationale
│   │
│   ├── CHANGELOG.md
│   │   └─ Histórico cambios por versión
│   │
│   ├── memory-bank/
│   │   ├── MANIFEST.md (Índice maestro)
│   │   ├── CONVENTIONS.md (Políticas trabajo) ⭐
│   │   └── STATUS.md (Estado actual)
│   │
│   ├── bitacora/
│   │   ├── INDEX.md (Listado sesiones)
│   │   ├── 2026-02-12_001_sqlalchemy-identity-models/
│   │   ├── 2026-02-12_002_email-provider-password-reset/
│   │   ├── 2026-02-12_003_memory-bank-setup/
│   │   ├── 2026-02-12_004_casos-uso-iteracion-1/
│   │   └── 2026-02-12_005_iteration-1-implementation/
│   │
│   ├── deprecated/
│   │   └── README.md (Explicación archivos legacy)
│   │
│   └── guides/ (Futuro)
│       ├── DEVELOPMENT_WORKFLOW.md
│       ├── DATABASE_GUIDE.md
│       └── TESTING_GUIDE.md
│
├── services/
│   ├── identity/
│   │   ├── README.md (Service overview)
│   │   ├── CHANGELOG.md (Service history)
│   │   └── app/
│   │
│   ├── contact/
│   │   ├── README.md
│   │   ├── CHANGELOG.md
│   │   └── app/
│   │
│   ├── business/
│   │   ├── README.md
│   │   ├── CHANGELOG.md
│   │   └── app/
│   │
│   ├── whatsapp/
│   │   ├── README.md
│   │   ├── CHANGELOG.md
│   │   └── app/
│   │
│   ├── campaign/
│   │   ├── README.md
│   │   ├── CHANGELOG.md
│   │   └── app/
│   │
│   └── app/ (React Frontend)
│       ├── README.md
│       ├── package.json
│       ├── vite.config.ts
│       └── src/
│
└── docs/
    └── casos de uso.md (Original requirements)
```

---

## 🔎 Búsqueda Rápida

### Por Pregunta

**"¿Cómo se autentica?"**
→ [ARCHITECTURE_DECISIONS.md#adr-006](/.ai/ARCHITECTURE_DECISIONS.md#adr-006-jwt-for-api-authentication)

**"¿Cómo es el schema de BD?"**
→ [Bitácora #4 - NOTES.md](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md) (busca "schema")

**"¿Cómo funciona multitenancy?"**
→ [ARCHITECTURE_DECISIONS.md#adr-001](/.ai/ARCHITECTURE_DECISIONS.md#adr-001) + [Bitácora #4](/.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/)

**"¿Cómo se integró Twilio?"**
→ [Bitácora #5 - NOTES.md](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/NOTES.md) (busca "Twilio")

**"¿Cuál es el plan futuro?"**
→ [ROADMAP.md](/.ai/ROADMAP.md) + [PROGRESS.md](./PROGRESS.md)

**"¿Cómo debo trabajar?"**
→ [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) ⭐ **LECTURA OBLIGATORIA**

**"¿Qué cambió en la última versión?"**
→ [CHANGELOG.md](/.ai/CHANGELOG.md)

**"¿Dónde está el código de [feature]?"**
→ [INDEX.md - Estructura de Carpetas](./INDEX.md#estructura-de-carpetas)

---

### Por Rol

**👨‍💼 Project Manager**
- [PROGRESS.md](./PROGRESS.md) - Meter de iteraciones
- [ROADMAP.md](/.ai/ROADMAP.md) - Timeline
- [STATUS.md](/.ai/memory-bank/STATUS.md) - Estado

**👨‍💻 Developer**
- [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) ⭐ (LEER PRIMERO)
- [docker-compose.yml](./docker-compose.yml) - Setup
- [services/{service}/README.md](./services/identity/README.md) - Docs servicio
- [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) - Decisiones
- Código en `services/`

**🏗️ Architect**
- [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) - 12 ADRs
- [ROADMAP.md](/.ai/ROADMAP.md) - Plan escalabilidad
- [Bitácoras](/.ai/bitacora/) - Decisiones por sesión

**📚 Tech Writer**
- [INDEX.md](./INDEX.md) - Template overview
- [Memory Bank](/.ai/memory-bank/) - Sistema documentación
- [Deprecated](/.ai/deprecated/README.md) - Archivos legacy

**🧪 QA/Tester**
- [PROGRESS.md](./PROGRESS.md) - Features completadas
- [docker-compose.yml](./docker-compose.yml) - Servicios
- [Bitácora #5 DELIVERABLES](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/DELIVERABLES.md) - API endpoints
- [Troubleshooting en INDEX.md](./INDEX.md#-troubleshooting)

**🚀 DevOps**
- [docker-compose.yml](./docker-compose.yml) - Current setup
- [ROADMAP.md](/.ai/ROADMAP.md) - K8s coming Iter 2-3
- [ADR-009](/.ai/ARCHITECTURE_DECISIONS.md#adr-009-docker-compose-for-local-development)

---

## 🎓 Learning Paths

### 🟢 Beginner (Nuevo en el proyecto)

**Tiempo:** 2-3 horas  
**Path:**
1. [INDEX.md](./INDEX.md) (30 min) - Overview general
2. [README.md](./README.md) (20 min) - Quick start
3. Setup local: `docker-compose up -d` (15 min)
4. Explore UI: http://localhost:3000 (30 min)
5. [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) - ADRs 1-5 (60 min)
6. [Bitácora #5](/.ai/bitacora/2026-02-12_005_iteration-1-implementation/) - DELIVERABLES (30 min)

**Objetivo:** Entender qué se construyó y por qué.

---

### 🟡 Intermediate (Ya on-boarded)

**Tiempo:** 4-6 horas  
**Path:**
1. [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) (completo) (90 min)
2. [ROADMAP.md](/.ai/ROADMAP.md) - Plan futuro (60 min)
3. [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) (30 min)
4. Revisa código servicios (180 min)
5. [Bitácoras #1-5](/.ai/bitacora/INDEX.md) (60 min)

**Objetivo:** Listo para hacer PR/features.

---

### 🔴 Advanced (Necesitas dominar todo)

**Tiempo:** 8+ horas  
**Path:**
1. Completa [Intermediate](#-intermediate-ya-on-boarded) arriba
2. [Bitácoras #1-5](/.ai/bitacora/) - Completas + NOTES.md (120 min)
3. `git log --all` - Visualiza cambios (60 min)
4. Revisa código detallado + tests (180+ min)
5. Deploy local custom setup (variable)

**Objetivo:** Podrías reescribir el proyecto desde cero.

---

## 📞 Referencia Rápida

| Pregunta | Respuesta |
|----------|-----------|
| ¿Por dónde empiezo? | [INDEX.md](./INDEX.md) |
| ¿Cómo ejecuto el proyecto? | [docker-compose up -d](./docker-compose.yml) |
| ¿Cuál es el plan? | [ROADMAP.md](/.ai/ROADMAP.md) |
| ¿Dónde está el código? | [services/](./services/) |
| ¿Cómo contribuyo? | [CONVENTIONS.md](/.ai/memory-bank/CONVENTIONS.md) |
| ¿Qué se completó? | [PROGRESS.md](./PROGRESS.md) |
| ¿Cómo se tomó esa decisión? | [ARCHITECTURE_DECISIONS.md](/.ai/ARCHITECTURE_DECISIONS.md) |
| ¿Detalles de Sesión N? | [.ai/bitacora/INDEX.md](/.ai/bitacora/INDEX.md) |
| ¿Status actual? | [STATUS.md](/.ai/memory-bank/STATUS.md) |
| ¿Qué cambió? | [CHANGELOG.md](/.ai/CHANGELOG.md) |

---

**Últimamente actualizado:** 2026-02-12  
**Mantenedor:** GitHub Copilot + User  
**Propósito:** Guía orientativa fácil de leer

