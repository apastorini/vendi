System Patterns: Vendi

Arquitectura de Microservicios

Comunicación: REST APIs asíncronas con FastAPI.

Orquestación: Docker Compose para desarrollo; manifiestos listos para Kubernetes (K8s).

Patrones de Datos

Aislamiento: Uso de tenant_id obligatorio en cada tabla de negocio.

Seguridad de Base de Datos: Implementación de Row-Level Security (RLS) en PostgreSQL para asegurar que las consultas nunca filtren datos de otros emprendimientos.

UUID: Uso de identificadores únicos universales para todas las llaves primarias.

Patrones de Código

Repository Pattern: Desacoplamiento de la base de datos de la lógica de negocio.

Service Layer: Orquestación de procesos complejos como el procesamiento de CSV.

Middleware de Tenant: Extracción automática del contexto del emprendimiento desde los headers de la petición.