# Iniciativas

Una carpeta por iniciativa o proyecto analizado por el agente. **Nunca trabajes directamente en `_plantilla/`.**

## Crear una iniciativa

```powershell
./scripts/nueva-iniciativa.ps1 -Id INI-0001 -Nombre "Divisa no euro"
```

o, desde el chat, `/nueva-iniciativa`.

Convención de nombre: `INI-NNNN-nombre-corto`.

## Estructura de cada iniciativa

```text
INI-NNNN-nombre/
├── 00-ficha-iniciativa.md        # Identificación, alcance, participantes y estado de entregables
├── 01-entradas/                  # EVIDENCIA (no se edita; se versiona)
│   ├── documento-funcional/
│   ├── historias-usuario/
│   ├── transcripciones/
│   └── actas-y-correos/
├── 02-analisis/
│   ├── inventario-evidencias.md  # Qué fuentes hay, versión y estado
│   ├── informe-calidad.md        # Veredicto ACEPTABLE / NO ACEPTABLE y suficiencia por dimensión
│   ├── preguntas-reunion.md      # Solo si falta información: preguntas para el equipo de la iniciativa
│   └── preguntas-abiertas.md     # Registro único de PRE-xx
├── 03-vistas/                    # Un Markdown por vista, sin diagramas
│   ├── 01-motivacion/
│   ├── 02-acciones-estrategicas/
│   ├── 03-capacidades/
│   └── 04-realizacion-capacidades/
├── 04-mapeo-bian/
│   └── mapeo-bian.md             # Service Domains y service operations de BIAN 13.0
└── trazabilidad.md               # IDs y cadena Driver → … → Service Domain
```

## Ciclo de trabajo

1. Copiar el documento funcional (y, si los hay, el export de Jira y las transcripciones) en `01-entradas/`.
2. `/analizar-documentacion` → `informe-calidad.md` con veredicto **ACEPTABLE / NO ACEPTABLE**.
3. Si es **NO ACEPTABLE**: reunión con el equipo de la iniciativa usando `preguntas-reunion.md`; guardar la transcripción en `01-entradas/transcripciones/` y repetir el paso 2 (modo actualizar).
4. Si es **ACEPTABLE**: `/vista-archimate` para las vistas 1 → 2 → 3 → 4.
5. `/mapeo-bian` → Service Domains y operaciones de BIAN 13.0.
6. Opcional: `/revisar-evidencias` sobre cualquier entregable antes de entregarlo.
