#!/usr/bin/env python3
"""Aplica el parche v88 al clon Dexter (v87 -> v88).

Cambios:
  P1 server.py VERSION v87->v88 + entrada v88 en el historial.
     B86/B78 implementados (ver P2): authorize URL real de
     Discord/Twitch con state guardado y validado en el callback
     (G-08/G-09 quedan pendientes de la autorizacion de javier
     para el canje real; sin su autorizacion no se cierran).
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los
     endpoints de pago en v88 — el 429 fue de facturacion, no de
     rate-limit); B97/B109 siguen solo-proveedor y el realtime
     por Puter sigue NO APTO por plan de pago (medido en v66).
     G-06/G-07 siguen cerrados por el puente Puter.
     Novedad v88: gaps (a) 18,788 s y (b) 18,378 s — AMBOS POR
     ENCIMA de 17,5 s, la clasificacion v19 NO se reabre en v88
     (no se re-examina en §3.3); 2a absoluta (a) +27,158 s EN
     BANDA (a 1,818 s del borde inferior); (b) +26,637 s EN BANDA
     (a 1,297 s) — VUELVE A LA BANDA tras caer por debajo por
     0,110 s en v87b (6a vez en la serie); 1a consulta (a)
     +8,370 s y (b) +8,259 s en rango (minimo de 1a consulta
     sigue +6,203 s, v87b); device_id SE MANTIENE en v88
     (ceb68954 4a/5a pasada; sin reinicio nuevo de la VM,
     machine-id 5082a588 mtime 18:17:28); silencio 64a vez
     consecutiva; sondas (b) una sola ejecucion (leccion v66
     aplicada). Feed 72a ventana: X-Clerk-Cell AUSENTE en 6/6
     (4a ventana consecutiva tras el parpadeo de v84); K01 nueva
     generacion 16:25:11 GMT Dec 6 DEN HIT con Age 107882
     (34 lineas), K02 nueva generacion 19:45:11 GMT LAX EXPIRED
     sin Age (34 lineas), K03 23 lineas SIN Expires (forma
     oscilante). Tests nuevos test_80/test_81 (OAuth B86/B78).
  P2 server.py B86/B78: ESPECIAL += B78/B86; constantes
     TWITCH_SCOPES_DEXTER (32 exactos de Dexter) y DISCORD_SCOPES
     (identify+guilds+bot); redirect URIs por defecto (las
     registradas por javier en los portales, host Railway del
     clon); tabla oauth_state + helpers _oauth_state_guardar/
     _oauth_state_consumir (state aleatorio, 600 s, un solo uso);
     _oauth_start construye la authorize URL real (200
     {"ok":true,"url"}; sin CLIENT_ID -> 501
     sin_clave_configurada); _oauth_callback valida el state
     DESPUES del 501 (sin state o desconocido/caducado -> 400
     bad_state); /__clon/info expone twitch_scopes_dexter y
     discord_scopes. El cliente real lee `s.url` (STe/yTe).
  P3 schema.sql: tabla oauth_state (7 tablas del clon).
  P4 endpoints-estado.json: B78/B86 persistido -> 501_sin_clave;
     resumen persistido 160->158, 501_sin_clave 4->6.
  P5 tests/test_server.py: test_71 VERSION v88; 18 literales de
     cabecera v87->v88 + 18 comentarios "ya dice v87."->v88;
     test_13 y test_69 con los nuevos conteos; test_80 (B86
     Discord) y test_81 (B78 Twitch) nuevos.
  P6 tests/run_tests.py prosa v87->v88.
  P7 README.md titulo v88 + seccion v88 + 7 tablas del clon.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v87
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v87 termina en "...sin cambio):"). Reps de un solo paso
v87->v88 (leccion v86: el intercambio en dos pasos colisiona en
VERSION).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v87")
    shutil.copy2(p, b)
    assert md5(b) == md5(p), f"backup md5 distinto: {p}"


def rep(txt: str, old: str, new: str, count: int = 1) -> str:
    n = txt.count(old)
    assert n == count, f"ancla count={n} esperado {count}: {old[:90]!r}"
    return txt.replace(old, new, 1)


# ---------------------------------------------------------------- server.py
srv = ROOT / "server.py"
backup(srv)
s = srv.read_text(encoding="utf-8")

# P1a VERSION
s = rep(s, 'VERSION = "dexter-clon-backend-v87"',
        'VERSION = "dexter-clon-backend-v88"')

# P1b historial: anadir la entrada v88 al final de la linea del historial v87 (ancla unica v87)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 63a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v87: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v88_hist = (" + v88 (B86/B78 implementados: authorize URL real de "
            "Discord/Twitch con state guardado y validado en el "
            "callback — G-08/G-09 pendientes de la autorizacion de "
            "javier para el canje real; sin creditos nuevos de "
            "OpenAI/xAI — no se re-miden los endpoints de pago en "
            "v88 (el 429 fue de facturacion, no de rate-limit); "
            "B97/B109 siguen solo-proveedor y el realtime por Puter "
            "sigue NO APTO por plan de pago (medido en v66); "
            "G-06/G-07 siguen cerrados por el puente Puter; "
            "sesion 3.5.4 vs v87, DUR=195: gap (a) 18,788 s y "
            "(b) 18,378 s — AMBOS POR ENCIMA de 17,5 s (la "
            "clasificacion v19 NO se reabre en v88, no se re-examina "
            "en §3.3), "
            "silencio ≥189 s 64a vez consecutiva, "
            "device_id SE MANTIENE "
            "en v88 (ceb68954 4a/5a pasada; sin reinicio nuevo de la "
            "VM, machine-id 5082a588 con mtime 18:17:28), 2a absoluta "
            "(a) +27,158 s EN BANDA (a 1,818 s del borde inferior); "
            "(b) +26,637 s EN BANDA (a 1,297 s) — VUELVE A LA BANDA "
            "tras caer por debajo por 0,110 s en v87b; "
            "1a consulta (a) +8,370 s y (b) +8,259 s en rango "
            "(minimo de 1a consulta sigue +6,203 s, v87b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 72a ventana: 3.5.4, JWKS 73a ventana sin "
            "rotacion, X-Clerk-Cell AUSENTE en 6/6 (4a ventana "
            "consecutiva tras el parpadeo de v84), K07 normalizado "
            "byte-identico, K01 nueva generacion 16:25:11 GMT Dec 6 "
            "DEN HIT con Age 107882 (34 lineas), K02 nueva generacion "
            "19:45:11 GMT LAX EXPIRED sin Age (34 lineas), K03 23 "
            "lineas SIN Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 133/133, router 308/308, "
            "con cambio)")
lines[i] = lines[i].rstrip()[:-1] + v88_hist + ":"
s = "\n".join(lines)

# P2a ESPECIAL += B78/B86
s = rep(s, '"B73", "N05", "B270", "B271", "B272",  # v41 (callbacks OAuth)',
        '"B73", "N05", "B270", "B271", "B272",  # v41 (callbacks OAuth)\n    "B78", "B86",  # v88 (inicio OAuth: authorize URL real)')

# P2b constantes OAuth (tras TWITCH_SCOPES_POLLS)
s = rep(s, 'TWITCH_SCOPES_POLLS = ("channel:manage:polls", "channel:read:polls")',
        '''TWITCH_SCOPES_POLLS = ("channel:manage:polls", "channel:read:polls")
# v88 (B86/B78, authorize URL real): los 32 scopes exactos que Dexter
# pide a Twitch (ENTRADA-v26-captura.md §5 / B272; lista literal en
# callbacks-oauth-v39.md §2). Es TWITCH_SCOPES_UNION (35) menos los
# 3 solo-Kortex (user:write:chat, user:bot, channel:read:moderators);
# la union de 35 es la recomendada para la app Kortex, NO la de Dexter.
TWITCH_SCOPES_DEXTER = (
    "user:read:email",
    "moderation:read",
    "moderator:read:chatters",
    "chat:read",
    "chat:edit",
    "channel:read:subscriptions",
    "channel:manage:broadcast",
    "channel:read:editors",
    "moderator:manage:banned_users",
    "moderator:manage:chat_messages",
    "moderator:manage:chat_settings",
    "channel:manage:vips",
    "channel:read:vips",
    "clips:edit",
    "channel:edit:commercial",
    "moderator:read:moderators",
    "channel:manage:raids",
    "moderator:manage:announcements",
    "channel:bot",
    "bits:read",
    "moderator:read:followers",
    "channel:moderate",
    "moderator:read:blocked_terms",
    "moderator:read:unban_requests",
    "moderator:read:warnings",
    "moderator:read:vips",
    "channel:manage:moderators",
    "channel:manage:predictions",
    "channel:read:predictions",
    "channel:manage:schedule",
    "channel:read:goals",
    "channel:read:hype_train",
)
# v88: scopes Discord. identify + guilds: INFORME-servicios.md §4.2
# ("Dexter usa al menos identify + guilds"); bot: el callback
# observado (B271) trae guild_id + permissions, es decir, la URL de
# autorizacion invitaba al bot al servidor. El bitfield de
# permissions NO esta en el material y no se inventa: Discord lo
# resuelve en la pagina de autorizacion.
DISCORD_SCOPES = ("identify", "guilds", "bot")
# v88: redirect URIs registradas por javier en los portales (2026-12-07):
# Discord -> .../discord/oauth/callback, Twitch ->
# .../auth/twitch/callback. Por defecto, el host publico del clon
# (Railway); env DISCORD_REDIRECT_URI / TWITCH_REDIRECT_URI las
# sustituye (mismo convenio que _oauth_callback).
OAUTH_PUBLIC_BASE = "https://kortex-backend-production-28fa32fb.up.railway.app"
DISCORD_REDIRECT_URI_DEFAULT = OAUTH_PUBLIC_BASE + "/discord/oauth/callback"
TWITCH_REDIRECT_URI_DEFAULT = OAUTH_PUBLIC_BASE + "/auth/twitch/callback"
# v88: el code OAuth caduca en ~10 min (callbacks-oauth-v39.md §1);
# el state vive lo mismo.
OAUTH_STATE_TTL_S = 600''')

# P2c helpers de state OAuth (tras db_insert)
s = rep(s, '''def recurso_kind(path: str) -> str:''',
        '''def _oauth_state_guardar(provider: str) -> str:
    # v88 (B86/B78): state OAuth aleatorio, un solo uso, 600 s.
    # Se guarda en la tabla oauth_state (sobrevive a reinicios del
    # proceso dentro del mismo despliegue); _oauth_callback lo
    # consume al validar. El valor NUNCA se devuelve salvo dentro
    # de la propia authorize URL (flujo OAuth estandar).
    state = secrets.token_hex(24)
    with DB_LOCK:
        DB.execute("INSERT INTO oauth_state(state, provider, creado_at) VALUES(?, ?, ?)",
                   (state, provider, time.time()))
        DB.commit()
    return state


def _oauth_state_consumir(provider: str, state: str) -> bool:
    # v88: consume el state (un solo uso); False si no existe, es
    # de otro proveedor o caduco (> OAUTH_STATE_TTL_S). Limpia
    # estados caducados del mismo proveedor de paso.
    ahora = time.time()
    with DB_LOCK:
        DB.execute("DELETE FROM oauth_state WHERE provider=? AND creado_at<?",
                   (provider, ahora - OAUTH_STATE_TTL_S))
        row = DB.execute("SELECT state FROM oauth_state WHERE state=? AND provider=?",
                         (state, provider)).fetchone()
        if row is None:
            DB.commit()
            return False
        DB.execute("DELETE FROM oauth_state WHERE state=?", (state,))
        DB.commit()
    return True


def recurso_kind(path: str) -> str:''')

# P2d /__clon/info expone los scopes OAuth de v88
s = rep(s, '''                "twitch_scopes_union": list(TWITCH_SCOPES_UNION),
                "twitch_scopes_polls": list(TWITCH_SCOPES_POLLS),''',
        '''                "twitch_scopes_union": list(TWITCH_SCOPES_UNION),
                "twitch_scopes_polls": list(TWITCH_SCOPES_POLLS),
                "twitch_scopes_dexter": list(TWITCH_SCOPES_DEXTER),
                "discord_scopes": list(DISCORD_SCOPES),''')

# P2e _oauth_start + validacion de state en _oauth_callback
s = rep(s, '''    # -- handlers especiales --------------------------------------------
    def _oauth_callback(self, eid: str, query: dict):''',
        '''    # -- handlers especiales --------------------------------------------
    def _oauth_start(self, eid: str):
        # v88 (B86/B78): authorize URL real de Discord/Twitch.
        # El cliente real (index-DPvWmDWj.js) lee `s.url` y exige
        # que exista ("Backend did not return a Discord/Twitch login
        # URL."). Sin CLIENT_ID configurado -> 501
        # sin_clave_configurada (mismo patron que B271/B272).
        # El `state` aleatorio se guarda (tabla oauth_state, 600 s,
        # un solo uso) y se valida en _oauth_callback.
        # Redirect URI: env DISCORD_REDIRECT_URI /
        # TWITCH_REDIRECT_URI si existe; si no, la URI registrada
        # en los portales (host publico del clon en Railway).
        # Twitch: los 32 scopes exactos de Dexter (ENTRADA-v26-
        # captura.md §5 / B272; NO la union de 35 de Kortex).
        # Discord: identify + guilds (INFORME-servicios.md §4.2:
        # "al menos identify + guilds") + bot (el callback
        # observado trae guild_id + permissions: invitacion del
        # bot). El bitfield de permissions NO esta en el material:
        # no se inventa; Discord lo resuelve en la pagina de
        # autorizacion.
        if eid == "B86":
            provider = "discord"
            id_name, redir_name = "DISCORD_CLIENT_ID", "DISCORD_REDIRECT_URI"
            authorize_url = "https://discord.com/oauth2/authorize"
            scopes = DISCORD_SCOPES
            redir_default = DISCORD_REDIRECT_URI_DEFAULT
        else:  # B78
            provider = "twitch"
            id_name, redir_name = "TWITCH_CLIENT_ID", "TWITCH_REDIRECT_URI"
            authorize_url = "https://id.twitch.tv/oauth2/authorize"
            scopes = TWITCH_SCOPES_DEXTER
            redir_default = TWITCH_REDIRECT_URI_DEFAULT
        if not _key_present(id_name):
            self._send_json(501, {"ok": False, "error": "sin_clave_configurada",
                                  "detalle": f"Falta {id_name}. La authorize URL OAuth no se puede construir sin ella."})
            return
        redir = os.environ.get(redir_name) or redir_default
        state = _oauth_state_guardar(provider)
        params = {"client_id": os.environ[id_name],
                  "redirect_uri": redir,
                  "response_type": "code",
                  "scope": " ".join(scopes),
                  "state": state}
        url = authorize_url + "?" + urllib.parse.urlencode(params)
        self._send_json(200, {"ok": True, "url": url})

    def _oauth_callback(self, eid: str, query: dict):''')

s = rep(s, '''        form = {"grant_type": "authorization_code", "code": code,
                "client_id": os.environ[id_name],
                "client_secret": os.environ[secret_name]}''',
        '''        # v88 (B86/B78): el `state` que el inicio guardo al generar la
        # authorize URL se valida aqui (un solo uso, 600 s). Sin state
        # o con state desconocido/caducado -> 400 bad_state (no se
        # llega al canje). La validacion va DESPUES del 501: sin
        # claves el callback sigue en 501 (test_69 pinna ese orden).
        state = query.get("state")
        if not isinstance(state, str) or not state:
            self._send_json(400, {"ok": False, "error": "bad_state",
                                  "detalle": "Falta state en el callback."})
            return
        if not _oauth_state_consumir(provider, state):
            self._send_json(400, {"ok": False, "error": "bad_state",
                                  "detalle": "state desconocido o caducado."})
            return
        form = {"grant_type": "authorization_code", "code": code,
                "client_id": os.environ[id_name],
                "client_secret": os.environ[secret_name]}''')

# P2f dispatch en _especial (tras B271/B272)
s = rep(s, '''        if eid in ("B271", "B272"):  # v41 (callbacks OAuth: canje del code)
            self._oauth_callback(eid, query)
            return''',
        '''        if eid in ("B271", "B272"):  # v41 (callbacks OAuth: canje del code)
            self._oauth_callback(eid, query)
            return
        if eid in ("B78", "B86"):  # v88 (inicio OAuth: authorize URL real)
            self._oauth_start(eid)
            return''')

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- schema.sql
sch = ROOT / "schema.sql"
backup(sch)
c = sch.read_text(encoding="utf-8")
c = rep(c, '''CREATE TABLE IF NOT EXISTS dev_tokens (
    token_sha256 TEXT PRIMARY KEY,
    creado_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);''',
        '''CREATE TABLE IF NOT EXISTS dev_tokens (
    token_sha256 TEXT PRIMARY KEY,
    creado_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
CREATE TABLE IF NOT EXISTS oauth_state (
    state TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    creado_at REAL NOT NULL
);''')
c = rep(c, "-- TOTAL: 39 tablas de entidades + 6 tablas del clon; 308 columnas tipadas.",
        "-- TOTAL: 39 tablas de entidades + 7 tablas del clon; 308 columnas tipadas.")
sch.write_text(c, encoding="utf-8")
print(f"schema.sql parcheado, md5 {md5(sch)}")

# ---------------------------------------------------------------- endpoints-estado.json
est = ROOT / "endpoints-estado.json"
backup(est)
e = est.read_text(encoding="utf-8")
e = rep(e, '''   "501_sin_clave": 4,''', '''   "501_sin_clave": 6,''')
e = rep(e, '''   "persistido": 160,''', '''   "persistido": 158,''')
e = rep(e, '''   "id": "B78",
   "grupo": "backend",
   "metodo": "POST",
   "ruta": "/auth/twitch/login-url",
   "estado": "inferido",
   "implementacion": "persistido",''',
        '''   "id": "B78",
   "grupo": "backend",
   "metodo": "POST",
   "ruta": "/auth/twitch/login-url",
   "estado": "inferido",
   "implementacion": "501_sin_clave",''')
e = rep(e, '''   "id": "B86",
   "grupo": "backend",
   "metodo": "GET",
   "ruta": "/discord/oauth/start",
   "estado": "inferido",
   "implementacion": "persistido",''',
        '''   "id": "B86",
   "grupo": "backend",
   "metodo": "GET",
   "ruta": "/discord/oauth/start",
   "estado": "inferido",
   "implementacion": "501_sin_clave",''')
est.write_text(e, encoding="utf-8")
print(f"endpoints-estado.json parcheado, md5 {md5(est)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P5a test_71 VERSION v88 (primero: es 1 de los 19 literales v87)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v87")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v88")')

# P5b 18 literales de cabecera v87->v88 + 18 comentarios "ya dice v87."->v88
_n87 = t.count('"dexter-clon-backend-v87"')
assert _n87 == 18, f"literales cabecera v87: {_n87}"
t = t.replace('"dexter-clon-backend-v87"', '"dexter-clon-backend-v88"')
_ncom = t.count('ya dice v87.')
assert _ncom == 18, f"comentarios ya dice v87: {_ncom}"
t = t.replace('ya dice v87.', 'ya dice v88.')

# P5c test_13: nuevos conteos por implementacion
t = rep(t, '''        self.assertEqual(impl, {"persistido": 160, "real_local": 121,
                                "501_sin_clave": 4, "no_http": 4, "externo_501": 14,
                                "sin_implementar": 5})''',
        '''        self.assertEqual(impl, {"persistido": 158, "real_local": 121,
                                "501_sin_clave": 6, "no_http": 4, "externo_501": 14,
                                "sin_implementar": 5})''')

# P5d test_69: nuevos conteos por implementacion
t = rep(t, '''        self.assertEqual(impl["501_sin_clave"], 4)
        self.assertEqual(impl["persistido"], 160)''',
        '''        self.assertEqual(impl["501_sin_clave"], 6)
        self.assertEqual(impl["persistido"], 158)''')

# P5e test_80/test_81 nuevos (antes del bloque __main__)
_nuevos = '''
    def test_80_oauth_discord_start_url_real_y_state(self):
        # v88 (B86, G-08): GET /v1/discord/oauth/start construye la
        # authorize URL real de Discord con state guardado (tabla
        # oauth_state, 600 s, un solo uso) y validado en el callback
        # B271. Sin CLIENT_ID -> 501; con el -> 200 {"ok":true,"url"}.
        # Scopes: identify + guilds + bot (INFORME-servicios.md §4.2
        # + callback B271 con guild_id/permissions); el bitfield de
        # permissions NO esta en el material y no se inventa.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        by_id = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(by_id["B86"]["implementacion"], "501_sin_clave")
        self.assertEqual(by_id["B78"]["implementacion"], "501_sin_clave")
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl["501_sin_clave"], 6)
        self.assertEqual(impl["persistido"], 158)
        # Sin CLIENT_ID -> 501 (servidor principal, sin claves).
        status, _, obj, _ = self.jreq("GET", "/v1/discord/oauth/start")
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        status, _, obj, _ = self.jreq("POST", "/v1/auth/twitch/login-url", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        # Servidor aparte con CLIENT_ID/SECRET falsos (nunca reales).
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(prefix="dexter-clon-oauth-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "oauth.db"
            port = free_port()
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
                                "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
                                "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
                                "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET",
                                "PUTER_AUTH_TOKEN", "DEXTER_CLON_PUTER_API_ORIGIN")}
            env["DEXTER_CLON_DB"] = str(db)
            env["DISCORD_CLIENT_ID"] = "test-discord-client-id"
            env["DISCORD_CLIENT_SECRET"] = "test-discord-client-secret"
            proc = subprocess.Popen(
                [sys.executable, str(SERVER), "--port", str(port),
                 "--db", str(db), "--ota-dir", str(OTA_DIR)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                env=env, text=True)
            try:
                base = f"http://127.0.0.1:{port}"
                deadline = time.time() + 20
                while time.time() < deadline:
                    try:
                        with urllib.request.urlopen(base + "/health", timeout=2) as r:
                            if r.status == 200:
                                break
                    except Exception:
                        if proc.poll() is not None:
                            raise RuntimeError("servidor oauth murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor oauth no respondio a /health")

                def q(method, path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, json.loads(resp.read().decode())
                    except urllib.error.HTTPError as e:
                        return e.code, json.loads(e.read().decode())

                # 1. Start -> 200 con url real de Discord.
                status, obj = q("GET", "/v1/discord/oauth/start")
                self.assertEqual(status, 200, obj)
                self.assertTrue(obj["ok"])
                url = obj["url"]
                parts = urllib.parse.urlsplit(url)
                self.assertEqual(parts.scheme, "https")
                self.assertEqual(parts.netloc, "discord.com")
                self.assertEqual(parts.path, "/oauth2/authorize")
                qs = urllib.parse.parse_qs(parts.query)
                self.assertEqual(qs["client_id"], ["test-discord-client-id"])
                self.assertEqual(qs["redirect_uri"],
                                 ["https://kortex-backend-production-28fa32fb.up.railway.app/discord/oauth/callback"])
                self.assertEqual(qs["response_type"], ["code"])
                self.assertEqual(qs["scope"], ["identify guilds bot"])
                state1 = qs["state"][0]
                self.assertEqual(len(state1), 48)
                self.assertRegex(state1, r"^[0-9a-f]{48}$")
                self.assertNotIn("test-discord-client-secret", url)
                # 2. Segundo start -> state distinto (aleatorio por llamada).
                status, obj2 = q("GET", "/v1/discord/oauth/start")
                state2 = urllib.parse.parse_qs(
                    urllib.parse.urlsplit(obj2["url"]).query)["state"][0]
                self.assertNotEqual(state1, state2)
                # 3. Callback sin state -> 400 bad_state (antes del canje).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code")
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 4. Callback con state desconocido -> 400 bad_state.
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + "0" * 48)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 5. Callback con el state bueno -> pasa la validacion y
                # llega al canje: code falso -> el proveedor rechaza ->
                # 502 upstream_error (sin exponer el secret).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 502, obj)
                self.assertEqual(obj["error"], "upstream_error")
                self.assertNotIn("test-discord-client-secret", json.dumps(obj))
                # 6. El mismo state ya no vale (un solo uso).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

    def test_81_oauth_twitch_login_url_real_y_state(self):
        # v88 (B78, G-09): POST /v1/auth/twitch/login-url construye
        # la authorize URL real de Twitch con los 32 scopes exactos
        # de Dexter (ENTRADA-v26-captura.md §5; NO la union de 35
        # de Kortex) y state guardado/validado como en B86.
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        dexter = obj["twitch_scopes_dexter"]
        self.assertEqual(len(dexter), 32)
        self.assertEqual(dexter[0], "user:read:email")
        self.assertEqual(dexter[-1], "channel:read:hype_train")
        for s in ("chat:read", "chat:edit", "channel:manage:predictions",
                  "channel:read:hype_train", "bits:read",
                  "moderator:read:chatters", "channel:bot",
                  "moderator:read:moderators"):
            self.assertIn(s, dexter)
        union = set(obj["twitch_scopes_union"])
        self.assertEqual(union - set(dexter),
                         {"user:write:chat", "user:bot", "channel:read:moderators"})
        self.assertEqual(obj["discord_scopes"], ["identify", "guilds", "bot"])
        # Servidor aparte con CLIENT_ID/SECRET falsos (nunca reales).
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(prefix="dexter-clon-oauth-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "oauth.db"
            port = free_port()
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
                                "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
                                "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
                                "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET",
                                "PUTER_AUTH_TOKEN", "DEXTER_CLON_PUTER_API_ORIGIN")}
            env["DEXTER_CLON_DB"] = str(db)
            env["TWITCH_CLIENT_ID"] = "test-twitch-client-id"
            env["TWITCH_CLIENT_SECRET"] = "test-twitch-client-secret"
            proc = subprocess.Popen(
                [sys.executable, str(SERVER), "--port", str(port),
                 "--db", str(db), "--ota-dir", str(OTA_DIR)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                env=env, text=True)
            try:
                base = f"http://127.0.0.1:{port}"
                deadline = time.time() + 20
                while time.time() < deadline:
                    try:
                        with urllib.request.urlopen(base + "/health", timeout=2) as r:
                            if r.status == 200:
                                break
                    except Exception:
                        if proc.poll() is not None:
                            raise RuntimeError("servidor oauth murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor oauth no respondio a /health")

                def q(method, path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, json.loads(resp.read().decode())
                    except urllib.error.HTTPError as e:
                        return e.code, json.loads(e.read().decode())

                # 1. Login-url -> 200 con url real de Twitch (POST, como el cliente).
                status, obj = q("POST", "/v1/auth/twitch/login-url", {})
                self.assertEqual(status, 200, obj)
                self.assertTrue(obj["ok"])
                url = obj["url"]
                parts = urllib.parse.urlsplit(url)
                self.assertEqual(parts.scheme, "https")
                self.assertEqual(parts.netloc, "id.twitch.tv")
                self.assertEqual(parts.path, "/oauth2/authorize")
                qs = urllib.parse.parse_qs(parts.query)
                self.assertEqual(qs["client_id"], ["test-twitch-client-id"])
                self.assertEqual(qs["redirect_uri"],
                                 ["https://kortex-backend-production-28fa32fb.up.railway.app/auth/twitch/callback"])
                self.assertEqual(qs["response_type"], ["code"])
                self.assertEqual(qs["scope"], [" ".join(dexter)])
                state1 = qs["state"][0]
                self.assertEqual(len(state1), 48)
                self.assertRegex(state1, r"^[0-9a-f]{48}$")
                self.assertNotIn("test-twitch-client-secret", url)
                # 2. Segundo login-url -> state distinto.
                status, obj2 = q("POST", "/v1/auth/twitch/login-url", {})
                state2 = urllib.parse.parse_qs(
                    urllib.parse.urlsplit(obj2["url"]).query)["state"][0]
                self.assertNotEqual(state1, state2)
                # 3. Callback sin state -> 400 bad_state.
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code")
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 4. Callback con state desconocido -> 400 bad_state.
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + "0" * 48)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 5. Callback con el state bueno -> canje: code falso ->
                # 502 upstream_error (sin exponer el secret).
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 502, obj)
                self.assertEqual(obj["error"], "upstream_error")
                self.assertNotIn("test-twitch-client-secret", json.dumps(obj))
                # 6. El mismo state ya no vale (un solo uso).
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

'''
t = rep(t, '\nif __name__ == "__main__":\n',
        _nuevos + '\nif __name__ == "__main__":\n')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v87", "endpoints-estado.json v88")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v87",
        "# Clon del backend de Dexter Copilot — v88")
d = rep(d, """                     entidades RECONSTRUIDAS + 6 tablas del clon
                     (recursos, tickets_sse, eventos_telemetria,
                     planes_billing, suscripciones, dev_tokens).""",
        """                     entidades RECONSTRUIDAS + 7 tablas del clon
                     (recursos, tickets_sse, eventos_telemetria,
                     planes_billing, suscripciones, dev_tokens, oauth_state).""")
v88_sec = """## v88 — 2026-12-07

B86/B78 implementados: `GET /v1/discord/oauth/start` y `POST /v1/auth/twitch/login-url` construyen la authorize URL real (Discord `https://discord.com/oauth2/authorize`, Twitch `https://id.twitch.tv/oauth2/authorize`) con `response_type=code`, la redirect URI del clon (por defecto, la registrada en los portales; `DISCORD_REDIRECT_URI` / `TWITCH_REDIRECT_URI` la sustituyen), scopes de Dexter (Twitch: los 32 exactos de ENTRADA-v26-captura.md §5, no la unión de 35 de Kortex; Discord: `identify` + `guilds` + `bot`, sin bitfield de permissions inventado) y un `state` aleatorio guardado en la tabla `oauth_state` (600 s, un solo uso) y validado en el callback B271/B272 (sin state o desconocido/caducado → 400 `bad_state`, después del 501 sin claves). Sin `CLIENT_ID` → 501 `sin_clave_configurada`. G-08/G-09 quedan pendientes de la autorización de javier para el canje real (el flujo completo start → URL → autorización → callback → canje 200 no se puede verificar sin él). Sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v88 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v87 (DUR=195): gap (a) 18,788 s y (b) 18,378 s — AMBOS POR ENCIMA de 17,5 s (la clasificación v19 NO se reabre en v88, no se re-examina en §3.3), silencio ≥189 s 64ª vez consecutiva, device_id SE MANTIENE en v88 (ceb68954 4ª/5ª pasada; sin reinicio nuevo de la VM, machine-id 5082a588 con mtime 18:17:28), 2ª absoluta (a) +27,158 s EN BANDA (a 1,818 s del borde inferior); (b) +26,637 s EN BANDA (a 1,297 s) — VUELVE A LA BANDA tras caer por debajo por 0,110 s en v87b; 1ª consulta (a) +8,370 s y (b) +8,259 s en rango (mínimo de 1ª consulta sigue +6,203 s, v87b); sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier nuevo (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 72ª ventana: 3.5.4, JWKS 73ª ventana sin rotación, X-Clerk-Cell AUSENTE en 6/6 (4ª ventana consecutiva tras el parpadeo de v84), K07 normalizado byte-idéntico, K01 nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 107882 (34 líneas), K02 nueva generación 19:45:11 GMT LAX EXPIRED sin Age (34 líneas), K03 23 líneas SIN Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 133/133, router 308/308.

"""
d = rep(d, "## v87 — 2026-12-07\n", v88_sec + "## v87 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v88 APLICADO")
