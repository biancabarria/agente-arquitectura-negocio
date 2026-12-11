---
description: Emite el informe de calidad de la documentación funcional de una iniciativa (ACEPTABLE / NO ACEPTABLE) y, si falta información, las preguntas para la reunión
argument-hint: <carpeta-iniciativa> [inicial|actualizar] [ficheros concretos de 01-entradas]
---

Usa la skill `analizar-documentacion-funcional` con estos parámetros:

$ARGUMENTS

- Si no se indica la iniciativa, lista las carpetas de `iniciativas/` (excepto `_plantilla`) y pregunta cuál.
- Modo: `inicial` si no existe contenido real en `02-analisis/informe-calidad.md`; si existe, `actualizar`.
- Si no se indican ficheros, el alcance es todo `01-entradas/`.
