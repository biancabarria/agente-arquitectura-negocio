---
name: preparar-sesion
description: "Prepara el material de una sesión o lo procesa después: presentación de seguimiento al equipo de AN, guion de reunión con negocio, resumen ejecutivo para comité, nota interna para el equipo, o resultado de una sesión ya celebrada (decisiones, criterios del equipo, preguntas cerradas y cambios propuestos a las vistas)."
---

# Skill: Sesiones, presentaciones y resúmenes

**Pregunta**: ¿qué necesita saber, decidir o responder cada audiencia, y qué salió de la sesión?

Esta skill **no crea elementos de arquitectura**: comunica lo que ya está en los entregables y recoge lo que se decide. Los elementos, la evidencia y la clasificación [H]/[I] viven en las vistas; aquí se resumen y se citan.

**Roles**: Arquitecto de Negocio (líder). `revisor-evidencias` antes de un comité (tipos `ejecutivo` y `seguimiento`, si hay tiempo).

## Tipos

| Tipo | Audiencia | Para qué | Salida (en `iniciativas/<ID>/02-analisis/`) |
|---|---|---|---|
| `seguimiento` | Equipo de AN (sesión de seguimiento de DAs) | Qué ha cambiado desde la última sesión y por qué, qué se descartó y qué hay que decidir | `presentacion-equipo-vistas.md` (se versiona; la anterior pasa al anexo de cambios) |
| `negocio` | Equipo de la iniciativa (PM, Operaciones, producto…) | Guion de la reunión: objetivo, orden, preguntas en lenguaje de negocio y qué mostrar | `sesiones/AAAA-MM-DD_guion-<tema>.md` |
| `ejecutivo` | Comité de arquitectura y negocio | La iniciativa en una página: por qué, alcance, qué cambia, estado, decisiones y riesgos | `resumen-ejecutivo.md` (se versiona) |
| `nota-equipo` | Compañeros de Arquitectura que no conocen la iniciativa | Entenderla en 5 minutos y saber qué falta | `nota-equipo.md` (se versiona) |
| `resultado` | El usuario y el agente (después de la sesión) | Qué se decidió, qué criterios nuevos dio el equipo, qué preguntas se cierran y qué cambia en cada vista | `sesiones/AAAA-MM-DD_resultado-<tema>.md` |

Si no se indica el tipo, dedúcelo de la petición («preparar la reunión con negocio» → `negocio`; «qué salió de la sesión», con transcripción nueva → `resultado`). Si hay duda entre dos, pregunta.

## Entradas

- Iniciativa: `iniciativas/<ID>/`.
- **Antes de la sesión**: ficha, vistas de `03-vistas/`, `preguntas-abiertas.md`, `preguntas-reunion.md`, `trazabilidad.md` y la versión anterior del mismo material, si existe (para decir **qué ha cambiado desde entonces**).
- **Después de la sesión** (`resultado`): la transcripción, el acta o el aporte del usuario en `01-entradas/`. Si el usuario lo cuenta en el chat, guárdalo antes como `01-entradas/actas-y-correos/AAAA-MM-DD_aporte-usuario_<tema>.md` (`CLAUDE.md`).

## Reglas comunes

1. **Una audiencia, un documento.** Escribe para quien lo va a leer o escuchar, no para el usuario. Empieza el documento con una línea «**Para**: …» y otra con el objetivo.
2. **Lo esencial primero** (3–5 viñetas): quien solo lea eso sabe qué se propone y qué tiene que decidir o responder.
3. **Solo lo que existe**: todo dato sale de un entregable o de una fuente citada. No adelantes elementos que no están en las vistas ni conclusiones que no se han tomado.
4. **Decisiones con recomendación y alternativa**, decidibles en una línea, con su `PRE-xx`. Ordenadas por vista y, dentro, por impacto.
5. **Preguntas por destinatario**: las internas de AN van al equipo de AN; las de negocio, a negocio. A negocio, **sin jerga** de ArchiMate ni BIAN (driver, goal, stakeholder, Service Domain, CR, V1, SNP) y sin citas largas. Las ya respondidas no se repiten: se citan como «ya acordado» o van al anexo.
6. **Antes de preguntar, revisa**: actas, correos, aportes y sesiones de AN pueden haber respondido ya la duda. Si es así, se presenta como «confirmar», no como pregunta abierta.
7. **Qué se descartó y por qué**: en `seguimiento` y `resultado`, las alternativas valoradas y el motivo, para que el equipo no reabra lo cerrado sin un dato nuevo.
8. **Formato** (`CLAUDE.md` §6): Markdown sin diagramas, tablas de 5–6 columnas como mucho, frases cortas; glosario, fuentes y cambios respecto a la versión anterior en «Anexos». Lenguaje apto para comité.
9. **Breve**: `ejecutivo` cabe en una página (≈ 70 líneas); `negocio`, en lo que dura la reunión (máximo ~10 preguntas; el resto, al anexo); `seguimiento` y `nota-equipo`, lo necesario y nada más.

## Pasos por tipo

### `seguimiento`
1. Compara las vistas actuales con las de la presentación anterior (o con su anexo de revisión) y lista **qué ha pasado desde entonces** (sesiones, aportes, respuestas de negocio).
2. Por vista: qué cambia y por qué (versión anterior → actual), en tablas cortas.
3. Qué se consideró y se descartó.
4. Decisiones para el equipo de AN (recomendación + alternativa + PRE) y, aparte, lo pendiente con negocio que **no** se decide en la sesión.

### `negocio`
1. Objetivo de la reunión en una frase y orden de los temas (de lo que bloquea una vista a lo que solo mejora el DF).
2. Parte de la Parte B de `preguntas-reunion.md` si está al día; **no la dupliques**: referencia sus preguntas y añade solo lo nuevo. Si está desactualizada, propón actualizarla con `/analizar-documentacion`.
3. Para cada tema: la pregunta en una frase, por qué la pedimos (qué decide), quién puede responder y qué mostrar si ayuda (una tabla del alcance, el calendario de avisos…).
4. Cierre: qué necesitamos por escrito después y para cuándo.

### `ejecutivo`
1. La iniciativa en una frase, por qué se hace, qué entra y qué no, qué cambia (cliente / banco).
2. Estado de los entregables de AN, decisiones requeridas, riesgos (fecha, contradicciones abiertas) y próximo paso.
3. Pasa el documento a `revisor-evidencias` si va a comité.

### `nota-equipo`
La iniciativa en un minuto, alcance, qué cambia en los procesos, cómo está la documentación, qué ha hecho AN, qué tiene que resolver el DA, fechas y riesgos, «para contarlo en 5 minutos» y glosario.

### `resultado`
1. Lee la transcripción o el acta. Es fuente secundaria (`CLAUDE.md` §1): lo que solo aparece ahí es como máximo confianza Media, y si contradice al DF se marca `⚠️ CONTRADICCIÓN`.
2. Extrae, citando la línea:
   - **Decisiones** tomadas y quién las tomó (por rol, no por nombre).
   - **Correcciones del equipo de AN** a una propuesta → añade el criterio general a `.claude/skills/_vistas-comun/criterios-equipo-an.md` con su ejemplo (`CLAUDE.md`, sección Skills).
   - **Respuestas** que cierran o cambian `PRE-xx` → actualiza `preguntas-abiertas.md`.
   - **Dudas nuevas** → nuevas `PRE-xx`, separadas por destinatario.
   - **Acciones** pendientes con su responsable (rol).
3. **Cambios propuestos a cada vista**, en una tabla (vista, elemento, cambio, motivo, cita). **No edites las vistas** en este paso: propón actualizarlas con `/vista-archimate <n> actualizar`, empezando por la primera afectada.
4. Registra la fuente en `inventario-evidencias.md` si aún no está.

## Salida

- El documento del tipo pedido, con `.claude/skills/preparar-sesion/plantillas/plantillas-sesion.md`.
- Actualiza `00-ficha-iniciativa.md` (estado del entregable e historial) y, en `resultado`, `preguntas-abiertas.md`, `criterios-equipo-an.md` e `inventario-evidencias.md`.
- Regenera el HTML con `python scripts/generar-html.py iniciativas/<ID>-<nombre>` y enlaza en la respuesta el HTML del documento (en `02-analisis/html/`) y el índice.
- En la respuesta del chat: las decisiones (o, en `resultado`, los cambios propuestos por vista) en una tabla, y el siguiente paso.
