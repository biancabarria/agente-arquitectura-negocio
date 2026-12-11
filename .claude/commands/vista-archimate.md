---
description: Construye, revisa o actualiza una de las cuatro vistas ArchiMate de una iniciativa (enruta a la skill de la vista)
argument-hint: <carpeta-iniciativa> <1|2|3|4> [construir|revisar|actualizar]
---

Parámetros:

$ARGUMENTS

- Iniciativa: obligatoria; si falta, lista las carpetas de `iniciativas/` (excepto `_plantilla`) y pregunta.
- Vista: si falta, pregunta antes de producir nada. Según el número, usa la skill:
  - `1` Motivación → `vista-motivacion`
  - `2` Acciones Estratégicas → `vista-acciones-estrategicas`
  - `3` Capacidades → `vista-capacidades`
  - `4` Realización de Capacidades → `vista-realizacion-capacidades`
- Modo: `construir` (por defecto), `revisar` o `actualizar`.
- La salida es un Markdown sin diagramas.
- Antes de construir, comprueba `02-analisis/informe-calidad.md` (condición de entrada en `.claude/skills/_vistas-comun/procedimiento-comun.md`).
