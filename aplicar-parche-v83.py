#!/usr/bin/env python3
"""Aplica el parche v83 al clon Dexter (v82 -> v83).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v82->v83 + entrada v83 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v83 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v83 (mismo
     patron que v75/v77/v78/v79/v80/v81/v82). Novedad v83: gaps
     17,964/19,056 s — AMBOS por encima de 17,5 s, sin trigger de
     v19 (la clasificacion NO se reabre; el minimo de la serie
     sigue 17,302 s, v82b); 1a consulta (b) +6,764 s, por debajo del
     rango habitual de la serie (jitter de arranque, sin efecto);
     device_id SE MANTIENE en f51f922c 11a/12a pasada (sin reinicio
     nuevo de la VM en v83; machine-id b31d1327... desde 14:13:14
     UTC — causa G-13 verificada 5 veces); 2a absoluta (b)
     +25,820 s EN BANDA (a 0,480 s del borde inferior — se mantiene
     en banda tras volver en v79b); silencio 59a vez consecutiva;
     latencias en rango, sin outlier (maximo de la serie sigue
     753,8 ms de v82b).
  P2 tests/test_server.py: test_71 VERSION v83; 18 literales de
     cabecera v82->v83 + 18 comentarios "ya dice v82."->v83 (mismo
     bump que v64-v82: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v82->v83.
  P4 README.md titulo v83 + seccion v83.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v82
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v82 termina en "...sin cambio):").
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v82")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v82"',
        'VERSION = "dexter-clon-backend-v83"')

# P1b historial: anadir la entrada v83 al final de la linea del historial v82 (ancla unica v82)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 58a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v82: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v83_hist = (" + v83 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v83 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v82, DUR=195: gaps 17,964/19,056 s — ambos "
            "por encima de 17,5 s, sin trigger de v19 (la clasificacion "
            "NO se reabre; el minimo de la serie sigue 17,302 s, "
            "v82b), silencio ≥189 s 59a vez consecutiva, "
            "device_id SE MANTIENE "
            "en f51f922c 11a/12a pasada (sin reinicio nuevo de la VM "
            "en v83; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+26,351 s en banda (a 1,011 s del borde inferior); (b) "
            "+25,820 s EN BANDA (a 0,480 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "1a consulta (b) +6,764 s, nuevo minimo de 1a consulta "
            "(jitter de arranque, sin efecto); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 67a ventana: 3.5.4, JWKS 68a ventana sin "
            "rotacion, X-Clerk-Cell ausente 46a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 16:25:11 GMT Dec 6 "
            "DEN HIT con Age 96454 (34 lineas), K02 misma generacion "
            "16:01:26 GMT SJC HIT con Age 1996 (35 lineas), K03 23 lineas "
            "sin Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v83_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v83 (primero: es 1 de los 19 literales v82)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v82")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v83")')

# P2b 18 literales de cabecera v82->v83 + 18 comentarios "ya dice v82."->v83
_n82 = t.count('"dexter-clon-backend-v82"')
assert _n82 == 18, f"literales cabecera v82: {_n82}"
t = t.replace('"dexter-clon-backend-v82"', '"dexter-clon-backend-v83"')
_ncom = t.count('ya dice v82.')
assert _ncom == 18, f"comentarios ya dice v82: {_ncom}"
t = t.replace('ya dice v82.', 'ya dice v83.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v82", "endpoints-estado.json v83")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v82",
        "# Clon del backend de Dexter Copilot — v83")
v83_sec = """## v83 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v83 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v82 (DUR=195): gaps 17,964/19,056 s — ambos por encima de 17,5 s, sin trigger de v19 (la clasificación NO se reabre; el mínimo de la serie sigue 17,302 s, v82b), silencio ≥189 s 59a vez consecutiva, device_id SE MANTIENE en f51f922c 11a/12a pasada (sin reinicio nuevo de la VM en v83; derivación exacta pendiente), 2a absoluta (a) +26,351 s en banda (a 1,011 s del borde inferior); (b) +25,820 s EN BANDA (a 0,480 s del borde inferior — se mantiene en banda tras volver en v79b); 1a consulta (b) +6,764 s, nuevo mínimo de 1a consulta (jitter de arranque, sin efecto); sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 67a ventana: 3.5.4, JWKS 68a ventana sin rotación, X-Clerk-Cell ausente 46a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 96454 (34 líneas), K02 misma generación 16:01:26 GMT SJC HIT con Age 1996 (35 líneas), K03 23 líneas sin Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v82 — 2026-12-07\n", v83_sec + "## v82 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v83 APLICADO")
