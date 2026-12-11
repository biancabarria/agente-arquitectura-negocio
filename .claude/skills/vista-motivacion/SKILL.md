---
name: vista-motivacion
description: "Construye, revisa o actualiza la Vista de Motivación (DABA, DA 2.1.1) de una iniciativa a partir del documento funcional: stakeholders, drivers, goals y requirements con sus relaciones association, influence (+/−) y realization."
---

# Skill: Vista 1 — Motivación

**Pregunta**: ¿por qué hacemos esto y para quién?

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §3 (metamodelo) y §5 (Vista de Motivación). Prevalece sobre cualquier otra indicación.
**Ejemplo de referencia**: el DA de referencia de `conocimiento/estandares-corporativos/ejemplos-entregables/` (si se ha cargado) §2.1.1.

Sigue también `.claude/skills/_vistas-comun/procedimiento-comun.md` y aplica los criterios del equipo de AN (`.claude/skills/_vistas-comun/criterios-equipo-an.md`).

**Roles**: Arquitecto de Negocio (líder), `modelador-archimate`, `revisor-evidencias`.

## Elementos, nomenclatura y de dónde salen en el DF

| Elemento | ID | Cantidad orientativa | Nomenclatura (guía DABA) | Apartados del DF |
|---|---|---|---|---|
| Stakeholder | STK | ≈ 3 | Sustantivo: rol o entidad organizativa. Sin nombres propios ni sistemas. Si se sabe que ya existe en la herramienta, **se reutiliza** con su nombre literal; si no, se propone uno nuevo marcado «Nuevo (propuesta)»; lo normativo no es stakeholder | 1.1 Situación Actual (a quién afecta), 5 Actores, ficha (departamento, peticionario) |
| Driver | DRV | 3 a 5 | Sustantivo abstracto **neutro**, sin juicio ni métrica, coherente con el signo de la influencia. Una necesidad es un requirement; un requisito contractual ya cerrado no es driver | 1.1 Situación Actual (problema, contexto, impacto) |
| Goal | GOL | 3 a 5 | Verbo en infinitivo + resultado, **sin cifras**. Expresa valor, no una secuencia de procesos | 1.3 Alcance y Objetivos Detallados |
| Requirement | REQ | 3 a 5 | "Se requiere…" / "Se necesita…" / "El sistema debe…". **Lenguaje de negocio, no técnico.** El qué, no el cómo. Testable y verificable. **Pocos e integrales**; sin canales ni "con firma" (van a los CoA) | 1.3 (entregas de valor), 2.2 Funcionalidad, 3.2 Requisitos funcionales |

No se usan otros elementos de motivación (Assessment, Outcome, Principle, Constraint). Las restricciones del DF (2.3) y los criterios de cumplimiento (1.3) informan la redacción de Goals y Requirements, pero no se modelan como elementos propios.

## Relaciones (solo estas)

| De → A | Relación |
|---|---|
| Stakeholder → Driver | association |
| Driver → Goal | influence (+ / −) |
| Requirement → Goal | realization |

## Pasos

1. **Stakeholders**: roles o áreas impactadas o beneficiadas por la solución. Regla de stakeholders de `CLAUDE.md`: ni sistemas ni equipos de proyecto.
2. **Drivers**: factores que motivan el cambio según el As-Is. Redáctalos de forma neutra ("Mejora de la gestión financiera diaria del cliente", no "Mala gestión…"). Asócialos con los stakeholders a los que preocupan.
3. **Goals**: resultado deseado según 1.3. Enlázalos con el driver que los motiva y el signo de la influencia.
4. **Papeles y desenlace**: deja claro quién hace efectivo el resultado (p. ej. el banco prepara y el cliente activa y firma) y qué pasa si queda pendiente, si la evidencia lo recoge.
5. **Requirements**: abstrae las entregas de valor del alcance y los requisitos funcionales en necesidades de alto nivel (no copies requisitos 3.2 ni HU uno a uno). Enlázalos con el goal que realizan.
6. **Huérfanos**: todo stakeholder con al menos un driver; todo driver con al menos un goal; todo goal con al menos un requirement. Si no, `🔍`.

Si las cantidades se desvían mucho de las orientativas, justifícalo por el tamaño de la iniciativa.

## Salida

- `03-vistas/01-motivacion/01-vista-motivacion.md`. Título: `01 - [ID] - [Nombre iniciativa] - Vista de Motivación`.
- Sin diagrama, con `plantilla-vista.md`: "Lo esencial"; una tabla por franja (Stakeholders → Drivers → Goals → Requirements) con **nombre, descripción de una frase y relaciones**; tabla de relaciones con el signo de cada influencia y la convención de dibujo (punta en el Driver en la herramienta); y lectura de las relaciones en viñetas.
- Siguiente vista: `vista-acciones-estrategicas`.
