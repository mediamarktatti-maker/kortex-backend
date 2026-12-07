#!/usr/bin/env python3
"""Aplica el parche v86 al clon Dexter (v85 -> v86).

Cambios (version de verificacion, sin cambio de comportamiento):
  P1 server.py VERSION v85->v86 + entrada v86 en el historial.
     Sin creditos nuevos de OpenAI/xAI (no se re-miden los endpoints
     de pago en v86 — el 429 fue de facturacion, no de rate-limit);
     B97/B109 siguen solo-proveedor y el realtime por Puter sigue
     NO APTO por plan de pago (medido en v66). G-06/G-07 siguen
     cerrados por el puente Puter. Sin test nuevo en v86 (mismo
     patron que v75/v77/v78/v79/v80/v81/v82/v83/v84/v85). Novedad v86: gap
     (b) 15,673 s — POR DEBAJO de 17,5 s por 1,827 s, NUEVO MINIMO de
     la serie (antes 17,302 s, v82b), tercera vez por debajo tras v82b
     y v85a; clasificacion v19 REABIERTA y re-examinada en §3.3 de la
     sesion (metodo de v19 §3.6, como en v82b y v85a: el gap se
     estrecha porque la 1a llego tarde, no porque el clon respondiera
     antes — sin parche); gap (a) 18,631 s por encima; 1a consulta (b)
     +14,843 s — NUEVO MAXIMO de la serie (antes +10,515 s, v85b);
     2a absoluta (b) +30,516 s POR ENCIMA de la banda por 0,516 s
     (1a vez que una (b) sale por arriba); device_id CAMBIA en v86
     (reinicio de la VM ~18:17:28 UTC — 6a verificacion de la causa
     G-13; (a) f51f922c 17a pasada, (b) rehecha ceb68954 1a pasada);
     silencio 62a vez consecutiva; la pasada (b) inicial se aborto
     por el reinicio del runtime/VM (t+130 s, sin fin.txt) y se
     rehecho completa con DB y logs frescos. Feed 70a ventana:
     X-Clerk-Cell AUSENTE en 6/6 (2a ventana consecutiva tras el
     parpadeo de v84); K01 LM retrocede a 14:31:04 GMT Dec 6 ORD HIT
     con Age 109536 (34 lineas), K02 nueva generacion 18:14:06 GMT
     LAX EXPIRED sin Age (34 lineas), K03 24 lineas CON Expires
     (forma oscilante).
  P2 tests/test_server.py: test_71 VERSION v86; 18 literales de
     cabecera v85->v86 + 18 comentarios "ya dice v85."->v86 (mismo
     bump que v64-v85: aplicar en el MISMO paso que el parche,
     leccion v65).
  P3 tests/run_tests.py prosa v85->v86.
  P4 README.md titulo v86 + seccion v86.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v85
con md5. Ancla del historial (leccion v67): el final de la ULTIMA
entrada (v85 termina en "...sin cambio):"). Leccion v85: verificar
el texto REAL de la linea antes de escribir el parche (la ancla
v83 llego MAL en el primer intento de v83; en v84 y v85 el parche
se aplico limpio al primer intento).
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v85")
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
s = rep(s, 'VERSION = "dexter-clon-backend-v85"',
        'VERSION = "dexter-clon-backend-v86"')

# P1b historial: anadir la entrada v86 al final de la linea del historial v85 (ancla unica v85)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "silencio ≥189 s 61a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v85: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("sin cambio):"), lines[i][-60:]
v86_hist = (" + v86 (version de verificacion, sin cambio de "
            "comportamiento: sin creditos nuevos de OpenAI/xAI — no se "
            "re-miden los endpoints de pago en v86 (el 429 fue de "
            "facturacion, no de rate-limit); B97/B109 siguen "
            "solo-proveedor y el realtime por Puter sigue NO APTO por "
            "plan de pago (medido en v66); G-06/G-07 siguen cerrados "
            "por el puente Puter; "
            "sesion 3.5.4 vs v85, DUR=195: gap (a) 18,631 s por encima, "
            "(b) 15,673 s — POR DEBAJO "
            "de 17,5 s por 1,827 s (NUEVO MINIMO de la serie, antes "
            "17,302 s, v82b; tercera vez por debajo tras v82b y v85a; "
            "clasificacion v19 REABIERTA y re-examinada en §3.3, "
            "timing de foco del cliente, sin parche), "
            "silencio ≥189 s 62a vez consecutiva, "
            "device_id CAMBIA "
            "en v86 (reinicio de la VM ~18:17:28 UTC, 6a verificacion "
            "de la causa G-13; (a) f51f922c 17a pasada, (b) rehecha "
            "ceb68954 1a pasada; derivacion exacta "
            "pendiente), 2a absoluta (a) "
            "+26,732 s en banda (a 1,392 s del borde inferior); (b) "
            "+30,516 s POR ENCIMA de la banda por 0,516 s (1a vez que "
            "una (b) sale por arriba); "
            "1a consulta (a) +8,101 s en rango y (b) +14,843 s — nuevo "
            "maximo de la serie (antes +10,515 s, v85b); "
            "pasada (b) inicial abortada por el reinicio del runtime/VM "
            "(t+130 s, sin fin.txt) y rehecha completa con DB y logs "
            "frescos; sondas (b) una sola "
            "ejecucion (leccion v66 aplicada); "
            "feed + Clerk 70a ventana: 3.5.4, JWKS 71a ventana sin "
            "rotacion, X-Clerk-Cell AUSENTE en 6/6 (2a ventana "
            "consecutiva tras el parpadeo de v84), K07 normalizado "
            "byte-identico, K01 LM retrocede a 14:31:04 GMT Dec 6 ORD "
            "HIT con Age 109536 (34 lineas), K02 nueva generacion "
            "18:14:06 GMT LAX EXPIRED sin Age (34 lineas), K03 24 lineas "
            "CON Expires (forma oscilante); "
            "replay strict "
            "273/5/18 sin regresion; tests 131/131, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v86_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v86 (primero: es 1 de los 19 literales v85)
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v85")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v86")')

# P2b 18 literales de cabecera v85->v86 + 18 comentarios "ya dice v85."->v86
_n85 = t.count('"dexter-clon-backend-v85"')
assert _n85 == 18, f"literales cabecera v85: {_n85}"
t = t.replace('"dexter-clon-backend-v85"', '"dexter-clon-backend-v86"')
_ncom = t.count('ya dice v85.')
assert _ncom == 18, f"comentarios ya dice v85: {_ncom}"
t = t.replace('ya dice v85.', 'ya dice v86.')

tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v85", "endpoints-estado.json v86")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v85",
        "# Clon del backend de Dexter Copilot — v86")
v86_sec = """## v86 — 2026-12-07

Versión de verificación, sin cambio de comportamiento: sin créditos nuevos de OpenAI/xAI — no se re-miden los endpoints de pago en v86 (el 429 fue de facturación, no de rate-limit); B97/B109 siguen solo-proveedor y el realtime por Puter sigue NO APTO por plan de pago (medido en v66). G-06/G-07 siguen cerrados por el puente Puter. Sesión 3.5.4 vs v85 (DUR=195): gap (a) 18,631 s por encima, (b) 15,673 s — POR DEBAJO de 17,5 s por 1,827 s (NUEVO MÍNIMO de la serie, antes 17,302 s, v82b; tercera vez por debajo tras v82b y v85a; clasificación v19 REABIERTA y re-examinada en §3.3 de la sesión con el método de v19 §3.6, como en v82b y v85a: el gap se estrecha porque la 1ª llegó tarde, no porque el clon respondiera antes — sin parche), silencio ≥189 s 62a vez consecutiva, device_id CAMBIA en v86 (reinicio de la VM ~18:17:28 UTC, 6ª verificación de la causa G-13; (a) f51f922c 17ª pasada, (b) rehecha ceb68954 1ª pasada; derivación exacta pendiente), 2a absoluta (a) +26,732 s en banda (a 1,392 s del borde inferior); (b) +30,516 s POR ENCIMA de la banda por 0,516 s (1ª vez que una (b) sale por arriba); 1a consulta (a) +8,101 s en rango y (b) +14,843 s — nuevo máximo de la serie (antes +10,515 s, v85b); pasada (b) inicial abortada por el reinicio del runtime/VM (t+130 s, sin fin.txt) y rehecha completa con DB y logs frescos; sondas (b) una sola ejecución (lección v66 aplicada); latencias en rango, sin outlier nuevo (máximo de la serie sigue 753,8 ms de v82b). Feed + Clerk 70a ventana: 3.5.4, JWKS 71a ventana sin rotación, X-Clerk-Cell AUSENTE en 6/6 (2ª ventana consecutiva tras el parpadeo de v84), K07 normalizado byte-idéntico, K01 LM retrocede a 14:31:04 GMT Dec 6 ORD HIT con Age 109536 (34 líneas), K02 nueva generación 18:14:06 GMT LAX EXPIRED sin Age (34 líneas), K03 24 líneas CON Expires (forma oscilante). Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 131/131, router 308/308.

"""
d = rep(d, "## v85 — 2026-12-07\n", v86_sec + "## v85 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v86 APLICADO")
