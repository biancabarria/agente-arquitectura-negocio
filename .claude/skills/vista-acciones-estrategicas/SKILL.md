---
name: vista-acciones-estrategicas
description: "Construye, revisa o actualiza la Vista de Acciones Estratégicas (DABA, DA 2.1.2) de una iniciativa: courses of action que realizan los requirements de la vista de Motivación y un único value stream con sus etapas (máximo 6)."
---

# Skill: Vista 2 — Acciones Estratégicas

**Pregunta**: ¿cómo se plantea resolver la necesidad y qué valor se obtiene, en qué etapas?

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §3 y §6.
**Ejemplo de referencia**: el DA de referencia de `conocimiento/estandares-corporativos/ejemplos-entregables/` (si se ha cargado) §2.1.2.

Sigue también `.claude/skills/_vistas-comun/procedimiento-comun.md` y aplica los criterios del equipo de AN (`.claude/skills/_vistas-comun/criterios-equipo-an.md`).

**Roles**: Arquitecto de Negocio (líder), `modelador-archimate`, `revisor-evidencias`.

## Prerrequisito

Vista 1 (`03-vistas/01-motivacion/`): sus Goals y Requirements se reutilizan **con el mismo ID y nombre**. Si no existe, `🔍` y pregunta si construirla antes.

## Elementos, nomenclatura y de dónde salen en el DF

| Elemento | ID | Cantidad orientativa | Nomenclatura | Apartados del DF |
|---|---|---|---|---|
| Goal, Requirement | GOL, REQ | Los de la vista 1 | — | — |
| Course of Action | CoA | ≈ 3 | Infinitivo + objeto, **más técnico que el requirement** (dónde y cómo: canales, "con firma"): "Habilitar la contratación guiada del producto en los canales digitales" | 1.3 (entregas de valor), 2.1 Perspectiva del producto, 2.2 Funcionalidad |
| Value Stream | VS | **Uno** | **Nominal**, alto nivel, desde el cliente o beneficiario: "Contratación digital del producto" | 2.2.1 Esquema General, 2.12 Journeys |
| Etapa (nested value stream) | VS-01.n | **2–3** (máximo 6 en la guía) | **Nominal**, valor que recibe un beneficiario y que se entiende solo con el nombre: "Elección del producto adecuado". Sin infinitivos ni actividades internas | 2.2.x Procesos, 2.8 Pantallas y navegación, 4 Diagrama de flujos |

## Relaciones (solo estas)

| De → A | Relación |
|---|---|
| Requirement → Goal | realization (como en la vista 1) |
| Course of Action → Requirement | realization |
| Etapa (value stream anidado) → Course of Action | association (a la etapa, no a la cadena completa) |
| Etapa → etapa siguiente | flow |
| Value Stream → etapas | composition |

## Pasos

1. Reutiliza Goals y Requirements de la vista 1.
2. Crea los Courses of Action y relaciona cada uno con los Requirements que realiza. Todo Requirement debe quedar realizado por al menos un CoA. Agrupa por intención estratégica; no conviertas cada épica o requisito en un CoA.
3. Crea **un único Value Stream** con nombre representativo de la iniciativa y **2–3 etapas de valor** (no pasos de proceso), unidas por flow. El flow expresa dependencia de valor, no orden temporal. La última etapa recoge el desenlace para el beneficiario, incluido qué pasa si el resultado queda pendiente cuando la evidencia lo trate. Asocia cada Course of Action con la etapa o etapas donde se materializa.
4. Comprueba que no hay huérfanos y que las etapas cubren todo el alcance (1.3). Nombra las etapas de forma estable: son la base de la vista 3.

## Salida

- `03-vistas/02-acciones-estrategicas/02-vista-acciones-estrategicas.md`. Título: `02 - [ID] - [Nombre iniciativa] - Vista de Acciones Estratégicas`.
- Sin diagrama: Goals y Requirements referenciados por ID, Courses of Action, Value Stream con etapas numeradas y tabla de relaciones.
- Siguiente vista: `vista-capacidades`.
