#!/usr/bin/env python3
"""Aplica el parche v78 al clon Dexter (v77 -> v78).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v77->v78 + entrada v78 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v78 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v78 (mismo
     patron que v75/v77). Novedad v78: device_id CAMBIA a f51f922c
     1a/2a pasada (reinicio nuevo de la VM ~14:12:58 UTC,
     machine-id b31d1327... desde 14:13:14 UTC — 5a verificacion
     de la causa G-13); 2a absoluta (b) +24,926 s POR DEBAJO por
     0,414 s — 5a vez en la serie (solo observacion, decision v24).
  P2 tests/test_server.py: test_71 VERSION v78; 18 literales de
     cabecera v77->v78 + 18 comentarios "ya dice v77."->v78 (mismo
     bump que v64-v77: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v77->v78.
  P4 README.md titulo v78 + seccion v78.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v77
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v77 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v77")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v77"',
        'VERSION = "dexter-clon-backend-v78"')

# P1b historial: anadir la entrada v78 al final de la linea 610 (ancla unica v77)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,480/18,456 s, silencio ≥189 s 53a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v77: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v78_hist = (" + v78 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v78 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v77, DUR=195: gaps 18,494/19,034 s, "
            "silencio ≥189 s 54a vez consecutiva, device_id CAMBIA "
            "a f51f922c 1a/2a pasada (reinicio nuevo de la VM "
            "~14:12:58 UTC, machine-id b31d1327... desde 14:13:14 UTC "
            "— 5a verificacion de la causa G-13; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+27,606 s en banda (a 2,266 s del borde inferior); (b) "
            "+24,926 s POR DEBAJO por 0,414 s — 5a vez en la serie "
            "tras v39b, v52b, v72b y v75b; "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 62a ventana: 3.5.4, JWKS 63a ventana sin "
            "rotacion, X-Clerk-Cell ausente 41a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 16:25:11 GMT Dec 6 "
            "DEN HIT con Age 88704 (34 lineas), K02 nueva generacion "
            "14:25:33 GMT DFW EXPIRED sin Age (34 lineas), K03 23 lineas; "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v78_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v78 (primero: es 1 de los 19 literales v77)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v77")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v78")')

# P2b 18 literales de cabecera v77->v78 + 18 comentarios "ya dice v77."->v78
_n77 = t.count('"dexter-clon-backend-v77"')
assert _n77 == 18, f"literales cabecera v77: {_n77}"
t = t.replace('"dexter-clon-backend-v77"', '"dexter-clon-backend-v78"')
_ncom = t.count('ya dice v77.')
assert _ncom == 18, f"comentarios ya dice v77: {_ncom}"
t = t.replace('ya dice v77.', 'ya dice v78.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v77", "endpoints-estado.json v78")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v77",
        "# Clon del backend de Dexter Copilot — v78")
v78_sec = """## v78 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v78 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v77 (DUR=195): gaps 18,494/19,034 s, silencio ≥189 s 54a vez consecutiva, device_id CAMBIA a f51f922c 1a/2a pasada (reinicio nuevo de la VM ~14:12:58 UTC, machine-id b31d1327... desde 14:13:14 UTC — 5a verificación de la causa G-13; derivación exacta pendiente), 2a absoluta (a) +27,606 s en banda (a 2,266 s del borde inferior); (b) +24,926 s POR DEBAJO por 0,414 s — 5a vez en la serie tras v39b, v52b, v72b y v75b; sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 62a ventana: 3.5.4, JWKS 63a ventana sin rotación, X-Clerk-Cell ausente 41a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 88704 (34 líneas), K02 nueva generación 14:25:33 GMT DFW EXPIRED sin Age (34 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v77 — 2026-12-07\n", v78_sec + "## v77 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v78 APLICADO")
