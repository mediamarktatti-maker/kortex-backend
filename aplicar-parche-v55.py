#!/usr/bin/env python3
"""Parche v55 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v55 es version de verificacion: sesion 3.5.4 vs
clon v54 (DUR=195, gaps 17,598/19,065 s, silencio 31a vez),
feed+Clerk 39a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v55 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier), salvo el AVANCE
PARCIAL de G-13: el device_id CAMBIA a 5ed50dbd... y su causa queda
VERIFICADA (reinicio de la VM 04:10:11 UTC regenero /etc/machine-id);
la derivacion exacta sigue sin verificar, asi que G-13 sigue abierto.
Texto heredado "(clon v53, ...)" de los scripts de sesion CORREGIDO
a "(clon v54, ...)" en el montaje de sesion-v55 (leccion v54).

P1 server.py: VERSION v54->v55 + entrada v55 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v54->v55
   + 18 comentarios "ya dice v54."->"ya dice v55.".
   Los demas "v54" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v54"->v55.
P4 README.md: titulo v54->v55 + seccion "## v55" antes de "## v54".

Backups .v54 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v54"))
        print(f"backup {f}.v54 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v54"',
                'VERSION = "dexter-clon-backend-v55"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v55 (sesión 3.5.4 vs v54, DUR=195: gaps 17,598/19,065 s,"
        " silencio ≥189 s 31a vez consecutiva, device_id CAMBIA a"
        " 5ed50dbd 1a/2a pasada (causa VERIFICADA: reinicio VM 04:10:11"
        " UTC regeneró /etc/machine-id; derivación exacta pendiente),"
        " 2a absoluta (b) +25,360 s en banda (a 0,020 s del borde"
        " inferior; v54b +25,908 s); (a) +32,644 s por encima de la"
        " banda por 1a vez; feed + Clerk 39a ventana: 3.5.4, JWKS 40a"
        " ventana sin rotación, X-Clerk-Cell ausente 18a vez, K07"
        " normalizado byte-idéntico; replay strict 273/5/18 sin"
        " regresión; tests 124/124, router 308/308, sin cambio):",
        1, "server.py historial v55")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v54", "dexter-clon-backend-v55",
                19, "test_server.py literales")
    t = replace(t, "ya dice v54.", "ya dice v55.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v54", "endpoints-estado.json v55",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v54",
                "# Clon del backend de Dexter Copilot — v55", 1,
                "README titulo")
    t = replace(
        t,
        "## v54 — 2026-12-07",
        "## v55 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v54 (DUR=195): gaps 17,598/19,065 s, silencio ≥189 s "
        "31a vez consecutiva, device_id CAMBIA a 5ed50dbd 1a/2a pasada "
        "(causa VERIFICADA: reinicio VM 04:10:11 UTC regeneró "
        "/etc/machine-id; derivación exacta pendiente), 2a absoluta (b) "
        "+25,360 s en banda (a 0,020 s del borde inferior; v54b +25,908 s), "
        "(a) +32,644 s por encima de la banda por 1a vez. Feed + Clerk 39a "
        "ventana: 3.5.4, JWKS 40a ventana sin rotación (K01 sha 5d8dd15b, LM "
        "14:31:04 GMT ORD, HIT; K02 nueva generación 04:14:09 GMT, SJC "
        "EXPIRED), X-Clerk-Cell ausente 18a vez, K07 normalizado "
        "byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin "
        "regresión. Tests 124/124, router 308/308. OpenAI/xAI siguen sin "
        "llegar; Clerk sin rotación.\n\n"
        "## v54 — 2026-12-07",
        1, "README seccion v55")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v54")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v55"' in s
    assert "dexter-clon-backend-v54" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v55") == 19
    assert ts.count("ya dice v55.") == 18
    assert "ya dice v54." not in ts
    print("PARCHE v55 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
