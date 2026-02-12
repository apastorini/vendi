# NOTES.md - Decisiones Técnicas & FAQs Sesión #4

**Fecha:** 2026-02-12  
**Sesión:** Análisis de Casos de Uso + Iteración 1  
**Tema:** Justificación arquitectónica

---

## 🎯 El Propósito de Esta Sesión

**Pregunta original:** "¿Qué queremos lograr en Iteración 1?"

**Respuesta:** Un sistema MVP funcional que:
1. ✅ Permita usuarios signup + login
2. ✅ Crear múltiples businesses
3. ✅ Importar contactos globales (CSV)
4. ✅ Enviar mensajes WhatsApp a contactos
5. ✅ Agrupar mensajes en campañas
6. ✅ Todo con arquitectura modular que escale a Iter 2+

**Resultado: 5 servicios desacoplados, 30+ endpoints, 12 ADRs**

---

## 🏗️ Por qué Microservicios (no Monolito)

### Opción A: Monolito (❌ Rechazado)
```
app/
├── auth/
├── business/
├── contact/
├── whatsapp/
└── campaign/

Ventajas:
- Deploying simple (un fat binary)
- Transacciones fáciles

Desventajas:
- Toda la app en 1 contenedor
- Si auth fails, todo cae
- Difícil escalar WhatsApp si tráfico ↑
- Manejo de dependencias complejo
- High coupling → hard to test
```

### Opción B: Microservicios (✅ Elegido)
```
services/
├── identity/
├── business/
├── contact/
├── whatsapp/
└── campaign/

Ventajas:
- Cada servicio independiente
- WhatsApp falla ≠ otros caen
- Escalar solo WhatsApp si needed
- Clear responsibilities
- Testeable por servicio
- Polyglot (cada servicio puede ser tech diferente)

Desventajas:
- Más complejo locally (5 contenedores)
- Eventual consistency (datos no 100% sync instant)
- Overhead de llamadas entre servicios
```

**Decisión:** Microservicios because:
1. Iter 1 simple (5 servicios, no 50)
2. WhatsApp puede necesitar scaling después
3. Clear separation of concerns
4. Fácil agregar nuevos canales (Telegram, IG, FB) en Iter 2

---

## 👤 Por qué User es el Tenant (no Business)

### Opción A: Business es Tenant (❌ Considerado)
```
Struktur:
Business (tenant)
├── User[] (members)
├── Contact[]
└── Campaign[]

Problema:
- User A crea Business 1
- User A crea Business 2
- User B invitado a Business 1
- User A ve los contactos de User B en Business 2?
  → Problemas seguridad/privacy

Si User A deja Business 1, ¿sus contactos se borran?
→ Complejidad de ownership
```

### Opción B: User es Tenant (✅ Elegido)
```
Structure:
User (tenant root)
├── Profile
├── Business[]*
│  ├── id, name, config
│  └─ Link to contacts []
└── Contact[]*
   ├─ id, phone, email
   └─ Per-user RLS (user_id = current_user)

Ventaja:
- User es siempre el dueño (clear RLS)
- Contacts globales (una piscina)
- Businesses permiten agrupar/etiquetar
- GDPR simple (delete user = todo borrado)
```

**Por qué User ≠ Business en Iter 1:**
- Teams (multi-user per business) = Iter 3
- Iter 1 enfocado en single user setup
- RLS más simple (no sharingcomplexity)
- Mi propios datos isolados per user

---

## 🔄 Twilio Sandbox: Por qué Gratuito en Iter 1

### Cost Analysis

**Opción A: Twilio Sandbox (FREE, pero limitado)**
```
Cost: $0 (free tier, $15/month después)
Limit: 50 pre-approved phone numbers
Perfect for: MVP testing, development

When to use:
- Iter 1: Testing with limited contacts
- Local development
- Internal QA
```

**Opción B: WhatsApp Business API (PAID)**
```
Cost: ~$0.08 per message (variable pricing)
Example: 1000 messages/day = $80/month
Limits: None (scalable)
Perfect for: Production

When to use:
- Iter 2+: Scale to real users
- Production deployment
```

**Decision Tree:**
```
Iter 1 (MVP):      Twilio Sandbox ✅ (free)
Iter 2 (testing):  Twilio Sandbox
Iter 3 (closed beta): WhatsApp Business API (paid)
Production:        WhatsApp Official API (negotiate)
```

**Why Twilio Sandbox now:**
1. Zero cost (MVP constraint)
2. Same SDK as production (easy migration)
3. Sufficient for 50 beta testers
4. Testing everything except scale

---

## 💾 Single DB (Iter 1) vs Multi-DB (Iter 2+)

### Current Approach: One PostgreSQL

```
postgres://
├── identity.*
├── business.*
├── contact.*
├── whatsapp.*
└── campaign.*

Benefits:
✅ Simple setup (1 container)
✅ Foreign keys between services
✅ Transactions easy
✅ Same ACID guarantees

Drawbacks:
❌ Schema coupling (if business service changes, affects others)
❌ Not true microservices (shared persistence)
```

### Future: Separate DBs per Service

```
postgres://identity/
postgres://contact/
postgres://whatsapp/
postgres://campaign/

Benefits:
✅ True data independence
✅ Each service owns schema
✅ Can use different tech (MongoDB for logs, etc.)

Drawbacks:
❌ Complex joins (cross-DB queries)
❌ Distributed transactions (Saga pattern needed)
❌ Eventual consistency
```

**Migration Path:**
```
Iter 1: Single DB + schemas per service
Iter 2: Evaluate if needed (probably not yet)
Iter 3: Split if scaling demands it
```

---

## 🔐 RLS (Row-Level Security) Implementation

### Defense in Depth Strategy

```
Layer 1: Database (PostgreSQL RLS)
├─ CREATE POLICY user_isolation ON contact
│  USING (user_id = current_user_id)
└─ Impossible to query other users' data (even with SQL injection)

Layer 2: Application (ORM filtering)
├─ Always filter by user_id
├─ No raw SQL queries
└─ Defense against developer mistakes

Layer 3: API (Authorization)
├─ JWT token validation
├─ rate limiting
└─ Defense against unauthorized access
```

### Example: Querying Contacts

```python
# BAD (vulnerable)
SELECT * FROM contact WHERE id = ?
# Attacker can pass any ID

# GOOD (with RLS)
SELECT * FROM contact 
WHERE id = ? AND user_id = current_user_id
# Even if ID is found, RLS blocks access

# EVEN BETTER (with PostgreSQL RLS policy)
-- Policy prevents anyone from seeing rows where user_id ≠ them
-- Zero way to escape this at DB level
```

---

## 📊 API Versioning: Why /v1

### Long-term API Management

```
/v1/contacts          # Current version
/v2/contacts          # Future if breaking changes
/v1/campaigns
/v2/campaigns
```

**Why not /latest or header-based?**
- Explicit version in URL = clear for clients
- Client can control migration timing
- Easy A/B testing
- Standard REST practice (AWS, GitHub, Stripe use this)

---

## ✅ FAQs Arquitectónicas

### P: ¿Por qué no usar Firebase para Iter 1?

**A:** Firebase is tempting for MVP:
- Authentication out-of-box
- Firestore for data
- Hosting included

But:
- ❌ WhatsApp webhooks need custom backend
- ❌ Campaign scheduling needs custom logic
- ❌ CSV import would be clunky
- ❌ Vendor lock-in (migrating away es pain)

Better: Custom backend gives full control, not much harder.

---

### P: ¿Por qué no React Native para mobile?

**A:** Iter 1 focus = web only
- React for web (admin, testing)
- Iter 2+: Can add React Native if needed

For now: Web app works on mobile browsers.

---

### P: ¿Cómo manejar contactos duplicados?

**A:** Phone number es unique key per user:
```sql
UNIQUE INDEX contact_user_phone ON contact(user_id, phone)
```

Si upload duplica:
- Same phone = UPDATE (merge metadata)
- Different = CREATE

Email duplicates allowed (phone is primary key for messaging).

---

### P: ¿Qué pasa si WhatsApp falla?

**A:** Services desacoplados:
- WhatsApp service down ≠ auth service fails
- User puede seguir managing contactos/campaigns
- WhatsApp sends retry on service recovery
- UI shows "WhatsApp offline" message

---

### P: ¿Cómo escalar para millones de contactos?

**A:** Not Iter 1 problem, but roadmap:
- Iter 2: Database indexing optimization
- Iter 2: Caching (Redis)
- Iter 3: Sharding by user_id
- Iter 4: Analytics service separate

For now: Optimize for correctness, not performance.

---

### P: ¿Necesitamos Kubernetes desde día 1?

**A:** NO. Iter 1:
- docker-compose local
- Deploy single instance (Heroku, Railway)
- Monitor logs

Iter 2: Kubernetes when scaling needed (10+ services).

---

## 🎓 Principios Clave (Reafirmada)

### 1. Incremental
> Cada iteración agrega, no reemplaza

Implicación: Código Iter 1 debe ser extensible (no hardcoded).

### 2. Modular
> Cada servicio != 1 responsabilidad. Loosely coupled.

Implicación: Contact Service no debe conocer WhatsApp internals.

### 3. Single Responsibility  
> Cada servicio hace UNA cosa bien

Implicación:
- Identity: Auth + tokens (NO contactos)
- Contact: CRUD, dedup, import (NO messaging)
- WhatsApp: Send, receive, webhooks (NO storage en WhatsApp)

### 4. Observable
> Logs, metrics, traces para entender qué pasa

Implicación: Cada servicio logs sus actions.

---

## 📝 Próximos Pasos después Iter 1

Después que Iter 1 esté DONE:

### Inmediato (Iter 2 Planning)
1. ✅ Análisis performance (QPS, latency)
2. ✅ Customer feedback loops
3. ✅ Decide: Multi-DB sí o no

### Corto Plazo (Iter 2)
1. ✅ Agregar Telegram, Instagram, Facebook
2. ✅ Caching con Redis
3. ✅ Rate limiting
4. ✅ Kubernetes deployment

### Mediano Plazo (Iter 3)
1. ✅ Team collaboration (multi-user per business)
2. ✅ Custom workflows
3. ✅ Payment processing

---

## 🎯 Validación de Esta Sesión

**¿Responde a la solicitud original?**

```
✅ "Analiza los casos de uso"     → ROADMAP.md + matriz UC
✅ "Scope Iter 1"                 → 5 servicios, 30+ endpoints
✅ "Incremental + modular"        → ADRs documentan esto
✅ "Responsabilidad única"        → Service map clara
✅ "Docker + Kubernetes readiness" → Planning para ambos
✅ "Actualiza memory banks"       → MANIFEST, STATUS, CHANGELOG
✅ "No olvides lo existente"      → Preservado, solo extendido
✅ "Documentación clara"          → 3 documentos + bitácora
```

✅ **Session accomplishes goal**

---

**Sesión:** #4  
**Fecha:** 2026-02-12  
**Propósito:** Análisis arquitectónico completo  
**Lectura:** 30 minutos  
**Aplicación:** Guía para implementación Iter 1
