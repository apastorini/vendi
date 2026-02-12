Manual de Operación: Memory Banks

El sistema de Memory Banks permite que la IA mantenga una "conciencia" del proyecto. Aquí tienes qué hace cada archivo y cómo mantenerlo vivo.

1. Definición de Archivos (La Fuente de Verdad)

Archivo

Propósito

Cuándo se modifica

projectBrief.md

El "Qué": Visión y metas.

Casi nunca (solo si cambia el negocio).

productContext.md

El "Por qué": Problemas y soluciones.

Cuando se define una nueva funcionalidad.

systemPatterns.md

El "Cómo": Reglas técnicas y arquitectura.

Al elegir un patrón (ej: usar Resend).

techContext.md

La "Caja": Versiones y herramientas.

Al instalar una nueva librería o tecnología.

activeContext.md

El "Hoy": Tareas actuales y bloqueos.

En cada prompt importante.

progress.md

El "Mapa": Checklist de hitos.

Al terminar o empezar una tarea.

2. El Ciclo de Actualización (Prompt Template)

Para que el sistema tenga sentido, debes usar este flujo al final de cada interacción con Gemini o Amazon Q:

Template para finalizar una tarea:

"Hemos terminado [Tarea X]. Actualiza mi .ai/activeContext.md eliminando esta tarea de 'En Curso' y moviéndola a 'Completada' en .ai/progress.md. Define en activeContext.md que la siguiente prioridad es [Siguiente Tarea]."

Template para iniciar sesión:

"@codebase Lee mis memory banks en la carpeta .ai/. Resume en dos líneas en qué nos quedamos y qué restricciones de systemPatterns.md debo tener en cuenta para la tarea de hoy."

3. Regla de Oro: "Nada que no esté en la memoria"

Si tomas una decisión (ej: 'No usaremos Facebook Login'), pídele a la IA:

"Registra en systemPatterns.md que hemos descartado Facebook Auth y explica por qué en productContext.md. Actualiza la memoria ahora."