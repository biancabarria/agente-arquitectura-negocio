---
description: Crea la carpeta de una iniciativa nueva a partir de la plantilla y rellena la ficha con la información disponible
argument-hint: INI-NNNN "Nombre corto" [área patrocinadora y descripción]
---

Datos de la iniciativa:

$ARGUMENTS

1. Si falta el ID (formato `INI-NNNN`) o el nombre, pídelos antes de continuar.
2. Crea la carpeta ejecutando el script (genera `iniciativas/<ID>-<nombre-corto>/` y sustituye los marcadores de la plantilla):
   `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/nueva-iniciativa.ps1 -Id <ID> -Nombre "<Nombre>"`
   (en macOS/Linux, `pwsh` en lugar de `powershell`).
3. Rellena `00-ficha-iniciativa.md` solo con los datos facilitados; deja vacío lo que no conste y pon la fecha de alta de hoy.
4. Indica qué documentos debe cargar el usuario en `01-entradas/` para empezar.
