#!/usr/bin/env python3
"""Aplica el parche v65 al clon Dexter (v64 -> v65).

Cambios:
  P1 server.py VERSION v64->v65 + entrada v65 en el historial.
  P2 server.py puente Puter (B108 STT + B111 vision via POST /drivers/call,
     PUTER_AUTH_TOKEN por entorno; 501_sin_clave sin ninguna clave).
  P3 server.py /__clon/info: PUTER_AUTH_TOKEN (booleano, 16a clave).
  P4 tests/test_server.py: strip PUTER_* en start_server; test_71 VERSION
     v65; test_70 lista 16 claves; tests nuevos 73/74/75 (Puter).
  P5 tests/run_tests.py prosa v64->v65.
  P6 README.md titulo v65 + seccion v65.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion v43/v64:
para anclas multilinea, texto crudo exacto). Backups .v64 con md5.
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v64")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v64"',
        'VERSION = "dexter-clon-backend-v65"')

# P1b historial: anadir la entrada v65 al final de la linea 610 (ancla unica v64)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,693/18,934 s, silencio ≥189 s 40a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v64: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v65_hist = (" + v65 (puente Puter verificado en vivo y cableado: B108 STT y B111 "
            "vision por POST /drivers/call con PUTER_AUTH_TOKEN; G-06/G-07 "
            "cerrados con el puente — G-06 STT gpt-4o-transcribe exacto, G-07 "
            "vision gpt-4o exacto; endpoint OpenAI-compatible 402 para todos "
            "los modelos incluidos los $0; realtime Puter no expuesto en el "
            "SDK 2.6.5; sesion 3.5.4 vs v64, DUR=195: gaps 18,897/18,831 s, "
            "silencio ≥189 s 41a vez consecutiva, device_id CAMBIA a 5154008e "
            "1a pasada en (b) (reinicio VM 07:42:14 UTC, /etc/machine-id "
            "regenerado a aac9ff14; causa VERIFICADA 3a vez, derivacion exacta "
            "pendiente), 2a absoluta (a) +25,291 s POR DEBAJO de la banda por "
            "0,049 s (1a (a) por debajo; decision v24: solo observacion); (b) "
            "+27,421 s en banda (a 2,081 s del borde inferior); pasada (b) "
            "interrumpida por el reinicio y repetida entera; feed + Clerk 49a "
            "ventana: 3.5.4, JWKS 50a ventana sin rotacion, X-Clerk-Cell "
            "ausente 28a vez, K07 normalizado byte-identico, K01 LM 15:18:50 "
            "GMT SEA HIT con Age 64315 (34 lineas), K02 nueva generacion "
            "07:39:04 GMT SEA EXPIRED sin Age (34 lineas), K03 23 lineas; "
            "replay strict 273/5/18 sin regresion; tests 127/127, router "
            "308/308, con cambio)")
lines[i] = lines[i].rstrip()[:-1] + v65_hist + ":"
s = "\n".join(lines)

# P2 helpers Puter tras _http_json (ancla: la funcion completa)
old_http = '''def _http_json(url: str, payload: dict, headers: dict, timeout: int = 30):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:500]}
    except Exception as e:  # noqa: BLE001 - red no disponible, etc.
        return 0, {"error": f"{type(e).__name__}: {e}"}'''
new_http = old_http + '''


# ------------------------------------------------------- puente Puter (v65)
# Puter.js gratuito (orden de javier 2026-12-07 08:23 CET): sin API keys
# de pago. Verificado en vivo en v65 (puter-v65/, SDK @heyputer/puter.js
# 2.6.5):
# - El endpoint OpenAI-compatible https://api.puter.com/puterai/openai/v1
#   exige suscripcion en esta cuenta: HTTP 402 subscription_required para
#   TODOS los modelos, incluidos los $0/M (recursive/flint-v1.1:free,
#   scaledown/toolcall:free). NO se usa.
# - POST /drivers/call (el transporte real del SDK) SI funciona con
#   PUTER_AUTH_TOKEN: chat Flint $0 (200, "OK"), STT openai/xai (200,
#   transcripcion exacta del TTS propio, MP3 y WAV), TTS openai (200, MP3
#   real 41.088 B), vision gpt-4o y gpt-4o-mini (200, "Dear Friend,").
#   Flint NO admite imagen (400). Realtime NO expuesto en el SDK 2.6.5
#   (puter.ai.realtime undefined) — B97/B109 siguen solo-OpenAI.
# - El token va SOLO por entorno (PUTER_AUTH_TOKEN), nunca en codigo ni
#   en ZIPs; sin el, B108/B111 siguen en 501_sin_clave. La vision gpt-4o
#   se cobra en la cuenta Puter (~0,28 usd_cents la llamada de prueba);
#   el STT openai y el chat Flint $0 no mostraron coste.
# - Rate limit de Puter: 429 "Too many AI requests... Try again in a
#   minute" (visto en v65 tras rafagas); el clon lo propaga como 502
#   upstream_error con status_upstream 429.
PUTER_API_ORIGIN = os.environ.get(
    "DEXTER_CLON_PUTER_API_ORIGIN", "https://api.puter.com")
PUTER_CHAT_MODEL_VISION = "gpt-4o"  # el real usa gpt-4o (vision)


def _puter_drivers_call(token: str, iface: str, driver: str, method: str,
                       args: dict, timeout: int = 120):
    """POST /drivers/call de Puter (mismo wire que el SDK 2.6.5).
    Devuelve (status, envelope). El token viaja en el cuerpo como
    auth_token, como hace el SDK; nunca se registra en logs."""
    body = json.dumps({"interface": iface, "driver": driver,
                       "test_mode": False, "method": method, "args": args,
                       "auth_token": token}).encode("utf-8")
    req = urllib.request.Request(
        PUTER_API_ORIGIN.rstrip("/") + "/drivers/call", data=body,
        method="POST",
        headers={"Content-Type": "text/plain;actually=json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            try:
                return resp.status, json.loads(raw.decode("utf-8", "replace"))
            except ValueError:
                return resp.status, {"error": "non_json_response",
                                     "bytes": len(raw)}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, {"error": raw[:500]}
    except Exception as e:  # noqa: BLE001
        return 0, {"error": f"{type(e).__name__}: {e}"}


def _puter_stt(token: str, wav_bytes: bytes):
    """STT via Puter (provider openai = gpt-4o-transcribe, el modelo real
    de B108). Devuelve (status, {"text": ...}) con la forma OpenAI."""
    datauri = ("data:audio/wav;base64," +
               base64.b64encode(wav_bytes).decode())
    status, env = _puter_drivers_call(
        token, "puter-speech2txt", "ai-speech2txt", "transcribe",
        {"file": datauri, "provider": "openai"})
    if status == 200 and isinstance(env, dict) and env.get("success"):
        result = env.get("result") or {}
        if isinstance(result, dict) and result.get("text"):
            return 200, {"text": result["text"]}
    return status, env


def _puter_chat_vision(token: str, img_b64: str, mime: str, question: str):
    """Vision via Puter (gpt-4o, el modelo real de B111). Devuelve
    (status, result) con la forma OpenAI (message/usage)."""
    status, env = _puter_drivers_call(
        token, "puter-chat-completion", "ai-chat", "complete",
        {"messages": [{"role": "user", "content": [
            {"type": "text", "text": question},
            {"type": "image_url",
             "image_url": {"url": f"data:{mime};base64,{img_b64}"}}]}],
         "model": PUTER_CHAT_MODEL_VISION, "max_tokens": 500})
    if status == 200 and isinstance(env, dict) and env.get("success"):
        result = env.get("result") or {}
        if isinstance(result, dict) and result.get("message"):
            return 200, result
    return status, env'''
s = rep(s, old_http, new_http)

# P2b puerta _voz_con_clave: B108/B111 aceptan OPENAI_API_KEY o PUTER_AUTH_TOKEN
old_gate = '''        if not _key_present(key_name):
            self._send_json(501, {
                "ok": False, "error": "sin_clave_configurada",
                "detalle": f"Falta {key_name}. {desc} no se puede llamar sin ella.",
                "mock_ejemplo": mock})
            return'''
new_gate = '''        openai_key = os.environ.get("OPENAI_API_KEY", "")
        puter_token = os.environ.get("PUTER_AUTH_TOKEN", "")
        if eid in ("B108", "B111"):
            # v65: puente Puter — sin OPENAI_API_KEY, B108/B111 usan
            # PUTER_AUTH_TOKEN (POST /drivers/call, verificado en vivo).
            if not openai_key and not puter_token:
                self._send_json(501, {
                    "ok": False, "error": "sin_clave_configurada",
                    "detalle": "Falta OPENAI_API_KEY o PUTER_AUTH_TOKEN. "
                               f"{desc} no se puede llamar sin ninguna de las dos.",
                    "mock_ejemplo": mock})
                return
        elif not _key_present(key_name):
            self._send_json(501, {
                "ok": False, "error": "sin_clave_configurada",
                "detalle": f"Falta {key_name}. {desc} no se puede llamar sin ella.",
                "mock_ejemplo": mock})
            return'''
s = rep(s, old_gate, new_gate)

# P2c key local (evita KeyError cuando solo hay PUTER_AUTH_TOKEN)
s = rep(s, '        key = os.environ[key_name]\n        if eid == "B108":',
        '        key = openai_key if eid in ("B108", "B111") else os.environ[key_name]\n        if eid == "B108":')

# P2d B108: STT por Puter cuando no hay OPENAI_API_KEY
s = rep(s, '            status, obj = _multipart_transcribe(key, wav)',
        '''            if puter_token and not openai_key:
                # v65: STT por el puente Puter (gpt-4o-transcribe).
                status, obj = _puter_stt(puter_token, wav)
            else:
                status, obj = _multipart_transcribe(key, wav)''')

# P2e B111: vision por Puter cuando no hay OPENAI_API_KEY
old_vision = '''            status, obj = _http_json(
                "https://api.openai.com/v1/chat/completions",
                {"model": "gpt-4o",
                 "messages": [{"role": "user", "content": [
                     {"type": "text", "text": question},
                     {"type": "image_url",
                      "image_url": {"url": f"data:{mime};base64,{img}"}}]}]},
                {"Authorization": "Bearer " + key})'''
new_vision = '''            if puter_token and not openai_key:
                # v65: vision por el puente Puter (gpt-4o).
                status, obj = _puter_chat_vision(puter_token, img, mime, question)
            else:
                status, obj = _http_json(
                    "https://api.openai.com/v1/chat/completions",
                    {"model": "gpt-4o",
                     "messages": [{"role": "user", "content": [
                         {"type": "text", "text": question},
                         {"type": "image_url",
                          "image_url": {"url": f"data:{mime};base64,{img}"}}]}]},
                    {"Authorization": "Bearer " + key})'''
s = rep(s, old_vision, new_vision)

# P3 /__clon/info: PUTER_AUTH_TOKEN (booleano, 16a clave)
s = rep(s, '                    "XAI_API_KEY": _key_present("XAI_API_KEY"),',
        '                    "XAI_API_KEY": _key_present("XAI_API_KEY"),\n'
        '                    "PUTER_AUTH_TOKEN": _key_present("PUTER_AUTH_TOKEN"),')

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P4a strip PUTER_* en start_server (el servidor de la suite no tiene claves)
t = rep(t, '"KICK_CLIENT_ID", "KICK_CLIENT_SECRET")}',
        '"KICK_CLIENT_ID", "KICK_CLIENT_SECRET", "PUTER_AUTH_TOKEN",\n'
        '                            "DEXTER_CLON_PUTER_API_ORIGIN")}')

# P4b test_71 VERSION v65
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v64")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v65")')

# P4c2 test_49..test_67: 18 literales de cabecera v64->v65 + 18 comentarios
# "ya dice v64."->v65 (mismo bump que P3 en v64).
_n64 = t.count('"dexter-clon-backend-v64"')
assert _n64 == 18, f"literales cabecera v64: {_n64}"
t = t.replace('"dexter-clon-backend-v64"', '"dexter-clon-backend-v65"')
_ncom = t.count('ya dice v64.')
assert _ncom == 18, f"comentarios ya dice v64: {_ncom}"
t = t.replace('ya dice v64.', 'ya dice v65.')

# P4c test_70 lista 16 claves
t = rep(t, '"KICK_CLIENT_ID", "KICK_CLIENT_SECRET"]))',
        '"KICK_CLIENT_ID", "KICK_CLIENT_SECRET", "PUTER_AUTH_TOKEN"]))')

# P4d tests nuevos 73/74/75 antes de if __name__
new_tests = '''    def test_73_voz_501_menciona_puter_sin_claves(self):
        # v65 (puente Puter): sin OPENAI_API_KEY ni PUTER_AUTH_TOKEN,
        # B108/B111 siguen en 501, pero el detalle nombra las dos vias.
        for path, body in [
                ("/v1/dexter-chat/transcribe", {"audio_wav_b64": "AAAA"}),
                ("/v1/vision/screen", {"image_base64": "AAAA", "mime_type": "image/png"})]:
            status, _, obj, _ = self.jreq("POST", path, body)
            self.assertEqual(status, 501, path)
            self.assertEqual(obj["error"], "sin_clave_configurada")
            self.assertIn("PUTER_AUTH_TOKEN", obj["detalle"], path)
            self.assertIn("OPENAI_API_KEY", obj["detalle"], path)
            self.assertTrue(obj["mock_ejemplo"]["MOCK"])
        # B97/B109 (realtime) NO tienen puente Puter: el detalle sigue
        # nombrando solo OPENAI_API_KEY (puter.ai.realtime no existe en
        # el SDK 2.6.5, verificado en v65).
        status, _, obj, _ = self.jreq("POST", "/v1/dexter-chat/voice-turn", {"text": "hola"})
        self.assertEqual(status, 501)
        self.assertIn("OPENAI_API_KEY", obj["detalle"])
        self.assertNotIn("PUTER_AUTH_TOKEN", obj["detalle"])

    def test_74_puter_bridge_stt_y_vision_con_mock(self):
        # v65 (puente Puter, G-06/G-07): B108/B111 con PUTER_AUTH_TOKEN
        # (valor FALSO de test) llaman a POST /drivers/call del mock
        # local via DEXTER_CLON_PUTER_API_ORIGIN; sin OPENAI_API_KEY.
        # El token falso NUNCA aparece en las respuestas del clon.
        import base64
        import tempfile
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        visto = {"calls": [], "modo": "ok"}

        class MockPuter(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(n).decode("utf-8"))
                visto["calls"].append(body)
                visto["path"] = self.path
                visto["content_type"] = self.headers.get("Content-Type")
                if visto.get("modo") == "429":
                    self._resp(429, {"error": "Too many AI requests from this account, network or device. Try again in a minute.",
                                     "code": "too_many_requests"})
                    return
                if body.get("interface") == "puter-speech2txt":
                    self._resp(200, {"success": True,
                                     "result": {"text": "hola mundo"},
                                     "service": {"name": "ai-speech2txt"}})
                elif body.get("interface") == "puter-chat-completion":
                    self._resp(200, {"success": True,
                                     "result": {"index": 0,
                                                "message": {"role": "assistant",
                                                            "content": "Dear Friend,"},
                                                "usage": {"prompt_tokens": 10,
                                                          "completion_tokens": 3}},
                                     "service": {"name": "ai-chat"}})
                else:
                    self._resp(400, {"error": "iface desconocido"})
            def _resp(self, code, obj):
                raw = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def log_message(self, *a):
                pass

        mock_port = free_port()
        mock = ThreadingHTTPServer(("127.0.0.1", mock_port), MockPuter)
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            port = free_port()
            with tempfile.TemporaryDirectory(prefix="dexter-clon-puter-",
                                            dir=str(ROOT / "tests")) as td:
                db = Path(td) / "puter.db"
                env = {k: v for k, v in os.environ.items()
                       if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                    "CLERK_SECRET_KEY", "PUTER_AUTH_TOKEN",
                                    "DEXTER_CLON_PUTER_API_ORIGIN")}
                env["DEXTER_CLON_DB"] = str(db)
                env["PUTER_AUTH_TOKEN"] = "test-puter-token-xyz"
                env["DEXTER_CLON_PUTER_API_ORIGIN"] = f"http://127.0.0.1:{mock_port}"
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
                                raise RuntimeError("servidor puter murio al arrancar")
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("servidor puter no respondio a /health")

                    def q(path, body=None):
                        data = json.dumps(body).encode() if body is not None else None
                        r = urllib.request.Request(
                            base + path, data=data, method="POST",
                            headers={"Content-Type": "application/json",
                                     "X-API-Key": "test"})
                        try:
                            with urllib.request.urlopen(r, timeout=10) as resp:
                                return resp.status, resp.read().decode()
                        except urllib.error.HTTPError as e:
                            return e.code, e.read().decode()

                    # 1. B108 STT por Puter: 200 {"text": ...} forma OpenAI.
                    wav = base64.b64encode(b"RIFF" + bytes(40) + b"WAVE").decode()
                    status, raw = q("/v1/dexter-chat/transcribe", {"audio_wav_b64": wav})
                    self.assertEqual(status, 200, raw)
                    self.assertEqual(json.loads(raw), {"text": "hola mundo"})
                    self.assertNotIn("test-puter-token-xyz", raw)
                    # 2. B111 vision por Puter: 200 con message.content.
                    png1 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42m"
                            "P8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
                    status, raw = q("/v1/vision/screen",
                                    {"image_base64": png1, "mime_type": "image/png",
                                     "question": "Describe lo que se ve."})
                    self.assertEqual(status, 200, raw)
                    obj = json.loads(raw)
                    self.assertEqual(obj["message"]["content"], "Dear Friend,")
                    self.assertNotIn("test-puter-token-xyz", raw)
                    # 3. El mock vio el wire exacto del SDK (auth en cuerpo).
                    self.assertEqual(visto["path"], "/drivers/call")
                    self.assertEqual(visto["content_type"], "text/plain;actually=json")
                    self.assertEqual(len(visto["calls"]), 2)
                    stt, vis = visto["calls"]
                    self.assertEqual((stt["interface"], stt["driver"], stt["method"]),
                                     ("puter-speech2txt", "ai-speech2txt", "transcribe"))
                    self.assertEqual(stt["args"]["provider"], "openai")
                    self.assertTrue(stt["args"]["file"].startswith("data:audio/wav;base64,"))
                    self.assertEqual(stt["auth_token"], "test-puter-token-xyz")
                    self.assertEqual((vis["interface"], vis["driver"], vis["method"]),
                                     ("puter-chat-completion", "ai-chat", "complete"))
                    self.assertEqual(vis["args"]["model"], "gpt-4o")
                    self.assertEqual(vis["auth_token"], "test-puter-token-xyz")
                    # 4. Upstream 429 -> 502 upstream_error (B108 y B111).
                    visto["modo"] = "429"
                    status, raw = q("/v1/dexter-chat/transcribe", {"audio_wav_b64": wav})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["error"], "upstream_error")
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                    status, raw = q("/v1/vision/screen",
                                    {"image_base64": png1, "mime_type": "image/png"})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        finally:
            mock.shutdown()
            mock.server_close()

    def test_75_puter_en_info_sin_claves(self):
        # v65: con PUTER_AUTH_TOKEN y sin OPENAI_API_KEY, /__clon/info
        # refleja el puente; el servidor principal de la suite (sin
        # claves) sigue con PUTER_AUTH_TOKEN en False (test_70).
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        self.assertIn("PUTER_AUTH_TOKEN", obj["claves_configuradas"])
        self.assertFalse(obj["claves_configuradas"]["PUTER_AUTH_TOKEN"])

'''
t = rep(t, 'if __name__ == "__main__":', new_tests + 'if __name__ == "__main__":')
tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v64", "endpoints-estado.json v65")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v64",
        "# Clon del backend de Dexter Copilot — v65")
v65_sec = """## v65 — 2026-12-07

Puente Puter verificado en vivo y cableado (G-06/G-07 cerrados con el puente): B108 STT y B111 vision usan PUTER_AUTH_TOKEN (POST /drivers/call, stdlib) cuando no hay OPENAI_API_KEY; sin ninguna de las dos, 501_sin_clave. El endpoint OpenAI-compatible de Puter da 402 subscription_required para todos los modelos (incluidos los $0/M), así que no se usa. STT openai (gpt-4o-transcribe) con transcripción exacta en vivo (MP3 y WAV); visión gpt-4o con respuesta exacta en vivo ("Dear Friend,"); Flint $0 no admite imagen (400); realtime Puter no expuesto en el SDK 2.6.5. Sesión 3.5.4 vs v64 (DUR=195): gaps 18,897/18,831 s, silencio ≥189 s 41a vez consecutiva, device_id CAMBIA a 5154008e 1a pasada en (b) (reinicio VM 07:42:14 UTC, /etc/machine-id regenerado; causa VERIFICADA 3a vez, derivación exacta pendiente), 2a absoluta (a) +25,291 s POR DEBAJO de la banda por 0,049 s (1a (a) por debajo; decisión v24: solo observación); (b) +27,421 s en banda. Feed + Clerk 49a ventana: 3.5.4, JWKS 50a ventana sin rotación, X-Clerk-Cell ausente 28a vez, K07 normalizado byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 127/127, router 308/308. OpenAI/xAI siguen sin llegar; Clerk sin rotación.

"""
d = rep(d, "## v64 — 2026-12-07\n", v65_sec + "## v64 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v65 APLICADO")
