#!/usr/bin/env python3
"""Aplica el parche v68 al clon Dexter (v67 -> v68).

Cambios:
  P1 server.py VERSION v67->v68 + entrada v68 en el historial.
     (Sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen
     sin llegar; B97/B109 siguen solo-proveedor; el realtime por
     Puter sigue NO APTO por plan de pago, medido en v66.)
  P2 tests/test_server.py: test_71 VERSION v68; 18 literales de
     cabecera v67->v68 + 18 comentarios "ya dice v67."->v68 (paso
     P4c2, mismo bump que v64/v65/v66/v67 — aplicar en el mismo paso);
     sin test nuevo (v68 es version de verificacion).
  P3 tests/run_tests.py prosa v67->v68.
  P4 README.md titulo v68 + seccion v68.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v67
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v67 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v67")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v67"',
        'VERSION = "dexter-clon-backend-v68"')

# P1b historial: anadir la entrada v68 al final de la linea 610 (ancla unica v67)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,597/19,232 s, silencio ≥189 s 43a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v67: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v68_hist = (" + v68 (version de verificacion, sin cambio de "
            "comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar "
            "(re-comprobado al arrancar v68); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por plan "
            "de pago (medido en v66); "
            "sesion 3.5.4 vs v67, DUR=195: gaps 19,001/18,843 s, "
            "silencio ≥189 s 44a vez consecutiva, device_id SE MANTIENE "
            "en 5154008e 6a/7a pasada (sin reinicio nuevo en v68; "
            "derivacion exacta pendiente), 2a absoluta (a) +27,213 s "
            "en banda (a 1,873 s del borde inferior); (b) +26,318 s "
            "en banda (a 0,978 s del borde inferior); sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 52a ventana: 3.5.4, JWKS 53a ventana sin "
            "rotacion, X-Clerk-Cell ausente 31a vez, K07 normalizado "
            "byte-identico, K01 LM retrocede a 13:47:07 GMT SJC HIT "
            "con Age 69072 (34 lineas), K02 misma generacion 08:23:13 GMT "
            "ORD HIT con Age 2108 (35 lineas), K03 23 lineas; replay strict "
            "273/5/18 sin regresion; tests 129/129, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v68_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v68
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v67")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v68")')

# P2b 18 literales de cabecera v67->v68 + 18 comentarios "ya dice v67."->v68
# (mismo bump que P4c2 en v64/v65/v66/v67: aplicar en el MISMO paso que el parche,
# leccion v65 — el primer run post-parche de v65 fue 109/127 por olvidar el bump).
_n67 = t.count('"dexter-clon-backend-v67"')
assert _n67 == 18, f"literales cabecera v67: {_n67}"
t = t.replace('"dexter-clon-backend-v67"', '"dexter-clon-backend-v68"')
_ncom = t.count('ya dice v67.')
assert _ncom == 18, f"comentarios ya dice v67: {_ncom}"
t = t.replace('ya dice v67.', 'ya dice v68.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v67", "endpoints-estado.json v68")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v67",
        "# Clon del backend de Dexter Copilot — v68")
v68_sec = """## v68 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar (re-comprobado al arrancar v68); B97/B109 siguen solo-proveedor (realtime por Puter NO APTO por plan de pago, medido en v66). Sesión 3.5.4 vs v67 (DUR=195): gaps 19,001/18,843 s, silencio ≥189 s 44a vez consecutiva, device_id SE MANTIENE en 5154008e 6a/7a pasada (sin reinicio nuevo en v68; derivación exacta pendiente), 2a absoluta (a) +27,213 s en banda (a 1,873 s del borde inferior); (b) +26,318 s en banda (a 0,978 s del borde inferior); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 52a ventana: 3.5.4, JWKS 53a ventana sin rotación, X-Clerk-Cell ausente 31a vez, K07 normalizado byte-idéntico, K01 LM retrocede a 13:47:07 GMT SJC HIT con Age 69072 (34 líneas), K02 misma generación 08:23:13 GMT ORD HIT con Age 2108 (35 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 129/129, router 308/308. Clerk sin rotación.

"""
d = rep(d, "## v67 — 2026-12-07\n", v68_sec + "## v67 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v68 APLICADO")
