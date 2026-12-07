#!/usr/bin/env python3
"""Aplica el parche v81 al clon Dexter (v80 -> v81).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v80->v81 + entrada v81 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v81 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v81 (mismo
     patron que v75/v77/v78/v79/v80). Novedad v81: device_id SE MANTIENE en
     f51f922c 7a/8a pasada (sin reinicio nuevo de la VM en v81;
     machine-id b31d1327... desde 14:13:14 UTC — causa G-13
     verificada 5 veces); 2a absoluta (b) +26,526 s SE MANTIENE EN BANDA
     (a 1,186 s del borde inferior) tras volver en v79b; silencio 57a vez consecutiva.
  P2 tests/test_server.py: test_71 VERSION v81; 18 literales de
     cabecera v80->v81 + 18 comentarios "ya dice v80."->v81 (mismo
     bump que v64-v80: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v80->v81.
  P4 README.md titulo v81 + seccion v81.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v80
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v80 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v80")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v80"',
        'VERSION = "dexter-clon-backend-v81"')

# P1b historial: anadir la entrada v81 al final de la linea 610 (ancla unica v80)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,577/18,719 s, silencio ≥189 s 56a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v80: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v81_hist = (" + v81 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v81 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v80, DUR=195: gaps 18,666/18,669 s, "
            "silencio ≥189 s 57a vez consecutiva, device_id SE MANTIENE "
            "en f51f922c 7a/8a pasada (sin reinicio nuevo de la VM "
            "en v81; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+27,051 s en banda (a 1,711 s del borde inferior); (b) "
            "+26,526 s EN BANDA (a 1,186 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 65a ventana: 3.5.4, JWKS 66a ventana sin "
            "rotacion, X-Clerk-Cell ausente 44a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 11:48:28 GMT Dec 6 "
            "EWR HIT con Age 99944 (34 lineas), K02 nueva generacion "
            "14:38:46 GMT ORD HIT con Age 3328 (35 lineas), K03 23 lineas "
            "sin Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v81_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v81 (primero: es 1 de los 19 literales v80)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v80")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v81")')

# P2b 18 literales de cabecera v80->v81 + 18 comentarios "ya dice v80."->v81
_n80 = t.count('"dexter-clon-backend-v80"')
assert _n80 == 18, f"literales cabecera v80: {_n80}"
t = t.replace('"dexter-clon-backend-v80"', '"dexter-clon-backend-v81"')
_ncom = t.count('ya dice v80.')
assert _ncom == 18, f"comentarios ya dice v80: {_ncom}"
t = t.replace('ya dice v80.', 'ya dice v81.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v80", "endpoints-estado.json v81")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v80",
        "# Clon del backend de Dexter Copilot — v81")
v81_sec = """## v81 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v81 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v80 (DUR=195): gaps 18,666/18,669 s, silencio ≥189 s 57a vez consecutiva, device_id SE MANTIENE en f51f922c 7a/8a pasada (sin reinicio nuevo de la VM en v81; derivación exacta pendiente), 2a absoluta (a) +27,051 s en banda (a 1,711 s del borde inferior); (b) +26,526 s EN BANDA (a 1,186 s del borde inferior — se mantiene en banda tras volver en v79b); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 65a ventana: 3.5.4, JWKS 66a ventana sin rotación, X-Clerk-Cell ausente 44a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 11:48:28 GMT Dec 6 EWR HIT con Age 99944 (34 líneas), K02 nueva generación 14:38:46 GMT ORD HIT con Age 3328 (35 líneas), K03 23 líneas sin Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v80 — 2026-12-07\n", v81_sec + "## v80 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v81 APLICADO")
