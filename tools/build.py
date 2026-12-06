#!/usr/bin/env python3
"""Generador determinista del clon Dexter v1.

Lee la spec verificada en spec/ (endpoints.json, entidades.json, ota.json)
y genera:
  - schema.sql             (SQLite, 39 entidades RECONSTRUIDAS + tablas del clon)
  - endpoints-estado.json  (estado de implementacion de los 289 endpoints)

Todo lo generado es RECONSTRUIDO: el esquema real de la BD de Dexter no
existe en el material (0 .db/.sqlite/.sql; audit huecos D3).

Uso: python3 tools/build.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"

IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SQLITE_KW = {
    "index", "table", "select", "where", "order", "group", "key", "values",
    "trigger", "view", "check", "default", "primary", "unique",
}

TYPE_MAP = {
    "string": "TEXT",
    "boolean": "INTEGER",
    "number": "REAL",
    "integer": "INTEGER",
    "object": "TEXT",
    "array": "TEXT",
    "DESCONOCIDO": "TEXT",
}


def sql_type(tipo: str) -> str:
    t = (tipo or "").strip()
    if t in TYPE_MAP:
        return TYPE_MAP[t]
    if t.startswith("string"):
        return "TEXT"
    if t.startswith("number"):
        return "REAL"
    if t.startswith("array"):
        return "TEXT"
    if t.startswith("object"):
        return "TEXT"
    return "TEXT"


def clean_col(nombre: str) -> str | None:
    n = (nombre or "").strip()
    if not IDENT.match(n):
        return None
    if n.lower() in SQLITE_KW:
        return None
    if n in ("id", "created_at", "updated_at", "data"):
        return None
    return n


def build_schema() -> str:
    ent = json.loads((SPEC / "entidades.json").read_text())
    lines = [
        "-- schema.sql — clon Dexter v1 (RECONSTRUIDO, generado por tools/build.py)",
        "-- Fuente: spec/entidades.json (39 entidades, 350 campos, TODAS RECONSTRUIDO).",
        "-- La BD real de Dexter no existe en el material (0 archivos .db/.sqlite/.sql).",
        "-- Cada entidad tiene id/created_at/updated_at + columnas tipadas por campo",
        "-- conocido + columna 'data' (JSON completo del payload).",
        "",
        "PRAGMA foreign_keys = ON;",
        "",
    ]
    n_tablas = 0
    n_cols = 0
    for e in ent["entidades"]:
        nombre = e["nombre"]
        assert IDENT.match(nombre), nombre
        cols = []
        seen = set()
        for c in e.get("campos", []):
            col = clean_col(c.get("nombre", ""))
            if col is None or col in seen:
                continue
            seen.add(col)
            cols.append(f'    "{col}" {sql_type(c.get("tipo_inferido", ""))}')
            n_cols += 1
        lines.append(f"-- Entidad RECONSTRUIDA: {nombre} ({len(e.get('campos', []))} campos en spec)")
        lines.append(f'CREATE TABLE IF NOT EXISTS "{nombre}" (')
        lines.append('    id INTEGER PRIMARY KEY AUTOINCREMENT,')
        lines.append('    created_at TEXT NOT NULL DEFAULT (strftime(\'%Y-%m-%dT%H:%M:%fZ\', \'now\')),')
        lines.append('    updated_at TEXT NOT NULL DEFAULT (strftime(\'%Y-%m-%dT%H:%M:%fZ\', \'now\')),')
        lines.append('    data TEXT NOT NULL DEFAULT \'{}\'')
        for col in cols:
            lines.append(f",{col}")
        lines.append(");")
        lines.append("")
        n_tablas += 1
    lines.append("-- Tablas propias del clon (no del contrato; documentadas en README.md).")
    lines.append("""
CREATE TABLE IF NOT EXISTS recursos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    data TEXT NOT NULL DEFAULT '{}',
    UNIQUE(kind, resource_id)
);
CREATE TABLE IF NOT EXISTS tickets_sse (
    ticket TEXT PRIMARY KEY,
    device_id TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    usado INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS eventos_telemetria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fuente TEXT NOT NULL,
    cuerpo TEXT NOT NULL,
    recibido_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
CREATE TABLE IF NOT EXISTS planes_billing (
    plan TEXT PRIMARY KEY,
    precio_mensual_usd INTEGER NOT NULL,
    precio_anual_mensual_usd INTEGER NOT NULL,
    trial_dias INTEGER NOT NULL DEFAULT 3
);
CREATE TABLE IF NOT EXISTS suscripciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_ref TEXT NOT NULL DEFAULT 'dev',
    plan TEXT NOT NULL DEFAULT 'free',
    estado TEXT NOT NULL DEFAULT 'activa',
    trial_ends_at TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    data TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS dev_tokens (
    token_sha256 TEXT PRIMARY KEY,
    creado_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
""")
    # Precios verificados en dexter-web: $0/$24/$54/$180, anual -20% ($19/$43/$144), trial 3 dias.
    lines.append("-- Planes verificados en la web (dexter-web): Free $0, Standard $24, Pro $54, MAX $180/mes;")
    lines.append("-- anual -20% ($19/$43/$144); trial 3 dias.")
    lines.append("INSERT OR IGNORE INTO planes_billing (plan, precio_mensual_usd, precio_anual_mensual_usd, trial_dias) VALUES ('free', 0, 0, 3);")
    lines.append("INSERT OR IGNORE INTO planes_billing (plan, precio_mensual_usd, precio_anual_mensual_usd, trial_dias) VALUES ('standard', 24, 19, 3);")
    lines.append("INSERT OR IGNORE INTO planes_billing (plan, precio_mensual_usd, precio_anual_mensual_usd, trial_dias) VALUES ('pro', 54, 43, 3);")
    lines.append("INSERT OR IGNORE INTO planes_billing (plan, precio_mensual_usd, precio_anual_mensual_usd, trial_dias) VALUES ('max', 180, 144, 3);")
    lines.append("")
    lines.append(f"-- TOTAL: {n_tablas} tablas de entidades + 6 tablas del clon; {n_cols} columnas tipadas.")
    return "\n".join(lines), n_tablas, n_cols


# Endpoints con comportamiento especial real en el clon (ruta local /v1/...).
ESPECIALES = {
    "B89": "real_local",      # POST /v1/access/status (forma observada/inferida)
    "B90": "real_local",      # POST /v1/events/ticket
    "B91": "real_local",      # GET /v1/events SSE
    "B196": "real_local",     # GET /v1/billing/me
    "B197": "real_local",     # POST /v1/billing/checkout (MOCK checkout_url)
    "B198": "real_local",     # POST /v1/billing/portal (MOCK)
    "B199": "real_local",     # GET /v1/billing/change-preview
    "B200": "real_local",     # POST /v1/billing/change-plan
    "B201": "real_local",     # POST /v1/billing/start-now (trial 3 dias)
    "B202": "real_local",     # POST /v1/billing/cancel
    "B203": "real_local",     # POST /v1/billing/credits
    "B204": "real_local",     # POST /v1/billing/resume
    "B205": "real_local",     # POST /v1/billing/events
    "B206": "real_local",     # POST /v1/billing/offers/{id}/seen
    "B207": "real_local",     # POST /v1/billing/offers/{id}/close
    "B208": "real_local",     # POST /v1/billing/offers/{id}/claim
    "B263": "real_local",     # GET /health (72 B, forma observada)
    "B108": "501_sin_clave",  # POST /v1/dexter-chat/transcribe (OpenAI STT)
    "B97": "real_local",   # POST /v1/dexter-chat/voice-turn (OpenAI efimera; 501 sin clave)
    "B109": "501_sin_clave",  # POST /v1/realtime/client-secret (OpenAI/xAI)
    "B111": "501_sin_clave",  # POST /v1/vision/screen (OpenAI vision)
    "B110": "persistido",     # POST /v1/realtime/usage (registro de uso, local)
    "B98": "persistido",      # POST /v1/dexter-chat/voice-turn/usage
    "T01": "real_local",      # POST Sentry envelope (intake local)
    "T02": "real_local",      # POST Sentry envelope (main; mismo path que T01)
    "T03": "real_local",      # POST clerk-telemetry /v1/event (intake local)
    "T04": "real_local",      # GET /cdn-cgi/trace (texto reconstruido)
    "U01": "real_local",      # GET /updater/latest.yml (generado desde manifiesto)
    "U02": "real_local",      # GET /updater/{archivo}
    "U03": "real_local",      # GET /updater/ota-manifest.json (manifiesto real)
    "U04": "real_local",      # GET /updater/files/{sha256} (archivo OTA real, sha256)
    "W01": "real_local",      # GET /v1/designer/a/{id} (widget, reconstruido)
}

# Endpoints que viven en otro host y NO tienen equivalente HTTP local.
EXTERNOS = {"C01", "C02", "C03", "C04", "C06", "U05", "W02", "W03", "W04", "W05", "W06", "W07"}
NO_HTTP = {"B264", "R01", "R02", "C05"}  # WS / WSS / IPC
SIN_CLAVE_EXTRA = {"R03"}  # POST Inworld TTS (host externo, 501 sin INWORLD_API_KEY)


def build_estado() -> dict:
    eps = json.loads((SPEC / "endpoints.json").read_text())["endpoints"]
    assert len(eps) == 289, len(eps)
    entradas = []
    for ep in eps:
        eid = ep["id"]
        if eid in ESPECIALES:
            impl = ESPECIALES[eid]
        elif eid in EXTERNOS or eid in SIN_CLAVE_EXTRA:
            impl = "externo_501"
        elif eid in NO_HTTP:
            impl = "no_http"
        else:
            impl = "persistido"
        entradas.append({
            "id": eid,
            "grupo": ep["grupo"],
            "metodo": ep["metodo"],
            "ruta": ep["ruta"],
            "estado": ep["estado"],
            "implementacion": impl,
            "local": impl in ("real_local", "persistido", "501_sin_clave"),
        })
    from collections import Counter
    resumen = {
        "total": len(entradas),
        "por_implementacion": dict(Counter(e["implementacion"] for e in entradas)),
        "por_grupo": dict(Counter(e["grupo"] for e in entradas)),
        "por_estado": dict(Counter(e["estado"] for e in entradas)),
        "local_http": sum(1 for e in entradas if e["local"]),
    }
    return {"generado_por": "tools/build.py", "resumen": resumen, "endpoints": entradas}


def main() -> None:
    schema, n_tablas, n_cols = build_schema()
    (ROOT / "schema.sql").write_text(schema)
    print(f"schema.sql: {n_tablas} tablas de entidades, {n_cols} columnas tipadas + 6 tablas del clon")
    estado = build_estado()
    (ROOT / "endpoints-estado.json").write_text(json.dumps(estado, indent=1, ensure_ascii=False) + "\n")
    print("endpoints-estado.json:", json.dumps(estado["resumen"], ensure_ascii=False))


if __name__ == "__main__":
    main()
