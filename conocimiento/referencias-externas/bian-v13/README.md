# BIAN 13.0 — Fuente de referencia

## Fuente predominante

**`BIAN13_SD_Consolidado.md`** es la fuente BIAN que **prevalece sobre cualquier otra** del repositorio. Eso incluye `guia-bian-v13.md`, el conocimiento general del modelo y el portal bian.org. Úsala para:

- nombres de Service Domains;
- descripciones (Role Definition);
- Control Records (CR);
- Behavior Qualifiers (BQ);
- Service Operations.

Contenido: los 328 Service Domains de BIAN v13, consolidados a partir del portal BIAN v13 y de la documentación OpenAPI. Cada Service Domain incluye:

- Role Definition;
- Example of Use;
- Executive Summary;
- Key Features;
- Control Record;
- Behavior Qualifiers;
- Service Operations, agrupadas por CR y BQ.

> Sigue siendo **referencia externa** (no decisión corporativa). Un mapeo de la iniciativa a un Service Domain es [I] Inferencia salvo que exista un mapeo corporativo documentado.

## Reglas de uso

1. **Solo lo que está en el fichero.**
   - Nombres de SD, CR, BQ y operaciones: se toman literalmente del fichero.
   - Si algo no está en él, se dice expresamente ("no figura en BIAN13_SD_Consolidado.md"). No se completa con memoria ni se parafrasea.
2. **Prioridad del origen.**
   - La información sin marca procede del **portal BIAN v13** y tiene prioridad.
   - La información marcada **`[OpenAPI]`** procede de la documentación OpenAPI: úsala, pero señálala como tal en el entregable.
   - Los elementos marcados **`⚠️`** tienen una advertencia de calidad o consistencia en la extracción. Avisa de ella y no los presentes como verificados sin revisión.
3. **SD principal y justificación.** Para cada responsabilidad, indica el Service Domain principal y explica por qué. Apóyate en su Role Definition, su Control Record y, si aplica, sus Behavior Qualifiers.
4. **Comparar candidatos.** Si varios SD podrían encajar, compáralos brevemente y explica por qué se elige uno. Usa para ello el asset type, el functional pattern y el CR.
5. **Service Operation = Acción + CR/BQ**, con su ruta según la convención del fichero:

   | Nivel | Ruta (alta) | Ruta (sobre instancia existente) |
   |---|---|---|
   | Control Record | `/{SD}/Initiate` | `/{SD}/{sdid}/{Acción}` |
   | Behavior Qualifier | `/{SD}/{sdid}/{BQ}/Initiate` | `/{SD}/{sdid}/{BQ}/{bqid}/{Acción}` |

   | Método HTTP | Acciones |
   |---|---|
   | POST | Initiate, Evaluate, Create, Register, Provide |
   | GET | Retrieve, Notify |
   | PUT | Update, Request, Exchange, Execute, Control, Grant, Capture, Activate |

6. **Idioma.** Los nombres BIAN van en inglés y literales; la redacción, en español.

## Orden de verificación

1. `BIAN13_SD_Consolidado.md` (siempre primero).
2. Solo si el elemento **no figura** en el fichero: portal.bian.org, con confirmación del usuario (`CLAUDE.md` §7.1). Lo encontrado así se marca con su fuente y como máximo confianza Media. Además se genera una `PRE-xx` para que el equipo de AN lo valide.
3. Si tampoco se encuentra: "no figura en BIAN v13 — revisar con el equipo de AN / solicitar alta en el catálogo". Nunca se inventa.

## Búsqueda en el fichero

El fichero es grande: no lo leas entero. Localiza el Service Domain con Grep por su nombre (encabezado de sección) o por términos de su Role Definition. Después lee solo esa sección.

## Ficheros de esta carpeta

| Fichero | Contenido |
|---|---|
| `BIAN13_SD_Consolidado.md` | Fuente predominante (a copiar aquí si no está). |
| `guia-bian-v13.md` | Conceptos, reglas de mapeo, anti-patrones y relación con ArchiMate/DABA. Subordinada al consolidado. |
| `landscape-jerarquia.md` | Business Area → Business Domain → Service Domain de los 328 SD (Matrix View oficial v13, consultada el 2026-12-09). Solo para la jerarquía; los nombres coinciden con el consolidado. |
