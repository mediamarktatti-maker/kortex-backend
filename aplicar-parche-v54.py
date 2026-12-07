#!/usr/bin/env python3
"""Parche v54 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v54 es version de verificacion: sesion 3.5.4 vs
clon v53 (DUR=195, gaps 19,105/18,734 s, silencio 30a vez),
feed+Clerk 38a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v54 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). Texto heredado
"(clon v52, ...)" de los scripts de sesion CORREGIDO a "(clon v53,
...)" en el montaje de sesion-v54 (leccion v53).

P1 server.py: VERSION v53->v54 + entrada v54 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v53->v54
   + 18 comentarios "ya dice v53."->"ya dice v54.".
   Los demas "v53" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v53"->v54.
P4 README.md: titulo v53->v54 + seccion "## v54" antes de "## v53".

Backups .v53 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v53"))
        print(f"backup {f}.v53 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v53"',
                'VERSION = "dexter-clon-backend-v54"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v54 (sesión 3.5.4 vs v53, DUR=195: gaps 19,105/18,734 s,"
        " silencio ≥189 s 30a vez consecutiva, device_id se mantiene en"
        " 987207e7 31a/32a pasada consecutiva, 2a absoluta (b) +25,908 s"
        " en banda (a 0,568 s del borde inferior; v53b +25,740 s);"
        " feed + Clerk 38a ventana: 3.5.4, JWKS 39a ventana sin"
        " rotación, X-Clerk-Cell ausente 17a vez, K07 normalizado"
        " byte-idéntico; replay strict 273/5/18 sin regresión; tests"
        " 124/124, router 308/308, sin cambio):",
        1, "server.py historial v54")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v53", "dexter-clon-backend-v54",
                19, "test_server.py literales")
    t = replace(t, "ya dice v53.", "ya dice v54.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v53", "endpoints-estado.json v54",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v53",
                "# Clon del backend de Dexter Copilot — v54", 1,
                "README titulo")
    t = replace(
        t,
        "## v53 — 2026-12-07",
        "## v54 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v53 (DUR=195): gaps 19,105/18,734 s, silencio ≥189 s "
        "30a vez consecutiva, device_id se mantiene en 987207e7 31a/32a pasada "
        "consecutiva, 2a absoluta (b) +25,908 s en banda (a 0,568 s del borde "
        "inferior; v53b +25,740 s). Feed + Clerk 38a ventana: "
        "3.5.4, JWKS 39a ventana sin rotación (K01 sha 5d8dd15b, LM 16:25:11 "
        "GMT DEN, HIT; K02 nueva generación 04:02:28 GMT, ATL "
        "HIT), X-Clerk-Cell ausente 17a vez, K07 normalizado "
        "byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v53 — 2026-12-07",
        1, "README seccion v54")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v53")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v54"' in s
    assert "dexter-clon-backend-v53" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v54") == 19
    assert ts.count("ya dice v54.") == 18
    assert "ya dice v53." not in ts
    print("PARCHE v54 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
