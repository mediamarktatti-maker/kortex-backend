#!/usr/bin/env python3
"""Parche v64 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v64 es version de verificacion: sesion 3.5.4 vs
clon v63 (DUR=195, gaps 18,693/18,934 s, silencio 40a vez),
feed+Clerk 48a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v64 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en b95bed3a 7a/8a pasada (sin reinicio nuevo
en v64: /etc/machine-id sigue con mtime 05:51:43, valor c4cde962...;
derivacion exacta pendiente, gap abierto; avance en estabilidad,
no cierre).
La 2a absoluta (a) +27,295 s en banda (a 1,955 s del borde inferior;
v63a +26,705 s); la (b) +25,968 s en banda (a 0,628 s del borde
inferior; v63b +26,584 s).
Texto heredado "(clon v62, ...)" de los scripts de sesion CORREGIDO
a "(clon v63, ...)" en el montaje de sesion-v64 (leccion v62).

P1 server.py: VERSION v63->v64 + entrada v64 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v63->v64
   + 18 comentarios "ya dice v63."->"ya dice v64.".
   Los demas "v63" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v63"->v64.
P4 README.md: titulo v63->v64 + seccion "## v64" antes de "## v63".

Backups .v63 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v63"))
        print(f"backup {f}.v63 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v63"',
                'VERSION = "dexter-clon-backend-v64"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v64 (sesión 3.5.4 vs v63, DUR=195: gaps 18,693/18,934 s,"
        " silencio ≥189 s 40a vez consecutiva, device_id SE MANTIENE"
        " en b95bed3a 7a/8a pasada (sin reinicio nuevo en v64;"
        " derivación exacta pendiente), 2a absoluta (a) +27,295 s en"
        " banda (a 1,955 s del borde inferior; v63a +26,705 s); (b)"
        " +25,968 s en banda (a 0,628 s del borde inferior; v63b"
        " +26,584 s); feed + Clerk 48a ventana: 3.5.4, JWKS 49a"
        " ventana sin rotación, X-Clerk-Cell ausente 27a vez, K07"
        " normalizado byte-idéntico, K01 LM retrocede a 11:48:28 GMT"
        " EWR HIT con Age 69970 (34 líneas), K02 nueva generación"
        " 07:14:41 GMT IAD EXPIRED sin Age (34 líneas), K03 23 líneas;"
        " replay strict 273/5/18 sin regresión; tests"
        " 124/124, router 308/308, sin cambio):",
        1, "server.py historial v64")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v63", "dexter-clon-backend-v64",
                19, "test_server.py literales")
    t = replace(t, "ya dice v63.", "ya dice v64.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v63", "endpoints-estado.json v64",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v63",
                "# Clon del backend de Dexter Copilot — v64", 1,
                "README titulo")
    t = replace(
        t,
        "## v63 — 2026-12-07",
        "## v64 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v63 (DUR=195): gaps 18,693/18,934 s, silencio ≥189 s "
        "40a vez consecutiva, device_id SE MANTIENE en b95bed3a 7a/8a pasada "
        "(sin reinicio nuevo en v64; derivación exacta pendiente), 2a absoluta "
        "(a) +27,295 s en banda (a 1,955 s del borde inferior; v63a +26,705 s); "
        "(b) +25,968 s en banda (a 0,628 s del borde inferior; v63b +26,584 s). "
        "Feed + Clerk 48a ventana: 3.5.4, JWKS 49a ventana sin rotación "
        "(K01 sha 5d8dd15b, LM retrocede a 11:48:28 GMT Dec 6, EWR, HIT, Age 69970 — 34 líneas; "
        "K02 nueva generación 07:14:41 GMT, IAD, EXPIRED, sin Age — 34 líneas), X-Clerk-Cell ausente "
        "27a vez, K07 normalizado byte-idéntico, K03 23 líneas. Replay strict "
        "273/5/18, dev 115/163/18, sin regresión. Tests 124/124, router 308/308. "
        "OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v63 — 2026-12-07",
        1, "README seccion v64")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v63")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v64"' in s
    assert "dexter-clon-backend-v63" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v64") == 19
    assert ts.count("ya dice v64.") == 18
    assert "ya dice v63." not in ts
    print("PARCHE v64 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
