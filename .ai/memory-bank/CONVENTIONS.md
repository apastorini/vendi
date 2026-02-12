# 📋 CONVENTIONS.md - Política Permanente para CADA Prompt

**Versión:** 1.0.0  
**Efectivo desde:** 2026-02-12  
**Aplica a:** TODOS los prompts futuros, sin excepciones

---

## 🎯 REGLA ÚNICA: PRE-VALIDACIÓN OBLIGATORIA

Antes de generar CUALQUIER código:

```
1. MOSTRAR AL USUARIO esta estructura:

┌─────────────────────────────────────────────────────────┐
│ ✅ VALIDACIÓN PRE-GENERACIÓN - RESPONDA ANTES DE CREAR  │
└─────────────────────────────────────────────────────────┘

¿Puedo CREAR estos archivos nuevos?
  □ services/identity/app/...
  □ [LISTAR EXACTAMENTE]

¿DEBO EDITAR estos archivos? (qué líneas/secciones)
  □ app/main.py
  □ requirements.txt
  □ [LISTAR EXACTAMENTE]

¿Hay archivos que DEBO EVITAR tocar?
  □ [ESPECIFICAR CARPETAS/ARCHIVOS PROTEGIDOS]

¿Está bien este scope?
  [ ] SÍ - Procede a generar
  [ ] NO - Ajustar scope
  [ ] MODIFICAR - Cambiar estos puntos: ___
```

2. ESPERAR CONFIRMACIÓN DEL USUARIO

3. Si usuario dice SÍ → Generar código

4. Si usuario dice NO → Ajustar y volver a preguntar

---

## 📝 DURANTE LA GENERACIÓN

### Rastrear cada archivo

```
Acción: Tipo de cambio realizado
├─ ✨ CREADO       - Archivo nuevo, sin conflictos
├─ ✏️  EDITADO      - Modificación, preservar código existente
├─ 🔄 REEMPLAZADO  - Destruye contenido previo
├─ 🧹 ELIMINADO    - Borra archivo
└─ 📋 REFERENCIADO - Solo mencionado, no modificado
```

### Mostrar progreso

```
Generando...

✨ CREAR: app/utils/email_provider.py (511 líneas)
✏️  EDITAR: app/main.py (+212 líneas)
✏️  EDITAR: requirements.txt (+2 paquetes)
📋 REFERENCIADO: app/models/user.py (sin cambios)

Completado: 3/3 archivos
```

---

## ✅ DESPUÉS DE GENERAR (FINAL DE SESIÓN)

### Paso 1: Crear carpeta en bitácora

```
.ai/bitacora/2026-02-DD_NNN_nombre-entrega/
```

Donde:
- `2026-02-DD` = fecha de hoy
- `NNN` = número secuencial (001, 002, 003...)
- `nombre-entrega` = descripción breve con guiones

Ejemplo: `2026-02-12_002_email-provider-password-reset`

### Paso 2: Crear 4 archivos en esa carpeta

| Archivo | Contenido | Líneas |
|---------|-----------|--------|
| **PROMPT.md** | Solicitud exacta del usuario con contexto | 10-50 |
| **DELIVERABLES.md** | Qué se entregó: archivos, líneas, funcionalidades | 20-100 |
| **CHANGES.md** | Matriz de cambios: qué archivo, qué acción, por qué | 15-50 |
| **NOTES.md** | Decisiones técnicas, FAQs, cómo extender | 50-300 |

### Paso 3: Actualizar CHANGELOG.md en servicios

**Ubicación:** `services/identity/CHANGELOG.md`

**Formato:**
```markdown
## [Versión-Fecha]
### Dentro de esta sesión

#### ✨ Nuevos
- Email provider con Resend SDK (app/utils/email_provider.py)
- POST /auth/forgot-password endpoint

#### ✏️ Modificados
- app/main.py: +212 líneas (endpoint + background task)
- requirements.txt: +resend, +aioredis

#### 🔄 Patrón
- Strategy pattern para pluggable providers
- Singleton para instance management
- BackgroundTasks para async email

#### 🔐 Seguridad
- User enumeration prevention (timing attack resistant)
- 256-bit tokens (secrets.token_urlsafe)
- No reutilizables (is_used flag)
- Expiración 24h automática

#### 📚 Documentación
- Bitácora creada: .ai/bitacora/2026-02-12_002_/
```

### Paso 4: Actualizar STATUS.md

Mencionar:
- Completado: X, Y, Z
- En progreso: A, B
- Bloqueado: C (si aplica)
- Próximos pasos: sugerencias

### Paso 5: Actualizar MANIFEST.md

Agregar nueva entrega a la sección "Entregas Completadas"

---

## 📋 TEMPLATE: PROMPT.md

```markdown
# PROMPT ORIGINAL

**Fecha:** YYYY-MM-DD  
**Sesión:** Número-Nombre  
**Usuario:** [si aplica]

## Solicitud
[Copiar/parafrasear exactamente lo que pidió el usuario]

## Contexto
[Archivos relevantes, estado anterior, etc.]

## Alcance Acordado
[Qué SÍ se hace vs qué NO, según validación pre-gen]
```

---

## 📋 TEMPLATE: DELIVERABLES.md

```markdown
# DELIVERABLES - Qué se Entregó

## Resumen Ejecutivo
- **Archivos nuevos:** N
- **Archivos editados:** M
- **Líneas de código:** X
- **Patrones aplicados:** Y

## Archivos Generados

| Archivo | Tipo | Líneas | Descripción |
|---------|------|--------|-------------|
| app/utils/X.py | ✨ CREADO | 500 | [Resumen] |
| app/main.py | ✏️  EDITADO | +200 | [Resumen] |

## Detalles por Archivo
[Para cada archivo importante, explicar qué contiene]
```

---

## 📋 TEMPLATE: CHANGES.md

```markdown
# Matriz de Cambios

## Por Archivo

| Archivo | Acción | Razón | Impacto |
|---------|--------|-------|--------|
| email_provider.py | ✨ CREADO | Abstracción email | Nuevo módulo |
| main.py | ✏️  EDITADO | Agregar endpoint | +212 líneas |
| requirements.txt | ✏️  EDITADO | Dependencias | +2 paquetes |

## Checklist Pre-Deploy
- [ ] pip install -r requirements.txt
- [ ] Variables .env actualizadas
- [ ] Tests pasan
- [ ] Docs leídas
```

---

## 📋 TEMPLATE: NOTES.md

```markdown
# Notas Técnicas & Decisiones

## Problema Original
[Qué problema fue resuelto]

## Solución Implementada
[Cómo se resolvió]

## Patrones Aplicados
- Strategy: ...
- Factory: ...
- [otros]

## Cómo Extender
[Pasos para agregar nueva funcionalidad]

## FAQs
**P:** Pregunta frecente?
**A:** Respuesta ...

## Referencias
[Links a docs, código, etc.]
```

---

## 🔄 FLUJO COMPLETO DE UNA SESIÓN

```
1. USUARIO da prompt
   ↓
2. COPILOT muestra VALIDACIÓN PRE-GENERACIÓN
   ├─ ¿Crear estos archivos?
   ├─ ¿Editar estos archivos?
   └─ ¿PROCEDE?
   ↓
3. USUARIO confirma SÍ/NO/AJUSTAR
   ↓
4. COPILOT genera código
   └─ Rastreando cambios (✨✏️🔄 etc)
   ↓
5. Código generado ✅
   ↓
6. COPILOT crea bitácora:
   ├─ .ai/bitacora/2026-MM-DD_NNN_nombre/PROMPT.md
   ├─ .ai/bitacora/2026-MM-DD_NNN_nombre/DELIVERABLES.md
   ├─ .ai/bitacora/2026-MM-DD_NNN_nombre/CHANGES.md
   └─ .ai/bitacora/2026-MM-DD_NNN_nombre/NOTES.md
   ↓
7. COPILOT actualiza documentación:
   ├─ services/identity/CHANGELOG.md
   ├─ .ai/memory-bank/STATUS.md
   └─ .ai/memory-bank/MANIFEST.md
   ↓
8. ✅ Sesión documentada completamente
```

---

## ⚠️ REGLAS ESTRICTAS

### ❌ PROHIBIDO

1. ❌ Generar sin pre-validación
2. ❌ Crear bitácora sin los 4 archivos (PROMPT, DELIVERABLES, CHANGES, NOTES)
3. ❌ Modificar código sin actualizar CHANGELOG
4. ❌ Olvidar CONVENTIONS.md en futuras implementaciones
5. ❌ Mezclar múltiples entregas en UNA carpeta de bitácora

### ✅ OBLIGATORIO

1. ✅ Mostrar matriz de cambios (qué archivo, qué acción)
2. ✅ Crear bitácora con 4 archivos SIEMPRE
3. ✅ Actualizar CHANGELOG con resumen de cambios
4. ✅ Mencionar patrón/arquitectura aplicada
5. ✅ Incluir FAQs en NOTES si aplica

---

## 📚 Referencias Internas

- [MANIFEST.md](MANIFEST.md) - Índice maestro
- [STATUS.md](STATUS.md) - Estado actual
- [../../services/identity/CHANGELOG.md](../../services/identity/CHANGELOG.md) - Resumen de cambios

---

## 🎯 Validación de Este Documento

- ✅ Claro y prescriptivo (SÍ/NO, no ambigüedad)
- ✅ Escalable para múltiples entregas
- ✅ Fácil de auditar (bitácoras son inmutables)
- ✅ Mantiene decisiones técnicas preservadas
- ✅ Onboarding facilitado

---

**Versión:** 1.0.0  
**Efectivo:** 2026-02-12 onwards  
**Aplica a:** TODOS los prompts, sin excepciones  
**Última revisión:** 2026-02-12
