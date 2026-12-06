#!/usr/bin/env python3
"""Extrae las reglas de validacion OBSERVADAS (estilo Zod) del sondeo de la
captura total y las escribe en datos/validacion-observada.json.

Fuente (SOLO lectura, no se modifica):
  ~/workspace/dexter-forense/captura-total/sondeo-backend/
    resultados.json  (tabla consolidada: 60 endpoints backend con 400)
    respuestas/backend/<ID>-*.curl-body  (cuerpo completo verificado)
    respuestas/backend/<ID>-*.retry-body (re-sondeo, p. ej. B187)

Reglas de extraccion:
  - Solo endpoints backend Bxx con status 400 en resultados.json (B91b es
    SSE y se trata aparte en server.py; no es un endpoint del contrato).
  - Preferencia de fichero: .curl-body > .retry-body > .body.
  - Si el cuerpo trae "issues": se guardan TAL CUAL (objetos Zod exactos).
  - Si el cuerpo trae "message" sin "issues" (B255/B257): se guarda como
    cuerpo_exacto con la regla del campo (id debe ser UUID).
  - Los issues con keyword "custom" (B51/B229) disparan solo con cuerpo
    vacio; eso lo decide el validador, aqui solo se conservan.

Uso: python3 tools/extraer-validacion.py
Salida: datos/validacion-observada.json
"""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

CAPTURA = Path.home() / "workspace/dexter-forense/captura-total/sondeo-backend"
ROOT = Path(__file__).resolve().parent.parent


def _cuerpo(id_: str):
    """Devuelve (objeto_json, nombre_fichero) del cuerpo observado."""
    base = CAPTURA / "respuestas" / "backend"
    for suf in (".curl-body", ".retry-body", ".body"):
        for f in sorted(base.glob(f"{id_}-*{suf}")):
            try:
                raw = f.read_bytes()
            except OSError:
                continue
            if not raw:
                continue
            try:
                return json.loads(raw.decode("utf-8")), f.name
            except ValueError:
                continue
    return None, None


def main() -> int:
    res = json.loads((CAPTURA / "resultados.json").read_text(encoding="utf-8"))
    ids400 = sorted({r["id"] for r in res
                     if r.get("status") == 400
                     and r["id"].startswith("B")
                     and r["id"] != "B91b"})
    print(f"endpoints con 400 en resultados.json: {len(ids400)}")
    reglas: dict[str, dict] = {}
    sin_cuerpo = []
    for eid in ids400:
        cuerpo, fichero = _cuerpo(eid)
        if cuerpo is None:
            sin_cuerpo.append(eid)
            continue
        if "issues" in cuerpo:
            reglas[eid] = {"issues": cuerpo["issues"], "fuente": fichero}
        elif "message" in cuerpo:
            # Forma sin issues[] (B255/B257): el id de la ruta no es UUID.
            reglas[eid] = {"cuerpo_exacto": cuerpo,
                           "campo_uuid": "id",
                           "fuente": fichero}
        else:
            sin_cuerpo.append(eid)
    if sin_cuerpo:
        print(f"AVISO: sin cuerpo aprovechable: {sin_cuerpo}", file=sys.stderr)
    out = {
        "fuente": "Captura total Dexter 2026-12-06, sondeo-backend/resultados.json + "
                  "respuestas/backend/*.curl-body|retry-body (cuerpos completos "
                  "verificados contra Content-Length con curl).",
        "nota": "Cada issue es el objeto Zod EXACTO devuelto por el backend real "
                "al enviar el cuerpo dummy del sondeo. El validador de server.py "
                "los reproduce: invalid_type con 'received undefined' = campo "
                "requerido (falta -> 400); invalid_value = enum solo si el campo "
                "esta presente; too_small/invalid_format = solo si presente y "
                "viola la regla; custom = solo con cuerpo vacio.",
        "total_endpoints": len(reglas),
        "endpoints": reglas,
    }
    dest = ROOT / "datos" / "validacion-observada.json"
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n",
                    encoding="utf-8")
    n_issues = sum(len(v.get("issues", [])) for v in reglas.values())
    print(f"reglas: {len(reglas)} endpoints, {n_issues} issues -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
