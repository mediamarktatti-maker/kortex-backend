#!/usr/bin/env python3
"""Aplica el parche v85 al clon Dexter (v84 -> v85).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v84->v85 + entrada v85 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v85 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v85 (mismo
     patron que v75/v77/v78/v79/v80/v81/v82/v83/v84). Novedad v85: gap
     (a) 17,374 s — POR DEBAJO de 17,5 s por 0,126 s, segunda vez en
     la serie tras v82b (17,302 s, minimo que se mantiene);
     clasificacion v19 REABIERTA y re-examinada en §3.3 de la sesion
     (metodo de v19 §3.6, como en v82b: el gap se estrecha porque la
     1a llego tarde, no porque el clon respondiera antes — sin
     parche); gap (b) 18,123 s por encima; 1a consulta (a) +9,798 s
     y (b) +10,515 s — AMBAS por encima del maximo anterior de la
     serie (9,110 s): nuevo maximo +10,515 s (v85b); device_id SE
     MANTIENE en f51f922c 15a/16a pasada (sin reinicio nuevo de la VM
     en v85; machine-id b31d1327... desde 14:13:14 UTC — causa G-13
     verificada 5 veces); 2a absoluta (a) +27,172 s en banda
     (a 1,832 s del borde inferior); (b) +28,638 s EN BANDA (a
     3,298 s del borde inferior — se mantiene en banda tras volver
     en v79b); silencio 61a vez consecutiva; latencias en rango,
     sin outlier nuevo (maximo de la serie sigue 753,8 ms de v82b).
     Feed 69a ventana: X-Clerk-Cell AUSENTE en 6/6 (parpadeo de una
     ventana en v84); K01 LM nueva generacion 06:34:01 GMT Dec 7 MIA
     HIT con Age 107839 (34 lineas), K02 nueva generacion 17:45:50
     GMT IAD EXPIRED sin Age (34 lineas), K03 24 lineas CON Expires
     (forma oscilante).
  P2 tests/test_server.py: test_71 VERSION v85; 18 literales de
     cabecera v84->v85 + 18 comentarios "ya dice v84."->v85 (mismo
     bump que v64-v84: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v84->v85.
  P4 README.md titulo v85 + seccion v85.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v84
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v84 termina en "...sin cambio):"). Leccion v84: verificar
el texto REAL de la linea antes de escribir el parche (la ancla
v83 llego MAL en el primer intento de v83; en v84 el parche se
aplico limpio al primer intento).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v84")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v84"',
        'VERSION = "dexter-clon-backend-v85"')

# P1b historial: anadir la entrada v85 al final de la linea del historial v84 (ancla unica v84)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 60a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v84: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v85_hist = (" + v85 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v85 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v84, DUR=195: gap (a) 17,374 s — POR DEBAJO "
            "de 17,5 s por 0,126 s (segunda vez en la serie tras v82b; "
            "clasificacion v19 REABIERTA y re-examinada en §3.3, "
            "timing de foco del cliente, sin parche; el minimo de la "
            "serie sigue 17,302 s, v82b), (b) 18,123 s por encima, "
            "silencio ≥189 s 61a vez consecutiva, "
            "device_id SE MANTIENE "
            "en f51f922c 15a/16a pasada (sin reinicio nuevo de la VM "
            "en v85; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+27,172 s en banda (a 1,832 s del borde inferior); (b) "
            "+28,638 s EN BANDA (a 3,298 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "1a consulta (a) +9,798 s y (b) +10,515 s — nuevo maximo "
            "de la serie (antes 9,110 s); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 69a ventana: 3.5.4, JWKS 70a ventana sin "
            "rotacion, X-Clerk-Cell AUSENTE en 6/6 (parpadeo de una "
            "ventana en v84), K07 normalizado "
            "byte-identico, K01 LM nueva generacion 06:34:01 GMT Dec 7 "
            "MIA HIT con Age 107839 (34 lineas), K02 nueva generacion "
            "17:45:50 GMT IAD EXPIRED sin Age (34 lineas), K03 24 lineas "
            "CON Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v85_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v85 (primero: es 1 de los 19 literales v84)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v84")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v85")')

# P2b 18 literales de cabecera v84->v85 + 18 comentarios "ya dice v84."->v85
_n84 = t.count('"dexter-clon-backend-v84"')
assert _n84 == 18, f"literales cabecera v84: {_n84}"
t = t.replace('"dexter-clon-backend-v84"', '"dexter-clon-backend-v85"')
_ncom = t.count('ya dice v84.')
assert _ncom == 18, f"comentarios ya dice v84: {_ncom}"
t = t.replace('ya dice v84.', 'ya dice v85.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v84", "endpoints-estado.json v85")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v84",
        "# Clon del backend de Dexter Copilot — v85")
v85_sec = """## v85 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v85 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v84 (DUR=195): gap (a) 17,374 s — POR DEBAJO de 17,5 s por 0,126 s (segunda vez en la serie tras v82b; clasificación v19 REABIERTA y re-examinada en §3.3 de la sesión con el método de v19 §3.6, como en v82b: el gap se estrecha porque la 1ª llegó tarde, no porque el clon respondiera antes — sin parche; el mínimo de la serie sigue 17,302 s, v82b), (b) 18,123 s por encima, silencio ≥189 s 61a vez consecutiva, device_id SE MANTIENE en f51f922c 15a/16a pasada (sin reinicio nuevo de la VM en v85; derivación exacta pendiente), 2a absoluta (a) +27,172 s en banda (a 1,832 s del borde inferior); (b) +28,638 s EN BANDA (a 3,298 s del borde inferior — se mantiene en banda tras volver en v79b); 1a consulta (a) +9,798 s y (b) +10,515 s — nuevo máximo de la serie (antes 9,110 s); sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier nuevo (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 69a ventana: 3.5.4, JWKS 70a ventana sin rotación, X-Clerk-Cell AUSENTE en 6/6 (parpadeo de una ventana en v84), K07 normalizado byte-idéntico, K01 LM nueva generación 06:34:01 GMT Dec 7 MIA HIT con Age 107839 (34 líneas), K02 nueva generación 17:45:50 GMT IAD EXPIRED sin Age (34 líneas), K03 24 líneas CON Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v84 — 2026-12-07\n", v85_sec + "## v84 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v85 APLICADO")
