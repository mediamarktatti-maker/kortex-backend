#!/usr/bin/env python3
"""Aplica el parche v76 al clon Dexter (v75 -> v76).

Cambios:
  P1 server.py VERSION v75->v76 + entrada v76 en el historial.
     BLOQUE 1 (cableado con claves de proveedor, llegaron en v75):
     origen OpenAI sobreescribible DEXTER_CLON_OPENAI_API_ORIGIN
     (defecto https://api.openai.com) usado por B108 STT
     (_multipart_transcribe), B97 (transcription_sessions), B109
     purpose transcri (transcription_sessions) y realtime sessions, y
     B111 (chat/completions). La URL xAI ya era sobreescribible
     (DEXTER_CLON_XAI_CLIENT_SECRETS_URL, v6). Sin cambio de
     comportamiento por defecto: con las claves reales la medicion en
     vivo sigue BLOQUEADA por creditos (OpenAI 429
     insufficient_quota; xAI 403 permission-denied, medido en v75);
     el clon propaga esos errores como 502 upstream_error (test_78/
     test_79 nuevos). G-06/G-07 siguen cerrados por el puente Puter;
     el realtime por Puter sigue NO APTO por plan de pago (v66).
  P2 tests/test_server.py: test_71 VERSION v76; 18 literales de
     cabecera v75->v76 + 18 comentarios "ya dice v75."->v76 (mismo
     bump que v64-v75: aplicar en el MISMO paso que el parche,
     leccion v65); test_78/test_79 NUEVOS (matriz sin-creditos
     OpenAI 429 / xAI 403 via mock local).
  P3 tests/run_tests.py prosa v75->v76.
  P4 README.md titulo v76 + seccion v76.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v75
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v75 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v75")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v75"',
        'VERSION = "dexter-clon-backend-v76"')

# P1b historial: anadir la entrada v76 al final de la linea 610 (ancla unica v75)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 19,047/18,568 s, silencio ≥189 s 51a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v75: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v76_hist = (" + v76 (cableado realtime con las claves de proveedor "
            "(llegaron en v75): B108 STT gpt-4o-transcribe real, B111 "
            "vision real, B97 realtime OpenAI y B109 realtime xAI por "
            "origen sobreescribible DEXTER_CLON_OPENAI_API_ORIGIN "
            "(defecto https://api.openai.com; la URL xAI ya era "
            "sobreescribible desde v6); medicion en vivo BLOQUEADA por "
            "creditos (OpenAI sin creditos: 429 insufficient_quota; xAI "
            "equipo sin creditos ni licencias: 403 permission-denied, "
            "medido en v75) — test_78/test_79 nuevos pinnan el 502 "
            "upstream_error con status_upstream 429/403; G-06/G-07 siguen "
            "cerrados por el puente Puter; realtime Puter sigue NO APTO "
            "por plan de pago (medido en v66); "
            "sesion 3.5.4 vs v75, DUR=195: gaps 18,820/18,904 s, "
            "silencio ≥189 s 52a vez consecutiva, device_id SE MANTIENE "
            "en e4c16dfd 13a/14a pasada (sin reinicio nuevo en v76; "
            "derivacion exacta pendiente), 2a absoluta (a) "
            "+26,594 s en banda (a 1,254 s del borde inferior); (b) "
            "+26,310 s EN BANDA (a 0,970 s del borde inferior — vuelve a "
            "la banda tras caer por debajo por 0,053 s en v75b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 60a ventana: 3.5.4, JWKS 61a ventana sin "
            "rotacion, X-Clerk-Cell ausente 39a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 16:53:06 GMT Dec 6 "
            "IAD HIT con Age 92015 (34 lineas), K02 nueva generacion "
            "13:22:06 GMT IAD EXPIRED sin Age (34 lineas), K03 23 lineas; "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "con cambio)")
lines[i] = lines[i].rstrip()[:-1] + v76_hist + ":"
s = "\n".join(lines)

# P1c origen OpenAI sobreescribible (solo tests con mock local; por
# defecto el host real). Se define junto a PUTER_API_ORIGIN.
s = rep(s,
        'PUTER_CHAT_MODEL_VISION = "gpt-4o"  # el real usa gpt-4o (vision)',
        'PUTER_CHAT_MODEL_VISION = "gpt-4o"  # el real usa gpt-4o (vision)\n'
        '# v76 (Bloque 1): origen OpenAI sobreescribible solo para tests\n'
        '# con mock local (DEXTER_CLON_OPENAI_API_ORIGIN). Por defecto el\n'
        '# host real; con OPENAI_API_KEY el clon llama a api.openai.com\n'
        '# y propaga sus errores (429 sin creditos, medido en v75) como\n'
        '# 502 upstream_error (test_78). La URL xAI ya era sobreescribible\n'
        '# (DEXTER_CLON_XAI_CLIENT_SECRETS_URL, v6; test_79).\n'
        'OPENAI_API_ORIGIN = os.environ.get(\n'
        '    "DEXTER_CLON_OPENAI_API_ORIGIN", "https://api.openai.com")')
# P1d B108 STT
s = rep(s, '"https://api.openai.com/v1/audio/transcriptions"',
        'OPENAI_API_ORIGIN + "/v1/audio/transcriptions"')
# P1e B97 + B109 purpose transcri (dos ocurrencias identicas)
_n = s.count('"https://api.openai.com/v1/realtime/transcription_sessions"')
assert _n == 2, f"transcription_sessions: {_n}"
s = s.replace('"https://api.openai.com/v1/realtime/transcription_sessions"',
              'OPENAI_API_ORIGIN + "/v1/realtime/transcription_sessions"')
# P1f B109 realtime sessions
s = rep(s, '"https://api.openai.com/v1/realtime/sessions"',
        'OPENAI_API_ORIGIN + "/v1/realtime/sessions"')
# P1g B111 vision
s = rep(s, '"https://api.openai.com/v1/chat/completions"',
        'OPENAI_API_ORIGIN + "/v1/chat/completions"')

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v76
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v75")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v76")')

# P2b 18 literales de cabecera v75->v76 + 18 comentarios "ya dice v75."->v76
_n75 = t.count('"dexter-clon-backend-v75"')
assert _n75 == 18, f"literales cabecera v75: {_n75}"
t = t.replace('"dexter-clon-backend-v75"', '"dexter-clon-backend-v76"')
_ncom = t.count('ya dice v75.')
assert _ncom == 18, f"comentarios ya dice v75: {_ncom}"
t = t.replace('ya dice v75.', 'ya dice v76.')

# P2c test_78/test_79 nuevos (desde el borrador tests-nuevos-v76.py)
nuevos = (ROOT / "tests-nuevos-v76.py").read_text(encoding="utf-8")
assert "def test_78_openai_sin_creditos_429_via_clon" in nuevos
assert "def test_79_xai_sin_creditos_403_via_clon" in nuevos
t = rep(t, '\nif __name__ == "__main__":',
        '\n' + nuevos.rstrip("\n") + '\n\nif __name__ == "__main__":')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v75", "endpoints-estado.json v76")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v75",
        "# Clon del backend de Dexter Copilot — v76")
v76_sec = """## v76 — 2026-12-07

Cableado realtime con las claves de proveedor (llegaron en v75): B108 STT gpt-4o-transcribe real, B111 visión real, B97 realtime OpenAI y B109 realtime xAI por origen sobreescribible DEXTER_CLON_OPENAI_API_ORIGIN (defecto https://api.openai.com; la URL xAI ya era sobreescribible desde v6). Medición en vivo BLOQUEADA por créditos (OpenAI sin créditos: 429 insufficient_quota; xAI equipo sin créditos ni licencias: 403 permission-denied, medido en v75) — test_78/test_79 nuevos pinnan el 502 upstream_error con status_upstream 429/403 contra mock local. G-06/G-07 siguen cerrados por el puente Puter; realtime por Puter NO APTO por plan de pago (medido en v66). Sesión 3.5.4 vs v75 (DUR=195): gaps 18,820/18,904 s, silencio ≥189 s 52a vez consecutiva, device_id SE MANTIENE en e4c16dfd 13a/14a pasada (sin reinicio nuevo en v76; derivación exacta pendiente), 2a absoluta (a) +26,594 s en banda (a 1,254 s del borde inferior); (b) +26,310 s EN BANDA (a 0,970 s del borde inferior — vuelve a la banda tras caer por debajo por 0,053 s en v75b); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 60a ventana: 3.5.4, JWKS 61a ventana sin rotación, X-Clerk-Cell ausente 39a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 16:53:06 GMT Dec 6 IAD HIT con Age 92015 (34 líneas), K02 nueva generación 13:22:06 GMT IAD EXPIRED sin Age (34 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v75 — 2026-12-07\n", v76_sec + "## v75 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v76 APLICADO")
