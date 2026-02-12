# 📦 Documentación Deprecada

## Descripción

Esta carpeta contiene documentación legada del **Identity Service** que fue archivada durante **Iteration 1** (2026-02-12) cuando se organizó el sistema de documentación del proyecto.

### ¿Por qué se archivó?

Durante el development del Identity Service (Sessions #1-3), se crearon ~21 archivos de documentación . Muchos de estos fueron:

1. **Específicos de la sesión** (notas internas que ya están en las bitácoras)
2. **Redundantes** (mismo contenido en múltiples formatos)
3. **Reemplazados** por el Memory Bank System (MANIFEST, CONVENTIONS, STATUS)
4. **Aplicables solo a Email Provider** (feature específica ya documentada en bitácora #2)

### Política: Nunca Delete, Archive

En este proyecto **nunca borramos documentación**. Simplemente movemos lo que no está activo a esta carpeta.

> Si un archivo fue útil una vez, probablemente sea útil histórico algún día. Por eso lo archivamos en lugar de borrarlo.

---

## 📋 Archivos Archivados

### Identity Service Legacy Docs (15 archivos)

Estos archivos siguen siendo **consultables** pero no son el punto de entrada recomendado:

| Archivo | Líneas | Razón | Alternativa |
|---------|--------|-------|-------------|
| `READING_GUIDE.md` | 435 | Manual navegación (Memory Bank > Manifest) | [MANIFEST.md](../../.ai/memory-bank/MANIFEST.md) |
| `QUICK_REFERENCE.md` | 170 | Resumen features (ya en CHANGELOG) | [services/identity/CHANGELOG.md](../../services/identity/CHANGELOG.md) |
| `QUICKSTART.md` | 220 | Setup guide (ya en root README) | [INDEX.md](../../INDEX.md#-inicio-rápido) |
| `STRUCTURE.md` | 250 | File tree explanation (repo estructura) | [INDEX.md](../../INDEX.md#estructura-de-carpetas) |
| `SCHEMA.md` | 300 | DB schema (en código + bitácora #4) | [Bitácora #4 NOTES](../../.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md) |
| `PROJECT_STRUCTURE.md` | 280 | Project organization (redundante) | [INDEX.md](../../INDEX.md#estructura-de-carpetas) |
| `INDEX.md` | 180 | Manual index (Memory Bank Manifest) | [MANIFEST.md](../../.ai/memory-bank/MANIFEST.md) |
| `IMPLEMENTATION_SUMMARY.md` | 400 | Implementation notes (en bitácora #1-2) | [Bitácora #2 NOTES](../../.ai/bitacora/2026-02-12_002_email-provider-password-reset/NOTES.md) |
| `EXECUTIVE_SUMMARY.md` | 350 | High-level overview (en CHANGELOG) | [CHANGELOG.md](../../.ai/CHANGELOG.md) |
| `FINAL_NOTES.md` | 320 | Session closure notes (en bitácoras) | [Bitácoras](../../.ai/bitacora/) |
| `DELIVERY_CHECKLIST.md` | 200 | Delivery checklist (session notes) | [Bitácora #1-5](../../.ai/bitacora/) |
| `EMAIL_PROVIDER_EXAMPLES.md` | 180 | Code examples (en app/main.py) | [services/identity/app/main.py](../../services/identity/app/main.py) |
| `PASSWORD_RESET_IMPLEMENTATION.md` | 450 | Password reset details (bitácora #2) | [Bitácora #2 DELIVERABLES](../../.ai/bitacora/2026-02-12_002_email-provider-password-reset/DELIVERABLES.md) |
| `EMAIL_PROVIDER_ARCHITECTURE.md` | 280 | Architecture (en ADRs) | [ARCHITECTURE_DECISIONS.md ADR-006/007](../../.ai/ARCHITECTURE_DECISIONS.md) |
| `EXAMPLES.py` | 150 | Python examples (en código real) | [services/identity/app/main.py](../../services/identity/app/main.py) |

**Total archivado:** ~3800 líneas

---

## 🔍 Cómo Usar Esta Carpeta

### Búsqueda por Tema

**"¿Cómo se estructura el código?"**
- Primero: [INDEX.md - Estructura de Carpetas](../../INDEX.md#estructura-de-carpetas)
- Luego: `STRUCTURE.md` (aquí) si necesitas nivel de detalle legado

**"¿Cuál es el schema de BD?"**
- Primero: [Bitácora #4 - NOTES.md](../../.ai/bitacora/2026-02-12_004_casos-uso-iteracion-1/NOTES.md)
- Luego: `SCHEMA.md` (aquí) si necesitas especificidades viejas

**"¿Cómo funciona Password Reset?"**
- Primero: [Bitácora #2 - DELIVERABLES.md](../../.ai/bitacora/2026-02-12_002_email-provider-password-reset/DELIVERABLES.md)
- Luego: `PASSWORD_RESET_IMPLEMENTATION.md` (aquí) para deep dive

### Restaurar un Archivo

Si necesitas reactivar algo archivado:

1. Copia el archivo de esta carpeta
2. Actualízalo con cambios actuales (versiones, endpoints, sintaxis)
3. Colócalo en su ubicación original
4. Actualiza [INDEX.md del proyecto](../../INDEX.md)
5. Documenta la reactivación en una bitácora

---

## 📚 Sistema de Documentación Actual

Después de la reorganización, la documentación activa vive en:

### Punto de Entrada
- **[INDEX.md](../../INDEX.md)** - Master README (hub central)

### Memoria del Proyecto
- **[.ai/memory-bank/MANIFEST.md](../../.ai/memory-bank/MANIFEST.md)** - Índice maestro
- **[.ai/memory-bank/CONVENTIONS.md](../../.ai/memory-bank/CONVENTIONS.md)** - Políticas
- **[.ai/memory-bank/STATUS.md](../../.ai/memory-bank/STATUS.md)** - Estado actual

### Decisiones Técnicas
- **[.ai/ARCHITECTURE_DECISIONS.md](../../.ai/ARCHITECTURE_DECISIONS.md)** - 12 ADRs
- **[.ai/ROADMAP.md](../../.ai/ROADMAP.md)** - 4-iteration plan
- **[.ai/CHANGELOG.md](../../.ai/CHANGELOG.md)** - Project changelog

### Por Servicio
- **[services/{service}/README.md]** - Descripción servicio
- **[services/{service}/CHANGELOG.md]** - Cambios por versión
- **[services/{service}/DELIVERY_CHECKLIST.md]** - Entregas completadas

### Sesión por Sesión
- **[.ai/bitacora/FECHA_NNN_tema/](../../.ai/bitacora/)** - PROMPT + DELIVERABLES + CHANGES + NOTES

---

## ⚠️ Nota de Deprecación

**Estos archivos no serán borrados** de git ni descartados. Son:

- ✅ Consultables en cualquier momento
- ✅ Buscables por git history
- ✅ Útiles para entender decisiones históricas
- ✅ Referencia para resolver problemas similares futuros

**Pero no son el punto de entrada recomendado** para nuevo desarrollo.

Si buscas documentación sobre Identity Service hoy día:
1. Ve a [INDEX.md](../../INDEX.md) - punto de entrada principal
2. Consulta [ARCHITECTURE_DECISIONS.md](../../.ai/ARCHITECTURE_DECISIONS.md) - decisiones técnicas
3. Accede a [bitácoras](../../.ai/bitacora/) - detalles por sesión
4. Revisa [código fuente](../../services/identity/app/) - source of truth

---

## 📊 Métricas de Archivos

| Categoría | Antes | Después | Reducción |
|-----------|-------|---------|-----------|
| **identity/ root** | 21 .md | 2 .md (README + CHANGELOG) | -90% |
| **Total .md proyecto** | 50 | ~30 | -40% |
| **Active docs** | Scattered | Centralized | 10x clarity |

---

## 🤝 Cómo Contribuir

Si while trabajando encuentras que necesitas información de estos archivos:

1. **Cópiala al lugar correcto** por categoría (ver tabla arriba)
2. **Actualízala** con cambios recientes
3. **Crea o actualiza bitácora** documentando el movimiento
4. **Actualiza INDEX.md** con el nuevo ubicación/referencia
5. **Mantén esto.md** como referencia histórica

---

**Última revisión:** 2026-02-12  
**Mantenimiento:** Semanas 1-2 de cada iteración
