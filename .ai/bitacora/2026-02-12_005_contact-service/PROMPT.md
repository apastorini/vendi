# PROMPT.md - Contact Service Implementation

**Fecha:** 2026-02-12  
**Sesión:** #5  
**Componente:** Contact Service

## Solicitud Origen

Implementar el **Contact Service** como primer componente de la Iteración 1, con los siguientes requisitos:

### Endpoints Requeridos (8 total)
- POST /contacts - Create contact
- GET /contacts - List contacts with pagination
- GET /contacts/{id} - Get contact details
- PUT /contacts/{id} - Update contact
- DELETE /contacts/{id} - Delete contact (soft)
- POST /contacts/import - Bulk CSV import
- GET /contacts/tags - List all tags
- POST /contacts/deduplicate - Remove duplicate phones

### Modelos de Base de Datos
- **Contact**: id, user_id, phone (unique per user), email, first_name, last_name, tags, notes, created_at, updated_at, is_deleted
- **ContactTag**: id, user_id, tag_name, created_at

### Requisitos Técnicos
- FastAPI + SQLAlchemy 2.0
- PostgreSQL con RLS (Row-Level Security)
- Phone validation en E.164 format
- Paginación (50 items por defecto)
- Búsqueda por phone/name/email
- Filtro por tags
- Imports masivos con validación
- Soft deletes para GDPR

### Reglas de Negocio
- Phone es unique per user (no puede repetirse)
- Deduplicación automática de números
- RLS: cada usuario solo ve sus contactos
- Sin modificar Identity Service

### Validación Previa
Consultar arquitectura de:
- `.ai/ARCHITECTURE_DECISIONS.md` (ADR-001 multitenancy, ADR-004 RLS)
- `.ai/ROADMAP.md` (Contact Service specs)
- `.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/` (use cases)

## Contexto

Este servicio es el **primero de 4 microservicios** a implementar en Iteración 1:
1. **Contact Service** ← ACTUAL
2. Business Service (depende de Contact)
3. WhatsApp Service (integra with Twilio)
4. Campaign Service (orquesta Messages)

## Alcance Confirmado

✅ Crear estructura completa en `c:\ia-dev\services\contact\`  
✅ 8 endpoints funcionales  
✅ Modelos SQLAlchemy con RLS  
✅ Schemas Pydantic con validación  
✅ Repositorio con lógica de negocios  
✅ Dockerfile y requirements.txt  
✅ Bitácora con 4 archivos (PROMPT, DELIVERABLES, CHANGES, NOTES)  

❌ No tocar Identity Service  
❌ No crear UI (se hace después con React)  
❌ No integrar con WhatsApp (se hace en próximo servicio)
