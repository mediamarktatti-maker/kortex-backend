#!/usr/bin/env python3
"""Aplica el parche v40 al clon Dexter (escrito directamente, alcance
pequeno como v39: sin cambio de comportamiento, router 308/308).

- P1 server.py: VERSION v39 -> v40 + entrada v40 en el comentario de
  historial (linea 599).
- P2 tests/test_server.py: 18 literales de cabecera
  dexter-clon-backend-v39 -> v40 + 18 comentarios "La cabecera del
  clon ya dice v39." -> v40. test_69 queda intacto (doc historico
  callbacks-oauth-v39.md).
- P3 tests/run_tests.py: "endpoints-estado.json v39" -> v40 (1x).
- P4 README.md: titulo v39 -> v40 + parrafo v40 al final de la
  introduccion (ancla unica "Tests 121/121, router 308/308.").
- Sin cambios en endpoints.json / endpoints-estado.json (router 308,
  sin endpoints nuevos; sin_implementar 7, sin_local 25, inferido
  144/143, observado 164/165 — iguales a v39).

Backups .v39 con md5 verificados. Idempotente solo sobre v39:
aborta si VERSION no es v39.
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> Path:
    b = p.with_suffix(p.suffix + ".v39")
    shutil.copy2(p, b)
    assert md5(b) == md5(p), f"backup corrupto: {b}"
    return b


def replace_once(p: Path, old: str, new: str, what: str) -> None:
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == 1, f"{p.name}: ancla {what} aparece {t.count(old)} veces (esperada 1)"
    p.write_text(t.replace(old, new), encoding="utf-8")
    print(f"{p.name}: {what} OK")


def replace_count(p: Path, old: str, new: str, n: int, what: str) -> None:
    t = p.read_text(encoding="utf-8")
    assert t.count(old) == n, f"{p.name}: {what} aparece {t.count(old)} veces (esperadas {n})"
    p.write_text(t.replace(old, new), encoding="utf-8")
    print(f"{p.name}: {what} x{n} OK")


def main() -> None:
    server = ROOT / "server.py"
    assert 'VERSION = "dexter-clon-backend-v39"' in server.read_text(encoding="utf-8"), "server.py no es v39"
    test_server = ROOT / "tests/test_server.py"
    run_tests = ROOT / "tests/run_tests.py"
    readme = ROOT / "README.md"

    for p in (server, test_server, run_tests, readme):
        b = backup(p)
        print(f"backup {b.name} md5 {md5(b)[:8]}")

    # P1 server.py
    replace_once(server, 'VERSION = "dexter-clon-backend-v39"',
                 'VERSION = "dexter-clon-backend-v40"', "VERSION")
    replace_once(
        server,
        "B271/B272 documentados sin_implementar, con cambio):",
        "B271/B272 documentados sin_implementar, con cambio) + v40 "
        "(silencio >=189 s 16a vez consecutiva + K07 efimero + LM K01 "
        "retrocede a 13:47:07 SJC + K02 nueva generacion LAX EXPIRED + "
        "X-Clerk-Cell sigue AUSENTE 3a ventana + device_id se mantiene "
        "en 987207e7 3a/4a pasada consecutiva + 2a absoluta (b) vuelve a "
        "la banda + release /health sigue fc04fdd verificado en vivo, "
        "sin cambio):",
        "historial v40")

    # P2 tests/test_server.py
    replace_count(test_server, "dexter-clon-backend-v39",
                  "dexter-clon-backend-v40", 18, "literal cabecera")
    replace_count(test_server, "La cabecera del clon ya dice v39.",
                  "La cabecera del clon ya dice v40.", 18,
                  "comentario cabecera")

    # P3 tests/run_tests.py
    replace_once(run_tests, "endpoints-estado.json v39",
                 "endpoints-estado.json v40", "prosa endpoints-estado")

    # P4 README.md
    replace_once(readme, "# Clon del backend de Dexter Copilot — v39",
                 "# Clon del backend de Dexter Copilot — v40", "titulo")
    replace_once(
        readme, "Tests 121/121, router 308/308.",
        "Tests 121/121, router 308/308. **v40 establece el silencio "
        "≥189 s en ambas pasadas con DUR=195 por decimosexta vez "
        "consecutiva; release `/health` sigue `fc04fdd` (verificado en "
        "vivo 2026-12-06 23:00:06 UTC: uptime 32665 s, 71 B; sin "
        "redespliegue desde v39) y `/widgets/health` sin clave sigue "
        "401 `MISSING_API_KEY` 38 B** — sin tocar ningún handler: (a) "
        "[202,571, 203,571] s y (b) [204,907, 205,907] s desde el último "
        "POST; gap 18,038/18,782 s (en rango, sin aviso; mínimo sigue "
        "17,539 s de v24a); la 2ª consulta absoluta (b) vuelve a la "
        "banda (+26,179 s tras caer 0,156 s bajo ella en v39b); el "
        "`device_id`/`install_id` se MANTIENE en `987207e7…` (3ª/4ª "
        "pasada consecutiva con el nuevo valor; causa del cambio de v39 "
        "sigue NO VERIFICADA); lección v31/v32/v33/v34/v35/v36/v37/v38/v39 "
        "aplicada: el cambio de `app-update.yml` a `.../prod` se hizo "
        "ANTES de la primera pasada, sin incidencia ni repetición; sin "
        "outlier nuevo de latencia (ui-updates máximo de la serie sigue "
        "551,8 ms de v38b); propuesta: mantener DUR=195 en v41. Feed + "
        "Clerk 24ª ventana sin cambios reales de cuerpo (3.5.4 sigue, "
        "JWKS sin rotación, 25ª ventana); hallazgo: K07 `/v1/client` "
        "solo cambia el id de cliente anónimo efímero + timestamps "
        "(normalizado byte-idéntico a v39); LM de K01 retrocede a "
        "13:47:07 GMT (SJC, misma generación que v30/v33), K02 nueva LM "
        "23:03:42 GMT (LAX, EXPIRED); `X-Clerk-Cell` sigue AUSENTE (3ª "
        "ventana consecutiva); redacción `Authorization:` aplicada por "
        "7ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún "
        "fichero). Claves de terceros (OpenAI/Inworld/xAI, app Clerk) "
        "siguen sin llegar (se esperan mañana). Tests 121/121, router "
        "308/308.",
        "parrafo v40")

    # Verificaciones finales
    t = server.read_text(encoding="utf-8")
    assert 'VERSION = "dexter-clon-backend-v40"' in t
    assert "assert len(ROUTES) == 308" in t
    assert "v40 (silencio >=189 s 16a vez consecutiva" in t
    assert test_server.read_text(encoding="utf-8").count("dexter-clon-backend-v40") == 18
    assert "dexter-clon-backend-v39" not in test_server.read_text(encoding="utf-8")
    assert "La cabecera del clon ya dice v39." not in test_server.read_text(encoding="utf-8")
    assert "endpoints-estado.json v40" in run_tests.read_text(encoding="utf-8")
    assert "Clon del backend de Dexter Copilot — v40" in readme.read_text(encoding="utf-8")
    print("PARCHE v40 APLICADO; md5 server.py:", md5(server)[:8])
    print("md5 test_server.py:", md5(test_server)[:8])
    print("md5 run_tests.py:", md5(run_tests)[:8])
    print("md5 README.md:", md5(readme)[:8])


if __name__ == "__main__":
    main()
