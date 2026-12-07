#!/usr/bin/env python3
"""Parche v48 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v48 es version de verificacion: sesion 3.5.4 vs
clon v47 (DUR=195, gaps 18,764/18,912 s, silencio 24a vez),
feed+Clerk 32a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v48 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). Texto heredado
"(clon v45, ...)" de los scripts de sesion CORREGIDO a "(clon v47,
...)" en el montaje de sesion-v48 (leccion v47).

P1 server.py: VERSION v47->v48 + entrada v48 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v47->v48
   + 18 comentarios "ya dice v47."->"ya dice v48.".
   Los demas "v47" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v47"->v48.
P4 README.md: titulo v47->v48 + seccion "## v48" antes de "## v47".

Backups .v47 con md5 verificados antes y despues. Cada
sustitucion verifica count() contra el texto ORIGINAL antes de
aplicarla (lecciones v41/v42/v43).
"""
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = ["server.py", "tests/test_server.py", "tests/run_tests.py", "README.md"]


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def replace(text, viejo, nuevo, count, donde):
    n = text.count(viejo)
    assert n == count, f"{donde}: ancla {viejo[:60]!r} count={n} esperado {count}"
    return text.replace(viejo, nuevo)


def main():
    orig = {}
    for f in FILES:
        p = ROOT / f
        orig[f] = md5(p)
        shutil.copy2(p, ROOT / (f + ".v47"))
        print(f"backup {f}.v47 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v47"',
                'VERSION = "dexter-clon-backend-v48"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v48 (sesión 3.5.4 vs v47, DUR=195: gaps 18,764/18,912 s,"
        " silencio ≥189 s 24a vez consecutiva, device_id se mantiene en"
        " 987207e7 19a/20a pasada consecutiva, 2a absoluta (b) +25,390 s"
        " en banda (a 0,050 s del borde inferior; v47b +25,499 s); feed +"
        " Clerk 32a ventana: 3.5.4, JWKS 33a ventana sin rotación,"
        " X-Clerk-Cell ausente 11a vez, K07 normalizado byte-idéntico;"
        " replay strict 273/5/18 sin regresión; tests 124/124, router"
        " 308/308, sin cambio):",
        1, "server.py historial v48")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v47", "dexter-clon-backend-v48",
                19, "test_server.py literales")
    t = replace(t, "ya dice v47.", "ya dice v48.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v47", "endpoints-estado.json v48",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v47",
                "# Clon del backend de Dexter Copilot — v48", 1,
                "README titulo")
    t = replace(
        t,
        "## v47 — 2026-12-07",
        "## v48 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v47 (DUR=195): gaps 18,764/18,912 s, silencio ≥189 s "
        "24a vez consecutiva, device_id se mantiene en 987207e7 19a/20a pasada "
        "consecutiva, 2a absoluta (b) +25,390 s en banda (a 0,050 s del borde "
        "inferior; v47b +25,499 s, a 0,159 s). Feed + Clerk 32a ventana: "
        "3.5.4, JWKS 33a ventana sin rotación (K01 sha 5d8dd15b, LM 16:05:06 "
        "GMT, PoP DFW HIT; K02 nueva generación 02:03:50 GMT, SEA HIT), "
        "X-Clerk-Cell ausente 11a vez, K07 normalizado byte-idéntico. "
        "Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 124/124, "
        "router 308/308. OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v47 — 2026-12-07",
        1, "README seccion v48")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v47")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v48"' in s
    assert "dexter-clon-backend-v47" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v48") == 19
    assert ts.count("ya dice v48.") == 18
    assert "ya dice v47." not in ts
    print("PARCHE v48 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
