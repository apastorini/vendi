# PROMPT - Sesión #6: Docker Setup & Documentation Reorganization

**Fecha:** 2026-02-13  
**Usuario:** "docker-compose up -d" falló, también organiza docs en carpeta

---

## 🎯 Problema Identificado

Cuando executar `docker-compose up -d`:

```
found multiple config files with supported names:
- C:\ia-dev\docker-compose.yml
- C:\ia-dev\docker-compose.yaml

error: unable to get image 'ia-dev-contact'
```

**Además:** Carpeta raíz tiene 6 archivos .md dispersos que deberían estar en `docs/`:
- README.md
- PROGRESS.md
- DOCUMENTATION_MAP.md
- SUMMARY.md
- QUICK_START.md
- DOCUMENTATION_CLEANUP.md

---

## ✅ Solicitud

1. **Corregir Docker:**
   - Eliminar `docker-compose.yaml` (duplicado)
   - Remover `version:` obsoleto (Docker Compose v2+ lo ignora)
   - Crear `.dockerignore` para cada servicio
   - Crear `.env.local.example` con variables necesarias

2. **Organizar Documentación:**
   - Crear carpeta `docs/` en raíz
   - Mover 6 .md desde raíz a `docs/`
   - Mantener `INDEX.md` en raíz (es hub central)
   - Mantener `memory-bank/` donde está
   - Actualizar referencias en `INDEX.md`

3. **Documentar con Bitácora #6:**
   - PROMPT.md (este archivo)
   - DELIVERABLES.md (qué se hizo)
   - CHANGES.md (matriz de cambios)
   - NOTES.md (decisiones técnicas)

---

## 📋 Criterios de Aceptación

- ✅ `docker-compose up -d` ejecuta sin warnings
- ✅ Todos los servicios inician correctamente
- ✅ Carpeta `docs/` contiene 6 archivos markdown
- ✅ `INDEX.md` está en raíz, todos los links apuntan correctamente
- ✅ `.env.local.example` tiene TODAS las variables requeridas
- ✅ `.dockerignore` creado para 5 servicios + frontend
- ✅ `CHANGES.md` documenta todos los cambios
- ✅ No hay breaking changes (todo incremental)
- ✅ `STATUS.md` actualizado con sesión #6

---

## 🎓 Contexto

**Estado Anterior:**
- Documentación en raíz + .ai/ (dispersa)
- docker-compose.yml + docker-compose.yaml (duplicados)
- `version:` obsoleto en archivo YAML
- Sin `.dockerignore` en servicios
- Sin `.env.local.example`

**Estado Deseado:**
- Documentación organizada: INDEX.md en raíz, resto en docs/
- Single docker-compose.yml (sin duplicados)
- Versión removida (Docker Compose v2+ en adelante)
- `.dockerignore` en todos los servicios
- `.env.local.example` con template completo
- Docker se ejecuta sin warnings: `docker-compose up -d` ✅

---

## 📚 Referencias

- ADR-009: Docker Compose for local development
- ADR-010: Environment & Secrets management (por definir)
- CONVENTIONS.md: Protocolo
- SESSION #5: Documentation reorganization groundwork
