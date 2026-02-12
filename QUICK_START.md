# 🚀 Quick Start Guide (30 segundos)

**Ejecuta la plataforma completa en 2 comandos**

---

## ✅ Requisitos

- Docker + Docker Compose instalados
- Conexión a Internet
- ~2 GB RAM disponible

---

## 🚀 Ejecutar

```bash
# 1. Ir al proyecto
cd c:\ia-dev

# 2. Iniciar todo
docker-compose up -d

# 3. Esperar 30 segundos...

# Listo! ✅
```

---

## 🌐 Acceder

| Servicio | URL |
|----------|-----|
| **Frontend** | http://localhost:3000 |
| **Identity** | http://localhost:8001 |
| **Contact** | http://localhost:8003 |
| **Business** | http://localhost:8002 |
| **WhatsApp** | http://localhost:8004 |
| **Campaign** | http://localhost:8005 |

---

## 👤 Crear Primer Usuario

```bash
curl -X POST http://localhost:8001/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User"
  }'
```

---

## ✔️ Verificar Estado

```bash
# Ver servicios
docker-compose ps

# Ver logs
docker-compose logs -f

# Detener todo
docker-compose down
```

---

## 📚 Documentación Completa

→ **[Ve a INDEX.md](./INDEX.md)** para documentación completa

---

**¿Problemas?** Ver [Troubleshooting en INDEX.md](./INDEX.md#-troubleshooting)
