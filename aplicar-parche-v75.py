#!/usr/bin/env python3
"""Aplica el parche v75 al clon Dexter (v74 -> v75).

Cambios:
  P1 server.py VERSION v74->v75 + entrada v75 en el historial.
     (Sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen
     sin llegar; B97/B109 siguen solo-proveedor; el realtime por
     Puter sigue NO APTO por plan de pago, medido en v66.)
  P2 tests/test_server.py: test_71 VERSION v75; 18 literales de
     cabecera v74->v75 + 18 comentarios "ya dice v74."->v75 (paso
     P4c2, mismo bump que v64/v65/v66/v67/v68/v69/v70/v71/v72/v73/v74 — aplicar en el mismo paso);
     sin test nuevo (v75 es version de verificacion).
  P3 tests/run_tests.py prosa v74->v75.
  P4 README.md titulo v75 + seccion v75.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v74
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v74 termina en "...sin cambio):", linea 610).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v74")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v74"',
        'VERSION = "dexter-clon-backend-v75"')

# P1b historial: anadir la entrada v75 al final de la linea 610 (ancla unica v74)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,564/18,907 s, silencio ≥189 s 50a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v74: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v75_hist = (" + v75 (version de verificacion, sin cambio de "
            "comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar "
            "(re-comprobado al arrancar v75); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por plan "
            "de pago (medido en v66); "
            "sesion 3.5.4 vs v74, DUR=195: gaps 19,047/18,568 s, "
            "silencio ≥189 s 51a vez consecutiva, device_id SE MANTIENE "
            "en e4c16dfd 11a/12a pasada (sin reinicio nuevo en v75; "
            "derivacion exacta pendiente), 2a absoluta (a) "
            "+27,331 s en banda (a 1,991 s del borde inferior); (b) "
            "+25,287 s POR DEBAJO de la banda por 0,053 s (4a vez tras v39b, "
            "v52b y v72b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 59a ventana: 3.5.4, JWKS 60a ventana sin "
            "rotacion, X-Clerk-Cell ausente 38a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 16:25:11 GMT Dec 6 "
            "DEN HIT con Age 81023 (34 lineas), K02 nueva generacion "
            "12:17:32 GMT MIA HIT sin Age (34 lineas), K03 23 lineas; "
            "replay strict "
            "273/5/18 sin regresion; tests 129/129, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v75_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v75
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v74")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v75")')

# P2b 18 literales de cabecera v74->v75 + 18 comentarios "ya dice v74."->v75
# (mismo bump que P4c2 en v64/v65/v66/v67/v68/v69/v70/v71/v72/v73/v74: aplicar en el MISMO paso que el parche,
# leccion v65 — el primer run post-parche de v65 fue 109/127 por olvidar el bump).
_n73 = t.count('"dexter-clon-backend-v74"')
assert _n73 == 18, f"literales cabecera v74: {_n73}"
t = t.replace('"dexter-clon-backend-v74"', '"dexter-clon-backend-v75"')
_ncom = t.count('ya dice v74.')
assert _ncom == 18, f"comentarios ya dice v74: {_ncom}"
t = t.replace('ya dice v74.', 'ya dice v75.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v74", "endpoints-estado.json v75")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v74",
        "# Clon del backend de Dexter Copilot — v75")
v75_sec = """## v75 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: OPENAI_API_KEY/XAI_API_KEY siguen sin llegar (re-comprobado al arrancar v75); B97/B109 siguen solo-proveedor (realtime por Puter NO APTO por plan de pago, medido en v66). Sesión 3.5.4 vs v74 (DUR=195): gaps 19,047/18,568 s, silencio ≥189 s 51a vez consecutiva, device_id SE MANTIENE en e4c16dfd 11a/12a pasada (sin reinicio nuevo en v75; derivación exacta pendiente), 2a absoluta (a) +27,331 s en banda (a 1,991 s del borde inferior); (b) +25,287 s POR DEBAJO de la banda por 0,053 s (4a vez tras v39b, v52b y v72b); sondas (b) una sola ejecución (lección v66 aplicada). Feed + Clerk 59a ventana: 3.5.4, JWKS 60a ventana sin rotación, X-Clerk-Cell ausente 38a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 16:25:11 GMT Dec 6 DEN HIT con Age 81023 (34 líneas), K02 nueva generación 12:17:32 GMT MIA HIT sin Age (34 líneas), K03 23 líneas. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 129/129, router 308/308. Clerk sin rotación.

"""
d = rep(d, "## v74 — 2026-12-07\n", v75_sec + "## v74 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v75 APLICADO")
