#!/usr/bin/env python3
"""Aplica el parche v89 (version de verificacion, sin cambio de
comportamiento) sobre la base v88 verificada.

P1 server.py: VERSION v88->v89 + entrada v89 en el comentario de
historial (linea 610). P3 tests/test_server.py: test_71 VERSION v89
+ 18 literales de cabecera v88->v89 + 18 comentarios "ya dice v88."
->v89 (sin test nuevo en v89: test_80/test_81 de v88 siguen
pinnando B86/B78; test_78/test_79 de v76 siguen pinnando
OpenAI 429 -> 502, xAI 403 -> 502). P4 tests/run_tests.py: prosa
"endpoints-estado.json v88"->v89. P5 README.md: titulo v88->v89 +
seccion v89.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v67/v88: verificar la ancla ANTES de escribir el parche). Ancla del
historial (leccion v67): el final de la ULTIMA entrada (la v88,
que termina en "...con cambio):") — verificada antes de escribir:
linea 610 de server.py con "silencio ≥189 s 64a vez consecutiva",
unica. Backups .v88 con md5 verificado (server.py c1f6946a...,
test_server.py 22146864..., run_tests.py b58f5327...,
README.md 790cb4c7...).
"""
import hashlib
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_name(p.name + ".v88")
    b.write_bytes(p.read_bytes())
    assert md5(b) == md5(p), f"backup md5 distinto: {p}"


def rep(txt: str, old: str, new: str, count: int = 1) -> str:
    n = txt.count(old)
    assert n == count, f"ancla count={n} esperado {count}: {old[:90]!r}"
    return txt.replace(old, new)


# ---------------------------------------------------------------- server.py
srv = ROOT / "server.py"
backup(srv)
s = srv.read_text(encoding="utf-8")

# P1a VERSION
s = rep(s, 'VERSION = "dexter-clon-backend-v88"',
        'VERSION = "dexter-clon-backend-v89"')

# P1b historial: anadir la entrada v89 al final de la linea del historial v88 (ancla unica v88)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 64a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v88: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("con cambio):"), lines[i][-60:]
v89_hist = (" + v89 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no "
            "se re-miden los endpoints de pago en v89 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; G-08/G-09 pendientes de la "
            "autorizacion de javier para el canje real (B86/B78 "
            "implementados en v88); "
            "sesion 3.5.4 vs v88, DUR=195: gap (a) 18,764 s y "
            "(b) 18,816 s — AMBOS POR ENCIMA de 17,5 s (la "
            "clasificacion v19 NO se reabre en v89, no se re-examina "
            "en §3.3), "
            "silencio ≥189 s 65a vez consecutiva, "
            "device_id CAMBIA "
            "en v89 (70a655b1 1a/2a pasada; reinicio de la VM "
            "~19:56:58 UTC, machine-id 4291f117 con mtime 19:56:58, "
            "7a verificacion de la causa G-13), 2a absoluta "
            "(a) +29,773 s EN BANDA (a 0,227 s del borde superior — "
            "NUEVO MAXIMO de la serie, antes +29,642 s, v77a); "
            "(b) +25,548 s EN BANDA (a 0,208 s del borde inferior) — "
            "SE MANTIENE EN BANDA tras volver en v88b; "
            "1a consulta (a) +11,009 s y (b) +6,732 s en rango "
            "(minimo de 1a consulta sigue +6,203 s, v87b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 73a ventana: 3.5.4, JWKS 74a ventana sin "
            "rotacion, X-Clerk-Cell AUSENTE en 6/6 (5a ventana "
            "consecutiva tras el parpadeo de v84), K07 normalizado "
            "byte-identico, K01 LM retrocede a 14:31:04 GMT Dec 6 "
            "ORD HIT con Age 118982 (34 lineas), K02 nueva generacion "
            "20:51:33 GMT SJC EXPIRED sin Age (34 lineas), K03 23 "
            "lineas SIN Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 133/133, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v89_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P3a test_71 VERSION v89 (primero: es 1 de los 19 literales v88)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v88")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v89")')

# P3b 18 literales de cabecera v88->v89 + 18 comentarios "ya dice v88."->v89
_n88 = t.count('"dexter-clon-backend-v88"')
assert _n88 == 18, f"literales cabecera v88: {_n88}"
t = t.replace('"dexter-clon-backend-v88"', '"dexter-clon-backend-v89"')
_ncom = t.count('ya dice v88.')
assert _ncom == 18, f"comentarios ya dice v88: {_ncom}"
t = t.replace('ya dice v88.', 'ya dice v89.')

# Sin test nuevo en v89 (test_80/test_81 de v88 siguen pinnando
# B86/B78; test_78/test_79 de v76 siguen pinnando OpenAI 429 -> 502
# y xAI 403 -> 502; test_77 de v67 sigue pinnando la matriz B109).
tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v88", "endpoints-estado.json v89")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v88",
        "# Clon del backend de Dexter Copilot — v89")
v89_sec = """## v89 — 2026-12-07

Versión de verificación, sin cambio de comportamiento. Sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v89 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. G-08/G-09 pendientes de la autorización de javier para el canje real (B86/B78 implementados en v88: authorize URL real con state guardado/validado). Sesión 3.5.4 vs v88 (DUR=195): gap (a) 18,764 s y (b) 18,816 s — AMBOS POR ENCIMA de 17,5 s (la clasificación v19 NO se reabre en v89, no se re-examina en §3.3), silencio ≥189 s 65ª vez consecutiva, device_id CAMBIA en v89 (70a655b1 1ª/2ª pasada; reinicio de la VM ~19:56:58 UTC, machine-id 4291f117 con mtime 19:56:58, 7ª verificación de la causa G-13), 2ª absoluta (a) +29,773 s EN BANDA (a 0,227 s del borde superior — NUEVO MÁXIMO de la serie, antes +29,642 s, v77a); (b) +25,548 s EN BANDA (a 0,208 s del borde inferior) — SE MANTIENE EN BANDA tras volver en v88b; 1ª consulta (a) +11,009 s y (b) +6,732 s en rango (mínimo de 1ª consulta sigue +6,203 s, v87b); sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier nuevo (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 73ª ventana: 3.5.4, JWKS 74ª ventana sin rotación, X-Clerk-Cell AUSENTE en 6/6 (5ª ventana consecutiva tras el parpadeo de v84), K07 normalizado byte-idéntico, K01 LM retrocede a 14:31:04 GMT Dec 6 ORD HIT con Age 118982 (34 líneas), K02 nueva generación 20:51:33 GMT SJC EXPIRED sin Age (34 líneas), K03 23 líneas SIN Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 133/133, router 308/308.

"""
d = rep(d, "## v88 — 2026-12-07\n", v89_sec + "## v88 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v89 APLICADO")
