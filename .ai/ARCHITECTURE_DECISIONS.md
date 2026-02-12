# ARCHITECTURE_DECISIONS.md - ADRs (Architecture Decision Records)

**Formato:** ADR  
**Última actualización:** 2026-02-12  
**Status:** All decisions APPROVED for Iteration 1

---

## ADR-001: User-Centric Multitenancy

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** Vendi is multi-tenant platform. Key decision: who is the tenant?

**Decision:** **User is the Tenant (not Organization/Business)**

**Rationale:**
- Simplifies security model (RLS on user_id)
- Natural alignment with signup flow (user registers first)
- Businesses are sub-entities within user's namespace
- Contacts belong to user (shared across their businesses)
- Easier compliance (GDPR: delete user = delete all data)

**Consequences:**
- User can have multiple businesses (1:N)
- Business cannot span multiple users
- Multi-user teams → handled in Iter 3 (separate Team model)
- Contact sharing = business-level link, not user-level

**Alternatives Considered:**
- Organization is tenant: More complex, overkill for MVP
- Business is tenant: Breaks contact sharing across businesses

---

## ADR-002: Microservices Architecture per Domain

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How to organize code? Monolith vs microservices?

**Decision:** **Domain-Driven Microservices (loosely coupled services)**

**Services:**
1. Identity Service (auth, JWT, users)
2. Business Profile Service (business CRUD)
3. Contact Service (contacts, CSV import)
4. WhatsApp Service (messaging, webhooks)
5. Campaign Service (batch messaging, scheduling)

**Rationale:**
- Single Responsibility: Each service has ONE domain
- Independent deployment (Iter 2+ with CI/CD)
- Testable in isolation
- Scalable per service (WhatsApp may need more replicas)
- Clear API contracts (REST)

**Consequences:**
- More complex local setup (5 services in docker-compose)
- Distributed tracing needed (Iter 2)
- Eventual consistency (contact deduplication async)
- More DB connections (each service own DB)

**Alternatives:**
- Monolith: Simple but hard to scale/maintain later
- Event-driven architecture: Overkill for MVP

---

## ADR-003: Database per Service

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** Should services share database?

**Decision:** **Single PostgreSQL database for Iter 1, with logical separation**

**Implementation:**
- One postgres instance
- Different schemas per service (or prefix)
- Foreign keys ONLY to own tables + cross-service IDs

**Example:**
```sql
identity.user
identity.authprovider
identity.passwordreset

business.business
business.config

contact.contact
contact.contacttag

whatsapp.whatsapaccount
whatsapp.whatsappmessage

campaign.campaign
campaign.campaignmessage
```

**Rationale:**
- Simpler setup for MVP (one docker service)
- Easier transactions (same DB)
- Cost efficient
- Can migrate to separate DBs in Iter 2+ if needed

**Consequences:**
- Services still coupled via DB schema
- Iter 2: Split when scaling needed
- Cross-service queries require care (RLS)

**Alternatives:**
- Separate DB per service now: Overkill, harder to maintain referential integrity
- Shared schema: Breaks single responsibility

---

## ADR-004: Row-Level Security (RLS) for Multitenancy

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How to enforce Multitenancy?

**Decision:** **PostgreSQL RLS + Application-level filtering**

**Implementation:**
- PostgreSQL RLS policies on production
- Application layer validates user_id on every query
- No raw SQL queries (use ORM)

**RLS Policy Example:**
```sql
ALTER TABLE contact ENABLE ROW LEVEL SECURITY;

CREATE POLICY user_isolation ON contact
  USING (user_id = current_user_id)
  WITH CHECK (user_id = current_user_id);
```

**Application Layer (Python/SQLAlchemy):**
```python
def get_contacts(user_id: UUID, db: Session):
    return db.query(Contact).filter(
        Contact.user_id == user_id  # Always filter by user_id
    ).all()
```

**Rationale:**
- Defense in depth (DB + app layer)
- Cannot query other user's data (even if bug in app code)
- Compliance ready (GDPR)
- PostgreSQL native (no library dependency)

**Consequences:**
- Requires `current_user_id` context in DB
- Queries slower due to RLS check (negligible for MVP)
- Admin queries need special handling (Iter 3)

---

## ADR-005: WhatsApp Integration Strategy

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** Which WhatsApp integration for free MVP?

**Decision:** **Twilio Sandbox (free) for Iter 1, upgrade to WhatsApp Business API (paid) in production**

**Timeline:**
- Iter 1 (now): Twilio Sandbox
  - Free tier ($15/month after trial)
  - Limited to 50 pre-approved numbers
  - Good for testing
  
- Production/Iter 2: WhatsApp Business API
  - Cost: ~$0.08 per message
  - Unlimited numbers
  - Higher throughput

**Rationale:**
- Twilio Sandbox = Zero cost for MVP testing
- Easy upgrade path (same SDK)
- Well-documented
- Webhooks + message templates ready

**Implementation:**
- WhatsApp Service wraps Twilio SDK
- Easy to swap Twilio → official API later
- No code changes in other services

**Consequences:**
- Sandbox limitations (50 numbers)
- Iter 2/production: Budget for messages
- Phone numbers must be pre-approved

---

## ADR-006: Async Email + Sync WhatsApp

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** Background jobs for sending?

**Decision:** **Async emails (BackgroundTasks), Sync WhatsApp (webhooks)**

**Email:**
```python
@app.post("/auth/signup")
async def signup(req, background_tasks):
    # Save user
    # Queue email in background (no wait)
    background_tasks.add_task(send_verification_email, user.email)
    return {"message": "Signup successful"}  # Instant response
```

**WhatsApp:**
```python
@app.post("/campaigns/send")
async def send_campaign(campaign_id, user_id):
    # Queue WhatsApp sends (immediate)
    for contact in campaign.contacts:
        await whatsapp_service.send(contact.phone, message)  # Async
    return {"status": "sending"}
```

**Webhooks (inbound):**
```python
@app.post("/whatsapp/webhooks")
async def webhook(event):
    # Store message
    # Mark as delivered/read
    return {"ok": True}
```

**Rationale:**
- Email non-critical (can fail silently)
- WhatsApp critical (must track delivery)
- BackgroundTasks simpler than Celery for MVP
- Webhooks handled in-process

**Consequences:**
- Email may not arrive (retry logic needed Iter 2)
- WhatsApp requires proper error handling
- Iter 2: Consider Celery for scaling

---

## ADR-007: Contact Deduplication Strategy

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How to handle duplicate contacts?

**Decision:** **Phone number as unique identifier (per user), with soft-merge**

**Implementation:**
```sql
UNIQUE INDEX contact_user_phone ON contact(user_id, phone);
```

Python logic:
```python
def upsert_contact(user_id, phone, data):
    existing = Contact.query.filter(
        Contact.user_id == user_id,
        Contact.phone == phone
    ).first()
    
    if existing:
        # Merge metadata
        existing.metadata.update(data)
        db.commit()
    else:
        # Create new
        new_contact = Contact(user_id=user_id, phone=phone, ...)
        db.add(new_contact)
        db.commit()
```

**Rationale:**
- Phone is natural key for messaging
- Prevents duplicate sends
- Allows re-assignment across businesses
- Simple logic for MVP

**Consequences:**
- Requires phone validation
- Email duplicates possible (not unique)
- Iter 2: Add email as secondary key

---

## ADR-008: Campaign Scheduling Strategy

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How to schedule campaign sends?

**Decision:** **Synchronous send in Iter 1, Async scheduler in Iter 2**

**Iter 1:**
```python
@app.post("/campaigns/{id}/send")
async def send_campaign(campaign_id, user_id):
    campaign = Campaign.query.get(campaign_id)
    for contact in campaign.contacts:
        msg = create_whatsapp_message(campaign.template, contact)
        await whatsapp_service.send(msg)
    campaign.status = "completed"
    db.commit()
    return {"sent": len(campaign.contacts)}
```

**Iter 2:** Add Celery + Redis
```python
@app.post("/campaigns/{id}/schedule")
async def schedule_campaign(campaign_id, scheduled_at):
    campaign = Campaign(scheduled_at=scheduled_at, status="scheduled")
    celery_task.apply_async(
        send_campaign.task,
        args=(campaign_id,),
        eta=scheduled_at
    )
```

**Rationale:**
- Iter 1: Keep simple (no background jobs)
- Iter 2: Add scheduler when needed
- Easy migration path

**Consequences:**
- Large campaigns block UI (Iter 2 fix)
- No delayed sends (Iter 2 feature)
- Simple for MVP users (small batches)

---

## ADR-009: JWT Token Expiration

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How long should access tokens live?

**Decision:** **Access token: 24h, Refresh token: 7d**

**Implementation:**
```python
def create_tokens(user_id):
    access_token = create_jwt(
        user_id=user_id,
        expires_in=timedelta(hours=24)
    )
    refresh_token = create_jwt(
        user_id=user_id,
        expires_in=timedelta(days=7),
        type="refresh"
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_in": 86400  # seconds
    }
```

**Rationale:**
- 24h access: Good balance security vs UX
- 7d refresh: Longer sessions without re-login
- Standard OAuth2 practice
- Iter 2: Add refresh token rotation

**Consequences:**
- User logged out if absent 24h
- Mobile app needs refresh token handling
- Logout requires token blacklist (Iter 2)

---

## ADR-010: CSV Import Format

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** What format for bulk contact import?

**Decision:** **Standard CSV with phone required, optional fields**

**Format:**
```csv
phone,first_name,last_name,email,tags
+5491123456789,Juan,Pérez,juan@example.com,vip,customer
+5491198765432,María,García,maria@example.com,prospect
```

**Required:** `phone`  
**Optional:** `first_name, last_name, email, tags`

**Implementation:**
```python
@app.post("/contacts/bulk-import")
async def import_csv(file: UploadFile, business_id: UUID, user_id: UUID):
    contacts = []
    for row in csv.DictReader(file):
        contact = Contact(
            user_id=user_id,
            business_id=business_id,
            phone=row["phone"],
            first_name=row.get("first_name"),
            ...
        )
        contacts.append(contact)
    db.bulk_save_objects(contacts)
    db.commit()
    return {"imported": len(contacts)}
```

**Validation:**
- Phone format: E.164 (international)
- Columns: Case-insensitive
- Duplicates: Skip (already exists)
- Errors: Log but continue

**Rationale:**
- CSV = Most common format
- Phone required (messaging)
- Optional fields = Flexibility
- E.164 = WhatsApp standard

**Consequences:**
- Requires phone validation
- Need error reporting (Iter 2)
- CSV size limits (Iter 2 chunking)

---

## ADR-011: Frontend Framework

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** React or Vue?

**Decision:** **React 18 + TypeScript + Vite**

**Stack:**
- React 18 (hooks, functional components)
- TypeScript (type safety)
- Vite (fast build)
- React Router (navigation)
- TailwindCSS (styling)
- Axios (HTTP client)

**Rationale:**
- React ecosystem largest
- TypeScript = fewer bugs
- Vite = 10x faster than CRA
- TailwindCSS = rapid prototyping

**Consequences:**
- Node.js requirement
- Learning curve for React
- Iter 2: Add state management (Redux/Zustand)

---

## ADR-012: API Versioning

**Status:** ✅ APPROVED  
**Date:** 2026-02-12  
**Context:** How to version APIs?

**Decision:** **URL-based versioning (v1, v2, etc.) in path**

**Pattern:**
```
/v1/auth/signup       # Current
/v1/contacts          # Current
/v2/contacts          # Future (breaking changes)
```

**Rationale:**
- Clear, explicit
- Client controls version
- Easy A/B testing
- Standard practice

---

## Summary Table

| ADR | Decision | Status | Impact |
|-----|----------|--------|--------|
| ADR-001 | User-centric multitenancy | ✅ | High (core model) |
| ADR-002 | Microservices per domain | ✅ | High (architecture) |
| ADR-003 | Single DB Iter 1 | ✅ | Medium (can split later) |
| ADR-004 | RLS for security | ✅ | High (compliance) |
| ADR-005 | Twilio Sandbox MVP | ✅ | Medium (can upgrade) |
| ADR-006 | Async email, sync WhatsApp | ✅ | Medium (UX) |
| ADR-007 | Phone as unique key | ✅ | Medium (data model) |
| ADR-008 | Sync campaigns Iter 1 | ✅ | Low (Iter 2 improves) |
| ADR-009 | 24h access tokens | ✅ | Low (can adjust) |
| ADR-010 | CSV format (E.164 phone) | ✅ | Low (standard) |
| ADR-011 | React 18 + TypeScript | ✅ | Medium (tech stack) |
| ADR-012 | URL versioning (/v1) | ✅ | Low (standard) |

---

**Last updated:** 2026-02-12  
**Review cycle:** Every iteration  
**Status:** All approved for Iteration 1
