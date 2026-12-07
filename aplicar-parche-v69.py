#!/usr/bin/env python3
"""Aplica el parche v69 al clon Dexter (v68 -> v69).

Cambios:
  P1 server.py VERSION v68->v69 + entrada v69 en el historial.
     (Sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen
     sin llegar; B97/B109 siguen solo-proveedor; el realtime por
     Puter sigue NO APTO por plan de pago, medido en v66.)
  P2 tests/test_server.py: test_71 VERSION v69; 18 literales de
     cabecera v68->v69 + 18 comentarios "ya dice v68."->v69 (paso
     P4c2, mismo bump que v64/v65/v66/v67/v68 — aplicar en el mismo paso);
     sin test nuevo (v69 es version de verificacion).
  P3 tests/run_tests.py prosa v68->v69.
  P4 README.md titulo v69 + seccion v69.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v68
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v68 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v68")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v68"',
        'VERSION = "dexter-clon-backend-v69"')

# P1b historial: anadir la entrada v69 al final de la linea 610 (ancla unica v68)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 19,001/18,843 s, silencio ≥189 s 44a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v68: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v69_hist = (" + v69 (version de verificacion, sin cambio de "
            "comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar "
            "(re-comprobado al arrancar v69); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por plan "
            "de pago (medido en v66); "
            "sesion 3.5.4 vs v68, DUR=195: gaps 18,833/18,724 s, "
            "silencio ≥189 s 45a vez consecutiva, device_id SE MANTIENE "
            "en 5154008e 8a/9a pasada (sin reinicio nuevo en v69; "
            "derivacion exacta pendiente), 2a absoluta (a) +25,767 s "
            "en banda (a 0,427 s del borde inferior); (b) +25,410 s "
            "en banda (a 0,070 s del borde inferior, segundo valor (b) "
            "mas ajustado tras v55b); sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 53a ventana: 3.5.4, JWKS 54a ventana sin "
            "rotacion, X-Clerk-Cell ausente 32a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 06:34:01 GMT MIA HIT "
            "con Age 77483 (34 lineas), K02 misma generacion 08:23:13 GMT "
            "ORD HIT con Age 3401 (35 lineas), K03 23 lineas; replay strict "
            "273/5/18 sin regresion; tests 129/129, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v69_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v69
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v68")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v69")')

# P2b 18 literales de cabecera v68->v69 + 18 comentarios "ya dice v68."->v69
# (mismo bump que P4c2 en v64/v65/v66/v67/v68: aplicar en el MISMO paso que el parche,
# leccion v65 — el primer run post-parche de v65 fue 109/127 por olvidar el bump).
_n68 = t.count('"dexter-clon-backend-v68"')
assert _n68 == 18, f"literales cabecera v68: {_n68}"
t = t.replace('"dexter-clon-backend-v68"', '"dexter-clon-backend-v69"')
_ncom = t.count('ya dice v68.')
assert _ncom == 18, f"comentarios ya dice v68: {_ncom}"
t = t.replace('ya dice v68.', 'ya dice v69.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v68", "endpoints-estado.json v69")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v68",
        "# Clon del backend de Dexter Copilot — v69")
v69_sec = """## v69 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar (re-comprobado al arrancar v69); B97/B109 siguen solo-proveedor (realtime por Puter NO APTO por plan de pago, medido en v66). Sesión 3.5.4 vs v68 (DUR=195): gaps 18,833/18,724 s, silencio ≥189 s 45a vez consecutiva, device_id SE MANTIENE en 5154008e 8a/9a pasada (sin reinicio nuevo en v69; derivación exacta pendiente), 2a absoluta (a) +25,767 s en banda (a 0,427 s del borde inferior); (b) +25,410 s en banda (a 0,070 s del borde inferior — segundo valor (b) más ajustado tras v55b); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 53a ventana: 3.5.4, JWKS 54a ventana sin rotación, X-Clerk-Cell ausente 32a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 06:34:01 GMT MIA HIT con Age 77483 (34 líneas), K02 misma generación 08:23:13 GMT ORD HIT con Age 3401 (35 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 129/129, router 308/308. Clerk sin rotación.

"""
d = rep(d, "## v68 — 2026-12-07\n", v69_sec + "## v68 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v69 APLICADO")
