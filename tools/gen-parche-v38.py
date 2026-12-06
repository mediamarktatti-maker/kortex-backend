#!/usr/bin/env python3
"""Genera aplicar-parche-v38.py a partir de aplicar-parche-v37.py.

P1: spec — el directo (1.648 flujos) trae B270 NUEVO (POST
     /public/invite/{slug}/click, publico, 2x 200) + 17 estado
     inferido->observado + 20 implementacion persistido->real_local
     (resumenes recomputados desde las listas; la deriva U01 —
     inferido en endpoints.json, observado en endpoints-estado.json
     — es preexistente y NO se toca). Router 305 -> 306.
P2: docs nuevos `silencio-189-v38.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, decimocuarta vez consecutiva; gap
     18,741/18,054 s — en rango, sin aviso —; el device_id /
     install_id se MANTIENE en 27af5841... (7a/8a pasada consecutiva
     con el nuevo valor; causa del cambio de v35 NO VERIFICADA);
     leccion v38: el cp -a de packed/ puede detenerse a mitad sin
     avisar — verificar con diff de find o rsync -a),
     `k07-efimero-v38.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v37; JWKS 23a ventana sin rotacion; LM K01 18:39:38 GMT (LAX,
     nueva generacion), K02 21:55:30 GMT (SJC, EXPIRED, nueva
     generacion); NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
     respuestas Clerk; redaccion Authorization: aplicada por 5a vez),
     `mi-uso-implementacion-v38.md` (B198 409 NO_BILLING_ACCOUNT,
     B165 PUT con revision optimista 409 REVISION_CONFLICT, B48
     correccion: objeto completo + revision y generation juntas) y
     `directo-implementacion-v38.md` (B270 nuevo, 19 endpoints a
     real_local, B90 ticket 22 chars, B146 puerta por Authorization,
     B91 stream vacio confirmado, AutoBlur 0 en 3 capturas).
     Sin doc de release: el release /health sigue fc04fdd
     (verificado en vivo 2026-12-06 21:50:20 UTC, uptime 28477 s,
     72 B; sin redespliegue desde v37) y /widgets/health sigue en
     puerta + 404 NestJS.
P3: server.py — VERSION v37 -> v38; comentario del gate actualizado;
     loader DIRECTO_BODIES (datos/directo-bodies.json, 4 claves) +
     helpers `_cp_ahora_iso_off` y `_directo_view`/`_directo_body`;
     ESPECIAL +18 ids; CAPTURA_PRO_ESPECIAL +B165;
     CAPTURA_DIRECTO_ESPECIAL nuevo (18 ids) + dispatch +
     metodo `_captura_directo` (B04/B104/B110/B112/B113/B114/B116/
     B117/B118/B119/B132/B133/B193/B57/B59/B70/B73/N05/B270);
     B47/B48 con generation + objeto completo; B162/B164 con
     override de workflow; B165 PUT con revision optimista;
     B198 409 NO_BILLING_ACCOUNT; B90 ticket 22 chars nanoid;
     B146 puerta por Authorization (200 con sesion, 500 sin ella);
     B98/B110 -> solo B98 (B110 es directo); _local_path rama
     /public/; asserts 305 -> 306. Router 306/306.
P4: tests — literales de cabecera v37 -> v38 en test_49..test_66
     (count=17, verificado con grep -c); test_13 router 306
     (total 306, locales 283, impl 160/121); test_14 acepta 409 y
     282 requests; test_17 ticket 22 chars; test_18 B198 409 41 B;
     test_41 regex ticket 22 chars; test_66 B48 objeto completo +
     generation + ticket 22; nuevos test_67 (silencio v38 + K07 +
     X-Clerk-Cell + release fc04fdd + mi-uso/directo) y test_68
     (B198/B165/B48/B146/B90/B110/B59/B104/N05/B70/B73/B132/B133/
     B112/B270/B57); run_tests.py 281/281 -> 282/282 y 305/305 ->
     306/306 en RESULTADOS.md.
P5: README titulo v38 + parrafo v38 (incluye el directo que LLEGO
     con B270 y los 19 endpoints a real_local, el ticket de 22
     caracteres, la desaparicion de X-Clerk-Cell y el device_id que
     se mantiene en 27af5841 7a/8a pasada consecutiva).

Metodo anti-escape (leccion v33): los textos viejos con comillas,
barras o saltos de linea NO se transcriben a mano: se extraen del
fichero real en tiempo de generacion (por ancla unica) y se emiten
con repr(). Los textos nuevos se construyen con .replace() sobre el
viejo o con literales triples sin backslashes.
Leccion v34 (swap_doc): los docs embebidos se emiten como r\"\"\"...\"\"\";
el patron debe casar `= r\"\"\"` (no `= \"\"\"`).
Leccion v34 (conteos): al contar ocurrencias de un literal que es
prefijo de una cadena larga, contar sin las comillas de cierre; y
revisar que el ancla de un parrafo no deje fuera su prefijo
(`**vNN establece`).
Leccion v35 (generadores): nunca emitir rutas Windows con barras
invertidas en un script generado: usar barras normales (`C:/...`).
Leccion v36 (conteos): el conteo de literales de cabecera en
test_server.py crece con cada test nuevo: en v38 es 17
(test_49..test_66) — verificado con `grep -c` antes de fijar el
`count=` del parche.
Leccion v37 (span): al sustituir un texto viejo extraido por `span`,
el texto nuevo debe terminar exactamente igual que el viejo (con o
sin `\\n` final); verificarlo en los 3 casos (linea sola, bloque
con ancla de fin, bloque con comentario de cierre).
"""
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "aplicar-parche-v37.py")
DST = os.path.join(BASE, "aplicar-parche-v38.py")
Q = chr(39) * 3  # ''' para emitir en el fichero generado

with open(SRC, encoding="utf-8") as f:
    txt = f.read()
with open(os.path.join(BASE, "server.py"), encoding="utf-8") as f:
    SRV = f.read()
with open(os.path.join(BASE, "tests", "test_server.py"), encoding="utf-8") as f:
    TST = f.read()
with open(os.path.join(BASE, "tests", "run_tests.py"), encoding="utf-8") as f:
    RUN = f.read()
with open(os.path.join(BASE, "README.md"), encoding="utf-8") as f:
    RDM = f.read()

# --- Cuerpos del directo (datos/directo-bodies.json) ----------------------
# Se construyen desde las muestras redactadas (captura-pro/) con
# neutralizacion del contenido personal de javier (ver
# directo-implementacion-v38.md §5). El parche escribe el JSON; el
# servidor lo carga como DIRECTO_BODIES (4 claves: B04, B112, VIEW, B70).
_muestras_d = json.load(open(os.path.join(
    BASE, "captura-pro", "muestras-directo.json"), encoding="utf-8"))
_muestras_v38 = json.load(open(os.path.join(
    BASE, "captura-pro", "muestras-directo-v38.json"), encoding="utf-8"))
_b04 = _muestras_v38["B04_onboarding_progress"][0]["response_json"]
_b04["progress"]["user_id"] = "{{UUID_USER}}"
_ans = _b04["progress"]["state"]["answers"]
_ans["name"] = ""
_ans["platforms"] = []
_ans["categories"] = []
_ans["found_via"] = ""
_created = _b04["progress"]["state"]["created"]
_created["name_saved"] = ""
_created["workflow_prep"] = "{{UUID_WORKFLOW}}"
_b112 = _muestras_v38["B112_prep"][0]["response_json"]
_b112["prep"]["title"] = None
_b112["prep"]["category"] = None
_view = _muestras_d["muestras"]["POST /v1/stream-manager/scan"]["resp_redacted"]["view"]
_qids = ["33333333-3333-4333-8333-33333333333%d" % i for i in range(1, 7)]
for _q, _qid in zip(_view["questions"], _qids):
    _q["id"] = _qid
    _q["guess"] = None
_view["plays"][0]["id"] = "44444444-4444-4444-8444-444444444444"
_view["scanned_at"] = None  # lo pone _directo_view en cada llamada
_b70 = _muestras_v38["B70_rtctx_dexter"][0]["response_json"]["dexter_context"]
DIRECTO_BODIES = {"B04": _b04, "B112": _b112, "VIEW": _view, "B70": _b70}
DIRECTO_BODIES_JSON = json.dumps(DIRECTO_BODIES, ensure_ascii=False, indent=1)
assert '"""' not in DIRECTO_BODIES_JSON
assert _b04["progress"]["state"]["answers"]["name"] == ""
assert _view["questions"][3]["guess"] is None
assert _view["scanned_at"] is None


def rep(old, new, count=1):
    global txt
    assert txt.count(old) == count, (
        f"{old[:70]!r} aparece {txt.count(old)} veces (esperadas {count})")
    txt = txt.replace(old, new)


def span(src, start_anchor, end_anchor=None, include_end=True):
    """Extrae el texto entre dos anclas literales (end exclusivo si se da)."""
    assert src.count(start_anchor) == 1, \
        f"ancla inicio no unica: {start_anchor[:60]!r} ({src.count(start_anchor)})"
    i = src.find(start_anchor)
    if end_anchor is None:
        j = src.find("\n", i)
        return src[i:j + 1]
    j = src.find(end_anchor, i)
    assert j >= 0, f"ancla fin no encontrada: {end_anchor[:60]!r}"
    return src[i:j + (len(end_anchor) if include_end else 0)]


# --- P1: spec (bloque NUEVO, sustituye el P1 de v37 entero) --------------
p1_start = txt.find("# --- P1: spec")
assert p1_start >= 0, "no se encontro el bloque P1 viejo de v37"
p1_end = txt.find("# --- P2: docs nuevos", p1_start)
assert p1_end >= 0, "no se encontro la cabecera P2"
p1_block = '''# --- P1: spec (directo: B270 nuevo + 17 estado inferido->observado, 20 impl persistido->real_local) ---
spec_path = os.path.join(BASE, "endpoints.json")
estado_path = os.path.join(BASE, "endpoints-estado.json")
backup(spec_path)
backup(estado_path)
ESTADO_OBS = ["B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117", "B118", "B119", "B132", "B133", "B193", "B57", "B70", "B73", "B198"]
IMPL_REAL = ["B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117", "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70", "B73", "N05", "B165", "B270"]
B270_SPEC = {
    "id": "B270", "grupo": "backend", "metodo": "POST",
    "ruta": "/public/invite/{slug}/click",
    "base": "https://dexter-backend-prod.up.railway.app",
    "estado": "observado",
    "call_site": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)",
    "headers_requeridos": [],
    "body": {"origen": "observado_directo", "formato": "sin cuerpo", "campos": []},
    "respuesta": {"origen": "observado_directo",
                  "campos_leidos_por_el_cliente": ["ok (boolean)"],
                  "descripcion": "200 {ok:true} (11 B), 2x en la captura del directo 2026-12-06, sin Authorization ni X-API-Key."},
    "errores_tratamiento_cliente": [],
    "timeout_reintentos": None,
    "notas": "Endpoint publico de invite; sin literal en el codigo del cliente (no es una ruta llamada por el cliente, es un enlace publico). Observado en la captura del directo 2026-12-06 (2x 200).",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {"encontrado": False, "detalle": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)"},
}
B270_EST = {"estado": "observado", "grupo": "backend", "id": "B270",
            "implementacion": "real_local", "local": True, "metodo": "POST",
            "ruta": "/public/invite/{slug}/click"}
with open(spec_path, encoding="utf-8") as f:
    spec = json.load(f)
assert not any(e["id"] == "B270" for e in spec["endpoints"]), "B270 ya existe en endpoints.json"
spec["endpoints"].append(B270_SPEC)
spec["discrepancias_sin_literal"].append(
    {"id": "B270", "metodo": "POST", "ruta": "/public/invite/{slug}/click",
     "detalle": "Sin literal en el codigo del cliente (endpoint publico de invite; observado en la captura del directo 2026-12-06, 2x 200)"})
for ep in spec["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
spec["totales"]["endpoints"] = len(spec["endpoints"])
spec["totales"]["por_grupo"] = {
    k: sum(1 for e in spec["endpoints"] if e["grupo"] == k)
    for k in spec["totales"]["por_grupo"]}
spec["totales"]["por_estado"] = {
    "inferido": sum(1 for e in spec["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in spec["endpoints"] if e["estado"] == "observado")}
spec["totales"]["por_metodo"] = {
    k: sum(1 for e in spec["endpoints"] if e["metodo"] == k)
    for k in spec["totales"]["por_metodo"]}
spec["totales"]["con_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if e["literal_en_cliente_js"]["encontrado"])
spec["totales"]["sin_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if not e["literal_en_cliente_js"]["encontrado"])
with open(estado_path, encoding="utf-8") as f:
    est = json.load(f)
assert not any(e["id"] == "B270" for e in est["endpoints"]), "B270 ya existe en endpoints-estado.json"
for ep in est["endpoints"]:
    if ep["id"] in ESTADO_OBS:
        assert ep["estado"] == "inferido", ep["id"]
        ep["estado"] = "observado"
    if ep["id"] in IMPL_REAL:
        assert ep["implementacion"] == "persistido", ep["id"]
        ep["implementacion"] = "real_local"
est["endpoints"].append(B270_EST)
est["resumen"]["total"] = len(est["endpoints"])
est["resumen"]["por_grupo"] = {
    k: sum(1 for e in est["endpoints"] if e["grupo"] == k)
    for k in est["resumen"]["por_grupo"]}
est["resumen"]["por_estado"] = {
    "inferido": sum(1 for e in est["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in est["endpoints"] if e["estado"] == "observado")}
impl_orden = ["501_sin_clave", "externo_501", "no_http", "persistido", "real_local", "sin_implementar"]
est["resumen"]["por_implementacion"] = {
    k: sum(1 for e in est["endpoints"] if e["implementacion"] == k) for k in impl_orden}
est["resumen"]["local_http"] = sum(1 for e in est["endpoints"] if e["local"])
with open(spec_path, "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write("\\n")
with open(estado_path, "w", encoding="utf-8") as f:
    json.dump(est, f, ensure_ascii=False, indent=1)
    f.write("\\n")

'''
txt = txt[:p1_start] + p1_block + txt[p1_end:]

# --- P2: docs embebidos (sustitucion entera) ---------------------------
def swap_doc(var, path):
    global txt
    with open(os.path.join(BASE, path), encoding="utf-8") as f:
        content = f.read()
    pat = re.compile(re.escape(var) + r' = r""".*?"""\n', re.S)
    m = pat.search(txt)
    assert m, f"no se encontro {var}"
    txt = txt[:m.start()] + f'{var} = r"""{content}"""\n' + txt[m.end():]


swap_doc("doc_silencio", "silencio-189-v38.md")
swap_doc("doc_k07", "k07-efimero-v38.md")
# doc_captura de v37 se sustituye por doc_mi_uso + doc_directo.
with open(os.path.join(BASE, "mi-uso-implementacion-v38.md"),
          encoding="utf-8") as f:
    doc_mi_uso_content = f.read()
with open(os.path.join(BASE, "directo-implementacion-v38.md"),
          encoding="utf-8") as f:
    doc_directo_content = f.read()
cap_def = span(txt, 'doc_captura = r"""', '"""\n')
cap_new = (f'doc_mi_uso = r"""{doc_mi_uso_content}"""\n'
           f'\ndoc_directo = r"""{doc_directo_content}"""\n')
assert cap_new.endswith('"""\n') == cap_def.endswith('"""\n')
txt = txt.replace(cap_def, cap_new)
rep('open(os.path.join(BASE, "silencio-189-v37.md"), "w", encoding="utf-8")',
    'open(os.path.join(BASE, "silencio-189-v38.md"), "w", encoding="utf-8")')
rep('open(os.path.join(BASE, "k07-efimero-v37.md"), "w", encoding="utf-8")',
    'open(os.path.join(BASE, "k07-efimero-v38.md"), "w", encoding="utf-8")')
rep('with open(os.path.join(BASE, "captura-pro-implementacion-v37.md"), "w", encoding="utf-8") as f:\n    f.write(doc_captura)',
    'with open(os.path.join(BASE, "mi-uso-implementacion-v38.md"), "w", encoding="utf-8") as f:\n    f.write(doc_mi_uso)\nwith open(os.path.join(BASE, "directo-implementacion-v38.md"), "w", encoding="utf-8") as f:\n    f.write(doc_directo)')
# El sufijo de backup es del propio script generado (nivel generador, no P3).
rep('dst = path + ".v36"', 'dst = path + ".v37"')
# El JSON de cuerpos del directo se define antes de P3 y se escribe
# en datos/ dentro del bloque P3 nuevo (ver abajo).

# --- Docstring del modulo ----------------------------------------------
pat_doc = re.compile(r'"""Parche v37.*?"""\n', re.S)
m = pat_doc.search(txt)
assert m, "no se encontro el docstring v37"
new_doc = '''"""Parche v38 del clon Dexter (reproducible; backups .v37).

P1 — spec: directo (1.648 flujos) + mi-uso: B270 NUEVO (POST
     /public/invite/{slug}/click, publico, 2x 200) + 17 estado
     inferido->observado y 20 implementacion persistido->real_local;
     resumenes recomputados (persistido 179->160, real_local 101->121,
     inferido 158->141, observado 147->165 en endpoints-estado.json;
     router 305->306).
P2 — docs nuevos `silencio-189-v38.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, decimocuarta vez consecutiva; gap
     18,741/18,054 s — en rango, sin aviso —; el device_id /
     install_id se MANTIENE en 27af5841... (7a/8a pasada consecutiva
     con el nuevo valor; causa del cambio de v35 NO VERIFICADA)),
     `k07-efimero-v38.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v37; JWKS 23a ventana sin rotacion; LM K01 18:39:38 GMT (LAX,
     nueva generacion), K02 21:55:30 GMT (SJC, EXPIRED, nueva
     generacion); NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
     respuestas Clerk; redaccion Authorization: aplicada por 5a vez),
     `mi-uso-implementacion-v38.md` (B198 409 NO_BILLING_ACCOUNT,
     B165 PUT con revision optimista, B48 correccion: objeto
     completo + revision y generation juntas) y
     `directo-implementacion-v38.md` (B270 nuevo, 19 endpoints a
     real_local, B90 ticket 22 chars, B146 puerta por Authorization,
     B91 stream vacio confirmado, AutoBlur 0 en 3 capturas). Sin doc
     de release: el release /health sigue `fc04fdd` (verificado en
     vivo 2026-12-06 21:50:20 UTC, uptime 28477 s, 72 B).
P3 — server.py: VERSION v37 -> v38; comentario del gate actualizado;
     loader DIRECTO_BODIES + helpers `_cp_ahora_iso_off` y
     `_directo_view`/`_directo_body`; ESPECIAL +18 ids;
     CAPTURA_PRO_ESPECIAL +B165; CAPTURA_DIRECTO_ESPECIAL nuevo +
     dispatch + metodo `_captura_directo`; B47/B48 con generation +
     objeto completo; B162/B164 con override de workflow; B165 PUT
     con revision optimista; B198 409 NO_BILLING_ACCOUNT; B90 ticket
     22 chars nanoid; B146 puerta por Authorization; B98/B110 ->
     solo B98; _local_path rama /public/; asserts 305 -> 306.
     Router 306/306.
P4 — tests: literales de cabecera v37 -> v38 en test_49..test_66
     (count=17); test_13 router 306 (total 306, locales 283, impl
     160/121); test_14 acepta 409 y 282 requests; test_17 ticket 22
     chars; test_18 B198 409 41 B; test_41 regex ticket 22 chars;
     test_66 B48 objeto completo + generation + ticket 22; nuevos
     test_67 (silencio v38 + K07 + X-Clerk-Cell + release fc04fdd +
     mi-uso/directo) y test_68 (B198/B165/B48/B146/B90/B110/B59/
     B104/N05/B70/B73/B132/B133/B112/B270/B57); run_tests.py
     281/281 -> 282/282 y 305/305 -> 306/306 en RESULTADOS.md.
P5 — README: titulo v38 + parrafo v38 (incluye el directo que LLEGO
     con B270 y los 19 endpoints a real_local, el ticket de 22
     caracteres, la desaparicion de X-Clerk-Cell y el device_id que
     se mantiene en 27af5841 7a/8a pasada consecutiva).
"""
'''
txt = txt[:m.start()] + new_doc + txt[m.end():]

# --- P3: server.py ------------------------------------------------------
# El bloque P3 viejo de v37 se sustituye ENTERO por el nuevo. El fin es
# la cabecera P4.
p3_start = txt.find("# --- P3: server.py")
assert p3_start >= 0, "no se encontro el bloque P3 viejo de v37"
p3_end = txt.find("# --- P4: tests", p3_start)
assert p3_end >= 0, "no se encontro la cabecera P4"
gate_lines = [ln for ln in SRV.split("\n")
              if ln.strip().startswith("# + v24 (criterios")]
assert len(gate_lines) == 1, f"gate: {len(gate_lines)} lineas"
gate_v37 = gate_lines[0].strip()
assert gate_v37.endswith("+ v37 (silencio >=189 s 13a vez consecutiva + K07 efimero + LM K01 nueva generacion ORD 14:31:04 + K02 misma LM LAX HIT + X-Clerk-Cell cell_01 se mantiene en 5 respuestas Clerk + device_id se mantiene en 27af5841 5a/6a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro LLEGO (captura autenticada, ~30 endpoints a real_local con cuerpos reales), con cambio):"), gate_v37[-80:]
gate_v38 = gate_v37[:-1] + " + v38 (silencio >=189 s 14a vez consecutiva + K07 efimero + LM K01 nueva generacion LAX 18:39:38 + K02 nueva generacion SJC EXPIRED + X-Clerk-Cell cell_01 DESAPARECE de las 5 respuestas Clerk + device_id se mantiene en 27af5841 7a/8a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm del DIRECTO LLEGO (1.648 flujos, router 305->306 con B270 + 19 endpoints a real_local con cuerpos reales) + mi-uso (B198 409 + B165 revisiones), con cambio):"

# Textos viejos extraidos de server.py (nunca transcritos a mano).
cp_load_old = span(SRV, 'CAPTURA_PRO_PATH = ROOT', 'f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"')
cp_load_new = cp_load_old + (
    '\nDIRECTO_BODIES_PATH = ROOT / "datos" / "directo-bodies.json"\n'
    'DIRECTO_BODIES = _load_json(DIRECTO_BODIES_PATH)\n'
    'assert len(DIRECTO_BODIES) == 4, \\\n'
    '    f"directo-bodies.json debe tener 4, tiene {len(DIRECTO_BODIES)}"\n')
ahora_old = span(SRV, 'def _cp_ahora_iso() -> str:', 'f"{int(time.time() * 1000) % 1000:03d}Z"')
ahora_new = ahora_old + '''

def _cp_ahora_iso_off() -> str:
    # v38 (mi-uso/directo): formato +00:00 con microsegundos, como los
    # updated_at reales de B48/B165 (2026-12-06T21:17:00.574971+00:00).
    now = time.time()
    base = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(now))
    return f"{base}.{int(now * 1000000) % 1000000:06d}+00:00"


def _directo_view(scanned_at: str) -> dict:
    # v38 (directo): la view observada de B113/B114; el scan la sirve
    # con scanned_at en Z+ms y el state en +00:00 sin fraccion.
    view = json.loads(json.dumps(DIRECTO_BODIES["VIEW"]))
    view["scanned_at"] = scanned_at
    return view'''
cpbody_old = span(SRV, 'def _cp_body(eid: str):', 'return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))')
cpbody_new = cpbody_old + '''

def _directo_body(eid: str):
    # Copia profunda via JSON (como _cp_body): los tokens se sustituyen
    # en la copia, nunca en DIRECTO_BODIES.
    return _cp_render(json.loads(json.dumps(DIRECTO_BODIES[eid])))'''
esp_old = span(SRV, '\nESPECIAL = {', '}\n')
esp_new = esp_old.replace('"B169", "B231", "B20", "B246",\n}',
                          '"B169", "B231", "B20", "B246", "B165",\n}')
assert esp_new != esp_old, "ESPECIAL no cambio (B165)"
esp_new = esp_new[:-2] + ('    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n'
                          '    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n'
                          '    "B73", "N05", "B270",\n}\n')
assert esp_new != esp_old, "ESPECIAL no cambio"
cpe_old = span(SRV, 'CAPTURA_PRO_ESPECIAL = {', '}\n')
cpe_new = cpe_old.replace('"B169", "B231", "B20", "B246",\n}',
                          '"B169", "B231", "B20", "B246", "B165",\n}')
assert cpe_new != cpe_old, "CAPTURA_PRO_ESPECIAL no cambio"
cpe_new = cpe_new + ('\nCAPTURA_DIRECTO_ESPECIAL = {\n'
                     '    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n'
                     '    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n'
                     '    "B73", "N05", "B270",\n}\n')
local_old = span(SRV, '    if ruta.startswith("/cdn-cgi/"):', '    return "/v1" + ruta')
local_new = local_old.replace('    return "/v1" + ruta',
                              '    if ruta.startswith("/public/"):\n'
                              '        # v38 (B270, directo): endpoint publico sin prefijo /v1.\n'
                              '        return ruta\n'
                              '    return "/v1" + ruta')
assert local_new != local_old, "_local_path no cambio"
disp_old = span(SRV, '        # v37 (captura Pro): cuerpos reales autenticados.',
                '            return\n')
disp_new = disp_old + ('        # v38 (directo): cuerpos reales del directo con OBS.\n'
                       '        if eid in CAPTURA_DIRECTO_ESPECIAL:\n'
                       '            self._captura_directo(eid, params, query)\n'
                       '            return\n')
gen_anchor = span(SRV, '    def _generico(self, route, params: dict, query: dict, path: str):')
s500_old = span(SRV, '        if eid in S500:', '            return\n')
s500_new = ('        if eid in S500:\n'
            '            # B146-B149: 500 INTERNAL_ERROR sistematico (37 B) SIN\n'
            '            # Authorization (sondeo). v38 (directo): B146 CON sesion\n'
            '            # devuelve 200 {"ok": true} (11 B); B147-B149 siguen en\n'
            '            # 500 (sin evidencia nueva). Hipotesis alternativa NO\n'
            '            # VERIFICADA: el discriminador podria ser que el id de\n'
            '            # notificacion exista (el sondeo usaba un id fabricado).\n'
            '            if eid == "B146" and self.headers.get("Authorization"):\n'
            '                self._send_json(200, {"ok": True})\n'
            '                return\n'
            '            self._send_json(500, {"ok": False, "error": "INTERNAL_ERROR"})\n'
            '            return\n')
b90_old = span(SRV, '        if eid == "B90":  # POST /v1/events/ticket',
               '            self._send_json(200, {"ok": True, "ticket": ticket, "expires_in": 60})\n            return\n')
b90_new = b90_old.replace(
    '            ticket = secrets.token_hex(16)',
    '            # v38 (directo): el ticket real tiene 22 caracteres\n'
    '            # [A-Za-z0-9_-] (estilo nanoid), no 32 hex.\n'
    '            ticket = "".join(secrets.choice(\n'
    '                "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")\n'
    '                for _ in range(22))')
assert b90_new != b90_old, "B90 no cambio"
b98_old = span(SRV, '        if eid in ("B98", "B110"):  # usage: registro local',
               '            self._send_json(200, {"ok": True, "registrado": True})\n            return\n')
b98_new = ('        if eid == "B98":  # usage: registro local (B110 es directo en v38)\n'
           '            payload, _ = self._read_json()\n'
           '            db_insert("evento_telemetria",\n'
           '                      {"fuente": eid, "payload": payload or {}})\n'
           '            self._send_json(200, {"ok": True, "registrado": True})\n'
           '            return\n')
bill_old = span(SRV, '        if eid == "B198":  # portal (MOCK)',
                '                                  "detalle": "MOCK: sin portal de facturacion real en v1."})\n            return\n')
bill_new = ('        if eid == "B198":  # portal (OBSERVADO, mi-uso: 409, 41 B)\n'
            '            # El trial sin suscripcion no tiene cuenta de facturacion;\n'
            '            # el clon nunca la tiene (sin Stripe), asi que el 409 es\n'
            '            # siempre. Un Pro de pago con portal Stripe devolveria una\n'
            '            # URL (no implementado: sin Stripe).\n'
            '            self._send_json(409, {"ok": False, "error": "NO_BILLING_ACCOUNT"})\n'
            '            return\n')
b47_old = span(SRV, '        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)',
               '            self._send_json(200, body)\n            return\n')
b47_new = ('        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)\n'
           '            body = _cp_body("B47")\n'
           '            for ft in body["features"]:\n'
           '                ov = recurso_get("chat_assist_feature", ft["feature"])\n'
           '                if ov:\n'
           '                    ft["config"] = ov.get("config", ft["config"])\n'
           '                    ft["revision"] = ov.get("revision", ft["revision"])\n'
           '                    ft["generation"] = ov.get("generation", ft["generation"])\n'
           '                    ft["effective"] = ov.get("config", ft["effective"])\n'
           '                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])\n'
           '                    ft["status"] = ov.get("status", ft["status"])\n'
           '            self._send_json(200, body)\n'
           '            return\n')
b48_old = span(SRV, '        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)',
               '            self._send_json(200, feat)\n            return\n')
b48_new = ('        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)\n'
           '            rid = params.get("p0", "")\n'
           '            payload, _ = self._read_json()\n'
           '            body = _cp_body("B47")\n'
           '            feat = next((f for f in body["features"]\n'
           '                         if f["feature"] == rid), None)\n'
           '            if feat is None:\n'
           '                self._send_json(404, {"ok": False,\n'
           '                                      "error": "recurso_no_encontrado",\n'
           '                                      "kind": "chat_assist_feature",\n'
           '                                      "id": rid})\n'
           '                return\n'
           '            ov = recurso_get("chat_assist_feature", rid) or {}\n'
           '            if ov:\n'
           '                feat["config"] = ov.get("config", feat["config"])\n'
           '                feat["revision"] = ov.get("revision", feat["revision"])\n'
           '                feat["generation"] = ov.get("generation", feat["generation"])\n'
           '                feat["effective"] = ov.get("config", feat["effective"])\n'
           '                feat["updated_at"] = ov.get("updated_at",\n'
           '                                            feat["updated_at"])\n'
           '                feat["status"] = ov.get("status", feat["status"])\n'
           '            if isinstance(payload, dict):\n'
           '                patch = payload.get("patch")\n'
           '                if isinstance(patch, dict) and patch:\n'
           '                    cfg = dict(feat["config"])\n'
           '                    cfg.update(patch)\n'
           '                    feat["config"] = cfg\n'
           '                    # v38 (mi-uso): revision Y generation suben juntas.\n'
           '                    feat["revision"] = feat["revision"] + 1\n'
           '                    feat["generation"] = feat["generation"] + 1\n'
           '                    feat["effective"] = cfg\n'
           '                    feat["updated_at"] = _cp_ahora_iso_off()\n'
           '                    # Twitch siempre desconectado en lo observado\n'
           '                    # (B07): enabled=true -> "unavailable", no "on".\n'
           '                    feat["status"] = ("unavailable" if cfg.get("enabled")\n'
           '                                      else "off")\n'
           '                    recurso_put("chat_assist_feature", rid, {\n'
           '                        "feature": rid, "config": cfg,\n'
           '                        "revision": feat["revision"],\n'
           '                        "generation": feat["generation"],\n'
           '                        "updated_at": feat["updated_at"],\n'
           '                        "status": feat["status"]})\n'
           '            # v38 (mi-uso): el real devuelve el objeto COMPLETO de B47,\n'
           '            # no solo la feature parcheada.\n'
           '            self._send_json(200, body)\n'
           '            return\n')
b162_old = span(SRV, '        if eid == "B162":  # GET /v1/workflows (OBSERVADO)',
                '                                      "id": rid})\n            return\n')
b162_new = ('        if eid == "B162":  # GET /v1/workflows (OBSERVADO)\n'
            '            body = _cp_body("B162")\n'
            '            ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n'
            '            if ov:\n'
            '                body["workflows"] = [ov]\n'
            '            self._send_json(200, body)\n'
            '            return\n'
            '        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)\n'
            '            rid = params.get("p0", "")\n'
            '            if rid == CP_UUID_WORKFLOW:\n'
            '                ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n'
            '                self._send_json(200, ov if ov else _cp_body("B164"))\n'
            '            else:\n'
            '                self._send_json(404, {"ok": False,\n'
            '                                      "error": "recurso_no_encontrado",\n'
            '                                      "kind": "workflows",\n'
            '                                      "id": rid})\n'
            '            return\n'
            '        if eid == "B165":  # PUT /v1/workflows/{id} (OBSERVADO, mi-uso)\n'
            '            rid = params.get("p0", "")\n'
            '            payload, _ = self._read_json()\n'
            '            if rid != CP_UUID_WORKFLOW:\n'
            '                self._send_json(404, {"ok": False,\n'
            '                                      "error": "recurso_no_encontrado",\n'
            '                                      "kind": "workflows",\n'
            '                                      "id": rid})\n'
            '                return\n'
            '            ov = recurso_get("workflows", CP_UUID_WORKFLOW)\n'
            '            current = ov if ov else _cp_body("B164")\n'
            '            if isinstance(payload, dict) and "expected_revision" in payload:\n'
            '                exp = payload.get("expected_revision")\n'
            '                if isinstance(exp, int) and exp != current.get("revision"):\n'
            '                    # OBSERVADO (mi-uso): revision optimista, 409 40 B.\n'
            '                    self._send_json(409, {"ok": False,\n'
            '                                          "error": "REVISION_CONFLICT"})\n'
            '                    return\n'
            '            wf = dict(current)\n'
            '            if isinstance(payload, dict):\n'
            '                for campo in ("name", "description", "enabled", "steps",\n'
            '                              "cooldown_seconds",\n'
            '                              "privileged_actions_acknowledged",\n'
            '                              "trigger_type", "trigger_phrase"):\n'
            '                    if campo in payload:\n'
            '                        wf[campo] = payload[campo]\n'
            '                trig = wf.get("trigger_phrase")\n'
            '                if isinstance(trig, str):\n'
            '                    wf["trigger_phrase_normalized"] = trig.lower()\n'
            '            wf["revision"] = current.get("revision", 1) + 1\n'
            '            wf["updated_at"] = _cp_ahora_iso_off()\n'
            '            recurso_put("workflows", CP_UUID_WORKFLOW, wf)\n'
            '            self._send_json(200, {"ok": True, "workflow": wf})\n'
            '            return\n')

# El metodo _captura_directo completo (literal del generador; sin
# backslashes; los cuerpos grandes viven en datos/directo-bodies.json).
directo_method = '''    def _captura_directo(self, eid: str, params: dict, query: dict):
        # v38: cuerpos reales de la captura del directo con OBS
        # (directo-implementacion-v38.md). Los estaticos se sirven
        # tal cual (tokens dinamicos sustituidos); B57/B113/B114/
        # B116/B132/B133 tienen logica propia. Sin contenido personal
        # de javier: respuestas neutralizadas (ver el doc).
        if eid == "B04":  # GET /v1/user/onboarding-progress (OBSERVADO)
            self._send_json(200, _directo_body("B04"))
            return
        if eid == "B112":  # GET /v1/stream-manager/prep (OBSERVADO)
            self._send_json(200, _directo_body("B112"))
            return
        if eid == "B113":  # POST /v1/stream-manager/scan (OBSERVADO)
            body = {"ok": True,
                    "view": _directo_view(_cp_ahora_iso()),
                    "missing": []}
            self._send_json(200, body)
            return
        if eid == "B114":  # GET /v1/stream-manager/state (OBSERVADO)
            # scanned_at en +00:00 sin fraccion (como en la muestra).
            scanned = time.strftime("%Y-%m-%dT%H:%M:%S+00:00",
                                    time.gmtime())
            body = {"ok": True, "view": _directo_view(scanned)}
            self._send_json(200, body)
            return
        if eid == "B116":  # POST /v1/stream-manager/moment (OBSERVADO)
            payload, _ = self._read_json()
            kind = payload.get("kind") if isinstance(payload, dict) else None
            if not isinstance(kind, str) or not kind:
                kind = "go_live"
            key = f"{kind}:{secrets.randbelow(90000000) + 10000000}"
            self._send_json(200, {"ok": True, "speak": True,
                                  "reason": None, "key": key})
            return
        if eid in ("B117", "B118"):  # moment/heard, went-live (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        if eid == "B119":  # POST /v1/stream-manager/setup-snapshot (OBSERVADO)
            self._send_json(200, {"ok": True, "stored": True,
                                  "reason": None})
            return
        if eid == "B132":  # GET /v1/stream-panel/chat-stats (OBSERVADO)
            self._send_json(200, {"ok": True, "live": False,
                                  "platform": None, "total_messages": None,
                                  "unique_chatters": None, "msgs_per_min": None,
                                  "updated_at": _cp_ahora_iso()})
            return
        if eid == "B133":  # GET /v1/stream-panel/stream-stats (OBSERVADO)
            self._send_json(200, {"ok": True, "live": False,
                                  "started_at": None, "followers_gained": None,
                                  "subs_gained": None, "gifted_subs": None,
                                  "bits": None, "kicks": None,
                                  "updated_at": _cp_ahora_iso()})
            return
        if eid == "B193":  # POST /v1/rewards/chat (OBSERVADO)
            payload, _ = self._read_json()
            cmd_on = payload.get("command_on") if isinstance(payload, dict) else None
            if not isinstance(cmd_on, bool):
                cmd_on = True
            self._send_json(200, {"ok": True, "chat": {
                "command_on": cmd_on, "command": "!dexter",
                "command_conflict": False, "timer_on": False,
                "timer_minutes": 30, "timer_text": None}})
            return
        if eid == "B57":  # POST /v1/stream-health/snapshot (OBSERVADO)
            payload, _ = self._read_json()
            snap = payload.get("snapshot") if isinstance(payload, dict) else None
            if not isinstance(snap, dict):
                snap = {}
            target = snap.get("target_fps")
            actual = snap.get("actual_fps")
            ratio = (actual / target) if isinstance(target, (int, float)) and isinstance(actual, (int, float)) and target else None
            dropped = snap.get("dropped_frames_percent")
            congestion = snap.get("output_congestion")
            captured = snap.get("captured_at")
            if isinstance(captured, str) and captured.endswith("Z"):
                captured_off = captured[:-1] + "+00:00"
            elif isinstance(captured, str):
                captured_off = captured
            else:
                captured_off = _cp_ahora_iso_off()
            out = dict(snap)
            out.pop("output_bytes", None)
            out.pop("issue_flags", None)
            out["id"] = str(uuid.uuid4())
            out["user_id"] = CP_UUID_CHAT_USER
            out["stream_id"] = None
            out["captured_at"] = captured_off
            # Umbrales NO VERIFICADOS (una sola muestra con valores
            # sanos): se replica la forma y los derivados observables.
            out["fps_health"] = "good" if (ratio is not None and ratio >= 0.9) else "poor"
            out["bitrate_health"] = "unknown"
            out["dropped_frames_health"] = "good" if dropped == 0 else "poor"
            out["overall_status"] = "unknown"
            out["likely_issue"] = "insufficient_data"
            out["recommendation_summary"] = "I need a few more seconds of live stream data before judging health."
            out["created_at"] = _cp_ahora_iso_off()
            out["congestion_health"] = "good" if (isinstance(congestion, (int, float)) and congestion < 1) else "unknown"
            out["recent_dropped_frames_percent"] = None
            out["lifetime_dropped_frames_percent"] = dropped if isinstance(dropped, (int, float)) else None
            out["avg_bitrate_60s"] = None
            out["min_bitrate_60s"] = None
            out["max_bitrate_60s"] = None
            out["bitrate_jitter_ratio"] = None
            out["diagnosis_score"] = 0
            out["diagnosis_confidence"] = "low"
            out["diagnosis_evidence"] = {
                "encoder": snap.get("encoder"),
                "fps_ratio": ratio,
                "actual_fps": actual,
                "target_fps": target,
                "bitrate_ratio": None,
                "avg_bitrate_60s": None,
                "max_bitrate_60s": None,
                "min_bitrate_60s": None,
                "output_congestion": congestion,
                "current_resolution": snap.get("current_resolution"),
                "actual_bitrate_kbps": snap.get("actual_bitrate_kbps"),
                "target_bitrate_kbps": snap.get("target_bitrate_kbps"),
                "bitrate_jitter_ratio": None,
                "target_bitrate_trusted": False,
                "recent_dropped_frames_percent": None,
                "lifetime_dropped_frames_percent": out["lifetime_dropped_frames_percent"],
            }
            out["recommendation"] = {
                "action": "wait_for_more_data",
                "summary": "I need a few more seconds of live stream data before judging health.",
            }
            out["raw_snapshot"] = snap
            self._send_json(200, {"ok": True, "stored": True, "snapshot": out})
            return
        if eid == "B70":  # GET /v1/orchestrator/realtime-context/dexter-context (OBSERVADO)
            self._send_json(200, {"ok": True,
                                  "dexter_context": DIRECTO_BODIES["B70"]})
            return
        if eid == "B73":  # GET /v1/orchestrator/realtime-context/stream-manager (OBSERVADO)
            # El contenido real es un contexto generado por el backend
            # a partir de los datos del usuario (no reproducible); el
            # clon sirve la forma con el contenido vacio.
            self._send_json(200, {"ok": True, "stream_manager": ""})
            return
        if eid == "B59":  # POST /v1/orchestrator/transcript-turn (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        if eid == "N05":  # GET /v1/dexter-chat/thread (OBSERVADO)
            # El real acumula los mensajes del usuario; el clon sirve
            # el hilo vacio de un estado fresco.
            self._send_json(200, {"ok": True, "thread": {
                "id": "77777777-7777-4777-8777-777777777777",
                "status": "idle", "last_seq": 0},
                "items": [], "run": None})
            return
        if eid == "B104":  # POST /v1/dexter-chat/lines (OBSERVADO)
            self._send_json(200, {"ok": True, "written": True})
            return
        if eid == "B110":  # POST /v1/realtime/usage (OBSERVADO)
            payload, _ = self._read_json()
            db_insert("evento_telemetria",
                      {"fuente": "B110", "payload": payload or {}})
            self._send_json(200, {"ok": True})
            return
        if eid == "B270":  # POST /public/invite/{slug}/click (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        self._send_json(200, _directo_body(eid))

'''

p3_block = ('# --- P3: server.py ------------------------------------------------------\n'
            'directo_path = os.path.join(BASE, "datos", "directo-bodies.json")\n'
            'with open(directo_path, "w", encoding="utf-8") as f:\n'
            '    f.write(DIRECTO_BODIES_JSON)\n'
            'srv = os.path.join(BASE, "server.py")\n'
            'backup(srv)\n'
            f"replace(srv, 'VERSION = \"dexter-clon-backend-v37\"',\n"
            f"        'VERSION = \"dexter-clon-backend-v38\"')\n"
            f"replace(srv, {gate_v37!r},\n"
            f"        {gate_v38!r})\n"
            f"replace(srv, {cp_load_old!r},\n"
            f"        {cp_load_new!r})\n"
            f"replace(srv, {ahora_old!r},\n"
            f"        {ahora_new!r})\n"
            f"replace(srv, {cpbody_old!r},\n"
            f"        {cpbody_new!r})\n"
            f"replace(srv, {esp_old!r},\n"
            f"        {esp_new!r})\n"
            f"replace(srv, {cpe_old!r},\n"
            f"        {cpe_new!r})\n"
            f"replace(srv, {local_old!r},\n"
            f"        {local_new!r})\n"
            f"replace(srv, {disp_old!r},\n"
            f"        {disp_new!r})\n"
            f"replace(srv, {gen_anchor!r}, {directo_method!r} + {gen_anchor!r})\n"
            f"replace(srv, {s500_old!r},\n"
            f"        {s500_new!r})\n"
            f"replace(srv, {b90_old!r},\n"
            f"        {b90_new!r})\n"
            f"replace(srv, {b98_old!r},\n"
            f"        {b98_new!r})\n"
            f"replace(srv, {bill_old!r},\n"
            f"        {bill_new!r})\n"
            f"replace(srv, {b47_old!r},\n"
            f"        {b47_new!r})\n"
            f"replace(srv, {b48_old!r},\n"
            f"        {b48_new!r})\n"
            f"replace(srv, {b162_old!r},\n"
            f"        {b162_new!r})\n"
            "replace(srv, 'assert len(ENDPOINTS) == 305',\n"
            "        'assert len(ENDPOINTS) == 306')\n"
            "replace(srv, 'assert len(ROUTES) == 305',\n"
            "        'assert len(ROUTES) == 306')\n"
            "replace(srv, '= 305 endpoints en endpoints.json. Entidades',\n"
            "        '= 306 endpoints en endpoints.json. Entidades')\n"
            "replace(srv, 'Ruta fuera del contrato v8 + OTA + AutoBlur (305 endpoints).',\n"
            "        'Ruta fuera del contrato v8 + OTA + AutoBlur (306 endpoints).')\n"
            '\n')
txt = txt[:p3_start] + p3_block + txt[p3_end:]
# La definicion del JSON de cuerpos del directo va justo antes de P3.
rep("# --- P3: server.py",
    'DIRECTO_BODIES_JSON = r"""' + DIRECTO_BODIES_JSON + '"""\n\n# --- P3: server.py')

# --- P4: tests ----------------------------------------------------------
# El bloque P4 viejo de v37 (cabeceras v36->v37 count=16) se sustituye
# ENTERO por el nuevo. El fin es la definicion de test_65.
p4_start = txt.find("# --- P4: tests")
assert p4_start >= 0, "no se encontro el bloque P4 viejo de v37"
t65_def = txt.find("test_65 = " + Q + "\n", p4_start)
assert t65_def >= 0, "no se encontro la definicion de test_65 de v37"

# Textos viejos de test_server.py extraidos por ancla.
t13_old = span(TST, '    def test_13_router_305(self):', '"sin_implementar": 5})')
t13_new = ('    def test_13_router_306(self):\n'
           '        status, _, obj, _ = self.jreq("GET", "/__clon/router")\n'
           '        self.assertEqual(status, 200)\n'
           '        self.assertEqual(obj["total"], 306)\n'
           '        self.assertEqual(len(obj["endpoints"]), 306)\n'
           '        ids = {e["id"] for e in obj["endpoints"]}\n'
           '        self.assertEqual(ids, {e["id"] for e in SPEC_EPS})\n'
           '        locales = [e for e in obj["endpoints"] if e["local_path"]]\n'
           '        self.assertEqual(len(locales), 283)\n'
           '        sin_local = [e for e in obj["endpoints"] if not e["local_path"]]\n'
           '        self.assertEqual(len(sin_local), 23)\n'
           '        impl = ESTADO["resumen"]["por_implementacion"]\n'
           '        self.assertEqual(impl, {"persistido": 160, "real_local": 121,\n'
           '                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n'
           '                                "sin_implementar": 5})')
t17_old = span(TST, '        self.assertEqual(len(ticket), 32)')
t17_new = '        self.assertEqual(len(ticket), 22)\n'
assert t17_old.endswith('\n') and t17_new.endswith('\n')
t17_fake_old = span(TST, '        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 32)')
t17_fake_new = '        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 22)\n'
assert t17_fake_old.endswith('\n') and t17_fake_new.endswith('\n')
t18_old = span(TST, '        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})',
               '        self.assertTrue(obj["mock"])\n')
t18_new = (t18_old + '        # v38 (mi-uso): B198 portal es 409 NO_BILLING_ACCOUNT (41 B)\n'
           '        # para el trial sin suscripcion (5x identico en la captura).\n'
           '        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})\n'
           '        self.assertEqual(status, 409)\n'
           '        self.assertEqual(len(raw), 41)\n'
           '        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})\n')
t66_b48_old = span(TST, '        # B48: PATCH con el cuerpo real de mi-uso (id="reading").',
                   '        # B246: preview real byte-identico al .mitm (16.301 B).',
                   include_end=False)
assert t66_b48_old.endswith('\n')
t66_b48_new = ('        # B48: PATCH con el cuerpo real de mi-uso (id="reading").\n'
               '        # v38: el real devuelve el objeto COMPLETO de B47 y la\n'
               '        # revision Y la generation suben juntas (1/1).\n'
               '        status, _, obj, _ = self.jreq(\n'
               '            "PATCH", "/v1/chat-assist/reading",\n'
               '            {"expected_revision": 0,\n'
               '             "patch": {"enabled": True, "paused": False},\n'
               '             "scope": "persistent", "request_id": "test-v37"})\n'
               '        self.assertEqual(status, 200)\n'
               '        self.assertTrue(obj["ok"])\n'
               '        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n'
               '        self.assertEqual(reading["revision"], 1)\n'
               '        self.assertEqual(reading["generation"], 1)\n'
               '        self.assertEqual(reading["status"], "unavailable")\n'
               '        self.assertTrue(reading["config"]["enabled"])\n'
               '        self.assertTrue(reading["effective"]["enabled"])\n'
               '        replies = [f for f in obj["features"] if f["feature"] == "replies"][0]\n'
               '        self.assertEqual(replies["revision"], 0)\n'
               '        self.assertEqual(replies["generation"], 1)\n'
               '        self.assertEqual(replies["status"], "off")\n'
               '        # B47 refleja el override persistido.\n'
               '        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)\n'
               '        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n'
               '        self.assertEqual(reading["revision"], 1)\n'
               '        self.assertEqual(reading["generation"], 1)\n'
               '        self.assertEqual(reading["status"], "unavailable")\n'
               '        # PATCH vacio: devuelve el objeto actual 200.\n'
               '        status, _, obj, _ = self.jreq("PATCH", "/v1/chat-assist/reading", {})\n'
               '        self.assertEqual(status, 200)\n'
               '        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]\n'
               '        self.assertEqual(reading["revision"], 1)\n'
               '        self.assertEqual(reading["generation"], 1)\n')

p4_block = ('# --- P4: tests ----------------------------------------------------------\n'
            'tst = os.path.join(BASE, "tests", "test_server.py")\n'
            'backup(tst)\n'
            'replace(tst, \'self.assertIn("dexter-clon-backend-v37", hdrs["X-Dexter-Clon"])\',\n'
            '        \'self.assertIn("dexter-clon-backend-v38", hdrs["X-Dexter-Clon"])\', count=17)\n'
            'replace(tst, \'# La cabecera del clon ya dice v37.\',\n'
            '        \'# La cabecera del clon ya dice v38.\', count=17)\n'
            '# El literal "28 tests" de realtime/README-realtime.md sigue en 28\n'
            '# (test_67/test_68 son tests de servidor, no realtime); no se toca.\n'
            f"replace(tst, {t13_old!r},\n"
            f"        {t13_new!r})\n"
            "# test_49..test_65 afirman el total del router de su version\n"
            "# (305 desde v20); en v38 el router es 306 (B270 nuevo).\n"
            "replace(tst, 'self.assertEqual(obj[\"total\"], 305)',\n"
            "        'self.assertEqual(obj[\"total\"], 306)', count=17)\n"
            "replace(tst, 'elif status not in (200, 201, 400, 404, 500, 501, 502):',\n"
            "        'elif status not in (200, 201, 400, 404, 409, 500, 501, 502):')\n"
            "replace(tst, 'Un request por cada endpoint local (282): ninguno debe caer',\n"
            "        'Un request por cada endpoint local (283): ninguno debe caer')\n"
            "replace(tst, '# Conteo verificado por el test: 282 locales - 1 SSE = 281 requests.',\n"
            "        '# Conteo verificado por el test: 283 locales - 1 SSE = 282 requests.')\n"
            "replace(tst, 'self.assertEqual(sum(1 for e in SPEC_EPS if by_id[e[\"id\"]][\"local_path\"]) - 1, 281)',\n"
            "        'self.assertEqual(sum(1 for e in SPEC_EPS if by_id[e[\"id\"]][\"local_path\"]) - 1, 282)')\n"
            f"replace(tst, {t17_old!r},\n"
            f"        {t17_new!r})\n"
            f"replace(tst, {t17_fake_old!r},\n"
            f"        {t17_fake_new!r})\n"
            f"replace(tst, {t18_old!r},\n"
            f"        {t18_new!r})\n"
            "replace(tst, 'self.assertRegex(obj[\"ticket\"], r\"^[0-9a-f]{32}$\")',\n"
            "        'self.assertRegex(obj[\"ticket\"], r\"^[A-Za-z0-9_-]{22}$\")')\n"
            f"replace(tst, {t66_b48_old!r},\n"
            f"        {t66_b48_new!r})\n"
            "replace(tst, 'self.assertEqual(len(obj[\"ticket\"]), 32)',\n"
            "        'self.assertEqual(len(obj[\"ticket\"]), 22)')\n"
            'run = os.path.join(BASE, "tests", "run_tests.py")\n'
            'backup(run)\n'
            "replace(run, '\"- 281/281 requests a endpoints locales (282 locales - 1 SSE, probado en test_17): \"',\n"
            "        '\"- 282/282 requests a endpoints locales (283 locales - 1 SSE, probado en test_17): \"')\n"
            "replace(run, '\"- 305/305 endpoints presentes en el router (`/__clon/router`, test_13).\",',\n"
            "        '\"- 306/306 endpoints presentes en el router (`/__clon/router`, test_13).\",')\n"
            '\n')
txt = txt[:p4_start] + p4_block + txt[t65_def:]

# Las definiciones test_65/test_66 de v37 se sustituyen por test_67/test_68.
tdefs_start = txt.find("test_65 = " + Q + "\n")
assert tdefs_start >= 0, "no se encontro la definicion de test_65 de v37"
tdefs_end = txt.find("# --- P5: README", tdefs_start)
assert tdefs_end >= 0, "no se encontro la cabecera P5"
body67 = """    def test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo(self):
        # v38 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decimocuarta vez consecutiva (v25, v26, v27,
        # v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38):
        # (a) [203,922, 204,922] s y (b) [204,310, 205,310] s por
        # fin.txt - ultimo POST; gap 18,741/18,054 s (en rango, sin
        # aviso; el minimo sigue 17,539 s de v24a); el device_id /
        # install_id se MANTIENE en 27af5841... (7a/8a pasada
        # consecutiva con el nuevo valor establecido en v35; causa
        # del cambio sigue NO VERIFICADA). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v37); JWKS sin rotacion 23a
        # ventana; LM de K01 18:39:38 GMT (LAX, nueva generacion),
        # K02 21:55:30 GMT (SJC, EXPIRED, nueva generacion);
        # NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
        # respuestas Clerk; redaccion Authorization: aplicada por 5a
        # vez. Y el release de /health sigue fc04fdd (verificado en
        # vivo v38, sin redespliegue). Y el directo LLEGO (1.648
        # flujos): B270 nuevo + 19 endpoints a real_local; la
        # segunda captura (mi-uso) trae B198 409 y B165 revisiones.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v38.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,922", "204,310", "18,741", "18,054", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v38.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("a12b4481", "byte-id", "23", "18:39:38", "21:55:30", "X-Clerk-Cell", "DESAPARECE"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "mi-uso-implementacion-v38.md"), encoding="utf-8") as f:
            doc_mi = f.read()
        for frag in ("NO_BILLING_ACCOUNT", "REVISION_CONFLICT", "generation"):
            self.assertIn(frag, doc_mi, frag)
        with open(os.path.join(base, "directo-implementacion-v38.md"), encoding="utf-8") as f:
            doc_dir = f.read()
        for frag in ("1.648", "B270", "22 caracteres", "AutoBlur"):
            self.assertIn(frag, doc_dir, frag)
        # Y el router esta en 306: B270 real_local, B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 306)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B270"]["implementacion"], "real_local")
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        self.assertEqual(rb["B198"]["implementacion"], "real_local")
        self.assertEqual(rb["B165"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v38.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v38", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

"""
body68 = r"""    def test_68_directo_y_mi_uso_cuerpos_reales(self):
        # v38 (directo + mi-uso): B198 409, B165 PUT con revision
        # optimista, B48 objeto completo + generation, B146 puerta
        # por Authorization, B90 ticket 22 chars, B110/B59/B104/N05/
        # B70/B73/B132/B133/B112/B270/B57 con cuerpos reales.
        # B198: 409 41 B siempre.
        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 41)
        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})
        # B165: leer la revision actual, PUT con expected_revision
        # correcto -> 200 revision+1; PUT con revision vieja -> 409.
        status, _, wf, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(status, 200)
        rev = wf["revision"]
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "description": wf["description"],
             "enabled": True, "steps": wf["steps"], "cooldown_seconds": 60,
             "privileged_actions_acknowledged": False,
             "expected_revision": rev, "trigger_type": "voice_phrase",
             "trigger_phrase": "prep my stream"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["workflow"]["revision"], rev + 1)
        self.assertTrue(obj["workflow"]["enabled"])
        self.assertEqual(obj["workflow"]["trigger_phrase_normalized"],
                         "prep my stream")
        self.assertEqual(obj["workflow"]["created_at"], wf["created_at"])
        # B162/B164 reflejan el override.
        status, _, obj, _ = self.jreq("GET", "/v1/workflows")
        self.assertEqual(obj["workflows"][0]["revision"], rev + 1)
        self.assertTrue(obj["workflows"][0]["enabled"])
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(obj["revision"], rev + 1)
        # PUT con revision vieja -> 409 REVISION_CONFLICT 40 B.
        status, _, obj, raw = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "expected_revision": rev})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 40)
        self.assertEqual(obj, {"ok": False, "error": "REVISION_CONFLICT"})
        # PUT a id desconocido -> 404.
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/11111111-1111-4111-8111-111111111111",
            {"name": "x", "expected_revision": 1})
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        # B48: leer revision/generation actuales y parchear con
        # expected_revision actual -> revision+1, generation+1, off.
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist")
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        rev48 = reading["revision"]
        gen48 = reading["generation"]
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/reading",
            {"expected_revision": rev48, "patch": {"enabled": False},
             "scope": "persistent", "request_id": "test-v38"})
        self.assertEqual(status, 200)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], rev48 + 1)
        self.assertEqual(reading["generation"], gen48 + 1)
        self.assertEqual(reading["status"], "off")
        self.assertFalse(reading["config"]["enabled"])
        self.assertFalse(reading["effective"]["enabled"])
        # B146: sin Authorization -> 500; con ella -> 200 {"ok": true}.
        status, _, obj, raw = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {})
        self.assertEqual(status, 500)
        self.assertEqual(len(raw), 37)
        self.assertEqual(obj, {"ok": False, "error": "INTERNAL_ERROR"})
        auth = {"Authorization": "Bearer test-clon-v38"}
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {},
            headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B147 sigue en 500 incluso con Authorization.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/read-all", {},
            headers=auth)
        self.assertEqual(status, 500)
        # B90: ticket de 22 caracteres [A-Za-z0-9_-].
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["ticket"]), 22)
        self.assertRegex(obj["ticket"], r"^[A-Za-z0-9_-]{22}$")
        self.assertEqual(obj["expires_in"], 60)
        # B110/B59/B104: {"ok": true} (B110 sin "registrado").
        status, _, obj, _ = self.jreq(
            "POST", "/v1/realtime/usage", {"model": "grok-voice-latest"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/orchestrator/transcript-turn",
            {"role": "user", "text": "hola", "turn_id": "voice:x:user", "kind": "user"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/dexter-chat/lines",
            {"source": "said", "text": "hola", "key": "said:1"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "written": True})
        # N05: hilo vacio.
        status, _, obj, _ = self.jreq("GET", "/v1/dexter-chat/thread")
        self.assertEqual(status, 200)
        self.assertEqual(obj["thread"]["status"], "idle")
        self.assertEqual(obj["thread"]["last_seq"], 0)
        self.assertEqual(obj["items"], [])
        self.assertIsNone(obj["run"])
        # B70: texto verbatim del estado "nada conectado".
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/dexter-context")
        self.assertEqual(status, 200)
        self.assertIn("Reading chat aloud: off.", obj["dexter_context"])
        self.assertIn("No Twitch or Kick account connected.", obj["dexter_context"])
        # B73: forma con contenido vacio.
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/stream-manager")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "stream_manager": ""})
        # B132/B133: live false, todo null, updated_at ahora.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/chat-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["total_messages"])
        self.assertIn("T", obj["updated_at"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/stream-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["started_at"])
        self.assertIn("T", obj["updated_at"])
        # B112: prep con title/category a null.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/prep")
        self.assertEqual(status, 200)
        self.assertEqual(obj["prep"]["kick"], "not_connected")
        self.assertIsNone(obj["prep"]["title"])
        self.assertIsNone(obj["prep"]["category"])
        # B270: POST /public/invite/{slug}/click -> 200 {"ok": true}.
        status, _, obj, _ = self.jreq("POST", "/public/invite/DEXMEDIA/click")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B57: eco del snapshot + diagnostico.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-health/snapshot",
            {"snapshot": {"captured_at": "2026-12-06T21:29:56.971Z",
                          "obs_connected": True, "obs_streaming": True,
                          "obs_recording": False, "target_fps": 60,
                          "actual_fps": 60, "target_bitrate_kbps": None,
                          "actual_bitrate_kbps": None, "output_bytes": 91,
                          "output_skipped_frames": 0, "output_total_frames": 5,
                          "dropped_frames_percent": 0, "output_congestion": 0.048,
                          "bitrate_stability": "unknown",
                          "current_resolution": "1920x1080",
                          "encoder": "obs_x264", "overall_status": "healthy",
                          "issue_flags": []}})
        self.assertEqual(status, 200)
        self.assertTrue(obj["stored"])
        snap = obj["snapshot"]
        self.assertEqual(snap["fps_health"], "good")
        self.assertEqual(snap["dropped_frames_health"], "good")
        self.assertEqual(snap["overall_status"], "unknown")
        self.assertEqual(snap["likely_issue"], "insufficient_data")
        self.assertEqual(snap["recommendation"]["action"], "wait_for_more_data")
        self.assertEqual(snap["diagnosis_score"], 0)
        self.assertEqual(snap["diagnosis_confidence"], "low")
        self.assertEqual(snap["diagnosis_evidence"]["fps_ratio"], 1)
        self.assertEqual(snap["raw_snapshot"]["output_bytes"], 91)
        self.assertNotIn("output_bytes", snap)
        # B04/B113/B114: formas observadas.
        status, _, obj, _ = self.jreq("GET", "/v1/user/onboarding-progress")
        self.assertEqual(status, 200)
        self.assertEqual(obj["progress"]["current_step"], "complete")
        self.assertEqual(obj["progress"]["state"]["answers"]["name"], "")
        self.assertEqual(obj["progress"]["state"]["answers"]["platforms"], [])
        status, _, obj, _ = self.jreq("POST", "/v1/stream-manager/scan", {"tz": "Europe/Paris"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["flow"], "kick_not_connected")
        self.assertEqual(obj["missing"], [])
        self.assertEqual(len(obj["view"]["questions"]), 6)
        self.assertIsNone(obj["view"]["questions"][3]["guess"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/state")
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["platform"], "kick")
        self.assertEqual(obj["view"]["plan"]["mode"], "daily")
        # B116: key go_live:<8 digitos>; B117/B118/B119: {"ok": true}.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment",
            {"kind": "go_live", "started_at": "2026-12-06T21:29:56.342Z",
             "title": None, "category": None, "dial": "calm", "live_now": True})
        self.assertEqual(status, 200)
        self.assertTrue(obj["speak"])
        self.assertRegex(obj["key"], r"^go_live:\d{8}$")
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment/heard", {"key": obj["key"]})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/went-live",
            {"live": True, "started_at": "2026-12-06T21:29:56.342Z"})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/setup-snapshot",
            {"stream_started_at": "2026-12-06T21:29:56.342Z", "kind": "start", "setup": {}})
        self.assertEqual(obj, {"ok": True, "stored": True, "reason": None})
        # B193: eco de command_on.
        status, _, obj, _ = self.jreq("POST", "/v1/rewards/chat", {"command_on": False})
        self.assertEqual(obj["chat"]["command_on"], False)
        self.assertEqual(obj["chat"]["command"], "!dexter")


if __name__ == "__main__":

"""
test_67 = "test_67 = r" + Q + "\n" + body67 + Q + "\n"
test_68 = "test_68 = r" + Q + "\n" + body68 + Q + "\n"
tdefs_new = (test_67 + test_68 +
             "replace(tst, '\\n\\nif __name__ == \"__main__\":', test_67, count=1)\n"
             "replace(tst, '\\n\\nif __name__ == \"__main__\":', test_68, count=1)\n\n")
txt = txt[:tdefs_start] + tdefs_new + txt[tdefs_end:]

# --- P5: README ---------------------------------------------------------
rep("""replace(rdm, "# Clon del backend de Dexter Copilot — v36",
        "# Clon del backend de Dexter Copilot — v37")""",
    """replace(rdm, "# Clon del backend de Dexter Copilot — v37",
        "# Clon del backend de Dexter Copilot — v38")""")
# Las 2 menciones de "Tests 116/116, router 305/305." del script v37
# (argumento viejo y comienzo del argumento nuevo) pasan a 118/118.
rep('Tests 116/116, router 305/305.', 'Tests 118/118, router 305/305.', count=2)
# El parrafo v37 -> v38 (por busqueda de anclas, sin regex).
p5_start = txt.find("**v37 establece el silencio")
assert p5_start >= 0, "no se encontro el parrafo v37 en P5"
p5_end_marker = 'Tests 118/118, router 305/305.")'
p5_end = txt.find(p5_end_marker, p5_start)
assert p5_end >= 0, "no se encontro el fin del parrafo v37 en P5"
p5_end += len(p5_end_marker)
p5_new = ('**v38 establece el silencio ≥189 s en ambas pasadas con DUR=195 por decimocuarta vez consecutiva; release `/health` sigue `fc04fdd` '
       '(verificado en vivo 2026-12-06 21:50:20 UTC: uptime 28477 s, 72 B; '
       'sin redespliegue desde v37) y `/widgets/health` sigue en puerta + '
       '404 NestJS 86 B (sin cambio)** — con cambio de comportamiento: '
       'la captura mitmproxy del DIRECTO LLEGO (cerrada 23:00 CET, '
       '1.648 flujos, ~29 min, plataforma Kick) y el router crece '
       '305 -> 306 con B270 (POST /public/invite/{slug}/click, '
       'publico, 2x 200 `{ok:true}`) + 19 endpoints pasan de '
       '`inferido`/`persistido` a `observado`/`real_local` con cuerpos '
       'reales (B04/B104/B110/B112/B113/B114/B116/B117/B118/B119/B132/'
       'B133/B193/B57/B59/B70/B73/N05/B165; B198 409 '
       '`NO_BILLING_ACCOUNT` para el trial sin suscripcion; B165 PUT '
       'con revision optimista 409 `REVISION_CONFLICT`; B48 devuelve '
       'el objeto completo con revision y generation subiendo juntas; '
       'B146 con puerta por `Authorization`; B57 eco del snapshot + '
       'diagnostico): (a) [203,922, 204,922] s y (b) [204,310, 205,310] s '
       'desde el último POST; gap 18,741/18,054 s (en rango, sin aviso; '
       'mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se '
       'MANTIENE en `27af5841…` (7ª/8ª pasada consecutiva con el nuevo '
       'valor; causa del cambio de v35 NO VERIFICADA); lección v38: el '
       '`cp -a` de `packed/` puede detenerse a mitad sin avisar — '
       'verificar con `diff` de `find` o `rsync -a` antes de lanzar la '
       'sesión; sin outlier nuevo de latencia salvo ui-updates (b) '
       '551,8 ms (nuevo máximo de la serie, sin efecto); propuesta: '
       'mantener DUR=195 en v39. Feed + Clerk 22ª ventana sin cambios '
       'reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 23ª ventana); '
       'hallazgo: K07 `/v1/client` solo cambia el id de cliente '
       'anónimo efímero + timestamps (normalizado byte-idéntico a '
       'v37); LM de K01 18:39:38 GMT (LAX, nueva generación), K02 '
       '21:55:30 GMT (SJC, EXPIRED, nueva generación); NOVEDAD: la '
       'cabecera `X-Clerk-Cell: cell_01` DESAPARECE de las 5 respuestas '
       'Clerk (cuerpos sin cambio, sin parche); redacción '
       '`Authorization:` aplicada por 5ª vez (K07, 1 línea; 0 '
       '`Authorization:` con valor en ningún fichero). Corrección: el '
       'ticket SSE real tiene 22 caracteres `[A-Za-z0-9_-]` (5 '
       'muestras, 3 en la captura Pro + 2 en el directo) — el clon '
       'emitía 32 hex desde v7 por invención propia. B91 stream 200 '
       'real es 0 bytes también en directo (el clon mantiene los '
       'eventos demo, divergencia documentada). AutoBlur B265–B269, '
       'C07, B178, ui-updates y access/status siguen en 0 en las 3 '
       'capturas (también con OBS en directo); `device_id` sigue sin '
       'verificar. Tests 120/120, router 306/306.")')
txt = txt[:p5_start] + p5_new + txt[p5_end:]

# Print final.
rep('print("Parche v37 aplicado: P1 spec (27 estado + 30 impl), P2 docs nuevos (3), P3 server.py (VERSION + gate + captura Pro), P4 tests (test_65 + test_66 nuevos), P5 README.")',
    'print("Parche v38 aplicado: P1 spec (B270 nuevo + 17 estado + 20 impl), P2 docs nuevos (4), P3 server.py (VERSION + gate + directo + mi-uso), P4 tests (test_67 + test_68 nuevos), P5 README.")')
print_pos = txt.find('print("Parche v38 aplicado:')
assert print_pos >= 0, "no se encontro el print v38"
print_end = txt.find("\n", print_pos) + 1
txt = txt[:print_end]

with open(DST, "w", encoding="utf-8") as f:
    f.write(txt)
print("aplicar-parche-v38.py generado desde aplicar-parche-v37.py")
