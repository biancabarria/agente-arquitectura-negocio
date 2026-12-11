---
name: vista-capacidades
description: "Construye, revisa o actualiza la Vista de Capacidades (DABA, DA 2.1.3) de una iniciativa: los Service Domains de BIAN v13 (como capabilities) que habilitan cada etapa del value stream, marcados como transformados o evolucionados."
---

# Skill: Vista 3 — Capacidades

**Pregunta**: ¿qué responsabilidades necesita cada etapa y qué dominio BIAN las cubre?

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §3 y §7.
**Ejemplo de referencia**: el DA de referencia de `conocimiento/estandares-corporativos/ejemplos-entregables/` (si se ha cargado) §2.1.3.

Sigue también `.claude/skills/_vistas-comun/procedimiento-comun.md` y aplica los criterios del equipo de AN (`.claude/skills/_vistas-comun/criterios-equipo-an.md`).

**Roles**: Arquitecto de Negocio (líder), `experto-bian` (puedes delegarle la identificación de dominios), `modelador-archimate`, `revisor-evidencias`.

## Prerrequisitos

- Vista 2 (`03-vistas/02-acciones-estrategicas/`): Value Stream y etapas, reutilizados sin cambios.
- **`conocimiento/referencias-externas/bian-v13/BIAN13_SD_Consolidado.md`**: fuente predominante de nombres, Role Definition y Control Record. Aplica las reglas de uso de `bian-v13/README.md`. Si el fichero no está, cada dominio queda "pendiente de verificar en BIAN13_SD_Consolidado.md" y hay que avisar al usuario.
- Apartados del DF: 2.1 Perspectiva del producto, 2.2 Funcionalidad y procesos 2.2.x, 4 Diagrama de flujos, 3.2 Requisitos funcionales, 2.6 Relación con otras aplicaciones, 2.9 Comunicaciones a cliente, 2.11 Batch, 3.3.7 Convivencia y migración.

## Reglas BIAN (guía DABA §7)

- **BIAN v13** siempre (no v14).
- Cada Service Domain es una **Capability** con el **nombre literal de BIAN en inglés y su versión**: «Current Account (v13)». Sin traducir, sin inventar, **sin capability agrupadora** por encima.
- **Solo los dominios que necesita la iniciativa.**
- Cada dominio se marca como **Transformado** (la tecnología, proceso o dato actual no basta para el nuevo flujo de valor) o **Evolucionado** (mantiene su función; necesita ajustes de conectividad o eficiencia).
- Los Service Domains **no se crean**: si el dominio necesario no está en el catálogo BIAN v13, se indica "solicitar alta en el catálogo".

## Relación (solo esta)

| De → A | Relación |
|---|---|
| Service Domain → etapa del Value Stream | triggering (tabla del metamodelo; ver nota 2 de la guía) |

## Pasos

1. Reutiliza el Value Stream y sus etapas de la vista 2.
2. Para cada etapa, analiza la **necesidad** y la **responsabilidad**: qué función se realiza y qué objeto de negocio se administra (cuenta, adeudo, préstamo, posición del cliente, comunicación, evento…). Cítalo con la evidencia del DF.
3. Identifica el dominio BIAN v13 responsable de ese objeto y función (asset type + functional pattern + control record).
4. Une cada dominio con **cada** etapa que habilita (un dominio puede habilitar varias).
5. Clasifícalo como **Transformado** o **Evolucionado**, justificándolo con el DF: el As-Is (1.1, 2.6, 3.3.7) dice si el dominio ya existe y basta, y el To-Be (2.2, 3.2) dice qué cambia. Si no hay evidencia suficiente, `🔍` y pregunta.
6. **Justifica cada asignación en 2 o 3 líneas como máximo**: por qué ese dominio cubre la responsabilidad que necesita la etapa.
7. **No fuerces asignaciones.** Si una etapa no tiene cobertura exacta en BIAN v13, márcala `SIN COBERTURA EXACTA EN BIAN v13`, explica qué responsabilidad queda sin cubrir y genera una `PRE-xx` para el equipo de AN. Nunca aproximes ni parafrasees un nombre de dominio para cubrir el hueco.
8. Anti-patrones (`guia-bian-v13.md`): dominio = aplicación; dominio "comodín"; mapear por el sistema en lugar de por la responsabilidad.

**Verificación de nombres** (orden de `bian-v13/README.md`):

1. **`BIAN13_SD_Consolidado.md`.** Localiza el SD con Grep y lee solo su sección. Justifica la elección con su **Role Definition** y su **Control Record**. Si hay varios candidatos, compáralos en la justificación. Señala la información `[OpenAPI]` y avisa de los elementos `⚠️`.
2. **portal.bian.org**, solo si el dominio no figura en el fichero, con confirmación del usuario (`CLAUDE.md` §7.1). Anota la fuente, con confianza Media como máximo, y genera una `PRE-xx`.
3. **Sin verificar.** Un nombre que no puedas verificar se marca "no figura en BIAN13_SD_Consolidado.md — revisar con el equipo de AN".

El mapeo es **[I] Inferencia** salvo que exista un mapeo corporativo documentado. Un ejemplo previo con un dominio parecido puede orientar (`♻️`), pero necesita evidencia propia.

## Salida

- `03-vistas/03-capacidades/03-vista-capacidades.md`. Título: `03 - [ID] - [Nombre iniciativa] - Vista de Capacidades`.
- Sin diagrama:
  - Tabla principal: `Etapa del Value Stream → Service Domain (v13) → Justificación (2–3 líneas)`, una fila por par etapa–dominio, incluidas las etapas `SIN COBERTURA EXACTA EN BIAN v13`.
  - Catálogo: `SD | Service Domain (v13) | Control Record | Transformado / Evolucionado | Etapas | Responsabilidad que cubre | Evidencia | Origen BIAN (portal / [OpenAPI] / ⚠️) | Clasif. | Confianza`.
  - **Índice final** de todos los Service Domains usados (lista ordenada), como referencia para la vista 4.
- Siguiente vista: `vista-realizacion-capacidades`.
