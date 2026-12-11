---
description: Genera (o regenera) la versión HTML de los entregables de una iniciativa, con un índice navegable
argument-hint: <carpeta-iniciativa>
---

Iniciativa: $ARGUMENTS

1. Si no se indica la iniciativa, lista las carpetas de `iniciativas/` (excepto `_plantilla`) y pregunta cuál.
2. Ejecuta `python scripts/generar-html.py iniciativas/<carpeta>`.
3. Indica la ruta de `iniciativas/<carpeta>/02-analisis/html/index.html` (todos los HTML quedan en esa carpeta) para abrirlo en el navegador.

El HTML se genera en local a partir de los Markdown: no se edita a mano ni se publica en servicios externos (`CLAUDE.md` §7).
