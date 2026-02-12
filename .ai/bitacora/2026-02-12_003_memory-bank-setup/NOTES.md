# NOTES.md - Decisiones Técnicas & FAQs Sesión #3

**Fecha:** 2026-02-12  
**Sesión:** Memory Bank Setup  
**Tema:** Justificación del sistema de documentación

---

## 🎯 El Problema Original

En sesión #2, el usuario preguntó:

> "¿Dónde documentaste?
> 
> Prometi haber creado 15 archivos .md de documentación que NO se generaron."

**Analisis:**
- Copilot prometió deliverables que no entregó
- No había auditoría de qué se entregó exactamente
- No había decisiones técnicas documentadas
- Imposible saber "por qué" se diseñó algo así
- Risk: La próxima sesión repite el problema

---

## 💡 La Solución: Memory Bank + Bitácora

### Principios

1. **Auditable:** Cada decisión registrada con fecha y razón
2. **Escalable:** Funciona para 1 o 1000 prompts
3. **Inmutable:** Bitácoras no se editan (histórico)
4. **Centralizado:** Un lugar para todas las decisiones
5. **Fácil de navegar:** Índices y referencias cruzadas

### Diseño Arquitectónico

```
.ai/
├── memory-bank/          ← Políticas + estado global
│   ├── MANIFEST.md       ← Índice (read, updated often)
│   ├── CONVENTIONS.md    ← Política (read-only, almost)
│   └── STATUS.md         ← Estado (write, cada sesión)
│
└── bitacora/             ← Histórico immutable
    ├── 2026-02-12_001/   ← Sesión 1 (read-only forever)
    ├── 2026-02-12_002/   ← Sesión 2 (read-only forever)
    └── 2026-02-12_003/   ← Sesión 3 (read-only forever)
```

**Por qué esta estructura:**

| Parte | Por qué |
|------|--------|
| memory-bank/ | Políticas centralizadas, compartidas por todas las sesiones |
| MANIFEST.md | Índice ← entrada principal, fácil navegación |
| CONVENTIONS.md | Política permanente, aplicada sin cambios a TODOS los prompts |
| STATUS.md | Estado actual (mutable), refleja proyecto hoy |
| bitacora/ | Histórico immutable, audit trail completo |
| 2026-02-12_NNN/ | Timestamp + número para orden cronológico |
| PROMPT.md | Solicitud original, sin interpretación |
| DELIVERABLES.md | Qué se entregó (checkable, auditable) |
| CHANGES.md | Por qué cambió (justificación) |
| NOTES.md | Decisiones técnicas profundas (este archivo) |

---

## 🔄 Cómo Funciona: Flujo de una Sesión

### Pre-Generación
```
Usuario: [prompt]
   ↓
Copilot:
  "Voy a CREAR estos archivos:
   - services/identity/app/utils/X.py
   ¿PUEDO EDITAR estos?
   - app/main.py
   ¿Hay algo que NO debo tocar?
   
   ¿PROCEDES?"
  
Usuario: SÍ / NO / AJUSTAR
```

### Generación
```
Copilot rastrea:
  ✨ CREAR: app/utils/X.py (511 líneas)
  ✏️  EDITAR: app/main.py (+212 líneas)
  📋 REFERENCIADO: models/ (sin cambios)
```

### Post-Generación
```
Copilot crea bitácora:
  .ai/bitacora/2026-02-12_003_memory-bank-setup/
  ├── PROMPT.md (qué pidió)
  ├── DELIVERABLES.md (qué dio)
  ├── CHANGES.md (por qué)
  └── NOTES.md (decisiones)

Actualiza docs:
  ├── services/identity/CHANGELOG.md (resumen)
  ├── .ai/memory-bank/STATUS.md (estado)
  └── .ai/memory-bank/MANIFEST.md (referencias)
```

---

## ✨ 4 Archivos por Sesión (Por qué)

### PROMPT.md (100 líneas)

**Contenido:**
```
- Solicitud exacta del usuario
- Contexto histórico
- Alcance acordado
```

**Por qué:**
- Auditoría: "¿qué pidió exactamente?"
- Evita disputes ("pero yo pedí...")
- Histórico inmutable

**Quién lo usa:**
- QA para validar scope
- Futuro dev para entender intención
- PM para auditoría

---

### DELIVERABLES.md (350 líneas)

**Contenido:**
```
- Resumen ejecutivo (métricas)
- Cada archivo: líneas, propósito
- Validación de completitud
```

**Por qué:**
- Checkable: "¿se completó todo?"
- Cuantificable: "¿cuánto código?"
- Auditable: línea por línea

**Quién lo usa:**
- QA para validar entrega
- Tech lead para estimar effort
- Nuevos devs para orientarse

---

### CHANGES.md (200 líneas)

**Contenido:**
```
- Matriz: qué archivo, qué acción (✨✏️🔄)
- Razón de cada cambio
- Impacto
```

**Por qué:**
- Rápida lectura (matriz)
- Detalles importantes (por archivo)
- Facilita code review

**Quién lo usa:**
- Code reviewers
- Arquitectos (para decisiones)
- Auditors

---

### NOTES.md (400 líneas)

**Contenido:**
```
- Decisiones técnicas: POR QUÉ
- Cómo extender/mantener
- FAQs
```

**Por qué:**
- Explica "por qué se diseñó así"
- Facilita mantenimiento
- Evita que futuros devs rompan

**Quién lo usa:**
- Senior developers
- Architects
- Futuros que extienden feature

---

## 📊 Ejemplos: Cómo Usar Este Sistema

### Scenario #1: "¿Por qué email pluggable y no hard-coded Resend?"

**Usuario buscador:**
1. Ir a MANIFEST.md
2. Buscar "Email Provider" → referencia a bitácora #2
3. Leer `2026-02-12_002_email-provider-password-reset/NOTES.md`
4. Encontrar sección "Arquitectura del Email Provider"
5. Lee explicación completa + alternativas

**Antes del memory bank:**
- Grep por "email_provider" en código = caos
- Leer main.py y tratar de deducir por qué
- Preguntar a Copilot (genera respuesta nueva cada vez, inconsistente)

---

### Scenario #2: "¿Cuándo se implementó X feature?"

**Usuario buscador:**
1. Leer services/identity/CHANGELOG.md
2. Buscar feature
3. Encontrar "[0.2.0-2026-02-12]" = sesión #2
4. Si necesita detalles, ir a bitácora #2

**Antes:**
- Git log es incompleto (commits sin contexto)
- Imposible saber PRÉ-COMMIT

---

### Scenario #3: "Necesito extender email provider a SendGrid"

**Usuario buscador:**
1. MANIFEST.md → referencia a bitácora #2
2. NOTES.md → sección "Cómo Extender"
3. Lee pasos exactos (crear clase, actualizar factory, etc.)
4. Implementa con confianza

**Beneficio:**
- No necesita leer código completo
- No necesita "adivinar" la intención
- Pasos ya documentados

---

## 🏗️ Patrones Arquitectónicos Aplicados

### 1. Singleton Memory Bank
```
.ai/memory-bank/ = Fuente única de verdad
├─ MANIFEST = Índice
├─ CONVENTIONS = Política (inmutable)
└─ STATUS = Estado (mutable)

Todas las bitácoras refieren a este (no duplican)
```

### 2. Immutable Audit Log (Bitácoras)
```
2026-02-12_001/, 002/, 003/ = read-only forever
└─ 4 archivos por sesión (PROMPT, DELIVERABLES, CHANGES, NOTES)
```

### 3. Event Sourcing (CHANGELOG)
```
Cambios registrados cronológicamente
Sesión 1 → Sesión 2 → Sesión 3 → ...

Permite replay del histórico
"¿Qué pasó entre sesión 1 y 2?"
```

---

## 🎯 FAQs

### P: ¿Por qué 4 archivos por sesión y no 1?
**A:** Separación de concerns:
- PROMPT: qué pidió (scope)
- DELIVERABLES: qué dio (verificable)
- CHANGES: por qué cambió (decisiones)
- NOTES: cómo extender (técnico)

Un archivo sería 1500+ líneas (ilegible). 4 archivos = fácil navegación.

---

### P: ¿Quién actualiza STATUS.md?
**A:** Copilot, después de cada sesión. Usuario puede editarlo.

Actualización típica:
```markdown
## Identity Service

Endpoints:
- ✅ GET / (salud)
- ✅ POST /forgot-password (sesión #2)
- ⏳ POST /reset-password (próximo)
```

---

### P: ¿Puedo modificar bitácoras viejas?
**A:** **NO.** Bitácoras son immutable (audit trail).

Si necesitas corregir algo:
1. Crea nueva sesión
2. Documenta el cambio
3. Bitácora vieja queda para histórico

---

### P: ¿Escalable a 1000+ prompts?
**A:** Sí, perfectamente.

```
Crecimiento lineal:
- 1 sesión    = 4 archivos
- 10 sesiones = 40 archivos (organizados en 10 carpetas)
- 100 sesiones = 400 archivos (organizados en 100 carpetas)

Búsqueda easy:
- grep por fecha
- ls -la bitacora/ | grep "2026-03"
- find . -name "NOTES.md" -exec grep "pluggable" {} \;
```

---

### P: ¿Costo de mantenimiento?
**A:** Bajo después de automatización.

Tiempo por sesión:
- Pre-generación: +2-3 min (validación)
- Post-generación: +5-10 min (crear 4 archivos)
- Total: +7-13 min por sesión

Worth it para:
- Auditable
- Documented
- Scalable

---

### P: ¿Qué pasa si Copilot no sigue CONVENTIONS?
**A:** Sistema fallido. Por eso CONVENTIONS.md is law (policy).

Control:
```
Usuario: "
  Copilot, pregúntame pre-validación antes de generar.
  Crea bitácora después.
  Sigue CONVENTIONS.md SIEMPRE."
```

---

## 🔗 Referencias Cruzadas

El memory bank es HIPERVINCULADO:

```
MANIFEST.md
  ├─ Refiere a CONVENTIONS.md
  ├─ Refiere a STATUS.md
  └─ Refiere a cada bitácora
  
STATUS.md
  ├─ "¿Por qué multitenancy?"
  └─ → 2026-02-12_001/NOTES.md#multitenancy
  
CHANGELOG.md
  └─ "Feature X en Sesión 2"
     → 2026-02-12_002/DELIVERABLES.md
```

Navegación es tree-like + hipervinculada = fácil.

---

## 📈 Impacto Esperado

### Antes (Sin Memory Bank)
```
❌ Copilot promete 15 docs, entrega 0
❌ Decisiones técnicas no documentadas
❌ Cambios sin auditoría
❌ Nueva persona tarda 2+ horas en onboarding
❌ "¿Por qué se diseñó así?" = imposible responder
```

### Después (Con Memory Bank)
```
✅ Cada sesión genera 4 archivos automáticos
✅ Decisiones técnicas en NOTES.md (búsqueda fácil)
✅ Cambios rastreados en CHANGELOG.md + bitácoras
✅ Onboarding en 30 minutos (leer MANIFEST → STATUS → NOTES)
✅ "¿Por qué?" = respuesta inmediata con referencia
```

---

## 🚀 Próximas Sesiones: Cómo Usar

### Sesión #4 (Ejemplo: POST /auth/reset-password)

**Pre-gen:**
```
Copilot:
  "VALIDACIÓN PRE-GENERACIÓN:
   ¿Crear: app/controllers/reset_password.py?
   ¿Editar: app/main.py?
   ¿PROCEDE?"
```

**Post-gen:**
```
Copilot automáticamente:
  1. Crear .ai/bitacora/2026-02-12_004_reset_password/
  2. PROMPT.md ← usuario pidió
  3. DELIVERABLES.md ← qué se entregó
  4. CHANGES.md ← matriz qué cambió
  5. NOTES.md ← decisiones técnicas
  6. Actualizar CHANGELOG.md
  7. Actualizar STATUS.md
```

**Resultado:** Bitácora #4 lista para auditar, navegar, extender.

---

## ✅ Validación de Este Documento

- ✅ Explica el "por qué"
- ✅ Justifica la arquitectura
- ✅ Responde FAQs
- ✅ Ejemplos prácticos
- ✅ Cómo usar futuras sesiones
- ✅ Impacto cuantificable

---

**Sesión:** #3  
**Fecha:** 2026-02-12  
**Propósito:** Explicar decisiones técnicas de Memory Bank  
**Lectura:** 20 minutos  
**Aplicación:** Automática en sesión siguiente
