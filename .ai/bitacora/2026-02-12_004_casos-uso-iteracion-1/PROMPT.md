# PROMPT ORIGINAL - Sesión #4

**Fecha:** 2026-02-12  
**Sesión:** #4 - Análisis de Casos de Uso + Iteración 1  
**Usuario:** Anónimo (Usuario IA-Dev)

---

## 📝 Solicitud Original

```
"ten en cuenta que esto lo vamos a usar con docker y kubernetes, 
digo para cuando me indiques como probar. agregue un md casos de uso, 
para que veas todo el proyecto que se quiera hacer. y se dice lo que se 
quier lograr en la iteración 1, actualiza los memory banks si son necesario, 
e indicame todo lo que se agregó cambio, etc. lo que no quiero es que por 
iteración olvides cosas que ya están, quiero que sea incremental, modular, 
responsabilidad única"

Y luego:

"avanza usaremos whatsapp la que sea gratuita., procede con el análisis 
y luego pasamos al modo agente"

Y finalmente:

"perfecto! ahora ejecuta todo esto. y no olvides incluir la ui en react 
para probarlo"
```

**Traducción:**
1. Análisis del documento de Casos de Uso (UC-01 a UC-10)
2. Scope claro para Iteración 1 (Identity + WhatsApp + Contactos + Campañas)
3. WhatsApp gratuita (Twilio Sandbox o similar)
4. Actualizar memory banks con lo incremental/modular/responsabilidad única
5. Crear roadmap con iteraciones 1-4
6. Crear diseño de arquitectura con servicios desacoplados
7. Incluir UI React para testing
8. Docker + Kubernetes setup (instructions to test)
9. Usar modo agente para automatizar partes

---

## 📋 Contexto Histórico

**Sesiones anteriores:**
- Sesión #1: SQLAlchemy models (multitenancy, user, authprovider, passwordreset)
- Sesión #2: Email Provider pluggable + POST /forgot-password
- Sesión #3: Memory Bank + bitácora + documentación

**Nuevo documento proporcionado:**
- `casos-de-uso.md` con 10 casos de uso completos
- Definición clara de Iteración 1: Identity + WhatsApp + Contactos + Campañas
- Restricción: Solo WhatsApp en Iter 1 (otros canales "Próximamente")

---

## 🎯 Alcance Acordado

### ✅ DEBE HACERSE

1. **Mapear Casos de Uso a Servicios:**
   - UC-01, 01.1, 01.2, 01.3 → Identity Service ✅ YA EXISTE
   - UC-02, 02.1, 03 → Business Profile Service (NUEVO)
   - UC-04, 04.1 → Contact Service (NUEVO)
   - UC-05.1 (WhatsApp) → WhatsApp Service (NUEVO)
   - UC-07 (implícito) → Campaign Service (NUEVO)
   - UC-08, 09 → Analytics Service (ITER 2+)
   - UC-10 → Super Admin Service (ITER 3+)

2. **Crear Documentación Estructural:**
   - ROADMAP.md (4 iteraciones)
   - ARCHITECTURE_DECISIONS.md (ADRs)
   - Mapeo UC → Servicios
   - Mapeo Servicios → Endpoints REST

3. **Actualizar Memory Banks:**
   - CONVENTIONS.md - Patrón modular + responsabilidad única
   - STATUS.md - O actualizar roadmap
   - MANIFEST.md - Referencias a nuevos documentos

4. **Preparar para UI React:**
   - Estructura base de componentes
   - Endpoints mock si aplica
   - Docker compose completo

5. **Testing Instructions:**
   - Docker compose local
   - Kubernetes deployment (referencia)

### ❌ NO SE HACE (Espera Agente)

- Implementación de servicios nuevos (Contact, WhatsApp, Campaign)
- UI React completa (solo estructura base)
- Tests automatizados
- CI/CD pipeline

---

## 📊 Deliverables Esperados

### Bitácora #4 (4 archivos)
- PROMPT.md ← Este archivo
- DELIVERABLES.md
- CHANGES.md
- NOTES.md

### Documentación Arquitectónica
- ROADMAP.md (visual, iteraciones)
- ARCHITECTURE_DECISIONS.md (ADRs)
- UC_MAPPING.md (casos de uso → servicios → endpoints)

### Configuración
- docker-compose.yml (completo con todos los servicios)
- .env.docker (configuración para testing)

### UI React Base
- Estructura de carpetas
- Componentes principales (layout, auth, etc.)
- Instrucciones de setup

---

## 🔑 Principios Aplicados

1. **Incremental:** Cada iteración agrega sin borrar
2. **Modular:** Cada servicio es independiente
3. **Responsabilidad Única:** Cada servicio tiene UN propósito
4. **Docker-first:** Todo testeable en contenedores
5. **Auditable:** Documentación completa en bitácora

---

**Fecha:** 2026-02-12  
**Sesión:** #4  
**Estatus:** ✅ En ejecución  
**Próximo paso:** Análisis completo → Agente para UI React + Docker
