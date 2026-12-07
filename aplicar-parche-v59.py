#!/usr/bin/env python3
"""Parche v59 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v59 es version de verificacion: sesion 3.5.4 vs
clon v58 (DUR=195, gaps 18,578/18,782 s, silencio 35a vez),
feed+Clerk 43a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v59 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en 5ed50dbd 9a/10a pasada (causa del cambio
verificada en v55; derivacion exacta pendiente, gap abierto).
La 2a absoluta (a) +25,998 s en banda (a 0,658 s del borde inferior;
v58a +26,424 s); la (b) +26,312 s en banda (a 0,972 s del borde
inferior; v58b +25,646 s).
Texto heredado "(clon v57, ...)" de los scripts de sesion CORREGIDO
a "(clon v58, ...)" en el montaje de sesion-v59 (leccion v58).

P1 server.py: VERSION v58->v59 + entrada v59 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v58->v59
   + 18 comentarios "ya dice v58."->"ya dice v59.".
   Los demas "v58" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v58"->v59.
P4 README.md: titulo v58->v59 + seccion "## v59" antes de "## v58".

Backups .v58 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v58"))
        print(f"backup {f}.v58 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v58"',
                'VERSION = "dexter-clon-backend-v59"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v59 (sesión 3.5.4 vs v58, DUR=195: gaps 18,578/18,782 s,"
        " silencio ≥189 s 35a vez consecutiva, device_id SE MANTIENE en"
        " 5ed50dbd 9a/10a pasada (causa del cambio VERIFICADA en v55;"
        " derivación exacta pendiente), 2a absoluta (a) +25,998 s en banda"
        " (a 0,658 s del borde inferior; v58a +26,424 s); (b) +26,312 s"
        " en banda (a 0,972 s del borde inferior; v58b +25,646 s); feed +"
        " Clerk 43a ventana: 3.5.4, JWKS 44a ventana sin rotación,"
        " X-Clerk-Cell ausente 22a vez, K07 normalizado byte-idéntico;"
        " replay strict 273/5/18 sin regresión; tests 124/124, router"
        " 308/308, sin cambio):",
        1, "server.py historial v59")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v58", "dexter-clon-backend-v59",
                19, "test_server.py literales")
    t = replace(t, "ya dice v58.", "ya dice v59.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v58", "endpoints-estado.json v59",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v58",
                "# Clon del backend de Dexter Copilot — v59", 1,
                "README titulo")
    t = replace(
        t,
        "## v58 — 2026-12-07",
        "## v59 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v58 (DUR=195): gaps 18,578/18,782 s, silencio ≥189 s "
        "35a vez consecutiva, device_id SE MANTIENE en 5ed50dbd 9a/10a pasada "
        "(causa del cambio VERIFICADA en v55; derivación exacta pendiente), "
        "2a absoluta (a) +25,998 s en banda (a 0,658 s del borde inferior; "
        "v58a +26,424 s); (b) +26,312 s en banda (a 0,972 s del borde "
        "inferior; v58b +25,646 s). Feed + Clerk 43a ventana: 3.5.4, JWKS 44a "
        "ventana sin rotación (K01 sha 5d8dd15b, LM 16:25:11 GMT DEN, HIT, "
        "misma generación que v58; K02 nueva generación 05:34:11 GMT, SJC, "
        "HIT), X-Clerk-Cell ausente 22a vez, K07 normalizado byte-idéntico, "
        "K03 vuelve a 24 líneas (Cache-Control pierde s-maxage/immutable, "
        "reaparece Expires:). Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v58 — 2026-12-07",
        1, "README seccion v59")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v58")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v59"' in s
    assert "dexter-clon-backend-v58" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v59") == 19
    assert ts.count("ya dice v59.") == 18
    assert "ya dice v58." not in ts
    print("PARCHE v59 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
