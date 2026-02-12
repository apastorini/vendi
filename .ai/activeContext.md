Active Context: Vendi

Estado Actual

Estamos en la fase inicial de configuración de infraestructura local. El entorno de agentes ya está configurado y los bancos de memoria han sido establecidos.

Tareas en Curso

Creación del archivo docker-compose.yml para levantar la base de datos y Redis.

Definición del Dockerfile para el microservicio identity-service.

Estructuración de las carpetas de servicios.

Decisiones Recientes

Se ha decidido utilizar exclusivamente Google OAuth para el login social en la primera etapa.

Uso de Amazon Q como generador de código principal ante limitaciones de cuota de la API de Gemini.

Riesgos y Bloqueos

Rate Limits: Necesidad de usar @files en lugar de @codebase para ahorrar tokens en el nivel gratuito.