#!/usr/bin/env python3
"""Parche v43 del clon Dexter (escrito directamente, no derivado del
generador de v38: alcance mediano, script reproducible y autonomo).

Cambios:
  P1 server.py: VERSION v42->v43 + entrada v43 en el historial;
    SENTRY_401_BODY (401 Sentry exacto, 99 B, sha e4ac73bd...);
    exencion de la puerta X-API-Key para el ingest Sentry + handler
    T01/T02 con chequeo de DSN (sin DSN -> 401 exacto, con DSN ->
    200 {} y almacenamiento); /prod/latest-linux.yml sirve el cuerpo
    R2 404 (27.150 B, sha 62c1c0b2...); correccion del comentario de
    la puerta B91 (401 37 B, no 0 B) + nota v43; _local_tts envia
    audioConfig LINEAR16/48000 como el cliente real (aoe) y etiqueta
    por magic bytes (G-22); _inworld_stream_a_mp3 ->
    _inworld_stream_a_audio + _audio_content_type.
  P2: sin cambios en endpoints.json / endpoints-estado.json
    (router 308; locales 285, sin_local 23; inferido 143,
    observado 165 — iguales a v42).
  P3 tests/test_server.py: literales v42->v43 (19) + comentarios
    "ya dice v42"->v43 (18); test_17 comentario v43 (B91 vivo 4/4);
    test_20: caso sin DSN -> 401 Sentry exacto + envelope
    multilinea con DSN -> 200; test_41: /prod y /updater
    latest-linux.yml con cuerpo R2 exacto; test_71 renombrado a
    _a_audio + caso WAV; test_72 nuevo (_audio_content_type).
  P4 tests/run_tests.py: prosa "endpoints-estado.json v42"->v43.
  P5 README.md: titulo v42->v43 + parrafo v43.
  P6 replay-v11/replay.py: correccion documentada del cuerpo real
    B91/B91a (0 B almacenado -> 37 B verificado en vivo 4/4) +
    ajuste de bytes_real/sha_real en la fila.

Backups .v42 con md5 verificados antes de aplicar. Todas las
sustituciones verifican su conteo con str.count() ANTES de aplicar
(leccion v41: grep -c cuenta lineas, no ocurrencias).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKUP_SUFFIX = ".v42"

FILES = ["server.py", "tests/test_server.py", "tests/run_tests.py",
         "README.md", "replay-v11/replay.py"]


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main() -> None:
    # --- backups ---
    for rel in FILES:
        p = ROOT / rel
        b = Path(str(p) + BACKUP_SUFFIX)
        shutil.copyfile(p, b)
        assert md5(p) == md5(b), f"backup corrupto: {rel}"
        print(f"backup {rel} -> {b.name} md5 {md5(p)[:8]}")

    # --- sustituciones (ruta, viejo, nuevo, count) ---
    S = []
    # P1 server.py
    S.append(("server.py", 'VERSION = "dexter-clon-backend-v42"',
              'VERSION = "dexter-clon-backend-v43"', 1))
    S.append(("server.py",
              "+ requisito permanente BACKEND 100% IDENTICO con § GAPS A CERO, con cambio):",
              "+ requisito permanente BACKEND 100% IDENTICO con § GAPS A CERO, con cambio) + v43 "
              "(B91/B91a: el vivo devuelve 401 37 B INVALID_TICKET en 4/4 formas — el 0 B del "
              "sondeo era artefacto, el clon ya era correcto + correccion del replay; T01: 401 "
              "Sentry exacto 99 B sin DSN + exencion de la puerta X-API-Key; "
              "/prod/latest-linux.yml sirve el cuerpo R2 404 (27.150 B, sha 62c1c0b2...); "
              "_local_tts envia audioConfig LINEAR16/48000 como el cliente real (aoe) y etiqueta "
              "por magic bytes — G-22 cerrado: el formato depende de audioConfig, no de la voz "
              "(Mark sin audioConfig MP3, Mark/Omar con audioConfig WAV); silencio ≥189 s 19a vez "
              "consecutiva + device_id se mantiene en 987207e7 9a/10a pasada consecutiva + "
              "2a absoluta (b) +25,562 s en banda + release /health sigue fc04fdd verificado en "
              "vivo, con cambio):", 1))
    S.append(("server.py",
              '''    "r2-404.html: sha256 no coincide con el cuerpo observado (U01b)"''',
              '''    "r2-404.html: sha256 no coincide con el cuerpo observado (U01b)"

# ---- cuerpo 401 exacto del ingest Sentry (T01/T02) --------------------
# OBSERVADO (sin-sondeo-v18, T02-sentry.curl-body): sin DSN valido el
# ingest responde 401 con este cuerpo (99 B, sha256 e4ac73bd...).
# Con DSN valido responde 200 "{}" (trafico v3, flows.json idx 50).
SENTRY_401_BODY = b'{"detail":"bad envelope authentication header","causes":["missing field `dsn` at line 1 column 2"]}'
assert len(SENTRY_401_BODY) == 99, \\
    f"SENTRY_401_BODY debe medir 99 B, mide {len(SENTRY_401_BODY)}"
assert hashlib.sha256(SENTRY_401_BODY).hexdigest() == \\
    "e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b", \\
    "SENTRY_401_BODY: sha256 no coincide con el cuerpo observado (T02)"''', 1))
    S.append(("server.py",
              """        # (EventSource no puede enviar cabeceras propias) y el real
        # devolvio 401 0 B (ticket malo) y 400 234 B (sin ticket), no
        # MISSING_API_KEY; el ticket de la query es la auth del SSE.""",
              """        # (EventSource no puede enviar cabeceras propias) y el real
        # devolvio 401 37 B {"ok":false,"error":"INVALID_TICKET"}
        # (ticket malo) y 400 234 B (sin ticket), no MISSING_API_KEY;
        # el ticket de la query es la auth del SSE. CORREGIDO v43:
        # el "401 0 B" era un artefacto del sondeo SSE (probe-b91-v43.py:
        # el vivo devuelve 37 B en 4/4 formas, sha ed808a9e... == clon).""", 1))
    S.append(("server.py",
              '''                or _p in ("/discord/oauth/callback", "/auth/twitch/callback")  # v41: el proveedor redirige un navegador, sin X-API-Key''',
              '''                or _p in ("/discord/oauth/callback", "/auth/twitch/callback")  # v41: el proveedor redirige un navegador, sin X-API-Key
                or _p == "/api/4512100240130048/envelope"  # v43: el ingest Sentry es OTRO host sin puerta X-API-Key; el 401 exacto lo sirve el handler T01/T02''', 1))
    S.append(("server.py",
              """                # §1.4; Server: cloudflare, no-cache). /prod/latest-linux.yml
                # sigue 404 (el real 404: no hay nada para Linux en el feed).""",
              """                # §1.4; Server: cloudflare, no-cache). /prod/latest-linux.yml
                # es 404 con la pagina R2 (ver el elif siguiente, v43).""", 1))
    S.append(("server.py",
              '''                self._send_bytes(200, _body, "application/yaml",
                                 extra=[("Cache-Control", "no-cache"),
                                        ("ETag", _etag),
                                        ("Last-Modified", _lm)],
                                 api_headers=False)
            elif path in ("/updater/renderer/manifest.json",''',
              '''                self._send_bytes(200, _body, "application/yaml",
                                 extra=[("Cache-Control", "no-cache"),
                                        ("ETag", _etag),
                                        ("Last-Modified", _lm)],
                                 api_headers=False)
            elif path == "/prod/latest-linux.yml" and self.command == "GET":
                # OBSERVADO (feed v42/v43, U01-latest-linux-yml): R2
                # devuelve 404 con su pagina HTML generica (27.150 B,
                # sha 62c1c0b2...), sin x-* ni RL. Sin Cache-Control ni
                # ETag en el real (solo Date, Content-Type, CF-RAY,
                # Server, Content-Length).
                self._send_bytes(404, R2_404_HTML_BYTES, "text/html",
                                 api_headers=False)
            elif path in ("/updater/renderer/manifest.json",''', 1))
    S.append(("server.py",
              '''        if eid in ("T01", "T02"):  # Sentry envelope (intake local)
            raw = self._read_body()
            with DB_LOCK:
                DB.execute("INSERT INTO eventos_telemetria(fuente, cuerpo) VALUES(?,?)",
                           ("sentry", raw[:1000000].decode("utf-8", "replace")))
                DB.commit()
            # OBSERVADO (v18, sin-sondeo-v18.md §2): el ingest real
            # responde 200 con cuerpo "{}" (2 B; trafico v3, flows.json
            # idx 50 + respuestas/0049-resp.bin, sha 44136fa3...). El
            # cliente lo ignora (fire-and-forget); el envelope queda
            # almacenado en eventos_telemetria como antes.
            self._send_json(200, {})
            return''',
              '''        if eid in ("T01", "T02"):  # Sentry envelope (intake local)
            raw = self._read_body()
            # OBSERVADO (v18, sin-sondeo-v18.md §2): el ingest real
            # responde 200 con cuerpo "{}" (2 B; trafico v3, flows.json
            # idx 50 + respuestas/0049-resp.bin, sha 44136fa3...) cuando
            # el envelope lleva DSN valido. Sin DSN responde 401 con
            # el cuerpo Sentry exacto (99 B, sha e4ac73bd...;
            # sin-sondeo-v18/T02-sentry.curl-body). v43: el DSN se lee
            # de la primera linea del envelope (cabecera JSON); sin
            # DSN no se almacena nada (el real lo rechaza).
            _dsn_ok = False
            try:
                _primera = raw.split(b"\\n", 1)[0].strip()
                _cab = json.loads(_primera) if _primera else None
                _dsn_ok = isinstance(_cab, dict) and bool(_cab.get("dsn"))
            except Exception:  # noqa: BLE001
                _dsn_ok = False
            if not _dsn_ok:
                self._send_bytes(401, SENTRY_401_BODY, "application/json",
                                 api_headers=False)
                return
            with DB_LOCK:
                DB.execute("INSERT INTO eventos_telemetria(fuente, cuerpo) VALUES(?,?)",
                           ("sentry", raw[:1000000].decode("utf-8", "replace")))
                DB.commit()
            # El cliente lo ignora (fire-and-forget); el envelope queda
            # almacenado en eventos_telemetria como antes.
            self._send_json(200, {})
            return''', 1))
    S.append(("server.py",
              '''            # OBSERVADO (B91a, v37 captura Pro): 401, 37 B con cuerpo
            # real {"ok":false,"error":"INVALID_TICKET"}.''',
              '''            # OBSERVADO (B91a, v37 captura Pro): 401, 37 B con cuerpo
            # real {"ok":false,"error":"INVALID_TICKET"}. CONFIRMADO
            # v43 en vivo (probe-b91-v43.py): el vivo devuelve 37 B
            # en 4/4 formas (con/sin X-API-Key, Accept sse/json,
            # ticket test y 22 ceros), sha ed808a9e... == clon; el
            # "401 0 B" del sondeo era un artefacto de lectura.''', 1))
    S.append(("server.py",
              '''    def _inworld_stream_a_mp3(data: bytes):
        """Decodifica el stream NDJSON de Inworld TTS a MP3 real (v42).

        El upstream devuelve una linea JSON por chunk:
        {"result": {"audioContent": "<base64 MP3>", "usage": {...}}}.
        Verificado en vivo en v42 (2 llamadas, 6 lineas, 34.944 B de MP3
        con frame sync FF FB). Si el cuerpo no es un stream JSON-lines
        (p. ej. MP3 crudo), devuelve None y el llamador sirve el cuerpo
        tal cual (sin regresion).
        """''',
              '''    def _inworld_stream_a_audio(data: bytes):
        """Decodifica el stream NDJSON de Inworld TTS a audio crudo (v42/v43).

        El upstream devuelve una linea JSON por chunk:
        {"result": {"audioContent": "<base64>", "usage": {...}}}.
        El formato del audio depende de audioConfig (v43, G-22):
        sin audioConfig el upstream sirve MP3 (FF FB, verificado en
        vivo en v42: 2 llamadas, 6 lineas, 34.944 B); con audioConfig
        LINEAR16 sirve WAV (RIFF, verificado en vivo en v43:
        Mark 224.860 B y Omar 213.340 B). Si el cuerpo no es un
        stream JSON-lines (p. ej. MP3 crudo), devuelve None y el
        llamador sirve el cuerpo tal cual (sin regresion).
        """''', 1))
    S.append(("server.py",
              '''        if not chunks:
            return None
        return b"".join(chunks)

    def _local_tts(self):''',
              '''        if not chunks:
            return None
        return b"".join(chunks)

    @staticmethod
    def _audio_content_type(data: bytes):
        """Tipo MIME por magic bytes (v43, G-22): RIFF -> audio/wav,
        frame MP3 / ID3 -> audio/mpeg; resto -> audio/mpeg."""
        if data[:4] == b"RIFF":
            return "audio/wav"
        return "audio/mpeg"

    def _local_tts(self):''', 1))
    S.append(("server.py",
              '''        # Con clave: intento real contra Inworld (esquema de auth VERIFICADO
        # en vivo en v42: Bearer + voice:stream, voz Mark,
        # inworld-tts-1.5-mini; el upstream devuelve JSON-lines con
        # audioContent base64 (MP3 real), decodificado por
        # _inworld_stream_a_mp3; si el upstream responde 4xx se
        # devuelve 502 honesto).''',
              '''        # Con clave: intento real contra Inworld (esquema de auth VERIFICADO
        # en vivo en v42: Bearer + voice:stream, voz Mark,
        # inworld-tts-1.5-mini; el upstream devuelve JSON-lines con
        # audioContent base64, decodificado por
        # _inworld_stream_a_audio; si el upstream responde 4xx se
        # devuelve 502 honesto). v43 (G-22): se envia audioConfig
        # LINEAR16/48000 como el cliente real (aoe()) y la respuesta
        # se etiqueta por magic bytes (RIFF -> audio/wav, MP3 ->
        # audio/mpeg); sin audioConfig el upstream sirve MP3.''', 1))
    S.append(("server.py",
              '''            data=json.dumps({"text": text, "voiceId": "Mark",
                             "modelId": "inworld-tts-1.5-mini"}).encode(),''',
              '''            data=json.dumps({"text": text, "voiceId": "Mark",
                             "modelId": "inworld-tts-1.5-mini",
                             "audioConfig": {"audioEncoding": "LINEAR16",
                                             "sampleRateHertz": 48000,
                                             "temperature": 0.7,
                                             "speakingRate": 1}}).encode(),''', 1))
    S.append(("server.py",
              '''            mp3 = self._inworld_stream_a_mp3(audio)
            if mp3 is not None:
                audio = mp3
            self._send_bytes(200, audio, "audio/mpeg")''',
              '''            decodificado = self._inworld_stream_a_audio(audio)
            if decodificado is not None:
                audio = decodificado
            self._send_bytes(200, audio,
                             self._audio_content_type(audio))''', 1))
    # P3 tests/test_server.py
    S.append(("tests/test_server.py", "dexter-clon-backend-v42",
              "dexter-clon-backend-v43", 19))
    S.append(("tests/test_server.py", "ya dice v42.", "ya dice v43.", 18))
    S.append(("tests/test_server.py",
              "        # Ticket inexistente -> 401, 37 B con cuerpo real (B91a, v37).",
              "        # Ticket inexistente -> 401, 37 B con cuerpo real (B91a, v37;\n"
              "        # CONFIRMADO v43 en vivo: probe-b91-v43.py, 4/4 formas,\n"
              "        # sha ed808a9e... == clon; el \"401 0 B\" del sondeo era\n"
              "        # un artefacto de lectura, no un gap del clon).", 1))
    S.append(("tests/test_server.py",
              '''    def test_20_telemetria_intake(self):
        # v18 (sin-sondeo-v18.md §2, P-T02): el ingest real responde
        # 200 con cuerpo "{}" (2 B; trafico v3, flows.json idx 50 +
        # respuestas/0049-resp.bin). El envelope sigue almacenandose
        # en eventos_telemetria (observabilidad local, no en el cable).
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/", b'{"dsn":"test"}',
            {"Content-Type": "application/x-sentry-envelope"})
        self.assertEqual(status, 200)
        self.assertEqual(raw, b"{}")''',
              '''    def test_20_telemetria_intake(self):
        # v18 (sin-sondeo-v18.md §2, P-T02): el ingest real responde
        # 200 con cuerpo "{}" (2 B; trafico v3, flows.json idx 50 +
        # respuestas/0049-resp.bin) con DSN valido. Sin DSN responde
        # 401 con el cuerpo Sentry exacto (99 B, sha e4ac73bd...;
        # sin-sondeo-v18/T02-sentry.curl-body). v43: el DSN se lee de
        # la primera linea del envelope; sin DSN no se almacena nada.
        # El envelope sigue almacenandose en eventos_telemetria
        # (observabilidad local, no en el cable) solo con DSN.
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/", b'{"dsn":"test"}',
            {"Content-Type": "application/x-sentry-envelope"})
        self.assertEqual(status, 200)
        self.assertEqual(raw, b"{}")
        # Envelope multilinea real (cabecera con DSN + items) -> 200.
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/",
            b'{"dsn":"test"}\\n{"type":"event"}\\n{}',
            {"Content-Type": "application/x-sentry-envelope"})
        self.assertEqual(status, 200)
        self.assertEqual(raw, b"{}")
        # Sin DSN (cuerpo {} como el replay) -> 401 Sentry exacto,
        # tambien SIN X-API-Key (la ruta es exenta de la puerta: el
        # ingest es otro host). No se almacena nada.
        conn = sqlite3.connect(str(self.db_path))
        n_antes = conn.execute(
            "SELECT COUNT(*) FROM eventos_telemetria WHERE fuente='sentry'").fetchone()[0]
        conn.close()
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/", b"{}",
            {"Content-Type": "application/x-sentry-envelope"},
            con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw), 99)
        self.assertEqual(
            raw,
            b'{"detail":"bad envelope authentication header",'
            b'"causes":["missing field `dsn` at line 1 column 2"]}')
        import hashlib
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b")
        conn = sqlite3.connect(str(self.db_path))
        n_despues = conn.execute(
            "SELECT COUNT(*) FROM eventos_telemetria WHERE fuente='sentry'").fetchone()[0]
        conn.close()
        self.assertEqual(n_despues, n_antes)''', 1))
    S.append(("tests/test_server.py",
              '''        # latest-linux.yml sigue 404 (el real 404: no hay nada para
        # Linux en el feed).''',
              '''        # latest-linux.yml es 404 con el cuerpo R2 (v43, G-21:
        # no hay nada para Linux en el feed, R2 sirve su 404 HTML).''', 1))
    S.append(("tests/test_server.py",
              '''        # Linux: 404 en el real y en el clon.
        status, _, _ = get("/prod/latest-linux.yml")
        self.assertEqual(status, 404)
        status, _, _ = get("/updater/latest-linux.yml")
        self.assertEqual(status, 404)''',
              '''        # Linux: 404 en el real y en el clon, con el cuerpo R2 exacto
        # (v43, G-21): pagina HTML generica de Cloudflare, 27.150 B,
        # sha 62c1c0b2..., text/html, sin x-*.
        for _ruta_linux in ("/prod/latest-linux.yml",
                            "/updater/latest-linux.yml"):
            status, h, raw_linux = get(_ruta_linux)
            self.assertEqual(status, 404, _ruta_linux)
            self.assertEqual(len(raw_linux), 27150, _ruta_linux)
            self.assertEqual(
                hashlib.sha256(raw_linux).hexdigest(),
                "62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619",
                _ruta_linux)
            self.assertEqual(h.get("Content-Type"), "text/html", _ruta_linux)
            self.assertNotIn("x-api-version", {k.lower() for k in h},
                             _ruta_linux)''', 1))
    S.append(("tests/test_server.py",
              "def test_71_tts_inworld_stream_a_mp3_v42(self):",
              "def test_71_tts_inworld_stream_a_audio_v43(self):", 1))
    # NOTA DE ORDEN: los dos anclajes siguientes usan el nombre viejo
    # (_inworld_stream_a_mp3) porque se verifican contra el texto
    # ORIGINAL y se aplican ANTES del renombre global; si fueran
    # despues, el renombre ya los habria cambiado y el replace seria
    # un no-op silencioso.
    S.append(("tests/test_server.py",
              '''        # v42 (bloque 1, TTS Inworld real): el upstream devuelve
        # JSON-lines con audioContent base64 (MP3, FF FB), no MP3 crudo.
        # _inworld_stream_a_mp3 decodifica el stream; con MP3 crudo o
        # cuerpo no JSON devuelve None (passthrough, sin regresion).''',
              '''        # v42 (bloque 1, TTS Inworld real) + v43 (G-22): el upstream
        # devuelve JSON-lines con audioContent base64, no audio crudo.
        # _inworld_stream_a_audio decodifica el stream (MP3 FF FB sin
        # audioConfig, WAV RIFF con audioConfig LINEAR16); con audio
        # crudo o cuerpo no JSON devuelve None (passthrough).''', 1))
    S.append(("tests/test_server.py",
              '''        # MP3 crudo -> None (passthrough); basura -> None; linea sin audioContent -> None.
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(mp3))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(b"no-json{{{"))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(
            b'{"result": {"usage": {}}}\\n'))''',
              '''        # MP3 crudo -> None (passthrough); basura -> None; linea sin audioContent -> None.
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(mp3))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(b"no-json{{{"))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(
            b'{"result": {"usage": {}}}\\n'))
        # WAV crudo (RIFF) -> None (passthrough); stream JSON-lines
        # con audioContent RIFF (caso v43, G-22: audioConfig LINEAR16)
        # -> WAV decodificado.
        wav = b"RIFF" + bytes(40) + b"WAVE"
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(wav))
        import base64 as _b64
        stream_wav = (b'{"result": {"audioContent": "' +
                      _b64.b64encode(wav) +
                      b'", "usage": {}}}\\n')
        self.assertEqual(
            clon_server.Handler._inworld_stream_a_audio(stream_wav), wav)''', 1))
    S.append(("tests/test_server.py", "_inworld_stream_a_mp3",
              "_inworld_stream_a_audio", 6))
    S.append(("tests/test_server.py",
              '''        for frag in ("audioContent", "inworld-tts-1.5-mini", "34.944",
                     "JSON-lines", "47.231", "ff fb 94"):
            self.assertIn(frag, doc, frag)''',
              '''        for frag in ("audioContent", "inworld-tts-1.5-mini", "34.944",
                     "JSON-lines", "47.231", "ff fb 94"):
            self.assertIn(frag, doc, frag)

    def test_72_audio_content_type_v43(self):
        # v43 (G-22): el tipo MIME se etiqueta por magic bytes.
        # RIFF -> audio/wav; MP3 (FF FB / ID3) y resto -> audio/mpeg.
        sys.path.insert(0, str(ROOT))
        import server as clon_server
        ct = clon_server.Handler._audio_content_type
        self.assertEqual(ct(b"RIFF" + bytes(40)), "audio/wav")
        self.assertEqual(ct(bytes([0xFF, 0xFB]) + bytes(40)), "audio/mpeg")
        self.assertEqual(ct(b"ID3" + bytes(40)), "audio/mpeg")
        self.assertEqual(ct(b""), "audio/mpeg")
        self.assertEqual(ct(b"no-audio"), "audio/mpeg")''', 1))
    S.append(("tests/test_server.py",
              '''                if ep["id"] == "B89":
                    body = {"device_id": "e" * 32}
                elif ep["id"] == "B90":
                    body = {"device_id": "e" * 32}''',
              '''                if ep["id"] == "B89":
                    body = {"device_id": "e" * 32}
                elif ep["id"] == "B90":
                    body = {"device_id": "e" * 32}
                elif ep["id"] in ("T01", "T02"):
                    # v43: el ingest Sentry exige DSN en la primera
                    # linea del envelope; sin DSN responde 401 exacto
                    # (99 B), que el barrido no acepta. Con DSN -> 200.
                    body = {"dsn": "test"}''', 1))
    # P4 tests/run_tests.py
    S.append(("tests/run_tests.py", "endpoints-estado.json v42",
              "endpoints-estado.json v43", 1))
    # P5 README.md
    S.append(("README.md", "# Clon del backend de Dexter Copilot — v42",
              "# Clon del backend de Dexter Copilot — v43", 1))
    S.append(("README.md",
              "Tests 123/123, router 308/308.",
              "Tests 123/123, router 308/308.\n\n"
              "## v43 — 2026-12-07\n\n"
              "G-10/G-11 (B91/B91a) CERRADOS — no eran un gap del clon: el vivo devuelve "
              "401 37 B `{\"ok\":false,\"error\":\"INVALID_TICKET\"}` en 4/4 formas "
              "(probe-b91-v43.py, sha ed808a9e... == clon); el \"401 0 B\" del sondeo era un "
              "artefacto de lectura. G-12 (T01) CERRADO: 401 Sentry exacto 99 B sin DSN "
              "(sha e4ac73bd...), 200 `{}` con DSN, ruta exenta de la puerta X-API-Key. "
              "G-21 CERRADO: `/prod/latest-linux.yml` sirve el cuerpo R2 404 (27.150 B, "
              "sha 62c1c0b2...). G-22 (R03b) CERRADO: el formato TTS depende de audioConfig, "
              "no de la voz — Mark sin audioConfig MP3, Mark/Omar con audioConfig LINEAR16 "
              "WAV; el clon envia audioConfig como el cliente real y etiqueta por magic bytes. "
              "Sesion 3.5.4 vs v42 (DUR=195): gaps 18,577/18,978 s, silencio ≥189 s 19a vez "
              "consecutiva, device_id se mantiene en 987207e7 9a/10a pasada. Feed + Clerk "
              "27a ventana: 3.5.4, JWKS 28a ventana sin rotacion, X-Clerk-Cell ausente 6a vez. "
              "Tests 124/124, router 308/308.", 1))
    # P6 replay-v11/replay.py
    S.append(("replay-v11/replay.py",
              '''def real_body(rec):
    """Devuelve (bytes|None, fuente). Solo acepta sha256 exacto."""
    sha = rec.get("body_sha256")''',
              '''def real_body(rec):
    """Devuelve (bytes|None, fuente). Solo acepta sha256 exacto.

    CORRECCION v43 (B91/B91a): el sondeo guardo 0 B para el 401 del
    real, pero el vivo devuelve 37 B {"ok":false,"error":"INVALID_TICKET"}
    (probe-b91-v43.py, 4/4 formas, sha ed808a9e...). El 0 B era un
    artefacto de lectura del sondeo SSE, no un gap del clon. Los
    ficheros .body del sondeo NO se tocan (material forense); la
    correccion vive aqui, documentada, y la fila ajusta bytes_real
    y sha_real al cuerpo verificado.
    """
    if rec.get("id") in ("B91", "B91a"):
        return (b'{"ok":false,"error":"INVALID_TICKET"}',
                "correccion-v43: vivo verificado 4/4 (probe-b91-v43.py), sha ed808a9e...")
    sha = rec.get("body_sha256")''', 1))
    S.append(("replay-v11/replay.py",
              '''                rbody, rsrc = real_body(rec)
                row["fuente_cuerpo_real"] = rsrc''',
              '''                rbody, rsrc = real_body(rec)
                if isinstance(rsrc, str) and rsrc.startswith("correccion-v43"):
                    row["bytes_real"] = len(rbody)
                    row["sha_real"] = hashlib.sha256(rbody).hexdigest()
                row["fuente_cuerpo_real"] = rsrc''', 1))

    # --- verificacion de conteos (antes de aplicar nada) ---
    textos = {}
    for rel in FILES:
        textos[rel] = (ROOT / rel).read_text(encoding="utf-8")
    for rel, viejo, nuevo, n in S:
        got = textos[rel].count(viejo)
        assert got == n, f"{rel}: conteo {got} != {n} para {viejo[:60]!r}"
    print(f"conteos OK: {len(S)} sustituciones verificadas")

    # --- aplicar ---
    for rel, viejo, nuevo, n in S:
        textos[rel] = textos[rel].replace(viejo, nuevo)
    for rel in FILES:
        (ROOT / rel).write_text(textos[rel], encoding="utf-8")
    print("parche v43 aplicado")

    # --- verificaciones post-parche ---
    srv = textos["server.py"]
    assert 'VERSION = "dexter-clon-backend-v43"' in srv
    assert "SENTRY_401_BODY" in srv and "62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619" in srv
    assert "_inworld_stream_a_audio" in srv and "_inworld_stream_a_mp3" not in srv
    assert "_audio_content_type" in srv and "audioConfig" in srv
    tst = textos["tests/test_server.py"]
    assert "dexter-clon-backend-v42" not in tst
    assert "test_72_audio_content_type_v43" in tst
    assert "_inworld_stream_a_mp3" not in tst
    print("verificaciones post-parche OK")


if __name__ == "__main__":
    main()
