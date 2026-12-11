# Guía de trabajo BIAN 13.0

> Resumen de trabajo para el rol **Experto BIAN 13.0**. Es una referencia externa, no una decisión corporativa. **Está subordinada a `BIAN13_SD_Consolidado.md`**: ante cualquier diferencia, prevalece el consolidado.

## 1. Fuente BIAN

La fuente predominante es **`BIAN13_SD_Consolidado.md`**, en esta carpeta. Contiene los 328 Service Domains v13, cada uno con:

- Role Definition;
- Control Record;
- Behavior Qualifiers;
- Service Operations, con su ruta.

Sus reglas de uso están en `README.md` de esta carpeta:

- solo lo que figura en el fichero;
- `[OpenAPI]` y `⚠️` se señalan;
- cada operación se da como Acción + CR/BQ, con su ruta.

Esta guía solo aporta conceptos, reglas de mapeo y anti-patrones.

Si el fichero no está en la carpeta, todo Service Domain y toda operación propuestos quedan "pendiente de verificar en BIAN13_SD_Consolidado.md". Avisa al usuario para que lo copie. portal.bian.org es solo último recurso, con confirmación (`CLAUDE.md` §7.1).

## 2. Conceptos clave

| Concepto | Descripción | Uso en este repositorio |
|---|---|---|
| Service Landscape | Mapa de referencia de todos los Service Domains, organizados jerárquicamente. | Ubicar el alcance de la iniciativa. |
| Business Area | Agrupación de nivel superior del landscape. | Nivel 1 del mapeo. |
| Business Domain | Agrupación de Service Domains afines dentro de un Business Area. | Nivel 2 del mapeo. |
| Service Domain | Unidad funcional elemental, no solapada, responsable del ciclo de vida completo de un tipo de activo con un patrón funcional. | Nivel 3 del mapeo; candidato a límite de contexto (DDD) y de API. |
| Asset type | Tipo de recurso u objeto de negocio que gestiona el Service Domain. | Criterio principal para justificar un mapeo. |
| Functional pattern | Patrón de comportamiento que el Service Domain aplica al activo (p. ej. gestionar, procesar, cumplir, evaluar, monitorizar…). | Distinguir Service Domains que gestionan el mismo activo. |
| Control record | Registro que el Service Domain mantiene para cada instancia (asset type + functional pattern). | Validar responsabilidad y propiedad del dato. |
| Behaviour qualifier | Subdivisión del comportamiento del control record. | Detalle de la realización (vista 4). |
| Service operation / action term | Operaciones estándar sobre el control record (p. ej. initiate, update, execute, request, retrieve…). | Candidatos a operaciones de API. |
| Business Object Model (BOM) | Modelo semántico de objetos de negocio de BIAN. | Alinear entidades de información y gobierno del dato. |
| Semantic API | Definición de API de referencia por Service Domain. | Evaluación API First y reutilización. |
| Business Scenario | Secuencia de colaboración entre Service Domains para un caso de negocio. | Validar la realización de un value stream. |

## 3. Reglas de mapeo

1. Mapea **capacidades y responsabilidades**, no aplicaciones. Una aplicación suele cubrir varios Service Domains y un Service Domain puede estar repartido entre aplicaciones.
2. Justifica cada mapeo con **asset type + functional pattern + evidencia** de la iniciativa.
3. Si una capacidad abarca varios asset types, se repartirá entre varios Service Domains: muéstralo.
4. Distingue **Service Domains núcleo** de la iniciativa de los **consumidos** (colaboraciones).
5. Clasifica el mapeo: [H] solo si existe un mapeo corporativo documentado; en otro caso [I] con confianza.

## 4. Anti-patrones a detectar

- Service Domain = aplicación (mapeo 1:1 por inercia del inventario tecnológico).
- Service Domain "comodín" que absorbe responsabilidades de otros.
- Dos componentes que mantienen el mismo control record (duplicidad de la fuente de verdad).
- APIs que exponen varios control records sin un propietario claro.
- Uso de nombres BIAN para conceptos que no corresponden a su definición.

## 5. Relación con ArchiMate

No existe un tipo de elemento "Service Domain" en ArchiMate. La convención oficial está en `conocimiento/estandares-corporativos/guia-daba/guia-daba-arquitectura-negocio.md` (prevalece sobre esta guía):

- **Service Domain** = Capability «Service Domain» con nombre literal BIAN v13: "Current Account (v13)". Se marca Transformado o Evolucionado y habilita (triggering) las etapas del Value Stream (vista 3).
- **Service Operation** = Business Service «Service Operation»: action term + control record (+ behavior qualifier si aplica). Realiza su Service Domain y se coloca dentro de él (vista 4).
- En el **DA 2.1.5**, tabla Dominio · Descripción · Justificación de uso · Service Operation · Justificación.
