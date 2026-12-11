---
name: vista-realizacion-capacidades
description: "Construye, revisa o actualiza la Vista de Realización de Capacidades (DABA, DA 2.1.4) de una iniciativa: las Service Operations de BIAN v13 (action term + control record / behavior qualifier) que necesita el alcance en cada Service Domain. Es la entrada obligatoria de Arquitectura de Soluciones."
---

# Skill: Vista 4 — Realización de Capacidades

**Pregunta**: ¿qué servicios de negocio necesita el alcance?

**Método oficial**: `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` §3 y §8.
**Ejemplo de referencia**: el DA de referencia de `conocimiento/estandares-corporativos/ejemplos-entregables/` (si se ha cargado) §2.1.4.

Sigue también `.claude/skills/_vistas-comun/procedimiento-comun.md` y aplica los criterios del equipo de AN (`.claude/skills/_vistas-comun/criterios-equipo-an.md`).

**Roles**: Arquitecto de Negocio (líder), `experto-bian` (puedes delegarle la identificación de operaciones), `modelador-archimate`, `revisor-evidencias`.

Esta vista es **entrada obligatoria de Arquitectura de Soluciones** (la conecta con APIs, microservicios u operaciones HOST) y la usa la oficina de gobierno de APIs para la pre-catalogación de APIs: la precisión de los nombres importa.

## Prerrequisitos

- Vista 3 (`03-vistas/03-capacidades/`): Service Domains, reutilizados sin cambios.
- **`conocimiento/referencias-externas/bian-v13/BIAN13_SD_Consolidado.md`**: fuente predominante de CR, BQ y Service Operations (agrupadas por CR/BQ), con sus rutas. Aplica las reglas de uso de `bian-v13/README.md`.
- Apartados del DF: 3.2 Requisitos funcionales, 2.2.x Procesos, 4 Diagrama de flujos, 2.8 Pantallas y navegación, 2.9 Comunicaciones a cliente, 2.11 Cadenas batch, 2.12 Journeys, 3.1 Interfaces.

## Elementos

| Elemento | Regla |
|---|---|
| Service Domain | Los de la vista 3, dentro del agrupador «Service Operators (BIAN)» |
| Service Operation (Business Service) | **Action term + Control Record** del dominio y, si aplica, **Behavior Qualifier**. En inglés, literal de BIAN: «Retrieve Current Account» (CR), «Retrieve Charge» (BQ), «Initiate Outbound», «Capture Session» |

Relación: Service Operation → Service Domain, **realization** (la operación se coloca dentro de su dominio).

## Action terms (guía DABA §8)

| Action term | Uso |
|---|---|
| Initiate / Create / Register | Poner en marcha una instancia nueva |
| Update / Control | Modificar (Control cubre activar, suspender, cancelar) |
| Retrieve / Request | Consultar / pedir a un tercero |
| Execute / Provide | Llevar a cabo la tarea / prestar el servicio |
| Evaluate / Capture | Valorar y devolver resultado / registrar una entrada |
| Exchange / Notify / Grant / Terminate | Intercambiar / informar / conceder / cerrar |

## Pasos

1. Coloca los Service Domains de la vista 3.
2. Para cada dominio, identifica en el DF las **acciones que necesita el alcance** (consultar, crear, actualizar, controlar, registrar, notificar…): requisitos 3.2, pasos de proceso, pantallas, batch, comunicaciones.
3. Elige el action term y el **nivel**: el Control Record completo (CR) si la iniciativa usa el registro entero, o el Behavior Qualifier (BQ) si usa solo un aspecto concreto.
4. **Verifica que la operación existe**, en este orden:
   1. **`BIAN13_SD_Consolidado.md`** (siempre primero).
      - Localiza la sección del SD con Grep.
      - Toma la operación literal de su apartado de Service Operations, bajo el CR o el BQ que corresponda.
      - Anota su ruta según la convención del fichero:
        - CR: `/{SD}/Initiate` o `/{SD}/{sdid}/{Acción}`;
        - BQ: `/{SD}/{sdid}/{BQ}/Initiate` o `/{SD}/{sdid}/{BQ}/{bqid}/{Acción}`.
      - Señala la información `[OpenAPI]` y avisa de los elementos `⚠️`.
   2. Solo si la operación o el dominio **no figura en el fichero**: **portal.bian.org**, con confirmación del usuario (`CLAUDE.md` §7.1).
      - El portal publica la versión vigente (v14); los Service Domains son de v13.
      - Si el dominio no existe en v14, márcalo **`[NO ENCONTRADO EN v14]`** y no le asignes operaciones.
      - En ambos casos genera una `PRE-xx` para el equipo de AN.
   3. Anota en cada operación la fuente con la que se verificó: consolidado v13 / consolidado v13 [OpenAPI] / portal v14 / sin verificar.
   **Prohibido inventar, aproximar o parafrasear** nombres de operaciones. Si no se puede verificar, "revisar con el equipo de AN".
5. Incluye **solo las operaciones que la iniciativa activa directa y estrictamente**, sin añadir por completitud. Cada una se justifica **en una línea** y debe apoyarse en al menos un apartado del DF; si no, `🔍`.
6. Recorre la cadena completa (Service Operation → Service Domain → etapa → CoA → Requirement → Goal → Driver → Stakeholder) y señala los huérfanos.

Observaciones opcionales (DDD, API First, eventos), clasificadas [H] o [I]: operaciones de varios dominios orquestadas en un mismo paso (candidato a API de experiencia), operaciones que generan eventos de negocio.

## Salida

- `03-vistas/04-realizacion-capacidades/04-vista-realizacion-capacidades.md`. Título: `04 - [ID] - [Nombre iniciativa] - Vista de Realización de Capacidades`.
- Sin diagrama:
  - Detalle: `SD | Service Operation | Nivel (CR / BQ) | Ruta | Justificación (una línea) | Evidencia (apartado DF) | Verificada en (consolidado v13 / [OpenAPI] / ⚠️ / portal v14 / sin verificar) | Clasif. | Confianza`.
  - **Índice consolidado** final: `Service Domain (v13) | Service Operations`, agrupado por dominio (es lo que se lleva a la vista y a Soluciones), con los dominios `[NO ENCONTRADO EN v14]` señalados.
- Al cerrar, recuerda: **avisar a Arquitectura de Soluciones** cuando la vista esté validada.
- Siguiente paso: `mapeo-bian` (tabla de Dominios de Servicio, DA 2.1.5).
