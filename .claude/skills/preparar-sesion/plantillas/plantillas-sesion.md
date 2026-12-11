# Plantillas de la skill `preparar-sesion`

Copia solo la sección del tipo pedido. Todas terminan con el pie común.

---

## Tipo `seguimiento` — Presentación al equipo de AN

```markdown
# [ID] - [Nombre] - Seguimiento del DA con el equipo de AN

> **Para**: equipo de Arquitectura de Negocio, en la sesión de seguimiento de DAs.
>
> **Guion**: 1) qué ha pasado desde la última sesión (DD/MM); 2) qué aclaró negocio; 3) qué cambia en cada vista y por qué; 4) qué se descartó; 5) qué necesito decidir con vosotros.
>
> **Base**: Vista 1 vX, Vista 2 vX, Vista 3 vX, Vista 4 vX. La evidencia de cada elemento está en su vista.

## Lo esencial
- [El cambio que más afecta a las vistas, en una frase.]
- [Resultado: qué cambia de estructura y qué solo de nombre.]
- **Necesito decidir con vosotros N puntos** (§5). Los más importantes: [...]

## 1. Qué ha pasado desde el DD/MM
| Fecha | Sesión o fuente | Qué salió | Estado (decidido / en la herramienta / por validar) |
|---|---|---|---|

## 2. Qué aclaró negocio
| Tema | Qué dijo negocio | Efecto en las vistas | Evidencia |
|---|---|---|---|

## 3. Qué cambia en cada vista y por qué
### Vista N — [Nombre] (vA → vB)
| Elemento | Cambio | Por qué |
|---|---|---|

## 4. Qué se consideró y se descartó
| Tema | Qué se valoró | Decisión propuesta | Por qué |
|---|---|---|---|

## 5. Qué necesito decidir con vosotros
| # | Vista | Decisión | Recomendación | Alternativa | PRE |
|---|---|---|---|---|---|

## 6. Pendiente con negocio (no se decide en esta sesión)
- [Pregunta en una frase] (PRE-xx).

## Anexos
### A. Glosario
### B. Fuentes utilizadas
### C. Cambios respecto a la versión anterior
```

---

## Tipo `negocio` — Guion de reunión con negocio

```markdown
# [ID] - [Nombre] - Reunión con [equipo] (DD/MM)

> **Para**: [roles que asisten]. **Objetivo**: [qué tenemos que salir sabiendo, en una frase]. **Duración**: [min].

## Lo esencial
- Necesitamos cerrar **N temas** para poder seguir con el diseño; [los 2 más importantes en una frase].
- Ya acordado (solo confirmar que pasa al documento funcional): [...].

## 1. Orden de la reunión
| # | Tema | Por qué lo necesitamos | Quién puede responder | Min |
|---|---|---|---|---|

## 2. Preguntas
### Tema 1 — [nombre]
- **Pregunta**: [una frase, sin jerga].
- **Por qué**: [qué decide la respuesta].
- **Para mostrar**: [tabla o dato que ayuda, si aplica].
(PRE-xx)

## 3. Para confirmar (las fuentes no coinciden)
| Tema | Una fuente dice | Otra dice | PRE |
|---|---|---|---|

## 4. Después de la reunión
- Por escrito: [qué] · Para: [fecha] · Quién: [rol].

## Anexos
### A. Preguntas que no caben hoy
### B. Ya respondidas
```

---

## Tipo `ejecutivo` — Resumen ejecutivo

```markdown
# Resumen ejecutivo — [ID] [Nombre]

> **Para**: comité de arquitectura y negocio · **Situación**: [...] · **Calidad de la documentación**: [ACEPTABLE / NO ACEPTABLE] · **Entrega del DA**: [fecha]

## La iniciativa en una frase
## Por qué se hace
| Motivo | Fuente |
|---|---|
## Qué entra y qué no
| Dentro | Fuera |
|---|---|
## Qué cambia
- **Para el cliente**: ...
- **Para el banco**: ...
## Estado del trabajo de arquitectura de negocio
| Entregable | Estado |
|---|---|
## Qué necesitamos de negocio
## Decisiones requeridas
## Riesgos principales
| Riesgo | Efecto | Mitigación |
|---|---|---|
## Próximo paso
```

---

## Tipo `nota-equipo` — Nota interna

```markdown
# Nota para el equipo — [ID] [Nombre]

> **Para**: equipo de Arquitectura, uso interno. **Objetivo**: entender la iniciativa y lo que sabemos hasta hoy. · **Basado en**: [fuentes].

## 1. La iniciativa en un minuto
## 2. Alcance
## 3. Qué cambia en los procesos
## 4. Qué tal está la documentación
## 5. Lo que ha hecho Arquitectura de Negocio
## 6. Lo que el DA tiene que resolver
## 7. Fechas y riesgos
## 8. Para contarlo en 5 minutos
## Glosario rápido
```

---

## Tipo `resultado` — Resultado de una sesión

```markdown
# [ID] - [Nombre] - Resultado de [sesión] (DD/MM)

> **Para**: Arquitectura de Negocio (uso interno). **Fuente**: [E-xx, transcripción / acta]. Lo que solo consta en la transcripción es confianza Media como máximo.

## Lo esencial
- **Decisiones**: N · **Criterios nuevos del equipo**: N · **Preguntas cerradas**: N · **Nuevas**: N.
- [El cambio que más afecta a las vistas.]
- **Siguiente paso**: actualizar la Vista N con `/vista-archimate N actualizar`.

## 1. Decisiones
| # | Decisión | Quién (rol) | Evidencia | Estado (cerrada / por validar) |
|---|---|---|---|---|

## 2. Criterios nuevos del equipo de AN
| Criterio general | Ejemplo | Añadido a `criterios-equipo-an.md` |
|---|---|---|

## 3. Preguntas
| PRE | Antes | Ahora | Evidencia |
|---|---|---|---|

## 4. Cambios propuestos a las vistas
| Vista | Elemento | Cambio | Motivo | Evidencia |
|---|---|---|---|---|

## 5. Acciones pendientes
| Acción | Responsable (rol) | Para |
|---|---|---|

## Anexos
### A. Contradicciones y temas que quedaron abiertos
### B. Fuentes
```

---

## Pie común

```markdown
---
*Fecha: AAAA-MM-DD · Versión: 0.x · Estado: BORRADOR | EN REVISIÓN | VALIDADO · Fuentes: E-xx… · Para: [audiencia]*
```
