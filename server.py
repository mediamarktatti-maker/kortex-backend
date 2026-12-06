#!/usr/bin/env python3
"""Clon del backend de Dexter Copilot — v2 (RECONSTRUIDO, no el backend real).

Python 3 stdlib UNICAMENTE. SQLite para persistencia. Solo localhost.

Origen: contrato v8 (289 endpoints) + 10 endpoints del JS OTA 3.3.7 que no
estan en v8 (N01-N10) + 4 endpoints AutoBlur del cliente 3.5.4 (B265-B268)
= 308 endpoints en endpoints.json. Entidades
RECONSTRUIDAS en schema.sql + manifiesto OTA real en ota-manifest.json.

Lo OBSERVADO de verdad (captura total 2026-12-06, sondeo directo del
backend real + trafico del cliente):
  - GET /health -> 200, JSON de 72 B: {status, api_version, uptime_s,
    release "fc04fdd"} (H01, actualizado en vivo v33: redespliegue ~13:55 UTC 2026-12-06, uptime 19249 a las 19:16:32 UTC, 71 B en el real por uptime de 5 digitos; el uptime del clon crece desde
    su propio arranque, 6 digitos). GET /v1/health -> 404 (H02).
  - POST /v1/access/status -> 200, cuerpo EXACTO de 48 B:
    {"ok":true,"unlocked":true,"gate_enabled":false} (B89, tres lecturas).
  - POST /v1/desktop/ui-updates -> 200 {"ok":true,"stored":0} (22 B, B77);
    request real {install_id, app_version, platform, arch, channel, events}.
  - GET /v1/designer/templates -> 200, catalogo REAL de 204 plantillas,
    277.253 B, sha256 0780982e... (B244); se sirve tal cual desde
    datos/templates-reales.json.
  - 27 endpoints -> 200 {"ok":false,"error":"Not authenticated"} (40 B)
    en vez de 401; GET /v1/me -> 200 {"ok":false,"user":null} (24 B).
  - 60 endpoints -> 400 VALIDATION_FAILED con issues[] Zod exactos cuando
    el cuerpo no valida (datos/validacion-observada.json, extraido de los
    .curl-body del sondeo).
  - B146-B149 (notificaciones) -> 500 {"ok":false,"error":"INTERNAL_ERROR"}
    (37 B) sistematico.
  - 9 rutas NO EXISTEN -> 404: B09, B61, B121 (solo /test), B178, B186,
    B209, B215, B216 (NOT_AVAILABLE), B263 (/v1/health).
  - SSE: sin ticket -> 400 VALIDATION_FAILED /ticket (234 B, B91b);
    ticket inventado -> 401, 0 B (B91a).
  - Widgets /health -> en el host backend NO EXISTE: sin clave 401 MISSING_API_KEY 38 B, con clave 404 NestJS 86 B (verificado en vivo v33; el cuerpo 81 B de H05/H06 era de OTRO host, hoy dado de baja).
  - 8 correcciones de schemas (schemas/informe-schemas.md §7): la grave es
    B261/B262, sH NO tiene timeout (el timeout es de ejecucion local M9e,
    57,5 s por defecto).
Todo lo demas es RECONSTRUIDO desde lo que el cliente JS envia/lee.

Divergencias deliberadas del modo desarrollo (ver README.md):
  - Los 159 endpoints que exigen Bearer Clerk NO devuelven 401: el clon no
    verifica JWT Clerk real y se comporta como si hubiera sesion dev.
  - POST /v1/events/ticket emite tickets locales sin sesion (el real
    devuelve 401 sin Bearer); sin esto el SSE local no se puede probar.
"""

# Uso:
#   python3 server.py [--host 127.0.0.1] [--port 18080]
#                     [--db dexter-clon.db]
#                     [--ota-dir ~/workspace/dexter-forense/backend-hunt/ota-renderer]
#
# Env:
#   DEXTER_CLON_PORT / DEXTER_CLON_HOST / DEXTER_CLON_DB / DEXTER_CLON_OTA_DIR
#   HOST / PORT (Railway: PORT lo inyecta la plataforma; HOST=0.0.0.0 en Procfile/Dockerfile)
#   OPENAI_API_KEY / INWORLD_API_KEY / XAI_API_KEY / CLERK_SECRET_KEY
#     (solo presencia; sin ellas los endpoints de voz responden 501
#      "sin clave configurada" con un ejemplo MOCK documentado; los
#      valores NUNCA se imprimen ni se registran en logs).
#
# Reglas de secretos: ningun valor de clave/token se reproduce ni se
# registra. Solo existencia (booleano) + ubicacion.
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import io
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import urllib.parse
import urllib.request
import uuid
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "dexter-clon-backend-v39"
START = time.time()
ROOT = Path(__file__).resolve().parent

# ------------------------------------------------------------------ config
# Railway inyecta PORT (y el Procfile/Dockerfile fija HOST=0.0.0.0);
# en local siguen valiendo DEXTER_CLON_HOST/DEXTER_CLON_PORT o 127.0.0.1:18080.
HOST = os.environ.get("DEXTER_CLON_HOST", os.environ.get("HOST", "127.0.0.1"))
PORT = int(os.environ.get("DEXTER_CLON_PORT", os.environ.get("PORT", "18080")))
DB_PATH = Path(os.environ.get("DEXTER_CLON_DB", str(ROOT / "dexter-clon.db")))
OTA_DIR = Path(os.environ.get(
    "DEXTER_CLON_OTA_DIR",
    str(Path.home() / "workspace/dexter-forense/backend-hunt/ota-renderer")))
OTA_MANIFEST_PATH = Path(os.environ.get("DEXTER_CLON_OTA_MANIFEST", str(ROOT / "ota-manifest.json")))
# Sobre firmado del manifiesto OTA (65.621 B, sha256 8015aa08...):
# es lo que el cliente packed pide en GET /updater/renderer/manifest.json
# (feed real {R2}/prod/renderer/manifest.json). EXTRAIDO de la captura
# total + sesion-v3 (el sobre, no el payload decodificado de 61.538 B).
OTA_ENVELOPE_PATH = Path(os.environ.get(
    "DEXTER_CLON_OTA_ENVELOPE", str(ROOT / "datos/manifest-envelope.json")))
OTA_ENVELOPE_SHA256 = "8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217"
_ENVELOPE_CACHE: bytes | None = None


def _ota_envelope_bytes() -> bytes:
    """Sobre firmado del manifiesto OTA (65.621 B). Se verifica sha256 una vez."""
    global _ENVELOPE_CACHE
    if _ENVELOPE_CACHE is None:
        raw = OTA_ENVELOPE_PATH.read_bytes()
        assert len(raw) == 65621, f"sobre OTA debe medir 65621 B, mide {len(raw)}"
        assert hashlib.sha256(raw).hexdigest() == OTA_ENVELOPE_SHA256, \
            "sobre OTA: sha256 distinto del verificado en sesion-v3"
        _ENVELOPE_CACHE = raw
    return _ENVELOPE_CACHE


# ---- STRICT_AUTH (v3, auth/auth_strict.py) ---------------------------
# Sin STRICT_AUTH=1 no se carga nada (modo dev v2 intacto). Con
# STRICT_AUTH=1 se cargan el JWKS observado y la tabla 401; si faltan
# los archivos, el arranque FALLA en voz alta (mejor que un 401 silencioso).
_STRICT_AUTH = None


def _strict_auth():
    global _STRICT_AUTH
    if _STRICT_AUTH is None:
        if os.environ.get("STRICT_AUTH") != "1":
            _STRICT_AUTH = False
        else:
            from auth.auth_strict import StrictAuth
            _STRICT_AUTH = StrictAuth.from_files()
    return _STRICT_AUTH or None


# ---- puente realtime (v3, realtime/realtime.py, solo para --realtime-mock)
# Import perezoso y tolerante: si falta el modulo, el servidor arranca
# igual (B97 usa _http_json directo; los mocks no estaran disponibles).
try:
    sys.path.insert(0, str(ROOT / "realtime"))
    import realtime as _realtime_mod  # noqa: E402,F401
except Exception:  # noqa: BLE001 - el puente es opcional
    _realtime_mod = None


ONNX_VENV_HINT = str(Path.home() / "workspace/dexter-forense/onnx-ejec/tools/venv")


def _key_present(name: str) -> bool:
    return bool(os.environ.get(name))


# ------------------------------------------------------------- /health 72 B
# OBSERVADO (captura total 2026-12-06, H01): 200, 72 B exactos,
# {"status":"ok","api_version":"v1","uptime_s":226945,"release":"8effdc3"}.
# ACTUALIZADO en vivo v33 (release-fc04fdd-widgets-v33.md): el backend se
# redesplego ~13:55 UTC 2026-12-06; a las 19:16:32 UTC era 200, 71 B,
# {"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}
# (71 B porque el uptime reiniciado tiene 5 digitos). El release "fc04fdd"
# es el valor REAL actual del backend. El uptime_s del clon crece desde SU
# propio arranque (6 digitos, como el real antes del redespliegue); el valor
# exacto del servidor real en cada instante no es reproducible.
def health_body() -> bytes:
    uptime = 100000 + (int(time.time() - START) % 900000)  # siempre 6 digitos
    body = ('{"status":"ok","api_version":"v1","uptime_s":%d,'
            '"release":"fc04fdd"}' % uptime).encode("utf-8")
    assert len(body) == 72, f"/health debe medir 72 B, mide {len(body)}"
    return body


# ------------------------------------------- widgets /health (v33: ya no se sirve)
# OBSERVADO (captura total, H05/H06) en OTRO host (dexter-widgets.up.railway.app):
# 200, 81 B, {"status":"ok","service":"dexter-widgets","timestamp":"2026-12-05T23:32:37.075Z"}.
# En el host backend (el que modela el clon), verificado en vivo v33:
# sin clave 401 MISSING_API_KEY 38 B; con clave 404 NestJS 86 B
# (release-fc04fdd-widgets-v33.md). El host widgets hoy devuelve 404
# "Application not found", asi que el cuerpo 81 B ya no se sirve: la ruta
# cae en la puerta global y luego en el 404 NestJS del router.


# ------------------------------------------------------------ carga de spec
def _load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


ENDPOINTS = _load_json(ROOT / "endpoints.json")["endpoints"]
assert len(ENDPOINTS) == 308, f"endpoints.json debe tener 308, tiene {len(ENDPOINTS)}"
ESTADO = {e["id"]: e["implementacion"] for e in _load_json(ROOT / "endpoints-estado.json")["endpoints"]}
OTA_MANIFEST = _load_json(OTA_MANIFEST_PATH)
assert len(OTA_MANIFEST.get("files", [])) == 364, "manifiesto OTA debe tener 364 archivos"

# ---- catalogo REAL de plantillas (B244, captura total) ----------------
# Cuerpo EXACTO del sondeo (277.253 B, 204 plantillas, sha256 0780982e...).
# Se sirve TAL CUAL, sin reserializar.
TEMPLATES_PATH = ROOT / "datos" / "templates-reales.json"
TEMPLATES_BYTES = TEMPLATES_PATH.read_bytes()
assert len(TEMPLATES_BYTES) == 277253, \
    f"templates-reales.json debe medir 277253 B, mide {len(TEMPLATES_BYTES)}"
assert hashlib.sha256(TEMPLATES_BYTES).hexdigest() == \
    "0780982e4f1fadaecd72072323c87e1b1e94c9a773af83c60d4efd47f6f3f24c", \
    "templates-reales.json: sha256 no coincide con el cuerpo observado (B244)"
_TEMPLATES = json.loads(TEMPLATES_BYTES.decode("utf-8"))

# ---- cuerpos reales de la captura Pro autenticada (v37) --------------
# Captura mitmproxy cerrada 2026-12-06 22:14 CET (1.196 flujos, ~36 min,
# trial Pro): los cuerpos autenticados reales pasan de `inferido` a
# `observado`. Ver captura-pro-implementacion-v37.md. Los UUID de
# cuenta/sesion/workflow son PLACEHOLDERS fijos (no los reales de
# javier); los secretos/tokens/tickets NUNCA se copian. Los campos
# temporales se sustituyen en cada respuesta (tokens {{...}}).
CAPTURA_PRO_PATH = ROOT / "datos" / "captura-pro-bodies.json"
CAPTURA_PRO = _load_json(CAPTURA_PRO_PATH)
assert len(CAPTURA_PRO) == 37, \
    f"captura-pro-bodies.json debe tener 37, tiene {len(CAPTURA_PRO)}"
DIRECTO_BODIES_PATH = ROOT / "datos" / "directo-bodies.json"
DIRECTO_BODIES = _load_json(DIRECTO_BODIES_PATH)
assert len(DIRECTO_BODIES) == 4, \
    f"directo-bodies.json debe tener 4, tiene {len(DIRECTO_BODIES)}"

# Endpoints con puerta por Authorization (dualidad observada §2):
# sin Authorization -> 200 sin autenticar (B01: 24 B; resto: 40 B);
# con Authorization -> cuerpo real. En STRICT_AUTH el JWT se verifica.
CAPTURA_PRO_GATED = {
    "B01", "B07", "B08", "B37", "B142", "B152", "B217", "B221",
}
# Endpoints servidos por _captura_pro (en ESPECIAL). B196 se sirve en
# _billing y B01/B07/B08/B37/B142/B152/B217/B221 en las ramas de
# arriba; B90/B91/B109/N06 tienen su propia rama en _especial.
CAPTURA_PRO_ESPECIAL = {
    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",
    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",
    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",
    "B169", "B231", "B20", "B246", "B165",
}

CAPTURA_DIRECTO_ESPECIAL = {
    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",
    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",
    "B73", "N05", "B270",
}
CP_UUID_USER = "2b26c000-8efc-4601-859e-430a8e582649"
CP_UUID_SESSION = "284269f0-2caa-4556-b551-39b730675601"
CP_UUID_CHAT_USER = "10f06da1-79c1-42dc-a0e9-fd1406d99cbe"
CP_UUID_WORKFLOW = "51054761-dab2-4a94-86f9-147224730a60"
PREVIEWS_DIR = ROOT / "datos" / "captura-pro" / "previews"


def _cp_ahora_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.", time.gmtime()) + \
        f"{int(time.time() * 1000) % 1000:03d}Z"

def _cp_ahora_iso_off() -> str:
    # v38 (mi-uso/directo): formato +00:00 con microsegundos, como los
    # updated_at reales de B48/B165 (2026-12-06T21:17:00.574971+00:00).
    now = time.time()
    base = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(now))
    return f"{base}.{int(now * 1000000) % 1000000:06d}+00:00"


def _directo_view(scanned_at: str) -> dict:
    # v38 (directo): la view observada de B113/B114; el scan la sirve
    # con scanned_at en Z+ms y el state en +00:00 sin fraccion.
    view = json.loads(json.dumps(DIRECTO_BODIES["VIEW"]))
    view["scanned_at"] = scanned_at
    return view


def _cp_token(v: str) -> str:
    now = time.time()
    ahora_z = _cp_ahora_iso()
    ahora_tz = ahora_z[:-1] + "+00:00"
    fin_z = time.strftime("%Y-%m-%dT%H:%M:%S.000Z",
                          time.gmtime(now + 3 * 86400))
    fin_tz = fin_z[:-1] + "+00:00"
    lunes = time.strftime("%Y-%m-%dT00:00:00.000Z", time.gmtime(
        now + ((7 - time.gmtime(now).tm_wday) % 7 or 7) * 86400))
    repl = {
        "{{UUID_USER}}": CP_UUID_USER,
        "{{UUID_SESSION}}": CP_UUID_SESSION,
        "{{UUID_CHAT_USER}}": CP_UUID_CHAT_USER,
        "{{UUID_WORKFLOW}}": CP_UUID_WORKFLOW,
        "{{NOW_ISO}}": ahora_z,
        "{{TRIAL_START_Z}}": ahora_z,
        "{{TRIAL_START_TZ}}": ahora_tz,
        "{{TRIAL_END_Z}}": fin_z,
        "{{TRIAL_END_TZ}}": fin_tz,
        "{{NEXT_MONDAY}}": lunes,
        "{{TODAY}}": time.strftime("%Y-%m-%d", time.gmtime(now)),
        "{{TODAY_MINUS_6}}": time.strftime(
            "%Y-%m-%d", time.gmtime(now - 6 * 86400)),
    }
    for k, r in repl.items():
        v = v.replace(k, r)
    return v


def _cp_render(obj):
    if isinstance(obj, str):
        return _cp_token(obj)
    if isinstance(obj, list):
        return [_cp_render(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _cp_render(v) for k, v in obj.items()}
    return obj


def _cp_body(eid: str):
    # Copia profunda via JSON (sin importar copy): los cuerpos son
    # solo JSON y los tokens se sustituyen en la copia, nunca en
    # CAPTURA_PRO.
    return _cp_render(json.loads(json.dumps(CAPTURA_PRO[eid])))

def _directo_body(eid: str):
    # Copia profunda via JSON (como _cp_body): los tokens se sustituyen
    # en la copia, nunca en DIRECTO_BODIES.
    return _cp_render(json.loads(json.dumps(DIRECTO_BODIES[eid])))
assert len(_TEMPLATES["templates"]) == 204, "el catalogo real tiene 204 plantillas"

# ---- latest.yml / latest-mac.yml REALES (electron-updater, R2) -------
# Cuerpos EXACTOS del feed (3.5.4; sin-sondeo-v18.md §4, verificado
# en vivo por el coordinador 2026-12-06 13:54 UTC, feed-r2-v18/).
# Se sirven TAL CUAL, sin reserializar. El yml reconstruido de
# v2/v3 (version 3.3.7, del renderer) era falso: latest.yml
# versiona el BINARIO (3.5.4). La 3.5.3 (v8-v17) quedo obsoleta
# el 2026-12-06 12:29 UTC (releaseDate del feed).
LATEST_YML_PATH = ROOT / "datos" / "latest.yml.real"
LATEST_YML_BYTES = LATEST_YML_PATH.read_bytes()
assert len(LATEST_YML_BYTES) == 357, \
    f"latest.yml.real debe medir 357 B, mide {len(LATEST_YML_BYTES)}"
assert hashlib.sha256(LATEST_YML_BYTES).hexdigest() == \
    "dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc", \
    "latest.yml.real: sha256 no coincide con el cuerpo observado (U01a)"
LATEST_YML_ETAG = '"be883356f5ee2e1ef7b71c34f1224794"'
LATEST_YML_LM = "Sun, 06 Dec 2026 12:30:23 GMT"
LATEST_MAC_YML_PATH = ROOT / "datos" / "latest-mac.yml.real"
LATEST_MAC_YML_BYTES = LATEST_MAC_YML_PATH.read_bytes()
assert len(LATEST_MAC_YML_BYTES) == 864, \
    f"latest-mac.yml.real debe medir 864 B, mide {len(LATEST_MAC_YML_BYTES)}"
assert hashlib.sha256(LATEST_MAC_YML_BYTES).hexdigest() == \
    "a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0", \
    "latest-mac.yml.real: sha256 no coincide con el cuerpo observado"
LATEST_MAC_YML_ETAG = '"19b650639418ebac429c23d5e0393bf9"'
LATEST_MAC_YML_LM = "Sun, 06 Dec 2026 12:30:24 GMT"

# ---- pagina 404 HTML generica de Cloudflare R2 (U01b) ---------------
# Cuerpo EXACTO de {R2}/prod/app-update.yml (404, 27.150 B; sha256
# 62c1c0b2... verificado contra resultados.json). Solo URLs publicas
# de documentacion de Cloudflare; sin secretos.
R2_404_HTML_PATH = ROOT / "datos" / "r2-404.html"
R2_404_HTML_BYTES = R2_404_HTML_PATH.read_bytes()
assert len(R2_404_HTML_BYTES) == 27150, \
    f"r2-404.html debe medir 27150 B, mide {len(R2_404_HTML_BYTES)}"
assert hashlib.sha256(R2_404_HTML_BYTES).hexdigest() == \
    "62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619", \
    "r2-404.html: sha256 no coincide con el cuerpo observado (U01b)"

# ---- reglas de validacion OBSERVADAS (60 endpoints con 400) -----------
# Extraidas de los .curl-body del sondeo por tools/extraer-validacion.py.
VALIDACION = _load_json(ROOT / "datos" / "validacion-observada.json")["endpoints"]
assert len(VALIDACION) == 60, f"validacion-observada.json debe tener 60, tiene {len(VALIDACION)}"

# ---- matriz de comportamiento OBSERVADA (captura total 2026-12-06) -----
# 27 endpoints que devuelven 200 {"ok":false,"error":"Not authenticated"}
# en vez de 401 (sondeo-backend/informe-sondeo.md §3).
S200_NO_AUTH = {
    "B07", "B08", "B12", "B13", "B14", "B15", "B37", "B38", "B39",
    "B42", "B43", "B46", "B93", "B94", "B142", "B144", "B145", "B150",
    "B152", "B153", "B154", "B155", "B176", "B217", "B219", "B220", "B221",
}
# Rutas que NO EXISTEN -> 404 con el cuerpo exacto observado.
NO_EXISTEN_404 = {"B09", "B61", "B186", "B209", "B215", "B216"}
# Notificaciones -> 500 INTERNAL_ERROR sistematico.
S500 = {"B146", "B147", "B148", "B149"}
# Patron UUID observado en los issues invalid_format (B206-B208, B164...).
UUID_RE = re.compile(
    r"^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-"
    r"[0-9a-fA-F]{12}|00000000-0000-0000-0000-000000000000|"
    r"ffffffff-ffff-ffff-ffff-ffffffffffff)$")


def _tipo_json(v) -> str:
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, str):
        return "string"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, list):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "null"


def _tipo_ok(v, esperado: str) -> bool:
    return {"string": isinstance(v, str),
            "number": isinstance(v, (int, float)) and not isinstance(v, bool),
            "boolean": isinstance(v, bool),
            "array": isinstance(v, list),
            "object": isinstance(v, dict)}.get(esperado, True)


def _demasiado_pequeno(v, params: dict) -> bool:
    origen, minimo, incl = params.get("origin"), params.get("minimum", 0), params.get("inclusive", True)
    if origen == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool) and \
            (v <= minimo if not incl else v < minimo)
    if origen == "array":
        return isinstance(v, list) and (len(v) <= minimo if not incl else len(v) < minimo)
    if origen == "string":
        return isinstance(v, str) and (len(v) <= minimo if not incl else len(v) < minimo)
    return False


def _formato_ok(v: str, params: dict) -> bool:
    if params.get("format") == "uuid":
        return bool(UUID_RE.match(v))
    patron = params.get("pattern", "")
    if patron.startswith("/") and patron.endswith("/"):
        patron = patron[1:-1]
    try:
        return re.fullmatch(patron, v) is not None
    except re.error:
        return False


_AUSENTE = object()


def _validar(ep_id: str, valores: dict, cuerpo_vacio: bool):
    """Valida un request contra las reglas OBSERVADAS del sondeo.

    Devuelve None si no hay violacion, o ("issues", [issue, ...]) con los
    objetos Zod exactos observados, o ("exacto", cuerpo) para B255/B257
    (cuerpo sin issues[], message ': Invalid UUID').
    Semantica derivada de lo observado (ver datos/validacion-observada.json):
      invalid_type 'received undefined' = campo requerido (falta -> 400);
      invalid_value = enum, solo si el campo esta presente, salvo los
      14 issues marcados "ausente": true en la tabla (observado en el
      replay v11: B44 /action con cuerpo {}, B05 /step+/status con {},
      B10/B11 /provider sin cuerpo, etc.);
      too_small / invalid_format = solo si presente y viola la regla;
      custom = solo con cuerpo vacio.
    """
    regla = VALIDACION.get(ep_id)
    if not regla:
        return None
    if "cuerpo_exacto" in regla:
        v = valores.get(regla["campo_uuid"])
        if v is not None and not _formato_ok(str(v), {"format": "uuid"}):
            return ("exacto", regla["cuerpo_exacto"])
        return None
    issues = []
    for iss in regla["issues"]:
        campo = iss["instancePath"].lstrip("/")
        kw = iss["keyword"]
        if kw == "custom":
            if cuerpo_vacio:
                issues.append(iss)
            continue
        v = valores.get(campo, _AUSENTE)
        if kw == "invalid_type":
            esperado = iss["params"]["expected"]
            if v is _AUSENTE or not _tipo_ok(v, esperado):
                nuevo = dict(iss)
                if v is not _AUSENTE:
                    nuevo["message"] = iss["message"].replace(
                        "received undefined", "received " + _tipo_json(v))
                issues.append(nuevo)
        elif kw == "invalid_value":
            # OBSERVADO (replay v11): el real emite invalid_value con el
            # campo AUSENTE solo en los 14 pares marcados "ausente" en
            # la tabla (B44 /action con cuerpo {}, B05 /step+/status,
            # B10/B11 /provider sin cuerpo...). Para el resto (p. ej.
            # B197 /interval) la ausencia NO esta observada y no se
            # emite: solo si el campo esta presente y no es valido.
            if v is _AUSENTE:
                if iss.get("ausente"):
                    issues.append(iss)
            elif v not in iss["params"]["values"]:
                issues.append(iss)
        elif kw == "too_small":
            if v is not _AUSENTE and _demasiado_pequeno(v, iss["params"]):
                issues.append(iss)
        elif kw == "invalid_format":
            if v is not _AUSENTE and not _formato_ok(str(v), iss["params"]):
                issues.append(iss)
    # La marca interna "ausente" (v11, solo para el motor) NO sale al cable.
    limpio = [{k: v for k, v in iss.items() if k != "ausente"} for iss in issues]
    return ("issues", limpio) if limpio else None


# ------------------------------------------------------- x-ratelimit-* (v8)
# OBSERVADO (x-ratelimit-v8.md): el backend real emite
# x-ratelimit-limit/remaining/reset en TODA respuesta de la app salvo:
#  - 400 de validacion de esquema (VALIDATION_FAILED con issues[], 57/57);
#  - 404 de router ("Route M:path not found", 8/8 en el host backend);
#  - rutas /v1/stream-panel/* (12/12, 401 y 400);
#  - GET /health raiz (H01, 1/1; el resto de /health si lleva x-*).
# Limite por defecto 600; 10 rutas con limite propio (tabla abajo, valores
# OBSERVADOS, una sola lectura salvo B111 x2). Ventana fija de 60 s anclada
# en el primer hit del bucket (rem==limit-1 <=> reset==60 en 205/205
# ficheros). Bucket por PATRON de ruta, compartido entre clientes (los
# deficits 1-5 hits en 90/188 rutas no los explica el trafico del sondeo:
# hay trafico real en el mismo bucket). Los valores remaining/reset del
# clon son fieles al MECANISMO, no byte-exactos bajo trafico real.
# NO se implementa 429: 0 observados en el sondeo (ver informe §6);
# remaining se fija en 0 si el contador supera el limite.
RATELIMIT_DEFAULT = 600
RATELIMIT_WINDOW_S = 60
RATELIMIT_LIMITS = {
    "POST /v1/realtime/client-secret": 20,   # B109
    "POST /v1/vision/screen": 30,            # B111 (2 lecturas, mismo valor)
    "POST /v1/stream-manager/scan": 6,       # B113
    "GET /v1/billing/me": 60,                # B196
    "POST /v1/billing/portal": 20,           # B198
    "POST /v1/billing/start-now": 20,        # B201
    "POST /v1/billing/resume": 20,           # B204
    "POST /v1/greeting/compose": 10,         # B210
    "POST /v1/designer/sessions/{p}/messages": 20,  # B238
    "POST /v1/designer/sessions/{p}/answers": 20,    # B239
}
_RL_STORE = {}  # clave "METODO /patron" -> [inicio_ventana (epoch), contador]
_RL_LOCK = threading.Lock()


def _rl_key(metodo: str, local_path: str) -> str:
    """Clave del bucket: metodo + patron de ruta con params normalizados
    ({id}, {p0}, ... -> {p}) para no depender del nombre del parametro."""
    return metodo + " " + re.sub(r"\{[^}]+\}", "{p}", local_path)


def _ratelimit_headers(key: str):
    """Tres cabeceras x-ratelimit-* para un hit al bucket `key`.
    Ventana fija de 60 s anclada en el primer hit: primer hit de la
    ventana -> remaining = limit-1, reset = 60 (observado 205/205)."""
    limit = RATELIMIT_LIMITS.get(key, RATELIMIT_DEFAULT)
    now = time.time()
    with _RL_LOCK:
        st = _RL_STORE.get(key)
        if st is None or now - st[0] >= RATELIMIT_WINDOW_S:
            st = [now, 1]
            _RL_STORE[key] = st
        else:
            st[1] += 1
        elapsed = int(now - st[0])
        remaining = max(0, limit - st[1])
        reset = max(1, min(RATELIMIT_WINDOW_S, RATELIMIT_WINDOW_S - elapsed))
    return [("x-ratelimit-limit", str(limit)),
            ("x-ratelimit-remaining", str(remaining)),
            ("x-ratelimit-reset", str(reset))]


OTA_BY_SHA = {f["sha256"]: f for f in OTA_MANIFEST["files"]}
OTA_BY_PATH = {f["path"]: f for f in OTA_MANIFEST["files"]}
OTA_BY_BASE = {Path(f["path"]).name: f for f in OTA_MANIFEST["files"]}

# ------------------------------------------------------------ construccion del router
# Cada endpoint del contrato -> una entrada de router. local_path None =
# sin equivalente HTTP en este servidor (otro host, WS/WSS/IPC).
LOCAL_UPDATER = {
    "U01": "/updater/latest.yml",
    "U02": "/updater/{archivo}",
    "U03": "/updater/ota-manifest.json",
    "U04": "/updater/files/{sha256}",
}
LOCAL_TELEMETRY = {
    "T01": "/api/4512100240130048/envelope",
    "T02": "/api/4512100240130048/envelope",
    "T03": "/v1/event",
    "T04": "/cdn-cgi/trace",
}


def _clean_route(ruta: str) -> str | None:
    """Limpia una ruta del contrato a una ruta local (sin query). None si no localizable."""
    r = ruta.strip()
    if "{feed}" in r or "{origen}" in r:
        return None  # se resuelve via LOCAL_UPDATER
    # Quitar query y marcadores de query.
    r = r.split("?")[0]
    r = r.replace("{query}", "")
    if r.startswith("http://") or r.startswith("https://") or r.startswith("ws://") \
            or r.startswith("wss://") or "|" in r:
        return None
    if r.startswith("clerk-") or r.startswith("{"):
        return None
    if not r.startswith("/"):
        return None
    return r


def _local_path(ep: dict) -> str | None:
    eid = ep["id"]
    if ESTADO.get(eid) == "sin_implementar":
        # v19 (AutoBlur B265-B268) + v20 (B269 billing/blur-hours) + v21 (nota B178, sin cambio)
        # + v22 (cierre barrido, sin cambio) + v23 (cierre barrido 2a parte, sin cambio)
        # + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio) + v33 (silencio >=189 s 9a vez consecutiva + K07 efimero + LM K01 retrocede a septima generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 8a/9a pasada consecutiva + release /health fc04fdd + puerta y 404 NestJS en /widgets/health, con cambio) + v34 (silencio >=189 s 10a vez consecutiva + K07 efimero + LM K01 vuelve a la generacion de v31 + K02 nueva generacion + device_id se mantiene en 6ef83b0d 10a/11a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + redaccion Authorization: en el script de feed, sin cambio) + v35 (silencio >=189 s 11a vez consecutiva + K07 efimero + LM K01 misma generacion que v31 + K02 nueva generacion + device_id CAMBIA a 27af5841 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + captura mitmproxy grabando en su PC, sin cambio) + v36 (silencio >=189 s 12a vez consecutiva + K07 efimero + LM K01 nueva generacion ATL 11:48:28 + K02 nueva generacion DFW + cabecera nueva X-Clerk-Cell cell_01 en 5 respuestas Clerk + device_id se mantiene en 27af5841 3a/4a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro sigue sin llegar, sin cambio) + v37 (silencio >=189 s 13a vez consecutiva + K07 efimero + LM K01 nueva generacion ORD 14:31:04 + K02 misma LM LAX HIT + X-Clerk-Cell cell_01 se mantiene en 5 respuestas Clerk + device_id se mantiene en 27af5841 5a/6a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm Pro LLEGO (captura autenticada, ~30 endpoints a real_local con cuerpos reales), con cambio) + v38 (silencio >=189 s 14a vez consecutiva + K07 efimero + LM K01 nueva generacion LAX 18:39:38 + K02 nueva generacion SJC EXPIRED + X-Clerk-Cell cell_01 DESAPARECE de las 5 respuestas Clerk + device_id se mantiene en 27af5841 7a/8a pasada consecutiva + release /health sigue fc04fdd verificado en vivo + .mitm del DIRECTO LLEGO (1.648 flujos, router 305->306 con B270 + 19 endpoints a real_local con cuerpos reales) + mi-uso (B198 409 + B165 revisiones), con cambio) + v39 (silencio >=189 s 15a vez consecutiva + K07 efimero + LM K01 retrocede a 16:25:11 DEN + K02 nueva generacion MIA HIT + X-Clerk-Cell sigue AUSENTE 2a ventana + device_id CAMBIA a 987207e7 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + callbacks OAuth Discord/Twitch B271/B272 documentados sin_implementar, con cambio):
        # endpoint conocido del contrato, sin
        # implementacion local — no hay respuesta real observada que
        # replicar. La peticion cae en el 404 NestJS, que es la rama
        # no_backend que el cliente maneja (Jz: 404 -> auto-blur apagado).
        return None
    if eid in LOCAL_UPDATER:
        return LOCAL_UPDATER[eid]
    if eid in LOCAL_TELEMETRY:
        return LOCAL_TELEMETRY[eid]
    if ep["metodo"] in ("WS", "WSS", "IPC"):
        return None
    if ep["grupo"] in ("clerk", "realtime", "widgets") and ep["id"] not in ("W01",):
        # Hosts externos (Frontend API Clerk, api.openai.com, api.x.ai,
        # api.inworld.ai, youtube/deezer/spotify/apple, widgets host).
        return None
    if ep["grupo"] == "updater":
        return None
    ruta = _clean_route(ep["ruta"])
    if ruta is None:
        return None
    if ruta == "/health":
        return "/health"
    if ruta.startswith("/v1/") or ruta == "/v1":
        return ruta
    if ruta.startswith("/api/"):
        return ruta
    if ruta.startswith("/cdn-cgi/"):
        return ruta
    if ruta.startswith("/public/"):
        # v38 (B270, directo): endpoint publico sin prefijo /v1.
        return ruta
    if ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
        # v39 (B271/B272, callbacks OAuth): rutas raiz sin prefijo /v1.
        # Hoy dormida: sin_implementar devuelve None antes de llegar
        # aqui; documenta el enrutado cuando dejen de serlo (como el
        # /public/ de B270 en v38). Por ruta exacta, NO por prefijo:
        # B86 /discord/oauth/start y B78/B80 /auth/*/login-url ya van
        # bajo /v1/ y un prefijo generico las romperia.
        return ruta
    return "/v1" + ruta


def _compile(pattern: str) -> "re.Pattern[str]":
    # {param} (nombre con espacios incluido) -> [^/]+ ; * -> .*
    # Grupos nombrados p0, p1, ... en orden de aparicion.
    out = []
    n_param = 0
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == "{":
            j = pattern.index("}", i)
            out.append("(?P<p%d>[^/]+)" % n_param)
            n_param += 1
            i = j + 1
        elif c == "*":
            out.append(".*")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    return re.compile("^" + "".join(out) + "$")


class Route:
    __slots__ = ("ep", "local_path", "regex", "methods", "param_names")

    def __init__(self, ep: dict):
        self.ep = ep
        self.local_path = _local_path(ep)
        self.regex = _compile(self.local_path) if self.local_path else None
        m = ep["metodo"]
        self.methods = {"GET", "POST"} if m == "GET/POST" else {m}
        # Nombres de los {param} de la plantilla, en orden (para validar).
        self.param_names = re.findall(r"\{([^}]+)\}", self.local_path or "")


ROUTES: list[Route] = [Route(ep) for ep in ENDPOINTS]
LOCAL_ROUTES = [r for r in ROUTES if r.local_path]
_ROUTE_BY_ID = {r.ep["id"]: r for r in ROUTES}
assert len(ROUTES) == 308
# Sin duplicados (metodo, ruta local) salvo T01/T02 (mismo path Sentry).
_seen: dict[tuple[str, str], str] = {}
for r in LOCAL_ROUTES:
    for m in r.methods:
        k = (m, r.local_path)
        if k in _seen and r.ep["id"] not in ("T02",):
            raise AssertionError(f"ruta local duplicada: {k} ({_seen[k]} vs {r.ep['id']})")
        _seen[k] = r.ep["id"]

# Handlers especiales por id de endpoint (el resto usa el CRUD generico).
ESPECIAL = {
    "B89", "B90", "B91", "B108", "B97", "B98", "B109", "B110", "B111",
    "B196", "B197", "B198", "B199", "B200", "B201", "B202", "B203", "B204",
    "B205", "B206", "B207", "B208", "B263", "B77", "B244",
    "N02", "N03", "N04", "N06", "N07", "N08", "N09", "N10",
    "T01", "T02", "T03", "T04", "U01", "U02", "U03", "U04", "W01",
    "B135", "B139", "B214", "B47", "B48", "B85", "B82", "B76", "B75",
    "B175", "B174", "B190", "B125", "B49", "B226", "B74", "B122",
    "B126", "B253", "B254", "B172", "B33", "B34", "B162", "B164",
    "B169", "B231", "B20", "B246", "B165",
    "B04", "B104", "B110", "B112", "B113", "B114", "B116", "B117",
    "B118", "B119", "B132", "B133", "B193", "B57", "B59", "B70",
    "B73", "N05", "B270",
}
# POST de voz que exigen clave de tercero (501 sin ella).
REQUIERE_CLAVE = {
    "B108": ("OPENAI_API_KEY", "OpenAI STT gpt-4o-transcribe"),
    "B109": ("OPENAI_API_KEY", "OpenAI realtime (ephemeral client secret)"),
    "B111": ("OPENAI_API_KEY", "OpenAI vision"),
    "B97": ("OPENAI_API_KEY", "OpenAI realtime free-voice (voice-turn)"),
}
ACTION_WORDS = {
    "send", "claim", "start", "stop", "reroll", "resolve", "search",
    "rerun", "interpret", "summarize", "compose", "spoke", "scan",
    "claimable", "import", "add", "add-many", "choose", "heard", "seen",
    "close", "dismiss", "read-all", "dismiss-all", "duplicate", "draft",
    "cancel", "continue", "test-event", "gone", "replace", "lease",
    "moment", "went-live", "setup-snapshot", "did", "ack", "release",
    "control", "sync", "connect", "disconnect", "login-url", "typed",
    "welcome-seen", "checkout", "portal", "change-plan", "start-now",
    "resume", "credits", "events", "report", "upload", "answers",
    "messages", "lines", "unprompted", "transcribe", "usage",
}

CORS_HEADERS = [
    ("Access-Control-Allow-Origin", "*"),
    ("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS"),
    ("Access-Control-Allow-Headers",
     "Content-Type, X-API-Key, X-Client-Timezone, Authorization, "
     "X-Billing-Direct, X-Billing-Free, Idempotency-Key, X-Client-Type, "
     "X-Client-Platform, X-Client-Version"),
    ("Access-Control-Allow-Credentials", "true"),
    ("Access-Control-Expose-Headers", "X-Request-Id, X-API-Version"),
]


# ------------------------------------------------------------------ BD
DB_LOCK = threading.Lock()
SCHEMA_SQL = (ROOT / "schema.sql").read_text(encoding="utf-8")


def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# La conexion se crea en main(), DESPUES de resolver --db (v2: antes se
# abria aqui, al importar, y dejaba un dexter-clon.db parasito en el CWD
# aunque se pasara --db, con la conexion sin cerrar).
DB: sqlite3.Connection | None = None


def db_insert(table: str, data: dict, extra: dict | None = None) -> int:
    cols = ["data"]
    vals = [json.dumps(data, ensure_ascii=False)]
    if extra:
        for k, v in extra.items():
            cols.append(f'"{k}"')
            vals.append(v if isinstance(v, (int, float)) else json.dumps(v, ensure_ascii=False)
                        if isinstance(v, (dict, list)) else v)
    q = f'INSERT INTO "{table}" ({", ".join(cols)}) VALUES ({", ".join("?" * len(cols))})'
    with DB_LOCK:
        cur = DB.execute(q, vals)
        DB.commit()
        return cur.lastrowid


def recurso_kind(path: str) -> str:
    segs = [s for s in path.split("/")[2:] if s]  # tras /v1
    kind = "_".join(segs)
    return re.sub(r"[^a-z0-9_]+", "_", kind.lower()).strip("_") or "generico"


def recurso_get(kind: str, rid: str):
    with DB_LOCK:
        row = DB.execute(
            "SELECT data FROM recursos WHERE kind=? AND resource_id=?", (kind, rid)).fetchone()
    return json.loads(row["data"]) if row else None


def recurso_put(kind: str, rid: str, data: dict) -> None:
    with DB_LOCK:
        DB.execute(
            "INSERT INTO recursos(kind, resource_id, data, updated_at) VALUES(?,?,?,strftime('%Y-%m-%dT%H:%M:%fZ','now')) "
            "ON CONFLICT(kind, resource_id) DO UPDATE SET data=excluded.data, "
            "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now')",
            (kind, rid, json.dumps(data, ensure_ascii=False)))
        DB.commit()


def recurso_delete(kind: str, rid: str) -> bool:
    with DB_LOCK:
        cur = DB.execute("DELETE FROM recursos WHERE kind=? AND resource_id=?", (kind, rid))
        DB.commit()
        return cur.rowcount > 0


def recurso_list(kind: str, limit: int):
    with DB_LOCK:
        rows = DB.execute(
            "SELECT data FROM recursos WHERE kind=? ORDER BY id DESC LIMIT ?",
            (kind, limit)).fetchall()
    return [json.loads(r["data"]) for r in rows]


def suscripcion_dev() -> dict:
    with DB_LOCK:
        row = DB.execute(
            "SELECT plan, estado, trial_ends_at FROM suscripciones WHERE usuario_ref='dev' "
            "ORDER BY id DESC LIMIT 1").fetchone()
        if row is None:
            DB.execute("INSERT INTO suscripciones(usuario_ref, plan, estado) VALUES('dev','free','activa')")
            DB.commit()
            return {"plan": "free", "estado": "activa", "trial_ends_at": None}
        return dict(row)


def planes() -> list[dict]:
    with DB_LOCK:
        rows = DB.execute(
            "SELECT plan, precio_mensual_usd, precio_anual_mensual_usd, trial_dias "
            "FROM planes_billing ORDER BY precio_mensual_usd").fetchall()
    return [dict(r) for r in rows]

# ------------------------------------------------- xAI client_secrets (v6)
# Endpoint PUBLICO verificado en docs.x.ai (ephemeral-tokens, 2026-11-23):
# POST https://api.x.ai/v1/realtime/client_secrets
# {"expires_after": {"seconds": 300}}; NO admite "session" ni
# "expires_after.anchor". Respuesta {value, expires_at} (forma tomada de
# fuentes secundarias con verificacion en vivo ajena; NO VERIFICADA en
# vivo aqui — ver xai-efimera-v6.md §4.2). La URL se puede sobreescribir
# con DEXTER_CLON_XAI_CLIENT_SECRETS_URL (solo para tests con mock local).
XAI_CLIENT_SECRETS_URL = os.environ.get(
    "DEXTER_CLON_XAI_CLIENT_SECRETS_URL",
    "https://api.x.ai/v1/realtime/client_secrets")


# ------------------------------------------------------- helpers de red (upstreams)
def _http_json(url: str, payload: dict, headers: dict, timeout: int = 30):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:500]}
    except Exception as e:  # noqa: BLE001 - red no disponible, etc.
        return 0, {"error": f"{type(e).__name__}: {e}"}


def _multipart_transcribe(api_key: str, wav_bytes: bytes, filename: str = "audio.wav"):
    boundary = "----dexterclon" + secrets.token_hex(8)
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += b'Content-Disposition: form-data; name="model"\r\n\r\n'
    body += b"gpt-4o-transcribe\r\n"
    body += f"--{boundary}\r\n".encode()
    body += (f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
             "Content-Type: audio/wav\r\n\r\n").encode()
    body += wav_bytes + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/audio/transcriptions", data=body, method="POST",
        headers={"Authorization": "Bearer " + api_key,
                 "Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:500]}
    except Exception as e:  # noqa: BLE001
        return 0, {"error": f"{type(e).__name__}: {e}"}


# ------------------------------------------------------- audio / ONNX (stdlib + opcional)
def _wav_b64_a_pcm16(b64: str, max_s: int = 30):
    """Decodifica WAV base64 -> (muestras float32 mono 16 kHz, sr_orig).
    Solo stdlib (wave). Remuestreo lineal simple si sr != 16000."""
    raw = base64.b64decode(b64, validate=True)
    with wave.open(io.BytesIO(raw), "rb") as w:
        nch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        if sw != 2:
            raise ValueError("solo WAV PCM 16-bit")
        if n / max(sr, 1) > max_s:
            raise ValueError(f"audio mayor de {max_s} s")
        frames = w.readframes(n)
    import array as _array
    a = _array.array("h")
    a.frombytes(frames)
    if nch > 1:
        a = _array.array("h", [a[i] for i in range(0, len(a), nch)])
    x = [v / 32768.0 for v in a]
    if sr != 16000:
        out = []
        ratio = sr / 16000.0
        n_out = int(len(x) / ratio)
        for i in range(n_out):
            pos = i * ratio
            j = int(pos)
            frac = pos - j
            v0 = x[j]
            v1 = x[j + 1] if j + 1 < len(x) else v0
            out.append(v0 + (v1 - v0) * frac)
        x = out
    return x, sr


def _onnx_error():
    return 501, {
        "ok": False, "error": "onnxruntime_no_instalado",
        "detalle": "onnxruntime no esta instalado en el Python del sistema. "
                   "Instala con: pip install onnxruntime numpy scipy soundfile "
                   "o usa el venv que ya lo tiene en esta VM (NO VERIFICADO "
                   "que siga ahi en otra maquina): " + ONNX_VENV_HINT,
        "modelos": {
            "wakeword": "dexter_wakeword.onnx (ventana 25600, hop 1280, umbral 0.88)",
            "vad": "silero_vad.onnx (chunks [1,576] = 64 historial + 512 nuevas)",
        },
    }


# ------------------------------------------------------------------ handler
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "DexterClon/1.0"

    def log_message(self, fmt, *args):
        # v13 (log-message-v13.md): sin log aqui. BaseHTTPRequestHandler
        # llama a log_message por CADA send_response (via log_request) y
        # por cada send_error (via log_error + send_response): 1 peticion
        # con cuerpo no leido + keep-alive dejaba 3 lineas (2 con metodo
        # None). El log de peticion se emite una sola vez en _dispatch y
        # do_OPTIONS. Sin secretos: solo metodo y ruta (sin query).
        pass

    # -- utilidades de respuesta --------------------------------------
    def _send_json(self, status: int, obj, extra=(), api_headers=True,
                   ratelimit=None):
        body = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._send_bytes(status, body, "application/json; charset=utf-8", extra,
                         api_headers=api_headers, ratelimit=ratelimit)

    def _send_bytes(self, status: int, body: bytes, ctype: str, extra=(),
                    api_headers=True, ratelimit=None):
        # v6 (cabeceras-v6.md): el backend real lleva en TODA respuesta
        # JSON x-api-version: v1 + x-request-id UUIDv4 único por petición
        # (264/264 ficheros del sondeo). api_headers=False solo en las
        # superficies que en el real son OTRO servicio/host sin x-*:
        # el feed OTA R2 (/updater/*, /prod/*) y T04 (traza Cloudflare).
        # (v33: /widgets/health ya NO esta aqui: en el host backend lleva
        # puerta + 404 NestJS con x-*, ver release-fc04fdd-widgets-v33.md.)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Dexter-Clon", VERSION + " reconstruido")
        if api_headers:
            self.send_header("x-api-version", "v1")
            self.send_header("x-request-id", str(uuid.uuid4()))
            # v8 (x-ratelimit-v8.md): x-ratelimit-* en toda respuesta de
            # la app salvo: ratelimit=False explicito en el call site
            # (400 de validacion de esquema, 404 de router), ruta sin
            # contrato (_rl_key None), /health raiz y /v1/stream-panel/*.
            if ratelimit is not False and getattr(self, "_rl_key", None):
                ruta = urllib.parse.urlsplit(self.path).path
                if ruta != "/health" and not ruta.startswith("/v1/stream-panel/"):
                    for k, v in _ratelimit_headers(self._rl_key):
                        self.send_header(k, v)
        for k, v in list(CORS_HEADERS) + list(extra):
            self.send_header(k, v)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def _es_chunked(self):
        # Transfer-Encoding: chunked (token, case-insensitive; puede
        # venir como "chunked" o al final de "gzip, chunked").
        te = self.headers.get("Transfer-Encoding") or ""
        return "chunked" in [t.strip().lower() for t in te.split(",")]

    def _leer_chunked(self):
        # Lee un cuerpo chunked (RFC 9112 §7.1) de rfile y devuelve
        # (bytes_reensamblados, framing_valido). Tamano en hex por
        # linea (extension tras ';' ignorada), CRLF tras cada chunk,
        # trailers hasta linea vacia. En framing invalido o EOF
        # prematuro devuelve (b"", False) y marca close_connection:
        # el resto del stream no es fiable; la conexion se cierra
        # tras esta respuesta en vez de desyncar la siguiente
        # peticion. Sin limite total propio: igual que la rama
        # Content-Length (lee lo que el cliente anuncia).
        partes = []
        while True:
            linea = self.rfile.readline(65537)
            if not linea:
                self.close_connection = True
                return b"", False
            try:
                n = int(linea.split(b";", 1)[0].strip(), 16)
            except ValueError:
                self.close_connection = True
                return b"", False
            if n < 0:
                self.close_connection = True
                return b"", False
            if n == 0:
                while True:
                    t = self.rfile.readline(65537)
                    if not t or t in (b"\r\n", b"\n"):
                        break
                return b"".join(partes), True
            resto = n
            while resto > 0:
                trozo = self.rfile.read(min(resto, 65536))
                if not trozo:
                    self.close_connection = True
                    return b"", False
                partes.append(trozo)
                resto -= len(trozo)
            fin = self.rfile.readline(65537)
            if fin not in (b"\r\n", b"\n"):
                self.close_connection = True
                return b"", False

    def _drenar_cuerpo(self):
        # v13 (desync keep-alive, log-message-v13.md §3): si ningun
        # handler leyo el cuerpo (_cached_raw sigue None), leer y
        # descartar los Content-Length bytes que el cliente ya envio.
        # Sin drenar, la siguiente peticion de la misma conexion se
        # reinterpretaba (501 'Unsupported method' / 400 pelado).
        # Drenar NO cambia ningun byte en cable: solo consume lo que
        # el cliente ya mando; la respuesta de esta peticion y la de
        # la siguiente son las correctas (como en el backend real).
        # v14 (chunked-desync-v14.md): con Transfer-Encoding: chunked
        # no hay Content-Length que leer; se descarta el cuerpo
        # chunk a chunk. Con TE chunked + CL a la vez manda TE
        # (RFC 9112 §6.3) y se ignora CL.
        if getattr(self, "_cached_raw", None) is not None:
            return
        if self._es_chunked():
            self._leer_chunked()
            self._cached_raw = b""
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n > 0:
            self.rfile.read(n)
        self._cached_raw = b""

    def _read_body(self) -> bytes:
        # El cuerpo se lee UNA vez por request y se cachea: el gancho de
        # validacion de _dispatch lo lee antes que el handler.
        # v14: con Transfer-Encoding: chunked se decodifican los chunks
        # y se devuelve el cuerpo reensamblado (como lo ve NestJS en
        # el backend real); antes se devolvia b"" y las rutas enrutadas
        # respondian 400 bad_body con cuerpo chunked.
        if getattr(self, "_cached_raw", None) is not None:
            return self._cached_raw
        if self._es_chunked():
            raw, _ok = self._leer_chunked()
            self._cached_raw = raw
            return raw
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        raw = self.rfile.read(n) if n > 0 else b""
        self._cached_raw = raw
        return raw

    def _read_json(self):
        raw = self._read_body()
        if not raw:
            return None, b""
        try:
            return json.loads(raw.decode("utf-8")), raw
        except (ValueError, UnicodeDecodeError):
            return None, raw

    # -- enrutado -------------------------------------------------------
    def _route(self):
        parsed = urllib.parse.urlsplit(self.path)
        path = parsed.path
        if len(path) > 1 and path.endswith("/"):
            path = path.rstrip("/")
        query = dict(urllib.parse.parse_qsl(parsed.query))
        path_matches = []
        # Preferir la ruta mas especifica: menos parametros {..} antes que
        # mas (p. ej. /updater/ota-manifest.json antes que /updater/{archivo}).
        ordered = sorted(LOCAL_ROUTES,
                         key=lambda r: r.local_path.count("{"))
        for r in ordered:
            m = r.regex.match(path)
            if m:
                if self.command in r.methods:
                    return r, m.groupdict(), query, path
                path_matches.append(r)
        return None, path_matches, query, path

    def _not_found(self):
        self._send_json(404, {"ok": False, "error": "ruta_no_encontrada",
                              "clon": VERSION, "nota": "Ruta fuera del contrato v8 + OTA + AutoBlur (308 endpoints)."})

    @staticmethod
    def _ruta_no_existe(method: str, path: str):
        """Cuerpo 404 EXACTO observado: {"message":"Route M:<ruta> not found",
        "error":"Not Found","statusCode":404}."""
        return {"message": f"Route {method}:{path} not found",
                "error": "Not Found", "statusCode": 404}
    def _method_not_allowed(self, allowed):
        self._send_json(405, {"ok": False, "error": "method_not_allowed",
                              "permitidos": sorted(allowed)})

    # -- verbos ---------------------------------------------------------
    def do_GET(self):
        self._dispatch()

    def do_POST(self):
        self._dispatch()

    def do_PUT(self):
        self._dispatch()

    def do_PATCH(self):
        self._dispatch()

    def do_DELETE(self):
        self._dispatch()

    def do_OPTIONS(self):
        # v13: 1 linea de log por peticion (ver log_message).
        sys.stderr.write("[clon] %s %s\n" % (self.command, self.path.split("?")[0]))
        if not self.headers.get("Origin"):
            # OBSERVADO (replay v11, H07): preflight sin Origin ->
            # 400 "Invalid Preflight Request" (25 B, text/plain), con
            # x-api-version + x-request-id, sin RL. Con Origin el
            # comportamiento sigue NO VERIFICADO.
            body = b"Invalid Preflight Request"
            self.send_response(400)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("x-api-version", "v1")
            self.send_header("x-request-id", str(uuid.uuid4()))
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Access-Control-Expose-Headers",
                             "X-Request-Id, X-API-Version")
            self.end_headers()
            self.wfile.write(body)
            self._drenar_cuerpo()
            return
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.send_header("x-api-version", "v1")
        self.send_header("x-request-id", str(uuid.uuid4()))
        for k, v in CORS_HEADERS:
            self.send_header(k, v)
        self.end_headers()
        self._drenar_cuerpo()

    # -- despacho -------------------------------------------------------
    def _dispatch(self):
        # v13: 1 linea de log por peticion (ver log_message).
        sys.stderr.write("[clon] %s %s\n" % (self.command, self.path.split("?")[0]))
        # v13: drenar el cuerpo no leido al final (ver _drenar_cuerpo).
        try:
            self._dispatch_inner()
        finally:
            self._drenar_cuerpo()

    def _dispatch_inner(self):
        self._cached_raw = None
        # v17 (PROPUESTO): puerta X-API-Key observada en vivo (ver
        # raiz-backend-v17.md): sin clave -> 401 {"ok":false,
        # "error":"MISSING_API_KEY"} (38 B); clave invalida -> 401
        # {"ok":false,"error":"INVALID_API_KEY"} (38 B); ambas con
        # x-api-version + x-request-id y SIN x-ratelimit-* (ratelimit=False
        # explicito: _rl_key aun no esta fijado aqui).
        # Exenta: /health (200 sin clave, observado B-health) y las
        # superficies que en el real son OTRO servicio/host: el feed R2
        # (/updater/*, /prod/*); tambien las superficies locales del clon
        # (/__clon/*, /v1/local/*). do_OPTIONS no pasa
        # (v33: /widgets/health YA NO es exenta: en el host backend la
        # puerta la cubre y con clave da 404 NestJS; ver
        # release-fc04fdd-widgets-v33.md).
        # por aqui (preflight sin puerta: NO VERIFICADO en el real).
        # La validez solo se comprueba si DEXTER_CLON_API_KEY esta
        # definida: el valor real nunca se escribe en ficheros (mismo
        # patron que OPENAI_API_KEY/INWORLD_API_KEY/XAI_API_KEY). Sin
        # esa variable solo se exige presencia; la rama INVALID_API_KEY
        # queda inactiva hasta que el operador la defina.
        # /v1/events exento: la sonda SSE original no enviaba X-API-Key
        # (EventSource no puede enviar cabeceras propias) y el real
        # devolvio 401 0 B (ticket malo) y 400 234 B (sin ticket), no
        # MISSING_API_KEY; el ticket de la query es la auth del SSE.
        _p = urllib.parse.urlsplit(self.path).path
        if len(_p) > 1 and _p.endswith("/"):
            _p = _p.rstrip("/")
        if not (_p == "/health"
                or _p == "/v1/events"  # v17: SSE exento (EventSource no envia cabeceras; el ticket es la auth)
                or _p.startswith("/updater/") or _p.startswith("/prod/")
                or _p.startswith("/__clon/") or _p.startswith("/v1/local/")):
            _clave = self.headers.get("X-API-Key")
            if not _clave:
                self._send_json(401, {"ok": False, "error": "MISSING_API_KEY"},
                                ratelimit=False)
                return
            _esperada = os.environ.get("DEXTER_CLON_API_KEY")
            if _esperada and not hmac.compare_digest(_clave, _esperada):
                self._send_json(401, {"ok": False, "error": "INVALID_API_KEY"},
                                ratelimit=False)
                return
        route, info, query, path = self._route()
        # v8 (x-ratelimit-v8.md): clave del bucket de rate-limit (patron
        # de ruta normalizado) o None si la ruta no existe en el contrato
        # (404 de router y superficies del clon: sin x-ratelimit-*).
        self._rl_key = _rl_key(self.command, route.local_path) if route is not None else None
        if route is None:
            if info:  # la ruta existe con otro metodo
                allowed = set()
                for r in info:
                    allowed |= r.methods
                self._method_not_allowed(allowed)
            elif path.startswith("/__clon/"):
                self._clon_meta(path)
            elif path.startswith("/v1/local/"):
                self._local_extra(path, query)
            elif path == "/v1/health":
                # OBSERVADO (H02): el /health real esta en la raiz, no en /v1.
                self._send_json(404, self._ruta_no_existe("GET", "/v1/health"))
            elif path in ("/updater/latest-mac.yml",
                          "/prod/latest.yml",
                          "/prod/latest-mac.yml") and self.command == "GET":
                # OBSERVADO (latest-yml-v8.md §2/§5 P2; feed 3.5.4
                # desde v18, sin-sondeo-v18.md §4). /prod/* son las
                # rutas REALES del feed; /updater/latest-mac.yml es el
                # alias local (simetrico a U01). Sin x-* (v6): el R2 real
                # no lleva x-api-version/x-request-id (cabeceras-v6.md
                # §1.4; Server: cloudflare, no-cache). /prod/latest-linux.yml
                # sigue 404 (el real 404: no hay nada para Linux en el feed).
                if path.endswith("latest-mac.yml"):
                    _body, _etag, _lm = (LATEST_MAC_YML_BYTES,
                                         LATEST_MAC_YML_ETAG, LATEST_MAC_YML_LM)
                else:
                    _body, _etag, _lm = (LATEST_YML_BYTES,
                                         LATEST_YML_ETAG, LATEST_YML_LM)
                self._send_bytes(200, _body, "application/yaml",
                                 extra=[("Cache-Control", "no-cache"),
                                        ("ETag", _etag),
                                        ("Last-Modified", _lm)],
                                 api_headers=False)
            elif path in ("/updater/renderer/manifest.json",
                          "/prod/renderer/manifest.json") and self.command == "GET":
                # OBSERVADO (sesion-v3, 11 sesiones): el cliente packed pide
                # el SOBRE firmado del manifiesto OTA (65.621 B) en esta ruta.
                # /prod/... es la ruta REAL del feed R2 ({R2}/prod/...);
                # /updater/... es el alias local del clon (v2). El canal del
                # cliente es el ultimo segmento del feed (main.js:69282): con
                # feed .../prod el motivo es main_mismatch (igual que en real);
                # con .../updater seria other_channel (artefacto del test).
                # Sin x-* (v6): el R2 real no lleva x-api-version/x-request-id
                # (cabeceras-v6.md §1.4; Server: cloudflare, no-cache).
                self._send_bytes(200, _ota_envelope_bytes(),
                                 "application/json; charset=utf-8",
                                 api_headers=False)
            elif (path.startswith("/updater/renderer/files/")
                  or path.startswith("/prod/renderer/files/")) and self.command == "GET":
                # OBSERVADO (sondas sesion-v3): misma forma que U04 pero en
                # la ruta del feed real. sha256 del fichero OTA.
                # Sin x-* (v6): superficie del feed R2 (ver arriba).
                sha = path.rsplit("/", 1)[-1]
                f = OTA_BY_SHA.get(sha)
                if f is None:
                    self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
                                          "detalle": "sha256 no presente en el manifiesto OTA."},
                                    api_headers=False)
                else:
                    self._serve_ota_file(f)
            else:
                if path.startswith("/v1/"):
                    # OBSERVADO (replay v11, B178): ruta /v1/* fuera del
                    # router -> 404 NestJS exacto, sin RL.
                    self._send_json(404, self._ruta_no_existe(self.command, path))
                else:
                    # v17 (PROPUESTO): con clave valida el real sirve 404
                    # NestJS en TODA ruta desconocida fuera de /v1/
                    # (observado: / -> 72 B sha 91d4e3c2..., /test -> 76 B
                    # sha 7eb58f6c..., /no-existe -> 81 B sha 6ff7b741...).
                    # _not_found() (133 B ruta_no_encontrada) queda solo
                    # para las superficies locales (/__clon/*, /v1/local/*).
                    self._send_json(404, self._ruta_no_existe(self.command, path))
            return
        ep = route.ep
        params = info
        eid = ep["id"]
        # -- STRICT_AUTH (v3): JWT Clerk antes que nada (solo STRICT_AUTH=1).
        # La autenticacion precede a validacion y a handlers: en el real,
        # sin Bearer valido estos 158 endpoints devuelven 401 sea cual sea
        # el body. Los ids fuera de la tabla devuelven None y no se tocan.
        strict = _strict_auth()
        if strict is not None:
            r = strict.check(eid, self.headers.get("Authorization"))
            if r is not None:
                self._send_json(r[0], r[1])
                return
        # -- matriz de comportamiento OBSERVADA (captura total 2026-12-06) --
        if eid in S500:
            # B146-B149: 500 INTERNAL_ERROR sistematico (37 B) SIN
            # Authorization (sondeo). v38 (directo): B146 CON sesion
            # devuelve 200 {"ok": true} (11 B); B147-B149 siguen en
            # 500 (sin evidencia nueva). Hipotesis alternativa NO
            # VERIFICADA: el discriminador podria ser que el id de
            # notificacion exista (el sondeo usaba un id fabricado).
            if eid == "B146" and self.headers.get("Authorization"):
                self._send_json(200, {"ok": True})
                return
            self._send_json(500, {"ok": False, "error": "INTERNAL_ERROR"})
            return
        if eid in NO_EXISTEN_404:
            if eid in ("B215", "B216"):
                self._send_json(404, {"ok": False, "error": "NOT_AVAILABLE"})
            elif eid == "B09":
                self._send_json(404, self._ruta_no_existe(
                    "PATCH", f"/v1/integrations/{params.get('p0', '')}"),
                    ratelimit=False)
            elif eid == "B61":
                self._send_json(404, self._ruta_no_existe(
                    "GET", f"/v1/orchestrator/websearch-job/{params.get('p0', '')}"),
                    ratelimit=False)
            elif eid == "B209":
                self._send_json(404, self._ruta_no_existe(
                    "POST", "/v1/agent/frontend-report"),
                    ratelimit=False)
            elif eid == "B186":
                self._send_json(404, self._ruta_no_existe(
                    "GET", "/v1/feedback/checkin"),
                    ratelimit=False)
            return
        if eid == "B121":
            # Solo /test (y sub-paths no listados) no existe; vistos:
            # /intro, /remember, /prep-rule (schemas-reales §3).
            if params.get("p0") not in ("intro", "remember", "prep-rule"):
                self._send_json(404, self._ruta_no_existe(
                    "POST", f"/v1/stream-manager/{params.get('p0', '')}"),
                    ratelimit=False)
                return
        if eid == "B178":
            # La ruta no existe ni con la query corregida (B178-corr).
            qs = urllib.parse.urlsplit(self.path).query
            ruta = "/v1/screen-watch" + ("?" + qs if qs else "")
            self._send_json(404, self._ruta_no_existe("POST", ruta),
                            ratelimit=False)
            return
        if eid == "B01":
            # v37 (captura Pro): con Authorization -> cuerpo real
            # observado; sin ella -> 200 {"ok":false,"user":null} (24 B).
            if self.headers.get("Authorization"):
                self._send_json(200, _cp_body("B01"))
            else:
                self._send_json(200, {"ok": False, "user": None})
            return
        if eid in S200_NO_AUTH:
            # v37 (captura Pro): los 8 con puerta sirven el cuerpo
            # real observado cuando hay Authorization; sin ella,
            # 200 {"ok":false,"error":"Not authenticated"} (40 B).
            if eid in CAPTURA_PRO_GATED and self.headers.get("Authorization"):
                self._send_json(200, _cp_body(eid))
            else:
                self._send_json(200, {"ok": False, "error": "Not authenticated"})
            return
        # -- validacion Zod OBSERVADA (60 endpoints con 400) --------------
        if eid in VALIDACION:
            payload, raw = self._read_json()
            if not raw or payload is not None:
                cuerpo = payload if isinstance(payload, dict) else {}
                valores = {}
                for name, key in zip(route.param_names,
                                     [params.get(f"p{i}") for i in range(len(route.param_names))]):
                    if key is not None:
                        valores[name] = key
                valores.update(query)
                valores.update(cuerpo)
                res = _validar(eid, valores, cuerpo_vacio=(not cuerpo))
                if res is not None:
                    if res[0] == "exacto":
                        self._send_json(400, res[1])
                    else:
                        self._send_json(400, {"ok": False,
                                              "error": "VALIDATION_FAILED",
                                              "issues": res[1]},
                                      ratelimit=False)
                    return
        if eid in ESPECIAL:
            self._especial(ep, params, query, path)
        else:
            self._generico(route, params, query, path)

    # -- meta del clon (NO forma parte de los 289) ----------------------
    def _clon_meta(self, path: str):
        if path == "/__clon/router":
            self._send_json(200, {
                "ok": True, "clon": VERSION, "total": len(ENDPOINTS),
                "local_http": len({(r.local_path) for r in LOCAL_ROUTES}),
                "endpoints": [
                    {"id": r.ep["id"], "grupo": r.ep["grupo"], "metodo": r.ep["metodo"],
                     "ruta": r.ep["ruta"], "estado": r.ep["estado"],
                     "implementacion": ESTADO[r.ep["id"]],
                     "local_path": r.local_path}
                    for r in ROUTES]})
        elif path == "/__clon/info":
            self._send_json(200, {
                "ok": True, "clon": VERSION,
                "db": str(DB_PATH), "db_existe": DB_PATH.exists(),
                "ota_dir": str(OTA_DIR), "ota_dir_existe": OTA_DIR.exists(),
                "ota_manifiesto": OTA_MANIFEST["id"], "ota_app_version": OTA_MANIFEST["app_version"],
                "ota_archivos": len(OTA_MANIFEST["files"]),
                "claves_configuradas": {  # solo booleanos, nunca valores
                    "OPENAI_API_KEY": _key_present("OPENAI_API_KEY"),
                    "INWORLD_API_KEY": _key_present("INWORLD_API_KEY"),
                    "XAI_API_KEY": _key_present("XAI_API_KEY"),
                    "CLERK_SECRET_KEY": _key_present("CLERK_SECRET_KEY")},
                "onnxruntime_disponible": self._ort_available(),
                "modo_auth": ("strict (STRICT_AUTH=1, JWT Clerk RS256 verificado; ver auth/README-auth.md)"
                              if _strict_auth() is not None else
                              "desarrollo (sin verificacion JWT Clerk real; ver README)")})
        elif path == "/__clon/dev-login" and self.command == "POST":
            token = "dev-" + secrets.token_hex(16)
            h = hashlib.sha256(token.encode()).hexdigest()
            with DB_LOCK:
                DB.execute("INSERT OR IGNORE INTO dev_tokens(token_sha256) VALUES(?)", (h,))
                DB.commit()
            self._send_json(200, {
                "ok": True, "dev_token": token, "modo": "desarrollo",
                "advertencia": "Token SOLO para desarrollo local. No es un token Clerk real; "
                               "el login real de Dexter (Clerk) NO esta implementado en v2."})
        else:
            self._not_found()

    @staticmethod
    def _ort_available() -> bool:
        try:
            import onnxruntime  # noqa: F401
            return True
        except ImportError:
            return False

    # -- endpoints locales extra del clon (NO forman parte de los 289) --
    def _local_extra(self, path: str, query: dict):
        if path == "/v1/local/wakeword" and self.command == "POST":
            self._onnx_wakeword()
        elif path == "/v1/local/vad" and self.command == "POST":
            self._onnx_vad()
        elif path == "/v1/local/tts" and self.command == "POST":
            self._local_tts()
        elif path == "/v1/local/wakeword" or path == "/v1/local/vad" or path == "/v1/local/tts":
            self._method_not_allowed({"POST"})
        else:
            self._not_found()

    def _local_tts(self):
        payload, _ = self._read_json()
        if not _key_present("INWORLD_API_KEY"):
            status, obj = 501, {
                "ok": False, "error": "sin_clave_configurada",
                "detalle": "Falta INWORLD_API_KEY. El TTS real (Inworld inworld-tts-1.5-mini, "
                           "voz Mark) no se puede llamar sin ella.",
                "mock_ejemplo": {"MOCK": True, "voz": "Mark", "modelo": "inworld-tts-1.5-mini",
                                 "audio": None,
                                 "nota": "Ejemplo MOCK, nunca audio real."}}
            self._send_json(status, obj)
            return
        # Con clave: intento real contra Inworld (esquema de auth NO VERIFICADO
        # en el material; si el upstream responde 4xx se devuelve 502 honesto).
        text = (payload or {}).get("text", "") if isinstance(payload, dict) else ""
        import urllib.error
        req = urllib.request.Request(
            "https://api.inworld.ai/tts/v1/voice:stream",
            data=json.dumps({"text": text, "voiceId": "Mark",
                             "modelId": "inworld-tts-1.5-mini"}).encode(),
            method="POST",
            headers={"Authorization": "Bearer " + os.environ["INWORLD_API_KEY"],
                     "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                audio = resp.read()
            self._send_bytes(200, audio, "audio/mpeg")
        except urllib.error.HTTPError as e:
            self._send_json(502, {"ok": False, "error": "upstream_error",
                                  "status_upstream": e.code,
                                  "detalle": "Inworld rechazo la peticion (esquema de auth no verificado)."})
        except Exception as e:  # noqa: BLE001
            self._send_json(502, {"ok": False, "error": "upstream_error", "detalle": str(e)[:200]})

    # -- ONNX local -----------------------------------------------------
    def _onnx_wakeword(self):
        payload, _ = self._read_json()
        if not isinstance(payload, dict) or not payload.get("audio_wav_b64"):
            self._send_json(400, {"ok": False, "error": "bad_body",
                                  "detalle": "Se espera JSON {audio_wav_b64: <WAV 16-bit base64>}"})
            return
        if not self._ort_available():
            self._send_json(*_onnx_error())
            return
        try:
            x, _sr = _wav_b64_a_pcm16(payload["audio_wav_b64"])
        except Exception as e:  # noqa: BLE001
            self._send_json(400, {"ok": False, "error": "bad_audio", "detalle": str(e)[:200]})
            return
        import numpy as np
        import onnxruntime as ort
        model = OTA_DIR / "wakeword" / "dexter_wakeword.onnx"
        if not model.exists():
            alt = Path.home() / "workspace/dexter-forense/extraido/exe-asar/dist/wakeword/dexter_wakeword.onnx"
            model = alt if alt.exists() else model
        sess = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
        WINDOW, HOP, UMBRAL = 25600, 1280, 0.88
        audio = np.asarray(x, dtype=np.float32)
        if len(audio) < WINDOW:
            audio = np.concatenate([audio, np.zeros(WINDOW - len(audio), dtype=np.float32)])
        probs = []
        for start in range(0, len(audio) - WINDOW + 1, HOP):
            win = audio[start:start + WINDOW][None, :].astype(np.float32)
            probs.append(float(sess.run(["prob"], {"audio": win})[0][0]))
        mx = max(probs) if probs else 0.0
        detectado = mx >= UMBRAL
        db_insert("wakeword_evento", {"max_prob": mx, "detectado": detectado,
                                      "ventanas": len(probs), "umbral": UMBRAL},
                  {"kind": "pos" if detectado else "neg"})
        self._send_json(200, {
            "ok": True, "origen": "EXTRAIDO (modelo real del cliente)",
            "modelo": "dexter_wakeword.onnx", "keyword": "Hey Dexter",
            "ventanas": len(probs), "max_prob": round(mx, 4),
            "umbral": UMBRAL, "detectado": detectado,
            "protocolo": "ventana 25600 (1,6 s @16 kHz), hop 1280, 2 consecutivas + refractario 1500 ms (model.json)"})

    def _onnx_vad(self):
        payload, _ = self._read_json()
        if not isinstance(payload, dict) or not payload.get("audio_wav_b64"):
            self._send_json(400, {"ok": False, "error": "bad_body",
                                  "detalle": "Se espera JSON {audio_wav_b64: <WAV 16-bit base64>}"})
            return
        if not self._ort_available():
            self._send_json(*_onnx_error())
            return
        try:
            x, _sr = _wav_b64_a_pcm16(payload["audio_wav_b64"])
        except Exception as e:  # noqa: BLE001
            self._send_json(400, {"ok": False, "error": "bad_audio", "detalle": str(e)[:200]})
            return
        import numpy as np
        import onnxruntime as ort
        model = OTA_DIR / "vad" / "silero_vad.onnx"
        sess = ort.InferenceSession(str(model), providers=["CPUExecutionProvider"])
        audio = np.asarray(x, dtype=np.float32)
        state = np.zeros((2, 1, 128), dtype=np.float32)
        hist = np.zeros(64, dtype=np.float32)
        probs, n_voz = [], 0
        for i in range(0, len(audio), 512):
            chunk = audio[i:i + 512]
            if len(chunk) < 512:
                chunk = np.concatenate([chunk, np.zeros(512 - len(chunk), dtype=np.float32)])
            inp = np.concatenate([hist, chunk])[None, :].astype(np.float32)
            out, state = sess.run(["output", "stateN"],
                                  {"input": inp, "state": state,
                                   "sr": np.array(16000, dtype=np.int64)})
            p = float(out[0][0])
            probs.append(round(p, 4))
            n_voz += int(p >= 0.5)
            hist = inp[0][512:]
        self._send_json(200, {
            "ok": True, "origen": "EXTRAIDO (modelo real del cliente)",
            "modelo": "silero_vad.onnx", "ventanas": len(probs),
            "ventanas_con_voz": n_voz, "umbral": 0.5,
            "protocolo": "entrada [1,576] = 64 historial + 512 nuevas; estado recurrente arrastrado",
            "probs": probs[:200]})

    # -- handlers especiales --------------------------------------------
    def _especial(self, ep: dict, params: dict, query: dict, path: str):
        eid = ep["id"]
        method = self.command
        # v37 (captura Pro): cuerpos reales autenticados.
        if eid in CAPTURA_PRO_ESPECIAL:
            self._captura_pro(eid, params, query)
            return
        # v38 (directo): cuerpos reales del directo con OBS.
        if eid in CAPTURA_DIRECTO_ESPECIAL:
            self._captura_directo(eid, params, query)
            return
        if eid == "B263":  # GET /health (OBSERVADO: 72 B, release fc04fdd desde v33)
            self._send_bytes(200, health_body(), "application/json; charset=utf-8")
            return
        if eid == "B89":  # POST /v1/access/status (OBSERVADO, 48 B exactos)
            payload, _ = self._read_json()
            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            device_id = payload.get("device_id")
            if not isinstance(device_id, str) or len(device_id) != 32:
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            # El gate esta desactivado en el real (gate_enabled:false siempre
            # en lo observado). "locked*" -> unlocked:false es una heuristica
            # del clon (RECONSTRUIDO; el real nunca se vio devolver locked).
            unlocked = not device_id.startswith("locked")
            try:
                db_insert("sesion_acceso",
                          {"ok": True, "unlocked": unlocked, "gate_enabled": False},
                          {"device_id": device_id})
            except sqlite3.Error:
                pass
            self._send_json(200, {"ok": True, "unlocked": unlocked,
                                  "gate_enabled": False})
            return
        if eid == "B77":  # POST /v1/desktop/ui-updates (OBSERVADO, 22 B)
            payload, _ = self._read_json()
            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            # Request real observado en trafico: 6 campos. La forma del 400
            # es RECONSTRUIDA (estilo Zod, como en el resto de rutas): ningun
            # request invalido de B77 fue sondeado.
            issues = []
            for campo in ("install_id", "app_version", "platform", "arch", "channel"):
                v = payload.get(campo)
                if v is None:
                    issues.append({"keyword": "invalid_type",
                                   "instancePath": "/" + campo,
                                   "schemaPath": f"#/{campo}/invalid_type",
                                   "message": "Invalid input: expected string, received undefined",
                                   "params": {"expected": "string"}})
                elif not isinstance(v, str):
                    issues.append({"keyword": "invalid_type",
                                   "instancePath": "/" + campo,
                                   "schemaPath": f"#/{campo}/invalid_type",
                                   "message": "Invalid input: expected string, received "
                                              + _tipo_json(v),
                                   "params": {"expected": "string"}})
            ev = payload.get("events")
            if ev is None:
                issues.append({"keyword": "invalid_type",
                               "instancePath": "/events",
                               "schemaPath": "#/events/invalid_type",
                               "message": "Invalid input: expected array, received undefined",
                               "params": {"expected": "array"}})
            elif not isinstance(ev, list):
                issues.append({"keyword": "invalid_type",
                               "instancePath": "/events",
                               "schemaPath": "#/events/invalid_type",
                               "message": "Invalid input: expected array, received "
                                          + _tipo_json(ev),
                               "params": {"expected": "array"}})
            if issues:
                # v8 (x-ratelimit-v8.md): 400 de validacion de esquema
                # (VALIDATION_FAILED + issues[]) sin x-ratelimit-* (57/57).
                self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                      "issues": issues},
                                ratelimit=False)
                return
            # OBSERVADO (captura total + sesion-v3): el real devuelve
            # stored = nº de eventos (stored:0 con events:[], stored:1 con
            # 1 evento "seen"/main_mismatch). El clon guarda una copia local
            # para inspeccion y reporta el mismo conteo.
            try:
                db_insert("evento_telemetria",
                          {"fuente": "desktop-ui-updates", "payload": payload})
            except sqlite3.Error:
                pass
            self._send_json(200, {"ok": True, "stored": len(ev)})
            return
        if eid == "B244":  # GET /v1/designer/templates (OBSERVADO, 277.253 B)
            self._send_bytes(200, TEMPLATES_BYTES, "application/json; charset=utf-8")
            return
        if eid == "B90":  # POST /v1/events/ticket
            payload, _ = self._read_json()
            # v38 (directo): el ticket real tiene 22 caracteres
            # [A-Za-z0-9_-] (estilo nanoid), no 32 hex.
            ticket = "".join(secrets.choice(
                "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")
                for _ in range(22))
            with DB_LOCK:
                DB.execute("INSERT INTO tickets_sse(ticket, device_id) VALUES(?,?)",
                           (ticket, (payload or {}).get("device_id") if isinstance(payload, dict) else None))
                DB.commit()
            self._send_json(200, {"ok": True, "ticket": ticket, "expires_in": 60})
            return
        if eid == "B91":  # GET /v1/events SSE
            self._sse(query)
            return
        if eid in ("B196", "B197", "B198", "B199", "B200", "B201", "B202",
                   "B203", "B204", "B205", "B206", "B207", "B208"):
            self._billing(eid, params, query)
            return
        if eid in ("T01", "T02"):  # Sentry envelope (intake local)
            raw = self._read_body()
            with DB_LOCK:
                DB.execute("INSERT INTO eventos_telemetria(fuente, cuerpo) VALUES(?,?)",
                           ("sentry", raw[:1000000].decode("utf-8", "replace")))
                DB.commit()
            # OBSERVADO (v18, sin-sondeo-v18.md §2): el ingest real
            # responde 200 con cuerpo "{}" (2 B; trafico v3, flows.json
            # idx 50 + respuestas/0049-resp.bin, sha 44136fa3...). El
            # cliente lo ignora (fire-and-forget); el envelope queda
            # almacenado en eventos_telemetria como antes.
            self._send_json(200, {})
            return
        if eid == "T03":  # Clerk telemetry /v1/event (intake local)
            payload, raw = self._read_json()
            with DB_LOCK:
                DB.execute("INSERT INTO eventos_telemetria(fuente, cuerpo) VALUES(?,?)",
                           ("clerk-telemetry", raw[:1000000].decode("utf-8", "replace")))
                DB.commit()
            self._send_json(200, {"ok": True, "almacenado": True})
            return
        if eid == "T04":  # GET /cdn-cgi/trace (texto reconstruido)
            body = ("fl=1f\nip=127.0.0.1\nts=%d\nvisit_scheme=http\n"
                    "uag=dexter-clon-backend-v1\nloc=ES\n"
                    "# RECONSTRUIDO: la respuesta real de Cloudflare no esta en el material.\n"
                    % int(time.time())).encode()
            # Sin x-* (v6): la traza real es de Cloudflare, no del backend.
            self._send_bytes(200, body, "text/plain; charset=utf-8",
                             api_headers=False)
            return
        if eid in ("U01", "U02", "U03", "U04"):
            self._updater(eid, params)
            return
        if eid == "W01":  # GET /v1/designer/a/{id}
            # OBSERVADO (replay v11, W01): el real devuelve 404 con
            # 0 bytes (con RL 600/599/60 y x-*). Elimina el mock local.
            self._send_bytes(404, b"", "application/json; charset=utf-8")
            return
        if eid == "B109":
            # v37 (captura Pro): sin proposito -> xAI (como el cliente
            # real, que llama sin ?purpose); read_aloud/xai/grok -> xAI.
            # El proposito puede venir en el body; _read_body cachea.
            purpose = query.get("purpose")
            if purpose is None:
                _payload, _ = self._read_json()
                if isinstance(_payload, dict):
                    purpose = _payload.get("purpose")
            if purpose in (None, "read_aloud", "xai", "grok"):
                self._b109_xai()
                return
        if eid in ("B108", "B109", "B111"):
            self._voz_con_clave(eid, query)
            return
        if eid == "B97":  # voice-turn: puente realtime (v3, realtime/)
            # OBSERVADO (cliente main.js): Ti.voiceTurn -> POST
            # /dexter-chat/voice-turn {} y espera {ok, live, key, turnId}.
            # Con OPENAI_API_KEY se pide una sesion de transcripcion
            # efimera a OpenAI y su client_secret es la key del turno
            # (igual que B109 para purpose "transcri"). Sin clave: 501.
            # El turno WS en si (subprotocolos ["realtime",
            # "openai-insecure-api-key.<key>"]) lo atiende RealtimeBridge
            # contra wss://api.openai.com/v1/realtime?intent=transcription;
            # esta ruta HTTP solo emite la credencial del turno.
            if not _key_present("OPENAI_API_KEY"):
                self._send_json(501, {
                    "ok": False, "error": "sin_clave_configurada",
                    "detalle": "Falta OPENAI_API_KEY. OpenAI realtime free-voice "
                               "(voice-turn) no se puede llamar sin ella.",
                    "mock_ejemplo": {
                        "MOCK": True, "key": "[MOCK] clave efimera de ejemplo",
                        "live": False, "turnId": "[MOCK]",
                        "nota": "Ejemplo MOCK, nunca una clave real."}})
                return
            status, obj = _http_json(
                "https://api.openai.com/v1/realtime/transcription_sessions",
                {"model": "gpt-4o-transcribe"},
                {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
            if status == 0 or status >= 400:
                self._send_json(502, {"ok": False, "error": "upstream_error",
                                      "status_upstream": status,
                                      "detalle": str(obj)[:300]})
                return
            secret = obj.get("client_secret") if isinstance(obj, dict) else None
            if isinstance(secret, dict):
                secret = secret.get("value")
            if not secret:
                self._send_json(502, {"ok": False, "error": "upstream_error",
                                      "detalle": "OpenAI no devolvio client_secret."})
                return
            self._send_json(200, {"ok": True, "live": True, "key": secret,
                                  "turnId": str(uuid.uuid4())})
            return
        if eid == "B98":  # usage: registro local (B110 es directo en v38)
            payload, _ = self._read_json()
            db_insert("evento_telemetria",
                      {"fuente": eid, "payload": payload or {}})
            self._send_json(200, {"ok": True, "registrado": True})
            return
        if eid == "N02":  # POST /access/redeem (OTA; respuesta RECONSTRUIDA)
            payload, _ = self._read_json()
            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            code = payload.get("code")
            if code is None or not isinstance(code, str):
                self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                      "issues": [{
                                          "keyword": "invalid_type",
                                          "instancePath": "/code",
                                          "schemaPath": "#/code/invalid_type",
                                          "message": "Invalid input: expected string, "
                                                     "received " + ("undefined" if code is None
                                                                    else _tipo_json(code)),
                                          "params": {"expected": "string"}}]},
                                ratelimit=False)
                return
            if not code.strip():
                self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                      "issues": [{
                                          "keyword": "too_small",
                                          "instancePath": "/code",
                                          "schemaPath": "#/code/too_small",
                                          "message": "Too small: expected string to have "
                                                     ">=1 characters",
                                          "params": {"origin": "string", "minimum": 1,
                                                     "inclusive": True}}]},
                                ratelimit=False)
                return
            try:
                db_insert("sesion_acceso",
                          {"ok": True, "unlocked": True, "allowed": True,
                           "code_sha256": hashlib.sha256(
                               code.strip().encode()).hexdigest()},
                          {"device_id": payload.get("device_id")})
            except sqlite3.Error:
                pass
            self._send_json(200, {"ok": True, "unlocked": True, "allowed": True,
                                  "reconstruido": True})
            return
        if eid == "N03":  # POST /billing/change-preview (correccion OTA de B199)
            self._billing("B199", params, query)
            return
        if eid == "N04":  # POST /commands/preview (OTA; RECONSTRUIDO)
            payload, _ = self._read_json()
            try:
                db_insert("evento_telemetria",
                          {"fuente": "commands-preview", "payload": payload or {}})
            except sqlite3.Error:
                pass
            self._send_json(200, {"ok": True, "reconstruido": True,
                                  "response": "", "is_live": False})
            return
        if eid == "N06":  # POST /feedback/checkin (correccion OTA de B186)
            try:
                db_insert("evento_telemetria",
                          {"fuente": "feedback-checkin",
                           "payload": {"checkin": True}})
            except sqlite3.Error:
                pass
            self._send_json(200, _cp_body("N06"))
            return
        if eid == "N07":  # PATCH /integrations/{id}/enabled (OTA)
            payload, _ = self._read_json()
            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            enabled = payload.get("enabled")
            if not isinstance(enabled, bool):
                self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                      "issues": [{
                                          "keyword": "invalid_type",
                                          "instancePath": "/enabled",
                                          "schemaPath": "#/enabled/invalid_type",
                                          "message": "Invalid input: expected boolean, "
                                                     "received " + ("undefined" if enabled is None
                                                                    else _tipo_json(enabled)),
                                          "params": {"expected": "boolean"}}]},
                                ratelimit=False)
                return
            rid = params.get("p0", "")
            recurso_put("integrations_enabled", rid,
                        {"id": rid, "enabled": enabled})
            self._send_json(200, {"ok": True, "reconstruido": True,
                                  "id": rid, "enabled": enabled})
            return
        if eid == "N08":  # GET /moderation/ai-global-rule (OTA)
            item = recurso_get("moderation_ai_global_rule", "global")
            self._send_json(200, {"ok": True, "reconstruido": True,
                                  "text": (item or {}).get("text", "")})
            return
        if eid == "N09":  # PUT /moderation/ai-global-rule (OTA)
            payload, _ = self._read_json()
            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "bad_body"})
                return
            text = payload.get("text")
            if not isinstance(text, str):
                self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                      "issues": [{
                                          "keyword": "invalid_type",
                                          "instancePath": "/text",
                                          "schemaPath": "#/text/invalid_type",
                                          "message": "Invalid input: expected string, "
                                                     "received " + ("undefined" if text is None
                                                                    else _tipo_json(text)),
                                          "params": {"expected": "string"}}]},
                                ratelimit=False)
                return
            recurso_put("moderation_ai_global_rule", "global",
                        {"id": "global", "text": text})
            self._send_json(200, {"ok": True, "reconstruido": True, "text": text})
            return
        if eid == "N10":  # DELETE /moderation/blacklist/clear (OTA)
            with DB_LOCK:
                cur = DB.execute("DELETE FROM recursos WHERE kind LIKE 'moderation_blacklist%'")
                DB.commit()
                n = cur.rowcount
            self._send_json(200, {"ok": True, "reconstruido": True, "cleared": n})
            return
        self._generico(_ROUTE_BY_ID[ep["id"]], params, query, path)

    def _sse(self, query: dict):
        ticket = query.get("ticket")
        if not ticket:
            # OBSERVADO (B91b): 400 VALIDATION_FAILED /ticket (234 B).
            self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                  "issues": [{
                                      "keyword": "invalid_type",
                                      "instancePath": "/ticket",
                                      "schemaPath": "#/ticket/invalid_type",
                                      "message": "Invalid input: expected string, "
                                                 "received undefined",
                                      "params": {"expected": "string"}}]},
                              ratelimit=False)
            return
        with DB_LOCK:
            row = DB.execute("SELECT ticket FROM tickets_sse WHERE ticket=?", (ticket,)).fetchone()
        if not row:
            # OBSERVADO (B91a, v37 captura Pro): 401, 37 B con cuerpo
            # real {"ok":false,"error":"INVALID_TICKET"}.
            self._send_json(401, {"ok": False, "error": "INVALID_TICKET"})
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Dexter-Clon", VERSION + " reconstruido")
        # v6: x-* por coherencia con el resto del backend (EXTRAPOLACION:
        # las cabeceras del stream 200 real son NO VERIFICADO — nunca se
        # abrió sin ticket válido; cabeceras-v6.md §1.3).
        self.send_header("x-api-version", "v1")
        self.send_header("x-request-id", str(uuid.uuid4()))
        # v8: EXTRAPOLACION RL (stream 200 real NO VERIFICADO, v6 §1.3).
        # Coherencia con el pipeline: el ticket es auth y los 401 de
        # auth llevan RL en 147/147. Omitible sin romper el parche.
        for k, v in _ratelimit_headers("GET /v1/events"):
            self.send_header(k, v)
        for k, v in CORS_HEADERS:
            self.send_header(k, v)
        self.end_headers()
        eventos = [
            ("connected", {"ticket": ticket, "origen": "RECONSTRUIDO"}),
            ("heartbeat", {"t": int(time.time())}),
            ("ejemplo", {"tipo": "demo", "nota": "Evento de ejemplo documentado; el stream real "
                         "del backend emite eventos de ejecucion/orquestador."}),
            ("fin", {"nota": "Stream finito de demostracion; el real se mantiene abierto."}),
        ]
        try:
            for name, data in eventos:
                line = f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode()
                self.wfile.write(line)
                self.wfile.flush()
                time.sleep(0.05)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _billing(self, eid: str, params: dict, query: dict):
        payload, _ = self._read_json()
        payload = payload if isinstance(payload, dict) else {}
        sub = suscripcion_dev()
        if eid == "B196":  # GET /v1/billing/me (v37: cuerpo trial Pro real, captura Pro)
            self._send_json(200, _cp_body("B196"))
            return
        if eid == "B199":  # change-preview
            plan = query.get("plan", payload.get("plan", "standard"))
            interval = query.get("interval", payload.get("interval", "month"))
            plist = {p["plan"]: p for p in planes()}
            if plan not in plist:
                self._send_json(400, {"ok": False, "error": "plan_desconocido",
                                      "planes": list(plist)})
                return
            p = plist[plan]
            precio = p["precio_anual_mensual_usd"] if interval == "year" else p["precio_mensual_usd"]
            self._send_json(200, {"ok": True, "reconstruido": True, "plan": plan,
                                  "interval": interval, "precio_mensual_usd": precio})
            return
        if eid == "B197":  # checkout (MOCK: sin Stripe real)
            plan = payload.get("plan", "standard")
            self._send_json(200, {"ok": True, "mock": True, "plan": plan,
                                  "checkout_url": None,
                                  "detalle": "MOCK: sin pasarela de pago real en v1. "
                                             "El checkout real (Stripe) no esta implementado."})
            return
        if eid == "B198":  # portal (OBSERVADO, mi-uso: 409, 41 B)
            # El trial sin suscripcion no tiene cuenta de facturacion;
            # el clon nunca la tiene (sin Stripe), asi que el 409 es
            # siempre. Un Pro de pago con portal Stripe devolveria una
            # URL (no implementado: sin Stripe).
            self._send_json(409, {"ok": False, "error": "NO_BILLING_ACCOUNT"})
            return
        if eid == "B200":  # change-plan
            plan = payload.get("plan")
            if plan not in {p["plan"] for p in planes()}:
                self._send_json(400, {"ok": False, "error": "plan_desconocido"})
                return
            with DB_LOCK:
                DB.execute("UPDATE suscripciones SET plan=?, estado='activa', "
                           "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE usuario_ref='dev'",
                           (plan,))
                DB.commit()
            self._send_json(200, {"ok": True, "plan": plan, "estado": "activa"})
            return
        if eid == "B201":  # start-now (trial 3 dias)
            ends = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 3 * 86400))
            with DB_LOCK:
                DB.execute("UPDATE suscripciones SET estado='trial', trial_ends_at=?, "
                           "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE usuario_ref='dev'",
                           (ends,))
                DB.commit()
            self._send_json(200, {"ok": True, "estado": "trial", "trial_ends_at": ends,
                                  "trial_dias": 3})
            return
        if eid == "B202":  # cancel
            with DB_LOCK:
                DB.execute("UPDATE suscripciones SET estado='cancelada', "
                           "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE usuario_ref='dev'")
                DB.commit()
            self._send_json(200, {"ok": True, "estado": "cancelada"})
            return
        if eid == "B204":  # resume
            with DB_LOCK:
                DB.execute("UPDATE suscripciones SET estado='activa', "
                           "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE usuario_ref='dev'")
                DB.commit()
            self._send_json(200, {"ok": True, "estado": "activa"})
            return
        if eid == "B203":  # credits
            self._send_json(200, {"ok": True, "reconstruido": True,
                                  "creditos": payload.get("credits", payload.get("amount", 0)),
                                  "detalle": "Sin sistema de creditos real en v1; se registra la peticion."})
            return
        if eid == "B205":  # billing/events (webhook-like intake)
            db_insert("evento_telemetria", {"fuente": "billing", "payload": payload})
            self._send_json(200, {"ok": True, "registrado": True})
            return
        if eid in ("B206", "B207", "B208"):  # offers seen/close/claim
            accion = {"B206": "seen", "B207": "close", "B208": "claim"}[eid]
            oid = params.get("p0", "")
            recurso_put("billing_offers", oid, {"id": oid, "accion": accion, "payload": payload})
            self._send_json(200, {"ok": True, "id": oid, "accion": accion})
            return
        self._send_json(501, {"ok": False, "error": "no_implementado"})

    def _updater(self, eid: str, params: dict):
        # Superficie del feed OTA (R2): sin x-* (v6, cabeceras-v6.md §1.4).
        if eid == "U03":
            self._send_bytes(200, OTA_MANIFEST_PATH.read_bytes(), "application/json; charset=utf-8",
                             api_headers=False)
            return
        if eid == "U01":
            # OBSERVADO (latest-yml-v8.md §2/§5 P1; feed 3.5.4
            # desde v18, sin-sondeo-v18.md §4): cuerpo REAL del feed
            # electron-updater (357 B, 3.5.4, sha256 dcee3111...). El
            # yml reconstruido de v2/v3 (version 3.3.7, del renderer)
            # era falso y se elimina con este cambio.
            self._send_bytes(200, LATEST_YML_BYTES, "application/yaml",
                             extra=[("Cache-Control", "no-cache"),
                                    ("ETag", LATEST_YML_ETAG),
                                    ("Last-Modified", LATEST_YML_LM)],
                             api_headers=False)
            return
        if eid == "U04":
            sha = params.get("p0", "")
            f = OTA_BY_SHA.get(sha)
            if f is None:
                self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
                                      "detalle": "sha256 no presente en el manifiesto OTA."})
                return
            self._serve_ota_file(f)
            return
        if eid == "U02":
            archivo = params.get("p0", "")
            # OBSERVADO (latest-yml-v8.md §5 P2; feed 3.5.4 desde
            # v18, sin-sondeo-v18.md §4): el alias local
            # /updater/latest-mac.yml cae en U02 (/updater/{archivo})
            # antes que en el bloque especial; se sirve aqui el cuerpo
            # real (864 B, 3.5.4). /updater/latest.yml es U01, no U02.
            if archivo == "latest-mac.yml":
                self._send_bytes(200, LATEST_MAC_YML_BYTES, "application/yaml",
                                 extra=[("Cache-Control", "no-cache"),
                                        ("ETag", LATEST_MAC_YML_ETAG),
                                        ("Last-Modified", LATEST_MAC_YML_LM)],
                                 api_headers=False)
                return
            f = OTA_BY_PATH.get(archivo) or OTA_BY_BASE.get(archivo)
            if f is None:
                # OBSERVADO (replay v11, U01b): R2 devuelve su pagina
                # 404 HTML generica (27.150 B), sin x-* ni RL.
                self._send_bytes(404, R2_404_HTML_BYTES, "text/html",
                                 api_headers=False)
                return
            self._serve_ota_file(f)
            return

    def _serve_ota_file(self, f: dict):
        # Superficie del feed OTA (R2): sin x-* (v6, cabeceras-v6.md §1.4).
        p = OTA_DIR / f["path"]
        if not p.exists():
            self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
                                  "detalle": "Archivo OTA no presente en disco (OTA_DIR)."},
                            api_headers=False)
            return
        data = p.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != f["sha256"] or len(data) != f["size"]:
            self._send_json(500, {"ok": False, "error": "ota_hash_mismatch",
                                  "detalle": "El archivo en disco no coincide con el manifiesto."},
                            api_headers=False)
            return
        ctype, _ = mimetypes.guess_type(f["path"])
        self._send_bytes(200, data, ctype or "application/octet-stream",
                         [("X-OTA-Sha256", digest)], api_headers=False)

    def _b109_xai(self):
        # xAI (v6): acuñar efímera real en api.x.ai — docs.x.ai
        # (ephemeral-tokens, 2026-11-23): POST /v1/realtime/client_secrets.
        # La XAI_API_KEY de cuenta NUNCA se devuelve al cliente: solo se
        # usa servidor-a-servidor para acuñar la efímera, que es lo que
        # el cliente recibe (y lee como client_secret o value).
        xai_key = os.environ.get("XAI_API_KEY")
        if not xai_key:
            self._send_json(501, {
                "ok": False, "error": "sin_clave_configurada",
                "detalle": "Falta XAI_API_KEY. La efimera xAI no se puede "
                           "acuñar sin ella.",
                "mock_ejemplo": {
                    "MOCK": True,
                    "client_secret": "[MOCK] clave efimera de ejemplo",
                    "value": "[MOCK] clave efimera de ejemplo",
                    "expires_at": int(time.time()) + 300,
                    "session": "[MOCK] sesion de ejemplo",
                    "provider": "xai",
                    "nota": "Ejemplo MOCK, nunca una clave real."}})
            return
        status, obj = _http_json(
            XAI_CLIENT_SECRETS_URL,
            {"expires_after": {"seconds": 300}},
            {"Authorization": "Bearer " + xai_key})
        if status == 0 or status >= 400:
            self._send_json(502, {"ok": False, "error": "upstream_error",
                                  "status_upstream": status,
                                  "detalle": str(obj)[:300]})
            return
        # xAI responde {value, expires_at}; VERIFICADO en vivo v37
        # (captura Pro): la respuesta real lleva ademas session y
        # provider ("xai"). El cliente Dexter lee client_secret o
        # value, asi que se devuelven ambos con el mismo valor.
        value = obj.get("value") if isinstance(obj, dict) else None
        if not value:
            self._send_json(502, {"ok": False, "error": "upstream_error",
                                  "status_upstream": status,
                                  "detalle": "xAI no devolvio 'value' en "
                                             "client_secrets"})
            return
        # v37 (captura Pro): la forma real incluye session + provider.
        out = {"ok": True, "client_secret": value, "value": value,
               "session": str(uuid.uuid4()), "provider": "xai"}
        if isinstance(obj, dict) and "expires_at" in obj:
            out["expires_at"] = obj["expires_at"]
        self._send_json(200, out)

    def _voz_con_clave(self, eid: str, query: dict):
        key_name, desc = REQUIERE_CLAVE[eid]
        mock = {
            "B108": {"MOCK": True, "text": "[MOCK] transcripcion de ejemplo",
                     "nota": "Ejemplo MOCK, nunca una transcripcion real."},
            "B109": {"MOCK": True, "client_secret": "[MOCK] clave efimera de ejemplo",
                     "nota": "Ejemplo MOCK, nunca una clave real."},
            "B111": {"MOCK": True, "descripcion": "[MOCK] descripcion de pantalla de ejemplo",
                     "nota": "Ejemplo MOCK, nunca un analisis real."},
        }[eid]
        if not _key_present(key_name):
            self._send_json(501, {
                "ok": False, "error": "sin_clave_configurada",
                "detalle": f"Falta {key_name}. {desc} no se puede llamar sin ella.",
                "mock_ejemplo": mock})
            return
        payload, _ = self._read_json()
        payload = payload if isinstance(payload, dict) else {}
        key = os.environ[key_name]
        if eid == "B108":
            b64 = payload.get("audio_wav_b64") or payload.get("audio_base64")
            if not b64:
                self._send_json(400, {"ok": False, "error": "bad_body",
                                      "detalle": "Se espera JSON {audio_wav_b64}."})
                return
            try:
                wav = base64.b64decode(b64, validate=True)
            except ValueError:
                self._send_json(400, {"ok": False, "error": "bad_audio"})
                return
            status, obj = _multipart_transcribe(key, wav)
            if status == 0 or status >= 400:
                self._send_json(502, {"ok": False, "error": "upstream_error",
                                      "status_upstream": status, "detalle": str(obj)[:300]})
                return
            self._send_json(200, obj)
            return
        if eid == "B109":
            purpose = query.get("purpose", payload.get("purpose", "realtime"))
            if "transcri" in purpose:
                url, body = ("https://api.openai.com/v1/realtime/transcription_sessions",
                             {"model": "gpt-4o-transcribe"})
            elif purpose in ("read_aloud", "xai", "grok"):
                # xAI (v6): acuñar efímera real (ver _b109_xai). El
                # proposito puede venir tambien en el body; el desvio
                # del dispatch cubre el query (?purpose=read_aloud),
                # que es lo que usa el cliente real.
                self._b109_xai()
                return
            else:
                url, body = ("https://api.openai.com/v1/realtime/sessions",
                             {"model": "gpt-4o-realtime-preview"})
            status, obj = _http_json(url, body, {"Authorization": "Bearer " + key})
            if status == 0 or status >= 400:
                self._send_json(502, {"ok": False, "error": "upstream_error",
                                      "status_upstream": status, "detalle": str(obj)[:300]})
                return
            self._send_json(200, obj)
            return
        if eid == "B111":
            img = payload.get("image_base64", "")
            mime = payload.get("mime_type", "image/png")
            question = payload.get("question", "Describe lo que se ve en la pantalla.")
            status, obj = _http_json(
                "https://api.openai.com/v1/chat/completions",
                {"model": "gpt-4o",
                 "messages": [{"role": "user", "content": [
                     {"type": "text", "text": question},
                     {"type": "image_url",
                      "image_url": {"url": f"data:{mime};base64,{img}"}}]}]},
                {"Authorization": "Bearer " + key})
            if status == 0 or status >= 400:
                self._send_json(502, {"ok": False, "error": "upstream_error",
                                      "status_upstream": status, "detalle": str(obj)[:300]})
                return
            self._send_json(200, obj)
            return

    # -- CRUD generico con persistencia SQLite ---------------------------
    def _captura_pro(self, eid: str, params: dict, query: dict):
        # v37: cuerpos reales de la captura Pro autenticada
        # (captura-pro-implementacion-v37.md). Los estaticos se sirven
        # tal cual (tokens dinamicos sustituidos); B47/B48/B162/B164/
        # B246 tienen logica propia. Las rutas con validacion Zod
        # (B74/B75/B174/B175/B164) ya pasaron VALIDACION antes de
        # llegar aqui.
        if eid == "B47":  # GET /v1/chat-assist (OBSERVADO)
            body = _cp_body("B47")
            for ft in body["features"]:
                ov = recurso_get("chat_assist_feature", ft["feature"])
                if ov:
                    ft["config"] = ov.get("config", ft["config"])
                    ft["revision"] = ov.get("revision", ft["revision"])
                    ft["generation"] = ov.get("generation", ft["generation"])
                    ft["effective"] = ov.get("config", ft["effective"])
                    ft["updated_at"] = ov.get("updated_at", ft["updated_at"])
                    ft["status"] = ov.get("status", ft["status"])
            self._send_json(200, body)
            return
        if eid == "B48":  # PATCH /v1/chat-assist/{id} (OBSERVADO)
            rid = params.get("p0", "")
            payload, _ = self._read_json()
            body = _cp_body("B47")
            feat = next((f for f in body["features"]
                         if f["feature"] == rid), None)
            if feat is None:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "chat_assist_feature",
                                      "id": rid})
                return
            ov = recurso_get("chat_assist_feature", rid) or {}
            if ov:
                feat["config"] = ov.get("config", feat["config"])
                feat["revision"] = ov.get("revision", feat["revision"])
                feat["generation"] = ov.get("generation", feat["generation"])
                feat["effective"] = ov.get("config", feat["effective"])
                feat["updated_at"] = ov.get("updated_at",
                                            feat["updated_at"])
                feat["status"] = ov.get("status", feat["status"])
            if isinstance(payload, dict):
                patch = payload.get("patch")
                if isinstance(patch, dict) and patch:
                    cfg = dict(feat["config"])
                    cfg.update(patch)
                    feat["config"] = cfg
                    # v38 (mi-uso): revision Y generation suben juntas.
                    feat["revision"] = feat["revision"] + 1
                    feat["generation"] = feat["generation"] + 1
                    feat["effective"] = cfg
                    feat["updated_at"] = _cp_ahora_iso_off()
                    # Twitch siempre desconectado en lo observado
                    # (B07): enabled=true -> "unavailable", no "on".
                    feat["status"] = ("unavailable" if cfg.get("enabled")
                                      else "off")
                    recurso_put("chat_assist_feature", rid, {
                        "feature": rid, "config": cfg,
                        "revision": feat["revision"],
                        "generation": feat["generation"],
                        "updated_at": feat["updated_at"],
                        "status": feat["status"]})
            # v38 (mi-uso): el real devuelve el objeto COMPLETO de B47,
            # no solo la feature parcheada.
            self._send_json(200, body)
            return
        if eid == "B162":  # GET /v1/workflows (OBSERVADO)
            body = _cp_body("B162")
            ov = recurso_get("workflows", CP_UUID_WORKFLOW)
            if ov:
                body["workflows"] = [ov]
            self._send_json(200, body)
            return
        if eid == "B164":  # GET /v1/workflows/{id} (OBSERVADO)
            rid = params.get("p0", "")
            if rid == CP_UUID_WORKFLOW:
                ov = recurso_get("workflows", CP_UUID_WORKFLOW)
                self._send_json(200, ov if ov else _cp_body("B164"))
            else:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "workflows",
                                      "id": rid})
            return
        if eid == "B165":  # PUT /v1/workflows/{id} (OBSERVADO, mi-uso)
            rid = params.get("p0", "")
            payload, _ = self._read_json()
            if rid != CP_UUID_WORKFLOW:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "workflows",
                                      "id": rid})
                return
            ov = recurso_get("workflows", CP_UUID_WORKFLOW)
            current = ov if ov else _cp_body("B164")
            if isinstance(payload, dict) and "expected_revision" in payload:
                exp = payload.get("expected_revision")
                if isinstance(exp, int) and exp != current.get("revision"):
                    # OBSERVADO (mi-uso): revision optimista, 409 40 B.
                    self._send_json(409, {"ok": False,
                                          "error": "REVISION_CONFLICT"})
                    return
            wf = dict(current)
            if isinstance(payload, dict):
                for campo in ("name", "description", "enabled", "steps",
                              "cooldown_seconds",
                              "privileged_actions_acknowledged",
                              "trigger_type", "trigger_phrase"):
                    if campo in payload:
                        wf[campo] = payload[campo]
                trig = wf.get("trigger_phrase")
                if isinstance(trig, str):
                    wf["trigger_phrase_normalized"] = trig.lower()
            wf["revision"] = current.get("revision", 1) + 1
            wf["updated_at"] = _cp_ahora_iso_off()
            recurso_put("workflows", CP_UUID_WORKFLOW, wf)
            self._send_json(200, {"ok": True, "workflow": wf})
            return
        if eid == "B246":  # GET /v1/designer/templates/{id}/preview
            # OBSERVADO: el fichero ES el cuerpo real (JSON compacto
            # con srcdoc + width/height), byte-identico al .mitm.
            rid = params.get("p0", "")
            ruta = PREVIEWS_DIR / (rid + ".html")
            if ruta.is_file():
                self._send_bytes(200, ruta.read_bytes(),
                                 "application/json; charset=utf-8")
            else:
                self._send_json(404, {"ok": False,
                                      "error": "recurso_no_encontrado",
                                      "kind": "designer_preview",
                                      "id": rid})
            return
        self._send_json(200, _cp_body(eid))

    def _captura_directo(self, eid: str, params: dict, query: dict):
        # v38: cuerpos reales de la captura del directo con OBS
        # (directo-implementacion-v38.md). Los estaticos se sirven
        # tal cual (tokens dinamicos sustituidos); B57/B113/B114/
        # B116/B132/B133 tienen logica propia. Sin contenido personal
        # de javier: respuestas neutralizadas (ver el doc).
        if eid == "B04":  # GET /v1/user/onboarding-progress (OBSERVADO)
            self._send_json(200, _directo_body("B04"))
            return
        if eid == "B112":  # GET /v1/stream-manager/prep (OBSERVADO)
            self._send_json(200, _directo_body("B112"))
            return
        if eid == "B113":  # POST /v1/stream-manager/scan (OBSERVADO)
            body = {"ok": True,
                    "view": _directo_view(_cp_ahora_iso()),
                    "missing": []}
            self._send_json(200, body)
            return
        if eid == "B114":  # GET /v1/stream-manager/state (OBSERVADO)
            # scanned_at en +00:00 sin fraccion (como en la muestra).
            scanned = time.strftime("%Y-%m-%dT%H:%M:%S+00:00",
                                    time.gmtime())
            body = {"ok": True, "view": _directo_view(scanned)}
            self._send_json(200, body)
            return
        if eid == "B116":  # POST /v1/stream-manager/moment (OBSERVADO)
            payload, _ = self._read_json()
            kind = payload.get("kind") if isinstance(payload, dict) else None
            if not isinstance(kind, str) or not kind:
                kind = "go_live"
            key = f"{kind}:{secrets.randbelow(90000000) + 10000000}"
            self._send_json(200, {"ok": True, "speak": True,
                                  "reason": None, "key": key})
            return
        if eid in ("B117", "B118"):  # moment/heard, went-live (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        if eid == "B119":  # POST /v1/stream-manager/setup-snapshot (OBSERVADO)
            self._send_json(200, {"ok": True, "stored": True,
                                  "reason": None})
            return
        if eid == "B132":  # GET /v1/stream-panel/chat-stats (OBSERVADO)
            self._send_json(200, {"ok": True, "live": False,
                                  "platform": None, "total_messages": None,
                                  "unique_chatters": None, "msgs_per_min": None,
                                  "updated_at": _cp_ahora_iso()})
            return
        if eid == "B133":  # GET /v1/stream-panel/stream-stats (OBSERVADO)
            self._send_json(200, {"ok": True, "live": False,
                                  "started_at": None, "followers_gained": None,
                                  "subs_gained": None, "gifted_subs": None,
                                  "bits": None, "kicks": None,
                                  "updated_at": _cp_ahora_iso()})
            return
        if eid == "B193":  # POST /v1/rewards/chat (OBSERVADO)
            payload, _ = self._read_json()
            cmd_on = payload.get("command_on") if isinstance(payload, dict) else None
            if not isinstance(cmd_on, bool):
                cmd_on = True
            self._send_json(200, {"ok": True, "chat": {
                "command_on": cmd_on, "command": "!dexter",
                "command_conflict": False, "timer_on": False,
                "timer_minutes": 30, "timer_text": None}})
            return
        if eid == "B57":  # POST /v1/stream-health/snapshot (OBSERVADO)
            payload, _ = self._read_json()
            snap = payload.get("snapshot") if isinstance(payload, dict) else None
            if not isinstance(snap, dict):
                snap = {}
            target = snap.get("target_fps")
            actual = snap.get("actual_fps")
            ratio = (actual / target) if isinstance(target, (int, float)) and isinstance(actual, (int, float)) and target else None
            dropped = snap.get("dropped_frames_percent")
            congestion = snap.get("output_congestion")
            captured = snap.get("captured_at")
            if isinstance(captured, str) and captured.endswith("Z"):
                captured_off = captured[:-1] + "+00:00"
            elif isinstance(captured, str):
                captured_off = captured
            else:
                captured_off = _cp_ahora_iso_off()
            out = dict(snap)
            out.pop("output_bytes", None)
            out.pop("issue_flags", None)
            out["id"] = str(uuid.uuid4())
            out["user_id"] = CP_UUID_CHAT_USER
            out["stream_id"] = None
            out["captured_at"] = captured_off
            # Umbrales NO VERIFICADOS (una sola muestra con valores
            # sanos): se replica la forma y los derivados observables.
            out["fps_health"] = "good" if (ratio is not None and ratio >= 0.9) else "poor"
            out["bitrate_health"] = "unknown"
            out["dropped_frames_health"] = "good" if dropped == 0 else "poor"
            out["overall_status"] = "unknown"
            out["likely_issue"] = "insufficient_data"
            out["recommendation_summary"] = "I need a few more seconds of live stream data before judging health."
            out["created_at"] = _cp_ahora_iso_off()
            out["congestion_health"] = "good" if (isinstance(congestion, (int, float)) and congestion < 1) else "unknown"
            out["recent_dropped_frames_percent"] = None
            out["lifetime_dropped_frames_percent"] = dropped if isinstance(dropped, (int, float)) else None
            out["avg_bitrate_60s"] = None
            out["min_bitrate_60s"] = None
            out["max_bitrate_60s"] = None
            out["bitrate_jitter_ratio"] = None
            out["diagnosis_score"] = 0
            out["diagnosis_confidence"] = "low"
            out["diagnosis_evidence"] = {
                "encoder": snap.get("encoder"),
                "fps_ratio": ratio,
                "actual_fps": actual,
                "target_fps": target,
                "bitrate_ratio": None,
                "avg_bitrate_60s": None,
                "max_bitrate_60s": None,
                "min_bitrate_60s": None,
                "output_congestion": congestion,
                "current_resolution": snap.get("current_resolution"),
                "actual_bitrate_kbps": snap.get("actual_bitrate_kbps"),
                "target_bitrate_kbps": snap.get("target_bitrate_kbps"),
                "bitrate_jitter_ratio": None,
                "target_bitrate_trusted": False,
                "recent_dropped_frames_percent": None,
                "lifetime_dropped_frames_percent": out["lifetime_dropped_frames_percent"],
            }
            out["recommendation"] = {
                "action": "wait_for_more_data",
                "summary": "I need a few more seconds of live stream data before judging health.",
            }
            out["raw_snapshot"] = snap
            self._send_json(200, {"ok": True, "stored": True, "snapshot": out})
            return
        if eid == "B70":  # GET /v1/orchestrator/realtime-context/dexter-context (OBSERVADO)
            self._send_json(200, {"ok": True,
                                  "dexter_context": DIRECTO_BODIES["B70"]})
            return
        if eid == "B73":  # GET /v1/orchestrator/realtime-context/stream-manager (OBSERVADO)
            # El contenido real es un contexto generado por el backend
            # a partir de los datos del usuario (no reproducible); el
            # clon sirve la forma con el contenido vacio.
            self._send_json(200, {"ok": True, "stream_manager": ""})
            return
        if eid == "B59":  # POST /v1/orchestrator/transcript-turn (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        if eid == "N05":  # GET /v1/dexter-chat/thread (OBSERVADO)
            # El real acumula los mensajes del usuario; el clon sirve
            # el hilo vacio de un estado fresco.
            self._send_json(200, {"ok": True, "thread": {
                "id": "77777777-7777-4777-8777-777777777777",
                "status": "idle", "last_seq": 0},
                "items": [], "run": None})
            return
        if eid == "B104":  # POST /v1/dexter-chat/lines (OBSERVADO)
            self._send_json(200, {"ok": True, "written": True})
            return
        if eid == "B110":  # POST /v1/realtime/usage (OBSERVADO)
            payload, _ = self._read_json()
            db_insert("evento_telemetria",
                      {"fuente": "B110", "payload": payload or {}})
            self._send_json(200, {"ok": True})
            return
        if eid == "B270":  # POST /public/invite/{slug}/click (OBSERVADO)
            self._send_json(200, {"ok": True})
            return
        self._send_json(200, _directo_body(eid))

    def _generico(self, route, params: dict, query: dict, path: str):
        ep = route.ep
        method = self.command
        # kind desde la PLANTILLA de la ruta (sin valores de {id}).
        segs = [s for s in (route.local_path or "").split("/")[2:] if s and not s.startswith("{")]
        kind = re.sub(r"[^a-z0-9_]+", "_", "_".join(segs).lower()).strip("_") or "generico"
        ids = [v for _k, v in sorted(params.items(), key=lambda kv: int(kv[0][1:]))]
        rid = ids[-1] if ids else None
        payload, raw = self._read_json()
        if method in ("POST", "PATCH", "PUT") and raw and payload is None:
            self._send_json(400, {"ok": False, "error": "bad_body",
                                  "detalle": "Cuerpo no-JSON."})
            return
        payload = payload if isinstance(payload, dict) else {}
        if method == "GET" and rid is None:
            try:
                limit = max(1, min(200, int(query.get("limit", "50"))))
            except ValueError:
                limit = 50
            items = recurso_list(kind, limit)
            self._send_json(200, {"ok": True, "reconstruido": True,
                                  "kind": kind, "items": items, "total": len(items)})
            return
        if method == "GET":
            item = recurso_get(kind, rid)
            if item is None:
                self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
                                      "kind": kind, "id": rid})
                return
            self._send_json(200, {**item, "ok": True, "reconstruido": True})
            return
        if method == "POST" and rid is None:
            new_id = payload.get("id") or str(uuid.uuid4())
            data = {"id": new_id, **payload}
            recurso_put(kind, new_id, data)
            self._send_json(201, {"ok": True, "reconstruido": True, **data})
            return
        if method == "POST":
            # Accion sobre un recurso (…/send, /claim, /start, …): se registra
            # y se responde ok con eco; la semantica real es NO VERIFICADA.
            data = {"id": rid, "accion": path.rsplit("/", 1)[-1], **payload}
            recurso_put(kind + "__acciones", str(uuid.uuid4()), data)
            self._send_json(200, {"ok": True, "reconstruido": True, **data})
            return
        if method in ("PATCH", "PUT"):
            if rid is None:
                self._send_json(400, {"ok": False, "error": "bad_body",
                                      "detalle": "Falta {id} en la ruta."})
                return
            prev = recurso_get(kind, rid) or {"id": rid}
            data = {**prev, **payload, "id": rid}
            recurso_put(kind, rid, data)
            self._send_json(200, {"ok": True, "reconstruido": True, **data})
            return
        if method == "DELETE":
            if rid is None:
                self._send_json(400, {"ok": False, "error": "bad_body",
                                      "detalle": "Falta {id} en la ruta."})
                return
            ok = recurso_delete(kind, rid)
            if not ok:
                self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
                                      "kind": kind, "id": rid})
                return
            self._send_json(200, {"ok": True, "deleted": True, "id": rid})
            return
        self._method_not_allowed(ep["metodo"])


def main():
    global DB_PATH, OTA_DIR, DB
    ap = argparse.ArgumentParser(description="Clon del backend Dexter v3 (reconstruido, stdlib, localhost)")
    ap.add_argument("--host", default=HOST)
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--db", default=None)
    ap.add_argument("--ota-dir", default=None)
    ap.add_argument("--realtime-mock", action="store_true",
                    help="Arranca los mocks realtime locales (STT/xAI/TTS, "
                         "realtime/realtime.py) en hilos daemon. Solo desarrollo.")
    args = ap.parse_args()
    if args.db:
        DB_PATH = Path(args.db)
    if args.ota_dir:
        OTA_DIR = Path(args.ota_dir)
    DB = db_connect()
    with DB_LOCK:
        DB.executescript(SCHEMA_SQL)
        DB.commit()
    assert len(health_body()) == 72, "la forma /health debe medir 72 B"
    if os.environ.get("STRICT_AUTH") == "1":
        # Falla en voz alta al arrancar si faltan JWKS/tabla 401.
        _strict_auth()
    mocks = []
    if args.realtime_mock:
        if _realtime_mod is None:
            raise RuntimeError("--realtime-mock exige realtime/realtime.py (no se pudo importar)")
        for canal in ("stt", "xai", "tts"):
            srv_mock, url = _realtime_mod.start_mock_server(canal)
            mocks.append(srv_mock)
            print(f"[clon] mock realtime {canal}: {url}", flush=True)
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"[clon] {VERSION} en http://{args.host}:{args.port} "
          f"(router {len(ENDPOINTS)}/{len(ENDPOINTS)}, DB {DB_PATH}, OTA {OTA_DIR})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("[clon] parado", flush=True)


if __name__ == "__main__":
    main()
