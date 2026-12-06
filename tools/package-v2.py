#!/usr/bin/env python3
"""Empaqueta el clon Dexter v2 en ~/workspace/your_files/dexter-clon-backend-v2-20261206.zip.

Genera INDICE.md (inventario exacto con md5 y clasificacion
EXTRAIDO vs RECONSTRUIDO) y MD5SUMS.txt dentro del ZIP.
Verifica el ZIP con zipfile en memoria (sin extraer en /tmp).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB) ni la BD: se referencian por ruta (ver README.md).
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"
OUT = Path.home() / "workspace/your_files/dexter-clon-backend-v2-20261206.zip"

# (ruta en el ZIP, clasificacion, nota)
FILES = [
    ("server.py", "RECONSTRUIDO", "Servidor stdlib: router 299/299, SQLite, SSE, updater, voz 501/real."),
    ("schema.sql", "RECONSTRUIDO", "39 tablas de entidades + 6 del clon, generado por tools/build.py."),
    ("endpoints.json", "EXTRAIDO", "Contrato v8 + 10 OTA: 299 endpoints."),
    ("entidades.json", "RECONSTRUIDO", "39 entidades, 350 campos, TODAS RECONSTRUIDO."),
    ("ota-manifest.json", "EXTRAIDO", "Manifiesto OTA decodificado prod-20261121T053940Z-ef84e45, 3.3.7, 364 archivos."),
    ("endpoints-estado.json", "RECONSTRUIDO", "Estado de implementacion de los 299 (generado)."),
    ("README.md", "RECONSTRUIDO", "Arquitectura, arranque, claves, limites honestos (v2)."),
    ("INDICE.md", "RECONSTRUIDO", "Este inventario (generado por package-v2.py)."),
    ("MD5SUMS.txt", "RECONSTRUIDO", "md5 de cada archivo del ZIP (generado por package-v2.py)."),
    ("informe-v2.md", "RECONSTRUIDO", "Cambios v2 vs v1 + integracion cliente + limites."),
    ("docker-compose.yml", "RECONSTRUIDO", "NO VERIFICADO: Docker ausente en la VM de construccion."),
    ("datos/templates-reales.json", "EXTRAIDO", "Catalogo real: 277.253 B, 204 plantillas, sha256 0780982e... (sondeo B244)."),
    ("datos/validacion-observada.json", "EXTRAIDO", "81 issues de validacion exactos del sondeo (60 endpoints)."),
    ("tools/build.py", "RECONSTRUIDO", "Generador de schema.sql y endpoints-estado.json."),
    ("tools/actualizar-v2.py", "RECONSTRUIDO", "Aplicador de los hallazgos de captura total a la v2."),
    ("tools/extraer-validacion.py", "RECONSTRUIDO", "Extractor de issues de validacion desde el sondeo."),
    ("tools/package-v2.py", "RECONSTRUIDO", "Este empaquetador."),
    ("spec/build_spec.py", "RECONSTRUIDO", "Generador de la spec."),
    ("spec/cliente.json", "EXTRAIDO", "Base URL, headers, 20 hosts, puntos de redireccion."),
    ("spec/endpoints.json", "EXTRAIDO", "Copia de la spec v8 (289)."),
    ("spec/entidades.json", "RECONSTRUIDO", "Copia de la spec."),
    ("spec/ota.json", "EXTRAIDO", "Manifiesto OTA + verificacion 364/364 sha256."),
    ("spec/resumen-inventario.md", "EXTRAIDO", "Resumen de inventario con discrepancias."),
    ("tests/test_server.py", "RECONSTRUIDO", "Suite unittest: 31 tests contra el servidor real."),
    ("tests/run_tests.py", "RECONSTRUIDO", "Runner que escribe tests/RESULTADOS.md."),
    ("tests/RESULTADOS.md", "RECONSTRUIDO", "Salida real de la suite: 31/31 PASS."),
    ("cliente-local/parche-cliente.py", "RECONSTRUIDO", "Parche reproducible: redirige la copia del cliente al clon local."),
    ("cliente-local/informe-integracion-cliente.md", "RECONSTRUIDO", "Sesion v1: cliente arranca, 1 sondeo + silencio."),
    ("cliente-local/sesion-v2/informe-sesion-v2.md", "RECONSTRUIDO", "Sesion v2 estable: 1 sondeo + silencio, replays 5/5."),
]


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    for rel, _, _ in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            continue
        assert (ROOT / rel).exists(), f"falta {rel}"
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    estado = json.loads((ROOT / "endpoints-estado.json").read_text())
    res = estado["resumen"]

    rows = []
    for rel, clas, nota in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            rows.append((rel, "-", "-", clas, nota))
            continue
        p = ROOT / rel
        rows.append((rel, str(p.stat().st_size), md5(p), clas, nota))

    indice = [
        "# INDICE.md — clon Dexter v2",
        "",
        f"Fecha de empaquetado: {fecha}",
        f"Router: 299/299 endpoints ({res['local_http']} con ruta HTTP local, "
        f"{res['total'] - res['local_http']} sin equivalente local).",
        f"Por implementacion: {json.dumps(res['por_implementacion'], ensure_ascii=False)}.",
        "Tests: 31/31 PASS (`python3 tests/run_tests.py`, ver tests/RESULTADOS.md).",
        "Integracion cliente: VERIFICADA contra v2 estable (1 sondeo access/status + silencio 175 s; replays 5/5).",
        "",
        "## Archivos",
        "",
        "| Archivo | Bytes | md5 | Origen | Nota |",
        "|---|---:|---|---|---|",
    ]
    for rel, size, h, clas, nota in rows:
        indice.append(f"| `{rel}` | {size} | `{h}` | {clas} | {nota} |")
    indice += [
        "",
        "## NO incluido en este ZIP (referenciado por ruta)",
        "",
        "- Los 364 archivos OTA del renderer (52.408.703 B, manifiesto "
        "`prod-20261121T053940Z-ef84e45`, app 3.3.7): ya estan en "
        "`dexter-backend-hallazgos-20261205.zip` y en disco en "
        "`~/workspace/dexter-forense/backend-hunt/ota-renderer/`. El clon los sirve "
        "desde `DEXTER_CLON_OTA_DIR` con verificacion sha256.",
        "- Los modelos ONNX (`dexter_wakeword.onnx`, `silero_vad.onnx`): ya estan en "
        "`dexter-onnx-ejecucion` y en el directorio OTA (`wakeword/`, `vad/`).",
        "- La copia parcheada del cliente (`cliente-local/app/`, 62 MB): el cliente "
        "extraido ya esta en los ZIPs forenses (v2 parte1, fuente-100, "
        "source-desempaquetado); aqui solo van el parche reproducible y los "
        "informes de sesion.",
        "- La base de datos `dexter-clon.db`: se crea al arrancar (`schema.sql`).",
        "",
        "## Verificacion",
        "",
        "- `python3 -m zipfile -t <zip>` limpio (sin extraer).",
        "- `MD5SUMS.txt` dentro del ZIP: `md5sum -c MD5SUMS.txt` tras extraer.",
        "",
    ]
    (ROOT / "INDICE.md").write_text("\n".join(indice), encoding="utf-8")

    sums = []
    for rel, _, _ in FILES:
        if rel == "MD5SUMS.txt":
            continue
        sums.append(f"{md5(ROOT / rel)}  {rel}")
    (ROOT / "MD5SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, _, _ in FILES:
            z.write(ROOT / rel, rel)
    # Verificacion en memoria (sin extraer).
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        names = z.namelist()
        assert bad is None, f"ZIP corrupto en {bad}"
        assert sorted(names) == sorted(r for r, _, _ in FILES), "inventario del ZIP incompleto"
    print(f"ZIP: {OUT}  {OUT.stat().st_size} B  md5={md5(OUT)}  archivos={len(names)}")
    print("testzip: OK")


if __name__ == "__main__":
    main()
