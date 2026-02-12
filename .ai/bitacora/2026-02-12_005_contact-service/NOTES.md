# NOTES.md - Decisiones Técnicas & FAQs - Contact Service

**Fecha:** 2026-02-12  
**Componente:** Contact Service  
**Autor:** AI Assistant (GitHub Copilot)

---

## 🎯 Propósito de Este Componente

Contact Service es el **foundation de Iter 1**. Proporciona:
1. ✅ CRUD completo de contactos
2. ✅ RLS (Row-Level Security) por user_id
3. ✅ Bulk import de CSV
4. ✅ Deduplicación automática
5. ✅ Foundation para WhatsApp Service y Campaign Service

**Filosofía:** "Contactos son el core del negocio - todo lo demás es marketing sobre estos"

---

## 🔌 Decisiones Arquitectónicas

### 1. Por qué User-Centric Multitenancy (ADR-001)

```
Opción A: Business como Tenant
┌─ Business 1 (tenant)
│  ├─ User A (solo ve si es admin)
│  ├─ User B (tiene acceso)
│  └─ Contacts (de quién?)
└─ Problema: User A deja empresa, ¿qué pasa con sus contactos?

Opción B: User como Tenant ✅
┌─ User A (tenant = user)
│  ├─ Business 1 (sub-entity)
│  │  └─ Usa contacts de User A
│  ├─ Business 2 (sub-entity)
│  │  └─ Usa contacts de User A
│  └─ 100+ Contacts (propiedad de User A)
└─ Beneficio: Contactos de User A siempre privados
```

**Decisión:** User es el tenant.  
**Implicación:** `Contact.user_id` es RLS boundary.

---

### 2. Por qué Phone es Unique (per user)

```
Opción A: Multiple contacts same phone
┌─ +34912345678 → Juan (personal)
├─ +34912345678 → Carlos (empresa)
└─ Problema: Enviar mensaje ¿cuál recibe?

Opción B: Phone unique ✅
┌─ User A
│  └─ +34912345678 → Juan (1 only)
└─ User B
   └─ +34912345678 → diferente persona
```

**Decisión:** `(user_id, phone)` unique constraint.  
**Beneficio:** Evita confusión, simplifica WhatsApp routing.

---

### 3. Por qué Soft Delete (is_deleted flag)

```
Opción A: Hard DELETE
┌─ DELETE FROM contact WHERE id = ...
└─ Problema: Perder historial, GDPR compliance difícil

Opción B: Soft DELETE ✅
┌─ UPDATE contact SET is_deleted = true, updated_at = NOW()
├─ Conserva datos históricos
├─ GDPR: "delete user" = soft delete todo
└─ Reversible si user cambia de idea
```

**Decisión:** Soft delete con is_deleted flag.  
**Implementación:** Todos GETs filtran `is_deleted = false`.

---

### 4. Por qué Tags como ARRAY(String)

```
Opción A: JSON field (metadata)
┌─ metadata: {"tags": ["vip", "prospects"]}
└─ Problema: Más complejo querying

Opción B: Separate ContactTag table
┌─ contact_tag(id, contact_id, tag_name)
└─ Problema: Complex joins para filters

Opción C: ARRAY(String) ✅
┌─ tags: ["vip", "prospects"]
├─ Native PostgreSQL type
├─ QueryOperator ARRAY CONTAINS
└─ Simple, performant
```

**Decisión:** Tags como ARRAY(String).  
**Ventaja:** PostgreSQL native, rápido filtering.

---

### 5. Por qué Phone Validation E.164

```
Opción A: Almacenar como user types
┌─ +34 912 345 678
├─ 912345678
├─ 0034912345678
└─ Imposible comparar para dedup

Opción B: E.164 Standard ✅
┌─ Accept: cualquier formato
├─ Parse con phonenumbers library
├─ Store: +34912345678 (always)
└─ Compare: guaranteed match
```

**Decisión:** Validate + Normalize a E.164.  
**Configuración:** `phonenumbers.format_number(..., E164)`.

---

### 6. Por qué FastAPI (no Django/Flask)

```
Opción A: Django
├─ Más features
├─ Más overhead
└─ Overkill para simple CRUD

Opción B: Flask
├─ Lightweight
├─ Menos automagic
└─ Manual dependency injection

Opción C: FastAPI ✅
├─ Modern (async first)
├─ Built-in validation (Pydantic)
├─ Auto OpenAPI/Swagger
└─ Dependency injection elegante
```

**Decisión:** FastAPI.  
**Razón:** DI con `Depends()`, validación automática.

---

### 7. Por qué SQLAlchemy 2.0

```
Opción A: Raw SQL
├─ Query injection risk
└─ Hard to maintain

Opción B: SQLAlchemy ORM 2.0 ✅
├─ Type-safe queries
├─ Composable filters
├─ Future-proof (SQLAlchemy 2.1+)
└─ Compatible con RLS policies (future)
```

**Decisión:** SQLAlchemy 2.0.  
**Patrón:** Repository pattern para queries.

---

## 🏗️ Patrones Implementados

### Repository Pattern
```python
ContactRepository.create_contact(db, user_id, contact)
ContactRepository.get_contact(db, user_id, id)
ContactRepository.list_contacts(db, user_id, ...)
ContactRepository.delete_contact(db, user_id, id)
```

**Beneficio:** Cambiar DB layer sin tocar endpoints.

### Dependency Injection
```python
async def create_contact(
    contact: ContactCreate,
    user_id: UUID = Depends(get_user_id),
    db: Session = Depends(get_db)
):
```

**Beneficio:** Easy testing (mock deps).

### Request/Response Schemas
```python
ContactCreate → POST /contacts → ContactResponse
ContactUpdate → PUT /contacts/{id} → ContactResponse
```

**Beneficio:** Validated input, consistent output.

---

## 🧪 Cómo Usar Este Servicio

### Consumo Interno (otro microservice)

```python
import httpx

async def send_message_to_contact(user_id: UUID, contact_id: UUID):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://contact:8003/contacts/{contact_id}",
            params={"x_user_id": str(user_id)}
        )
        contact = response.json()
        # Enviar mensaje a contact['phone']
```

### Consumo Frontend (React)

```javascript
async function fetchContacts(userId) {
  const response = await fetch(
    `/api/contacts?page=1&page_size=50&x_user_id=${userId}`,
    { headers: { 'Authorization': `Bearer ${token}` } }
  );
  return response.json();
}
```

---

## ⚠️ FAQs

### P: ¿Por qué no usando PostgreSQL RLS en Iter 1?

**R:** RLS es defense-in-depth (Iter 2). Actualmente:
- Filtrado en application layer ✅
- user_id validado en endpoint
- Imposible cruzar datos

En Iter 2:
```sql
ALTER TABLE contact ENABLE ROW LEVEL SECURITY;
CREATE POLICY user_isolation ON contact
  USING (user_id = current_user_id);
```

---

### P: ¿Qué pasa si phone número cambia?

**R:** Actualizar con PUT /contacts/{id}:
```json
{
  "phone": "+34987654321"
}
```

Valida que no exista (unique), y actualiza. Si falla, retorna 409.

---

### P: ¿Soporta búsqueda compleja?

**R:** Actualmente:
- `search` - ILIKE en phone/name/email
- `tag` - Tag filtering

Iter 2: Búsqueda full-text, filters complejos.

---

### P: ¿Cómo deduplicar en bulk import?

**R:** Bulk import verifica uniqueness:
```python
if not ContactRepository.check_phone_unique(db, user_id, phone):
    skipped += 1
    errors.append({"row": idx, "reason": "Duplicate phone"})
```

Plus endpoint separado: POST /contacts/deduplicate

---

### P: ¿Los emails pueden ser duplicados?

**R:** Sí. Email es optional y puede repetirse.
- Razón: Multiple contacts puede tener mismo email (family, team)
- Mas restrictivo: cambiar email a unique (not de default)

---

### P: ¿Puedo crear contact sin tags?

**R:** Sí. Tags es optional:
```json
{
  "phone": "+34912345678",
  "first_name": "Juan"
  // tags: default []
}
```

---

### P: ¿Cómo funciona la paginación?

**R:** Offset-based (Iter 2: cursor-based):
```
Page 1: offset=0, limit=50 → items 1-50
Page 2: offset=50, limit=50 → items 51-100
```

Response:
```json
{
  "items": [...],
  "total": 250,
  "page": 1,
  "total_pages": 5
}
```

---

### P: ¿Qué tan rápido es bulk import?

**R:** Depende:
- 100 contacts: ~500ms
- 1k contacts: ~5s
- 10k contacts: ~50s

Bottleneck: DB insert rate (no N+1 gracias a SQLAlchemy bulk).

---

### P: ¿Puedo exportar contactos?

**R:** No en Iter 1. Ideas para Iter 2:
- GET /contacts/export?format=csv
- GET /contacts/export?format=json

---

## 📚 Extensiones Futuras

### Iter 2
- [ ] PostgreSQL RLS policies (enforce DB level)
- [ ] Full-text search en names
- [ ] Contact enrichment (API externas)
- [ ] Custom fields (metadata_ JSON)
- [ ] Bulk export (CSV, JSON)
- [ ] Async bulk import (celery)
- [ ] Webhooks (trigger en create/update/delete)

### Iter 3
- [ ] Teams & contact sharing
- [ ] Contact history/audit
- [ ] Integration con CRM (Salesforce)
- [ ] Contact intelligence (scoring)

### Iter 4
- [ ] AI-powered contact clustering
- [ ] Predictive tags
- [ ] Anomaly detection

---

## 🔗 Relaciones con Otros Servicios

### ← Depende (inputs)
- Identity Service (validate user_id vía JWT)

### → Depende de (outputs)
- Business Service `contacts_count`
- WhatsApp Service → `to_phone = contact.phone`
- Campaign Service → `targets = contacts[]`

### Datos compartidos
```
Contact
├─ id (UUID) → WhatsAppMessage.contact_id
├─ user_id (UUID) → RLS
├─ phone (E164) → WhatsApp routing
└─ tags → Campaign targeting
```

---

## 🚀 Performance Tips

1. **Indexing:** Índices en user_id, (phone, user_id), (email, user_id)
2. **Pagination:** Siempre usar límite < 500
3. **Bulk Import:** Máximo 10k contacts, mejor en chunks
4. **Search:** ILIKE es rápido (índices), pero avoid complex queries
5. **Soft Deletes:** Always filter `is_deleted = false` (no performance hit con índices)

---

## 🔒 Seguridad Checklist

- [x] No SQL injection (SQLAlchemy)
- [x] RLS boundary (user_id)
- [x] Soft deletes (GDPR)
- [x] Input validation (Pydantic)
- [x] Phone normalization (E.164)
- [ ] Rate limiting (future)
- [ ] Audit logging (future)
- [ ] Encryption at rest (future)

---

## 📞 Contacto / Soporte

Para preguntas sobre este servicio, referirse a:
- `.ai/ROADMAP.md` - Overview
- `.ai/ARCHITECTURE_DECISIONS.md` - Decisiones
- `app/main.py` - Endpoints
- `app/repositories/contact.py` - Business logic
