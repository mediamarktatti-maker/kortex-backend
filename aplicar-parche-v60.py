#!/usr/bin/env python3
"""Parche v60 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v60 es version de verificacion: sesion 3.5.4 vs
clon v59 (DUR=195, gaps 18,635/18,905 s, silencio 36a vez),
feed+Clerk 44a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v60 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en 5ed50dbd 11a/12a pasada (causa del cambio
verificada en v55; derivacion exacta pendiente, gap abierto).
La 2a absoluta (a) +27,663 s en banda (a 2,323 s del borde inferior;
v59a +25,998 s); la (b) +26,133 s en banda (a 0,793 s del borde
inferior; v59b +26,312 s).
Texto heredado "(clon v58, ...)" de los scripts de sesion CORREGIDO
a "(clon v59, ...)" en el montaje de sesion-v60 (leccion v59).

P1 server.py: VERSION v59->v60 + entrada v60 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v59->v60
   + 18 comentarios "ya dice v59."->"ya dice v60.".
   Los demas "v59" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v59"->v60.
P4 README.md: titulo v59->v60 + seccion "## v60" antes de "## v59".

Backups .v59 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v59"))
        print(f"backup {f}.v59 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v59"',
                'VERSION = "dexter-clon-backend-v60"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v60 (sesión 3.5.4 vs v59, DUR=195: gaps 18,635/18,905 s,"
        " silencio ≥189 s 36a vez consecutiva, device_id SE MANTIENE en"
        " 5ed50dbd 11a/12a pasada (causa del cambio VERIFICADA en v55;"
        " derivación exacta pendiente), 2a absoluta (a) +27,663 s en banda"
        " (a 2,323 s del borde inferior; v59a +25,998 s); (b) +26,133 s"
        " en banda (a 0,793 s del borde inferior; v59b +26,312 s); feed +"
        " Clerk 44a ventana: 3.5.4, JWKS 45a ventana sin rotación,"
        " X-Clerk-Cell ausente 23a vez, K07 normalizado byte-idéntico;"
        " replay strict 273/5/18 sin regresión; tests 124/124, router"
        " 308/308, sin cambio):",
        1, "server.py historial v60")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v59", "dexter-clon-backend-v60",
                19, "test_server.py literales")
    t = replace(t, "ya dice v59.", "ya dice v60.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v59", "endpoints-estado.json v60",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v59",
                "# Clon del backend de Dexter Copilot — v60", 1,
                "README titulo")
    t = replace(
        t,
        "## v59 — 2026-12-07",
        "## v60 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v59 (DUR=195): gaps 18,635/18,905 s, silencio ≥189 s "
        "36a vez consecutiva, device_id SE MANTIENE en 5ed50dbd 11a/12a pasada "
        "(causa del cambio VERIFICADA en v55; derivación exacta pendiente), "
        "2a absoluta (a) +27,663 s en banda (a 2,323 s del borde inferior; "
        "v59a +25,998 s); (b) +26,133 s en banda (a 0,793 s del borde "
        "inferior; v59b +26,312 s). Feed + Clerk 44a ventana: 3.5.4, JWKS 45a "
        "ventana sin rotación (K01 sha 5d8dd15b, LM 16:25:11 GMT DEN, HIT, "
        "misma generación que v59; K02 nueva generación 05:52:38 GMT, MIA, "
        "EXPIRED), X-Clerk-Cell ausente 23a vez, K07 normalizado byte-idéntico, "
        "K03 24 líneas. Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v59 — 2026-12-07",
        1, "README seccion v60")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v59")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v60"' in s
    assert "dexter-clon-backend-v59" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v60") == 19
    assert ts.count("ya dice v60.") == 18
    assert "ya dice v59." not in ts
    print("PARCHE v60 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
