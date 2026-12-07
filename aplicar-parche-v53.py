#!/usr/bin/env python3
"""Parche v53 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v53 es version de verificacion: sesion 3.5.4 vs
clon v52 (DUR=195, gaps 18,588/18,830 s, silencio 29a vez),
feed+Clerk 37a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v53 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). Texto heredado
"(clon v51, ...)" de los scripts de sesion CORREGIDO a "(clon v52,
...)" en el montaje de sesion-v53 (leccion v52).

P1 server.py: VERSION v52->v53 + entrada v53 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v52->v53
   + 18 comentarios "ya dice v52."->"ya dice v53.".
   Los demas "v52" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v52"->v53.
P4 README.md: titulo v52->v53 + seccion "## v53" antes de "## v52".

Backups .v52 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v52"))
        print(f"backup {f}.v52 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v52"',
                'VERSION = "dexter-clon-backend-v53"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v53 (sesión 3.5.4 vs v52, DUR=195: gaps 18,588/18,830 s,"
        " silencio ≥189 s 29a vez consecutiva, device_id se mantiene en"
        " 987207e7 29a/30a pasada consecutiva, 2a absoluta (b) +25,740 s"
        " en banda (a 0,400 s del borde inferior; v52b +24,903 s por"
        " debajo); feed + Clerk 37a ventana: 3.5.4, JWKS 38a ventana sin"
        " rotación, X-Clerk-Cell ausente 16a vez, K07 normalizado"
        " byte-idéntico; replay strict 273/5/18 sin regresión; tests"
        " 124/124, router 308/308, sin cambio):",
        1, "server.py historial v53")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v52", "dexter-clon-backend-v53",
                19, "test_server.py literales")
    t = replace(t, "ya dice v52.", "ya dice v53.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v52", "endpoints-estado.json v53",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v52",
                "# Clon del backend de Dexter Copilot — v53", 1,
                "README titulo")
    t = replace(
        t,
        "## v52 — 2026-12-07",
        "## v53 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v52 (DUR=195): gaps 18,588/18,830 s, silencio ≥189 s "
        "29a vez consecutiva, device_id se mantiene en 987207e7 29a/30a pasada "
        "consecutiva, 2a absoluta (b) +25,740 s en banda (a 0,400 s del borde "
        "inferior; v52b +24,903 s por debajo). Feed + Clerk 37a ventana: "
        "3.5.4, JWKS 38a ventana sin rotación (K01 sha 5d8dd15b, LM 14:31:04 "
        "GMT ORD, HIT; K02 nueva generación 03:42:14 GMT, DEN "
        "HIT), X-Clerk-Cell ausente 16a vez, K07 normalizado "
        "byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v52 — 2026-12-07",
        1, "README seccion v53")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v52")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v53"' in s
    assert "dexter-clon-backend-v52" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v53") == 19
    assert ts.count("ya dice v53.") == 18
    assert "ya dice v52." not in ts
    print("PARCHE v53 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
