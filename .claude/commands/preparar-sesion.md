---
description: Prepara una sesión (seguimiento con AN, reunión con negocio, resumen ejecutivo, nota interna) o procesa su resultado (decisiones, criterios, preguntas, cambios a las vistas)
argument-hint: <carpeta-iniciativa> <seguimiento|negocio|ejecutivo|nota-equipo|resultado> [tema o fichero de la transcripción]
---

Usa la skill `preparar-sesion` con estos parámetros:

$ARGUMENTS

- Si no se indica la iniciativa, lista las carpetas de `iniciativas/` (excepto `_plantilla`) y pregunta cuál.
- Si no se indica el tipo, dedúcelo de la petición; si hay duda, pregunta.
- En `resultado`, si no se indica el fichero, usa la transcripción o el acta más reciente de `01-entradas/` y di cuál.
