# Agenda de consultas web de referencia pública

Consultas que el agente ha identificado como **gaps de conocimiento público** (no de la iniciativa). Reglas en `CLAUDE.md` §7.1: cada consulta pide confirmación, se hace con términos genéricos (sin banco, iniciativa, personas ni sistemas) y lo obtenido es **referencia externa**, nunca un hecho de la iniciativa ni una decisión corporativa.

**Para qué sirven**: cerrar huecos del propio agente (W-01, W-02) y **formular mejor las preguntas** a negocio (las que añada cada iniciativa). Una norma no entra en una vista porque exista: entra solo si la iniciativa lo confirma (`PRE-xx`).

## Lo esencial

- **Alta prioridad**: jerarquía del Service Landscape BIAN v13 (W-01, hecha) y tabla de relaciones de ArchiMate 3.2 (W-02, parcial). Afectan a todas las iniciativas.
- **Por iniciativa**: añade las consultas de referencia pública que identifique cada iniciativa (normativa, terminología del sector), siempre con términos genéricos. Sirven para afinar preguntas, nunca para dar por hecho que algo aplica.
- Al terminar una consulta: guardar el resultado en `referencias-externas/` (si es reutilizable), cambiar el estado aquí y registrarla en el inventario de la iniciativa que la usó.

## Agenda

| ID | Qué falta | Consulta genérica y fuente oficial | Para qué entregable | Prioridad | Estado |
|---|---|---|---|---|---|
| W-01 | Business Area y Business Domain de cada Service Domain v13: el consolidado no los incluye | «BIAN Service Landscape 13.0 business area business domain» · bian.org | `experto-bian` (responsabilidad 1), V3, mapeo BIAN | Alta | **Hecha 2026-12-09** → `bian-v13/landscape-jerarquia.md` (328 SD; nombres idénticos al consolidado; 2 advertencias ⚠️) |
| W-02 | Relaciones permitidas en ArchiMate 3.2 entre Capability, Value Stream, Course of Action y Requirement (triggering vs serving; realization CoA → Requirement) | «ArchiMate 3.2 relationship tables appendix capability value stream» · pubs.opengroup.org | Cierra las notas 1–2 de la guía DABA §3; V2 y V3 | Alta | **Parcial 2026-12-09**: la especificación exige iniciar sesión (pubs.opengroup.org redirige a login) y no se pudo leer. El buscador devolvió, de la página oficial del Strategy Layer: «capabilities can serve (i.e., enable) a value stream» y que «capabilities, value streams, courses of action, and resources may realize or influence requirements» [web: https://pubs.opengroup.org/architecture/archimate3-doc/ch-Strategy-Layer.html, consultado 2026-12-09; confianza Media, extracto del buscador]. **Serving** Capability → Value Stream y **realization** CoA → Requirement quedan respaldadas; si **triggering** está permitido no se ha podido comprobar. Para cerrarla: copia del Apéndice B por alguien con acceso, o comprobar en la herramienta de modelado si deja dibujar triggering |

## Cómo se cierra una consulta

1. Confirmación del usuario y búsqueda con la consulta genérica de la tabla.
2. Si el contenido es reutilizable: fichero en `referencias-externas/<tema>/` con URL, fecha de consulta y resumen (p. ej. `bian-v13/landscape-jerarquia.md`).
3. Estado aquí: `Hecha AAAA-MM-DD → fichero`. En la iniciativa: cita `[web: URL, consultado AAAA-MM-DD]` e inventario de evidencias.
4. Si responde una duda interna de AN, se cierra la `PRE-xx` interna; si solo afina una pregunta a negocio, se reformula la `PRE-xx` y sigue abierta.

---
*Versión: 0.1 · Estado: BORRADOR · Amplía la agenda con las consultas que identifique cada iniciativa (sin datos de la iniciativa en la consulta).*
