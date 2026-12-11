"""Genera versiones HTML (locales, autocontenidas) de los entregables de una iniciativa.

Uso:
    python scripts/generar-html.py iniciativas/<ID>-<nombre>

Convierte los Markdown de 00-ficha-iniciativa.md, trazabilidad.md, 02-analisis/,
03-vistas/ y 04-mapeo-bian/ a HTML y los deja todos juntos en <iniciativa>/02-analisis/html/
(mismo nombre que el Markdown, extensión .html), con un index.html de entregables. Solo usa la biblioteca estándar y no
hace ninguna llamada de red: la información de la iniciativa no sale del equipo.

Diseño pensado para leer sin perderse:
- tema claro; "Lo esencial" y el resumen inicial destacados;
- anexos (fuentes, revisión de la versión anterior, autocontrol, historial) plegados;
- citas y columnas de evidencia ocultas por defecto, con un botón "Mostrar evidencias";
- hallazgos (🧭 ⚠️ 🔍 ❓ ♻️) como tarjetas de color e IDs (STK-01, REQ-03…) como etiquetas.
"""
from __future__ import annotations

import html
import re
import sys
from datetime import date
from pathlib import Path

INCLUIR = ["00-ficha-iniciativa.md", "02-analisis", "03-vistas", "04-mapeo-bian", "trazabilidad.md"]

# Secciones H2 que se muestran plegadas
ANEXO = re.compile(
    r"^(\d+\.\s*)?(anexos?\b|fuentes( utilizadas| consultadas)?\b|revisión de (la )?(vista|versión)|"
    r"historial|autocontrol|inventario de fuentes)", re.I)
# Secciones H2 que se destacan como resumen
ESENCIAL = re.compile(r"^(\d+\.\s*)?(lo esencial|resumen|en una mirada|situación en una mirada|conclusión)", re.I)
# Columnas de detalle que se ocultan hasta pulsar "Mostrar evidencias"
COL_DETALLE = {"fuente", "fuentes", "evidencia", "clasif", "clasificación", "confianza", "citas"}
MARCADORES = {"🧭": "decision", "⚠️": "contra", "🔍": "gap", "❓": "ambig", "♻️": "reuse", "✅": "okk"}
ID_RE = re.compile(r"(?<![\w#/\"=-])((?:STK|DRV|GOL|REQ|CoA|VS|SD|SO|PRE|T|E)-\d+(?:\.\d+)?)\b")

# ---------------------------------------------------------------- inline

def _inline(texto: str) -> str:
    codigos: list[str] = []

    def guarda_codigo(m: re.Match) -> str:
        codigos.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00C{len(codigos) - 1}\x00"

    texto = re.sub(r"`([^`]+)`", guarda_codigo, texto)
    texto = html.escape(texto, quote=False)

    # Citas de evidencia: se guardan aparte para que no se transformen sus IDs
    citas: list[str] = []

    def guarda_cita(m: re.Match) -> str:
        citas.append(f'<span class="cita">{m.group(1)}[{m.group(2)}]</span>')
        return f"\x00Q{len(citas) - 1}\x00"

    texto = re.sub(r"(\s?)\[(E-\d+[^\]]*)\]", guarda_cita, texto)

    # Enlaces [texto](url); los .md apuntan a su .html, que está en la misma carpeta html/
    enlaces: list[str] = []

    def enlace(m: re.Match) -> str:
        url = m.group(2)
        if not re.match(r"^[a-z]+:", url):
            m_md = re.match(r"^(?:.*/)?([^/#]+)\.md(#.*)?$", url)
            if m_md:
                url = m_md.group(1) + ".html" + (m_md.group(2) or "")
        enlaces.append(f'<a href="{html.escape(url)}">{m.group(1)}</a>')
        return f"\x00L{len(enlaces) - 1}\x00"

    texto = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", enlace, texto)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texto)
    texto = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", texto)

    texto = re.sub(r"\[(H|I|SNP)\]", r'<span class="tag tag-\1">\1</span>', texto)
    pres: list[str] = []

    def marca_id(m: re.Match) -> str:
        i = m.group(1)
        p = CTX.get("pre", {}).get(i) if CTX else None
        if not p:
            return f'<span class="id">{i}</span>'
        pres.append(f'<span class="id pre-ref{" abierta" if p["abierta"] else ""}" tabindex="0" '
                    f'data-tip="{_attr(_tip_pre(i))}">{i}</span>')
        return f"\x00P{len(pres) - 1}\x00"

    texto = ID_RE.sub(marca_id, texto)

    # Veredictos, tipos y estados
    texto = texto.replace("NO ACEPTABLE", "\x00BAD\x00")
    texto = re.sub(r"\bACEPTABLE\b", '<span class="badge ok">ACEPTABLE</span>', texto)
    texto = texto.replace("\x00BAD\x00", '<span class="badge ko">NO ACEPTABLE</span>')
    texto = re.sub(r"\bCrucial\b", '<span class="badge ko">Crucial</span>', texto)
    texto = re.sub(r"(?<![\w-])Mejora\b(?! de)", '<span class="badge warn">Mejora</span>', texto)
    texto = re.sub(r"(?<![\w>])Propuesta\b", '<span class="badge prop">Propuesta</span>', texto)
    for estado, clase in (("BORRADOR CONDICIONADO", "warn"), ("BORRADOR", "warn"), ("EN REVISIÓN", "info"), ("VALIDADO", "ok")):
        texto = re.sub(rf"(?<![\w>]){estado}\b(?! CONDICIONADO)", f'<span class="badge {clase}">{estado}</span>', texto)

    texto = re.sub(r"\x00P(\d+)\x00", lambda m: pres[int(m.group(1))], texto)
    texto = re.sub(r"\x00L(\d+)\x00", lambda m: enlaces[int(m.group(1))], texto)
    texto = re.sub(r"\x00Q(\d+)\x00", lambda m: citas[int(m.group(1))], texto)
    return re.sub(r"\x00C(\d+)\x00", lambda m: codigos[int(m.group(1))], texto)


def _texto_plano(fragmento: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragmento)).strip()


def _slug(texto: str) -> str:
    return re.sub(r"[^\w]+", "-", _texto_plano(texto).lower()).strip("-")


def _marcador(texto: str) -> str:
    """Clase de callout si el texto empieza por un marcador (🧭, ⚠️, 🔍…)."""
    t = texto.lstrip("*_ ").lstrip()
    for emoji, clase in MARCADORES.items():
        if t.startswith(emoji):
            return clase
    return ""


# ---------------------------------------------------------------- bloques

def _celdas(linea: str) -> list[str]:
    linea = linea.strip()
    if linea.startswith("|"):
        linea = linea[1:]
    if linea.endswith("|") and not linea.endswith("\\|"):
        linea = linea[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", linea)]


def _te(txt: str) -> str:
    """Clase de la celda T / E: T transformado, E evolucionado, X tercero / integración (no es del banco)."""
    t = _texto_plano(txt).lstrip("* ").strip()
    if t.lower().startswith("tercero"):
        return "X"
    return "T" if t[:1].upper() == "T" else "E"


_TE_TXT = {"T": "Transformado", "E": "Evolucionado", "X": "Tercero / integración"}


def _es_tabla_capacidades(cab: list[str]) -> bool:
    """Tabla principal de la Vista de Capacidades: Value stream | Service Domain | T / E | … | Estado."""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    return (any("valuestream" in c for c in n) and any("servicedomain" in c for c in n)
            and any(c in ("t/e", "transformado/evolucionado") for c in n))


# ---------------------------------------------------------------- contexto de la iniciativa (burbujas)

# Se rellena en generar() antes de convertir los Markdown: qué realiza cada elemento y qué dudas tiene.
CTX: dict = {}
_ABIERTA_NO = re.compile(r"respondida|cerrada|sin efecto|decidida", re.I)


def _norm(c: str) -> str:
    return re.sub(r"[\s*`¿?]", "", c).lower()


def _plano(md: str) -> str:
    """Texto plano de una celda Markdown, sin citas de evidencia."""
    return re.sub(r"\s+", " ", _texto_plano(_inline(re.sub(r"\s?\[E-\d+[^\]]*\]", "", md)))).strip()


def _tablas_md(md: str):
    """(cabecera, filas) de cada tabla del Markdown."""
    lineas = md.split("\n")
    i = 0
    while i < len(lineas):
        if lineas[i].startswith("|") and i + 1 < len(lineas) and re.match(r"^\|\s*:?-", lineas[i + 1]):
            cab, j, filas = _celdas(lineas[i]), i + 2, []
            while j < len(lineas) and lineas[j].startswith("|"):
                filas.append(_celdas(lineas[j]))
                j += 1
            yield cab, [(f + [""] * len(cab))[: len(cab)] for f in filas]
            i = j
            continue
        i += 1


def _col(cab: list[str], *prefijos: str):
    n = [_norm(c) for c in cab]
    return next((k for k, c in enumerate(n) if any(c.startswith(p) for p in prefijos)), None)


def _refs(texto: str) -> set[str]:
    """IDs SD/SO/VS/PRE citados en un texto, con rangos tipo «SO-17 a SO-19»."""
    out: set[str] = set()
    for m in re.finditer(r"\b(SO|SD)-(\d+)\s+a\s+(?:SO|SD)-(\d+)", texto):
        for k in range(int(m.group(2)), int(m.group(3)) + 1):
            out.add(f"{m.group(1)}-{k:02d}")
    out.update(m.group(0) for m in re.finditer(r"\b(?:SO|SD|PRE|STK|DRV|GOL|REQ|CoA)-\d+\b|\bVS-\d+\.\d+\b", texto))
    return out


# ---------------------------------------------------------------- elementos de las vistas 1 y 2

_EL_RE = re.compile(r"^(STK|DRV|GOL|REQ|CoA|VS)-\d+(?:\.\d+)?$")
_EL_TIPO = {"STK": "Stakeholder", "DRV": "Driver", "GOL": "Goal", "REQ": "Requirement",
            "CoA": "Course of Action", "VS": "Value stream"}
_EL_REL = re.compile(r"\b((?:STK|DRV|GOL|REQ|CoA)-\d+|VS-\d+(?:\.\d+)?)\b(?:\s*\(([+−-])\))?")


def _elementos(md: str) -> dict[str, dict]:
    """Elementos (STK, DRV, GOL, REQ, CoA, VS) de las tablas de catálogo de una vista, con sus relaciones."""
    els: dict[str, dict] = {}
    for cab, filas in _tablas_md(md):
        if not cab or _norm(cab[0]) != "id":
            continue
        i_nom = _col(cab, "nombre")
        i_desc = _col(cab, "descripción", "descripcion", "valorquerecibe")
        i_ev = _col(cab, "evidencia")
        rels = {}
        for k, c in enumerate(cab):
            for canon in ("seasocia", "influye", "realizadopor", "realiza", "motivado", "valuestreams"):
                if _norm(c).startswith(canon):
                    rels[k] = canon
                    break
        for f in filas:
            eid = _plano(f[0])
            if not _EL_RE.match(eid):
                continue
            e = els.setdefault(eid, {"id": eid, "tipo": eid.split("-")[0], "nombre": "", "desc": "", "evid": "",
                                     "prop": False, "pend": False, "rels": {}})
            if i_nom is not None and not e["nombre"]:
                bruto = f[i_nom]
                e["prop"] = bool(re.search(r"\bPropuesta\b", bruto))
                e["pend"] = "a la herramienta" in bruto
                nombre = _plano(bruto)
                nombre = re.sub(r"\s*\((?:Propuesta|propuesta|a la herramienta|herramienta)[^)]*\)", "", nombre)
                e["nombre"] = re.sub(r"\s+", " ", nombre).strip()
            if i_desc is not None and not e["desc"]:
                e["desc"] = _plano(f[i_desc])
            if i_ev is not None and not e["evid"]:
                e["evid"] = f[i_ev]
            for k, clave in rels.items():
                e["rels"][clave] = [(m.group(1), m.group(2) or "") for m in _EL_REL.finditer(f[k])]
    return els


def _adyacencia(els: dict[str, dict]) -> dict[str, set[str]]:
    ady: dict[str, set[str]] = {}
    for e in els.values():
        for lista in e["rels"].values():
            for d, _ in lista:
                ady.setdefault(e["id"], set()).add(d)
                ady.setdefault(d, set()).add(e["id"])
    return ady


_REL_TXT = {"seasocia": "association", "influye": "influence", "realiza": "realiza", "realizadopor": "realizado por",
            "valuestreams": "association"}


def _caja_el(e: dict, ady: dict[str, set[str]], clase: str, chips: list[str] | None = None) -> str:
    """Caja de un elemento de motivación o estrategia, con burbuja y resaltado de sus relaciones."""
    tipo = _EL_TIPO.get(e["tipo"], e["tipo"])
    estado = "Propuesta" if e["prop"] else ("Pendiente de llevar a la herramienta" if e["pend"] else "")
    tip, n = _tip(f'{e["id"]} {e["nombre"]}', " · ".join(x for x in (tipo, estado) if x), e["desc"],
                  [e["id"]], [e["evid"]])
    marca = ('<span class="mo-est">Propuesta</span>' if e["prop"] else
             '<span class="mo-est">a la herramienta</span>' if e["pend"] else "")
    rel = " ".join(sorted(ady.get(e["id"], ())))
    pie = f'<span class="mo-chips">{"".join(chips)}</span>' if chips else ""
    return (f'<div class="mo hl {clase}{" mo-prop" if e["prop"] else ""}{" con-duda" if n else ""}" tabindex="0" '
            f'data-id="{e["id"]}" data-rel="{rel}" data-tip="{tip}">{_badge(n)}'
            f'<span class="mo-st">«{tipo}»</span><span class="mo-id">{e["id"]}</span>'
            f'<b>{html.escape(e["nombre"])}</b>{marca}{pie}</div>')


def _chips(etiqueta: str, lista: list[tuple[str, str]]) -> str:
    if not lista:
        return ""
    ids = " ".join(f'{(s + " ") if s else ""}{d}' for d, s in lista)
    return f'<span class="mo-chip"><i>{etiqueta}</i> {html.escape(ids)}</span>'


_LEYENDA_MO = ('<span class="ley-txt"><span class="duda-badge">?n</span> dudas abiertas · borde discontinuo: propuesta · '
               '«a la herramienta»: decidido, falta llevarlo a la herramienta · pasa el cursor por un elemento para '
               'resaltar sus relaciones y ver sus dudas</span>')


def _diagrama_motivacion(md: str) -> str:
    """Vista de Motivación en franjas: Stakeholders → Drivers → Goals ← Requirements."""
    els = _elementos(md)
    if not any(e["tipo"] == "STK" for e in els.values()):
        return ""
    ady = _adyacencia(els)
    franjas = [("STK", "Stakeholders", "seasocia", "association →"),
               ("DRV", "Drivers", "influye", "influence (+/−) →"),
               ("GOL", "Goals", None, ""),
               ("REQ", "Requirements", "realiza", "realization → Goal")]
    capas = []
    for tipo, titulo, rel, rel_txt in franjas:
        cajas = []
        for e in (x for x in els.values() if x["tipo"] == tipo):
            chips = [_chips(rel_txt.split(" →")[0] if rel else "", e["rels"].get(rel, []))] if rel else []
            if tipo == "GOL":
                chips = [_chips("motivado por", e["rels"].get("motivado", []))]
            cajas.append(_caja_el(e, ady, f"mo-{tipo}", [c for c in chips if c]))
        capas.append(f'<div class="capa-tit">{titulo}</div><div class="mo-fila">{"".join(cajas)}</div>')
    n = {t: sum(1 for e in els.values() if e["tipo"] == t) for t, *_ in franjas}
    n_rel = sum(len(l) for e in els.values() if e["tipo"] in ("STK", "DRV", "REQ")
                for k, l in e["rels"].items() if k in ("seasocia", "influye", "realiza"))
    leyenda = ('<div class="diag-ley"><span class="mo mo-STK mini">Motivación</span>'
               f'<span class="ley-txt">Stakeholder → Driver: association · Driver → Goal: influence (+/−) · '
               f'Requirement → Goal: realization</span>{_LEYENDA_MO}</div>')
    return (f'<div class="diag mo-diag"><div class="diag-tit">Diagrama de la vista <small>(generado desde las tablas; '
            f'{n["STK"]} stakeholders, {n["DRV"]} drivers, {n["GOL"]} goals y {n["REQ"]} requirements; {n_rel} relaciones)</small></div>'
            f'{leyenda}{"".join(capas)}</div>')


def _diagrama_estrategia(md: str) -> str:
    """Vista de Acciones Estratégicas: Requirements ← Courses of Action ↔ value stream con sus etapas (flow)."""
    els = _elementos(md)
    if not any(e["tipo"] == "CoA" for e in els.values()):
        return ""
    # Relaciones Requirement → Goal de la Vista 1, si están cargadas
    for i, e in els.items():
        previo = CTX.get("els", {}).get(i)
        if previo and e["tipo"] in ("GOL", "REQ"):
            e["rels"] = {**previo["rels"], **e["rels"]}
            e["desc"] = e["desc"] or previo["desc"]
            e["evid"] = e["evid"] or previo["evid"]
            e["prop"], e["pend"] = e["prop"] or previo["prop"], e["pend"] or previo["pend"]
    ady = _adyacencia(els)
    mot = [e for e in els.values() if e["tipo"] in ("GOL", "REQ")]
    coas = [e for e in els.values() if e["tipo"] == "CoA"]
    vss = [e for e in els.values() if e["tipo"] == "VS"]
    raiz = next((e for e in vss if e["id"].count(".") == 0), None)
    etapas = [e for e in vss if e["id"].count(".") == 1]

    f_mot = "".join(_caja_el(e, ady, f"mo-{e['tipo']}",
                             [c for c in [_chips("realiza", e["rels"].get("realiza", []))] if c]) for e in mot)
    f_coa = "".join(_caja_el(e, ady, "mo-CoA", [c for c in (_chips("realiza", e["rels"].get("realiza", [])),
                                                             _chips("association", e["rels"].get("valuestreams", []))) if c])
                    for e in coas)
    col = "minmax(190px,1fr)"
    plantilla = " 34px ".join([col] * max(len(etapas), 1))
    chev, bajo = [], []
    for k, e in enumerate(etapas):
        if k:
            chev.append('<div class="flow" title="flow"><span>flow</span></div>')
            bajo.append("<div></div>")
        tip, n = _tip(f'{e["id"]} {e["nombre"]}', "Value stream anidado", e["desc"], [e["id"]], [e["evid"]])
        rel = " ".join(sorted(ady.get(e["id"], ())))
        chev.append(f'<div class="chev hl" tabindex="0" data-id="{e["id"]}" data-rel="{rel}" data-tip="{tip}">'
                    f'<span class="vs-id">{e["id"]}</span><span>{html.escape(e["nombre"])}</span>{_badge(n)}</div>')
        asoc = sorted(c["id"] for c in coas if any(d == e["id"] for d, _ in c["rels"].get("valuestreams", [])))
        bajo.append(f'<div class="vs-asoc">▲ association<br>{" · ".join(asoc) or "—"}</div>')
    marco = ""
    if etapas:
        tit_vs = (f'<div class="vs-raiz"><span class="vs-id">{raiz["id"]}</span> {html.escape(raiz["nombre"])}</div>'
                  if raiz else "")
        marco = (f'<div class="capa-tit">Value Stream</div><div class="vs-marco">{tit_vs}'
                 f'<div class="diag-fila" style="grid-template-columns:{plantilla}">{"".join(chev)}</div>'
                 f'<div class="diag-fila" style="grid-template-columns:{plantilla}">{"".join(bajo)}</div></div>')
    leyenda = ('<div class="diag-ley"><span class="mo mo-REQ mini">Motivación (Vista 1)</span>'
               '<span class="mo mo-CoA mini">Course of Action</span>'
               '<span class="ley-txt">CoA → Requirement: realization · CoA ↔ value stream anidado: association · '
               f'⇢ flow entre value streams</span>{_LEYENDA_MO}</div>')
    return (f'<div class="diag mo-diag"><div class="diag-tit">Diagrama de la vista <small>(generado desde las tablas; '
            f'{len(coas)} courses of action, 1 value stream y {len(etapas)} value streams anidados)</small></div>'
            f'{leyenda}<div class="diag-scroll"><div class="diag-lienzo">'
            f'<div class="capa-tit">Goals y Requirements (Vista de Motivación)</div><div class="mo-fila">{f_mot}</div>'
            f'<div class="capa-tit">Courses of Action</div><div class="mo-fila">{f_coa}</div>'
            f'{marco}</div></div></div>')


def _insertar_diagrama(cuerpo: str, diagrama: str) -> str:
    """Coloca el diagrama justo después del H2 «1. …» (el catálogo de la vista)."""
    if not diagrama:
        return cuerpo
    m = re.search(r'<h2 id="[^"]*">1\.[^<]*</h2>', cuerpo)
    return cuerpo[: m.end()] + diagrama + cuerpo[m.end():] if m else diagrama + cuerpo


def _cargar_contexto(carpeta: Path) -> None:
    CTX.clear()
    CTX.update(pre={}, afecta={}, sd_id={}, so_id={}, so={}, sd_txt={}, sd_evid={}, vs={}, alt={}, sd_def={}, so_def={})

    def leer(patron: str) -> list[str]:
        return [p.read_text(encoding="utf-8") for p in sorted(carpeta.glob(patron))]

    # Preguntas abiertas: qué preguntan y a qué elementos desbloquean
    for md in leer("02-analisis/preguntas-abiertas.md"):
        for cab, filas in _tablas_md(md):
            i_id, i_pr = _col(cab, "id"), _col(cab, "pregunta")
            if i_id is None or i_pr is None:
                continue
            i_es, i_de, i_ds = _col(cab, "estado"), _col(cab, "desbloquea"), _col(cab, "destinatario")
            for f in filas:
                pid = _plano(f[i_id])
                if not re.match(r"^PRE-\d+$", pid):
                    continue
                estado = _plano(f[i_es]) if i_es is not None else ""
                CTX["pre"][pid] = {"pregunta": _plano(f[i_pr]), "estado": estado,
                                   "abierta": not _ABIERTA_NO.search(estado),
                                   "quien": _plano(f[i_ds]) if i_ds is not None else ""}
                for r in _refs(f[i_de] if i_de is not None else ""):
                    CTX["afecta"].setdefault(r, set()).add(pid)

    # Trazabilidad: IDs de Service Domains y Service Operations
    for md in leer("trazabilidad.md"):
        for l in md.split("\n"):
            m = re.match(r"^\|\s*(SD-\d+)\s*\|\s*Service Domain[^|]*\|\s*([^|(]+?)\s*\(v\d+\)", l)
            if m:
                CTX["sd_id"][m.group(2)] = m.group(1)
            m = re.match(r"^\|\s*(SO-\d+)\s*\|\s*Service Operation\s*\|\s*(.+?)\s*\((?:CR|BQ)[^)]*\)\s*—\s*(SD-\d+)", l)
            if m and "RETIRADA" not in l:
                CTX["so_id"][(m.group(3), m.group(2))] = m.group(1)

    CTX["els"] = {}
    for md in leer("03-vistas/*/*.md"):
        for i, e in _elementos(md).items():
            CTX["els"].setdefault(i, e)
        for cab, filas in _tablas_md(md):
            n = [_norm(c) for c in cab]
            # Vista 4: detalle de cada operación
            i_ju, i_ev = _col(cab, "justific"), _col(cab, "evidencia")
            if n and n[0].startswith("serviceoperation") and i_ju is not None:
                for f in filas:
                    m = re.match(r"^\*\*(SO-\d+)\s+(.+?)\*\*", f[0].strip())
                    if m:
                        CTX["so"][m.group(1)] = {"nombre": m.group(2), "que": _plano(f[i_ju]),
                                                 "evid": f[i_ev] if i_ev is not None else ""}
            # Vista 3: aplicabilidad (qué acción necesita cada dominio)
            i_ac, i_sd = _col(cab, "acción", "accion"), _col(cab, "servicedomain")
            if i_ac is not None and i_sd is not None and _col(cab, "aplica") is not None:
                i_evs = _col(cab, "evidencia")
                for f in filas:
                    nombre = re.sub(r"\s*\(v\d+\)", "", _plano(f[i_sd]))
                    CTX["sd_txt"][nombre] = _plano(f[i_ac])
                    CTX["sd_evid"][nombre] = f[i_evs] if i_evs is not None else ""
            # Vista 2: valor de cada value stream anidado
            i_va, i_id = _col(cab, "valorquerecibe"), _col(cab, "id")
            if i_va is not None and i_id is not None:
                for f in filas:
                    CTX["vs"][_plano(f[i_id])] = {"que": _plano(f[i_va]), "evid": f[_col(cab, "evidencia")] if _col(cab, "evidencia") is not None else ""}
            # Defensa BIAN: rol, por qué, alternativas y certeza de cada dominio u operación
            i_alts, i_cer = _col(cab, "alternativas"), _col(cab, "certeza")
            if i_alts is not None and i_cer is not None and n:
                i_rol, i_pq = _col(cab, "rol", "acción", "accion"), _col(cab, "porqué", "porque")
                for f in filas:
                    d = {"rol": _plano(f[i_rol]) if i_rol is not None else "",
                         "porque": _plano(f[i_pq]) if i_pq is not None else "",
                         "alts": _plano(f[i_alts]), "certeza": _plano(f[i_cer]), "evid": f[i_cer]}
                    if n[0].startswith("servicedomain"):
                        CTX["sd_def"][re.sub(r"\s*\(v\d+\)", "", _plano(f[0]))] = d
                    elif n[0].startswith("serviceoperation"):
                        for r in _refs(f[0]):
                            if r.startswith("SO-"):
                                CTX["so_def"][r] = d
            # Dudas para revisar con el equipo: alternativas a operaciones de la vista
            i_en, i_al = _col(cab, "enlavista"), _col(cab, "alternativa")
            if i_en is not None and i_al is not None:
                i_pre = _col(cab, "pre")
                for f in filas:
                    alt = {"alt": _plano(f[i_al]), "pre": _plano(f[i_pre]) if i_pre is not None else ""}
                    for r in _refs(f[i_en]):
                        CTX["alt"].setdefault(r, []).append(alt)


def _attr(contenido: str) -> str:
    return html.escape(contenido, quote=True)


def _corta(t: str, n: int = 230) -> str:
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def _tip_pre(pid: str) -> str:
    p = CTX["pre"][pid]
    est = html.escape(p["estado"] or "—")
    quien = f'<div class="tip-s">Para: {html.escape(p["quien"])}</div>' if p["quien"] else ""
    return (f'<div class="tip-t">{pid}</div><div class="tip-s">Estado: {est}</div>{quien}'
            f'<p>{html.escape(_corta(p["pregunta"], 400))}</p>')


def _dudas(ids: list[str], textos: list[str]) -> tuple[list[str], list[str]]:
    """PRE abiertas que afectan a los IDs o que se citan en los textos, y avisos ⚠️ sin PRE."""
    pres: list[str] = []
    for i in ids:
        pres += sorted(CTX.get("afecta", {}).get(i, ()))
    for t in textos:
        pres += sorted(r for r in _refs(t) if r.startswith("PRE-"))
    vistos, abiertas = set(), []
    for p in pres:
        if p not in vistos and CTX.get("pre", {}).get(p, {}).get("abierta"):
            vistos.add(p)
            abiertas.append(p)
    avisos = []
    for t in textos:
        for m in re.finditer(r"⚠️\s*([^·;()\[\]|]+)", t):
            a = _plano(m.group(1)).strip(" .,")
            if a and not re.match(r"^(PRE-\d+|CONTRADICCI)", a):
                avisos.append(a)
    return abiertas, avisos


def _nivel_certeza(texto: str, so_id: str = "") -> str:
    """Alta / Media / Baja; si el texto distingue una operación («SO-06: Baja»), manda esa."""
    if so_id:
        m = re.search(rf"{so_id}:\s*\**\s*(Alta|Media|Baja)", texto)
        if m:
            return m.group(1)
    m = re.match(r"^\W*(Alta|Media|Baja)", texto)
    return m.group(1) if m else ""


def _tip(titulo: str, sub: str, que: str, ids: list[str], textos: list[str], extra: str = "",
         defensa: dict | None = None, so_id: str = "") -> tuple[str, int]:
    """Contenido de la burbuja (atributo data-tip ya escapado) y número de dudas abiertas."""
    defensa = defensa or {}
    evid_def = defensa.get("evid", "")
    if so_id:  # en filas agrupadas («SO-04, SO-05, SO-06») solo cuenta lo que dice de esta operación
        evid_def = re.sub(r"SO-(\d+):[^)]*", lambda m: m.group(0) if f"SO-{m.group(1)}" == so_id else "", evid_def)
    pres, avisos = _dudas(ids, textos + [evid_def])
    alts = [a for i in ids for a in CTX.get("alt", {}).get(i, [])]
    partes = [f'<div class="tip-t">{html.escape(titulo)}</div>']
    if sub:
        partes.append(f'<div class="tip-s">{html.escape(sub)}</div>')
    nivel = _nivel_certeza(defensa.get("certeza", ""), so_id)
    if nivel:
        motivo = re.sub(r"^\W*(Alta|Media|Baja)\W*", "", defensa["certeza"]).strip()
        partes.append(f'<div class="tip-cert c-{nivel[0]}"><b>Certeza {nivel.lower()}</b>'
                      f'{(": " + html.escape(_corta(motivo, 300))) if motivo else ""}</div>')
    if defensa.get("rol"):
        partes.append(f'<p><b>En BIAN:</b> {html.escape(_corta(defensa["rol"], 320))}</p>')
    if defensa.get("porque"):
        partes.append(f'<p><b>Por qué este:</b> {html.escape(_corta(defensa["porque"], 320))}</p>')
    if defensa.get("alts"):
        partes.append(f'<p class="tip-alts"><b>Alternativas BIAN:</b> {html.escape(_corta(defensa["alts"], 420))}</p>')
    if que:
        partes.append(f'<p><b>{"En la iniciativa" if defensa else "Qué realiza"}:</b> {html.escape(_corta(que, 320))}</p>')
    if extra:
        partes.append(extra)
    for a in alts:
        pre = f' ({html.escape(a["pre"])})' if a["pre"] else ""
        partes.append(f'<div class="tip-alt"><b>Alternativa en revisión{pre}:</b> {html.escape(_corta(a["alt"], 200))}</div>')
    if pres:
        items = "".join(f'<li><b>{p}</b> {html.escape(_corta(CTX["pre"][p]["pregunta"]))}</li>' for p in pres)
        partes.append(f'<div class="tip-d"><b>Dudas abiertas</b><ul>{items}</ul></div>')
    for a in avisos:
        partes.append(f'<div class="tip-w">⚠️ {html.escape(_corta(a, 160))}</div>')
    if not pres and not alts:
        partes.append('<div class="tip-ok">Sin dudas abiertas</div>')
    n = len(pres) + sum(1 for a in alts if a["pre"] not in pres)
    return _attr("".join(partes)), n


def _badge(n: int) -> str:
    return f'<span class="duda-badge" title="{n} duda{"s" if n != 1 else ""} abierta{"s" if n != 1 else ""}">?{n}</span>' if n else ""


def _caja_sd(sd: str, te: str, prop: bool, que: str, textos: list[str], ops: list[str] | None = None,
             extra_clase: str = "") -> str:
    """Caja de Service Domain con burbuja; si lleva operaciones, cada una es una píldora con su burbuja."""
    sd_id = CTX.get("sd_id", {}).get(sd, "")
    te_txt = _TE_TXT.get(te, "Evolucionado")
    sub = " · ".join(x for x in (sd_id, f"Service Domain · {te_txt}", "Propuesta" if prop else "") if x)
    textos = list(textos) + [CTX.get("sd_evid", {}).get(sd, "")]
    defensa = CTX.get("sd_def", {}).get(sd)
    tip, n = _tip(f"{sd} (v13)", sub, que or CTX.get("sd_txt", {}).get(sd, ""), [sd_id] if sd_id else [], textos,
                  defensa=defensa)
    nivel = _nivel_certeza((defensa or {}).get("certeza", ""))
    cert = (f'<span class="cert c-{nivel[0]}">certeza {nivel.lower()}</span>' if nivel in ("Media", "Baja") else "")
    estado = '<span class="sd-est">Propuesta</span>' if prop else ""
    clases = f'sd sd-{te}{extra_clase}{" sd-prop" if prop else ""}{" con-duda" if n else ""}'
    if ops is None:
        return (f'<div class="{clases}" tabindex="0" data-tip="{tip}">{_badge(n)}<span class="sd-st">«Service Domain»</span>'
                f'<b>{html.escape(sd)} (v13)</b><span class="sd-te">{te_txt}</span>{estado}{cert}</div>')
    pills = []
    for o in ops:
        so_id = CTX.get("so_id", {}).get((sd_id, o), "")
        so = CTX.get("so", {}).get(so_id, {})
        d_so = CTX.get("so_def", {}).get(so_id)
        t_so, n_so = _tip(f"{o}", " · ".join(x for x in (so_id, f"Service Operation de {sd}") if x),
                          so.get("que", ""), [so_id] if so_id else [], [so.get("evid", "")], defensa=d_so, so_id=so_id)
        nv = _nivel_certeza((d_so or {}).get("certeza", ""), so_id)
        punto = f'<span class="cert-dot c-{nv[0]}" title="Certeza {nv.lower()}"></span>' if nv in ("Media", "Baja") else ""
        pills.append(f'<span class="so{" so-duda" if n_so else ""}" tabindex="0" data-tip="{t_so}">{punto}{html.escape(o)}{_badge(n_so)}</span>')
    return (f'<div class="{clases} sdr"><span class="sdr-ico">▦</span>'
            f'<span class="sd-head" tabindex="0" data-tip="{tip}">{_badge(n)}<span class="sd-st">«Service Domain»</span>'
            f'<b>{html.escape(sd)} (v13)</b>{estado}{cert}</span><div class="so-lista">{"".join(pills)}</div></div>')


def _chevron(vs_id: str, vs_nom: str) -> str:
    vs = CTX.get("vs", {}).get(vs_id, {})
    tip, n = _tip(vs_nom, f"{vs_id} · Value stream anidado" if vs_id else "Value stream anidado",
                  vs.get("que", ""), [vs_id] if vs_id else [], [vs.get("evid", "")])
    idt = f'<span class="vs-id">{html.escape(vs_id)}</span>' if vs_id else ""
    return f'<div class="chev" tabindex="0" data-tip="{tip}">{idt}<span>{html.escape(vs_nom)}</span>{_badge(n)}</div>'


_LEYENDA_TIP = ('<span class="ley-txt"><span class="duda-badge">?n</span> dudas abiertas · '
               '<span class="cert c-M">certeza media</span> <span class="cert c-B">certeza baja</span> '
               '<span class="cert-dot c-M"></span><span class="cert-dot c-B"></span> en operaciones · '
               'pasa el cursor o pulsa un elemento para ver su defensa BIAN, alternativas y dudas</span>')


def _recuento(total: int, n_t: int, n_x: int) -> str:
    n_e = total - n_t - n_x
    txt = (f'{total} Service Domains: {n_t} transformado{"s" if n_t != 1 else ""} y '
           f'{n_e} evolucionado{"s" if n_e != 1 else ""} del banco')
    return txt + (f'; {n_x} del tercero / integración' if n_x else "")


def _diagrama_capacidades(cab: list[str], filas: list[list[str]]) -> str:
    """Dibujo en HTML/CSS de la vista: etapas como chevrons unidas por flow y, debajo de cada una,
    los Service Domains que la habilitan (triggering), coloreados por Transformado / Evolucionado.
    Se genera desde la tabla del Markdown, que sigue siendo la fuente de verdad."""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    i_vs = next(k for k, c in enumerate(n) if "valuestream" in c)
    i_sd = next(k for k, c in enumerate(n) if "servicedomain" in c)
    i_te = next(k for k, c in enumerate(n) if c in ("t/e", "transformado/evolucionado"))
    i_es = next((k for k, c in enumerate(n) if c == "estado"), None)
    i_ju = next((k for k, c in enumerate(n) if c.startswith("justific")), None)

    etapas: list[tuple[str, str]] = []          # (id, nombre) en orden de aparición
    por_etapa: dict[str, list[dict]] = {}
    dominios: dict[str, dict] = {}              # nombre → datos, en orden de aparición
    for f in filas:
        f = (f + [""] * len(cab))[: len(cab)]
        vs_txt = _texto_plano(_inline(f[i_vs]))
        m = re.match(r"^((?:VS)-[\d.]+)\s*(.*)$", vs_txt)
        vs_id, vs_nom = (m.group(1), m.group(2)) if m else ("", vs_txt)
        clave = vs_id or vs_nom
        if clave not in por_etapa:
            etapas.append((vs_id, vs_nom))
            por_etapa[clave] = []
        sd = re.sub(r"\s*\(v\d+\)\s*$", "", _texto_plano(_inline(f[i_sd]))).strip()
        te = _te(f[i_te])
        prop = i_es is not None and "propuest" in f[i_es].lower()
        nota = _plano(f[i_ju]) if i_ju is not None else ""
        textos = [f[i_ju] if i_ju is not None else "", f[i_es] if i_es is not None else ""]
        por_etapa[clave].append({"sd": sd, "te": te, "prop": prop, "nota": nota, "textos": textos})
        d = dominios.setdefault(sd, {"te": te, "prop": prop, "etapas": set(), "textos": []})
        d["etapas"].add(clave)
        d["textos"] += textos

    if not etapas:
        return ""
    col = "minmax(170px,1fr)"
    plantilla = f" 34px ".join([col] * len(etapas))

    chev, cols = [], []
    for k, (vs_id, vs_nom) in enumerate(etapas):
        if k:
            chev.append('<div class="flow" title="flow"><span>flow</span></div>')
            cols.append("<div></div>")
        chev.append(_chevron(vs_id, vs_nom))
        cajas = "".join(_caja_sd(d["sd"], d["te"], d["prop"], d["nota"], d["textos"]) for d in por_etapa[vs_id or vs_nom])
        cols.append(f'<div class="sd-col"><div class="trig">▲ triggering</div>{cajas}</div>')

    # Matriz: un Service Domain = una caja en la herramienta, con sus relaciones triggering
    cab_m = "".join(f'<th class="m-vs">{html.escape(i or nom)}<small>{html.escape(nom) if i else ""}</small></th>'
                    for i, nom in etapas)
    filas_m = []
    for sd, d in dominios.items():
        celdas = "".join(f'<td class="m-c">{"▲" if (i or nom) in d["etapas"] else ""}</td>' for i, nom in etapas)
        filas_m.append(f'<tr><td>{_caja_sd(sd, d["te"], d["prop"], "", d["textos"])}</td>{celdas}'
                       f'<td class="m-c m-n">{len(d["etapas"])}</td></tr>')
    total_rel = sum(len(d["etapas"]) for d in dominios.values())
    n_t = sum(1 for d in dominios.values() if d["te"] == "T")
    n_x = sum(1 for d in dominios.values() if d["te"] == "X")

    leyenda = ('<div class="diag-ley"><span class="sd sd-T mini">Transformado</span>'
               '<span class="sd sd-E mini">Evolucionado</span><span class="sd sd-X mini">Tercero / integración</span><span class="sd sd-E sd-prop mini">Propuesta (borde discontinuo)</span>'
               '<span class="ley-txt">▲ triggering: el Service Domain habilita el value stream · ⇢ flow entre value streams</span>'
               f'{_LEYENDA_TIP}</div>')
    return (f'<div class="diag"><div class="diag-tit">Diagrama de la vista <small>(generado desde la tabla; '
            f'{_recuento(len(dominios), n_t, n_x)}; {total_rel} relaciones triggering)</small></div>'
            f'{leyenda}<div class="diag-scroll"><div class="diag-lienzo">'
            f'<div class="capa-tit">Value Stream</div>'
            f'<div class="vs-marco"><div class="diag-fila" style="grid-template-columns:{plantilla}">{"".join(chev)}</div></div>'
            f'<div class="capa-tit">Service Domain (BIAN)</div>'
            f'<div class="diag-fila sd-fila" style="grid-template-columns:{plantilla}">{"".join(cols)}</div>'
            f'</div></div>'
            f'<details class="matriz" open><summary>Matriz de relaciones: una fila por Service Domain (una caja en la herramienta)</summary>'
            f'<div class="tabla"><table><thead><tr><th>Service Domain</th>{cab_m}<th class="m-vs">Nº</th></tr></thead>'
            f'<tbody>{"".join(filas_m)}</tbody></table></div></details></div>')


def _es_tabla_realizacion(cab: list[str]) -> bool:
    """Índice de la Vista de Realización de Capacidades: Service Domain | T / E | Service Operations | …"""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    return (not any("valuestream" in c for c in n) and any(c.startswith("servicedomain") for c in n)
            and any(c in ("t/e", "transformado/evolucionado") for c in n)
            and any(c.startswith("serviceoperation") for c in n))


def _diagrama_realizacion(cab: list[str], filas: list[list[str]]) -> str:
    """Dibujo de la Vista de Realización como en la herramienta: cada Service Domain es una caja
    (color Transformado / Evolucionado) con sus Service Operations dentro (realization)."""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    i_sd = next(k for k, c in enumerate(n) if c.startswith("servicedomain"))
    i_te = next(k for k, c in enumerate(n) if c in ("t/e", "transformado/evolucionado"))
    i_so = next(k for k, c in enumerate(n) if c.startswith("serviceoperation"))
    i_es = next((k for k, c in enumerate(n) if c == "estado"), None)
    cajas, n_so, n_t, n_x = [], 0, 0, 0
    for f in filas:
        f = (f + [""] * len(cab))[: len(cab)]
        sd = _texto_plano(_inline(f[i_sd]))
        sd = re.sub(r"\s*\((?:v\d+|propuest[oa])\)", "", sd).strip()
        te = _te(f[i_te])
        n_t += te == "T"
        n_x += te == "X"
        prop = i_es is not None and "propuest" in f[i_es].lower()
        ops = [o for o in (_texto_plano(_inline(x)).strip() for x in re.split(r"\s+·\s+", f[i_so])) if o]
        n_so += len(ops)
        cajas.append(_caja_sd(sd, te, prop, "", [f[i_es] if i_es is not None else ""], ops))
    if not cajas:
        return ""
    leyenda = ('<div class="diag-ley"><span class="sd sd-T mini">Transformado</span>'
               '<span class="sd sd-E mini">Evolucionado</span><span class="sd sd-X mini">Tercero / integración</span><span class="sd sd-E sd-prop mini">Propuesta (borde discontinuo)</span>'
               '<span class="so mini">Service Operation</span>'
               f'<span class="ley-txt">La operación dentro del dominio = realization</span>{_LEYENDA_TIP}</div>')
    return (f'<div class="diag"><div class="diag-tit">Diagrama de la vista <small>(generado desde la tabla; '
            f'{_recuento(len(cajas), n_t, n_x)}; {n_so} Service Operations)</small></div>'
            f'{leyenda}<div class="capa-tit">Service Operators (BIAN)</div><div class="sdr-grid">{"".join(cajas)}</div></div>')


def _es_tabla_recorrido(cab: list[str]) -> bool:
    """Tabla de presentación: Value stream | Service Domain | T / E | Service Operations | …"""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    return _es_tabla_capacidades(cab) and any(c.startswith("serviceoperation") for c in n)


def _diagrama_recorrido(cab: list[str], filas: list[list[str]]) -> str:
    """Recorrido completo para presentar: etapas del value stream (chevrons con flow) y, debajo
    de cada una, los Service Domains que la habilitan con sus Service Operations dentro."""
    n = [re.sub(r"[\s*`]", "", c).lower() for c in cab]
    i_vs = next(k for k, c in enumerate(n) if "valuestream" in c)
    i_sd = next(k for k, c in enumerate(n) if "servicedomain" in c)
    i_te = next(k for k, c in enumerate(n) if c in ("t/e", "transformado/evolucionado"))
    i_so = next(k for k, c in enumerate(n) if c.startswith("serviceoperation"))
    i_es = next((k for k, c in enumerate(n) if c == "estado"), None)
    i_pq = next((k for k, c in enumerate(n) if c.startswith("paraqu") or c.startswith("justific")), None)
    etapas: list[tuple[str, str]] = []
    por_etapa: dict[str, list[str]] = {}
    sds, sos = set(), set()
    for f in filas:
        f = (f + [""] * len(cab))[: len(cab)]
        vs_txt = _texto_plano(_inline(f[i_vs]))
        m = re.match(r"^((?:VS)-[\d.]+)\s*(.*)$", vs_txt)
        vs_id, vs_nom = (m.group(1), m.group(2)) if m else ("", vs_txt)
        clave = vs_id or vs_nom
        if clave not in por_etapa:
            etapas.append((vs_id, vs_nom))
            por_etapa[clave] = []
        sd = re.sub(r"\s*\(v\d+\)\s*$", "", _texto_plano(_inline(f[i_sd]))).strip()
        te = _te(f[i_te])
        prop = i_es is not None and "propuest" in f[i_es].lower()
        ops = [o for o in (_texto_plano(_inline(x)).strip() for x in re.split(r"\s+·\s+", f[i_so])) if o]
        sds.add(sd)
        sos.update((sd, o) for o in ops)
        que = _plano(f[i_pq]) if i_pq is not None else ""
        textos = [f[i_pq] if i_pq is not None else "", f[i_es] if i_es is not None else ""]
        por_etapa[clave].append(_caja_sd(sd, te, prop, que, textos, ops))
    if not etapas:
        return ""
    col = "minmax(230px,1fr)"
    plantilla = " 34px ".join([col] * len(etapas))
    chev, cols = [], []
    for k, (vs_id, vs_nom) in enumerate(etapas):
        if k:
            chev.append('<div class="flow" title="flow"><span>flow</span></div>')
            cols.append("<div></div>")
        chev.append(_chevron(vs_id, vs_nom))
        cols.append(f'<div class="sd-col"><div class="trig">▲ triggering</div>{"".join(por_etapa[vs_id or vs_nom])}</div>')
    leyenda = ('<div class="diag-ley"><span class="sd sd-T mini">Transformado</span>'
               '<span class="sd sd-E mini">Evolucionado</span><span class="sd sd-X mini">Tercero / integración</span><span class="sd sd-E sd-prop mini">Propuesta (borde discontinuo)</span>'
               '<span class="so mini">Service Operation</span>'
               f'<span class="ley-txt">Etapa ← Service Domain (triggering) ← Service Operation (realization)</span>{_LEYENDA_TIP}</div>')
    return (f'<div class="diag"><div class="diag-tit">Recorrido de la iniciativa <small>(generado desde la tabla; '
            f'{len(etapas)} etapas, {len(sds)} Service Domains, {len(sos)} Service Operations distintas)</small></div>'
            f'{leyenda}<div class="diag-scroll"><div class="diag-lienzo">'
            f'<div class="capa-tit">Value Stream</div>'
            f'<div class="vs-marco"><div class="diag-fila" style="grid-template-columns:{plantilla}">{"".join(chev)}</div></div>'
            f'<div class="capa-tit">Service Domains (BIAN) y sus Service Operations</div>'
            f'<div class="diag-fila sd-fila" style="grid-template-columns:{plantilla}">{"".join(cols)}</div>'
            f'</div></div></div>')


def _tabla(lineas: list[str]) -> str:
    cab = _celdas(lineas[0])
    filas = [_celdas(l) for l in lineas[2:]]
    diagrama = (_diagrama_recorrido(cab, filas) if _es_tabla_recorrido(cab)
                else _diagrama_capacidades(cab, filas) if _es_tabla_capacidades(cab)
                else _diagrama_realizacion(cab, filas) if _es_tabla_realizacion(cab) else "")
    clases = []
    for c in cab:
        nombre = re.sub(r"[.*`]", "", c).strip().lower()
        clases.append(' class="col-det"' if nombre in COL_DETALLE else "")
    ancha = " ancha" if len(cab) >= 7 else ""
    clave = " clave" if len(cab) == 2 and not any(_texto_plano(c) for c in cab) else ""
    out = [diagrama, f'<div class="tabla{ancha}{clave}"><table>']
    if not clave:
        out.append("<thead><tr>" + "".join(f"<th{k}>{_inline(c)}</th>" for c, k in zip(cab, clases)) + "</tr></thead>")
    out.append("<tbody>")
    # Columnas Transformado / Evolucionado: la celda se colorea como en el diagrama
    col_te = {k for k, c in enumerate(cab) if re.sub(r"[\s*`]", "", c).lower().startswith("t/e")}
    for f in filas:
        f = (f + [""] * len(cab))[: len(cab)]
        celdas = []
        for k, (c, cl) in enumerate(zip(f, clases)):
            contenido = _inline(c)
            if k in col_te:
                letra = _te(c) if _texto_plano(c).strip() else ""
                if letra == "X":
                    contenido = f'<span class="te te-X">{_TE_TXT["X"]}</span> {_inline(re.sub(r"^\**Tercero(\s*/\s*integración)?\**", "", c.strip(), flags=re.I))}'
                elif letra in ("T", "E") and _texto_plano(c).lstrip("* ")[:1].upper() in ("T", "E"):
                    contenido = f'<span class="te te-{letra}">{_TE_TXT[letra]}</span> {_inline(re.sub(r"^\**[TE]\**", "", c.strip()))}'
            celdas.append(f"<td{cl}>{contenido}</td>")
        out.append("<tr>" + "".join(celdas) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


_ITEM = re.compile(r"^(\s*)([-*+]|\d+\.)\s+(.*)$")


def _lista(lineas: list[str]) -> str:
    out: list[str] = []
    pila: list[tuple[int, str]] = []  # (sangría, etiqueta)
    for linea in lineas:
        m = _ITEM.match(linea)
        if not m:  # continuación del elemento anterior
            out[-1] = out[-1][: -len("</li>")] + " " + _inline(linea.strip()) + "</li>"
            continue
        sang, marca, texto = len(m.group(1).expandtabs(4)), m.group(2), m.group(3)
        etiqueta = "ol" if marca[0].isdigit() else "ul"
        while pila and sang < pila[-1][0]:
            out.append(f"</{pila.pop()[1]}></li>")
        if not pila or sang > pila[-1][0]:
            if pila:  # sublista dentro del último <li>
                out[-1] = out[-1][: -len("</li>")]
            pila.append((sang, etiqueta))
            out.append(f"<{etiqueta}>")
        clase = _marcador(texto)
        out.append(f'<li class="callout {clase}">' if clase else "<li>")
        out[-1] += f"{_inline(texto)}</li>"
    while pila:
        etiqueta = pila.pop()[1]
        out.append(f"</{etiqueta}>" + ("</li>" if pila else ""))
    return "".join(out)


def md_a_html(md: str, toc: list[tuple[str, str]] | None = None) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lineas = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lineas):
        l = lineas[i]
        if not l.strip():
            i += 1
            continue
        if l.startswith("```"):
            j = i + 1
            while j < len(lineas) and not lineas[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lineas[i + 1 : j])) + "</pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", l)
        if m:
            n, texto = len(m.group(1)), _inline(m.group(2))
            ancla = _slug(texto)
            if toc is not None and n == 2:
                toc.append((ancla, _texto_plano(texto)))
            out.append(f'<h{n} id="{ancla}">{texto}</h{n}>')
            i += 1
            continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", l):
            out.append("<hr>")
            i += 1
            continue
        if l.lstrip().startswith(">"):
            bloque = []
            while i < len(lineas) and lineas[i].lstrip().startswith(">"):
                bloque.append(re.sub(r"^\s*>\s?", "", lineas[i]))
                i += 1
            out.append(f"<blockquote>{md_a_html(chr(10).join(bloque))}</blockquote>")
            continue
        if l.lstrip().startswith("|") and i + 1 < len(lineas) and re.match(r"^\s*\|?\s*:?-{2,}", lineas[i + 1]):
            j = i
            while j < len(lineas) and lineas[j].lstrip().startswith("|"):
                j += 1
            out.append(_tabla(lineas[i:j]))
            i = j
            continue
        if _ITEM.match(l):
            j = i
            while j < len(lineas) and lineas[j].strip() and (_ITEM.match(lineas[j]) or lineas[j].startswith(("  ", "\t"))):
                j += 1
            out.append(_lista(lineas[i:j]))
            i = j
            continue
        parrafo = []
        while i < len(lineas) and lineas[i].strip() and not re.match(r"^(#{1,6}\s|\s*>|\s*\||```)", lineas[i]) and not (parrafo and _ITEM.match(lineas[i])):
            parrafo.append(lineas[i].strip())
            i += 1
        texto = " ".join(parrafo)
        clase = _marcador(texto)
        out.append(f'<p class="callout {clase}">' if clase else "<p>")
        out[-1] += f"{_inline(texto)}</p>"
    return "\n".join(out)


# ---------------------------------------------------------------- estructura

def estructurar(cuerpo: str) -> str:
    """Agrupa el contenido por secciones H2: resumen inicial destacado, anexos plegados."""
    trozos = re.split(r"\n(?=<h2 )", cuerpo)
    out: list[str] = []

    # Cabecera: H1 + primer blockquote como tarjeta de resumen
    primero = trozos[0]
    if not primero.startswith("<h2 "):
        m = re.match(r"^(<h1[^>]*>.*?</h1>)\n?(<blockquote>.*?</blockquote>)?(.*)$", primero, flags=re.S)
        if m:
            h1, bq, resto = m.groups()
            bq_html = f'<div class="resumen">{bq[len("<blockquote>"):-len("</blockquote>")]}</div>' if bq else ""
            out.append(f'<div class="hero">{h1}{bq_html}</div>{resto}')
        else:
            out.append(primero)
        trozos = trozos[1:]

    for trozo in trozos:
        m = re.match(r"^<h2 id=\"([^\"]*)\">(.*?)</h2>\n?(.*)$", trozo, flags=re.S)
        if not m:
            out.append(trozo)
            continue
        ancla, titulo, contenido = m.groups()
        plano = _texto_plano(titulo)
        # Pie del documento (--- + *Fecha: … · Versión: … · Estado: …*)
        contenido = re.sub(r"<hr>\n<p><em>(Fecha:.*?)</em></p>\s*$", r'<p class="meta">\1</p>', contenido, flags=re.S)
        if ANEXO.match(plano):
            out.append(f'<details class="sec anexo" id="{ancla}"><summary><h2>{titulo}</h2>'
                       f'<span class="pista">Mostrar</span></summary><div class="sec-cuerpo">{contenido}</div></details>')
        else:
            clase = "sec esencial" if ESENCIAL.match(plano) else "sec"
            out.append(f'<section class="{clase}"><h2 id="{ancla}">{titulo}</h2>{contenido}</section>')
    cuerpo = "\n".join(out)
    return re.sub(r"<hr>\n<p><em>(Fecha:.*?)</em></p>\s*$", r'<p class="meta">\1</p>', cuerpo, flags=re.S)


# ---------------------------------------------------------------- tablero de preguntas abiertas

# Estados normalizados: (clave, etiqueta, orden). La etiqueta es texto: el color solo la refuerza.
_PQ_ESTADOS = {"abierta": ("Abierta", 0), "proveedor": ("Pendiente del proveedor", 1), "parcial": ("Parcial", 2),
               "propuesta": ("Propuesta de respuesta", 3), "resuelta": ("Resuelta", 9)}
_PQ_PLURAL = {"abierta": "abiertas", "proveedor": "pendientes del proveedor", "parcial": "parciales",
              "propuesta": "con propuesta de respuesta", "resuelta": "resueltas"}
_PQ_PARA = {"negocio": "Negocio", "solucion": "Solución", "an": "Equipo de AN"}
_PQ_PRIO = {"alta": "Prioridad alta", "media": "Prioridad media", "baja": "Prioridad baja"}


# Afecta al mapeo BIAN si el «por qué lo necesitamos» cita las vistas 3 o 4 o el mapeo BIAN
_PQ_BIAN = re.compile(r"\bVistas?\s+(?:\d\s*(?:,|y)\s*)*[34]\b|Vista de (?:Capacidades|Realizaci)|mapeo BIAN", re.I)


def _pq_estado(estado: str, seccion: str) -> str:
    e, sec = estado.lower(), seccion.lower()
    if "respondidas y cerradas" in sec:
        return "resuelta"
    if "proveedor" in e and "pendiente" in e:
        return "proveedor"
    if "parcial" in e or "en lo esencial" in e:
        return "parcial"
    if "propuesta" in e:
        return "propuesta"
    if re.search(r"respondida|cerrada|resuelta|decidida|sin efecto", e):
        return "resuelta"
    return "abierta"


def _pq_para(seccion: str, quien: str) -> str:
    s = seccion.lower()
    if "internas" in s or "equipo de an" in quien.lower():
        return "an"
    if "solución" in s or "solucion" in s:
        return "solucion"
    if "negocio" in s:
        return "negocio"
    return ""


def _pq_titulo(pregunta: str) -> tuple[str, str]:
    """Título corto (la parte en negrita inicial o la primera frase) y el resto."""
    m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", pregunta.strip(), flags=re.S)
    if m:
        return m.group(1).rstrip(". "), m.group(2)
    plano = pregunta.strip()
    m = re.match(r"^([^:?]{15,140}):\s+(.*)$", plano, flags=re.S)
    if m:
        return m.group(1), m.group(2)
    m = re.match(r"^(.{20,220}?[?.])\s+(.*)$", plano, flags=re.S)
    if m:
        return m.group(1), m.group(2)
    if len(plano) > 180:
        corte = plano.rfind(" ", 0, 170)
        return plano[:corte] + "…", plano
    return plano, ""


def _items_preguntas(md: str) -> list[dict]:
    items, seccion = [], ""
    lineas = md.split("\n")
    i = 0
    while i < len(lineas):
        h = re.match(r"^#{2,3}\s+(.*)$", lineas[i])
        if h:
            seccion = h.group(1)
        if lineas[i].startswith("|") and i + 1 < len(lineas) and re.match(r"^\|\s*:?-", lineas[i + 1]):
            cab, j = _celdas(lineas[i]), i + 2
            filas = []
            while j < len(lineas) and lineas[j].startswith("|"):
                filas.append((_celdas(lineas[j]) + [""] * len(cab))[: len(cab)])
                j += 1
            i_id, i_pr = _col(cab, "id"), _col(cab, "pregunta")
            if i_id is not None and i_pr is not None:
                c = {k: _col(cab, *v) for k, v in {"porque": ("porqué", "porque"), "quien": ("destinatario",),
                     "prio_txt": ("prioridad",), "estado_txt": ("estado",), "evid": ("evidencia",),
                     "resp": ("respuesta",)}.items()}
                for f in filas:
                    pid = _plano(f[i_id])
                    if not re.match(r"^PRE-\d+$", pid):
                        continue
                    val = {k: (f[v] if v is not None else "") for k, v in c.items()}
                    est = _pq_estado(_plano(val["estado_txt"]), seccion)
                    prio = _plano(val["prio_txt"]).lower()
                    prio = next((p for p in ("alta", "media", "baja") if p in prio), "")
                    bian = bool(_PQ_BIAN.search(_plano(val["porque"])))
                    items.append(dict(id=pid, num=int(pid[4:]), pregunta=f[i_pr], seccion=seccion, estado=est, bian=bian,
                                      prio=prio if est != "resuelta" else "", para=_pq_para(seccion, _plano(val["quien"])),
                                      **val))
            i = j
            continue
        i += 1
    # Si un ID aparece dos veces (abierta y luego cerrada), manda la última fila
    vistos: dict[str, dict] = {}
    for it in items:
        vistos[it["id"]] = it
    return list(vistos.values())


def _pq_tarjeta(it: dict) -> str:
    titulo, resto = _pq_titulo(it["pregunta"])
    et, _ = _PQ_ESTADOS[it["estado"]]
    chips = [f'<span class="pq-id">{it["id"]}</span>', f'<span class="st st-{it["estado"]}">{et}</span>']
    if it["prio"]:
        chips.append(f'<span class="pr pr-{it["prio"]}">{_PQ_PRIO[it["prio"]]}</span>')
    if it["para"]:
        chips.append(f'<span class="para">{_PQ_PARA[it["para"]]}</span>')
    linea = ""
    if it["estado"] == "resuelta" and it["resp"]:
        linea = f'<p class="pq-resp"><b>Respuesta:</b> {_inline(it["resp"])}</p>'
    elif it["quien"]:
        linea = f'<p class="pq-quien">Responde: {_inline(it["quien"])}</p>'
    det = []
    if resto.strip():
        det.append(f'<div><b>Pregunta completa</b><p>{_inline(resto)}</p></div>')
    if it["porque"]:
        det.append(f'<div><b>Por qué importa</b><p>{_inline(it["porque"])}</p></div>')
    if it["estado"] != "resuelta" and _plano(it["estado_txt"]):
        det.append(f'<div><b>Estado</b><p>{_inline(it["estado_txt"])}</p></div>')
    if it.get("evid"):
        det.append(f'<div class="pq-evid"><b>Evidencia</b><p>{_inline(it["evid"])}</p></div>')
    detalle = (f'<details class="pq-det"><summary>Ver detalle</summary>{"".join(det)}</details>') if det else ""
    texto = html.escape(" ".join([it["id"], _plano(it["pregunta"]), _plano(it["quien"]), _plano(it["porque"]),
                                  _plano(it["resp"])]).lower(), quote=True)
    return (f'<article class="pq st-b-{it["estado"]}" id="{it["id"]}" data-estado="{it["estado"]}" '
            f'data-prio="{it["prio"] or "ninguna"}" data-para="{it["para"] or "otra"}" data-bian="{"si" if it["bian"] else "no"}" data-texto="{texto}">'
            f'<div class="pq-cab">{"".join(chips)}</div><h3 class="pq-tit">{_inline(titulo)}</h3>{linea}{detalle}</article>')


def _tablero_preguntas(md: str) -> str:
    items = _items_preguntas(md)
    if not items:
        return ""
    orden = lambda it: (_PQ_ESTADOS[it["estado"]][1], it["num"])
    grupos = [("alta", "Prioridad alta"), ("media", "Prioridad media"), ("baja", "Prioridad baja"),
              ("", "Sin prioridad asignada")]
    bloques = []
    for clave, nombre in grupos:
        g = sorted([it for it in items if it["estado"] != "resuelta" and it["prio"] == clave], key=orden)
        if g:
            bloques.append(f'<div class="pq-grupo" data-grupo="{clave or "ninguna"}"><h3 class="pq-gtit">{nombre} '
                           f'<span class="pq-n"></span></h3>{"".join(_pq_tarjeta(it) for it in g)}</div>')
    res = sorted([it for it in items if it["estado"] == "resuelta"], key=lambda it: it["num"])
    if res:
        bloques.append(f'<div class="pq-grupo" data-grupo="resuelta"><h3 class="pq-gtit">Resueltas '
                       f'<span class="pq-n"></span></h3>{"".join(_pq_tarjeta(it) for it in res)}</div>')

    cuenta = {k: sum(1 for it in items if it["estado"] == k) for k in _PQ_ESTADOS}
    altas = sum(1 for it in items if it["estado"] != "resuelta" and it["prio"] == "alta")
    pend = len(items) - cuenta["resuelta"]
    n_bian = sum(1 for it in items if it["estado"] != "resuelta" and it["bian"])
    kpis = (f'<button class="kpi k-total" data-set="vista:pendientes">{pend}<small>por resolver</small></button>'
            f'<button class="kpi k-alta" data-set="vista:pendientes,prio:alta">{altas}<small>por resolver de prioridad alta</small></button>'
            + "".join(f'<button class="kpi k-{k}" data-set="vista:{k}">{cuenta[k]}<small>{_PQ_PLURAL[k]}</small></button>'
                      for k in _PQ_ESTADOS if cuenta[k]))

    def grupo(nombre, clave, opciones):
        bt = "".join(f'<button type="button" data-f="{clave}" data-v="{v}" aria-pressed="false">{t}</button>'
                     for v, t in opciones)
        return f'<div class="pq-fgrupo" role="group" aria-label="{nombre}"><span>{nombre}</span>{bt}</div>'

    filtros = (grupo("Mostrar", "vista", [("pendientes", "Por resolver"), ("todas", "Todas"), ("resuelta", "Resueltas")])
               + grupo("Para quién", "para", [("todas", "Todos"), ("negocio", "Negocio"), ("solucion", "Solución"), ("an", "Equipo de AN")])
               + grupo("Prioridad", "prio", [("todas", "Todas"), ("alta", "Alta"), ("media", "Media"), ("baja", "Baja")]))
    return (f'<section class="sec pq-tablero" id="tablero"><h2 id="tablero-h">Tablero de preguntas</h2>'
            f'<p class="pq-ayuda">Cada pregunta con su estado, su prioridad y a quién hay que hacérsela. Por defecto se ven solo las que '
            f'faltan por resolver, ordenadas por prioridad. <b>Prioridad alta = impide mapear en BIAN</b> (qué Service Domains, T o E, '
            f'banco o tercero, qué API). Pulsa un número para filtrar.</p>'
            f'<div class="pq-kpis">{kpis}</div>'
            f'<div class="pq-filtros">{filtros}<input type="search" id="pq-buscar" placeholder="Buscar por ID o palabra (p. ej. PRE-41, hash)" '
            f'aria-label="Buscar pregunta"></div>'
            f'<p class="pq-activos" aria-live="polite"><span id="pq-resumen"></span> '
            f'<button type="button" class="pq-limpiar" id="pq-limpiar">Limpiar filtros</button></p>'
            f'<div id="pq">{"".join(bloques)}<p class="pq-vacio" hidden>Ninguna pregunta cumple estos filtros.</p></div></section>')


_VIVO_TXT = {"resuelta": "Resuelta", "parcial": "En parte resuelta", "pendiente": "Por resolver"}


def _estado_vivo(cuerpo: str) -> str:
    """Marca filas y puntos que citan preguntas (PRE-xx) con su estado actual en el registro."""
    pre = CTX.get("pre", {})
    vistos: dict[str, str] = {}

    def estado_de(ids: list[str]) -> tuple[str, str]:
        conocidos = [i for i in ids if i in pre]
        if not conocidos:
            return "", ""
        est = {i: _pq_estado(pre[i]["estado"], "") for i in conocidos}
        vistos.update(est)
        res = [i for i in conocidos if est[i] == "resuelta"]
        clave = "resuelta" if len(res) == len(conocidos) else "parcial" if res else "pendiente"
        tip = "<br>".join(f"<b>{i}</b> · {_PQ_ESTADOS[est[i]][0]} — {html.escape(_corta(pre[i]['estado'] or pre[i]['pregunta'], 140))}"
                          for i in conocidos)
        chip = (f' <span class="vivo v-{clave}" tabindex="0" data-tip="{_attr("<b>Estado al día</b><br>" + tip)}">'
                f'{_VIVO_TXT[clave]}</span>')
        return clave, chip

    def ids_en(fragmento: str) -> list[str]:
        return list(dict.fromkeys(re.findall(r"PRE-\d+", re.sub(r'data-tip="[^"]*"', "", fragmento))))

    def fila(m):
        contenido = m.group(1)
        clave, chip = estado_de(ids_en(contenido))
        if not clave:
            return m.group(0)
        k = contenido.rfind("</td>")
        return f'<tr data-pq="{clave}">' + contenido[:k] + chip + contenido[k:] + "</tr>"

    def punto(m):
        attrs, contenido = m.group(1) or "", m.group(2)
        clave, chip = estado_de(ids_en(contenido))
        if not clave:
            return m.group(0)
        return f'<li{attrs} data-pq="{clave}">{contenido}{chip}</li>'

    cuerpo = re.sub(r"<tr>(.*?)</tr>", fila, cuerpo, flags=re.S)
    cuerpo = re.sub(r"<li((?:\s+class=\"[^\"]*\")?)>((?:(?!<li|</li>|<ul|<ol).)*?)</li>", punto, cuerpo, flags=re.S)
    if not vistos:
        return cuerpo
    n = {k: sum(1 for v in vistos.values() if (v == "resuelta") == (k == "resuelta")) for k in ("resuelta", "abierta")}
    barra = (f'<div class="vivo-barra" role="region" aria-label="Estado de las preguntas citadas">'
             f'<span><b>Estado al día de las preguntas citadas</b> (según el registro de preguntas abiertas): '
             f'{n["resuelta"]} resueltas · {n["abierta"]} por resolver.</span> '
             f'<button class="btn" id="vivo-oc" type="button" aria-pressed="false">Ocultar lo ya resuelto</button> '
             f'<a href="preguntas-abiertas.html#tablero">Ver tablero de preguntas</a></div>')
    i = cuerpo.find("<section")
    i = i if i >= 0 else cuerpo.find("<details")
    return cuerpo[:i] + barra + cuerpo[i:] if i >= 0 else barra + cuerpo


def _integrar_tablero(cuerpo: str, toc: list[tuple[str, str]], md: str) -> str:
    """Sustituye las tablas de preguntas (secciones 1 y 2) por el tablero, tras «Lo esencial»."""
    tablero = _tablero_preguntas(md)
    if not tablero:
        return cuerpo
    quitar = [a for a, t in toc if re.match(r"^(1\.\s*Para aclarar|2\.\s*Internas)", t)]
    for a in quitar:
        ini = cuerpo.find(f'<section class="sec"><h2 id="{a}">')
        if ini >= 0:
            fin = cuerpo.index("</section>", ini) + len("</section>")
            cuerpo = cuerpo[:ini] + cuerpo[fin:]
    toc[:] = [(a, t) for a, t in toc if a not in quitar]
    pos = next((k + 1 for k, (a, t) in enumerate(toc) if ESENCIAL.match(t)), 0)
    toc.insert(pos, ("tablero", "Tablero de preguntas"))
    m = re.search(r'<section class="sec esencial">.*?</section>', cuerpo, flags=re.S)
    if m:
        return cuerpo[:m.end()] + tablero + cuerpo[m.end():]
    return tablero + cuerpo


CSS_PQ = """
.pq-tablero .pq-ayuda{color:var(--sub);margin:4px 0 14px}
.pq-kpis{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 16px}
.kpi{font:inherit;font-size:26px;font-weight:700;line-height:1.1;text-align:left;cursor:pointer;background:var(--panel);
  border:1px solid var(--borde);border-left:5px solid var(--suave);border-radius:10px;padding:10px 14px;min-width:120px;color:var(--txt)}
.kpi small{display:block;font-size:12px;font-weight:500;color:var(--sub);margin-top:2px}
.kpi:hover,.kpi:focus-visible{background:var(--hover);outline:2px solid var(--acento);outline-offset:1px}
.k-total{border-left-color:var(--acento)}.k-alta{border-left-color:var(--ko)}.k-abierta{border-left-color:var(--ko)}
.k-proveedor{border-left-color:#d08700}.k-parcial{border-left-color:#2e7dbf}.k-propuesta{border-left-color:var(--prop)}.k-resuelta{border-left-color:var(--ok)}
.pq-filtros{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;padding:12px 14px;background:var(--th);border-radius:10px;
  position:sticky;top:56px;z-index:5;border:1px solid var(--borde)}
.pq-fgrupo{display:flex;flex-wrap:wrap;gap:4px;align-items:center}
.pq-fgrupo span{font-size:12px;font-weight:600;color:var(--sub);text-transform:uppercase;letter-spacing:.03em;margin-right:4px}
.pq-fgrupo button{font:inherit;font-size:13px;border:1px solid var(--borde);background:var(--panel);color:var(--txt);border-radius:999px;padding:3px 11px;cursor:pointer}
.pq-fgrupo button[aria-pressed="true"]{background:var(--acento);border-color:var(--acento);color:#fff}
.pq-fgrupo button:focus-visible,#pq-buscar:focus-visible{outline:2px solid var(--acento);outline-offset:1px}
#pq-buscar{font:inherit;font-size:14px;flex:1 1 220px;min-width:180px;border:1px solid var(--borde);border-radius:8px;padding:6px 10px}
.pq-activos{font-size:13px;color:var(--sub);margin:10px 0 6px}
.pq-limpiar{font:inherit;font-size:13px;background:none;border:none;color:var(--acento);text-decoration:underline;cursor:pointer;padding:0}
.pq-gtit{font-size:15px;margin:22px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--borde)}
.pq-n{font-weight:500;color:var(--sub);font-size:13px}
.pq{background:var(--panel);border:1px solid var(--borde);border-left:5px solid var(--suave);border-radius:10px;padding:10px 14px;margin:0 0 8px}
.st-b-abierta{border-left-color:var(--ko)}.st-b-proveedor{border-left-color:#d08700}.st-b-parcial{border-left-color:#2e7dbf}
.st-b-propuesta{border-left-color:var(--prop)}.st-b-resuelta{border-left-color:var(--ok);background:#fbfdfc}
.pq-cab{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.pq-id{font-weight:700;font-size:13px;color:var(--acento)}
.st,.pr,.para{font-size:12px;font-weight:600;border-radius:999px;padding:1px 9px;line-height:1.6}
.st-abierta{background:var(--kobg);color:var(--ko)}.st-proveedor{background:var(--warnbg);color:var(--warn)}
.st-parcial{background:var(--infobg);color:var(--info)}.st-propuesta{background:var(--propbg);color:var(--prop)}.st-resuelta{background:var(--okbg);color:var(--ok)}
.pr{background:#fff;border:1px solid var(--borde);color:var(--txt)}.pr-alta{border-color:var(--ko);color:var(--ko)}
.para{background:var(--th);color:var(--sub);font-weight:500}
.bianx{font-size:12px;font-weight:600;border-radius:999px;padding:1px 9px;line-height:1.6;background:#eaf2fb;color:var(--acento);border:1px dashed var(--acento)}
.k-bian{border-left-color:var(--acento)}
.pq-tit{font-size:15px;font-weight:600;margin:6px 0 2px;line-height:1.4}
.pq-quien,.pq-resp{font-size:13px;color:var(--sub);margin:2px 0}
.pq-resp{color:var(--txt)}
.pq-det summary{font-size:13px;color:var(--acento);cursor:pointer;margin-top:4px}
.pq-det>div{margin:8px 0 0}.pq-det>div b{font-size:12px;text-transform:uppercase;letter-spacing:.03em;color:var(--sub)}
.pq-det p{margin:2px 0 0;font-size:14px}
.pq-evid{display:none}body.evid .pq-evid{display:block}
.pq-vacio{color:var(--sub);font-style:italic}
.vivo{display:inline-block;font-size:11.5px;font-weight:600;border-radius:999px;padding:0 8px;line-height:1.7;margin-left:4px;cursor:help;white-space:nowrap}
.v-resuelta{background:var(--okbg);color:var(--ok)}.v-parcial{background:var(--infobg);color:var(--info)}.v-pendiente{background:var(--kobg);color:var(--ko)}
[data-pq="resuelta"]{opacity:.72}
.vivo-barra{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;background:var(--panel);border:1px solid var(--borde);border-left:5px solid var(--acento);border-radius:10px;padding:10px 14px;margin:0 0 18px;font-size:14px;position:sticky;top:56px;z-index:5}
body.oc-resuelto [data-pq="resuelta"]{display:none}
@media print{.vivo-barra{display:none}}
@media print{.pq-filtros,.pq-kpis,.pq-activos{display:none}.pq[hidden],.pq-grupo[hidden]{display:block!important}}
"""

JS_PQ = """
(function(){
  var b=document.getElementById('vivo-oc');if(!b)return;var k='compass-oc-resuelto';
  function set(on){document.body.classList.toggle('oc-resuelto',on);b.setAttribute('aria-pressed',on?'true':'false');
    b.textContent=on?'Mostrar también lo resuelto':'Ocultar lo ya resuelto';try{sessionStorage.setItem(k,on?'1':'0')}catch(e){}}
  var on=false;try{on=sessionStorage.getItem(k)==='1'}catch(e){}set(on);
  b.onclick=function(){set(!document.body.classList.contains('oc-resuelto'))};
})();
(function(){
  var raiz=document.getElementById('pq');if(!raiz)return;
  var def={vista:'pendientes',para:'todas',prio:'todas',bian:'todas'},f=Object.assign({},def),q='';
  var k='compass-pq';try{var g=JSON.parse(sessionStorage.getItem(k)||'null');if(g){f=Object.assign(f,g.f||{});q=g.q||'';}}catch(e){}
  var buscar=document.getElementById('pq-buscar');buscar.value=q;
  var nombres={vista:{pendientes:'por resolver',todas:'todas',resuelta:'resueltas',abierta:'abiertas',proveedor:'pendientes del proveedor',parcial:'parciales',propuesta:'con propuesta de respuesta'},
    para:{negocio:'para negocio',solucion:'para solución',an:'del equipo de AN'},prio:{alta:'prioridad alta',media:'prioridad media',baja:'prioridad baja'}};
  function pinta(){
    document.querySelectorAll('.pq-fgrupo button').forEach(function(b){
      var on=f[b.dataset.f]===b.dataset.v;
      b.setAttribute('aria-pressed',on?'true':'false');});
    var vis=0,tot=0;
    raiz.querySelectorAll('.pq').forEach(function(c){tot++;var e=c.dataset.estado,ok=true;
      if(f.vista==='pendientes')ok=e!=='resuelta';else if(f.vista!=='todas')ok=e===f.vista;
      if(ok&&f.para!=='todas')ok=c.dataset.para===f.para;
      if(ok&&f.prio!=='todas')ok=c.dataset.prio===f.prio;
      if(ok&&f.bian==='si')ok=c.dataset.bian==='si';
      if(ok&&q)ok=c.dataset.texto.indexOf(q.toLowerCase())>=0;
      c.hidden=!ok;if(ok)vis++;});
    raiz.querySelectorAll('.pq-grupo').forEach(function(g){var n=g.querySelectorAll('.pq:not([hidden])').length;g.hidden=!n;
      g.querySelector('.pq-n').textContent='· '+n;});
    raiz.querySelector('.pq-vacio').hidden=vis>0;
    var partes=[nombres.vista[f.vista]||f.vista];if(f.para!=='todas')partes.push(nombres.para[f.para]);
    if(f.prio!=='todas')partes.push(nombres.prio[f.prio]);if(f.bian==='si')partes.push('que afectan a BIAN');if(q)partes.push('que contienen «'+q+'»');
    document.getElementById('pq-resumen').textContent='Mostrando '+vis+' de '+tot+' preguntas: '+partes.join(', ')+'.';
    var limpio=JSON.stringify(f)===JSON.stringify(def)&&!q;document.getElementById('pq-limpiar').hidden=limpio;
    try{sessionStorage.setItem(k,JSON.stringify({f:f,q:q}))}catch(e){}
  }
  document.querySelectorAll('.pq-fgrupo button').forEach(function(b){b.addEventListener('click',function(){f[b.dataset.f]=b.dataset.v;pinta();});});
  document.querySelectorAll('.kpi').forEach(function(b){b.addEventListener('click',function(){f=Object.assign({},def);
    b.dataset.set.split(',').forEach(function(p){var kv=p.split(':');f[kv[0]]=kv[1];});pinta();
    document.getElementById('pq').scrollIntoView({behavior:'smooth',block:'start'});});});
  buscar.addEventListener('input',function(){q=buscar.value.trim();pinta();});
  document.getElementById('pq-limpiar').addEventListener('click',function(){f=Object.assign({},def);q='';buscar.value='';pinta();});
  if(location.hash&&/^#PRE-\\d+$/.test(location.hash)){var el=document.getElementById(location.hash.slice(1));
    if(el&&el.hidden){f=Object.assign({},def,{vista:'todas'});q='';buscar.value='';}}
  pinta();
  if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t)t.scrollIntoView();}
})();
"""


# ---------------------------------------------------------------- página

CSS = """
:root{color-scheme:light;--bg:#f4f6f9;--panel:#fff;--txt:#1f2733;--sub:#667085;--suave:#98a2b3;--borde:#e4e7ec;
--acento:#0a4d8c;--acento-bg:#eaf2fb;--th:#f2f5f9;--hover:#f8fafc;
--ok:#137333;--okbg:#e7f5ec;--ko:#b42318;--kobg:#fdeceb;--warn:#8a5a00;--warnbg:#fff5d9;--info:#0a4d8c;--infobg:#eaf2fb;
--prop:#6b3fa0;--propbg:#f2ecfa;--cita:#7a6a99;--code:#f2f4f7}
*{box-sizing:border-box}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.6 "Segoe UI",system-ui,-apple-system,sans-serif}
a{color:var(--acento)}
/* barra superior */
.barra{position:sticky;top:0;z-index:10;background:var(--panel);border-bottom:1px solid var(--borde);
padding:10px 20px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.barra .volver{color:var(--acento);text-decoration:none;font-weight:600;white-space:nowrap}
.barra .doc{color:var(--sub);font-size:13px;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.btn{font:inherit;font-size:13px;border:1px solid var(--borde);background:var(--panel);color:var(--txt);
padding:5px 12px;border-radius:999px;cursor:pointer;white-space:nowrap}
.btn:hover{border-color:var(--acento);color:var(--acento)}
.btn[aria-pressed=true]{background:var(--acento-bg);border-color:var(--acento);color:var(--acento)}
/* disposición */
.layout{display:grid;grid-template-columns:230px minmax(0,1fr);gap:28px;max-width:1320px;margin:0 auto;padding:24px 20px 40px}
nav.toc{position:sticky;top:72px;align-self:start;font-size:13px;max-height:calc(100vh - 90px);overflow:auto}
nav.toc b{display:block;color:var(--sub);text-transform:uppercase;font-size:11px;letter-spacing:.08em;margin:0 0 8px 10px}
nav.toc a{display:block;color:var(--txt);text-decoration:none;padding:5px 10px;border-left:2px solid transparent;line-height:1.35}
nav.toc a:hover{background:var(--hover)}
nav.toc a.activo{border-left-color:var(--acento);color:var(--acento);font-weight:600;background:var(--acento-bg)}
nav.toc a.anexo{color:var(--suave)}
main{min-width:0}
/* cabecera del documento */
.hero{background:var(--panel);border:1px solid var(--borde);border-radius:14px;padding:22px 28px;margin-bottom:18px}
.hero h1{font-size:22px;line-height:1.3;margin:0 0 4px}
.resumen{margin-top:14px;padding-top:14px;border-top:1px solid var(--borde);color:var(--sub);font-size:14px}
.resumen p{margin:4px 0}.resumen ul{margin:6px 0;padding-left:20px}
/* secciones */
.sec{background:var(--panel);border:1px solid var(--borde);border-radius:14px;padding:6px 28px 20px;margin-bottom:18px}
.sec h2{font-size:18px;margin:16px 0 12px;color:var(--txt)}
.sec h3{font-size:15px;margin:22px 0 8px;color:var(--acento);text-transform:none}
.sec h4{font-size:14px;margin:16px 0 6px}
.esencial{border:1px solid #c7dbf1;border-left:5px solid var(--acento);background:linear-gradient(180deg,#f7fbff,#fff 60%)}
.esencial ul{padding-left:20px}.esencial li{margin:5px 0}
details.anexo{padding:0 28px;background:#fbfcfd}
details.anexo summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:12px;padding:14px 0}
details.anexo summary::-webkit-details-marker{display:none}
details.anexo summary h2{font-size:15px;margin:0;color:var(--sub);font-weight:600;flex:1}
details.anexo summary::before{content:"▸";color:var(--suave);transition:transform .15s}
details.anexo[open] summary::before{transform:rotate(90deg)}
details.anexo .pista{font-size:12px;color:var(--suave)}
details.anexo[open] .pista{visibility:hidden}
details.anexo .sec-cuerpo{padding-bottom:18px}
p{margin:8px 0}ul,ol{padding-left:22px}li{margin:3px 0}
blockquote{margin:12px 0;padding:10px 16px;background:var(--infobg);border-left:3px solid var(--info);border-radius:8px;font-size:14px}
blockquote p{margin:4px 0}
hr{border:0;border-top:1px solid var(--borde);margin:24px 0}
code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:12.5px;word-break:break-word}
pre{background:var(--code);padding:12px;border-radius:8px;overflow-x:auto}
/* tablas */
.tabla{overflow-x:auto;margin:12px 0 16px;border:1px solid var(--borde);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th{background:var(--th);text-align:left;font-weight:600;font-size:12.5px;color:var(--sub);text-transform:uppercase;letter-spacing:.03em}
th,td{padding:9px 12px;border-bottom:1px solid var(--borde);vertical-align:top}
td{min-width:70px}
tbody tr:last-child td{border-bottom:0}
tbody tr:hover{background:var(--hover)}
td:first-child{white-space:nowrap}
.ancha table{font-size:13px}
.clave td:first-child{width:200px;color:var(--sub);font-weight:600;white-space:normal}
/* evidencias ocultables */
.col-det,.cita{display:none}
body.evid .col-det{display:table-cell}
body.evid .cita{display:inline}
.cita{color:var(--cita);font-size:12px}
/* etiquetas */
.badge{display:inline-block;padding:1px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap;line-height:1.6}
.ok{color:var(--ok);background:var(--okbg)}.ko{color:var(--ko);background:var(--kobg)}
.warn{color:var(--warn);background:var(--warnbg)}.info{color:var(--info);background:var(--infobg)}
.prop{color:var(--prop);background:var(--propbg)}
.id{display:inline-block;font-family:Consolas,"Cascadia Mono",monospace;font-size:12px;font-weight:600;color:var(--acento);
background:var(--acento-bg);padding:0 6px;border-radius:5px;white-space:nowrap}
.tag{display:inline-block;padding:0 6px;border-radius:4px;font-size:11.5px;font-weight:700}
.tag-H{color:var(--ok);background:var(--okbg)}.tag-I{color:var(--info);background:var(--infobg)}.tag-SNP{color:var(--ko);background:var(--kobg)}
/* hallazgos */
.callout{list-style:none;margin:10px 0 10px -22px;padding:10px 14px;border-radius:10px;border:1px solid var(--borde);border-left-width:4px;background:var(--panel)}
p.callout{margin:10px 0}
.callout ul{margin:6px 0 0}
.callout.decision{border-left-color:var(--prop);background:#faf7fd}
.callout.contra{border-left-color:var(--ko);background:#fff8f7}
.callout.gap{border-left-color:#d08700;background:#fffbf0}
.callout.ambig{border-left-color:#2e7dbf;background:#f6faff}
.callout.reuse{border-left-color:var(--ok);background:#f5fbf7}
.callout.okk{border-left-color:var(--suave);background:#fafbfc}
.meta{color:var(--suave);font-size:12px;text-align:right;margin:4px 4px 0}
/* diagrama de la Vista de Capacidades */
.diag{margin:12px 0 20px;border:1px solid var(--borde);border-radius:12px;padding:14px 16px;background:#fcfcfd}
.diag-tit{font-weight:600;margin-bottom:6px}.diag-tit small{color:var(--sub);font-weight:400}
.diag-ley{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:4px 0 12px;font-size:12px;color:var(--sub)}
.diag-scroll{overflow-x:auto}.diag-lienzo{min-width:640px}
.capa-tit{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--sub);border-top:1px dashed #cfd5dd;padding:6px 2px 4px;margin-top:6px}
.vs-marco{background:#fdf1dc;border:1px solid #e0b46a;border-radius:10px;padding:12px 10px}
.diag-fila{display:grid;align-items:stretch}
.chev{background:#f9d9a6;border:0;min-height:74px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
padding:8px 30px 8px 30px;font-size:13px;font-weight:600;line-height:1.3;clip-path:polygon(0 0,calc(100% - 18px) 0,100% 50%,calc(100% - 18px) 100%,0 100%,18px 50%)}
.chev .vs-id{font-family:Consolas,monospace;font-size:11px;color:#8a5a00;font-weight:700}
.flow{display:flex;align-items:center;justify-content:center;position:relative}
.flow::before{content:"";position:absolute;left:2px;right:8px;top:50%;border-top:2px dashed #444}
.flow::after{content:"";position:absolute;right:2px;top:calc(50% - 5px);border-left:8px solid #444;border-top:5px solid transparent;border-bottom:5px solid transparent}
.flow span{position:relative;top:-14px;font-size:10px;color:var(--sub)}
.sd-fila{align-items:start}
.sd-col{display:flex;flex-direction:column;gap:8px}
.trig{text-align:center;font-size:10.5px;color:var(--sub);border-left:0;margin:2px 0 0;position:relative}
.sd{display:flex;flex-direction:column;gap:1px;border:1.5px solid;border-radius:8px;padding:7px 10px;font-size:12.5px;line-height:1.3}
.sd b{font-weight:600}
.sd-st{font-size:10px;opacity:.75}
.sd-te{font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.04em}
.sd-est{font-size:10.5px;font-weight:600;color:var(--prop)}
.sd-T{background:#f7c27f;border-color:#d98c2b;color:#4d2a00}
.sd-E{background:#fdebcc;border-color:#e3c48f;color:#5c4520}
.sd-X{background:#e8ebf0;border-color:#7d8799;color:#283040;border-style:dotted}
.sd-prop{border-style:dashed}
.sd{position:relative}
[data-tip]{cursor:help}
[data-tip]:focus-visible{outline:2px solid #2563eb;outline-offset:2px}
.duda-badge{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:#c2410c;color:#fff;font-size:10.5px;font-weight:700;line-height:1;margin-left:5px;vertical-align:middle;font-style:normal}
.sd>.duda-badge,.sd-head>.duda-badge{position:absolute;top:-8px;left:-8px;margin:0;box-shadow:0 0 0 2px #fff}
.sd.con-duda{box-shadow:0 0 0 2px rgba(194,65,12,.35)}
.sd-head{display:flex;flex-direction:column;align-items:center;gap:1px}
.chev{position:relative}
.chev>.duda-badge{position:absolute;top:-6px;right:14px;margin:0}
.so-duda{border-color:#c2410c!important;border-width:1.5px!important}
.so .duda-badge{min-width:15px;height:15px;font-size:9.5px;margin-left:4px}
.pre-ref{cursor:help}
.pre-ref.abierta{box-shadow:inset 0 -2px 0 #c2410c}
#tip{position:fixed;z-index:1000;display:none;max-width:380px;background:#1f2430;color:#f3f4f6;border-radius:8px;padding:10px 12px;font-size:12.5px;line-height:1.45;box-shadow:0 8px 28px rgba(0,0,0,.28);text-align:left}
#tip .tip-t{font-weight:700;font-size:13px}
#tip .tip-s{opacity:.75;font-size:11.5px}
#tip p{margin:6px 0 0}
#tip .tip-d{margin-top:8px;border-top:1px solid rgba(255,255,255,.18);padding-top:6px}
#tip .tip-d ul{margin:4px 0 0;padding-left:16px}
#tip .tip-d li{margin:2px 0}
#tip .tip-alt{margin-top:8px;color:#fde68a}
#tip .tip-w{margin-top:6px;color:#fdba74}
#tip .tip-ok{margin-top:8px;color:#86efac;font-size:11.5px}
.cert{display:inline-block;margin-top:3px;padding:0 6px;border-radius:4px;font-size:10px;font-weight:600;line-height:16px}
.cert.c-M{background:#fef3c7;color:#92400e;border:1px solid #f59e0b}
.cert.c-B{background:#fee2e2;color:#991b1b;border:1px solid #ef4444}
.cert-dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;vertical-align:middle}
.cert-dot.c-M{background:#f59e0b}.cert-dot.c-B{background:#ef4444}
#tip{max-width:440px}
#tip .tip-cert{margin-top:6px;padding:4px 8px;border-radius:5px;font-size:12px}
#tip .tip-cert.c-A{background:rgba(134,239,172,.15);color:#bbf7d0}
#tip .tip-cert.c-M{background:rgba(245,158,11,.18);color:#fde68a}
#tip .tip-cert.c-B{background:rgba(239,68,68,.2);color:#fecaca}
#tip .tip-alts{color:#e0e7ff}
#tip .tip-pin{margin-top:8px;opacity:.55;font-size:10.5px}
@media print{#tip{display:none!important}}
.te{display:inline-block;padding:0 8px;border-radius:6px;border:1.5px solid;font-size:11.5px;font-weight:700;white-space:nowrap}
.te-T{background:#f7c27f;border-color:#d98c2b;color:#4d2a00}.te-E{background:#fdebcc;border-color:#e3c48f;color:#5c4520}.te-X{background:#e8ebf0;border-color:#7d8799;color:#283040}
.sd.mini{display:inline-flex;padding:2px 10px;font-size:12px;font-weight:600}
/* diagrama de la Vista de Realización de Capacidades */
.sdr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;align-items:start}
.sdr{position:relative;align-items:center;text-align:center;padding:8px 10px 12px;border-radius:6px;border-width:1px}
.sdr-ico{position:absolute;top:4px;right:7px;font-size:13px;opacity:.7}
.so-lista{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}
.so{display:inline-flex;align-items:center;justify-content:center;text-align:center;min-width:120px;max-width:170px;min-height:46px;
padding:6px 14px;border-radius:999px;background:#fbf08a;border:1px solid #c9b52a;color:#333;font-size:12px;line-height:1.25;font-weight:500}
.so.mini{min-width:0;min-height:0;padding:2px 10px}
.ley-txt{margin-left:4px}
details.matriz{margin-top:14px}
details.matriz summary{cursor:pointer;font-size:13px;color:var(--sub);font-weight:600}
details.matriz td:first-child{white-space:normal;min-width:220px}
.m-vs{text-align:center}.m-vs small{display:block;text-transform:none;font-weight:400;letter-spacing:0;font-size:11px}
.m-c{text-align:center;vertical-align:middle;font-size:15px;color:#8a5a00}.m-n{color:var(--sub);font-size:13px}
/* diagramas de las vistas de Motivación y de Acciones Estratégicas */
.mo-fila{display:flex;flex-wrap:wrap;gap:10px;align-items:stretch;padding:4px 0 8px}
.mo{position:relative;display:flex;flex-direction:column;gap:2px;flex:1 1 200px;max-width:320px;border:1.5px solid;border-radius:8px;
padding:8px 11px;font-size:12.5px;line-height:1.3;transition:opacity .12s,box-shadow .12s}
.mo b{font-weight:600}
.mo-st{font-size:10px;opacity:.75}
.mo-id{font-family:Consolas,monospace;font-size:11px;font-weight:700;opacity:.85}
.mo-est{font-size:10.5px;font-weight:700;color:var(--prop)}
.mo-chips{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
.mo-chip{font-size:10.5px;background:rgba(255,255,255,.65);border:1px solid rgba(0,0,0,.12);border-radius:5px;padding:0 6px;font-family:Consolas,monospace}
.mo-chip i{font-style:normal;font-family:"Segoe UI",system-ui,sans-serif;opacity:.7}
.mo-STK,.mo-DRV,.mo-GOL,.mo-REQ{background:#e9e2f7;border-color:#9a83c9;color:#2f1f4d}
.mo-GOL{border-radius:22px}
.mo-REQ{border-radius:3px}
.mo-CoA{background:#fbe3bf;border-color:#d9a24f;color:#4d3210;border-radius:16px}
.mo-prop{border-style:dashed}
.mo.mini{display:inline-flex;flex:none;padding:2px 10px;font-size:12px;font-weight:600}
.mo>.duda-badge{position:absolute;top:-8px;left:-8px;margin:0;box-shadow:0 0 0 2px #fff}
.mo.con-duda{box-shadow:0 0 0 2px rgba(194,65,12,.35)}
.mo-dim .hl{opacity:.32}
.mo-dim .hl.mo-act,.mo-dim .hl.mo-rel{opacity:1}
.mo.mo-act{box-shadow:0 0 0 3px rgba(37,99,235,.55)}
.mo.mo-rel{box-shadow:0 0 0 2px rgba(37,99,235,.45)}
.chev.mo-act,.chev.mo-rel{filter:saturate(1.6) brightness(.95)}
.vs-raiz{font-size:12.5px;font-weight:600;margin:0 0 8px;color:#5c3d00}
.vs-raiz .vs-id{font-family:Consolas,monospace;font-size:11px;color:#8a5a00}
.vs-asoc{text-align:center;font-size:10.5px;color:var(--sub);padding-top:6px;font-family:Consolas,monospace}
@media print{.mo{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
@media print{.diag{break-inside:avoid}.chev,.sd{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
footer{color:var(--suave);font-size:12px;text-align:center;padding:8px 16px 24px}
/* índice */
.portada{background:var(--panel);border:1px solid var(--borde);border-radius:14px;padding:24px 28px;margin-bottom:22px}
.portada h1{margin:0 0 6px;font-size:24px}.portada p{color:var(--sub);margin:4px 0}
.fase{margin:0 0 26px}
.fase h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--sub);margin:0 0 10px;display:flex;align-items:center;gap:10px}
.fase h2 .num{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--acento);color:#fff;font-size:12px;letter-spacing:0}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.card{display:flex;flex-direction:column;gap:6px;border:1px solid var(--borde);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--txt);background:var(--panel);transition:border-color .15s,box-shadow .15s}
.card:hover{border-color:var(--acento);box-shadow:0 2px 10px rgba(10,77,140,.08)}
.card b{font-size:15px;line-height:1.35}
.card .estado{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.card small{color:var(--suave);font-size:12px}
.card.pendiente{opacity:.6;background:#fafbfc}
@media (max-width:900px){.layout{grid-template-columns:1fr;padding:16px}nav.toc{display:none}
.sec,.hero,details.anexo,.portada{padding-left:16px;padding-right:16px}.barra .doc{display:none}}
@media print{.barra,nav.toc{display:none}.layout{display:block;padding:0}.sec,.hero{border:0;break-inside:auto}
.col-det{display:table-cell!important}.cita{display:inline!important}body{background:#fff}}
"""

JS = """
(function(){
  var t=document.createElement('div');t.id='tip';t.setAttribute('role','tooltip');document.body.appendChild(t);
  var cur=null,fijo=false;
  function show(el){cur=el;t.innerHTML=el.getAttribute('data-tip')+(fijo?'<div class="tip-pin">Fijada · pulsa fuera o Esc para cerrar</div>':'<div class="tip-pin">Pulsa para fijarla</div>');
    t.style.display='block';var r=el.getBoundingClientRect(),w=t.offsetWidth,h=t.offsetHeight;
    var x=Math.max(8,Math.min(r.left+r.width/2-w/2,window.innerWidth-w-8)),y=r.bottom+8;
    if(y+h>window.innerHeight-8)y=Math.max(8,r.top-h-8);t.style.left=x+'px';t.style.top=y+'px';}
  function hide(){if(fijo)return;t.style.display='none';cur=null;}
  document.addEventListener('mouseover',function(e){if(fijo)return;var el=e.target.closest('[data-tip]');if(el&&el!==cur)show(el);});
  document.addEventListener('mouseout',function(e){var el=e.target.closest('[data-tip]');if(el&&!(e.relatedTarget&&el.contains(e.relatedTarget)))hide();});
  document.addEventListener('focusin',function(e){var el=e.target.closest('[data-tip]');if(el&&!fijo)show(el);});
  document.addEventListener('focusout',function(){hide();});
  document.addEventListener('click',function(e){var el=e.target.closest('[data-tip]');
    if(el){e.stopPropagation();if(fijo&&cur===el){fijo=false;hide();}else{fijo=true;show(el);}}
    else if(!t.contains(e.target)&&fijo){fijo=false;hide();}});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){fijo=false;hide();}
    if((e.key==='Enter'||e.key===' ')&&document.activeElement&&document.activeElement.hasAttribute('data-tip')){e.preventDefault();document.activeElement.click();}});
  window.addEventListener('scroll',function(){if(!fijo)hide();else if(cur)show(cur);},true);
})();
(function(){
  function limpia(){document.querySelectorAll('.mo-dim').forEach(function(x){x.classList.remove('mo-dim')});
    document.querySelectorAll('.mo-act,.mo-rel').forEach(function(x){x.classList.remove('mo-act','mo-rel')});}
  function marca(el){limpia();if(!el)return;var d=el.closest('.diag');if(!d)return;d.classList.add('mo-dim');el.classList.add('mo-act');
    (el.getAttribute('data-rel')||'').split(' ').forEach(function(id){if(id)d.querySelectorAll('.hl[data-id="'+id+'"]').forEach(function(x){x.classList.add('mo-rel')});});}
  document.addEventListener('mouseover',function(e){marca(e.target.closest('.hl[data-id]'));});
  document.addEventListener('focusin',function(e){marca(e.target.closest('.hl[data-id]'));});
})();
(function(){
  var b=document.getElementById('evid'),k='compass-evidencias';
  function set(on){document.body.classList.toggle('evid',on);if(b){b.setAttribute('aria-pressed',on?'true':'false');
    b.textContent=on?'Ocultar evidencias':'Mostrar evidencias';}try{localStorage.setItem(k,on?'1':'0')}catch(e){}}
  var on=false;try{on=localStorage.getItem(k)==='1'}catch(e){}
  if(b){set(on);b.onclick=function(){set(!document.body.classList.contains('evid'))};}
  var p=document.getElementById('imprimir');if(p)p.onclick=function(){window.print()};
  window.addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true})});
  document.querySelectorAll('nav.toc a').forEach(function(a){a.addEventListener('click',function(){
    var d=document.getElementById(a.getAttribute('href').slice(1));if(d&&d.tagName==='DETAILS')d.open=true;})});
  var links={};document.querySelectorAll('nav.toc a').forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting){var id=e.target.id||(e.target.closest('details')||{}).id;
      Object.values(links).forEach(function(l){l.classList.remove('activo')});if(links[id])links[id].classList.add('activo');}})},
    {rootMargin:'-80px 0px -70% 0px'});
    document.querySelectorAll('section.sec h2[id], details.anexo').forEach(function(h){io.observe(h)});}
})();
"""


def pagina(titulo: str, cuerpo: str, toc: list[tuple[str, str]], ruta: str, inicio: str, iniciativa: str,
           botones: bool = True) -> str:
    enlaces = []
    for a, t in toc:
        clase = ' class="anexo"' if ANEXO.match(t) else ""
        texto = html.escape(re.sub(r"^\d+\.\s*", "", t))
        enlaces.append(f'<a href="#{a}"{clase}>{texto}</a>')
    nav = "".join(enlaces)
    nav_html = f'<nav class="toc"><b>En esta página</b>{nav}</nav>' if toc else ""
    layout = "layout" if toc else "layout sin-toc"
    estilo_sin_toc = "<style>.sin-toc{grid-template-columns:minmax(0,1fr);max-width:1100px}</style>" if not toc else ""
    acciones = ('<button class="btn" id="evid" type="button" aria-pressed="false">Mostrar evidencias</button>'
                '<button class="btn" id="imprimir" type="button">Imprimir</button>') if botones else ""
    volver = f'<a class="volver" href="{inicio}">← Entregables</a>' if botones else f'<span class="volver">{html.escape(iniciativa)}</span>'
    doc = f'<span class="doc">{html.escape(iniciativa)} · {html.escape(titulo)}</span>' if botones else ""
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>{html.escape(titulo)}</title><style>{CSS}{CSS_PQ}</style>{estilo_sin_toc}</head>
<body><div class="barra">{volver}{doc}{acciones}</div>
<div class="{layout}">{nav_html}<main>{cuerpo}</main></div>
<footer>Uso interno · Generado localmente el {date.today():%Y-%m-%d} desde <code>{html.escape(ruta)}</code> · La fuente de verdad es el Markdown.</footer>
<script>{JS}{JS_PQ}</script>
</body></html>"""


def _titulo(md: str, defecto: str) -> str:
    m = re.search(r"^#\s+(.+)$", md, flags=re.M)
    return re.sub(r"[`*]", "", m.group(1)).strip() if m else defecto


def _titulo_corto(titulo: str) -> str:
    """'01 - INI-x - Nombre - Vista de Motivación' → 'Vista de Motivación'; 'Informe — INI-x' → 'Informe'."""
    partes = [p.strip() for p in titulo.split(" - ")]
    if len(partes) >= 3:
        return partes[-1]
    return re.split(r"\s+[—–]\s+", titulo)[0].strip()


def _ultimo(patron: str, md: str) -> str:
    hallados = re.findall(patron, md)
    return hallados[-1] if hallados else ""


FASES = [
    ("1", "Calidad del documento funcional", lambda r: r.startswith("02-analisis/") and
        any(k in r for k in ("informe-calidad", "preguntas-reunion", "df-consolidado"))),
    ("2", "Vistas de arquitectura de negocio", lambda r: r.startswith("03-vistas/")),
    ("3", "Mapeo BIAN", lambda r: r.startswith("04-mapeo-bian/")),
    ("", "Seguimiento de la iniciativa", lambda r: True),
]


def generar(carpeta: Path) -> Path:
    carpeta = carpeta.resolve()
    ficheros: list[Path] = []
    for elem in INCLUIR:
        p = carpeta / elem
        if p.is_file():
            ficheros.append(p)
        elif p.is_dir():
            ficheros += sorted(p.rglob("*.md"))

    _cargar_contexto(carpeta)
    salida = carpeta / "02-analisis" / "html"
    salida.mkdir(parents=True, exist_ok=True)
    usados: set[str] = set()
    grupos: dict[str, list[str]] = {f[0]: [] for f in FASES}
    resumen_ficha = ""
    for md_path in ficheros:
        rel = md_path.relative_to(carpeta)
        md = md_path.read_text(encoding="utf-8")
        toc: list[tuple[str, str]] = []
        cuerpo_md = md_a_html(md, toc)
        if "vista-motivacion" in md_path.stem:
            cuerpo_md = _insertar_diagrama(cuerpo_md, _diagrama_motivacion(md))
        elif "vista-acciones-estrategicas" in md_path.stem:
            cuerpo_md = _insertar_diagrama(cuerpo_md, _diagrama_estrategia(md))
        cuerpo = estructurar(cuerpo_md)
        if md_path.stem == "preguntas-abiertas":
            cuerpo = _integrar_tablero(cuerpo, toc, md)
        elif rel.parts[0] == "02-analisis":
            cuerpo = _estado_vivo(cuerpo)
        nombre = md_path.stem + ".html"
        if nombre in usados:  # mismo nombre en dos carpetas: se antepone la carpeta
            nombre = "_".join(rel.with_suffix(".html").parts)
        usados.add(nombre)
        titulo = _titulo(md, rel.stem)
        (salida / nombre).write_text(
            pagina(_titulo_corto(titulo), cuerpo, toc, rel.as_posix(), "index.html", carpeta.name), encoding="utf-8")

        # Tarjeta del índice
        chips = []
        ver = re.search(r"\*\*Veredicto\*\*:\s*\**\s*(NO ACEPTABLE|ACEPTABLE)", md)
        if ver:
            chips.append(_inline(ver.group(1)))
        estado = _ultimo(r"Estado\**:\s*\**\s*(BORRADOR CONDICIONADO|BORRADOR|EN REVISIÓN|VALIDADO)", md)
        if estado:
            chips.append(_inline(estado))
        pendiente = "Pendiente de ejecutar" in md or "Pendiente de generar" in md
        if pendiente:
            chips = ['<span class="badge info">Pendiente</span>']
        version = _ultimo(r"Versi[óo]n\**:\s*\**\s*v?([\d.]+\d)", md)
        fecha = _ultimo(r"Fecha\**:\s*\**\s*(\d{4}-\d{2}-\d{2})", md)
        meta = " · ".join(x for x in (f"v{version}" if version else "", fecha) if x)
        tarjeta = (f'<a class="card{" pendiente" if pendiente else ""}" href="{nombre}"><b>{html.escape(_titulo_corto(titulo))}</b>'
                   f'<span class="estado">{"".join(chips)}</span><small>{html.escape(meta or rel.as_posix())}</small></a>')
        r = rel.as_posix()
        for clave, _, pertenece in FASES:
            if pertenece(r):
                grupos[clave].append(tarjeta)
                break
        if r == "00-ficha-iniciativa.md":
            resumen_ficha = re.sub(r"^Ficha de iniciativa\s*[—–-]\s*", "", _titulo(md, carpeta.name))

    secciones = ""
    for clave, nombre, _ in FASES:
        if not grupos[clave]:
            continue
        num = f'<span class="num">{clave}</span>' if clave else ""
        secciones += (f'<div class="fase"><h2>{num}{html.escape(nombre)}</h2>'
                      f'<div class="cards">{"".join(grupos[clave])}</div></div>')
    portada = (f'<div class="portada"><h1>{html.escape(carpeta.name)}</h1>'
               f'<p>{html.escape(resumen_ficha) if resumen_ficha else "Entregables de la iniciativa"}</p>'
               f'<p>Entregables en el orden del flujo de trabajo: calidad del documento funcional → vistas → mapeo BIAN.</p></div>')
    (salida / "index.html").write_text(
        pagina("Entregables", portada + secciones, [], "index", "index.html", carpeta.name, botones=False), encoding="utf-8")
    return salida / "index.html"


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Uso: python scripts/generar-html.py iniciativas/<ID>-<nombre>")
    print(f"HTML generado: {generar(Path(sys.argv[1]))}")
