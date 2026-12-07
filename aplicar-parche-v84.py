#!/usr/bin/env python3
"""Aplica el parche v84 al clon Dexter (v83 -> v84).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v83->v84 + entrada v84 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v84 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v84 (mismo
     patron que v75/v77/v78/v79/v80/v81/v82/v83). Novedad v84: gaps
     18,770/18,422 s — AMBOS por encima de 17,5 s, sin trigger de
     v19 (la clasificacion NO se reabre; el minimo de la serie
     sigue 17,302 s, v82b); 1a consulta (b) +8,137 s, en el rango
     habitual de la serie (7,339-9,110 s); device_id SE MANTIENE en
     f51f922c 13a/14a pasada (sin reinicio nuevo de la VM en v84;
     machine-id b31d1327... desde 14:13:14 UTC — causa G-13
     verificada 5 veces); 2a absoluta (b) +26,559 s EN BANDA (a
     1,219 s del borde inferior — se mantiene en banda tras volver
     en v79b); silencio 60a vez consecutiva; latencias en rango,
     sin outlier (maximo de la serie sigue 753,8 ms de v82b).
     Feed 68a ventana: X-Clerk-Cell VUELVE (presente en 5/6
     ficheros Clerk tras 46 ventanas ausente); K01 LM nueva
     generacion 11:48:28 GMT Dec 6 ATL HIT con Age 105281 (35
     lineas), K02 nueva generacion 16:32:09 GMT IAD HIT con Age
     1862 (36 lineas), K03 23 lineas sin Expires (forma oscilante).
  P2 tests/test_server.py: test_71 VERSION v84; 18 literales de
     cabecera v83->v84 + 18 comentarios "ya dice v83."->v84 (mismo
     bump que v64-v83: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v83->v84.
  P4 README.md titulo v84 + seccion v84.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v83
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v83 termina en "...sin cambio):"). Leccion v83: verificar
el texto REAL de la linea antes de escribir el parche (la ancla
v82 llego MAL en el primer intento de v83).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v83")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v83"',
        'VERSION = "dexter-clon-backend-v84"')

# P1b historial: anadir la entrada v84 al final de la linea del historial v83 (ancla unica v83)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 59a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v83: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v84_hist = (" + v84 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v84 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v83, DUR=195: gaps 18,770/18,422 s — ambos "
            "por encima de 17,5 s, sin trigger de v19 (la clasificacion "
            "NO se reabre; el minimo de la serie sigue 17,302 s, "
            "v82b), silencio ≥189 s 60a vez consecutiva, "
            "device_id SE MANTIENE "
            "en f51f922c 13a/14a pasada (sin reinicio nuevo de la VM "
            "en v84; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+27,775 s en banda (a 2,435 s del borde inferior); (b) "
            "+26,559 s EN BANDA (a 1,219 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "1a consulta (b) +8,137 s, en el rango habitual de la "
            "serie (7,339-9,110 s); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 68a ventana: 3.5.4, JWKS 69a ventana sin "
            "rotacion, X-Clerk-Cell VUELVE (presente en 5/6 ficheros "
            "Clerk tras 46 ventanas ausente), K07 normalizado "
            "byte-identico, K01 LM nueva generacion 11:48:28 GMT Dec 6 "
            "ATL HIT con Age 105281 (35 lineas), K02 nueva generacion "
            "16:32:09 GMT IAD HIT con Age 1862 (36 lineas), K03 23 lineas "
            "sin Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v84_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v84 (primero: es 1 de los 19 literales v83)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v83")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v84")')

# P2b 18 literales de cabecera v83->v84 + 18 comentarios "ya dice v83."->v84
_n83 = t.count('"dexter-clon-backend-v83"')
assert _n83 == 18, f"literales cabecera v83: {_n83}"
t = t.replace('"dexter-clon-backend-v83"', '"dexter-clon-backend-v84"')
_ncom = t.count('ya dice v83.')
assert _ncom == 18, f"comentarios ya dice v83: {_ncom}"
t = t.replace('ya dice v83.', 'ya dice v84.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v83", "endpoints-estado.json v84")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v83",
        "# Clon del backend de Dexter Copilot — v84")
v84_sec = """## v84 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v84 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v83 (DUR=195): gaps 18,770/18,422 s — ambos por encima de 17,5 s, sin trigger de v19 (la clasificación NO se reabre; el mínimo de la serie sigue 17,302 s, v82b), silencio ≥189 s 60a vez consecutiva, device_id SE MANTIENE en f51f922c 13a/14a pasada (sin reinicio nuevo de la VM en v84; derivación exacta pendiente), 2a absoluta (a) +27,775 s en banda (a 2,435 s del borde inferior); (b) +26,559 s EN BANDA (a 1,219 s del borde inferior — se mantiene en banda tras volver en v79b); 1a consulta (b) +8,137 s, en el rango habitual de la serie (7,339–9,110 s); sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 68a ventana: 3.5.4, JWKS 69a ventana sin rotación, X-Clerk-Cell VUELVE (presente en 5/6 ficheros Clerk tras 46 ventanas ausente), K07 normalizado byte-idéntico, K01 LM nueva generación 11:48:28 GMT Dec 6 ATL HIT con Age 105281 (35 líneas), K02 nueva generación 16:32:09 GMT IAD HIT con Age 1862 (36 líneas), K03 23 líneas sin Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v83 — 2026-12-07\n", v84_sec + "## v83 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v84 APLICADO")
