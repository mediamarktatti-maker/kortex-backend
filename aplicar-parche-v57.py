#!/usr/bin/env python3
"""Parche v57 del clon Dexter (coordinador).

Alcance: SOLO bump de version + documentacion (sin cambio de
comportamiento). v57 es version de verificacion: sesion 3.5.4 vs
clon v56 (DUR=195, gaps 18,817/18,916 s, silencio 33a vez),
feed+Clerk 41a ventana, replay 273/5/18 sin regresion, tests
124/124. Ningun gap se cierra en v57 (todos los restantes estan
bloqueados por cuenta/claves/decision de javier). G-13: el
device_id SE MANTIENE en 5ed50dbd 5a/6a pasada (causa del cambio
verificada en v55; derivacion exacta pendiente, gap abierto).
La 2a absoluta (a) +25,417 s en banda (a 0,077 s del borde inferior,
el valor (a) mas ajustado de la serie; v56a +26,865 s); la (b)
+25,896 s en banda (a 0,556 s del borde; v56b +26,266 s).
Texto heredado "(clon v55, ...)" de los scripts de sesion CORREGIDO
a "(clon v56, ...)" en el montaje de sesion-v57 (leccion v56).

P1 server.py: VERSION v56->v57 + entrada v57 en el comentario
   de historial (cola de la linea 610).
P2 tests/test_server.py: 19 literales dexter-clon-backend-v56->v57
   + 18 comentarios "ya dice v56."->"ya dice v57.".
   Los demas "v56" son documentacion historica (G-22, Sentry,
   test_71/test_72) y NO se tocan.
P3 tests/run_tests.py: prosa "endpoints-estado.json v56"->v57.
P4 README.md: titulo v56->v57 + seccion "## v57" antes de "## v56".

Backups .v56 con md5 verificados antes y despues. Cada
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
        shutil.copy2(p, ROOT / (f + ".v56"))
        print(f"backup {f}.v56 md5={orig[f][:12]}")

    # ---- P1 server.py ----
    p = ROOT / "server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, 'VERSION = "dexter-clon-backend-v56"',
                'VERSION = "dexter-clon-backend-v57"', 1, "server.py VERSION")
    t = replace(
        t,
        "tests 124/124, router 308/308, sin cambio):",
        "tests 124/124, router 308/308, sin cambio)"
        " + v57 (sesión 3.5.4 vs v56, DUR=195: gaps 18,817/18,916 s,"
        " silencio ≥189 s 33a vez consecutiva, device_id SE MANTIENE en"
        " 5ed50dbd 5a/6a pasada (causa del cambio VERIFICADA en v55;"
        " derivación exacta pendiente), 2a absoluta (a) +25,417 s en banda"
        " (a 0,077 s del borde inferior, valor (a) más ajustado de la serie;"
        " v56a +26,865 s); (b) +25,896 s en banda (a 0,556 s del borde"
        " inferior; v56b +26,266 s); feed + Clerk 41a"
        " ventana: 3.5.4, JWKS 42a ventana sin rotación, X-Clerk-Cell"
        " ausente 20a vez, K07 normalizado byte-idéntico; replay strict"
        " 273/5/18 sin regresión; tests 124/124, router 308/308, sin cambio):",
        1, "server.py historial v57")
    p.write_text(t, encoding="utf-8")

    # ---- P2 tests/test_server.py ----
    p = ROOT / "tests/test_server.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "dexter-clon-backend-v56", "dexter-clon-backend-v57",
                19, "test_server.py literales")
    t = replace(t, "ya dice v56.", "ya dice v57.", 18,
                "test_server.py comentarios ya-dice")
    p.write_text(t, encoding="utf-8")

    # ---- P3 tests/run_tests.py ----
    p = ROOT / "tests/run_tests.py"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "endpoints-estado.json v56", "endpoints-estado.json v57",
                1, "run_tests.py prosa")
    p.write_text(t, encoding="utf-8")

    # ---- P4 README.md ----
    p = ROOT / "README.md"
    t = p.read_text(encoding="utf-8")
    t = replace(t, "# Clon del backend de Dexter Copilot — v56",
                "# Clon del backend de Dexter Copilot — v57", 1,
                "README titulo")
    t = replace(
        t,
        "## v56 — 2026-12-07",
        "## v57 — 2026-12-07\n\n"
        "Sesión 3.5.4 vs v56 (DUR=195): gaps 18,817/18,916 s, silencio ≥189 s "
        "33a vez consecutiva, device_id SE MANTIENE en 5ed50dbd 5a/6a pasada "
        "(causa del cambio VERIFICADA en v55; derivación exacta pendiente), "
        "2a absoluta (a) +25,417 s en banda (a 0,077 s del borde inferior, "
        "valor (a) más ajustado de la serie; v56a +26,865 s); (b) +25,896 s "
        "en banda (a 0,556 s del borde inferior; v56b +26,266 s). Feed + "
        "Clerk 41a ventana: 3.5.4, JWKS 42a ventana "
        "sin rotación (K01 sha 5d8dd15b, LM 11:48:28 GMT EWR, HIT; K02 nueva "
        "generación 04:57:23 GMT, SEA, HIT), X-Clerk-Cell ausente 20a vez, "
        "K07 normalizado byte-idéntico. Replay strict 273/5/18, dev "
        "115/163/18, sin regresión. Tests 124/124, router 308/308. "
        "OpenAI/xAI siguen sin llegar; Clerk sin rotación.\n\n"
        "## v56 — 2026-12-07",
        1, "README seccion v57")
    p.write_text(t, encoding="utf-8")

    print("--- verificacion post-parche ---")
    for f in FILES:
        p = ROOT / f
        b = ROOT / (f + ".v56")
        print(f"{f}: nuevo md5={md5(p)[:12]} backup md5={md5(b)[:12]} "
              f"(orig {orig[f][:12]}, {'OK' if md5(b) == orig[f] else 'FALLO'})")
        assert md5(b) == orig[f]
    s = (ROOT / "server.py").read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v57"' in s
    assert "dexter-clon-backend-v56" not in s
    ts = (ROOT / "tests/test_server.py").read_text(encoding="utf-8")
    assert ts.count("dexter-clon-backend-v57") == 19
    assert ts.count("ya dice v57.") == 18
    assert "ya dice v56." not in ts
    print("PARCHE v57 APLICADO LIMPIO")


if __name__ == "__main__":
    main()
