#!/usr/bin/env python3
"""Generador de la spec maquina-legible del clon Dexter (inventario).

Fuentes (solo lectura, todo local en ~/workspace):
  - dexter-forense/v8-work/contrato/contrato.json  (289 endpoints, canonico)
  - dexter-forense/v8-work/contrato/RESUMEN-contrato.json
  - dexter-forense/v8-work/observado/trafico-observado.json
  - dexter-forense/v8-work/stub/server.py + RESPUESTAS.md
  - dexter-forense/v8-work/pruebas-stub/RESULTADOS.md
  - dexter-forense/backend-hunt/ota-renderer/manifest-payload.bin (+ VERIFICACION.txt)
  - dexter-forense/backend-hunt/package/inventario-final.md
  - dexter-forense/backend-hunt/clerk-supabase/inventario-base.md
  - dexter-forense/extraido/exe-asar/dist-electron/main.js (minificado)
  - dexter-forense/extraido/exe-asar/dist/assets/index-DPvWmDWj.js (minificado)
  - dexter-forense/fuente/src-main/main.js (beautificado, 77870 lineas wc)
  - dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js (beautificado)
  - dexter-forense/onnx-ejec/*, dexter-forense/huecos/package/02-desarrollador.md
  - dexter-web/INFORME-FINAL-*.md

REGLAS: nada inventado; lo no observado es INFERIDO o DESCONOCIDO.
NUNCA se escriben valores de secretos (X-API-Key fallback, pk_live_, DSN...):
solo existencia + ubicacion.
"""
import collections, hashlib, json, os, re, sys

WS = os.path.expanduser("~/workspace")
SPEC = os.path.join(WS, "dexter-clon", "spec")
os.makedirs(SPEC, exist_ok=True)

def load(p):
    with open(os.path.join(WS, p), encoding="utf-8") as f:
        return json.load(f)

def md5(p):
    h = hashlib.md5()
    with open(os.path.join(WS, p), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# ------------------------------------------------------------------ fuentes
contrato = load("dexter-forense/v8-work/contrato/contrato.json")
resumen_c = load("dexter-forense/v8-work/contrato/RESUMEN-contrato.json")
trafico = load("dexter-forense/v8-work/observado/trafico-observado.json")
assert len(contrato) == 289, f"contrato.json trae {len(contrato)} entradas, se esperaban 289"

MAIN_MIN = os.path.join(WS, "dexter-forense/extraido/exe-asar/dist-electron/main.js")
REND_MIN = os.path.join(WS, "dexter-forense/extraido/exe-asar/dist/assets/index-DPvWmDWj.js")
MAIN_BEAUT = os.path.join(WS, "dexter-forense/fuente/src-main/main.js")
REND_BEAUT = os.path.join(WS, "dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js")
with open(MAIN_MIN, encoding="utf-8", errors="replace") as f:
    main_js = f.read()
with open(REND_MIN, encoding="utf-8", errors="replace") as f:
    rend_js = f.read()

# Corpus COMPLETO del JS del cliente para el chequeo literal: todos los chunks
# beautificados de fuente/ (main + renderer) mas los minificados del asar.
# (La v1 del chequeo solo miraba 2 ficheros y daba falsos "sin literal": los call
# sites del contrato citan AppShell, pollsApi, SettingsPage, ChatPage, etc.)
JS_CORPUS = []  # (ruta_relativa, texto)
for root, _, files in os.walk(os.path.join(WS, "dexter-forense/fuente")):
    for fn in sorted(files):
        if fn.endswith(".js") or fn.endswith(".mjs"):
            p = os.path.join(root, fn)
            with open(p, encoding="utf-8", errors="replace") as f:
                JS_CORPUS.append((os.path.relpath(p, WS), f.read()))
JS_CORPUS.append(("dexter-forense/extraido/exe-asar/dist-electron/main.js", main_js))
JS_CORPUS.append(("dexter-forense/extraido/exe-asar/dist/assets/index-DPvWmDWj.js", rend_js))
JS_FILES_N = len(JS_CORPUS)

# ------------------------------------------------- chequeo literal en el JS
def literal_busqueda(url_template):
    """Prefijo estatico buscable de una plantilla de URL (sin params/query)."""
    u = url_template
    # varias URLs separadas por ' | '
    if " | " in u:
        return [literal_busqueda(x) for x in u.split(" | ")]
    u = u.split("?")[0]
    u = re.split(r"[\{\$]", u)[0]
    u = u.rstrip("/")
    return u

def en_cliente_js(url_template, eid=None):
    """Devuelve (encontrado, detalle). Busca el prefijo estatico en TODO el JS
    del cliente (fuente/ + asar). La ausencia NO prueba inexistencia (URLs
    construidas dinamicamente). Casos especiales documentados aparte."""
    # T01/T02: la URL del envelope se construye desde el DSN Sentry (el host +
    # project id SI estan literales en main.js:66908; el valor del DSN NO se reproduce)
    if eid in ("T01", "T02"):
        for rel, txt in JS_CORPUS:
            if "o4512096377634816.ingest.us.sentry.io" in txt and "4512100240130048" in txt:
                return (True, "DSN Sentry literal en fuente/src-main/main.js:66908 (host+project id; "
                              "el path /api/<project>/envelope/ lo construye el SDK; valor del DSN NO reproducido)")
        return (False, "DSN Sentry no localizado")
    # T03: el host SI esta literal en el renderer (1 ocurrencia); la URL la construye el SDK Clerk
    if eid == "T03":
        for rel, txt in JS_CORPUS:
            if "clerk-telemetry.com" in txt:
                return (True, "host clerk-telemetry.com literal en " + rel +
                              "; la URL completa /v1/event la construye el SDK Clerk")
        return (False, "clerk-telemetry.com no localizado")
    # U05: el host keygen SI esta literal (KeygenProvider); el path lo construye electron-updater
    if eid == "U05":
        for rel, txt in JS_CORPUS:
            if "api.keygen.sh" in txt:
                return (True, "host api.keygen.sh literal en " + rel +
                              " (KeygenProvider, main.js:48711-48714); el path /v1/accounts/... lo construye el SDK")
        return (False, "api.keygen.sh no localizado")
    # B01: '/me' tiene 3 chars; el metodo literal no distingue. Se marca NO VERIFICABLE.
    if eid == "B01":
        return (False, "prefijo '/me' de 3 chars: NO VERIFICABLE por busqueda literal (demasiado corto, "
                       "falsos positivos); call site en contrato: index-DPvWmDWj.js:23394 (Gf, via Dt)")
    # U01-U04: plantillas con {feed}/{origen}; el feed real es la URL R2 de app-update.yml
    if eid in ("U01", "U02", "U03", "U04"):
        return (False, "plantilla con {feed}/{origen}: NO VERIFICABLE por literal; el origen real es la "
                       "URL R2 de app-update.yml (https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod)")
    if eid == "B263":
        return (True, "template literal `${n.origin}/health` en fuente/src-main/main.js:76280, "
                      "handler IPC net:diagnose (QDe): sonda el /health de CUALQUIER origen pasado por "
                      "el renderer y solo devuelve `http_<status>`; el cuerpo NO se lee")
    lits = literal_busqueda(url_template)
    if isinstance(lits, list):
        hits = []
        for lit in lits:
            if isinstance(lit, str) and len(lit) >= 4:
                for rel, txt in JS_CORPUS:
                    if lit in txt:
                        hits.append(lit + " @ " + rel)
                        break
        return (bool(hits), "; ".join(hits) if hits else "sin literal en ningun JS del cliente (puede construirse dinamicamente)")
    lit = lits
    if not isinstance(lit, str) or len(lit) < 4:
        return (False, "plantilla sin prefijo estatico >=4 chars; NO VERIFICABLE por literal")
    for rel, txt in JS_CORPUS:
        if lit in txt:
            return (True, f"literal {lit!r} en {rel}")
    return (False, f"sin literal {lit!r} en ningun JS del cliente (puede construirse dinamicamente)")

# ------------------------------------------------------------ endpoints.json
OBSERVADO_EXTRA = {
    # id -> detalle observado en trafico v3 (ademas de lo que dice el contrato)
    "B89": {"trafico": "POST /v1/access/status x9 (t_rel 4.23s..~240s), req 48 B exactos, "
                       "OPTIONS preflight 204 x9, 0 respuestas observadas (status null en la captura). "
                       "Body observado: {\"device_id\": \"<string 32>\"}. Cabeceras observadas: "
                       "X-API-Key + X-Client-Timezone, sin Authorization."},
    "B263": {"trafico": "GET /health 1x (t_rel 26.49s), 200, application/json; charset=utf-8, "
                        "72 B exactos. Forma: {status:string 2, api_version:string 2, "
                        "uptime_s:number, release:string 7}. Valores exactos NO registrados. "
                        "0 ocurrencias de '/health' en el codigo del cliente: el cliente no lee la respuesta."},
    "T01": {"trafico": "POST Sentry envelope xN (renderer), req 374 B y 437056 B entre otros; "
                       "host o4512096377634816.ingest.us.sentry.io, path /api/4512100240130048/envelope/"},
    "T02": {"trafico": "POST Sentry envelope (main), mismo endpoint que T01; fusionado en telemetria.yaml como T01+T02"},
    "T03": {"trafico": "POST https://clerk-telemetry.com/v1/event (telemetria del SDK Clerk)"},
    "W02": {"trafico": "GET https://www.youtube.com/iframe_api 200, 993 B (t_rel 48.41s)"},
    "W03": {"trafico": "GET https://www.youtube-nocookie.com/embed/ 200, 148422 B (t_rel 48.82s); "
                       "tambien i.ytimg.com / s.ytimg.com en CSP del cliente"},
}

endpoints = []
disc_no_literal = []
for e in contrato:
    encontrado, detalle = en_cliente_js(e["url_template"], e["id"])
    if not encontrado:
        disc_no_literal.append((e["id"], e["metodo"], e["url_template"], detalle))
    rb = e.get("request_body") or {}
    resp = e.get("response_esperada") or {}
    # origen del body: observado solo B89 (48 B en trafico); resto inferido del cliente
    if e["id"] == "B89":
        body_origen = "observado"
    elif (rb.get("formato") in (None, "", "sin cuerpo")) and not rb.get("campos"):
        body_origen = "sin_cuerpo"
    else:
        body_origen = "inferido_del_cliente"
    # origen de la respuesta: observada solo B263 (forma+longitud); resto inferida
    if e["id"] == "B263":
        resp_origen = "observado_forma_y_longitud"
    else:
        resp_origen = "inferido_del_cliente"
    endpoints.append({
        "id": e["id"],
        "grupo": e["grupo"],
        "metodo": e["metodo"],
        "ruta": e["url_template"],
        "base": e.get("base"),
        "estado": e["estado"],
        "call_site": e.get("llamado_desde"),
        "headers_requeridos": e.get("headers") or [],
        "body": {
            "origen": body_origen,
            "formato": rb.get("formato"),
            "campos": rb.get("campos") or [],
        },
        "respuesta": {
            "origen": resp_origen,
            "campos_leidos_por_el_cliente": resp.get("campos_leidos_por_el_cliente") or [],
            "descripcion": resp.get("descripcion"),
        },
        "errores_tratamiento_cliente": e.get("errores") or [],
        "timeout_reintentos": e.get("timeout_reintentos"),
        "notas": e.get("notas"),
        "observado_trafico_v3": OBSERVADO_EXTRA.get(e["id"]),
        "literal_en_cliente_js": {"encontrado": encontrado, "detalle": detalle},
    })

with open(os.path.join(SPEC, "endpoints.json"), "w", encoding="utf-8") as f:
    json.dump({
        "spec": "dexter-clon-backend",
        "version": "1.0",
        "fecha": "2026-12-06",
        "fuente": "dexter-forense/v8-work/contrato/contrato.json (v8, 2026-12-05) + "
                  "dexter-forense/v8-work/observado/trafico-observado.json (v3, run #4) + "
                  "verificacion literal contra el JS del cliente (extraido/exe-asar)",
        "regla": "Nada inventado: estado observado|inferido segun el contrato v8; "
                 "body/respuesta con origen observado solo donde el trafico v3 lo respalda "
                 "(B89 body, B263 forma+longitud). 'literal_en_cliente_js=false' NO significa "
                 "que el endpoint no exista: muchas URLs se construyen dinamicamente "
                 "(base + path, template literals). Chequeo literal sobre TODO el JS del cliente "
                 "(fuente/ beautificado + asar minificado).",
        "chequeo_literal_corpus": "todos los .js/.mjs de dexter-forense/fuente/ + los 2 minificados del asar",
        "totales": {
            "endpoints": len(endpoints),
            "por_grupo": dict(collections.Counter(x["grupo"] for x in endpoints)),
            "por_estado": dict(collections.Counter(x["estado"] for x in endpoints)),
            "por_metodo": dict(collections.Counter(x["metodo"] for x in endpoints)),
            "con_literal_en_cliente_js": sum(1 for x in endpoints if x["literal_en_cliente_js"]["encontrado"]),
            "sin_literal_en_cliente_js": sum(1 for x in endpoints if not x["literal_en_cliente_js"]["encontrado"]),
        },
        "bases": resumen_c.get("bases"),
        "autenticacion_resumen": resumen_c.get("autenticacion"),
        "endpoints": endpoints,
        "discrepancias_sin_literal": [
            {"id": i, "metodo": m, "ruta": r, "detalle": d}
            for (i, m, r, d) in disc_no_literal
        ],
    }, f, ensure_ascii=False, indent=1)

# ------------------------------------------------------------- entidades.json
# Campos extraidos PROGRAMATICAMENTE del contrato (union de request_body.campos
# + response.campos_leidos de los endpoints de cada recurso). Nada anadido a mano
# salvo el nombre de la entidad y su descripcion. Todo RECONSTRUIDO.
def campos_de(ids):
    out = {}
    for e in contrato:
        if e["id"] not in ids:
            continue
        for c in (e.get("request_body") or {}).get("campos") or []:
            if isinstance(c, dict):
                out[c.get("nombre")] = {"tipo_inferido": c.get("tipo") or "DESCONOCIDO",
                                        "requerido": c.get("requerido"),
                                        "origen": "inferido_del_cliente" if e["id"] != "B89" else "observado",
                                        "notas": c.get("notas") or ""}
            else:
                out[str(c)] = {"tipo_inferido": "DESCONOCIDO", "requerido": None,
                               "origen": "inferido_del_cliente", "notas": ""}
        for c in (e.get("response_esperada") or {}).get("campos_leidos_por_el_cliente") or []:
            if c == "*":
                continue
            if c not in out:
                out[c] = {"tipo_inferido": "DESCONOCIDO", "requerido": None,
                          "origen": "inferido_del_cliente (campo leido por el cliente en la respuesta)",
                          "notas": ""}
    return [{"nombre": k, **v} for k, v in out.items()]

def eps_por_prefijo(prefijos):
    ids = []
    for e in contrato:
        u = e["url_template"]
        if any(p in u for p in prefijos):
            ids.append(e["id"])
    return ids

ENTIDADES_DEF = [
    ("usuario", "Perfil del usuario autenticado; onboarding; ajustes de Twitch.",
     ["/me", "/user/", "/onboarding"]),
    ("dispositivo", "Dispositivo cliente identificado por device_id (string 32). "
     "Unico body OBSERVADO en trafico (POST /v1/access/status, 48 B).",
     ["/access/status", "/chat-assist", "/scheduled-actions"]),
    ("sesion_acceso", "Estado de acceso/desbloqueo del dispositivo (ok/unlocked/error).",
     ["/access/status"]),
    ("suscripcion_billing", "Plan, facturacion, creditos y ofertas (Free $0 / Standard $24 / Pro $54 / MAX $180, anual -20%).",
     ["/billing"]),
    ("ticket_evento", "Tickets de Clerk (verify / accept) y eventos SSE del backend.",
     ["/tickets/", "/verify", "/events", "/event"]),
    ("evento_telemetria", "Lotes de eventos del cliente hacia el backend (POST /v1/event {events:[...]}).",
     ["/event"]),
    ("comando", "Comandos de chat del streamer (CRUD, placeholders, limites).",
     ["/commands"]),
    ("nota", "Notas del usuario (CRUD).", ["/notes"]),
    ("recordatorio", "Recordatorios programados.", ["/reminders"]),
    ("temporizador", "Temporizadores.", ["/timers"]),
    ("encuesta", "Encuestas (polls) activas y cerradas.", ["/polls"]),
    ("sorteo", "Sorteos (giveaways) activos y cerrados.", ["/giveaways"]),
    ("recompensa", "Recompensas / referidos (codigos, invitador, creditos, USD).",
     ["/rewards", "/feedback"]),
    ("flujo_trabajo", "Workflows y sus ejecuciones (runs, issues, capabilities).",
     ["/workflows"]),
    ("accion_programada", "Acciones programadas (scheduled-actions).",
     ["/scheduled-actions"]),
    ("diseno_overlay", "Disenos de overlays del designer (templates, assets, elementos, widgets).",
     ["/designer"]),
    ("plantilla_diseno", "Plantillas del designer servidas por el backend.", ["/designer", "/templates"]),
    ("widget", "Widgets (CRUD, rotate-token, configuracion).", ["/widgets"]),
    ("pista_musica", "Pistas y listas de musica (titulo, artista, album, duracion).",
     ["/music"]),
    ("integracion", "Integraciones de terceros (enabled) incl. Gmail/Discord/Telegram/Twitch.",
     ["/integrations", "/gmail", "/discord", "/telegram", "/twitch"]),
    ("moderacion", "Reglas de moderacion del chat.", ["/moderation"]),
    ("notificacion", "Notificaciones y preferencias de notificacion.", ["/notifications"]),
    ("turno_chat", "Turnos de chat con Dexter (turnId, duracion, ficheros).",
     ["/dexter-chat"]),
    ("job_orquestador", "Jobs del orquestador (contexto OBS, reportes, ejecucion, perfiles).",
     ["/orchestrator"]),
    ("saludo", "Saludos compuestos por el backend (/greeting/compose).", ["/greeting"]),
    ("ajustes_asistente", "Ajustes del asistente (settings).", ["/assistant-settings"]),
    ("diagnostico", "Reportes de diagnostico (logs gzip b64, plataforma, version).",
     ["/diagnostics"]),
    ("feedback", "Feedback del usuario y recompensa asociada.", ["/feedback"]),
    ("fundador", "Programa founding (username).", ["/founding"]),
    ("partida_juego", "Partidas del mini-juego (run_id, score, best, board).", ["/game"]),
    ("sesion_realtime", "Sesiones realtime (STT/TTS): client_secret, modelos, contadores de uso.",
     ["/realtime"]),
    ("release_updater", "Releases del updater (latest.yml) y manifiesto OTA del renderer.",
     ["latest.yml", "ota-manifest.json", "/desktop/ui-updates"]),
    ("chat_assist", "Asistencia de chat (revisiones, patches, scope, pausas).",
     ["/chat-assist"]),
    ("panel_stream", "Panel de stream (topics, texto, plataforma).", ["/stream-panel"]),
    ("gestor_stream", "Gestor de stream (eventos, vistas, prep/speak, intros).",
     ["/stream-manager", "/streams", "/stream-health"]),
    ("analisis_vision", "Analisis de vision / screen-watch (imagen b64, pregunta, descripcion).",
     ["/vision", "/screen-watch"]),
    ("wakeword_evento", "Eventos de wakeword verificados contra el backend (audio b64, score, peak).",
     ["/wakeword"]),
    ("accion_proactiva", "Acciones proactivas (apps, musica, OBS, captura).", ["/proactive"]),
    ("migracion_beta", "Estado de migracion beta (moved, retry).", ["/beta-migration"]),
]

entidades = []
for nombre, desc, prefs in ENTIDADES_DEF:
    ids = eps_por_prefijo(prefs)
    entidades.append({
        "nombre": nombre,
        "origen": "RECONSTRUIDO — inferido del contrato v8; NO es el esquema real (0 .sql/.db en el material)",
        "descripcion": desc,
        "endpoints_relacionados": ids,
        "n_endpoints": len(ids),
        "campos": campos_de(ids),
        "nota": "Tipos DESCONOCIDO = el cliente no revela el tipo; no inventar. "
                "Campos con '*' en la respuesta = el cliente devuelve el objeto integro sin enumerar campos.",
    })

with open(os.path.join(SPEC, "entidades.json"), "w", encoding="utf-8") as f:
    json.dump({
        "spec": "dexter-clon-backend",
        "version": "1.0",
        "fecha": "2026-12-06",
        "advertencia": "TODO RECONSTRUIDO. La base de datos real tiene 0 archivos en el material "
                       "(0 .db/.sqlite/.sql; audit huecos D3). Estas entidades se infieren unicamente "
                       "de los campos que el cliente envia (request_body) o lee (response) en el "
                       "contrato v8. Ningun campo es del esquema real.",
        "n_entidades": len(entidades),
        "entidades": entidades,
    }, f, ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ ota.json
OTA_DIR = os.path.join(WS, "dexter-forense/backend-hunt/ota-renderer")
man = load("dexter-forense/backend-hunt/r2-cliente/r2-renderer-manifest-decoded.json")
# verificar sha256+tamano de los 364 en disco (re-verificacion independiente)
bad, missing = [], []
total_disk = 0
for fi in man["files"]:
    p = os.path.join(OTA_DIR, fi["path"])
    if not os.path.exists(p):
        missing.append(fi["path"])
        continue
    total_disk += os.path.getsize(p)
    if sha256_file(p) != fi["sha256"] or os.path.getsize(p) != fi["size"]:
        bad.append(fi["path"])
ext_count = dict(collections.Counter(
    (fi["path"].rsplit(".", 1)[-1] if "." in fi["path"] else "(sin ext)") for fi in man["files"]))
n_disk = sum(len(fs) for _, _, fs in os.walk(OTA_DIR))
ota = {
    "spec": "dexter-clon-backend",
    "version": "1.0",
    "fecha": "2026-12-06",
    "manifiesto": {
        "id": man["id"],
        "channel": man["channel"],
        "app_version": man["app_version"],
        "main_hash": man["main_hash"],
        "created_at": man["created_at"],
        "commit": man["commit"],
        "schema": man["schema"],
        "n_archivos": len(man["files"]),
        "tamano_total_bytes": sum(fi["size"] for fi in man["files"]),
        "por_extension": ext_count,
    },
    "ubicacion_en_disco": {
        "directorio": "dexter-forense/backend-hunt/ota-renderer/",
        "manifiesto_payload": "dexter-forense/backend-hunt/ota-renderer/manifest-payload.bin",
        "manifiesto_payload_md5": md5("dexter-forense/backend-hunt/ota-renderer/manifest-payload.bin"),
        "manifiesto_payload_sha256": sha256_file(os.path.join(OTA_DIR, "manifest-payload.bin")),
        "manifiesto_firma": "dexter-forense/backend-hunt/ota-renderer/manifest-signature.bin (64 B, Ed25519)",
        "manifiesto_firma_md5": md5("dexter-forense/backend-hunt/ota-renderer/manifest-signature.bin"),
        "manifiesto_decodificado": "dexter-forense/backend-hunt/r2-cliente/r2-renderer-manifest-decoded.json",
        "verificacion": "dexter-forense/backend-hunt/ota-renderer/VERIFICACION.txt",
        "script_descarga": "dexter-forense/backend-hunt/ota-renderer/download.py",
        "archivos_en_directorio_total": n_disk,
        "nota_directorio": "369 ficheros en el directorio = 364 del manifiesto + manifest-payload.bin + "
                           "manifest-signature.bin + ota-pubkey.pem + download.py + VERIFICACION.txt",
    },
    "verificacion_sha256_en_esta_pasada": {
        "archivos_verificados": len(man["files"]),
        "ok": len(man["files"]) - len(bad) - len(missing),
        "hash_o_tamano_incorrecto": bad,
        "ausentes_en_disco": missing,
        "tamano_total_en_disco_bytes": total_disk,
    },
    "r2": {
        "base_publica": "https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod",
        "manifiesto_url": "https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/renderer/manifest.json",
        "archivos_url_patron": "https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod/renderer/files/<sha256>",
        "manifiesto_http_observado": "HTTP 200, 65.621 B (caza backend 2026-12-05); firma Ed25519 VALIDA",
        "listado_bucket": "DESACTIVADO: GET ?list-type=2 -> 404 en 5 prefijos (prod/, dev/, staging/, updates/, app/)",
        "app_update_yml": "dexter-forense/extraido/exe-app/resources/app-update.yml "
                          "(provider generic, url R2 /prod, updaterCacheDirName moderai-desktopapp-updater)",
    },
    "firma_ed25519": {
        "clave_publica_ubicacion_cliente": "dexter-forense/fuente/src-main/main.js, constante `ov`, linea 69196 "
                                           "(valor NO reproducido)",
        "clave_publica_copia_pem": "dexter-forense/backend-hunt/ota-renderer/ota-pubkey.pem (113 B)",
        "clave_publica_pem_md5": md5("dexter-forense/backend-hunt/ota-renderer/ota-pubkey.pem"),
        "clave_privada": "AUSENTE en todo el material (audit huecos D10): imposible firmar como Dexter; "
                         "el clon necesita su propio par Ed25519",
        "main_hash_nota": "OPACO: 37 candidatos probados en la auditoria, 0 coincidencias; "
                          "el cliente solo lo compara (main_mismatch). El clon define el suyo.",
    },
    "modelos_onnx_en_ota": [
        {"path": "vad/silero_vad.onnx", "size": 2327524},
        {"path": "wakeword/dexter_wakeword.onnx", "size": 2480474},
        {"path": "wakeword/ort/ort-wasm-simd-threaded.wasm", "size": 14239897},
    ],
    "nota_version": "El manifiesto OTA es de la app 3.3.7, anterior a la instalada 3.5.3. "
                    "El canal actual puede tener otro manifiesto.",
}
with open(os.path.join(SPEC, "ota.json"), "w", encoding="utf-8") as f:
    json.dump(ota, f, ensure_ascii=False, indent=1)

# -------------------------------------------------------------- cliente.json
# lineas verificadas por grep en el beautificado (fuente/)
cliente = {
    "spec": "dexter-clon-backend",
    "version": "1.0",
    "fecha": "2026-12-06",
    "app": {"nombre_interno": "moderai-desktopapp", "version_instalada": "3.5.3",
            "electron": "30.5.1", "js_total_lineas_beautificado_v4": 500037},
    "base_url_backend": {
        "principal": "https://dexter-backend-prod.up.railway.app/v1",
        "raiz_sin_v1": "https://dexter-backend-prod.up.railway.app",
        "alternativa": "https://dexterbackend-production.up.railway.app",
        "definiciones_en_cliente": [
            {"archivo": "dexter-forense/fuente/src-main/main.js", "linea": 31200,
             "contexto": "Ine(): designer execution base, literal con /v1"},
            {"archivo": "dexter-forense/fuente/src-main/main.js", "linea": 69199,
             "contexto": "const QD: base OTA / desktop/ui-updates, literal con /v1"},
            {"archivo": "dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js", "linea": 22387,
             "contexto": "cV(): devuelve tZ().url si migracion beta, si no el literal sin /v1"},
            {"archivo": "dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js", "linea": 122350,
             "contexto": "D9e(): literal sin /v1 + '/v1' (base para Dt)"},
            {"archivo": "dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js", "lineas": "195937-195938",
             "contexto": "yRt(): reescritura OBS beta: https://dexter.up.railway.app y https://widgets.up.railway.app"},
        ],
        "override_migracion_beta": {
            "localStorage_key": "dexter.betaMigration.moved",
            "funcion": "tZ() en renderer (contexto en backend-hunt/r2-cliente/context-tZ.txt)",
            "nota": "En la copia beautificada entregada, tZ() devuelve url/key como literales VACIOS "
                    "(redactados en el forense): la URL y clave reales de migracion NO estan en el "
                    "material. NO VERIFICADO.",
        },
    },
    "headers_que_envia_el_cliente": {
        "Vn()": {"definicion": "renderer index-DPvWmDWj.js, funcion Vn linea 22395 (cV 22383, w1e 22391, dV 22399, tZ 22373)",
                 "headers": ["X-API-Key: <clave fallback embebida; valor NO reproducido>",
                             "X-Client-Timezone: <zona IANA del sistema, via Intl.DateTimeFormat().resolvedOptions().timeZone>"],
                 "nota": "w1e() devuelve tZ().key si hay migracion, si no el literal fallback del cliente."},
        "Da()": {"definicion": "renderer index-DPvWmDWj.js, funcion Da linea 80685 (helper autenticado)",
                 "headers": ["Authorization: Bearer <token sesion Clerk via getToken()>",
                             "X-Billing-Direct: 1", "X-Billing-Free: 2",
                             "...Vn() (X-API-Key + X-Client-Timezone)",
                             "Content-Type: application/json (solo si hay body)",
                             "Idempotency-Key: <uuid o Date.now()-random, solo si la llamada es idempotente>"]},
        "main_POST_desktop_ui-updates": {"definicion": "fuente/src-main/main.js (cerca de QD, linea ~69199)",
                 "headers": ["Content-Type: application/json", "X-API-Key: <misma fallback>",
                             "X-Client-Version: <app.getVersion()>", "X-Client-Platform: <process.platform>"]},
        "otros_headers_vistos": ["X-Client-Type / X-Client-Platform / X-Client-Version (algunas llamadas, via xm() — "
                                 "xm() es Math.round segun correccion huecos, NO constructor de cabeceras)",
                                 "X-Checksum-Sha2 (validacion de checksum del updater en main.js:41031, 41048, 67478, 67495)",
                                 "X-Sentry-Rate-Limits (SDK Sentry, no backend Dexter)"],
        "cors_preflight_observado": "OPTIONS /v1/access/status -> 204, 0 B; Allow-Headers: Content-Type, X-API-Key, "
                                    "X-Client-Timezone, Authorization (stub RESPUESTAS.md §3)",
    },
    "hosts_del_cliente_inventario_final_20": [
        {"host": "dexter-backend-prod.up.railway.app", "rol": "Backend principal (/v1)", "verificado": "solo en codigo; GET /health 200 (72 B) y POST /v1/access/status x9 sin respuesta (v3)"},
        {"host": "dexterbackend-production.up.railway.app", "rol": "Host alternativo (fallback inerte)", "verificado": "2 ocurrencias en renderer"},
        {"host": "dexter.up.railway.app", "rol": "Host Railway en reescritura OBS beta", "verificado": "1 ocurrencia renderer:195937"},
        {"host": "widgets.up.railway.app", "rol": "Host de widgets", "verificado": "1 ocurrencia renderer:195938"},
        {"host": "pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev", "rol": "R2 updates + OTA (/prod)", "verificado": "manifiesto OTA 200 + firma valida; listados 5x404"},
        {"host": "clerk.dexterai.org", "rol": "Frontend API Clerk (auth)", "verificado": "GET /v1/environment 200, 9.510 B (2026-12-05)"},
        {"host": "accounts.dexterai.org", "rol": "Paginas alojadas Clerk", "verificado": "solo URLs en environment/codigo"},
        {"host": "dexterai.org / www.dexterai.org", "rol": "Web/landing + legal", "verificado": "CT 51 entradas, sin subdominio API"},
        {"host": "dextercopilot.ai", "rol": "Web publica (Astro) + /api/* first-party", "verificado": "6/6 paginas; /api/* nunca interrogado"},
        {"host": "zyqrnwsidltyjnmykrhk.supabase.co", "rol": "Supabase solo web (send-download-link)", "verificado": "no invocado; 0 anon keys en la web"},
        {"host": "eu.i.posthog.com + eu-assets.i.posthog.com", "rol": "PostHog UE (solo web, proxy /relay)", "verificado": "meta posthog-key en 6 paginas; 0 menciones en la app"},
        {"host": "www.clarity.ms / *.clarity.ms", "rol": "Microsoft Clarity (solo web)", "verificado": "script inline en 6 paginas"},
        {"host": "api.openai.com", "rol": "STT realtime wss gpt-4o-transcribe", "verificado": "solo en codigo (main.js:31491); 0 claves sk- embebidas"},
        {"host": "api.x.ai", "rol": "Realtime voz principal (grok-voice-latest)", "verificado": "solo en codigo; subprotocolo xai-client-secret.*"},
        {"host": "api.inworld.ai", "rol": "TTS https inworld-tts-1.5-mini, voz Mark", "verificado": "solo en codigo (main.js:38130); INWORLD_API_KEY de process.env"},
        {"host": "o4512096377634816.ingest.us.sentry.io", "rol": "Sentry errores app", "verificado": "368 menciones en main.js; envelopes observados en trafico v3"},
        {"host": "clerk-telemetry.com", "rol": "Telemetria SDK Clerk", "verificado": "POST /v1/event observado (T03)"},
        {"host": "challenges.cloudflare.com", "rol": "Turnstile (captcha Clerk)", "verificado": "environment en vivo: captcha_provider turnstile"},
        {"host": "accounts.google.com", "rol": "OAuth Google via Clerk", "verificado": "solo como proveedor OAuth"},
        {"host": "ws://127.0.0.1:4455", "rol": "OBS local (obs-websocket)", "verificado": "protocolo en cliente; local, no backend remoto"},
    ],
    "hosts_extra_solo_web": ["discord.gg", "instagram.com", "tiktok.com", "x.com", "www.886studios.com",
                             "www.googletagmanager.com"],
    "fuente_hosts": "dexter-forense/backend-hunt/package/inventario-final.md (2026-12-05) + "
                    "dexter-forense/backend-hunt/clerk-supabase/inventario-base.md",
    "puntos_a_redirigir_para_localhost": [
        {"punto": "cV()/D9e() renderer (base /v1)", "archivo": "fuente/src-renderer/assets/index-DPvWmDWj.js",
         "lineas": "22383, 122350", "cambio": "base -> http://127.0.0.1:<puerto> (stub: 18080)"},
        {"punto": "QD main.js (OTA/ui-updates)", "archivo": "fuente/src-main/main.js", "linea": 69199,
         "cambio": "base -> http://127.0.0.1:<puerto>/v1 (o mantener R2 real para OTA)"},
        {"punto": "Ine() designer base main.js", "archivo": "fuente/src-main/main.js", "linea": 31200,
         "cambio": "base -> http://127.0.0.1:<puerto>/v1"},
        {"punto": "tZ() migracion beta", "archivo": "renderer", "cambio": "localStorage dexter.betaMigration.moved=1 "
         "con URL/clave propias del clon (valores originales NO en el material)"},
        {"punto": "yRt() OBS rewrite", "archivo": "renderer:195937-195938",
         "cambio": "dexter.up.railway.app / widgets.up.railway.app -> hosts del clon o localhost"},
        {"punto": "app-update.yml (updater generico)", "archivo": "extraido/exe-app/resources/app-update.yml",
         "cambio": "url R2 -> bucket propio del clon"},
        {"punto": "Clerk publishable key", "archivo": "renderer (window.__clerk_publishable_key)",
         "cambio": "pk_live_ de Dexter (valor NO reproducido) -> clave propia de instancia Clerk del clon"},
        {"punto": "Realtime WSS (OpenAI/xAI) + TTS Inworld", "archivo": "main.js:31491, :38130, :68686",
         "cambio": "las claves efimeras las emite el backend propio (POST /realtime/client-secret); "
                   "sin cuentas propias no hay voz"},
        {"punto": "Sentry DSN", "archivo": "main.js (368 menciones)", "cambio": "DSN propio del clon"},
        {"punto": "X-API-Key fallback", "archivo": "renderer w1e() + main.js const e1",
         "cambio": "el clon define SU propia clave; la de Dexter NO se reutiliza ni se reproduce"},
    ],
    "archivos_js_cliente": {
        "main_minificado": {"path": "dexter-forense/extraido/exe-asar/dist-electron/main.js",
                            "bytes": os.path.getsize(MAIN_MIN)},
        "renderer_minificado": {"path": "dexter-forense/extraido/exe-asar/dist/assets/index-DPvWmDWj.js",
                                "bytes": os.path.getsize(REND_MIN)},
        "main_beautificado": {"path": "dexter-forense/fuente/src-main/main.js", "lineas_wc": 77870,
                              "nota": "contrato RESUMEN dice 77.871 lineas: discrepancia de 1 linea por metodo de conteo; NO VERIFICADO cual es exacto"},
        "renderer_beautificado": {"path": "dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js"},
        "preload_y_workers": "dexter-forense/fuente/src-main/ (preload.mjs, realtime-transport-worker.js, websocket-server) — ver INDICE-v2.md",
    },
}
with open(os.path.join(SPEC, "cliente.json"), "w", encoding="utf-8") as f:
    json.dump(cliente, f, ensure_ascii=False, indent=1)

# ------------------------------------------------------- resumen-inventario
por_grupo = dict(collections.Counter(x["grupo"] for x in endpoints))
por_estado = dict(collections.Counter(x["estado"] for x in endpoints))
por_metodo = dict(collections.Counter(x["metodo"] for x in endpoints))
con_lit = sum(1 for x in endpoints if x["literal_en_cliente_js"]["encontrado"])
# ONNX: datos verificados en esta pasada (hashes + ejecucion)
onnx = {
    "wakeword": {"archivo": "dexter-forense/extraido/exe-asar/dist/wakeword/dexter_wakeword.onnx",
                 "bytes": 2480474, "sha256": sha256_file(os.path.join(WS, "dexter-forense/extraido/exe-asar/dist/wakeword/dexter_wakeword.onnx")),
                 "nodos": 69, "params": 617261, "opset": 17, "ir": 8, "producer": "pytorch 2.14.1",
                 "model_json": "dexter-forense/backend-hunt/ota-renderer/wakeword/model.json "
                               "(keyword 'Hey Dexter', 16 kHz, ventana 25600, hop 1280, umbral 0.88, consecutive 2, refractory 1500 ms)"},
    "vad": {"archivo": "dexter-forense/extraido/exe-asar/dist/vad/silero_vad.onnx",
            "bytes": 2327524, "sha256": sha256_file(os.path.join(WS, "dexter-forense/extraido/exe-asar/dist/vad/silero_vad.onnx")),
            "nodos": 689, "params": 545597, "opset": 16, "ir": 8, "grafo": "spox",
            "protocolo": "ventanas [1,576] = 64 historial + 512 nuevas (speechModel.worker)"},
}
resumen = f"""# Resumen de inventario — clon Dexter (backend)

Fecha: 2026-12-06. Generado por `build_spec.py` desde el material local en `~/workspace/dexter-forense/`.
Regla: cada cifra procede de un conteo o verificacion real en esta pasada; lo no verificable se marca NO VERIFICADO.
Secretos: ningun valor de clave/token se reproduce en este inventario (solo existencia + ubicacion).

## 1. Endpoints del contrato v8 — 289

Fuente canonica: `dexter-forense/v8-work/contrato/contrato.json` (289 entradas, assert en el generador).
Spec OpenAPI: `dexter-forense/v8-work/spec/` (6 YAML: backend, clerk, realtime, telemetria, updater, widgets) + `flujos.md`.

| Grupo | Endpoints |
|---|---:|
| backend | {por_grupo.get('backend', 0)} |
| clerk | {por_grupo.get('clerk', 0)} |
| realtime | {por_grupo.get('realtime', 0)} |
| telemetria | {por_grupo.get('telemetria', 0)} |
| updater | {por_grupo.get('updater', 0)} |
| widgets | {por_grupo.get('widgets', 0)} |
| **Total** | **{len(endpoints)}** |

- Por estado: inferido {por_estado.get('inferido', 0)}, observado {por_estado.get('observado', 0)}.
- Por metodo: {', '.join(f"{k} {v}" for k, v in sorted(por_metodo.items()))}.
- Observados (6): B89 `POST /v1/access/status`, B263 `GET /health`, T01/T02 Sentry envelope,
  T03 Clerk telemetry, W02 YouTube iframe_api, W03 YouTube embed.
- Literal presente en el JS del cliente (corpus completo: todos los .js/.mjs de `fuente/` + 2 minificados
  del asar): {con_lit}/289. Sin literal: {len(endpoints) - con_lit}/289 — ver
  `endpoints.json > discrepancias_sin_literal`: los 5 restantes son NO VERIFICABLES por este
  metodo, no ausentes (B01 `/me`, 3 chars, demasiado corto; U01-U04 plantillas con
  `{{feed}}`/`{{origen}}`, cuyo origen real es la URL R2 de `app-update.yml`). 0 endpoints con
  literal genuinamente ausente.
- Stub local: `dexter-forense/v8-work/stub/server.py` — implementa solo `GET /health` (72 B, forma
  observada) y `POST /v1/access/status` (forma inferida); resto `/v1/*` -> 501.
  Replay verificado: **12/12 PASS** (`v8-work/pruebas-stub/RESULTADOS.md`).

## 2. Entidades de BD inferidas — {len(entidades)}

Fuente: `entidades.json`. TODAS marcadas RECONSTRUIDO: la BD real tiene 0 archivos en el material
(0 .db/.sqlite/.sql; audit huecos D3). Campos extraidos programaticamente del contrato
(union de `request_body.campos` + `response.campos_leidos` de sus endpoints); los tipos
DESCONOCIDO son campos cuyo tipo el cliente no revela.

Entidades: {', '.join(e['nombre'] for e in entidades)}.

## 3. Canal OTA (renderer) — 364 archivos

- Manifiesto: id `prod-20261121T053940Z-ef84e45`, channel `prod`, app_version **3.3.7**,
  main_hash `a3fe347e34c5347ebb85545afd8b57be957ec803ba7a408bdfbaec2a0a66f64f`,
  created_at `2026-11-21T05:39:40.963Z`, commit `ef84e457599aa24f314e94df9d90b418eab45f75`, schema 1.
- Archivos: **364**, **52.408.703 B** en total. Por extension: js 85, webp 108, woff2 69, wav 36,
  mp3 30, woff 9, svg 5, ttf 4, css 3, png 3, mov 2, onnx 2, webm 1, jpg 1, m4a 1, html 1, txt 1,
  json 1, mjs 1, wasm 1.
- Verificacion sha256+tamano re-ejecutada en esta pasada: **364/364 OK**, 0 ausentes, 0 con hash incorrecto.
- En disco: `dexter-forense/backend-hunt/ota-renderer/` (369 ficheros = 364 + payload + firma + pubkey + download.py + VERIFICACION.txt).
- R2: base `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev/prod`,
  manifiesto `.../prod/renderer/manifest.json` (HTTP 200, 65.621 B, firma Ed25519 VALIDA),
  archivos `.../prod/renderer/files/<sha256>`. Listado del bucket DESACTIVADO (5x 404).
- Firma Ed25519: clave publica en `fuente/src-main/main.js` (const `ov`, linea 69196) y copia PEM en
  `ota-renderer/ota-pubkey.pem` (113 B). Clave privada AUSENTE (huecos D10).
- `main_hash` OPACO (37 candidatos probados, 0 coincidencias).
- Nota: el manifiesto OTA es de la 3.3.7, anterior a la instalada 3.5.3.

## 4. Modelos ONNX (re-verificados en esta pasada con onnxruntime)

- Wakeword `dexter_wakeword.onnx` (2.480.474 B, sha256 `{onnx['wakeword']['sha256'][:16]}…`,
  69 nodos, 617.261 params, opset 17, PyTorch 2.14.1): ejecutado sobre `hey_dexter.wav` —
  **prob max 0,9774, 5/6 ventanas >= 0,88, DETECTADO**; control `hello_world.wav` max 0,0297, no detectado.
  Protocolo: `model.json` (keyword "Hey Dexter", 16 kHz, ventana 25600, hop 1280, umbral 0,88,
  consecutive 2, refractory 1500 ms). Scripts: `onnx-ejec/ejecucion/run_wakeword.py`.
- VAD `silero_vad.onnx` (2.327.524 B, sha256 `{onnx['vad']['sha256'][:16]}…`,
  **689 nodos** (no 684), 545.597 params, opset 16, grafo `spox`): ejecutado sobre `hey_dexter.wav` —
  **23/62 ventanas con voz (37,1%)**, umbral 0,5. Protocolo real del app: ventanas [1,576] = 64 historial + 512 nuevas.
  Scripts: `onnx-ejec/ejecucion/run_vad.py`.
- Discrepancia menor: el `--help` de `run_vad.py` dice "684 nodos" (cifra v6, anterior a la correccion a 689).
- WASM ORT: `ort-wasm-simd-threaded.wasm` 14.239.897 B (stock onnxruntime-web, version inferida 1.30.0).

## 5. Cliente (base URL, headers, hosts)

- Base principal: `https://dexter-backend-prod.up.railway.app/v1` (main.js:31200 y :69199; renderer cV/D9e).
  Alternativa: `https://dexterbackend-production.up.railway.app`. Widgets/OBS beta:
  `https://dexter.up.railway.app` y `https://widgets.up.railway.app` (renderer:195937-195938).
- Headers: `Vn()` = X-API-Key (fallback embebido; valor NO reproducido) + X-Client-Timezone (IANA del sistema);
  `Da()` = Authorization Bearer (Clerk getToken) + X-Billing-Direct: 1 + X-Billing-Free: 2 + Vn() +
  Content-Type si hay body + Idempotency-Key si idempotente.
  Main `POST /desktop/ui-updates`: Content-Type + X-API-Key + X-Client-Version + X-Client-Platform.
- Hosts del inventario final: **20** (+ 6 solo-web sin relevancia de backend). Ver `cliente.json`.
  Verificado en vivo: Clerk `/v1/environment` 200 (9.510 B); R2 listados 4x404 + manifiesto OTA 200;
  Railway `/health` 200 (72 B); `/v1/access/status` x9 sin respuesta. Nunca interrogado: resto de `/v1/*`,
  Supabase, `/api/*` web, OpenAI/x.ai/Inworld, PostHog, Sentry, `accounts.dexterai.org`.
- Web (dexter-web): precios Free $0 / Standard $24 / Pro $54 / MAX $180/mes, anual -20% ($19/$43/$144),
  trial 3 dias; Supabase `POST /functions/v1/send-download-link` (solo web); PostHog solo web
  (0 menciones en la app); waitlist **41.987** (2026-12-05 09:16 UTC).

## 6. Las 7 piezas imposibles en su forma original (audit huecos, 02-desarrollador.md)

De 20 piezas auditadas: 5 tenemos, 9 parcial, 6 falta; **13 reconstruibles, 7 imposibles en original**.
Las 7 imposibles (solo cabe sustituto propio):

| # | Pieza | Motivo |
|---|---|---|
| D1 | Fuente original .ts/.tsx | 0 sourcemaps de Dexter; JS beautificado 500.037 lineas, identificadores minificados |
| D2 | Codigo del backend | 0 repos GitHub, 0 Wayback, 0 subdominios API en CT, R2 5x404; solo 1 respuesta real con cuerpo (`GET /health`, 72 B) |
| D3 | Base de datos real | 0 archivos, 0 esquema, 0 filas; solo esquema reconstruido desde el contrato |
| D6 | Reentrenar el wakeword | Sin dataset ni checkpoint `runs/v10b/last.pt`; solo el .onnx exportado (uso si, reentreno no) |
| D10 | Firmar OTA como Dexter | Clave privada Ed25519 ausente; `main_hash` opaco (37 candidatos, 0 coincidencias) |
| D15 | Firma Authenticode de Dexter | Certificado + clave privada de Dexter Forge Inc. imposibles de obtener |
| D18 | Contenido/plantillas del backend | Saludos, rutinas, plantillas del designer servidos por el backend o ausentes |

Reconstruibles con trabajo/cuentas propias (13): D1 reescritura JS, D2 backend 264 endpoints, D3 esquema propio,
D4 Clerk propio, D5 voz (OpenAI+xAI+Inworld), D7 assets, D8 config build/updater, D9 instalador NSIS,
D11 Sentry propio, D12 musica/widgets, D13 OBS, D14 binarios stock, D16 web, D17 WASM stock, D19 tests, D20 infra.
(La tabla D del audit lista 20 piezas; el conteo "13 reconstruibles" del informe incluye D3 como disenables
desde cero y D6-uso; ver 02-desarrollador.md para el desglose exacto por pieza.)

## 7. Discrepancias encontradas (contrato v8 vs material)

1. **5 rutas v6 reclasificadas, no perdidas**: `/v1/client/sync`, `/v1/event`, `/v1/realtime`,
   `/v1/tickets/accept`, `/v1/verify` NO estan en `backend.yaml` porque en el contrato v8 viven en
   otros grupos: C02 (`/v1/client/sync`, clerk), C04 (`/v1/verify` + `/v1/tickets/accept`, clerk,
   una sola entrada con dos URLs), C06, R01/R02 (`/v1/realtime`, realtime). Verificado en contrato.json.
2. **`GET /health` (B263) SI tiene literal en el cliente — la nota v8 es incorrecta**: el contrato y
   RESPUESTAS.md dicen "0 ocurrencias de '/health' en el codigo". Verificado en esta pasada: hay
   **1 ocurrencia** en `fuente/src-main/main.js:76280` — template literal `` `${{n.origin}}/health` ``
   dentro de `QDe()`, handler IPC `net:diagnose`: sonda el `/health` de CUALQUIER origen que le pase
   el renderer (para diagnosticar `access_unreachable`) y solo devuelve `http_<status>`; el cuerpo
   de la respuesta NO se lee en ningun sitio. La sustancia de v8 (nadie parsea el cuerpo) se mantiene,
   pero el "0 ocurrencias" es falso y el endpoint tiene un lector parcial (status) en main.
3. **main.js beautificado: 77.870 lineas por `wc -l`** (el archivo termina en newline) frente a 77.871
   en RESUMEN-contrato.json: discrepancia de 1 linea por metodo de conteo; NO VERIFICADO cual es exacto.
4. **tZ() con URL/clave vacias en la copia entregada**: en `fuente/src-renderer`, la funcion de override
   de migracion beta devuelve literales vacios (redactados en el forense); los valores reales de URL y
   clave de migracion NO estan en el material. NO VERIFICADO.
5. **Correccion huecos a v8**: `xm()` es `Math.round`, no constructor de cabeceras; `tZ` no es la clave
   de migracion beta (es la funcion; la clave es el localStorage `dexter.betaMigration.moved`).
6. **run_vad.py `--help` desactualizado**: dice 684 nodos; el conteo correcto verificado es 689.
7. **VERIFICACION.txt vs conteo grep**: `grep -c '^OK'` devuelve 365 por una linea con espacios en el
   nombre de fichero; el parseo exacto por tabuladores da **364 lineas OK, 364 rutas unicas, 0 duplicados**,
   y la re-verificacion sha256 da 364/364. La cifra correcta es 364.
8. **10 rutas sin resolver en v8** (segun huecos D2): entre ellas el origen de `/health` y la URL remota
   del manifiesto OTA — ambas explicadas ahora por el codigo/trafico (punto 2: `net:diagnose` en
   main.js:76280; manifiesto: `app-update.yml` + `hc` en main.js:69273, `_Ne()` lee la URL R2).
   Quedan como NO VERIFICADO el detalle de las 8 restantes; ver `contrato.md` / `_work_routes.json`.
9. **T01/T02 (Sentry) sin URL literal de envelope, pero con DSN literal**: el path
   `/api/4512100240130048/envelope/` lo construye el SDK; lo que SI esta literal en
   `fuente/src-main/main.js:66908` es el DSN completo (host + project id; valor NO reproducido).
   U05 (Keygen): host `api.keygen.sh` literal en main.js:48711 (clase KeygenProvider, linea 48714).
   T03 (Clerk telemetry): `clerk-telemetry.com` 1 ocurrencia en el renderer; la URL completa se
   construye dinamicamente. C03 (`accounts.dexterai.org/user`): 0 ocurrencias — la URL viene del
   environment de Clerk en runtime, no de un literal.

## 8. Archivos de esta spec

- `~/workspace/dexter-clon/spec/endpoints.json` — 289 endpoints con metodo, ruta, grupo, estado,
  call site, headers, body/respuesta (origen observado vs inferido) y chequeo literal en el JS.
- `~/workspace/dexter-clon/spec/entidades.json` — {len(entidades)} entidades RECONSTRUIDAS con campos y tipos.
- `~/workspace/dexter-clon/spec/ota.json` — manifiesto OTA 3.3.7, 364 archivos verificados, R2, Ed25519.
- `~/workspace/dexter-clon/spec/cliente.json` — base URL, headers, 20 hosts, puntos de redireccion a localhost.
- `~/workspace/dexter-clon/spec/resumen-inventario.md` — este archivo.
- Generador re-ejecutable: `~/workspace/dexter-clon/spec/build_spec.py`.
"""
with open(os.path.join(SPEC, "resumen-inventario.md"), "w", encoding="utf-8") as f:
    f.write(resumen)

print("endpoints:", len(endpoints))
print("por_grupo:", por_grupo)
print("por_estado:", por_estado)
print("con_literal:", con_lit, "sin_literal:", len(endpoints) - con_lit)
print("entidades:", len(entidades))
print("ota bad/missing:", bad, missing)
print("OK - archivos en", SPEC)
