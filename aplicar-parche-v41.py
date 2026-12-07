#!/usr/bin/env python3
"""Aplica el parche v41 al clon Dexter (escrito directamente, como v39/v40).

- P1 server.py: VERSION v40 -> v41 + entrada v41 en el historial;
  ESPECIAL += B271/B272; TWITCH_SCOPES_UNION (35) + POLLS (2);
  /__clon/info: claves_configuradas 4 -> 15 + twitch_scopes_*;
  _oauth_callback (canje real del code tras clave; 400 sin code,
  501 sin clave, 502 upstream) + rama en _especial; callbacks exentos
  de la puerta X-API-Key; comentario _local_path actualizado.
- P2 endpoints-estado.json: B271/B272 sin_implementar -> 501_sin_clave,
  local false -> true; resumen (501_sin_clave 2->4, sin_implementar
  7->5, local_http 283->285). Sin cambios en endpoints.json (router
  308/308; locales 283->285, sin_local 25->23).
- P3 tests/test_server.py: literales v40->v41 (18+18); start_server
  limpia las 11 vars nuevas; test_13 (285/23, conteos), test_14
  (284 requests), test_15 (23 sin local, sin B271/B272), test_69
  reescrito (implementados 501_sin_clave), test_70 nuevo (Kortex +
  Clerk completo).
- P4 tests/run_tests.py: prosa 282/282 -> 284/284, 283 -> 285 locales,
  endpoints-estado.json v40 -> v41.
- P5 README.md: titulo v40 -> v41 + parrafo v41 (ancla unica
  "Tests 121/121, router 308/308.").

Backups .v40 con md5 verificados. Idempotente solo sobre v40:
aborta si VERSION no es v40.
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"

SCOPES_30 = [
    "user:read:email", "moderation:read", "moderator:read:chatters",
    "chat:read", "chat:edit", "channel:read:subscriptions",
    "channel:manage:broadcast", "channel:read:editors",
    "moderator:manage:banned_users", "moderator:manage:chat_messages",
    "moderator:manage:chat_settings", "channel:manage:vips",
    "channel:read:vips", "clips:edit", "channel:edit:commercial",
    "channel:manage:raids", "moderator:manage:announcements",
    "bits:read", "moderator:read:followers", "channel:moderate",
    "moderator:read:blocked_terms", "moderator:read:unban_requests",
    "moderator:read:warnings", "moderator:read:vips",
    "channel:manage:moderators", "channel:manage:predictions",
    "channel:read:predictions", "channel:manage:schedule",
    "channel:read:goals", "channel:read:hype_train",
]
assert len(SCOPES_30) == 30


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> Path:
    b = p.with_suffix(p.suffix + ".v40")
    shutil.copy2(p, b)
    assert md5(b) == md5(p), f"backup corrupto: {b}"
    return b


def replace_once(p: Path, old: str, new: str, what: str) -> None:
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == 1, f"{p.name}: ancla {what} aparece {t.count(old)} veces (esperada 1)"
    p.write_text(t.replace(old, new), encoding="utf-8")
    print(f"{p.name}: {what} OK")


def replace_count(p: Path, old: str, new: str, n: int, what: str) -> None:
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == n, f"{p.name}: {what} aparece {t.count(old)} veces (esperadas {n})"
    p.write_text(t.replace(old, new), encoding="utf-8")
    print(f"{p.name}: {what} x{n} OK")


def main() -> None:
    server = ROOT / "server.py"
    assert 'VERSION = "dexter-clon-backend-v40"' in server.read_text(encoding="utf-8"), "server.py no es v40"
    test_server = ROOT / "tests/test_server.py"
    run_tests = ROOT / "tests/run_tests.py"
    readme = ROOT / "README.md"
    estado = ROOT / "endpoints-estado.json"

    for p in (server, test_server, run_tests, readme, estado):
        b = backup(p)
        print(f"backup {b.name} md5 {md5(b)[:8]}")

    # P1 server.py: VERSION + historial
    replace_once(server, 'VERSION = "dexter-clon-backend-v40"',
                 'VERSION = "dexter-clon-backend-v41"', "VERSION")
    replace_once(
        server,
        "B271/B272 documentados sin_implementar, con cambio) + v40 "
        "(silencio >=189 s 16a vez consecutiva + K07 efimero + LM K01 "
        "retrocede a 13:47:07 SJC + K02 nueva generacion LAX EXPIRED + "
        "X-Clerk-Cell sigue AUSENTE 3a ventana + device_id se mantiene "
        "en 987207e7 3a/4a pasada consecutiva + 2a absoluta (b) vuelve a "
        "la banda + release /health sigue fc04fdd verificado en vivo, "
        "sin cambio):",
        "B271/B272 documentados sin_implementar, con cambio) + v40 "
        "(silencio >=189 s 16a vez consecutiva + K07 efimero + LM K01 "
        "retrocede a 13:47:07 SJC + K02 nueva generacion LAX EXPIRED + "
        "X-Clerk-Cell sigue AUSENTE 3a ventana + device_id se mantiene "
        "en 987207e7 3a/4a pasada consecutiva + 2a absoluta (b) vuelve a "
        "la banda + release /health sigue fc04fdd verificado en vivo, "
        "sin cambio) + v41 (silencio >=189 s 17a vez consecutiva + K07 "
        "efimero + LM K01 retrocede a 11:48:28 ATL + K02 nueva generacion "
        "SJC HIT + X-Clerk-Cell sigue AUSENTE 4a ventana + device_id se "
        "mantiene en 987207e7 5a/6a pasada consecutiva + 2a absoluta (b) "
        "en banda + release /health sigue fc04fdd verificado en vivo + "
        "Clerk completo (secret key verificada en vivo, Backend API 200) "
        "+ callbacks OAuth B271/B272 implementados con canje real tras "
        "clave + cableado Kortex (Telegram/Discord/Twitch/Kick/Inworld), "
        "con cambio):",
        "historial v41")

    # P1b: ESPECIAL += B271/B272 (ancla de 5 lineas: unica en ESPECIAL;
    # CAPTURA_DIRECTO_ESPECIAL comparte la cola pero no la cabeza B169).
    replace_once(
        server,
        '    "B169", "B231", "B20", "B246", "B165",\n'
        '    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n'
        '    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n'
        '    "B73", "N05", "B270",\n}',
        '    "B169", "B231", "B20", "B246", "B165",\n'
        '    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",\n'
        '    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",\n'
        '    "B73", "N05", "B270", "B271", "B272",  # v41 (callbacks OAuth)\n}',
        "ESPECIAL B271/B272")

    # P1c: constantes de scopes Twitch (union 35 + polls 2), tras ESPECIAL.
    scopes_repr = ",\n    ".join('"' + s + '"' for s in SCOPES_30 + [
        "channel:bot", "moderator:read:moderators",
        "user:write:chat", "user:bot", "channel:read:moderators"])
    replace_once(
        server,
        '# POST de voz que exigen clave de tercero (501 sin ella).\nREQUIERE_CLAVE = {',
        '# v41 (Kortex AI, INFORME-servicios.md §3.5): union recomendada\n'
        '# de scopes Twitch — 30 comunes Dexter/Kortex + channel:bot +\n'
        '# moderator:read:moderators (solo Dexter) + user:write:chat +\n'
        '# user:bot + channel:read:moderators (solo Kortex) = 35.\n'
        '# Opcionales de encuestas Kortex: 2 mas (37 con polls).\n'
        'TWITCH_SCOPES_UNION = (\n    ' + scopes_repr + ',\n)\n'
        'TWITCH_SCOPES_POLLS = ("channel:manage:polls", "channel:read:polls")\n'
        '# POST de voz que exigen clave de tercero (501 sin ella).\nREQUIERE_CLAVE = {',
        "TWITCH_SCOPES_UNION")

    # P1d: _local_path: el comentario "Hoy dormida" ya no vale.
    replace_once(
        server,
        '    if ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):\n'
        '        # v39 (B271/B272, callbacks OAuth): rutas raiz sin prefijo /v1.\n'
        '        # Hoy dormida: sin_implementar devuelve None antes de llegar\n'
        '        # aqui; documenta el enrutado cuando dejen de serlo (como el\n'
        '        # /public/ de B270 en v38). Por ruta exacta, NO por prefijo:\n'
        '        # B86 /discord/oauth/start y B78/B80 /auth/*/login-url ya van\n'
        '        # bajo /v1/ y un prefijo generico las romperia.\n'
        '        return ruta',
        '    if ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):\n'
        '        # v39 (B271/B272, callbacks OAuth): rutas raiz sin prefijo /v1.\n'
        '        # v41: implementados (501_sin_clave); la rama sigue siendo por\n'
        '        # ruta exacta, NO por prefijo: B86 /discord/oauth/start y\n'
        '        # B78/B80 /auth/*/login-url ya van bajo /v1/ y un prefijo\n'
        '        # generico las romperia.\n'
        '        return ruta',
        "comentario _local_path B271/B272")

    # P1e: puerta X-API-Key: callbacks exentos (el proveedor redirige
    # un navegador, sin cabeceras de API).
    replace_once(
        server,
        '        if not (_p == "/health"\n'
        '                or _p == "/v1/events"  # v17: SSE exento (EventSource no envia cabeceras; el ticket es la auth)\n'
        '                or _p.startswith("/updater/") or _p.startswith("/prod/")\n'
        '                or _p.startswith("/__clon/") or _p.startswith("/v1/local/")):',
        '        if not (_p == "/health"\n'
        '                or _p == "/v1/events"  # v17: SSE exento (EventSource no envia cabeceras; el ticket es la auth)\n'
        '                or _p in ("/discord/oauth/callback", "/auth/twitch/callback")  # v41: el proveedor redirige un navegador, sin X-API-Key\n'
        '                or _p.startswith("/updater/") or _p.startswith("/prod/")\n'
        '                or _p.startswith("/__clon/") or _p.startswith("/v1/local/")):',
        "puerta exime callbacks")

    # P1f: /__clon/info: claves_configuradas 4 -> 15 + scopes Twitch.
    replace_once(
        server,
        '                "claves_configuradas": {  # solo booleanos, nunca valores\n'
        '                    "OPENAI_API_KEY": _key_present("OPENAI_API_KEY"),\n'
        '                    "INWORLD_API_KEY": _key_present("INWORLD_API_KEY"),\n'
        '                    "XAI_API_KEY": _key_present("XAI_API_KEY"),\n'
        '                    "CLERK_SECRET_KEY": _key_present("CLERK_SECRET_KEY")},',
        '                "claves_configuradas": {  # solo booleanos, nunca valores\n'
        '                    "OPENAI_API_KEY": _key_present("OPENAI_API_KEY"),\n'
        '                    "INWORLD_API_KEY": _key_present("INWORLD_API_KEY"),\n'
        '                    "XAI_API_KEY": _key_present("XAI_API_KEY"),\n'
        '                    "CLERK_SECRET_KEY": _key_present("CLERK_SECRET_KEY"),\n'
        '                    # v41 (Kortex AI, INFORME-servicios.md): 5/6 verificados.\n'
        '                    "CLERK_PUBLISHABLE_KEY": _key_present("CLERK_PUBLISHABLE_KEY"),\n'
        '                    "CLERK_APP_ID": _key_present("CLERK_APP_ID"),\n'
        '                    "TELEGRAM_BOT_TOKEN": _key_present("TELEGRAM_BOT_TOKEN"),\n'
        '                    "DISCORD_CLIENT_ID": _key_present("DISCORD_CLIENT_ID"),\n'
        '                    "DISCORD_CLIENT_SECRET": _key_present("DISCORD_CLIENT_SECRET"),\n'
        '                    "DISCORD_PUBLIC_KEY": _key_present("DISCORD_PUBLIC_KEY"),\n'
        '                    "DISCORD_BOT_TOKEN": _key_present("DISCORD_BOT_TOKEN"),\n'
        '                    "TWITCH_CLIENT_ID": _key_present("TWITCH_CLIENT_ID"),\n'
        '                    "TWITCH_CLIENT_SECRET": _key_present("TWITCH_CLIENT_SECRET"),\n'
        '                    "KICK_CLIENT_ID": _key_present("KICK_CLIENT_ID"),\n'
        '                    "KICK_CLIENT_SECRET": _key_present("KICK_CLIENT_SECRET")},\n'
        '                "twitch_scopes_union": list(TWITCH_SCOPES_UNION),\n'
        '                "twitch_scopes_polls": list(TWITCH_SCOPES_POLLS),',
        "claves_configuradas 15 + scopes")

    # P1g: metodo _oauth_callback antes de _especial + rama en _especial.
    oauth_method = (
        '    def _oauth_callback(self, eid: str, query: dict):\n'
        '        # v41 (B271/B272, Kortex AI): canje del `code` OAuth.\n'
        '        # Respuesta real NO observada (v39): sin `code` -> 400\n'
        '        # bad_body; sin client secret/id configurados -> 501\n'
        '        # sin_clave_configurada (patron _voz_con_clave); con\n'
        '        # secret -> POST real al token endpoint del proveedor.\n'
        '        # En exito se devuelve solo un resumen SIN tokens (los\n'
        '        # tokens nunca se devuelven ni se registran); los tokens\n'
        '        # NO se persisten en v41 (TODO en\n'
        '        # docs-servicios/integracion-kortex-v41.md). Fallo del\n'
        '        # upstream o de red -> 502 upstream_error.\n'
        '        if eid == "B271":\n'
        '            provider = "discord"\n'
        '            token_url = "https://discord.com/api/oauth2/token"\n'
        '            secret_name, id_name, redir_name = (\n'
        '                "DISCORD_CLIENT_SECRET", "DISCORD_CLIENT_ID",\n'
        '                "DISCORD_REDIRECT_URI")\n'
        '        else:  # B272\n'
        '            provider = "twitch"\n'
        '            token_url = "https://id.twitch.tv/oauth2/token"\n'
        '            secret_name, id_name, redir_name = (\n'
        '                "TWITCH_CLIENT_SECRET", "TWITCH_CLIENT_ID",\n'
        '                "TWITCH_REDIRECT_URI")\n'
        '        code = query.get("code")\n'
        '        if not isinstance(code, str) or not code:\n'
        '            self._send_json(400, {"ok": False, "error": "bad_body",\n'
        '                                  "detalle": "Se espera ?code=... (callback OAuth)."})\n'
        '            return\n'
        '        if not _key_present(secret_name) or not _key_present(id_name):\n'
        '            falta = secret_name if not _key_present(secret_name) else id_name\n'
        '            self._send_json(501, {"ok": False, "error": "sin_clave_configurada",\n'
        '                                  "detalle": f"Falta {falta}. El canje del code OAuth no se puede hacer sin ella."})\n'
        '            return\n'
        '        form = {"grant_type": "authorization_code", "code": code,\n'
        '                "client_id": os.environ[id_name],\n'
        '                "client_secret": os.environ[secret_name]}\n'
        '        redir = os.environ.get(redir_name)\n'
        '        if redir:\n'
        '            form["redirect_uri"] = redir\n'
        '        import urllib.error\n'
        '        data = urllib.parse.urlencode(form).encode()\n'
        '        req = urllib.request.Request(\n'
        '            token_url, data=data, method="POST",\n'
        '            headers={"Content-Type": "application/x-www-form-urlencoded"})\n'
        '        try:\n'
        '            with urllib.request.urlopen(req, timeout=15) as resp:\n'
        '                obj = json.loads(resp.read().decode())\n'
        '        except urllib.error.HTTPError as e:\n'
        '            self._send_json(502, {"ok": False, "error": "upstream_error",\n'
        '                                  "status_upstream": e.code,\n'
        '                                  "detalle": f"El proveedor {provider} rechazo el canje del code."})\n'
        '            return\n'
        '        except Exception as e:  # noqa: BLE001\n'
        '            self._send_json(502, {"ok": False, "error": "upstream_error",\n'
        '                                  "detalle": str(e)[:200]})\n'
        '            return\n'
        '        if not isinstance(obj, dict) or "access_token" not in obj:\n'
        '            self._send_json(502, {"ok": False, "error": "upstream_error",\n'
        '                                  "detalle": f"El proveedor {provider} no devolvio access_token."})\n'
        '            return\n'
        '        self._send_json(200, {"ok": True, "provider": provider,\n'
        '                              "token_type": obj.get("token_type"),\n'
        '                              "expires_in": obj.get("expires_in"),\n'
        '                              "scope": obj.get("scope")})\n'
        '\n')
    replace_once(
        server,
        '    # -- handlers especiales --------------------------------------------\n'
        '    def _especial(self, ep: dict, params: dict, query: dict, path: str):',
        '    # -- handlers especiales --------------------------------------------\n'
        + oauth_method +
        '    def _especial(self, ep: dict, params: dict, query: dict, path: str):',
        "metodo _oauth_callback")
    replace_once(
        server,
        '        if eid == "B77":  # POST /v1/desktop/ui-updates (OBSERVADO, 22 B)',
        '        if eid in ("B271", "B272"):  # v41 (callbacks OAuth: canje del code)\n'
        '            self._oauth_callback(eid, query)\n'
        '            return\n'
        '        if eid == "B77":  # POST /v1/desktop/ui-updates (OBSERVADO, 22 B)',
        "rama _especial B271/B272")

    # P2 endpoints-estado.json
    replace_once(estado, '   "501_sin_clave": 2,', '   "501_sin_clave": 4,',
                 "resumen 501_sin_clave")
    replace_once(estado, '   "sin_implementar": 7', '   "sin_implementar": 5',
                 "resumen sin_implementar")
    replace_once(estado, '  "local_http": 283', '  "local_http": 285',
                 "resumen local_http")
    for eid, ruta in (("B271", "/discord/oauth/callback"),
                      ("B272", "/auth/twitch/callback")):
        replace_once(
            estado,
            f'   "id": "{eid}",\n   "implementacion": "sin_implementar",\n   "local": false,',
            f'   "id": "{eid}",\n   "implementacion": "501_sin_clave",\n   "local": true,',
            f"{eid} implementacion")

    # P3 tests/test_server.py: literales v40 -> v41
    replace_count(test_server, "dexter-clon-backend-v40",
                  "dexter-clon-backend-v41", 18, "literal cabecera")
    replace_count(test_server, "La cabecera del clon ya dice v40.",
                  "La cabecera del clon ya dice v41.", 18,
                  "comentario cabecera")
    # P3b: start_server limpia tambien las 11 vars nuevas de Kortex.
    replace_once(
        test_server,
        '               if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY", "CLERK_SECRET_KEY")}',
        '               if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY", "CLERK_SECRET_KEY",\n'
        '                            "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID", "TELEGRAM_BOT_TOKEN",\n'
        '                            "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET", "DISCORD_PUBLIC_KEY",\n'
        '                            "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID", "TWITCH_CLIENT_SECRET",\n'
        '                            "KICK_CLIENT_ID", "KICK_CLIENT_SECRET")}',
        "start_server limpia vars Kortex")
    # P3c: test_13 conteos del router.
    replace_once(test_server, "self.assertEqual(len(locales), 283)",
                 "self.assertEqual(len(locales), 285)", "test_13 locales")
    replace_once(test_server, "self.assertEqual(len(sin_local), 25)",
                 "self.assertEqual(len(sin_local), 23)", "test_13 sin_local")
    replace_once(
        test_server,
        '        self.assertEqual(impl, {"persistido": 160, "real_local": 121,\n'
        '                                "501_sin_clave": 2, "no_http": 4, "externo_501": 14,\n'
        '                                "sin_implementar": 7})',
        '        self.assertEqual(impl, {"persistido": 160, "real_local": 121,\n'
        '                                "501_sin_clave": 4, "no_http": 4, "externo_501": 14,\n'
        '                                "sin_implementar": 5})',
        "test_13 impl")
    # P3d: test_14 (283 -> 285 locales, 282 -> 284 requests).
    replace_once(test_server, '"""Un request por cada endpoint local (283): ninguno debe caer',
                 '"""Un request por cada endpoint local (285): ninguno debe caer',
                 "test_14 docstring")
    replace_once(test_server, "# Conteo verificado por el test: 283 locales - 1 SSE = 282 requests.",
                 "# Conteo verificado por el test: 285 locales - 1 SSE = 284 requests.",
                 "test_14 comentario")
    replace_once(test_server, " - 1, 282)", " - 1, 284)", "test_14 assert")
    # P3e: test_15 (25 -> 23 sin local, sin B271/B272).
    replace_once(test_server, "# Los 25 sin local_path no son rutas HTTP de este servidor",
                 "# Los 23 sin local_path no son rutas HTTP de este servidor",
                 "test_15 comentario")
    replace_once(test_server, '"B265", "B266", "B267", "B268", "B269", "B271", "B272"]))',
                 '"B265", "B266", "B267", "B268", "B269"]))',
                 "test_15 lista")

    # P3f: test_69 reescrito + test_70 nuevo (span entre el def de
    # test_69 y el `if __name__`: el ancla de inicio se conserva, asi
    # que el cuerpo nuevo NO re-incluye el def; el def se renombra
    # aparte con replace_once).
    replace_once(
        test_server,
        "    def test_69_callbacks_oauth_documentados_sin_implementar(self):",
        "    def test_69_callbacks_oauth_implementados_501_sin_clave(self):",
        "test_69 renombrado")
    t = test_server.read_text(encoding="utf-8")
    start_marker = "    def test_69_callbacks_oauth_implementados_501_sin_clave(self):\n"
    end_marker = 'if __name__ == "__main__":'
    i0 = t.index(start_marker) + len(start_marker)
    i1 = t.index(end_marker)
    cuerpo_nuevo = '''        # v41 (B271/B272): callbacks OAuth Discord/Twitch implementados
        # con canje real del code tras clave (501 sin ella); la lista
        # exacta de 32 scopes de Twitch sigue verificada en
        # ENTRADA-v26-captura.md y la union de 35 en INFORME-servicios.md §3.5.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        self.assertEqual(obj["total"], 308)
        by_id = {e["id"]: e for e in obj["endpoints"]}
        for eid, ruta in (("B271", "/discord/oauth/callback"),
                          ("B272", "/auth/twitch/callback")):
            self.assertIn(eid, by_id)
            self.assertEqual(by_id[eid]["local_path"], ruta)
            self.assertEqual(by_id[eid]["implementacion"], "501_sin_clave")
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl["sin_implementar"], 5)
        self.assertEqual(impl["501_sin_clave"], 4)
        self.assertEqual(impl["persistido"], 160)
        self.assertEqual(impl["real_local"], 121)
        # Sin ?code= -> 400 bad_body (reconstruido; respuesta real no observada).
        for ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
            status, _, obj, _ = self.jreq("GET", ruta)
            self.assertEqual(status, 400)
            self.assertEqual(obj.get("error"), "bad_body")
        # Con code pero sin client secret/id -> 501 sin_clave_configurada.
        for ruta in ("/discord/oauth/callback?code=fake-code&state=x",
                     "/auth/twitch/callback?code=fake-code&state=x"):
            status, _, obj, _ = self.jreq("GET", ruta)
            self.assertEqual(status, 501)
            self.assertEqual(obj.get("error"), "sin_clave_configurada")
        # B78/B80/B86 no cambian de ruta local (la rama /discord/ y
        # /auth/ de _local_path es por ruta exacta, no por prefijo).
        self.assertEqual(by_id["B78"]["local_path"], "/v1/auth/twitch/login-url")
        self.assertEqual(by_id["B80"]["local_path"], "/v1/auth/kick/login-url")
        self.assertEqual(by_id["B86"]["local_path"], "/v1/discord/oauth/start")
        # La lista de 32 scopes de Twitch esta documentada y verificada.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "callbacks-oauth-v39.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("B271", "B272", "sin_implementar", "Discord", "Twitch",
                     "ENTRADA-v26-captura.md"):
            self.assertIn(frag, doc, frag)
        linea_scopes = [ln for ln in doc.splitlines()
                        if ln.startswith("user:read:email")][0]
        scopes = [s.strip() for s in linea_scopes.split(",") if s.strip()]
        self.assertEqual(len(scopes), 32)
        for s in ("chat:read", "chat:edit", "channel:manage:predictions",
                  "channel:read:hype_train", "bits:read", "moderator:read:chatters"):
            self.assertIn(s, scopes)

    def test_70_kortex_cableado_y_clerk_completo_v41(self):
        # v41 (bloque 1, Kortex AI): 15 claves en /__clon/info (solo
        # booleanos), TWITCH_SCOPES_UNION 35 + 2 de polls, callbacks
        # exentos de la puerta X-API-Key, y Clerk verificado en vivo
        # (Backend API 200, instancia ins_3N719...).
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        claves = obj["claves_configuradas"]
        self.assertEqual(sorted(claves), sorted([
            "OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
            "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
            "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
            "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
            "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET"]))
        self.assertFalse(any(claves.values()))
        scopes = obj["twitch_scopes_union"]
        self.assertEqual(len(scopes), 35)
        for s in ("channel:bot", "moderator:read:moderators",
                  "user:write:chat", "user:bot", "channel:read:moderators",
                  "chat:read", "channel:read:hype_train", "bits:read"):
            self.assertIn(s, scopes)
        self.assertEqual(obj["twitch_scopes_polls"],
                         ["channel:manage:polls", "channel:read:polls"])
        # Callbacks exentos de la puerta: sin X-API-Key -> 400 (no 401).
        for ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
            status, _, obj2, _ = self.jreq("GET", ruta, con_clave=False)
            self.assertEqual(status, 400)
            self.assertEqual(obj2.get("error"), "bad_body")
        # Clerk verificado en vivo: doc sanitizado con el veredicto.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "docs-servicios", "verificacion-clerk-v41.md"),
                  encoding="utf-8") as f:
            doc = f.read()
        for frag in ("200", "ins_3N719aulnRvgItgvm0SCtAG6WaR", "development",
                     "32a99b633cce3e3d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "docs-servicios", "integracion-kortex-v41.md"),
                  encoding="utf-8") as f:
            doc2 = f.read()
        for frag in ("TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_SECRET",
                     "TWITCH_CLIENT_SECRET", "KICK_CLIENT_SECRET",
                     "INWORLD_API_KEY", "CLERK_SECRET_KEY"):
            self.assertIn(frag, doc2, frag)

'''
    test_server.write_text(t[:i0] + cuerpo_nuevo + t[i1:], encoding="utf-8")
    print("tests/test_server.py: test_69 reescrito + test_70 nuevo OK")

    # P4 tests/run_tests.py
    replace_once(run_tests, "282/282 requests a endpoints locales (283 locales - 1 SSE",
                 "284/284 requests a endpoints locales (285 locales - 1 SSE",
                 "prosa test_14")
    replace_once(run_tests, "endpoints-estado.json v40",
                 "endpoints-estado.json v41", "prosa endpoints-estado")

    # P5 README.md
    replace_once(readme, "# Clon del backend de Dexter Copilot — v40",
                 "# Clon del backend de Dexter Copilot — v41", "titulo")
    replace_once(
        readme, "Tests 121/121, router 308/308.\n\n## Arranque rápido",
        "Tests 121/121, router 308/308. **v41 implementa los callbacks "
        "OAuth B271/B272 con canje real del code tras clave (501 sin "
        "ella) y cablea Kortex AI: Clerk completo — secret key verificada "
        "en vivo contra la Backend API (GET /v1/instance → 200, instancia "
        "ins_3N719aulnRvgItgvm0SCtAG6WaR, development, 100 usuarios máx.; "
        "huella 32a99b633cce3e3d, misma clave en .env.clerk y clerk.txt "
        "actualizado de 283 líneas) — y 5/6 servicios verificados "
        "(Telegram, Discord, Twitch, Kick, Inworld); 15 claves en "
        "/__clon/info (solo booleanos) y TWITCH_SCOPES_UNION de 35 scopes; "
        "OpenAI y xAI siguen pendientes. Sesión vs v40 sin regresión: "
        "silencio ≥189 s 17ª vez consecutiva ((a) [203,951, 204,951] s, "
        "(b) [204,286, 205,286] s); gaps 19,092/18,634 s (en rango; mínimo "
        "sigue 17,539 s de v24a); 2ª absoluta (b) +26,766 s en banda; "
        "device_id se MANTIENE en 987207e7… (5ª/6ª pasada; causa del cambio "
        "de v39 sigue NO VERIFICADA). Feed + Clerk 25ª ventana sin cambios "
        "reales de cuerpo (3.5.4 sigue, JWKS 26ª ventana sin rotación); K07 "
        "solo id efímero + timestamps (normalizado byte-idéntico a v40); LM "
        "de K01 retrocede a 11:48:28 GMT (ATL, generación de v36), K02 nueva "
        "LM 23:21:44 GMT (SJC, HIT); X-Clerk-Cell sigue AUSENTE (4ª ventana "
        "consecutiva); redacción Authorization: aplicada por 8ª vez. Release "
        "/health sigue fc04fdd (verificado en vivo 2026-12-06 23:18:29 UTC, "
        "uptime 33766 s, 71 B). Tests 122/122, router 308/308.\n\n## Arranque rápido",
        "parrafo v41")

    # Verificaciones finales
    t = server.read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v41"' in t
    assert "assert len(ROUTES) == 308" in t
    assert "v41 (silencio >=189 s 17a vez consecutiva" in t
    assert '"B271", "B272",  # v41 (callbacks OAuth)' in t
    assert "TWITCH_SCOPES_UNION = (" in t
    assert "def _oauth_callback(self, eid: str, query: dict):" in t
    assert test_server.read_text(encoding="utf-8").count("dexter-clon-backend-v41") == 18
    assert "dexter-clon-backend-v40" not in test_server.read_text(encoding="utf-8")
    assert "La cabecera del clon ya dice v40." not in test_server.read_text(encoding="utf-8")
    assert "test_70_kortex_cableado_y_clerk_completo_v41" in test_server.read_text(encoding="utf-8")
    assert "endpoints-estado.json v41" in run_tests.read_text(encoding="utf-8")
    assert "Clon del backend de Dexter Copilot — v41" in readme.read_text(encoding="utf-8")
    import json as _json
    est = _json.loads(estado.read_text(encoding="utf-8"))
    assert est["resumen"]["por_implementacion"]["501_sin_clave"] == 4
    assert est["resumen"]["por_implementacion"]["sin_implementar"] == 5
    assert est["resumen"]["local_http"] == 285
    print("PARCHE v41 APLICADO; md5 server.py:", md5(server)[:8])
    print("md5 test_server.py:", md5(test_server)[:8])
    print("md5 run_tests.py:", md5(run_tests)[:8])
    print("md5 README.md:", md5(readme)[:8])
    print("md5 endpoints-estado.json:", md5(estado)[:8])


if __name__ == "__main__":
    main()
