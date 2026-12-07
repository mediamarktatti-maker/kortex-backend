#!/usr/bin/env python3
"""Parche v56 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v56 es version de verificacion: sesion 3.5.4 vs
clon v55 (DUR=195, gaps 19,025/18,967 s, silencio 32a vez),
feed+Clerk 40a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v56 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en 5ed50dbd 3a/4a pasada (causa del cambio
verificada en v55; derivacion exacta pendiente, gap abierto).
La 2a absoluta (a) VUELVE A LA BANDA (+26,865 s; en v55 +32,644 s
por encima); la (b) sigue en banda (+26,266 s, a 0,926 s del borde).
Texto heredado "(clon v54, ...)" de los scripts de sesion CORREGIDO
a "(clon v55, ...)" en el montaje de sesion-v56 (leccion v55).

P1 server.py: VERSION v55->v56 + entrada v56 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v55->v56
   + 18 comentarios "ya dice v55."->"ya dice v56.".
   Los demas "v55" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v55"->v56.
P4 README.md: titulo v55->v56 + seccion "## v56" antes de "## v55".

Backups .v55 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v55"))
        print(f"backup {f}.v55 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v55"',
                'VERSION = "dexter-clon-backend-v56"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v56 (sesión 3.5.4 vs v55, DUR=195: gaps 19,025/18,967 s,"
        " silencio ≥189 s 32a vez consecutiva, device_id SE MANTIENE en"
        " 5ed50dbd 3a/4a pasada (causa del cambio VERIFICADA en v55;"
        " derivación exacta pendiente), 2a absoluta (a) +26,865 s VUELVE"
        " A LA BANDA (v55a +32,644 s por encima); (b) +26,266 s en banda"
        " (a 0,926 s del borde inferior; v55b +25,360 s); feed + Clerk 40a"
        " ventana: 3.5.4, JWKS 41a ventana sin rotación, X-Clerk-Cell"
        " ausente 19a vez, K07 normalizado byte-idéntico; replay strict"
        " 273/5/18 sin regresión; tests 124/124, router 308/308, sin cambio):",
        1, "server.py historial v56")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v55", "dexter-clon-backend-v56",
                19, "test_server.py literales")
    t = replace(t, "ya dice v55.", "ya dice v56.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v55", "endpoints-estado.json v56",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v55",
                "# Clon del backend de Dexter Copilot — v56", 1,
                "README titulo")
    t = replace(
        t,
        "## v55 — 2026-12-07",
        "## v56 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v55 (DUR=195): gaps 19,025/18,967 s, silencio ≥189 s "
        "32a vez consecutiva, device_id SE MANTIENE en 5ed50dbd 3a/4a pasada "
        "(causa del cambio VERIFICADA en v55; derivación exacta pendiente), "
        "2a absoluta (a) +26,865 s VUELVE A LA BANDA (v55a +32,644 s por "
        "encima); (b) +26,266 s en banda (a 0,926 s del borde inferior; "
        "v55b +25,360 s). Feed + Clerk 40a ventana: 3.5.4, JWKS 41a ventana "
        "sin rotación (K01 sha 5d8dd15b, LM 13:47:07 GMT SJC, HIT; K02 nueva "
        "generación 04:32:30 GMT, DEN, HIT), X-Clerk-Cell ausente 19a vez, "
        "K07 normalizado byte-idéntico. Replay strict 273/5/18, dev "
        "115/163/18, sin regresión. Tests 124/124, router 308/308. "
        "OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v55 — 2026-12-07",
        1, "README seccion v56")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v55")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v56"' in s
    assert "dexter-clon-backend-v55" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v56") == 19
    assert ts.count("ya dice v56.") == 18
    assert "ya dice v55." not in ts
    print("PARCHE v56 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
