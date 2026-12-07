#!/usr/bin/env python3
"""Aplica el parche v87 al clon Dexter (v86 -> v87).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v86->v87 + entrada v87 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v87 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v87 (mismo
     patron que v75/v76/v77/v78/v79/v80/v81/v82/v83/v84/v85/v86).
     Novedad v87: gaps (a) 18,945 s y (b) 19,027 s — AMBOS POR
     ENCIMA de 17,5 s, la clasificacion v19 NO se reabre en v87
     (no se re-examina en §3.3); 1a consulta (b) +6,203 s — NUEVO
     MINIMO de 1a consulta de la serie (antes +6,764 s, v83b);
     2a absoluta (a) +28,137 s EN BANDA (a 2,797 s del borde
     inferior); (b) +25,230 s POR DEBAJO de la banda por 0,110 s
     (6a vez en la serie tras v39b, v52b, v72b, v75b y v78b —
     solo observacion, decision v24); device_id SE MANTIENE en
     v87 (ceb68954 2a/3a pasada; sin reinicio nuevo de la VM,
     machine-id 5082a588 mtime 18:17:28); silencio 63a vez
     consecutiva; sondas (b) una sola ejecucion (leccion v66
     aplicada). Feed 71a ventana: X-Clerk-Cell AUSENTE en 6/6
     (3a ventana consecutiva tras el parpadeo de v84); K01 nueva
     generacion 15:18:50 GMT Dec 6 SEA HIT con Age 105006
     (34 lineas), K02 nueva generacion 18:57:15 GMT SEA HIT sin
     Age (34 lineas), K03 23 lineas SIN Expires (forma oscilante).
  P2 tests/test_server.py: test_71 VERSION v87; 18 literales de
     cabecera v86->v87 + 18 comentarios "ya dice v86."->v87 (mismo
     bump que v64-v86: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v86->v87.
  P4 README.md titulo v87 + seccion v87.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v86
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v86 termina en "...sin cambio):"). Leccion v86: verificar
el texto REAL de la linea antes de escribir el parche (la ancla
v83 llego MAL en el primer intento de v83; en v84, v85 y v86 el
parche se aplico limpio al primer intento). Leccion v86 (derivacion):
reps de un solo paso v86->v87 (el intercambio en dos pasos
v85->v86->v87 colisiona en VERSION).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v86")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v86"',
        'VERSION = "dexter-clon-backend-v87"')

# P1b historial: anadir la entrada v87 al final de la linea del historial v86 (ancla unica v86)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 62a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v86: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v87_hist = (" + v87 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v87 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v86, DUR=195: gap (a) 18,945 s y "
            "(b) 19,027 s — AMBOS POR ENCIMA de 17,5 s (la "
            "clasificacion v19 NO se reabre en v87, no se re-examina "
            "en §3.3), "
            "silencio ≥189 s 63a vez consecutiva, "
            "device_id SE MANTIENE "
            "en v87 (ceb68954 2a/3a pasada; sin reinicio nuevo de la "
            "VM, machine-id 5082a588 con mtime 18:17:28), 2a absoluta "
            "(a) +28,137 s en banda (a 2,797 s del borde inferior); "
            "(b) +25,230 s POR DEBAJO de la banda por 0,110 s (6a vez "
            "tras v39b, v52b, v72b, v75b y v78b); "
            "1a consulta (b) +6,203 s — NUEVO MINIMO de 1a consulta de "
            "la serie (antes +6,764 s, v83b); (a) +9,192 s en rango; "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 71a ventana: 3.5.4, JWKS 72a ventana sin "
            "rotacion, X-Clerk-Cell AUSENTE en 6/6 (3a ventana "
            "consecutiva tras el parpadeo de v84), K07 normalizado "
            "byte-identico, K01 nueva generacion 15:18:50 GMT Dec 6 "
            "SEA HIT con Age 105006 (34 lineas), K02 nueva generacion "
            "18:57:15 GMT SEA HIT sin Age (34 lineas), K03 23 lineas "
            "SIN Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v87_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v87 (primero: es 1 de los 19 literales v86)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v86")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v87")')

# P2b 18 literales de cabecera v86->v87 + 18 comentarios "ya dice v86."->v87
_n86 = t.count('"dexter-clon-backend-v86"')
assert _n86 == 18, f"literales cabecera v86: {_n86}"
t = t.replace('"dexter-clon-backend-v86"', '"dexter-clon-backend-v87"')
_ncom = t.count('ya dice v86.')
assert _ncom == 18, f"comentarios ya dice v86: {_ncom}"
t = t.replace('ya dice v86.', 'ya dice v87.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v86", "endpoints-estado.json v87")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v86",
        "# Clon del backend de Dexter Copilot — v87")
v87_sec = """## v87 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v87 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v86 (DUR=195): gap (a) 18,945 s y (b) 19,027 s — AMBOS POR ENCIMA de 17,5 s (la clasificación v19 NO se reabre en v87, no se re-examina en §3.3), silencio ≥189 s 63a vez consecutiva, device_id SE MANTIENE en v87 (ceb68954 2ª/3ª pasada; sin reinicio nuevo de la VM, machine-id 5082a588 con mtime 18:17:28), 2ª absoluta (a) +28,137 s en banda (a 2,797 s del borde inferior); (b) +25,230 s POR DEBAJO de la banda por 0,110 s (6ª vez tras v39b, v52b, v72b, v75b y v78b); 1ª consulta (b) +6,203 s — NUEVO MÍNIMO de 1ª consulta de la serie (antes +6,764 s, v83b); (a) +9,192 s en rango; sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier nuevo (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 71ª ventana: 3.5.4, JWKS 72ª ventana sin rotación, X-Clerk-Cell AUSENTE en 6/6 (3ª ventana consecutiva tras el parpadeo de v84), K07 normalizado byte-idéntico, K01 nueva generación 15:18:50 GMT Dec 6 SEA HIT con Age 105006 (34 líneas), K02 nueva generación 18:57:15 GMT SEA HIT sin Age (34 líneas), K03 23 líneas SIN Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v86 — 2026-12-07\n", v87_sec + "## v86 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v87 APLICADO")
