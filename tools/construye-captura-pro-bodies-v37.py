#!/usr/bin/env python3
"""Construye datos/captura-pro-bodies.json (clon Dexter v37) desde las
muestras redactadas de la captura Pro autenticada.

Fuentes (ya redactadas por la otra via):
- captura-pro/flows-fase2.json (top 40 con muestras)
- captura-pro/muestras-cola.json (11 endpoints de 1 llamada)
- captura-pro/flows-inventario.json (prioritarios B01/B196/B244)

Correcciones aplicadas (ver captura-pro-implementacion-v37.md):
- Claves mangled por el redactor: `client_<redacted>` -> `client_secret`
  (B109, verificado en el .mitm), `user_<redacted>` -> `user_id` (B47,
  verificado en el .mitm), `moderai_user_<redacted>` ->
  `moderai_user_id`, `twitch_user_<redacted>` -> `twitch_user_id`,
  `kick_user_<redacted>` -> `kick_user_id` (B01, segun INFORME §6.1).
- UUID reales -> placeholders fijos (documentados, deterministas):
  moderai_user_id, session_id/user_id de chat-assist, id del workflow.
- B169: valores de opciones de enum restaurados desde el .mitm
  (left/right/primary/next, top_left, on/off, extend_by...): el
  redactor los habia sobre-redactado; son slugs de UI, no personales.
- B172 `notes: "Call me Media."` -> "" (nota personal de javier).
- B174 `summary` (texto de su sesion) -> "" (solo la forma).
- B190 `earning.email` -> null (sin email en el clon).
- B196: ventana trial parametrizada (tokens {{TRIAL_START}} /
  {{TRIAL_END}} = ahora / ahora+3d; {{NEXT_MONDAY}} = proximo lunes
  00:00 UTC; usage/chat.used a 0 = estado fresco).
- B214/B125/B74: timestamps -> {{NOW_ISO}} (ahora).
- B33: chart from/to -> {{TODAY_MINUS_6}} / {{TODAY}}.
- B162: nombre del workflow -> "prep my stream" (== trigger_phrase,
  workflow de onboarding documentado en ENTRADA-v26 §1.25).
- B246 previews NO van en este JSON: se sirven desde
  datos/captura-pro/previews/<id>.html (cuerpo real extraido del .mitm).

Tokens dinamicos (sustituidos por server.py al servir):
{{UUID_USER}}, {{UUID_SESSION}}, {{UUID_CHAT_USER}}, {{UUID_WORKFLOW}},
{{NOW_ISO}}, {{TRIAL_START_Z}} / {{TRIAL_START_TZ}}, {{TRIAL_END_Z}} /
{{TRIAL_END_TZ}} (period usa Z, trial usa +00:00, como el real),
{{NEXT_MONDAY}}, {{TODAY}}, {{TODAY_MINUS_6}}.

NUNCA se copian valores de sesion reales (tokens, JWT, tickets, IDs
de cuenta). Verificacion al final: 0 emails, 0 eyJ, 0 '<redacted>'.
"""
import copy
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = json.load(open(os.path.join(BASE, "muestras-todas-v37.json")))

UUID_USER = "2b26c000-8efc-4601-859e-430a8e582649"
UUID_SESSION = "284269f0-2caa-4556-b551-39b730675601"
UUID_CHAT_USER = "10f06da1-79c1-42dc-a0e9-fd1406d99cbe"
UUID_WORKFLOW = "51054761-dab2-4a94-86f9-147224730a60"

B = {}


def fix_keys_b01(d):
    """moderai_user_<redacted> -> moderai_user_id, etc."""
    out = {}
    for k, v in d.items():
        nk = k.replace("_<redacted>", "_id")
        out[nk] = fix_keys_b01(v) if isinstance(v, dict) else v
    return out


# --- B01: /v1/me (40x) ---------------------------------------------------
b01 = fix_keys_b01(copy.deepcopy(M["B01 GET /v1/me"]))
b01["user"]["moderai_user_id"] = "{{UUID_USER}}"
B["B01"] = b01

# --- Triviales ------------------------------------------------------------
B["B135"] = {"ok": True, "active": None, "last_ended": None}
B["B139"] = {"ok": True, "active": None, "last_ended": None}
B["B152"] = {"ok": True, "timers": []}
B["B76"] = {"ok": True, "scene_changed": False}
B["B75"] = {"ok": True, "changed": False}
B["B37"] = {"ok": True, "config": None}
B["B175"] = {"ok": True}
B["B49"] = {"ok": True, "rules": []}
B["B226"] = {"ok": True, "notes": []}
B["B126"] = {"ok": True, "entries": []}
B["B253"] = {"ok": True, "designs": []}
B["B254"] = {"ok": True, "overlays": []}
B["B231"] = {"ok": True, "tasks": []}
B["B142"] = {"ok": True, "reminders": []}
B["B20"] = {"ok": True, "playlists": []}
B["B217"] = {"ok": True, "commands": []}
B["B122"] = {"ok": False, "code": "not_connected",
             "error": "Neither Twitch nor Kick is connected."}

# --- B07 / B08 / B85 / B82 (verbatim de la muestra) -----------------------
B["B07"] = copy.deepcopy(M["B07 GET /v1/integrations"])
B["B08"] = copy.deepcopy(M["B08 GET /v1/integrations/settings"])
B["B85"] = copy.deepcopy(M["B85 GET /v1/discord/status"])
B["B82"] = copy.deepcopy(M["B82 GET /v1/telegram/status"])

# --- B214: timestamps dinamicos -------------------------------------------
b214 = copy.deepcopy(M["B214 GET /v1/streams/active"])
b214["server_now"] = "{{NOW_ISO}}"
b214["state_at"] = "{{NOW_ISO}}"
B["B214"] = b214

# --- B47: chat-assist (placeholders fijos) --------------------------------
b47 = copy.deepcopy(M["B47 GET /v1/chat-assist"])
b47["session_id"] = "{{UUID_SESSION}}"
for ft in b47["features"]:
    # Reconstruir con user_id primero (orden del cuerpo real).
    fixed = {"user_id": "{{UUID_CHAT_USER}}"}
    for k, v in ft.items():
        if k != "user_<redacted>":
            fixed[k] = v
    ft.clear()
    ft.update(fixed)
B["B47"] = b47

# --- B125: generated_at dinamico ------------------------------------------
b125 = copy.deepcopy(M["B125 GET /v1/stream-panel/automations"])
b125["generated_at"] = "{{NOW_ISO}}"
B["B125"] = b125

# --- B74: captured_at dinamico; app_count 262 = snapshot observado -------
b74 = copy.deepcopy(M["B74 POST /v1/desktop/apps-snapshot"])
b74["captured_at"] = "{{NOW_ISO}}"
B["B74"] = b74

# --- B174: solo la forma (el resumen es contenido de su sesion) ----------
B["B174"] = {"ok": True, "summary": ""}

# --- B190: rewards (codigo DEXMEDIA publico por diseno; email -> null) ---
b190 = copy.deepcopy(M["B190 GET /v1/rewards"])
b190["earning"]["email"] = None
B["B190"] = b190

# --- B172: notes personal -> ""; updated_at dinamico ----------------------
b172 = copy.deepcopy(M["COLA /v1/assistant-settings"])
b172["settings"]["updated_at"] = "{{NOW_ISO}}"
b172["settings"]["notes"] = ""
B["B172"] = b172

# --- B33: chart from/to dinamicos -----------------------------------------
b33 = copy.deepcopy(M["COLA /v1/analytics/channel"])
b33["chart"]["from"] = "{{TODAY_MINUS_6}}"
b33["chart"]["to"] = "{{TODAY}}"
B["B33"] = b33
B["B34"] = copy.deepcopy(M["COLA /v1/analytics/recent-streams"])

# --- B221: catalogo de placeholders (verbatim, limpio) --------------------
B["B221"] = copy.deepcopy(M["COLA /v1/commands/placeholders"])

# --- B162: workflow de onboarding (id/nombre placeholder) -----------------
b162 = copy.deepcopy(M["COLA /v1/workflows"])
w = b162["workflows"][0]
w["id"] = "{{UUID_WORKFLOW}}"
w["user_id"] = "{{UUID_CHAT_USER}}"
w["name"] = "prep my stream"
B["B162"] = b162

# --- B169: catalogo de capacidades; opciones restauradas del .mitm -------
b169 = copy.deepcopy(M["COLA /v1/workflows/capabilities"])
RESTORED = {
    ("desktop.move_app", "target"): ["left", "right", "primary", "next"],
    ("desktop.snap_app", "position"): ["left", "right", "top", "bottom",
                                       "top_left", "top_right",
                                       "bottom_left", "bottom_right"],
    ("desktop.snap_app", "monitor"): ["primary", "left", "right", "next"],
    ("desktop.resize_app", "direction"): ["larger", "smaller"],
    ("desktop.set_dnd", "mode"): ["on", "off"],
    ("giveaways.adjust_time", "mode"): ["extend_by", "set_total",
                                        "set_remaining"],
    ("polls.adjust_time", "mode"): ["extend_by", "set_total",
                                    "set_remaining"],
}
for cap in b169["capabilities"]:
    for fld in cap.get("fields", []):
        opts = fld.get("options")
        if not opts:
            continue
        key = (cap["id"], fld["key"])
        if key in RESTORED:
            vals = RESTORED[key]
            assert len(vals) == len(opts), (key, len(vals), len(opts))
            for o, v in zip(opts, vals):
                o["value"] = v
B["B169"] = b169
B["B164"] = b162["workflows"][0]  # GET /workflows/{id}: mismo objeto

# --- B196: billing/me trial Pro (ventana dinamica) ------------------------
b196 = copy.deepcopy(M["PRIO B196 billing/me #0"])
ent = b196["entitlements"]
ent["usage"] = {"interactions": 0, "ai_analytics": 0}
# Formatos observados: period usa Z, trial usa +00:00 (tokens distintos).
ent["period"] = {"start": "{{TRIAL_START_Z}}", "end": "{{TRIAL_END_Z}}"}
ent["trial"] = {"plan": "pro", "started_at": "{{TRIAL_START_TZ}}",
                "ends_at": "{{TRIAL_END_TZ}}", "ended_early": False,
                "kind": "free"}
ent["chat"] = {"per_week": 1000, "used": 0,
               "resets_at": "{{NEXT_MONDAY}}", "week_used": 0,
               "day": None, "blocked": None}
B["B196"] = b196

# --- N06: feedback/checkin ------------------------------------------------
B["N06"] = {"ok": False, "reason": "too_new"}

OUT = os.path.join(BASE, "datos", "captura-pro-bodies.json")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(B, f, ensure_ascii=False, indent=1)
    f.write("\n")

# --- verificaciones ---------------------------------------------------------
raw = open(OUT, encoding="utf-8").read()
import re
assert "<redacted>" not in raw, "quedan <redacted> en el JSON"
assert "Call me Media" not in raw
assert "f9e69e59-263c-4ce1-9594-3e2c5e2bb62e" not in raw, "UUID real del workflow"
assert not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw), "email en el JSON"
assert "eyJ" not in raw
assert "xai-realtime-client-secret-max-" not in raw
print("OK", OUT, len(raw), "B;", "endpoints:", len(B))
print("claves:", sorted(B.keys()))
