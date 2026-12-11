# Compass — Business Architecture

Repositorio del agente **Arquitecto de Negocio** para Claude Code.

## Propósito

Las iniciativas del banco llegan con un **documento funcional**. El agente lo analiza como arquitecto de negocio y produce, en Markdown y sin diagramas:

1. **Informe de calidad** de la documentación, con veredicto **ACEPTABLE / NO ACEPTABLE**: ¿hay información suficiente para construir las vistas y el mapeo BIAN?
2. Si no lo es, las **preguntas para la reunión** con el equipo de la iniciativa (solo lo relevante para nuestras vistas).
3. Las **4 vistas ArchiMate**: Motivación, Acciones Estratégicas, Capacidades y Realización de Capacidades.
4. El **mapeo BIAN 13.0**: Service Domains y service operations que aplican a la iniciativa.

No es un repositorio de código. Es una base de contexto organizada **por iniciativa**, con un conocimiento común (estándares corporativos y marcos de referencia) que comparten todas.

## Antes de empezar (plantilla genérica)

Este repositorio es una **plantilla sin datos de iniciativas**. Para montar tu propio agente:

1. **Carga tus estándares** en `conocimiento/estandares-corporativos/`. Cada fichero es una **plantilla de formato** («Pendiente de cargar») que indica qué poner y cómo:
   - `guia-daba/guia-daba-arquitectura-negocio.md` — método de modelado de las vistas (metamodelo, cantidades, nomenclatura, pasos).
   - `criterios-validacion/criterios-calidad-df.md` — criterios de calidad del documento de entrada.
   - `ejemplos-entregables/README.md` — formato para añadir entregables aprobados de referencia.
   - `mapa-capacidades/mapa-capacidades.md` — opcional, mapa de capacidades de la organización.
   Mantén los nombres y la numeración de secciones: las skills los citan. Mientras estén sin cargar, el agente usa las reglas de cada skill y lo avisa como gap interno.
2. **Criterios del equipo**: `.claude/skills/_vistas-comun/criterios-equipo-an.md` empieza vacío y se llena con las correcciones de tu equipo.
3. **Adapta el rol** si tu dominio es otro: `CLAUDE.md` y las skills están orientados a arquitectura de negocio con BIAN 13.0 y ArchiMate 3.2.
4. Las referencias públicas (BIAN 13.0, ArchiMate 3.2) en `conocimiento/referencias-externas/` se pueden usar tal cual.
5. **Confidencialidad**: `.gitignore` excluye `iniciativas/*` salvo la plantilla. No lo quites si el repositorio es público.

Requisitos: [Claude Code](https://claude.com/claude-code), Python 3 (para `scripts/generar-html.py`) y PowerShell (para `scripts/nueva-iniciativa.ps1`, opcional: `/nueva-iniciativa` hace lo mismo).

## Flujo

```text
Documento funcional ─► /analizar-documentacion ─► ACEPTABLE ─► /vista-archimate 1→2→3→4 ─► /mapeo-bian
                                │
                                └─► NO ACEPTABLE ─► preguntas-reunion.md ─► reunión ─► transcripción
                                                    en 01-entradas/ ─► /analizar-documentacion (actualizar)
```

## Estructura

```text
.
├── CLAUDE.md                          # Rol, flujo y reglas comunes (evidencia, confianza, marcadores, IDs)
├── .claude/
│   ├── settings.json                  # Permisos del proyecto (la consulta web pide confirmación)
│   ├── agents/                        # Subagentes especialistas del panel
│   │   ├── experto-bian.md                 # BIAN 13.0
│   │   ├── modelador-archimate.md          # ArchiMate 3.2 y convenciones de las vistas
│   │   └── revisor-evidencias.md           # Control de calidad (solo lectura)
│   ├── skills/
│   │   ├── analizar-documentacion-funcional/  # 1 Informe de calidad + preguntas para reunión
│   │   ├── vista-motivacion/                  # 2 Vista 1 — Motivación
│   │   ├── vista-acciones-estrategicas/       # 3 Vista 2 — Acciones Estratégicas
│   │   ├── vista-capacidades/                 # 4 Vista 3 — Capacidades
│   │   ├── vista-realizacion-capacidades/     # 5 Vista 4 — Realización de Capacidades
│   │   ├── mapeo-bian/                        # 6 Service Domains y operaciones BIAN 13.0
│   │   ├── preparar-sesion/                   # Seguimiento AN, reunión con negocio, resumen ejecutivo,
│   │   │                                      #   nota interna y resultado de una sesión
│   │   └── _vistas-comun/                     # Procedimiento y plantillas comunes de las 4 vistas
│   └── commands/                      # /nueva-iniciativa, /analizar-documentacion,
│                                      #   /vista-archimate, /mapeo-bian, /revisar-evidencias,
│                                      #   /preparar-sesion, /generar-html
├── conocimiento/
│   ├── estandares-corporativos/       # CRITERIO CORPORATIVO: criterios de calidad del DF, DA de referencia
│   └── referencias-externas/          # REFERENCIA: BIAN 13.0, ArchiMate
├── iniciativas/
│   ├── _plantilla/                    # Estructura que se copia para cada iniciativa
│   └── INI-NNNN-nombre/           # Una carpeta por iniciativa (versión HTML de todos los entregables en 02-analisis/html/)
└── scripts/
    ├── nueva-iniciativa.ps1
    └── generar-html.py                # Markdown → HTML local, con índice de entregables
```

## Agente y roles

Al abrir Claude Code en este repositorio, la sesión principal **es** el Arquitecto de Negocio (lo define `CLAUDE.md`, que se carga siempre). Coordina un panel de subagentes, que delega automáticamente o que puedes invocar por nombre (p. ej. *"pide al subagente experto-bian que revise el mapeo de INI-0001"*):

| Rol | Dónde | Aporta |
|---|---|---|
| Arquitecto de Negocio | `CLAUDE.md` (sesión principal) | Lidera el flujo, capacidades, value streams, DDD, API First, eventos, gobierno del dato |
| Experto BIAN 13.0 | subagente `experto-bian` | Service Domains, control records, service operations, anti-patrones |
| Modelador ArchiMate | subagente `modelador-archimate` | Elementos, relaciones y convenciones correctas de cada vista |
| Revisor de Evidencias | subagente `revisor-evidencias` | Hecho / Inferencia / Suposición No Permitida, citas y confianza |

## Cómo se usa

1. **Carga el conocimiento común una vez** (y mantenlo al día):
   - `conocimiento/estandares-corporativos/guia-daba/` — **método oficial** de las vistas (metamodelo DABA).
   - `conocimiento/estandares-corporativos/criterios-validacion/` — criterios de calidad del DF.
   - `conocimiento/estandares-corporativos/ejemplos-entregables/` — DA de referencia (formato de las vistas y de la tabla de dominios).
   - `conocimiento/referencias-externas/bian-v13/BIAN13_SD_Consolidado.md` — 328 Service Domains BIAN v13 con CR, BQ y operaciones (fuente BIAN predominante).
   - Opcional: `conocimiento/estandares-corporativos/mapa-capacidades/` — mapa corporativo de capacidades.
   Sin ese material el agente no inventa: lo marcará como gap interno.
2. **Crea la iniciativa**: `/nueva-iniciativa INI-0001 "Ejemplo"`.
3. **Copia sus documentos** en `iniciativas/<ID>/01-entradas/` (documento funcional en PDF, export de Jira, transcripciones).
4. **Sigue el flujo**:

```text
/analizar-documentacion INI-0001-ejemplo
/vista-archimate INI-0001-ejemplo 1      (luego 2, 3 y 4)
/mapeo-bian INI-0001-ejemplo
```

Si falta algún argumento, el agente lo pregunta. También acepta peticiones libres:

```text
¿El documento funcional de INI-0001 es suficiente para empezar las vistas? Si no, prepárame las preguntas para la reunión.
```

## Reglas clave

- Toda afirmación se etiqueta **[H] Hecho**, **[I] Inferencia** o **[SNP] Suposición No Permitida** (esta última no entra en el modelo: se convierte en pregunta).
- Los sistemas nunca son stakeholders; los participantes del proyecto tampoco, salvo impacto documentado.
- Las referencias externas (BIAN, ArchiMate) nunca se presentan como decisión corporativa.
- `trazabilidad.md` de cada iniciativa es la fuente única de IDs.
- Entregables en Markdown, sin diagramas.

Detalle completo en [CLAUDE.md](CLAUDE.md).

## Requisitos

- **Claude Code** (CLI, extensión de VS Code o app de escritorio), abierto en la raíz del repositorio para que cargue `CLAUDE.md` y `.claude/`.
- PowerShell (Windows) o `pwsh` (macOS/Linux) para `scripts/nueva-iniciativa.ps1`.
- Python 3 (solo biblioteca estándar) para `scripts/generar-html.py`.
- Los PDF se leen directamente; los Word hay que guardarlos también como PDF.
- El agente puede consultar la web solo para información de referencia pública que falte en `conocimiento/` (BIAN, ArchiMate, regulación), nunca con datos de la iniciativa en la consulta. `.claude/settings.json` pide confirmación antes de cada búsqueda o descarga. Reglas en `CLAUDE.md` §7.1. Los ajustes personales van en `.claude/settings.local.json` (no se versiona).
