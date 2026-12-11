# Guía de trabajo ArchiMate 3.2

> **Para las vistas de AN prevalece el metamodelo DABA** (`conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §3): solo Stakeholder, Driver, Goal, Requirement, Course of Action, Value Stream, Service Domain y Service Operation, con sus relaciones. Esta guía es solo un resumen general de ArchiMate 3.2 para consultar conceptos.

## 1. Elementos por vista

| Vista | Capa / aspecto | Elementos |
|---|---|---|
| 1 Motivación | Motivación | Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint, Meaning, Value |
| 2 Acciones Estratégicas | Estrategia + Motivación | Course of Action, Capability, Resource, Value Stream, Goal, Outcome |
| 3 Capacidades | Estrategia | Capability (jerarquía por composition/aggregation), Value Stream, Resource |
| 4 Realización de Capacidades | Estrategia + Negocio + Aplicación | Capability, Business Process/Function/Event, Business Service, Business Role/Actor, Business Object, Application Component/Service/Interface, Data Object |

## 2. Distinciones que más se confunden

| No confundir | Diferencia |
|---|---|
| Goal vs Outcome | Goal = intención cualitativa; Outcome = resultado final, idealmente medible. |
| Requirement vs Constraint | Requirement = lo que la solución debe cumplir; Constraint = limitación al diseño o a la implantación. |
| Driver vs Assessment | Driver = factor que motiva el cambio; Assessment = resultado del análisis de ese factor. |
| Capability vs Business Function | Capability = qué puede hacer la organización (estable, visión estratégica); Function = agrupación de comportamiento interno según una competencia, recursos o conocimiento. |
| Capability vs Course of Action | Capability = habilidad; Course of Action = enfoque o plan para usar capacidades y recursos y lograr un objetivo. |
| Stakeholder vs Business Actor | Stakeholder = interés en el resultado (motivación); Actor = entidad que realiza comportamiento. Un sistema nunca es stakeholder. |

## 3. Relaciones de uso habitual

| Origen | Relación | Destino | Vista |
|---|---|---|---|
| Stakeholder | association | Driver, Goal | 1 |
| Driver | association / influence | Assessment | 1 |
| Assessment | influence | Goal | 1 |
| Outcome | realization | Goal | 1 |
| Principle, Requirement | realization | Outcome, Goal | 1 |
| Requirement | aggregation | Requirement | 1 |
| Motivación | influence (+/−) | Motivación | 1 |
| Course of Action | realization | Outcome, Goal | 2 |
| Resource | assignment | Capability | 2–3 |
| Capability | serving | Value Stream | 2–3 |
| Capability | composition / aggregation | Capability | 3 |
| Capability | realization | Requirement, Outcome | 2–3 |
| Business Process / Function | realization | Capability | 4 |
| Application Component | realization | Capability, Application Service | 4 |
| Application Service | serving | Business Process, Business Role | 4 |
| Business Role | assignment | Business Process / Function | 4 |
| Business Process | access | Business Object | 4 |
| Data Object | realization | Business Object | 4 |

Para Course of Action ↔ Capability y otras combinaciones de estrategia, verifica la relación permitida en la especificación o la herramienta; si no hay certeza, usa `association` y márcala con `❓`.

## 4. Viewpoints de referencia

- Motivación: *Motivation*, *Goal Realization*, *Requirements Realization*, *Stakeholder*.
- Acciones estratégicas: *Strategy*.
- Capacidades: *Capability Map* (etapas del Value Stream servidas por Service Domains «Service Domain»).
- Realización: Service Domains con sus Service Operations (composición).

