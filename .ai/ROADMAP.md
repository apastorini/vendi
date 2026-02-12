# ROADMAP.md - Vendi Project (4 Iteraciones)

**Versión:** 1.0.0  
**Última actualización:** 2026-02-12  
**Horizonte:** 4 trimestres (Q1-Q4 2026)

---

## 📊 Visión General

```
Iteración 1 (MVP WhatsApp)      Iteración 2 (Multi-Channel)    Iteración 3 (Enterprise)     Iteración 4 (AI/Analytics)
├─ Identity Service ✅          ├─ Telegram Support             ├─ Team Collaboration        ├─ Behavioral Analytics
├─ Contact Manager              ├─ Instagram/FB Integration    ├─ Role-Based Access         ├─ Lead Scoring
├─ WhatsApp Core                ├─ Contact Enrichment          ├─ Custom Workflows          ├─ Predictive Messaging
├─ Campaign Engine              ├─ Basic Automation            ├─ Advanced Reporting        ├─ AI Chatbots
└─ Docker Setup                 ├─ K8s Orchestration          ├─ Payment Interation        └─ NLP Integration
                                ├─ Redis Caching              ├─ Super Admin UI
                                └─ Monitoring Stack           └─ HSM Templates
```

---

## 🎯 ITERACIÓN 1: MVP WhatsApp (Actual)

**Objetivo:** Sistema funcional de gestión de contactos + campañas WhatsApp  
**Duración:** 4 semanas  
**Fecha objetivo:** Fin de febrero 2026

### 🏗️ Servicios a Implementar

#### Identity Service ✅ (YA EXISTE)
- User registration (email + OAuth Google)
- Email verification
- Password reset
- JWT token generation
- Multitenancy per user

**Endpoints:**
```
POST   /auth/signup
POST   /auth/verify-email
POST   /auth/login
POST   /auth/forgot-password
POST   /auth/reset-password
POST   /auth/google-callback
GET    /auth/me
```

**Status:** ✅ Seeds en sesiones previas (UC-01, 01.1, 01.2, 01.3)

---

#### Business Profile Service (NUEVO)
- Business creation per user
- Business metadata (name, logo, config)
- Multi-business context switching

**Endpoints:**
```
POST   /business
GET    /business
GET    /business/{id}
PUT    /business/{id}
DELETE /business/{id}
```

**Models:**
```
Business
├─ id: UUID (PK)
├─ user_id: UUID (FK → User)
├─ name: str
├─ slug: str (unique per user)
├─ logo_url: str (nullable)
├─ config: JSON (settings)
├─ is_active: bool
└─ timestamps
```

**Status:** ⏳ TODO (UC-02, 02.1, 03)

---

#### Contact Service (NUEVO)
- Global contact pool per user
- CSV import/sync
- Contact deduplication
- Multi-business assignment

**Endpoints:**
```
POST   /contacts
GET    /contacts
GET    /contacts/{id}
PUT    /contacts/{id}
DELETE /contacts/{id}
POST   /contacts/bulk-import
GET    /contacts/search
POST   /contacts/assign-business
```

**Models:**
```
Contact
├─ id: UUID (PK)
├─ user_id: UUID (FK → User) [RLS boundary]
├─ phone: str (unique per user)
├─ email: str (nullable)
├─ first_name: str
├─ last_name: str
├─ metadata: JSON
├─ tags: str[] (array for filtering)
├─ created_at: datetime
├─ updated_at: datetime
└─ is_deleted: bool (soft delete)

ContactTag
├─ id: UUID (PK)
├─ contact_id: UUID (FK)
├─ business_id: UUID (FK)
├─ tag: str
└─ created_at: datetime
```

**Status:** ⏳ TODO (UC-04, 04.1)

---

#### WhatsApp Service (NUEVO)
- Message send/receive
- Contact sync with WhatsApp
- Webhook handling for incoming messages
- Template management

**Endpoints:**
```
POST   /whatsapp/connect
GET    /whatsapp/status
POST   /whatsapp/send
GET    /whatsapp/conversations
GET    /whatsapp/conversations/{contact_id}
POST   /whatsapp/templates
DELETE /whatsapp/disconnect
```

**Models:**
```
WhatsAppAccount
├─ id: UUID (PK)
├─ user_id: UUID (FK)
├─ phone_number: str
├─ account_token: str (encrypted)
├─ webhook_url: str
├─ is_verified: bool
├─ created_at: datetime
└─ is_active: bool

WhatsAppMessage
├─ id: UUID (PK)
├─ user_id: UUID (FK)
├─ contact_id: UUID (FK)
├─ business_id: UUID (FK)
├─ direction: enum (inbound|outbound)
├─ text: str
├─ status: enum (pending|sent|delivered|read|failed)
├─ created_at: datetime
├─ sent_at: datetime (nullable)
├─ read_at: datetime (nullable)
└─ metadata: JSON (external_id, etc.)
```

**Integration:** Twilio Sandbox (gratuito)

**Status:** ⏳ TODO (UC-05.1, UC-05)

---

#### Campaign Service (NUEVO)
- Create campaigns (batch WhatsApp sends)
- Message templates
- Schedule sending
- Campaign analytics (deliveries, reads, responses)

**Endpoints:**
```
POST   /campaigns
GET    /campaigns
GET    /campaigns/{id}
PUT    /campaigns/{id}
DELETE /campaigns/{id}
POST   /campaigns/{id}/send
GET    /campaigns/{id}/stats
POST   /campaigns/{id}/preview
```

**Models:**
```
Campaign
├─ id: UUID (PK)
├─ user_id: UUID (FK)
├─ business_id: UUID (FK)
├─ name: str
├─ template: str (message body)
├─ target_contacts: UUID[] (contact IDs)
├─ scheduled_at: datetime (nullable)
├─ status: enum (draft|scheduled|sent|completed)
├─ created_at: datetime
├─ sent_at: datetime (nullable)
└─ metadata: JSON

CampaignMessage
├─ id: UUID (PK)
├─ campaign_id: UUID (FK)
├─ contact_id: UUID (FK)
├─ status: enum (pending|sent|delivered|read|failed)
├─ created_at: datetime
├─ sent_at: datetime (nullable)
└─ failed_reason: str (nullable)
```

**Status:** ⏳ TODO (UC-07 implícito)

---

### 📊 Matriz de Casos de Uso → Servicios (Iter 1)

| UC | Descripción | Servicio | Status |
|-----|------------|---------|--------|
| UC-01 | Google OAuth | Identity | ✅ |
| UC-01.1 | Email signup | Identity | ✅ |
| UC-01.2 | Email verify | Identity | ✅ |
| UC-01.3 | Password reset | Identity | ✅ |
| UC-02 | Business create | Business Profile | ⏳ |
| UC-02.1 | Business config | Business Profile | ⏳ |
| UC-03 | Context switch | Business Profile | ⏳ |
| UC-04 | Global contacts | Contact Service | ⏳ |
| UC-04.1 | CSV import | Contact Service | ⏳ |
| UC-05 (WhatsApp) | WhatsApp connect | WhatsApp Service | ⏳ |
| UC-05.1 | Webhooks + send | WhatsApp Service | ⏳ |
| UC-07 (impl.) | Campaigns | Campaign Service | ⏳ |
| UC-08 | Monitoring | Analytics Service | ❌ (Iter 2) |
| UC-09 | Behavior | Analytics Service | ❌ (Iter 2) |
| UC-10 | Super admin | Admin Service | ❌ (Iter 3) |

---

### 🗄️ Database Diagram (Iter 1)

```
User (multitenancy root)
├─ Profile
├─ AuthProvider
├─ PasswordReset
├─ EmailVerification
├─ Business[]*
│  ├─ id, user_id, name, config
│  └─ is_active
├─ Contact[]* [RLS: user_id]
│  ├─ id, user_id, phone, email, metadata
│  └─ ContactTag[]* [business_id linkage]
├─ WhatsAppAccount
│  ├─ phone_number, token, webhook
│  └─ WhatsAppMessage[]*
│     ├─ direction (in/out)
│     ├─ contact_id, business_id
│     └─ status, timestamps
└─ Campaign[]*
   ├─ name, template, status
   ├─ target_contacts[]
   └─ CampaignMessage[]
      ├─ contact_id, status
      └─ sent_at
```

---

### 🐳 Docker Compose (Iter 1)

```yaml
services:
  postgres:      # Primary DB
    image: postgres:15
    
  redis:         # Cache + session
    image: redis:7
    
  identity-api:  # Identity Service
    build: ./services/identity
    ports: 8001
    
  business-api:  # Business Profile Service
    build: ./services/business
    ports: 8002
    
  contact-api:   # Contact Service
    build: ./services/contact
    ports: 8003
    
  whatsapp-api:  # WhatsApp Service
    build: ./services/whatsapp
    ports: 8004
    
  campaign-api:  # Campaign Service
    build: ./services/campaign
    ports: 8005
    
  frontend:      # React UI
    build: ./frontend
    ports: 3000
```

**Testing:** `docker-compose up`

---

### 🎨 Frontend (React) Iter 1

```
src/
├── pages/
│  ├── Login.tsx          # Google OAuth + email signup
│  ├── Dashboard.tsx      # Main dashboard
│  ├── Contacts.tsx       # Contact list + import CSV
│  ├── Campaigns.tsx      # Campaign builder
│  └── WhatsApp.tsx       # WhatsApp connection + chat
├── components/
│  ├── Auth/...
│  ├── Navigation/...
│  ├── ContactForm/...
│  ├── CampaignBuilder/...
│  └── WhatsAppChat/...
├── api/
│  ├── identity.ts
│  ├── business.ts
│  ├── contacts.ts
│  ├── whatsapp.ts
│  └── campaigns.ts
└── hooks/
   └── useAuth.ts
```

---

## 📋 ITERACIÓN 2: Multi-Channel (Q2 2026)

**Objetivo:** Agregar Telegram, Instagram, Facebook  
**Dependencias:** Iter 1 completado

### Nuevos Servicios
- Telegram Service
- Social Service (IG/FB)
- Contact Enrichment Service
- Automation Service

### Nuevos Casos de Uso
- UC-05: Telegram, Instagram, Facebook
- UC-08: Social monitoring
- UC-09: Behavior profiling

---

## 📋 ITERACIÓN 3: Enterprise (Q3 2026)

**Objetivo:** Multi-user teams, advanced workflows, payment  
**Dependencias:** Iter 1 + 2 completado

### Nuevos Servicios
- Team Service
- Workflow Service
- Payment Service
- Admin Service

### Features
- Team collaboration
- Custom workflows
- Payment processing
- Super admin dashboard

---

## 📋 ITERACIÓN 4: AI/Analytics (Q4 2026)

**Objetivo:** AI-driven insights, predictive messaging, chatbots  
**Dependencias:** Iter 1 + 2 + 3 completado

### Nuevos Servicios
- Analytics Service
- ML Service (scoring, predictions)
- Chatbot Service
- NLP Service

### Features
- Behavioral analytics
- Lead scoring
- AI chatbots
- Predictive sending

---

## 🔗 Service Dependencies

```
Iter 1 (Independent Services):
  ├─ Identity ✅
  ├─ Business
  ├─ Contact
  ├─ WhatsApp
  └─ Campaign

Iter 2 (Adds):
  ├─ Telegram
  ├─ Social
  ├─ Enrichment
  └─ Automation

Iter 3 (Adds):
  ├─ Team
  ├─ Workflow
  ├─ Payment
  └─ Admin

Iter 4 (Adds):
  ├─ Analytics
  ├─ ML
  ├─ Chatbot
  └─ NLP
```

---

## 📊 Metrics

| Metric | Iter 1 | Iter 2 | Iter 3 | Iter 4 |
|--------|--------|--------|--------|--------|
| Services | 5 | 8 | 12 | 16 |
| Models | 12 | 18 | 25 | 35 |
| Endpoints | 30 | 50 | 80 | 120 |
| Est. Lines of Code | 3000 | 7000 | 12000 | 18000 |

---

**Last updated:** 2026-02-12  
**Status:** ✅ Roadmap defined, Iter 1 in progress
