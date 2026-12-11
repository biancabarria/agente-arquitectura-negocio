---
name: mapeo-bian
description: "Último paso de la iniciativa: genera la tabla de Dominios de Servicio (apartado 2.1.5 del DA) con cada Service Domain BIAN 13.0 y Service Operation que aplica a la iniciativa: descripción BIAN, justificación de uso en la iniciativa y justificación de cada operación."
---

# Skill: Dominios de Servicio BIAN 13.0 (DA 2.1.5)

**Pregunta que responde**: ¿qué Service Domains y Service Operations de BIAN 13.0 aplican a la iniciativa y por qué?

**Roles del panel**: Arquitecto de Negocio (líder), `experto-bian` (puedes delegarle la redacción de descripciones y la verificación), `revisor-evidencias`.

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §4 (paso 3: rellenar la tabla de Dominios de Servicio y recorrer la cadena de trazabilidad para detectar huérfanos), §7 y §8.
**Ejemplo de referencia**: el DA de referencia de `conocimiento/estandares-corporativos/ejemplos-entregables/` (si se ha cargado) §2.1.5. Reproduce su formato de tabla y su estilo de redacción.

## Prerrequisitos

- **Vistas 3 y 4** (`03-vistas/03-capacidades/`, `03-vistas/04-realizacion-capacidades/`): Service Domains y operaciones. Esta skill consolida y justifica; **no identifica dominios nuevos**. Si detectas que falta alguno, vuelve a la vista 3 o 4 y avisa.
- Si faltan las vistas, avisa y pregunta si continuar solo con el DF (confianza menor).
- **`conocimiento/referencias-externas/bian-v13/BIAN13_SD_Consolidado.md`** (fuente predominante, reglas en `bian-v13/README.md`). La columna "Descripción" se redacta en español a partir de la **Role Definition** del SD en ese fichero. No se usa conocimiento propio. Si el SD no figura o el fichero no está cargado, márcala "pendiente de verificar en BIAN13_SD_Consolidado.md".

## Columnas de la tabla

| Columna | Qué escribir | Fuente |
|---|---|---|
| Dominio | Nombre BIAN en inglés + "(v13)" | Vista 3 |
| Descripción | Qué hace el Service Domain **según BIAN**, genérico, sin mencionar la iniciativa. Empieza por verbo en 3.ª persona: "Gestiona…", "Administra…", "Captura…", "Mantiene…" | Referencia BIAN |
| Justificación de uso | Para qué lo usa **esta iniciativa**: qué dato o acción aporta. Empieza por verbo: "Proporciona…", "Gestiona…", "Registra…", "Actúa como dominio central para…" | DF (cita en el detalle) |
| Service Operation | Una por fila, agrupadas bajo su dominio (las celdas de dominio, descripción y justificación de uso se dejan vacías en las filas siguientes del mismo dominio) | Vista 4 |
| Justificación | Qué hace exactamente esa operación en la iniciativa y qué datos recupera, crea o registra. Empieza por verbo: "Recupera…", "Inicia…", "Registra…", "Obtiene…" | DF |

## Orden de los dominios

Sigue el orden de las etapas del Value Stream (el dominio que habilita la primera etapa primero). Dentro de una misma etapa, primero los **Transformados** y después los **Evolucionados**.

## Cadena de trazabilidad

Tras la tabla, recorre la cadena completa Service Operation → Service Domain → etapa → Course of Action → Requirement → Goal → Driver → Stakeholder y lista los **elementos huérfanos** (guía DABA §4, paso 3). Si los hay, indica en qué vista corregirlos.

## Reglas

- Redacción en español, nombres BIAN en inglés. La "Descripción" sigue la Role Definition de `BIAN13_SD_Consolidado.md`.
- Arrastra de la vista 4 las marcas `[OpenAPI]` y `⚠️`. Como no caben en la tabla del DA, van en la tabla de trazabilidad del entregable.
- Arrastra de la vista 4 las marcas `[NO ENCONTRADO EN v14]` y las operaciones sin verificar; no rellenes su columna de operación.
- Cada justificación debe poder trazarse a un apartado del DF (requisito 3.2, proceso, pantalla, batch o comunicación). La cita no va en la tabla del DA, sino en la tabla de trazabilidad del entregable.
- Un mapeo es [H] solo si existe un mapeo corporativo documentado; en otro caso [I] con confianza.
- Pasa el resultado a `revisor-evidencias` antes de cerrar.

## Salida

`04-mapeo-bian/mapeo-bian.md` con la plantilla `.claude/skills/mapeo-bian/plantillas/plantilla-mapeo-bian.md`. Solo Markdown, sin diagramas.

Actualiza `trazabilidad.md` (IDs `SD-xx`), `preguntas-abiertas.md` y el estado en `00-ficha-iniciativa.md`. Por último, regenera el HTML con `python scripts/generar-html.py iniciativas/<ID>-<nombre>` (todos los HTML quedan en `02-analisis/html/`) e indica la ruta de `02-analisis/html/index.html`.
