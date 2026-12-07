#!/usr/bin/env python3
"""Aplica el parche v80 al clon Dexter (v79 -> v80).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v79->v80 + entrada v80 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v80 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v80 (mismo
     patron que v75/v77/v78/v79). Novedad v80: device_id SE MANTIENE en
     f51f922c 5a/6a pasada (sin reinicio nuevo de la VM en v80;
     machine-id b31d1327... desde 14:13:14 UTC — causa G-13
     verificada 5 veces); 2a absoluta (b) +25,770 s SE MANTIENE EN BANDA
     (a 0,430 s del borde inferior) tras volver en v79b; silencio 56a vez consecutiva.
  P2 tests/test_server.py: test_71 VERSION v80; 18 literales de
     cabecera v79->v80 + 18 comentarios "ya dice v79."->v80 (mismo
     bump que v64-v79: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v79->v80.
  P4 README.md titulo v80 + seccion v80.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v79
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v79 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v79")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v79"',
        'VERSION = "dexter-clon-backend-v80"')

# P1b historial: anadir la entrada v80 al final de la linea 610 (ancla unica v79)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,830/18,341 s, silencio ≥189 s 55a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v79: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v80_hist = (" + v80 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v80 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v79, DUR=195: gaps 18,577/18,719 s, "
            "silencio ≥189 s 56a vez consecutiva, device_id SE MANTIENE "
            "en f51f922c 5a/6a pasada (sin reinicio nuevo de la VM "
            "en v80; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+26,775 s en banda (a 1,435 s del borde inferior); (b) "
            "+25,770 s EN BANDA (a 0,430 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 64a ventana: 3.5.4, JWKS 65a ventana sin "
            "rotacion, X-Clerk-Cell ausente 43a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 15:18:50 GMT Dec 6 "
            "SEA HIT con Age 91278 (34 lineas), K02 nueva generacion "
            "15:08:27 GMT SEA HIT sin Age (34 lineas), K03 24 lineas "
            "con Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v80_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v80 (primero: es 1 de los 19 literales v79)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v79")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v80")')

# P2b 18 literales de cabecera v79->v80 + 18 comentarios "ya dice v79."->v80
_n79 = t.count('"dexter-clon-backend-v79"')
assert _n79 == 18, f"literales cabecera v79: {_n79}"
t = t.replace('"dexter-clon-backend-v79"', '"dexter-clon-backend-v80"')
_ncom = t.count('ya dice v79.')
assert _ncom == 18, f"comentarios ya dice v79: {_ncom}"
t = t.replace('ya dice v79.', 'ya dice v80.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v79", "endpoints-estado.json v80")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v79",
        "# Clon del backend de Dexter Copilot — v80")
v80_sec = """## v80 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v80 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v79 (DUR=195): gaps 18,577/18,719 s, silencio ≥189 s 56a vez consecutiva, device_id SE MANTIENE en f51f922c 5a/6a pasada (sin reinicio nuevo de la VM en v80; derivación exacta pendiente), 2a absoluta (a) +26,775 s en banda (a 1,435 s del borde inferior); (b) +25,770 s EN BANDA (a 0,430 s del borde inferior — se mantiene en banda tras volver en v79b); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 64a ventana: 3.5.4, JWKS 65a ventana sin rotación, X-Clerk-Cell ausente 43a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 15:18:50 GMT Dec 6 SEA HIT con Age 91278 (34 líneas), K02 nueva generación 15:08:27 GMT SEA HIT sin Age (34 líneas), K03 24 líneas con Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v79 — 2026-12-07\n", v80_sec + "## v79 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v80 APLICADO")
