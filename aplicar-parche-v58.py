#!/usr/bin/env python3
"""Parche v58 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v58 es version de verificacion: sesion 3.5.4 vs
clon v57 (DUR=195, gaps 18,544/18,983 s, silencio 34a vez),
feed+Clerk 42a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v58 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en 5ed50dbd 7a/8a pasada (causa del cambio
verificada en v55; derivacion exacta pendiente, gap abierto).
La 2a absoluta (a) +26,424 s en banda (a 1,084 s del borde inferior;
v57a +25,417 s, el valor (a) mas ajustado de la serie); la (b)
+25,646 s en banda (a 0,306 s del borde inferior; v57b +25,896 s).
Texto heredado "(clon v56, ...)" de los scripts de sesion CORREGIDO
a "(clon v57, ...)" en el montaje de sesion-v58 (leccion v57).

P1 server.py: VERSION v57->v58 + entrada v58 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v57->v58
   + 18 comentarios "ya dice v57."->"ya dice v58.".
   Los demas "v57" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v57"->v58.
P4 README.md: titulo v57->v58 + seccion "## v58" antes de "## v57".

Backups .v57 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v57"))
        print(f"backup {f}.v57 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v57"',
                'VERSION = "dexter-clon-backend-v58"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v58 (sesión 3.5.4 vs v57, DUR=195: gaps 18,544/18,983 s,"
        " silencio ≥189 s 34a vez consecutiva, device_id SE MANTIENE en"
        " 5ed50dbd 7a/8a pasada (causa del cambio VERIFICADA en v55;"
        " derivación exacta pendiente), 2a absoluta (a) +26,424 s en banda"
        " (a 1,084 s del borde inferior; v57a +25,417 s); (b) +25,646 s"
        " en banda (a 0,306 s del borde inferior; v57b +25,896 s); feed +"
        " Clerk 42a ventana: 3.5.4, JWKS 43a ventana sin rotación,"
        " X-Clerk-Cell ausente 21a vez, K07 normalizado byte-idéntico;"
        " replay strict 273/5/18 sin regresión; tests 124/124, router"
        " 308/308, sin cambio):",
        1, "server.py historial v58")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v57", "dexter-clon-backend-v58",
                19, "test_server.py literales")
    t = replace(t, "ya dice v57.", "ya dice v58.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v57", "endpoints-estado.json v58",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v57",
                "# Clon del backend de Dexter Copilot — v58", 1,
                "README titulo")
    t = replace(
        t,
        "## v57 — 2026-12-07",
        "## v58 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v57 (DUR=195): gaps 18,544/18,983 s, silencio ≥189 s "
        "34a vez consecutiva, device_id SE MANTIENE en 5ed50dbd 7a/8a pasada "
        "(causa del cambio VERIFICADA en v55; derivación exacta pendiente), "
        "2a absoluta (a) +26,424 s en banda (a 1,084 s del borde inferior; "
        "v57a +25,417 s); (b) +25,646 s en banda (a 0,306 s del borde "
        "inferior; v57b +25,896 s). Feed + Clerk 42a ventana: 3.5.4, JWKS 43a "
        "ventana sin rotación (K01 sha 5d8dd15b, LM 16:25:11 GMT DEN, HIT; "
        "K02 nueva generación 05:15:05 GMT, DFW, EXPIRED), X-Clerk-Cell "
        "ausente 21a vez, K07 normalizado byte-idéntico, K03 vuelve a 23 "
        "líneas (Cache-Control recupera s-maxage/immutable, sin Expires:). "
        "Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests "
        "124/124, router 308/308. OpenAI/xAI siguen sin llegar; Clerk sin "
        "rotación.\n\n"
        "## v57 — 2026-12-07",
        1, "README seccion v58")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v57")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v58"' in s
    assert "dexter-clon-backend-v57" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v58") == 19
    assert ts.count("ya dice v58.") == 18
    assert "ya dice v57." not in ts
    print("PARCHE v58 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
