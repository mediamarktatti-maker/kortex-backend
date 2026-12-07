#!/usr/bin/env python3
"""Aplica el parche v82 al clon Dexter (v81 -> v82).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v81->v82 + entrada v82 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v82 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v82 (mismo
     patron que v75/v77/v78/v79/v80/v81). Novedad v82: gap (b)
     17,302 s POR DEBAJO de 17,5 s por primera vez (nuevo minimo de
     la serie; clasificacion v19 reabierta y re-examinada en
     informe-sesion-v82.md 3.3: timing de foco del cliente bajo
     Xvfb, NO desviacion del clon, sin parche); gap (a) 17,511 s
     nuevo minimo por encima de 17,5 s por 0,011 s; device_id SE
     MANTIENE en f51f922c 9a/10a pasada (sin reinicio nuevo de la VM
     en v82; machine-id b31d1327... desde 14:13:14 UTC — causa G-13
     verificada 5 veces); 2a absoluta (b) +25,400 s SE MANTIENE EN
     BANDA (a 0,060 s del borde inferior — segunda mas ajustada de
     la serie tras v55b) tras volver en v79b; silencio 58a vez
     consecutiva; latencia ui-updates (b) 753,8 ms, outlier sin
     efecto (supera el maximo de la serie 551,8 ms de v38b).
  P2 tests/test_server.py: test_71 VERSION v82; 18 literales de
     cabecera v81->v82 + 18 comentarios "ya dice v81."->v82 (mismo
     bump que v64-v81: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v81->v82.
  P4 README.md titulo v82 + seccion v82.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v81
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v81 termina en "...sin cambio):").
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v81")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v81"',
        'VERSION = "dexter-clon-backend-v82"')

# P1b historial: anadir la entrada v82 al final de la linea del historial v81 (ancla unica v81)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,666/18,669 s, silencio ≥189 s 57a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v81: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v82_hist = (" + v82 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v82 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v81, DUR=195: gaps 17,511/17,302 s — (b) POR "
            "DEBAJO de 17,5 s por primera vez (nuevo minimo de la serie; "
            "clasificacion v19 reabierta y re-examinada: timing del "
            "cliente, sin parche), silencio ≥189 s 58a vez consecutiva, "
            "device_id SE MANTIENE "
            "en f51f922c 9a/10a pasada (sin reinicio nuevo de la VM "
            "en v82; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+25,901 s en banda (a 0,561 s del borde inferior); (b) "
            "+25,400 s EN BANDA (a 0,060 s del borde inferior — se "
            "mantiene en banda tras volver en v79b); "
            "sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 66a ventana: 3.5.4, JWKS 67a ventana sin "
            "rotacion, X-Clerk-Cell ausente 45a vez, K07 normalizado "
            "byte-identico, K01 LM nueva generacion 14:31:04 GMT Dec 6 "
            "ORD HIT con Age 101576 (34 lineas), K02 nueva generacion "
            "16:01:26 GMT SJC EXPIRED sin Age (34 lineas), K03 23 lineas "
            "sin Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v82_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v82 (primero: es 1 de los 19 literales v81)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v81")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v82")')

# P2b 18 literales de cabecera v81->v82 + 18 comentarios "ya dice v81."->v82
_n81 = t.count('"dexter-clon-backend-v81"')
assert _n81 == 18, f"literales cabecera v81: {_n81}"
t = t.replace('"dexter-clon-backend-v81"', '"dexter-clon-backend-v82"')
_ncom = t.count('ya dice v81.')
assert _ncom == 18, f"comentarios ya dice v81: {_ncom}"
t = t.replace('ya dice v81.', 'ya dice v82.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v81", "endpoints-estado.json v82")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v81",
        "# Clon del backend de Dexter Copilot — v82")
v82_sec = """## v82 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v82 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v81 (DUR=195): gaps 17,511/17,302 s — (b) POR DEBAJO de 17,5 s por primera vez (nuevo mínimo de la serie; clasificación v19 reabierta y re-examinada: timing de foco del cliente bajo Xvfb, NO desviación del clon, sin parche), silencio ≥189 s 58a vez consecutiva, device_id SE MANTIENE en f51f922c 9a/10a pasada (sin reinicio nuevo de la VM en v82; derivación exacta pendiente), 2a absoluta (a) +25,901 s en banda (a 0,561 s del borde inferior); (b) +25,400 s EN BANDA (a 0,060 s del borde inferior — se mantiene en banda tras volver en v79b); sondas (b) una sola ejecución (lección v66 aplicada); latencia ui-updates (b) 753,8 ms, outlier sin efecto (supera el máximo de la serie 551,8 ms de v38b). Feed + Clerk 66a ventana: 3.5.4, JWKS 67a ventana sin rotación, X-Clerk-Cell ausente 45a vez, K07 normalizado byte-idéntico, K01 LM nueva generación 14:31:04 GMT Dec 6 ORD HIT con Age 101576 (34 líneas), K02 nueva generación 16:01:26 GMT SJC EXPIRED sin Age (34 líneas), K03 23 líneas sin Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v81 — 2026-12-07\n", v82_sec + "## v81 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v82 APLICADO")
