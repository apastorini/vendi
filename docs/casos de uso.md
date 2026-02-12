Especificación Detallada de Casos de Uso - Vendi (Modelo User-Tenant)

Este documento define las interacciones de Vendi bajo la premisa de que el Usuario es el Tenant. Los emprendimientos son sub-entidades dentro del espacio privado de cada usuario.

Módulo 1: Identidad y Espacio Personal (Identity Service)

UC-01: Registro y Autenticación Multimodal

Actor: Prospecto / Usuario.

Precondición: El usuario no tiene una sesión activa.

Flujo Principal (Google OAuth):

El usuario selecciona "Entrar con Google" en el frontend.

El backend valida el token con Google Cloud.

Si el usuario no existe, se ejecuta la Creación Automática (UC-01.1) con estado verificado.

El sistema genera un JWT que incluye el user_id como identificador de tenant.

UC-01.1: Creación de Usuario (Registro Manual)

Actor: Prospecto.

Flujo:

El usuario envía email, password y full_name.

Validación: Se verifica que el email sea único.

Seguridad: Se aplica hash Bcrypt (12 rounds) a la contraseña.

Estado Inicial: El registro se crea como is_active = False y is_verified = False.

Notificación: Se dispara un evento al EmailProvider para enviar el correo de verificación vía Resend.

UC-01.2: Verificación de Cuenta

Flujo: El usuario hace clic en el enlace de su correo. El sistema valida el token y activa la cuenta (is_active = True).

UC-01.3: Recuperación de Contraseña

Flujo: El usuario solicita resetear su clave. El sistema genera un token temporal, lo guarda en la tabla PasswordReset y envía el enlace vía Resend.

Módulo 2: Gestión de Emprendimientos (Business Profiles)

UC-02: Alta y Navegación de Perfiles

Lógica: Un Usuario (Tenant) puede tener múltiples "Emprendimientos".

UC-02.1: Creación de perfil de negocio (Nombre, Logo, Configuración).

UC-03: Cambio de contexto visual entre negocios dentro de la misma cuenta (filtrado por business_id).

Módulo 3: Inteligencia de Contactos (Global Pool)

UC-04: Gestión de la "Bolsa Global" de Contactos

Concepto: Los contactos pertenecen al Usuario, no al emprendimiento.

Flujo de Agregación:

Si un contacto se agrega desde el "Emprendimiento A", se guarda en la base global del Usuario.

El sistema marca el contacto con un vínculo al "Emprendimiento A".

El usuario puede luego "asignar" ese mismo contacto al "Emprendimiento B" sin duplicar datos.

Aislamiento: Un usuario nunca ve contactos de otros usuarios (RLS por user_id).

UC-04.1: Carga Masiva y Sincronización

Lógica: Al subir un CSV para un negocio particular, los datos nutren automáticamente la base de datos central del usuario administrador.

Módulo 4: Canales y Redes (Omni Service)

UC-05: Conectividad Multi-Plataforma

Redes Soportadas: WhatsApp, Telegram, Instagram, Facebook, LinkedIn, TikTok.

⚠️ Restricción Iteración 1: El sistema solo operará con WhatsApp. Los demás canales se mostrarán como "Próximamente".

UC-05.1: Vinculación de tokens y webhooks por cada red para el usuario dueño.

Módulo 6: Analítica y Prospección Automática (Futuro)

UC-08: Monitorización de Interacciones Sociales

Actor: Sistema (Automático).

Flujo: Monitorización de "Me gusta", comentarios y visualizaciones de historias en IG, FB, TikTok y LinkedIn.

Detección: Si el perfil es desconocido, se crea un "Prospecto" en la bolsa global e inicia la recolección de datos públicos.

UC-09: Análisis de Comportamiento y Perfilado

Indicadores:

Red Preferida: Canal con mayor volumen de mensajes.

Firma de Comunicación: Estilo y frecuencia de respuesta.

Ventana de Oportunidad: Horario óptimo de envío basado en actividad histórica.

Módulo 7: Administración Global del Sistema

UC-10: Super-Administración (Acceso Total)

Actor: Administrador del Sistema.

Capacidad: Acceso de lectura y gestión a todos los Usuarios (Tenants) para soporte y métricas globales.

Resultados Esperados - Iteración 1 (Foco: WhatsApp)

Identidad: Registro (manual/OAuth) funcional y creación de la bolsa global del usuario. Login de usuario.

WhatsApp Core: Envío/recepción de mensajes integrados con la ficha del cliente.

Estructura Data-Ready: DB preparada para redes sociales aunque no estén activas.

Seguridad RLS: El user_id protege la bolsa global de contactos.

Contactos: Cargar contactos desde csv

Campañas: Crear campañas. Redactar mensajes personalizados. Enviar y recibir mensajes.