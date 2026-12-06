#!/usr/bin/env python3
"""Extrae cuerpos reales redactados de dexter-directo.mitm para v38.

Objetivos: B04 onboarding-progress, B112 prep, B114 state, B132
chat-stats, B133 stream-stats, B70/B73 realtime-context, N05 thread,
B91 200 SSE (eventos), B196 (voice/chat), B59, B146, B90.
Nunca imprime ni guarda tokens, JWT, emails, UUID reales, nombres,
textos de chat/voz ni datos de pago. Solo formas, campos, status,
tamanos y shas.
"""
import json
import re

from mitmproxy.io import FlowReader

MITM = "/home/hatch/workspace/dexter-clon/captura-pro/dexter-directo.mitm"
OUT = "/home/hatch/workspace/dexter-clon/captura-pro/muestras-directo-v38.json"

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")
UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
HEX32_RE = re.compile(r"\b[0-9a-f]{32}\b")

SENSITIVE_KEYS = {
    "email", "mail", "name", "first_name", "last_name", "full_name",
    "username", "user_name", "display_name", "token", "access_token",
    "id_token", "refresh_token", "session_token", "session", "session_id",
    "device_id", "install_id", "user_id", "account_id", "customer_id",
    "clerk_id", "sub", "stripe_id", "stripe_customer_id", "card",
    "payment", "password", "secret", "api_key", "authorization", "cookie",
    "phone", "address", "avatar", "avatar_url", "image_url", "picture",
    "external_id", "fingerprint", "client_secret", "private_key",
    "public_key", "webhook_secret", "primary_email_address",
    "email_addresses", "phone_numbers", "external_accounts", "id",
    "text", "message", "content", "title", "category", "key",
}


def redact(obj):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            lk = str(k).lower()
            if lk in SENSITIVE_KEYS:
                out[k] = "<redacted>"
            else:
                out[k] = redact(v)
        return out
    if isinstance(obj, list):
        return [redact(v) for v in obj]
    if isinstance(obj, str):
        s = obj
        if EMAIL_RE.search(s):
            return "<redacted>"
        if JWT_RE.search(s):
            return "<redacted-jwt>"
        s = UUID_RE.sub("<uuid>", s)
        s = HEX32_RE.sub("<hex32>", s)
        return s
    return obj


def struct(obj):
    """Estructura de tipos (sin valores) para cuerpos grandes."""
    if isinstance(obj, dict):
        return {k: struct(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return ["<lista len=%d>" % len(obj)] + ([struct(obj[0])] if obj else [])
    return type(obj).__name__


TARGETS = {
    ("GET", "/v1/user/onboarding-progress"): "B04_onboarding_progress",
    ("GET", "/v1/stream-manager/prep"): "B112_prep",
    ("GET", "/v1/stream-manager/state"): "B114_state",
    ("GET", "/v1/stream-panel/chat-stats"): "B132_chat_stats",
    ("GET", "/v1/stream-panel/stream-stats"): "B133_stream_stats",
    ("GET", "/v1/orchestrator/realtime-context/dexter-context"): "B70_rtctx_dexter",
    ("GET", "/v1/orchestrator/realtime-context/stream-manager"): "B73_rtctx_sm",
    ("GET", "/v1/dexter-chat/thread"): "N05_thread",
    ("GET", "/v1/events"): "B91_sse_200",
    ("GET", "/v1/billing/me"): "B196_billing_me",
    ("POST", "/v1/orchestrator/transcript-turn"): "B59_transcript_turn",
    ("POST", "/v1/notifications/"): "B146_notif_read",
    ("POST", "/v1/events/ticket"): "B90_ticket",
}

found = {}
counts = {}

with open(MITM, "rb") as f:
    reader = FlowReader(f)
    for flow in reader.stream():
        try:
            req = flow.request
        except Exception:
            continue
        if req is None or flow.response is None:
            continue
        if req.host != "dexter-backend-prod.up.railway.app":
            continue
        method = req.method
        path = req.path.split("?", 1)[0]
        status = flow.response.status_code
        key = None
        for (m, p), name in TARGETS.items():
            if m != method:
                continue
            if p.endswith("/") and path.startswith(p):
                key = name
                break
            if p == path:
                key = name
                break
        if key is None:
            continue
        if key == "B91_sse_200" and status != 200:
            continue
        counts[key] = counts.get(key, 0) + 1
        # keep first 2 samples per key (B91: keep the 200 one only)
        if len(found.get(key, [])) >= 2:
            continue
        rec = {"method": method, "path": path, "status": status,
               "resp_bytes": len(flow.response.content or b""),
               "req_bytes": len(req.content or b"")}
        sb = flow.response.content or b""
        ctype = flow.response.headers.get("content-type", "")
        rec["content_type"] = ctype
        if "text/event-stream" in ctype or (key == "B91_sse_200"):
            txt = sb.decode("utf-8", "replace")
            events = []
            for chunk in txt.split("\n\n"):
                chunk = chunk.strip()
                if not chunk:
                    continue
                ev = {}
                for line in chunk.splitlines():
                    if line.startswith("event:"):
                        ev["event"] = line[6:].strip()
                    elif line.startswith("data:"):
                        d = line[5:].strip()
                        try:
                            ev["data"] = redact(json.loads(d))
                        except Exception:
                            ev["data_raw_len"] = len(d)
                            ev["data_head"] = d[:60]
                    elif line.startswith("id:"):
                        ev["id"] = "<redacted>"
                    elif line.startswith(":"):
                        ev["comment"] = True
                events.append(ev)
            rec["events"] = events
            rec["raw_len"] = len(sb)
        elif sb:
            try:
                body = json.loads(sb.decode("utf-8"))
                rec["response_struct"] = struct(body)
                rec["response_json"] = redact(body)
            except Exception:
                rec["response_raw_len"] = len(sb)
                rec["response_raw_head"] = sb[:120].decode("utf-8", "replace")
        rb = req.content or b""
        if rb:
            try:
                rec["request_json"] = redact(json.loads(rb.decode("utf-8")))
            except Exception:
                rec["request_raw_len"] = len(rb)
        found.setdefault(key, []).append(rec)

print(json.dumps(counts, indent=1))
for k, v in found.items():
    print("=== %s: %d muestras ===" % (k, len(v)))
    for r in v:
        print(json.dumps(r, ensure_ascii=False)[:4000])

with open(OUT, "w") as f:
    json.dump(found, f, indent=1, ensure_ascii=False)
print("guardado:", OUT)
