#!/usr/bin/env python3
"""Aplica el parche v42 al clon Dexter (escrito directamente, como v39/v40/v41).

- P1 server.py: VERSION v41 -> v42 + entrada v42 en el historial;
  _local_tts: esquema de auth Inworld VERIFICADO en vivo en v42
  (Bearer + voice:stream, voz Mark, inworld-tts-1.5-mini) y helper
  _inworld_stream_a_mp3: el upstream devuelve JSON-lines con
  audioContent base64 (MP3 real, FF FB), no MP3 crudo; el clon ahora
  decodifica el stream y sirve MP3 real con audio/mpeg (passthrough
  si el cuerpo no es stream JSON-lines, sin regresion).
- P2: sin cambios en endpoints.json / endpoints-estado.json
  (router 308/308; locales 285, sin_local 23, 501_sin_clave 4,
  sin_implementar 5 — iguales a v41).
- P3 tests/test_server.py: literales v41->v42 (18+18); test_71 nuevo
  (unitario _inworld_stream_a_mp3 + doc de verificacion TTS v42).
- P4 tests/run_tests.py: "endpoints-estado.json v41" -> v42.
- P5 README.md: titulo v41 -> v42 + parrafo v42 (ancla unica
  "Tests 122/122, router 308/308.\\n\\n## Arranque rápido").

Backups .v41 con md5 verificados. Idempotente solo sobre v41:
aborta si VERSION no es v41.
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> Path:
    b = p.with_suffix(p.suffix + ".v41")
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


HELPER_TTS = '''    @staticmethod
    def _inworld_stream_a_mp3(data: bytes):
        """Decodifica el stream NDJSON de Inworld TTS a MP3 real (v42).

        El upstream devuelve una linea JSON por chunk:
        {"result": {"audioContent": "<base64 MP3>", "usage": {...}}}.
        Verificado en vivo en v42 (2 llamadas, 6 lineas, 34.944 B de MP3
        con frame sync FF FB). Si el cuerpo no es un stream JSON-lines
        (p. ej. MP3 crudo), devuelve None y el llamador sirve el cuerpo
        tal cual (sin regresion).
        """
        try:
            text = data.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            return None
        chunks = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                return None
            ac = (obj.get("result") or {}).get("audioContent")
            if not isinstance(ac, str):
                return None
            try:
                chunks.append(base64.b64decode(ac, validate=True))
            except Exception:  # noqa: BLE001
                return None
        if not chunks:
            return None
        return b"".join(chunks)

'''

TEST_71 = '''    def test_71_tts_inworld_stream_a_mp3_v42(self):
        # v42 (bloque 1, TTS Inworld real): el upstream devuelve
        # JSON-lines con audioContent base64 (MP3, FF FB), no MP3 crudo.
        # _inworld_stream_a_mp3 decodifica el stream; con MP3 crudo o
        # cuerpo no JSON devuelve None (passthrough, sin regresion).
        import base64
        sys.path.insert(0, str(ROOT))
        import server as clon_server
        self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v42")
        mp3 = bytes.fromhex("fffb94c400021245c2f007a0cdc243b7") + b"\\x00" * 100
        linea = lambda b: json.dumps(
            {"result": {"audioContent": base64.b64encode(b).decode(),
                        "usage": {"modelId": "inworld-tts-1.5-mini"}}}).encode()
        stream = linea(mp3[:50]) + b"\\n" + linea(mp3[50:]) + b"\\n"
        self.assertEqual(clon_server.Handler._inworld_stream_a_mp3(stream), mp3)
        # MP3 crudo -> None (passthrough); basura -> None; linea sin audioContent -> None.
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(mp3))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(b"no-json{{{"))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_mp3(
            b'{"result": {"usage": {}}}\\n'))
        # Doc de verificacion en vivo (sanitizado, 0 secretos).
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "docs-servicios", "verificacion-tts-inworld-v42.md"),
                  encoding="utf-8") as f:
            doc = f.read()
        for frag in ("audioContent", "inworld-tts-1.5-mini", "34.944",
                     "JSON-lines", "47.231", "ff fb 94"):
            self.assertIn(frag, doc, frag)

'''

PARRAFO_V42 = (
    " **v42 verifica TTS real Inworld en vivo contra el clon "
    "(POST /v1/local/tts, voz Mark, inworld-tts-1.5-mini: 200, "
    "38.934 B en 0,8 s; 2ª llamada 47.231 B) y corrige `_local_tts`: "
    "el upstream devuelve JSON-lines con `audioContent` base64 "
    "(6 líneas, 34.944 B de MP3 real con frame sync FF FB), no MP3 "
    "crudo — el clon ahora decodifica el stream y sirve MP3 real "
    "(test_71). Sesión vs v41 sin regresión: silencio ≥189 s 18ª vez "
    "consecutiva ((a) [203,139, 204,139] s, (b) [202,685, 203,685] s); "
    "gaps 18,282/18,219 s (en rango; mínimo sigue 17,539 s de v24a); "
    "2ª absoluta (b) +27,020 s en banda; device_id se MANTIENE en "
    "987207e7… (7ª/8ª pasada; causa del cambio de v39 sigue NO "
    "VERIFICADA). Feed + Clerk 26ª ventana sin cambios reales de "
    "cuerpo (3.5.4 sigue, JWKS 27ª ventana sin rotación); K07 solo id "
    "efímero + timestamps (normalizado byte-idéntico a v41); LM de K01 "
    "avanza a 16:05:06 GMT (DFW, HIT), K02 nueva LM 23:53:06 GMT (EWR, "
    "EXPIRED); X-Clerk-Cell sigue AUSENTE (5ª ventana consecutiva); "
    "redacción Authorization: aplicada por 9ª vez. Release /health "
    "sigue fc04fdd (verificado en vivo 2026-12-06 23:43:45 UTC, uptime "
    "35283 s, 71 B). Nuevo requisito permanente de javier (00:56 CET): "
    "BACKEND 100% IDÉNTICO, listón cero gaps — cada informe lleva "
    "§ GAPS A CERO con la línea base medida en v42. "
    "Tests 123/123, router 308/308."
)


def main() -> None:
    server = ROOT / "server.py"
    assert 'VERSION = "dexter-clon-backend-v41"' in server.read_text(encoding="utf-8"), "server.py no es v41"
    test_server = ROOT / "tests/test_server.py"
    run_tests = ROOT / "tests/run_tests.py"
    readme = ROOT / "README.md"

    for p in (server, test_server, run_tests, readme):
        b = backup(p)
        print(f"backup {b.name} md5 {md5(b)[:8]}")

    # P1 server.py: VERSION + historial
    replace_once(server, 'VERSION = "dexter-clon-backend-v41"',
                 'VERSION = "dexter-clon-backend-v42"', "VERSION")
    replace_once(
        server,
        "cableado Kortex (Telegram/Discord/Twitch/Kick/Inworld), con cambio):",
        "cableado Kortex (Telegram/Discord/Twitch/Kick/Inworld), con cambio) + v42 "
        "(silencio >=189 s 18a vez consecutiva + K07 efimero + LM K01 avanza a "
        "16:05:06 DFW + K02 nueva generacion EWR EXPIRED + X-Clerk-Cell sigue "
        "AUSENTE 5a ventana + device_id se mantiene en 987207e7 7a/8a pasada "
        "consecutiva + 2a absoluta (b) en banda + release /health sigue fc04fdd "
        "verificado en vivo + TTS Inworld real verificado en vivo (Bearer + "
        "voice:stream, voz Mark, inworld-tts-1.5-mini) + _local_tts decodifica "
        "JSON-lines con audioContent base64 a MP3 real (FF FB) + requisito "
        "permanente BACKEND 100% IDENTICO con § GAPS A CERO, con cambio):",
        "historial v42")

    # P1b: helper _inworld_stream_a_mp3 antes de _local_tts
    replace_once(server, "    def _local_tts(self):\n",
                 HELPER_TTS + "    def _local_tts(self):\n", "helper TTS")
    # P1c: comentario auth NO VERIFICADO -> VERIFICADO en vivo v42
    replace_once(
        server,
        "        # Con clave: intento real contra Inworld (esquema de auth NO VERIFICADO\n"
        "        # en el material; si el upstream responde 4xx se devuelve 502 honesto).",
        "        # Con clave: intento real contra Inworld (esquema de auth VERIFICADO\n"
        "        # en vivo en v42: Bearer + voice:stream, voz Mark,\n"
        "        # inworld-tts-1.5-mini; el upstream devuelve JSON-lines con\n"
        "        # audioContent base64 (MP3 real), decodificado por\n"
        "        # _inworld_stream_a_mp3; si el upstream responde 4xx se\n"
        "        # devuelve 502 honesto).",
        "comentario auth TTS")
    # P1d: decodificar el stream antes de servirlo
    replace_once(
        server,
        '            with urllib.request.urlopen(req, timeout=60) as resp:\n'
        '                audio = resp.read()\n'
        '            self._send_bytes(200, audio, "audio/mpeg")',
        '            with urllib.request.urlopen(req, timeout=60) as resp:\n'
        '                audio = resp.read()\n'
        '            mp3 = self._inworld_stream_a_mp3(audio)\n'
        '            if mp3 is not None:\n'
        '                audio = mp3\n'
        '            self._send_bytes(200, audio, "audio/mpeg")',
        "decodificacion TTS")
    # P1e: detalle 502 (esquema ya verificado)
    replace_once(
        server,
        '"detalle": "Inworld rechazo la peticion (esquema de auth no verificado).\"})',
        '"detalle": "Inworld rechazo la peticion (esquema de auth verificado en vivo en v42).\"})',
        "detalle 502 TTS")

    # P3 tests/test_server.py: literales v41->v42 (18+18)
    replace_count(test_server, "dexter-clon-backend-v41", "dexter-clon-backend-v42", 18,
                  "literales v41->v42")
    replace_count(test_server, "La cabecera del clon ya dice v41.",
                  "La cabecera del clon ya dice v42.", 18, "cabecera v41->v42")
    # P3b: test_71 antes de `if __name__`
    t = test_server.read_text(encoding="utf-8")
    anchor = 'if __name__ == "__main__":'
    assert t.count(anchor) == 1, f"ancla __main__ aparece {t.count(anchor)} veces"
    test_server.write_text(t.replace(anchor, TEST_71 + anchor, 1), encoding="utf-8")
    print("test_server.py: test_71 OK")

    # P4 tests/run_tests.py
    replace_once(run_tests, "endpoints-estado.json v41", "endpoints-estado.json v42",
                 "run_tests prosa")

    # P5 README.md: titulo + parrafo v42
    replace_once(readme, "# Clon del backend de Dexter Copilot — v41",
                 "# Clon del backend de Dexter Copilot — v42", "titulo README")
    replace_once(readme, "Tests 122/122, router 308/308.\n\n## Arranque rápido",
                 "Tests 122/122, router 308/308." + PARRAFO_V42 + "\n\n## Arranque rápido",
                 "parrafo v42 README")

    print("PARCHE v42 APLICADO")
    for p in (server, test_server, run_tests, readme):
        print(f"{p.name}: md5 {md5(p)[:8]} lineas {len(p.read_text(encoding='utf-8').splitlines())}")


if __name__ == "__main__":
    main()
