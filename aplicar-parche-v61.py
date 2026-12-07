#!/usr/bin/env python3
"""Parche v61 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v61 es version de verificacion: sesion 3.5.4 vs
clon v60 (DUR=195, gaps 18,665/18,847 s, silencio 37a vez),
feed+Clerk 45a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v61 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id CAMBIA a b95bed3a 1a/2a pasada (causa VERIFICADA, misma
que en v55: reinicio VM 05:51 UTC -> /etc/machine-id regenerado;
derivacion exacta pendiente, gap abierto; contador de estabilidad
reiniciado).
La 2a absoluta (a) +29,326 s en banda (a 0,674 s del borde SUPERIOR;
v60a +27,663 s); la (b) +25,800 s en banda (a 0,460 s del borde
inferior; v60b +26,133 s).
Texto heredado "(clon v59, ...)" de los scripts de sesion CORREGIDO
a "(clon v60, ...)" en el montaje de sesion-v61 (leccion v60).

P1 server.py: VERSION v60->v61 + entrada v61 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v60->v61
   + 18 comentarios "ya dice v60."->"ya dice v61.".
   Los demas "v60" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v60"->v61.
P4 README.md: titulo v60->v61 + seccion "## v61" antes de "## v60".

Backups .v60 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v60"))
        print(f"backup {f}.v60 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v60"',
                'VERSION = "dexter-clon-backend-v61"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v61 (sesión 3.5.4 vs v60, DUR=195: gaps 18,665/18,847 s,"
        " silencio ≥189 s 37a vez consecutiva, device_id CAMBIA a"
        " b95bed3a 1a/2a pasada (reinicio VM 05:51 UTC, /etc/machine-id"
        " regenerado; derivación exacta pendiente), 2a absoluta (a)"
        " +29,326 s en banda (a 0,674 s del borde SUPERIOR; v60a"
        " +27,663 s); (b) +25,800 s en banda (a 0,460 s del borde"
        " inferior; v60b +26,133 s); feed + Clerk 45a ventana: 3.5.4,"
        " JWKS 46a ventana sin rotación, X-Clerk-Cell ausente 24a vez,"
        " K07 normalizado byte-idéntico, K03 23 líneas (reordenamiento"
        " revertido); replay strict 273/5/18 sin regresión; tests"
        " 124/124, router 308/308, sin cambio):",
        1, "server.py historial v61")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v60", "dexter-clon-backend-v61",
                19, "test_server.py literales")
    t = replace(t, "ya dice v60.", "ya dice v61.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v60", "endpoints-estado.json v61",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v60",
                "# Clon del backend de Dexter Copilot — v61", 1,
                "README titulo")
    t = replace(
        t,
        "## v60 — 2026-12-07",
        "## v61 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v60 (DUR=195): gaps 18,665/18,847 s, silencio ≥189 s "
        "37a vez consecutiva, device_id CAMBIA a b95bed3a 1a/2a pasada "
        "(reinicio VM 05:51 UTC, /etc/machine-id regenerado; derivación "
        "exacta pendiente), 2a absoluta (a) +29,326 s en banda (a 0,674 s "
        "del borde SUPERIOR; v60a +27,663 s); (b) +25,800 s en banda "
        "(a 0,460 s del borde inferior; v60b +26,133 s). Feed + Clerk 45a "
        "ventana: 3.5.4, JWKS 46a ventana sin rotación (K01 sha 5d8dd15b, "
        "LM 15:18:50 GMT SEA, HIT — retrocede vs 16:25:11 GMT de v60; K02 "
        "nueva generación 06:11:57 GMT, SEA, HIT), X-Clerk-Cell ausente "
        "24a vez, K07 normalizado byte-idéntico, K03 23 líneas "
        "(reordenamiento revertido). Replay strict 273/5/18, dev "
        "115/163/18, sin regresión. Tests 124/124, router 308/308. "
        "OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v60 — 2026-12-07",
        1, "README seccion v61")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v60")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v61"' in s
    assert "dexter-clon-backend-v60" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v61") == 19
    assert ts.count("ya dice v61.") == 18
    assert "ya dice v60." not in ts
    print("PARCHE v61 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
