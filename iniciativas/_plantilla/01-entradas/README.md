# Entradas de la iniciativa

Evidencia original. **No editar el contenido**: si llega una versión nueva, se añade como fichero nuevo (`_v2`, `_v3`) y se registra en `../02-analisis/inventario-evidencias.md`.

| Carpeta | Qué guardar | Formato habitual | Peso como evidencia |
|---|---|---|---|
| `documento-funcional/` | Documento funcional de la iniciativa (**plantilla estándar del banco**) | PDF o Word | Fuente primaria |
| `historias-usuario/` | Recopilación de historias de usuario exportada de **Jira** | Export de Jira | Fuente primaria |
| `transcripciones/` | Transcripciones de reuniones en las que se explica la iniciativa | Texto / Word / PDF | Fuente secundaria (lo dicho no está aprobado) |
| `actas-y-correos/` | Correos y actas formales (poco frecuentes) y respuestas a preguntas abiertas | PDF / `.eml` / `.md` | Primaria si confirma o decide algo |

## Recomendaciones

- **Word**: Claude no lee `.docx` directamente. Guarda también una copia en PDF ("Guardar como PDF") o en Markdown (`pandoc` / `markitdown`) junto al original.
- **PDF**: se lee directamente; si es un escaneo sin texto, la lectura es menos fiable.
- **Transcripciones**: conserva las marcas de tiempo y los nombres de quienes intervienen tal como vengan; permiten citar `[transcripción § mm:ss]`.
- Nombra los ficheros con fecha o versión: `AAAA-MM-DD_tipo_descripcion_vN.ext`.
- Mantén las claves originales de Jira (p. ej. `PROY-123`) y de requisitos para poder citarlas.
