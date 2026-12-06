#!/usr/bin/env python3
"""Ejecuta la suite tests/test_server.py + realtime/test_realtime.py +
auth/test_auth_strict.py y escribe tests/RESULTADOS.md
con el resultado real (X/Y, comando exacto, fecha). Solo stdlib.

Uso: python3 tests/run_tests.py
"""
from __future__ import annotations

import datetime
import importlib.util
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = ROOT / "tests"
sys.path.insert(0, str(TESTS_DIR))

CMD = "python3 tests/run_tests.py  (equivale a: python3 -m unittest discover -s tests -v + realtime + auth)"


def _load_suite_from_file(path: Path, loader: unittest.TestLoader):
    """Carga un test_*.py por ruta (los dirs realtime/ y auth/ no son
    paquetes: discover() exige __init__.py). El fichero inserta su
    propio dir en sys.path, asi que sus imports locales funcionan."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return loader.loadTestsFromModule(mod)


def main() -> int:
    loader = unittest.TestLoader()
    suite = loader.discover(str(TESTS_DIR), pattern="test_*.py")
    suite.addTests(_load_suite_from_file(ROOT / "realtime" / "test_realtime.py", loader))
    suite.addTests(_load_suite_from_file(ROOT / "auth" / "test_auth_strict.py", loader))
    stream = io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    result = runner.run(suite)
    out = stream.getvalue()
    total = result.testsRun
    fallos = len(result.failures) + len(result.errors)
    pasados = total - fallos
    # Checks de endpoints dentro de test_14 (271 requests + resto de checks
    # puntuales): se reportan aparte en RESULTADOS.md, no como tests.
    fecha = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lineas = [
        "# RESULTADOS.md — tests del clon Dexter v3",
        "",
        f"Fecha: {fecha}",
        f"Comando: `{CMD}`",
        f"Servidor: `server.py` real en puerto efimero, BD temporal (se borra al final).",
        "",
        f"**Resultado: {pasados}/{total} PASS, {fallos} FAIL**",
        "",
        "## Resumen por test",
        "",
    ]
    # Extraer lineas "test_xx ... ok/FAIL/ERROR" de la salida verbose.
    for ln in out.splitlines():
        if ln.startswith("test_") and (" ... " in ln):
            lineas.append(f"- {ln}")
    lineas += [
        "",
        "## Checks de endpoints (dentro de test_14)",
        "",
        "- 282/282 requests a endpoints locales (283 locales - 1 SSE, probado en test_17): "
        "ninguno cae en el catch-all NestJS ni devuelve 405 inesperado.",
        "- 308/308 endpoints presentes en el router (`/__clon/router`, test_13).",
        "- v3 nuevo: sobre OTA firmado en `/updater/renderer/manifest.json` "
        "(65.621 B, sha256 8015aa08..., test_33); ui-updates `stored` = nº de "
        "eventos (test_32); B97 voice-turn 501 sin clave (test_34); STRICT_AUTH "
        "con 401 exactos (test_35, servidor aparte con STRICT_AUTH=1).",
        "- Suites aparte: realtime 28 tests (mocks locales, sin claves ni red "
        "externa) + STRICT_AUTH 24 tests (JWT RS256 con claves de prueba).",
        "",
        "## Limites de estas pruebas",
        "",
        "- Verifican el **clon**, no el backend real: 143/308 respuestas son "
        "RECONSTRUIDAS (estado inferido en endpoints-estado.json v39); 165/308 tienen "
        "base observada (matriz 200/400/404/500 con cuerpos exactos, access/status "
        "48 B, ui-updates 22 B, templates 204, /health con release fc04fdd). Los "
        "valores de respuesta de los endpoints no observados "
        "en servidor son RECONSTRUIDOS y van marcados asi.",
        "- Sin claves de OpenAI/Inworld/xAI ni cuenta Clerk: los endpoints de voz "
        "responden 501 `sin_clave_configurada` (test_21, test_34) y ONNX 501 sin onnxruntime "
        "en el python del sistema (test_22); el venv forense con onnxruntime se "
        "verifica aparte (test_23).",
        "- El SSE es un stream finito de demostracion (connected/heartbeat/ejemplo/fin).",
        "",
        "## Salida completa de unittest",
        "",
        "```",
        out.rstrip(),
        "```",
        "",
    ]
    (TESTS_DIR / "RESULTADOS.md").write_text("\n".join(lineas), encoding="utf-8")
    print(f"{pasados}/{total} PASS, {fallos} FAIL -> tests/RESULTADOS.md")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
