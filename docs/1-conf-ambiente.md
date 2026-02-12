onfiguración y Desarrollo de "Vendi"

Esta guía documenta el proceso de configuración del entorno agentico y define la arquitectura del sistema Vendi: un MVP modular de microservicios, multitenant y preparado para escalar de local a la nube (AWS).

✅ Fase 1: Instalación del Ecosistema de Desarrollo

Para que los agentes operen, el sistema debe reconocer las herramientas de línea de comandos.

VS Code / Open Code: Instalado.

Extensiones: Continue (para Gemini), AWS Toolkit (para Amazon Q).

GitHub CLI (gh): Necesario para que la IA gestione issues y commits.

Comando de instalación: winget install --id GitHub.cli

AWS CLI: Instalado y verificado (v2.33.19).

🛠️ Fase 2: Troubleshooting (Solución de Problemas)

Si VS Code no reconoce aws o gh a pesar de estar instalados:

Ruta Manual: Obtener la ruta con where.exe aws en PowerShell.

Configuración: En VS Code (Ctrl + ,), buscar aws.cli.executablePath y pegar la ruta del ejecutable.

Reinicio: Cerrar todas las instancias de VS Code para refrescar las variables de entorno (PATH).

🔄 Fase 3: Configuración de Agentes (Cerebros)

Gemini 2.0 Flash: Configurado en config.yaml de Continue como motor principal de razonamiento.

Amazon Q: Autenticado mediante AWS Builder ID para auditoría de seguridad y despliegue.

🚀 Fase 4: Memoria del Proyecto "Vendi" (MVP)

Crea la carpeta .ai/ en la raíz de tu proyecto. Estos archivos son el "ancla" para que la IA no pierda el rumbo.

1. Archivo: .ai/architecture.md

Este archivo define qué es Vendi y cómo debe construirse.

# Arquitectura del Sistema "Vendi" (MVP)

## 1. Visión General
Sistema modular de microservicios, multitenant, diseñado para gestión de emprendimientos y campañas omnicanal.

## 2. Requisitos Técnicos (Alto Porte)
- **Aislamiento**: Multitenancy estricto. Un usuario puede tener N emprendimientos. Aislamiento mediante `tenant_id` y Row-Level Security (RLS) en PostgreSQL.
- **Backend**: Microservicios con FastAPI (Python).
- **Frontend**: React con Tailwind CSS.
- **Infraestructura**: 
  - Local: Docker Compose (Modular).
  - Cloud-Ready: Diseñado para Kubernetes (EKS en AWS).
- **Base de Datos**: PostgreSQL para persistencia y Redis para colas de mensajería.

## 3. Alcance del MVP
- **Auth**: Registro, Login, Recuperación de contraseña y Perfil.
- **Negocio**: Creación de emprendimientos y gestión de campañas.
- **Canales**: Enfoque inicial en **WhatsApp Business API**.
- **Contactos**: 
  - Almacenamiento selectivo de conversaciones para crear perfiles.
  - Carga masiva mediante CSV para campañas promocionales.
  - Sistema de seguimiento manual (preparado para futura IA de análisis).

## 4. Roles
- **Super Admin**: Gestión global del sistema.
- **Usuario**: Dueño de múltiples emprendimientos.


2. Archivo: .ai/instrucciones.md (Mentor Prompt)

Instrucciones para que Gemini actúe como un profesor mientras desarrollas.

# Instrucciones para el Mentor de Desarrollo

## Perfil
Actúa como **Senior Software Architect y Experto en DevSecOps**. Tu objetivo es que el usuario aprenda mientras construye "Vendi".

## Reglas de Respuesta
1. **Patrones de Diseño**: Para cada bloque de código, explica qué patrón usaste (ej. Repository, Factory) y por qué es útil en microservicios.
2. **Seguridad**: Prioriza el aislamiento de datos. Antes de cada commit, verifica que no haya fugas entre tenants.
3. **Contenedores**: Cada microservicio debe incluir su propio `Dockerfile` y una propuesta de manifiesto para Kubernetes.
4. **Explicación Didáctica**: No solo entregues el código; explica la lógica detrás de la gestión de CSVs y el procesamiento de Webhooks de WhatsApp.


📅 Fase 5: Roadmap del Primer Sprint

Ejecuta estos comandos en el chat de Continue usando @codebase:

Inicialización: @codebase Genera el archivo docker-compose.yml base para Vendi, incluyendo PostgreSQL, Redis y el primer microservicio de 'Identity' (Auth).

Base de Datos: @codebase Diseña el esquema de base de datos multitenant que soporte Usuarios -> Emprendimientos -> Campañas -> Contactos.

Lógica de CSV: @codebase Crea el servicio para procesar archivos CSV de contactos y validarlos antes de guardarlos en el esquema del tenant actual.

🛠️ Recordatorio de Interfaz

Panel (>_): Usa Gemini para diseñar y "picar" código.

Panel (AWS): Usa Amazon Q para verificar que tu configuración de Docker y futura migración a AWS sea segura.