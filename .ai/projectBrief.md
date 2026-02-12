Project Brief: Vendi

Visión General

Vendi es un sistema omnicanal de gestión para emprendimientos, diseñado bajo una arquitectura de microservicios multitenant. Permite a los usuarios gestionar múltiples negocios y campañas desde un solo lugar, conectando canales como WhatsApp, Instagram y Google.

Objetivos Core

Gestión Omnicanal: Centralizar mensajes y campañas de redes sociales.

Arquitectura de Alto Porte: Sistema modular, escalable y preparado para la nube (AWS ready).

Privacidad y Aislamiento: Garantizar que los datos de cada emprendimiento estén estrictamente separados.

Determinismo: La lógica del sistema es 100% basada en reglas definidas por el usuario (sin IA interna en el MVP).

Alcance del MVP

Microservicio de Identidad (Auth) con soporte para Google OAuth y login tradicional.

Creación y gestión de múltiples emprendimientos por usuario.

Gestión de campañas de WhatsApp.

Importación masiva de contactos vía CSV con validación por tenant.

Registro selectivo de conversaciones para construir perfiles de clientes.