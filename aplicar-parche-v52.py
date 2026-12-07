#!/usr/bin/env python3
"""Parche v52 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v52 es version de verificacion: sesion 3.5.4 vs
clon v51 (DUR=195, gaps 18,974/18,795 s, silencio 28a vez),
feed+Clerk 36a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v52 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). Texto heredado
"(clon v50, ...)" de los scripts de sesion CORREGIDO a "(clon v51,
...)" en el montaje de sesion-v52 (leccion v51).

P1 server.py: VERSION v51->v52 + entrada v52 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v51->v52
   + 18 comentarios "ya dice v51."->"ya dice v52.".
   Los demas "v51" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v51"->v52.
P4 README.md: titulo v51->v52 + seccion "## v52" antes de "## v51".

Backups .v51 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v51"))
        print(f"backup {f}.v51 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v51"',
                'VERSION = "dexter-clon-backend-v52"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v52 (sesión 3.5.4 vs v51, DUR=195: gaps 18,974/18,795 s,"
        " silencio ≥189 s 28a vez consecutiva, device_id se mantiene en"
        " 987207e7 27a/28a pasada consecutiva, 2a absoluta (b) +24,903 s"
        " POR DEBAJO de la banda por 0,437 s (2a vez tras v39b); feed +"
        " Clerk 36a ventana: 3.5.4, JWKS 37a ventana sin rotación,"
        " X-Clerk-Cell ausente 15a vez, K07 normalizado byte-idéntico;"
        " replay strict 273/5/18 sin regresión; tests 124/124, router"
        " 308/308, sin cambio):",
        1, "server.py historial v52")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v51", "dexter-clon-backend-v52",
                19, "test_server.py literales")
    t = replace(t, "ya dice v51.", "ya dice v52.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v51", "endpoints-estado.json v52",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v51",
                "# Clon del backend de Dexter Copilot — v52", 1,
                "README titulo")
    t = replace(
        t,
        "## v51 — 2026-12-07",
        "## v52 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v51 (DUR=195): gaps 18,974/18,795 s, silencio ≥189 s "
        "28a vez consecutiva, device_id se mantiene en 987207e7 27a/28a pasada "
        "consecutiva, 2a absoluta (b) +24,903 s POR DEBAJO de la banda por "
        "0,437 s (2a vez tras v39b +25,184 s). Feed + Clerk 36a ventana: "
        "3.5.4, JWKS 37a ventana sin rotación (K01 sha 5d8dd15b, LM 14:31:04 "
        "GMT ORD, HIT; K02 nueva generación 03:25:37 GMT, EWR "
        "HIT), X-Clerk-Cell ausente 15a vez, K07 normalizado "
        "byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v51 — 2026-12-07",
        1, "README seccion v52")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v51")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v52"' in s
    assert "dexter-clon-backend-v51" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v52") == 19
    assert ts.count("ya dice v52.") == 18
    assert "ya dice v51." not in ts
    print("PARCHE v52 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
