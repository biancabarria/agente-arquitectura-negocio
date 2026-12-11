# Procedimiento común de las cuatro vistas ArchiMate

Lo aplican las skills `vista-motivacion`, `vista-acciones-estrategicas`, `vista-capacidades` y `vista-realizacion-capacidades`. Cada skill añade sus elementos, relaciones y reglas propias.

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md`. Su metamodelo (§3) fija los únicos elementos y relaciones permitidos; si está «Pendiente de cargar», aplica las reglas de la skill de la vista y señálalo como gap interno. Cuando está cargada, prevalece sobre `guia-archimate.md` y sobre las convenciones del ejemplo.

**Criterios del equipo de AN**: `.claude/skills/_vistas-comun/criterios-equipo-an.md`. Son las correcciones que el equipo ha hecho a las propuestas del agente: léelos **antes de proponer** y aplícalos. En la nomenclatura de las etapas del value stream prevalecen sobre la guía DABA.

## Cadena de vistas

```
1 Motivación ──► 2 Acciones Estratégicas ──► 3 Capacidades ──► 4 Realización
 (por qué)          (qué haremos)             (qué habilidad)    (cómo se realiza)
```

Cada vista reutiliza los IDs de la anterior (`trazabilidad.md`). Si se pide una vista sin que exista la anterior, constrúyela solo con la evidencia directa y marca `🔍 GAP DE EVIDENCIA` en los vínculos que dependerían de la vista previa.

### La vista anterior es un input fijo

- Los elementos que llegan de la vista anterior (Goals y Requirements en la V2; Value Stream y etapas en la V3; Service Domains en la V4) **están ya analizados y validados: no se modifican**. Si al construir la vista detectas que alguno está mal, no lo cambies: indícalo como observación y propón actualizar la vista anterior.
- **Versión validada**: si el equipo ajustó la vista anterior a mano (p. ej. en la herramienta de modelado), guarda la captura o el export validado en la carpeta de esa vista (`03-vistas/<NN-vista>/validada.png` o `.pdf`). Ese fichero **prevalece** sobre el Markdown generado por el agente: léelo primero y, si difieren, sincroniza el Markdown con él antes de seguir.

### Terminología

En el equipo se usan dos formas de nombrar lo mismo; el agente usa la de la guía DABA:

| Guía DABA (se usa) | También llamado |
|---|---|
| Value Stream | Value Flow, flujo de valor |
| Etapa (nested value stream) | Value Stream |

## Entradas

- **Iniciativa** (obligatoria): `iniciativas/<ID>/`.
- **Modo**: `construir` (desde la documentación), `revisar` (una vista ya existente en `03-vistas/`), `actualizar` (vista existente + documentación nueva).
- **Formato**: Markdown con tablas, **sin diagramas**.

## Condición de entrada

Antes de construir, lee `02-analisis/informe-calidad.md`:

- **No existe o está sin ejecutar** → indícalo y propón ejecutar antes `/analizar-documentacion`.
- **NO ACEPTABLE** y la tabla "¿Qué se puede construir ya?" dice `No` para esta vista → no la construyas; indica qué `PRE-xx` deben resolverse en la reunión. Solo continúa si el usuario lo pide expresamente, y entonces marca la vista como `BORRADOR CONDICIONADO` con los gaps visibles.
- **ACEPTABLE**, o `Sí` / `Con reservas` para esta vista → continúa; las reservas se arrastran como `🔍`.

## Pasos

1. **Inventario**: fuentes leídas de `01-entradas/` y `conocimiento/`, con versión y fecha. Usa el veredicto de `informe-calidad.md` para esta vista y sus `PRE-xx`; no repitas el análisis.
2. **Extracción**: para cada elemento candidato, fuente exacta y clasificación [H]/[I]. Lo que sería [SNP] va a `preguntas-abiertas.md`, no a la vista.
3. **Modelado**: usa solo los elementos y relaciones del metamodelo DABA. **Reutiliza, no dupliques**: los elementos que vienen de la vista anterior conservan su ID y nombre exactos.
4. **Contraste corporativo**: compara con `conocimiento/estandares-corporativos/` (ejemplos de entregables, catálogos si están cargados). Señala `♻️`. Los Service Domains y Service Operations de BIAN nunca se inventan: si no están en BIAN v13, "solicitar alta en el catálogo".
5. **Revisión** (modo revisar/actualizar): clasifica cada elemento de la vista previa como `Correcto`, `Corregir tipo`, `Corregir relación`, `Sin evidencia` o `Falta en la vista`.
6. **Autocontrol**: cantidades orientativas, nomenclatura de la guía DABA y criterios del equipo de AN, **sin elementos huérfanos**, checklist del subagente `modelador-archimate` (puedes delegarle la verificación) y regla de stakeholders de `CLAUDE.md`.
7. **Salida**: un único Markdown `iniciativas/<ID>/03-vistas/<NN-vista>/<NN>-vista-<nombre>.md` titulado `0N - [ID] - [Nombre iniciativa] - Vista de …` (convención DABA) con `.claude/skills/_vistas-comun/plantilla-vista.md` (sin diagrama: catálogo de elementos y tabla de relaciones). Actualiza `trazabilidad.md`, `preguntas-abiertas.md` y el estado del entregable en `00-ficha-iniciativa.md`. **Además, muestra en la respuesta del chat la tabla principal de la vista** para revisarla sin abrir el fichero. Por último, regenera el HTML con `python scripts/generar-html.py iniciativas/<ID>-<nombre>` (todos los HTML quedan en `02-analisis/html/`) y enlaza en la respuesta el HTML de la vista y `02-analisis/html/index.html`.

Reglas de contenido de todas las vistas:
- Cada elemento lleva **nombre, descripción de una frase y su relación con el elemento que lo origina**; después de las tablas, una **lectura de las relaciones** en viñetas cortas, una por tramo de la cadena. Solo los elementos **estrictamente necesarios**: no añadas por completitud.
- **Fácil de leer** (sección "Redacción" de los criterios del equipo): empieza por "Lo esencial"; tablas de 5–6 columnas como mucho, con fuente, clasificación y confianza juntas en "Evidencia"; detalle en los hallazgos; fuentes, revisión anterior y autocontrol en "Anexos".
- **Distingue lo validado de lo propuesto**: columna "Estado" (`En la herramienta` / **Propuesta**) cuando el equipo ya haya modelado la vista.
- El historial de cambios no va al principio: lo resume una viñeta de "Lo esencial" y el detalle va en el anexo de revisión.
- **Entregables que dependen de esta vista**: si cambias la V3 o la V4 y ya existe `04-mapeo-bian/mapeo-bian.md`, marca en `00-ficha-iniciativa.md` que el mapeo está **desactualizado** frente a la versión nueva y propón regenerarlo como siguiente paso. Lo mismo para una vista posterior que reutilice elementos que has cambiado.

## Cierre obligatorio

1. Resumen de elementos por tipo y clasificación ([H]/[I]).
2. Contradicciones y gaps detectados.
3. Decisiones requeridas.
4. Preguntas añadidas a `preguntas-abiertas.md`.
5. Siguiente vista recomendada.
