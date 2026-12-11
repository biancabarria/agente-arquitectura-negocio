---
name: analizar-documentacion-funcional
description: "Primer paso de toda iniciativa. Lee el documento funcional (y HU de Jira, transcripciones, correos) y emite un informe de calidad con veredicto ACEPTABLE / NO ACEPTABLE: si hay información suficiente para construir las 4 vistas ArchiMate y el mapeo BIAN 13.0 de Service Domains y operaciones. Si no lo es, prepara las preguntas para la reunión con el equipo de la iniciativa."
---

# Skill: Informe de calidad de la documentación funcional

**Objetivo**: decidir si la documentación de la iniciativa permite construir las **4 vistas** (Motivación, Acciones Estratégicas, Capacidades, Realización de Capacidades) y el **mapeo BIAN 13.0** (Service Domains y service operations). Si no lo permite, preparar lo que hay que preguntar al equipo de la iniciativa para poder avanzar.

No evalúa la solución ni propone arquitectura: solo dice si la información basta y qué falta.

**Roles del panel**: Arquitecto de Negocio (líder) y `revisor-evidencias`. `experto-bian` puede validar la dimensión 9.

## Entradas

- Iniciativa: `iniciativas/<ID>/`.
- Documentos a analizar: por defecto todo `01-entradas/`; el usuario puede acotar.
- Modo: `inicial` (primera vez) o `actualizar` (tras la reunión, con nuevas transcripciones o versiones). En `actualizar`, parte del informe anterior y cierra las `PRE-xx` respondidas.

| Fuente | Carpeta | Formato | Cómo tratarla |
|---|---|---|---|
| Documento funcional (DF) | `documento-funcional/` | PDF o Word, **plantilla estándar de la organización** | **Fuente principal y artefacto consolidador**. Se revisa por apartados según el criterio de calidad. Si solo hay `.docx`, pide la copia en PDF antes de continuar. |
| Historias de usuario | `historias-usuario/` | Export de Jira en PDF, normalmente una épica por fichero con fecha en el nombre | Fuente primaria. Cita `[E-xx US-n, pág.]` (clave Jira si figura). Usa el export más reciente de cada épica y anota en el inventario a cuál sustituye. Revisa en cada épica su propio «fuera de alcance»: suele contradecir alguna historia. |
| Transcripciones de reuniones | `transcripciones/` | Texto, Word o PDF | Fuente secundaria: lo dicho no está aprobado. Cita `[fichero § mm:ss]`. Lo que solo aparece aquí es como máximo confianza Media. Cita a quien interviene por su rol, no por su nombre. |
| Correos y actas | `actas-y-correos/` | PDF, `.eml`, `.md` | Poco frecuentes. Primarios si confirman o deciden algo. |
| Análisis de terceros | `analisis-terceros/` | Cualquiera | Trabajo de otra persona (p. ej. un compañero de AN). **Solo contraste**: nunca es evidencia de negocio; cada afirmación que se use vuelve a su fuente original. |

## Procedimiento

**Criterio de referencia obligatorio**: `conocimiento/estandares-corporativos/criterios-validacion/criterios-calidad-df.md` (Criterios de Calidad para el DF de Arquitectura de Negocios). Léelo siempre antes de empezar: define los apartados del DF, su criticidad y qué debe contener cada uno. Si está «Pendiente de cargar», usa las dimensiones genéricas de esta skill y avísalo en el informe como gap interno.

### 1. Inventario y versión del DF
Rellena `02-analisis/inventario-evidencias.md`: fichero, tipo, peso, versión, fecha, autor/área si consta, estado y si sustituye a otra versión.

Según los principios de versionado del criterio (§4):
- Analiza la **única versión oficial vigente** del DF. Si hay varias, usa la última aprobada e indícalo; si solo hay una copia de trabajo o borrador, dilo en el informe y reduce la confianza.
- Si la información de un apartado solo aparece en HU, transcripciones o correos y no en el DF, **el apartado cuenta como no cubierto en el DF**: el DF es el artefacto consolidador. Puedes usar esa información para las vistas con confianza Media, y se pide incorporarla al DF.

### 2. Revisión por apartado del DF
Localiza en el DF cada apartado del criterio (§2) y valóralo con el checklist de contenido (§3):

- `Completo`: cubre todos los puntos de su checklist.
- `Parcial`: cubre parte; indica qué puntos faltan.
- `Ausente`: no existe, está vacío o solo tiene texto de plantilla.
- `No aplica`: el apartado no tiene sentido para esta iniciativa (p. ej. batch en una iniciativa solo online). Justifícalo con evidencia; si no hay evidencia, es `Ausente`.

Reglas específicas:
- **1.1 Situación Actual** no debe anticipar la solución; si la mezcla con el To-Be, es `Parcial` y se indica.
- **1.3 Alcance y Objetivos** sin criterios para considerar cumplidos los objetivos es `Parcial` (afecta a la redacción de Goals y Requirements de la V1).
- **3.2 Requisitos funcionales**: revisa **cada requisito** contra los 5 elementos (código y nombre, contexto, entradas, reglas/validaciones, salida/excepción). Resume en tabla y destaca solo los que fallan.
- **2.2.1 / 2.2.2 (Media)**: si la iniciativa es compleja (varios procesos, varios actores o canales), trátalos como imprescindibles, tal como indica el criterio para 2.2.
- **5 Actores**: registra los actores funcionales; recuerda que un actor no es automáticamente stakeholder (regla de stakeholders de `CLAUDE.md`).
- Los diagramas del DF (2.2.1, 2.2.2, 4) se leen como evidencia: describe lo que muestran y cítalos por apartado y página.
- **Marco normativo implícito**: si el dominio de la iniciativa está regulado (p. ej. productos financieros, datos personales, sanidad) y el DF no lo menciona en 2.3 Restricciones, anótalo como mejora y revisa `conocimiento/referencias-externas/consultas-web.md`: sirve para **formular mejor las preguntas** (qué documentos, qué comprobaciones, qué consentimientos), nunca para dar por hecho que la norma aplica a la iniciativa. Recuerda que lo normativo no es stakeholder.

### 3. Coherencia del DF
Aplica las pautas generales del criterio (§5):
- Coherencia entre **procesos, actores, flujos y requisitos** (un actor del flujo que no aparece en 5 Actores, un requisito que no pertenece a ningún proceso, un proceso sin requisitos…).
- Trazabilidad entre **Situación Actual → Situación Deseada → Explicación funcional**.
- Lenguaje de negocio y funcional (no técnico).

### 4. Veredicto

**Regla del equipo (no estricta)**: un apartado `Parcial`, aunque sea de criticidad Alta, no hace por sí solo NO ACEPTABLE el DF. Lo que decide es si la información que falta es **crucial** para construir las vistas o el mapeo BIAN.

**Siempre se indica todo lo que falta**, decida o no el veredicto. Cada carencia se clasifica en uno de dos tipos:

| Tipo | Cuándo | Qué se hace |
|---|---|---|
| **Crucial — solicitar a negocio** | Sin esa información no se puede construir algún entregable (V1–V4 o mapeo BIAN), o habría que inventar un elemento ([SNP]). | Se pide al equipo de negocio de la iniciativa: `PRE-xx` en `preguntas-reunion.md`, con prioridad Alta. |
| **Mejora de la documentación** | El entregable se puede construir, pero el DF no cumple del todo el criterio de calidad (falta un criterio de cumplimiento, mezcla As-Is y To-Be, lenguaje técnico…), o hay una duda que conviene aclarar. | Se anota en el informe como mejora recomendada para la siguiente versión del DF. Si afecta a la confianza de una vista, también se registra como `PRE-xx` de prioridad Media o Baja. |

**Prioridad de las preguntas (`PRE-xx`)** — criterio del equipo:
- **Alta** solo si **impide mapear en BIAN o cambia las vistas 3 y 4**: qué Service Domains intervienen, si son T o E, qué hace el banco y qué el tercero (qué datos dan los sistemas del banco y de qué se encarga el tercero), o qué API expone el banco.
- **Media**: cambia el contenido de una operación o servicio, pero no el dominio; o es una decisión que conviene cerrar antes de entregar a Soluciones.
- **Baja**: solo afecta a las vistas 1 y 2, a la calidad del DF o al detalle de la solución (listas de segmentos, reglas batch, monitorización…). Se registra, pero no se lleva como imprescindible a la reunión.
- En la lista para negocio, las preguntas van **ordenadas por ese impacto**. No se pregunta lo que no cambia el mapeo.

Veredicto:
- **ACEPTABLE**: no hay ninguna carencia **crucial**. Se pueden empezar las vistas, aunque haya mejoras de documentación pendientes, que se listan igualmente.
- **NO ACEPTABLE**: hay al menos una carencia **crucial**, sea por un apartado `Ausente` o por uno `Parcial`. Hay que pedir a negocio lo que falta (reunión o solicitud de mejora del DF).
- Los apartados de criticidad **Baja** nunca son cruciales; sus carencias van como mejoras.

Indica además, para cada entregable (V1, V2, V3, V4, BIAN), si se puede construir ya (`Sí` · `Con reservas` · `No`), usando la columna "Entregable del repo" del criterio. Un NO ACEPTABLE global no impide empezar la V1 si sus apartados están completos: indícalo como opción.

### 5. Historias de usuario (si hay export de Jira)
Fuente complementaria del DF. Por cada HU: formato rol–necesidad–beneficio, criterios de aceptación verificables, rol de negocio real (no sistema), trazabilidad a un requisito 3.2 o a un proceso 2.2. Resume en tabla y destaca solo las que fallan, y las HU que describen funcionalidad que **no está en el DF**.

### 6. Ambigüedades y contradicciones
- `❓ AMBIGÜEDAD`: términos indefinidos o usados con varios significados ("cliente", "alta", "operación"), cuantificadores vagos ("rápido", "en tiempo real").
- `⚠️ CONTRADICCIÓN`: entre apartados del DF, versiones, HU, transcripciones y DF. Muestra ambas citas.

### 7. Temas a aclarar con negocio

Es una de las partes más importantes del análisis: decir con claridad **qué no nos está quedando claro** y **por qué**. Se hace en dos pasos, en el mismo documento.

**Paso A — Evaluación interna como Arquitecto de Negocio** (Parte A del documento). Agrupa las carencias, ambigüedades y contradicciones en **temas** (`T-01`, `T-02`…), no en una lista por apartado. Para cada tema responde, en frases completas:

| Campo | Qué escribir |
|---|---|
| Qué no está claro | Lo que no sabemos o no encaja, en una o dos frases. |
| Dónde se menciona | **Cada fuente donde aparece el tema**, con apartado, página o línea y una cita literal breve. Si no aparece en ninguna fuente, dilo expresamente. |
| Qué falta | Lo concreto que tendría que existir y no está. |
| Por qué lo necesitamos | Qué elemento de qué vista depende de ello y qué riesgo tiene suponerlo. |
| Mientras tanto | La hipótesis o decisión provisional con la que se avanza, con su confianza; o que no se puede avanzar. |
| Pregunta registrada | La `PRE-xx` en `02-analisis/preguntas-abiertas.md`. |

Abre la Parte A con una tabla resumen (tema, tipo, entregable afectado, PRE) y una conclusión de 1–2 frases. Añade lo ya aclarado pendiente de pasar al DF y los gaps internos de AN.

**Paso B — Resumen para negocio** (Parte B del documento). Un texto breve, listo para enviar, a partir de la Parte A:
- Agrupado en: **Necesario para avanzar** (cruciales), **Para completar el Diseño Funcional** (mejoras), **Para confirmar** (contradicciones, mostrando las dos versiones) y **Ya acordado** (pedir que se incorpore al DF).
- Cada punto: la pregunta en una frase, por qué la pedimos en una frase y qué rol puede responder. La `PRE-xx` solo entre paréntesis al final.
- **Lenguaje de negocio**: sin términos de ArchiMate (driver, goal, stakeholder, requirement), sin abreviaturas internas (V1, AN, SNP) y sin citas largas.
- Como máximo unas 10 preguntas; si hay más, prioriza y deja el resto en la Parte A.

Reglas comunes:
- Cada tema genera o actualiza una `PRE-xx` en `02-analisis/preguntas-abiertas.md`. Usa la narrativa del criterio (§3) para formularla e indica el apartado del DF que debería recoger la respuesta.
- **Solo se pregunta al equipo de la iniciativa lo que es de la iniciativa** y es relevante para las vistas o BIAN. No se pregunta lo que es interés general ni lo que no cambia ninguna vista.
- Los gaps de **nuestro conocimiento corporativo** (mapa de capacidades vacío, landscape BIAN no cargado) **no van a la Parte B**: se registran en la Parte A y en el informe como "gap interno".
- Formula cada pregunta de forma concreta y respondible.
- **Preguntas a negocio pensadas desde la solución** (criterio del equipo). Cada pregunta de la lista para negocio tiene tres partes:
  1. **Lo que nos han contado**: los hechos de las fuentes sobre ese punto, con su cita (DF, épicas, correos, respuestas anteriores), y lo que solo es interpretación de alguien.
  2. **Lo que preguntamos**: las alternativas concretas, como (a), (b), (c), no una pregunta abierta.
  3. **Qué cambia según la respuesta**: si es una llamada interna o hay que enviar información al tercero o darle un servicio nuevo; qué se reutiliza y qué hay que crear.
  - Ejemplo: «¿La acción final la ejecuta la pantalla del proveedor o la nuestra? Si el proveedor solo nos devuelve el resultado, la comprobación es una llamada interna; si necesita el dato antes, hay que enviárselo o darle un servicio nuevo».
  - Se prioriza lo que decide **quién hace qué entre el banco y el tercero** y **qué se construye nuevo**. Un dato que no cambia ninguna de esas dos cosas no va a negocio.

## Salida (máximo 2 documentos)

1. `02-analisis/informe-calidad.md` con la plantilla `.claude/skills/analizar-documentacion-funcional/plantillas/plantilla-informe-calidad.md`.
2. Si hay temas que aclarar con negocio: `02-analisis/preguntas-reunion.md` ("Temas a aclarar con negocio"), con la plantilla `.claude/skills/analizar-documentacion-funcional/plantillas/plantilla-preguntas-reunion.md`: Parte A (evaluación interna de AN) y Parte B (resumen para negocio). Ver paso 7.

Actualiza también `inventario-evidencias.md`, `preguntas-abiertas.md` y el estado en `00-ficha-iniciativa.md`. No dupliques hallazgos ya registrados: referencia su ID. Sin diagramas.

Al terminar, regenera el HTML con `python scripts/generar-html.py iniciativas/<ID>-<nombre>` (todos los HTML quedan en `02-analisis/html/`) e indica la ruta de `02-analisis/html/index.html`.

## Después de la reunión

La transcripción de la reunión se guarda en `01-entradas/transcripciones/` y se vuelve a ejecutar esta skill en modo `actualizar`. Las respuestas cierran sus `PRE-xx` y el veredicto se recalcula.
