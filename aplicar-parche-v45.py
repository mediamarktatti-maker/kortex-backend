#!/usr/bin/env python3
"""Parche v45 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v45 es version de verificacion: sesion 3.5.4 vs
clon v44 (DUR=195, gaps 18,539/18,966 s, silencio 21a vez),
feed+Clerk 29a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v45 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier).

P1 server.py: VERSION v44->v45 + entrada v45 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v44->v45
   + 18 comentarios "ya dice v44."->"ya dice v45.".
   Los demas "v44" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v44"->v45.
P4 README.md: titulo v44->v45 + seccion "## v45" antes de "## v44".

Backups .v44 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v44"))
        print(f"backup {f}.v44 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v44"',
                'VERSION = "dexter-clon-backend-v45"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v45 (sesión 3.5.4 vs v44, DUR=195: gaps 18,539/18,966 s,"
        " silencio ≥189 s 21a vez consecutiva, device_id se mantiene en"
        " 987207e7 13a/14a pasada consecutiva, 2a absoluta (b) +25,795 s"
        " en banda (a 0,455 s del borde inferior); feed + Clerk 29a"
        " ventana: 3.5.4, JWKS 30a ventana sin rotación, X-Clerk-Cell"
        " ausente 8a vez, K07 normalizado byte-idéntico; replay strict"
        " 273/5/18 sin regresión; tests 124/124, router 308/308,"
        " sin cambio):",
        1, "server.py historial v45")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v44", "dexter-clon-backend-v45",
                19, "test_server.py literales")
    t = replace(t, "ya dice v44.", "ya dice v45.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v44", "endpoints-estado.json v45",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v44",
                "# Clon del backend de Dexter Copilot — v45", 1,
                "README titulo")
    t = replace(
        t,
        "## v44 — 2026-12-07",
        "## v45 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v44 (DUR=195): gaps 18,539/18,966 s, silencio ≥189 s "
        "21a vez consecutiva, device_id se mantiene en 987207e7 13a/14a pasada "
        "consecutiva, 2a absoluta (b) +25,795 s en banda (a 0,455 s del borde "
        "inferior; v44b +27,278 s, v43b +25,562 s). Feed + Clerk 29a ventana: "
        "3.5.4, JWKS 30a ventana sin rotación (LM K01 misma generación 11:48:28 "
        "GMT, PoP ATL HIT; K02 nueva generación 01:10:10 GMT, MIA HIT), "
        "X-Clerk-Cell ausente 8a vez, K07 normalizado byte-idéntico. "
        "Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 124/124, "
        "router 308/308. OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v44 — 2026-12-07",
        1, "README seccion v45")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v44")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v45"' in s
    assert "dexter-clon-backend-v44" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v45") == 19
    assert ts.count("ya dice v45.") == 18
    assert "ya dice v44." not in ts
    print("PARCHE v45 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
