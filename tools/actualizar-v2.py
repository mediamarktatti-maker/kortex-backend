#!/usr/bin/env python3
"""Aplica al clon los hallazgos de la captura total (v2).

Actualiza endpoints.json (10 endpoints OTA nuevos N01-N10, correcciones de
schemas, estados observados) y endpoints-estado.json (implementaciones +
resumen recomputado). Todo con evidencia citada; nada inventado.

Fuentes (solo lectura):
  ~/workspace/dexter-forense/captura-total/sondeo-backend/resultados.json
  ~/workspace/dexter-forense/captura-total/sondeo-backend/resultados_extra.json
  ~/workspace/dexter-forense/captura-total/ota-renderer/endpoints-ota.json
  ~/workspace/dexter-forense/captura-total/schemas/informe-schemas.md
  ~/workspace/dexter-forense/captura-total/schemas/schemas-reales.json

Uso: python3 tools/actualizar-v2.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAP = Path.home() / "workspace/dexter-forense/captura-total"
V2 = "[V2 captura total 2026-12-06] "

S200 = ["B07", "B08", "B12", "B13", "B14", "B15", "B37", "B38", "B39",
        "B42", "B43", "B46", "B93", "B94", "B142", "B144", "B145", "B150",
        "B152", "B153", "B154", "B155", "B176", "B217", "B219", "B220", "B221"]
S404 = ["B09", "B61", "B121", "B178", "B186", "B209", "B215", "B216", "B263"]
S500 = ["B146", "B147", "B148", "B149"]
BASE = "https://dexter-backend-prod.up.railway.app/v1"
HDRS = ["Authorization: Bearer <token de sesion Clerk, via getToken()>",
        "X-API-Key: <clave API por defecto embebida en el cliente; valor no reproducido>",
        "X-Client-Timezone: <zona IANA del sistema>"]


def _nota(e: dict, texto: str) -> None:
    e["notas"] = ((e.get("notas") or "") + "\n" + V2 + texto).strip()


def _nuevo(id_: str, metodo: str, ruta: str, call_site: str, body: dict,
           respuesta: dict, timeout=None, notas: str = "") -> dict:
    return {
        "id": id_, "grupo": "backend", "metodo": metodo, "ruta": ruta,
        "base": BASE, "estado": "observado", "call_site": call_site,
        "headers_requeridos": HDRS, "body": body, "respuesta": respuesta,
        "errores_tratamiento_cliente": [],
        "timeout_reintentos": timeout,
        "notas": V2 + notas,
        "observado_trafico_v3": None,
        "literal_en_cliente_js": {
            "encontrado": True,
            "detalle": f"literal '{ruta}' en el JS OTA 3.3.7 "
                       f"(ota-renderer/endpoints-ota.json, no_en_v8)"},
    }


def main() -> None:
    spec = json.loads((ROOT / "endpoints.json").read_text(encoding="utf-8"))
    eps = spec["endpoints"]
    by_id = {e["id"]: e for e in eps}
    res = json.loads((CAP / "sondeo-backend/resultados.json").read_text(encoding="utf-8"))
    s400 = sorted({r["id"] for r in res
                   if r.get("status") == 400 and r["id"].startswith("B")
                   and r["id"] != "B91b"})
    assert len(s400) == 60, f"se esperaban 60 endpoints con 400, hay {len(s400)}"

    # -- 1. Los 27 que devuelven 200 con "Not authenticated" -------------
    for eid in S200:
        e = by_id[eid]
        e["estado"] = "observado"
        _nota(e, "Sondeo 2026-12-06: sin sesion devuelve 200 "
                 '{"ok":false,"error":"Not authenticated"} (40 B) en vez de 401. '
                 "El clon reproduce ese cuerpo exacto.")
    e = by_id["B01"]
    e["estado"] = "observado"
    e["respuesta"]["origen"] = "observado_captura_total_20261206"
    _nota(e, 'Sondeo 2026-12-06: GET /v1/me sin sesion -> 200 '
             '{"ok":false,"user":null} (24 B). El clon reproduce ese cuerpo exacto.')

    # -- 2. Los 60 con validacion Zod (400) ------------------------------
    for eid in s400:
        e = by_id[eid]
        e["estado"] = "observado"
        _nota(e, "Sondeo 2026-12-06: ruta VIVA con validacion de esquema; el cuerpo "
                 "dummy del sondeo -> 400 VALIDATION_FAILED con issues[] "
                 "(datos/validacion-observada.json). El clon valida con esas reglas "
                 "exactas y devuelve los mismos issues.")
    _nota(by_id["B255"], "Sin issues[]: el cuerpo es "
         '{"ok":false,"error":"VALIDATION_FAILED","message":": Invalid UUID"} '
         "(el {id} de la ruta debe ser UUID).")
    _nota(by_id["B257"], "Sin issues[]: el cuerpo es "
         '{"ok":false,"error":"VALIDATION_FAILED","message":": Invalid UUID"} '
         "(el {id} de la ruta debe ser UUID).")
    _nota(by_id["B187"], "Re-sondeo con body {}: 400 VALIDATION_FAILED, "
         "issue /key invalid_type (key: string requerido).")

    # -- 3. Las 9 rutas que NO existen (404) ------------------------------
    for eid in ["B09", "B61", "B209"]:
        e = by_id[eid]
        e["estado"] = "observado"
        _nota(e, "Sondeo 2026-12-06: la ruta NO EXISTE en el servidor -> 404 "
                 '{"message":"Route <METODO>:<ruta> not found","error":"Not Found",'
                 '"statusCode":404}. El clon reproduce ese cuerpo con la ruta real.')
    for eid in ["B215", "B216"]:
        e = by_id[eid]
        e["estado"] = "observado"
        _nota(e, 'Sondeo 2026-12-06: la ruta NO EXISTE -> 404 '
                 '{"ok":false,"error":"NOT_AVAILABLE"}. El clon reproduce ese cuerpo.')
    e = by_id["B121"]
    e["estado"] = "observado"
    _nota(e, "Sondeo 2026-12-06: POST /v1/stream-manager/test -> 404 "
             "'Route POST:/v1/stream-manager/test not found' (la sub-ruta /test no "
             "existe; paths vistos: /intro, /remember, /prep-rule). El clon devuelve "
             "404 para sub-paths no listados.")
    e = by_id["B178"]
    e["estado"] = "observado"
    _nota(e, "Sondeo 2026-12-06: POST /v1/screen-watch?query=test -> 404 "
             "'Route POST:/v1/screen-watch?query=test not found' (la ruta no existe; "
             "la plantilla del contrato pierde el '?'). El clon reproduce ese 404.")
    e = by_id["B186"]
    e["estado"] = "observado"
    _nota(e, "Sondeo 2026-12-06: GET /v1/feedback/checkin -> 404 "
             "'Route GET:/v1/feedback/checkin not found'. CORRECCION OTA: el cliente "
             "llama con POST via oT (index-DHGI7qxy.js:1706); v8 decia GET. "
             "El POST es el endpoint nuevo N06.")
    e = by_id["B263"]
    _nota(e, "Captura total 2026-12-06: GET /v1/health -> 404 "
             "'Route GET:/v1/health not found' (H02); el /health real esta en la "
             "raiz, 200, 72 B, release '8effdc3', uptime_s creciente (H01).")

    # -- 4. Notificaciones: 500 sistematico -------------------------------
    for eid in S500:
        e = by_id[eid]
        e["estado"] = "observado"
        _nota(e, 'Sondeo 2026-12-06: 500 {"ok":false,"error":"INTERNAL_ERROR"} '
                 "(37 B), sistematico 4/4 reproducibles. El clon reproduce ese 500.")

    # -- 5. access/status, ui-updates, templates, /health -----------------
    e = by_id["B89"]
    e["respuesta"]["origen"] = "observado_captura_total_20261206"
    e["timeout_reintentos"] = ("AbortController 10 s (Tj, b7e = 1e4). Reintentos del "
                               "llamador (x7e): 2 s, 4 s, 6 s, tope 25 s (m7e/g7e), "
                               "confirmados (schemas-reales).")
    _nota(e, "Captura total 2026-12-06: AHORA responde 200 "
             '{"ok":true,"unlocked":true,"gate_enabled":false} (48 B, tres lecturas '
             "independientes: smoke test, barrido B89 y re-sondeo H08). El gate esta "
             "desactivado. El clon sirve ese cuerpo EXACTO (ya no es inferido).")
    e = by_id["B77"]
    e["estado"] = "observado"
    _nota(e, "Captura total 2026-12-06: POST real del cliente observado en trafico "
             "(req 434 B: {install_id, app_version, platform, arch, channel, events}) "
             '-> 200 {"ok":true,"stored":0} (22 B, sha256 9ce05e9f...). Timeout '
             "AbortSignal 15 s. El clon valida esos 6 campos y sirve el cuerpo exacto.")
    e = by_id["B244"]
    e["estado"] = "observado"
    e["respuesta"]["origen"] = "observado_captura_total_20261206"
    _nota(e, "Captura total 2026-12-06: catalogo PUBLICO, 200, 277.253 B, 204 "
             "plantillas (+ 14 packs, 14 layouts), sha256 0780982e... "
             "(B244-curl-curl-default.body). El clon sirve ese cuerpo TAL CUAL desde "
             "datos/templates-reales.json. OJO: B16 es otro endpoint (GET /v1/templates, "
             "401); no confundir.")
    e = by_id["B199"]
    _nota(e, "CORRECCION OTA: el cliente llama con POST via Da, que siempre es POST "
             "(index-DHGI7qxy.js:720); v8 decia GET. El clon anade el POST como N03 y "
             "mantiene el GET (el sondeo lo probo: 400 VALIDATION_FAILED con "
             "plan/interval invalidos -> ruta viva).")
    e = by_id["B90"]
    _nota(e, "Sondeo 2026-12-06 (curl): sin Bearer -> 401 'Not authenticated'. "
             "El clon en modo desarrollo emite tickets locales sin sesion "
             "(divergencia documentada en README.md).")

    # -- 6. SSE B91 --------------------------------------------------------
    e = by_id["B91"]
    e["estado"] = "observado"
    e["timeout_reintentos"] = ("Backoff Jz = [1 s, 2 s, 5 s, 10 s], reset en onopen; "
                               "heartbeat por evento 'ping' "
                               "(index-DPvWmDWj.js:24229, schemas-reales).")
    _nota(e, "Sondeo 2026-12-06: sin ticket -> 400 VALIDATION_FAILED /ticket "
             "(234 B, B91b); ticket inventado -> 401, 0 B (B91a). El clon reproduce "
             "ambos. Sin ticket valido no hay stream (requiere sesion Clerk).")

    # -- 7. Las 8 correcciones de schemas ----------------------------------
    for eid in ("B261", "B262"):
        e = by_id[eid]
        e["timeout_reintentos"] = ("Sin timeout en sH "
                                   "(index-DPvWmDWj.js:122429-122444: sin AbortController). "
                                   "El timeout es de la ejecucion local M9e: "
                                   "w = max(3 s, timeout_ms||60 s - 2,5 s), por defecto "
                                   "57,5 s; errores DESKTOP_TIMEOUT / DESKTOP_UNSUPPORTED "
                                   "/ DESKTOP_ERROR.")
        _nota(e, "CORRECCION schemas §7.1: v8 decia 'AbortController 15 s (sH)' — "
                 "FALSO. sH no tiene timeout.")
    for eid in ("B113", "B114", "B115", "B117", "B118", "B119", "B120", "B121"):
        _nota(by_id[eid], "CORRECCION schemas §7.2: el 'Dt' de AppShell "
             "(AppShell-w-TrG6Rt.js:5559, timeout por defecto Ip = 15 s, devuelve "
             "null en vez de lanzar) es OTRO Dt distinto del Dt de "
             "index-DPvWmDWj.js:23363 (lanza Error). Colision de nombres minificados "
             "entre chunks; no atribuir por nombre.")
    for eid in ("B209", "B210", "B211", "B212"):
        _nota(by_id[eid], "CORRECCION schemas §7.3: el Gn de "
             "index-DPvWmDWj.js:143977 es contraste de color, no constructor de URLs; "
             "la atribucion v8 'via Gn' no es fiable.")
    e = by_id["B116"]
    e["timeout_reintentos"] = "AbortController 60 s (Rp = 6e4, AppShell:5558), confirmado."
    _nota(e, "CORRECCION schemas §7.4: timeout 60 s confirmado.")
    e = by_id["B112"]
    e["timeout_reintentos"] = "AbortController 6 s inline (yie); cache 30 min (kNe)."
    _nota(e, "CORRECCION schemas §7.5: timeout 6 s inline, NO 15 s; cache 30 min.")
    e = by_id["B260"]
    e["timeout_reintentos"] = ("Poll cada 6 s (I9e = 6e3) solo con runs activos; "
                               "respuesta b.requests.")
    _nota(e, "CORRECCION schemas §7.6: poll 6 s solo con runs activos.")

    # -- 8. Los 10 endpoints OTA (N01-N10) ---------------------------------
    nuevos = [
        _nuevo("N01", "POST", "/access/account",
               "assets/index-DHGI7qxy.js:1375 (bV)",
               {"origen": "ota_sin_fragmento", "formato": "JSON", "campos": []},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin fragmento de request/response en el JS OTA; "
                               "el clon persiste la peticion (RECONSTRUIDO)."},
               notas="Endpoint OTA no en v8 (endpoints-ota.json no_en_v8). Sin "
                     "fragmento de cuerpo en el JS: el clon lo persiste de forma "
                     "generica y marca RECONSTRUIDO."),
        _nuevo("N02", "POST", "/access/redeem",
               "assets/index-DHGI7qxy.js:1375 (bV)",
               {"origen": "observado_ota", "formato": "JSON",
                "campos": [{"nombre": "code", "tipo": "string (codigo redeem, trim())",
                            "requerido": True,
                            "notas": "Entidad dispositivo en schemas-reales §6"},
                           {"nombre": "device_id", "tipo": "string",
                            "requerido": False, "notas": ""}]},
               {"origen": "observado_ota", "campos_leidos_por_el_cliente":
                ["ok", "unlocked", "allowed"],
                "descripcion": "Respuesta {ok, unlocked, allowed} leida por el "
                               "cliente (schemas-reales §6, entidad dispositivo)."},
               notas="Endpoint OTA no en v8. El clon valida code (string no vacio "
                     "tras trim) y responde {ok:true, unlocked:true, allowed:true} "
                     "RECONSTRUIDO; la forma de la respuesta viene del cliente, no "
                     "del servidor (sin sesion no se pudo observar)."),
        _nuevo("N03", "POST", "/billing/change-preview",
               "assets/index-DHGI7qxy.js:720 (Da, helper siempre POST)",
               {"origen": "observado_ota", "formato": "JSON",
                "campos": [{"nombre": "plan",
                            "tipo": "string (standard|pro|max)", "requerido": True,
                            "notas": "Enum observado en el sondeo (B199 400)"},
                           {"nombre": "interval",
                            "tipo": "string (month|year)", "requerido": False,
                            "notas": "Enum observado en el sondeo (B199 400)"}]},
               {"origen": "observado_ota", "campos_leidos_por_el_cliente": ["*"],
                "descripcion": "Vista previa de cambio de plan (misma logica que B199)."},
               notas="CORRECCION de metodo: v8 documentaba GET (B199); el cliente "
                     "usa POST via Da. El clon sirve el POST aqui y mantiene el GET "
                     "en B199 (ruta viva segun el sondeo)."),
        _nuevo("N04", "POST", "/commands/preview",
               "assets/CommandsPage-DYDqib_T.js:1 (fetch)",
               {"origen": "ota_sin_fragmento", "formato": "JSON", "campos": []},
               {"origen": "observado_ota", "campos_leidos_por_el_cliente":
                ["response", "is_live"],
                "descripcion": "El cliente lee response e is_live del resultado "
                               "(fragmento 'response:a,is_live:t')."},
               notas="Endpoint OTA no en v8; NO esta en el instalado 3.5.3 "
                     "(en_instalado false). El clon responde "
                     "{ok:true, response:'', is_live:false} RECONSTRUIDO."),
        _nuevo("N05", "GET", "/dexter-chat/thread",
               "assets/index-DHGI7qxy.js:720 (Fa)",
               {"origen": "sin_cuerpo", "formato": "sin cuerpo", "campos": []},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin evidencia de respuesta en el JS OTA."},
               notas="Endpoint OTA no en v8. El clon lo sirve con el CRUD generico "
                     "persistido (lista de hilos, RECONSTRUIDO)."),
        _nuevo("N06", "POST", "/feedback/checkin",
               "assets/index-DHGI7qxy.js:1706 (oT, via tC)",
               {"origen": "sin_cuerpo", "formato": "sin cuerpo", "campos": []},
               {"origen": "observado_ota", "campos_leidos_por_el_cliente":
                ["ok", "brief", "key", "reason"],
                "descripcion": "ok===true con brief no vacio y key -> se usa; si no "
                               "-> {ok:false, reason} (campos de B186)."},
               "AbortController 12 s (tC).",
               notas="CORRECCION de metodo: v8 documentaba GET (B186), que devuelve "
                     "404 observado; el cliente usa POST. Sin feedback configurado "
                     "el clon responde {ok:false, reason:'sin_feedback_configurado'} "
                     "RECONSTRUIDO."),
        _nuevo("N07", "PATCH", "/integrations/{param}/enabled",
               "assets/index-DHGI7qxy.js:664 (At)",
               {"origen": "observado_ota", "formato": "JSON",
                "campos": [{"nombre": "enabled", "tipo": "boolean",
                            "requerido": True,
                            "notas": "Fragmento 'enabled:n' en el JS OTA"}]},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin evidencia de respuesta en el JS OTA."},
               notas="Endpoint OTA no en v8. El clon valida enabled (boolean) y "
                     "persiste el estado (RECONSTRUIDO)."),
        _nuevo("N08", "GET", "/moderation/ai-global-rule",
               "assets/index-DHGI7qxy.js:664 (At)",
               {"origen": "sin_cuerpo", "formato": "sin cuerpo", "campos": []},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin evidencia de respuesta en el JS OTA."},
               notas="Endpoint OTA no en v8; NO esta en el instalado 3.5.3. El clon "
                     "sirve la regla global almacenada (RECONSTRUIDO)."),
        _nuevo("N09", "PUT", "/moderation/ai-global-rule",
               "assets/index-DHGI7qxy.js:664 (At)",
               {"origen": "observado_ota", "formato": "JSON",
                "campos": [{"nombre": "text", "tipo": "string",
                            "requerido": True,
                            "notas": "Fragmento 'text:t' en el JS OTA"}]},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin evidencia de respuesta en el JS OTA."},
               notas="Endpoint OTA no en v8; NO esta en el instalado 3.5.3. El clon "
                     "valida text (string) y persiste la regla (RECONSTRUIDO)."),
        _nuevo("N10", "DELETE", "/moderation/blacklist/clear",
               "assets/index-DHGI7qxy.js:664 (At)",
               {"origen": "sin_cuerpo", "formato": "sin cuerpo", "campos": []},
               {"origen": "ota_sin_evidencia", "campos_leidos_por_el_cliente": [],
                "descripcion": "Sin evidencia de respuesta en el JS OTA."},
               notas="Endpoint OTA no en v8; NO esta en el instalado 3.5.3. El clon "
                     "borra la blacklist persistida y responde {ok:true, cleared:N} "
                     "RECONSTRUIDO."),
    ]
    for n in nuevos:
        assert n["id"] not in by_id, n["id"]
        eps.append(n)
        by_id[n["id"]] = n
    assert len(eps) == 299, len(eps)

    # Totales del spec (si existen, se actualizan).
    if "totales" in spec and isinstance(spec["totales"], dict):
        spec["totales"]["endpoints"] = 299
    spec["version"] = "v2-captura-total-20261206"
    (ROOT / "endpoints.json").write_text(
        json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # -- endpoints-estado.json --------------------------------------------
    estado = json.loads((ROOT / "endpoints-estado.json").read_text(encoding="utf-8"))
    ent = {e["id"]: e for e in estado["endpoints"]}
    a_real = (["B01"] + S200 + ["B77", "B244"] + S500
              + ["B186", "B09", "B61", "B121", "B178", "B209", "B215", "B216"])
    for eid in a_real:
        ent[eid]["implementacion"] = "real_local"
        ent[eid]["estado"] = "observado"
    for n in nuevos:
        ent[n["id"]] = {
            "id": n["id"], "grupo": "backend", "metodo": n["metodo"],
            "ruta": n["ruta"], "estado": "observado",
            "implementacion": "real_local" if n["id"] == "N03" else "persistido",
            "local": True}
    for eid in s400:
        if eid in ent:
            ent[eid]["estado"] = "observado"
    estado["endpoints"] = [ent[e["id"]] for e in eps]  # mismo orden que endpoints.json
    assert len(estado["endpoints"]) == 299
    estado["resumen"] = {
        "total": 299,
        "por_implementacion": dict(Counter(e["implementacion"]
                                           for e in estado["endpoints"])),
        "por_grupo": dict(Counter(e["grupo"] for e in estado["endpoints"])),
        "por_estado": dict(Counter(e["estado"] for e in estado["endpoints"])),
        "local_http": sum(1 for e in estado["endpoints"] if e["local"]),
    }
    (ROOT / "endpoints-estado.json").write_text(
        json.dumps(estado, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("endpoints.json: 299 endpoints")
    print("resumen:", json.dumps(estado["resumen"], ensure_ascii=False))


if __name__ == "__main__":
    main()
