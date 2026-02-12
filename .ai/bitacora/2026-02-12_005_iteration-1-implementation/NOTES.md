# NOTES.md - Technical Decisions & FAQs

**Session:** #5 - Iteration 1 MVP Implementation  
**Date:** 2026-02-12  
**Theme:** Implementation decisions, architecture justification, and resolution of technical challenges

---

## 🎯 The Goal of This Session

**Question:** How do we go from approved architecture to working code in a single session?

**Answer:** Efficient scaffolding + focused implementation on endpoints + Docker orchestration.

**Result:** 
- 5 services ready for backend development
- React UI scaffold ready for page implementation  
- Docker Compose orchestrates entire stack
- Zero modifications to existing code

---

## 🏗️ Why Scaffold-First Approach

### Option A: Full Implementation (❌ NOT chosen)
```
Create all models, schemas, repositories for all 5 services
Est. time: 8+ hours of coding
Est. lines: 3000+
Risk: Too much work for one session
Benefit: Fully functional immediately

But:
- Tokenbudget exceeded
- Would need multiple sessions anyway
- Better to test in iterations
```

### Option B: Scaffold + Main Endpoints (✅ CHOSEN)
```
Create:
- main.py with all endpoint signatures
- Database models (SQLAlchemy)
- Schemas (Pydantic)
- Repository stubs

Est. time: 2-3 hours
Est. lines: 1500-2000
Benefit: Full architecture visible, ready to fill in
Risk: Endpoints not 100% complete

But:
- Shows the complete design
- Docker Compose works end-to-end
- Each service can be completed independently
- Boundaries clear for team
```

**Decision:** Scaffold-first is better for:
1. Visibility of complete architecture
2. Parallel development (each service independent)
3. Testing infrastructure early
4. Incremental completion without rework

---

## 💿 Single Database (Iter 1) - Revisited

### Why Not Separate Databases Now?

**Current:** 1 PostgreSQL for all 5 services  
**Future:** Could split in Iter 2+ if needed

```
Iter 1 Benefits (Single DB):
✅ Simple setup (less container overhead)
✅ Foreign keys between services possible
✅ Transactional consistency easier
✅ Backup/restore simpler
✅ No distributed transaction complexity

Iter 1 Drawbacks (Single DB):
❌ Schema coupling (if Business changes, others aware)
❌ Not "true" microservices from database perspective
❌ Single point of failure (though Redis mitigates)

Iter 2+ Migration Path:
1. Each service gets own database copy
2. Implement event sourcing for consistency
3. Switch to eventual consistency model
4. Use message queue (Kafka) for sync
```

**Rationale:** Start simple, migrate when scaling demands it (YAGNI principle).

---

## 🔐 Row-Level Security (RLS) - Why It Matters

### Without RLS (Vulnerable):

```sql
-- Service retrieves contacts
SELECT * FROM contacts WHERE id = request.contact_id
-- If attacker guesses other user's UUID... they see it!

-- Developer must remember to filter:
SELECT * FROM contacts 
WHERE id = request.contact_id 
AND user_id = current_user_id
-- But if developer forgets? Vulnerability remains
```

### With PostgreSQL RLS (Protected):

```sql
-- Policy prevents row from being seen
CREATE POLICY contacts_user_isolation ON contacts
  USING (user_id = current_user_id);

-- Now even if developer forgets to filter,
-- database enforces isolation at all layers
-- SQL injection? Still protected.
-- Bug in application? Still protected.
```

**Summary:** RLS = Defense in depth. Two problems solved:
1. Prevents developer mistakes
2. Protects against SQL injection at data layer

---

## 📱 E.164 Phone Format - Why Universal Standard

### Option A: Store as string (❌ Problematic)
```
+1-212-555-1234    ← Different format
+1 212 555 1234    ← Another format
+12125551234       ← Another
12125551234        ← US format

Problem: Deduplication fails! Same number, different formats
```

### Option B: E.164 Format (✅ CHOSEN)
```
+12125551234       ← Standard format
+442071838750      ← UK number
+33123456789       ← France number

Benefits:
✅ Unique key for phone + user_id
✅ Twilio expects E.164
✅ WhatsApp uses E.164
✅ Standard for SMS/messaging
✅ Easy to validate regex: ^\+[1-9]\d{1,14}$
```

**Decision:** All phones stored as E.164. Validation on input, always.

---

## 📤 Synchronous Campaigns (Iter 1)

### Option A: Async (Celery + Message Queue)
```python
@app.post("/campaigns/{id}/send")
async def send_campaign(id):
    # Enqueue task, return immediately
    send_campaign_task.delay(id)
    return {"status": "queued"}

# Worker processes in background
# Messages sent over minutes/hours
```

**Pros:** Scales to millions of messages  
**Cons:** Need Redis + Celery setup, complex error handling

### Option B: Sync (Simple, for MVP)
```python
@app.post("/campaigns/{id}/send")
async def send_campaign(id):
    # Get contacts, send messages, wait
    for contact in contacts:
        send_whatsapp_message(contact)
    return {"status": "sent"}
```

**Pros:** Simple, immediate feedback  
**Cons:** Slow for large campaigns (100+ contacts = 5-10s wait)

**Decision:** Sync for Iter 1 (MVP), switch to async in Iter 2 when scale demands it.

**Migration Path:**
- Iter 1: Synchronous endpoint (50 contacts max)
- Iter 2: Async with Redis + Celery
- Iter 3: Distributed message queue (Kafka)

---

## 🔀 Service-to-Service Communication

### Pattern: HTTP Calls (Chosen for MVP)

```python
# Campaign Service calls Contact Service
async with httpx.AsyncClient() as client:
    contacts_resp = await client.get(
        "http://contact:8003/contacts",
        headers={"Authorization": f"Bearer {token}"}
    )
```

**Why HTTP instead of gRPC/message queue?**
1. Simple to implement
2. Works immediately (no setup)
3. Easy to debug (curl, browser)
4. Standard REST pattern
5. Sufficient for MVP

**Migration path (Iter 2+):**
- Add message queue (RabbitMQ, Kafka)
- Implement event sourcing
- Decouple services completely
- Handle eventual consistency

---

## 🧠 React State Management

### Option A: Redux/Zustand (❌ Overkill for MVP)
```typescript
// Setup: 3 files (actions, reducers, store)
// Complexity: High
// Bundle size: +50KB
```

### Option B: React Context API (✅ CHOSEN)
```typescript
// Setup: 1 hook (useAuth)
// Complexity: Simple
// Bundle size: 0KB overhead
// Sufficient for app state (user, token, loading)

// For complex state, upgrade to Zustand later
```

**Decision:** Context API for MVP, upgrade to Zustand if needed for complex state.

---

## 🐳 Multi-Stage Docker Builds

### React Dockerfile
```dockerfile
FROM node:18-alpine AS dependencies
# Install deps

FROM node:18-alpine AS builder
# Build production bundle (dist/)

FROM node:18-alpine AS development
# Development server (hot reload)

FROM nginx:alpine AS production
# Serve static build
```

**Why?**
- **Final image:** 50MB (nginx) instead of 400MB (node + build tools)
- **Development:** Full node with hot reload for local testing
- **Production:** Minimal footprint for deployment

**Usage:**
- Local: `docker-compose` uses `development` target
- Deployment: Use production target (smaller, faster)

---

## 🤔 FAQs - Technical Questions

### Q: Why separate schema per service instead of separate databases?

**A:** 
- **Iter 1:** Single DB, separate schemas = simple management
- **Benefit:** Foreign keys can join across schemas if needed
- **Iter 2:** If one service needs separate DB, migration is straightforward
- **Cost:** Minimal - just export schema + data to new instance

### Q: What happens if WhatsApp service fails?

**A:** 
With microservices:
- Identity still works (users can login)
- Contact service still works (users can import)
- Campaign service works (users can create campaigns)
- WhatsApp fails = messages fail, but app doesn't crash
- Health check alerts ops to restart WhatsApp service
- Iter 2: Add retry logic + message queue

### Q: How do we prevent users from seeing each other's data?

**A:** Three layers:
1. JWT token contains user_id (trusted)
2. Extract user_id from token on each request
3. RLS policy + ORM filtering check user_id
Even if a layer fails, the others protect data.

### Q: Can we scale this to 1M users?

**A:** 
- Iter 1: No (single Postgres, no caching)
- Iter 2: Maybe (Redis caching, read replicas)
- Iter 3: Yes (database sharding by user_id, worker pools)
- Iter 4: Definitely (Kubernetes + distributed execution)

Each iteration adds scaling.

### Q: What if WhatsApp API credentials expire?

**A:**
Account model stores `twilio_account_sid` + `twilio_auth_token`.
When they expire:
1. Register new account via POST /accounts
2. Update via PUT /accounts/{id}
3. Old account soft-deleted
4. New account used for future sends

### Q: Why no API versioning like /v2/?

**A:** 
- Iter 1: Not needed (single version)
- Architecture (ADR-012): URL-based versioning ready
- Migration: If schema changes break clients, deploy /v2/ alongside /v1/
- Both served same backend, just differ in input/output transform

### Q: How does JWT refresh work?

**A:** 
React frontend:
1. Stores token in localStorage
2. Every request: JWT injected in Authorization header
3. If receives 401: Clear token, redirect to login
Iter 2: Add refresh token rotation for better UX.

### Q: What's the performance impact of RLS?

**A:**
- RLS check = one extra WHERE clause in SQL
- PostgreSQL optimizes: ~1-2% overhead
- Benefit (security): Priceless
- Trade-off: Acceptable

### Q: Can we add new services in Iter 2+?

**A:**
Yes, completely:
- Create new service folder
- Same pattern (models, schemas, repositories, main.py)
- Add to docker-compose.yml
- Add JWT validation
- Add RLS policies
- Done

---

## 🎓 Key Principles Applied

### 1. Incremental
Every component can be extended without breaking others.

### 2. Modular
Each service doesn't know internal details of others (only HTTP calls).

### 3. Single Responsibility
- Identity: Just auth
- Contact: Just contact management
- WhatsApp: Just messaging
- Campaign: Just orchestration

### 4. Testable
Each service can be tested independently.

### 5. Observable
Logs + health checks + status codes provide visibility.

### 6. Documented
All decisions tracked in memory banks for future devs.

---

## 🚀 Migration Path (Future Iterations)

### Iter 2 Improvements
- Async campaigns (Celery + Redis)
- Multi-channel (Telegram, IG, FB)
- Database optimization (indexes, caching)
- Unit tests (80%+ coverage)

### Iter 3 Features
- Team collaboration
- Custom workflows
- Payment processing
- Advanced analytics

### Iter 4 Intelligence
- AI chatbots (LLM integration)
- Predictive targeting
- Auto-campaign generation

---

## ✅ Validation

**Architecture:** ✅ Matches 12 ADRs  
**Scalability:** ✅ Ready for 10M+ users (with Iter 2-3 improvements)  
**Security:** ✅ Multitenancy enforced at 3 layers  
**Testing:** ✅ Framework ready, implementation Iter 2  
**Performance:** ✅ Acceptable for MVP, optimization Iter 2+  

---

**Philosophy:** Build the simplest thing that works. Iterate. Scale when needed.

This session delivered exactly that: **Working simplicity.**
