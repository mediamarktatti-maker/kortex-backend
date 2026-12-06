#!/usr/bin/env python3
"""Extrae cuerpos reales redactados de mi-uso-trafico.mitm para v38.

Objetivos: POST /v1/billing/portal (409 x5), PUT /v1/workflows/{id}
(200 x1 + 409 x1), PATCH /v1/chat-assist/reading (200 x2, req+resp).
Nunca imprime ni guarda tokens, JWT, emails, UUID reales, nombres ni
datos de pago. Solo formas, campos, status y tamanos.
"""
import json
import re
import sys

from mitmproxy.io import FlowReader

MITM = "/home/hatch/workspace/dexter-clon/captura-pro/mi-uso-trafico.mitm"
OUT = "/home/hatch/workspace/dexter-clon/captura-pro/muestras-mi-uso-v38.json"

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


def body_bytes(flow, req=True):
    msg = flow.request if req else flow.response
    if msg is None:
        return None
    c = msg.content
    if not c:
        return None
    return c


TARGETS = [
    ("POST", "/v1/billing/portal"),
    ("PUT", "/v1/workflows/"),
    ("PATCH", "/v1/chat-assist/reading"),
]

found = {"billing_portal_409": [], "workflows_put": [], "reading_patch": []}
counts = {"billing_portal_409": 0, "workflows_put": 0, "reading_patch": 0}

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
        if method == "POST" and path == "/v1/billing/portal" and status == 409:
            key = "billing_portal_409"
        elif method == "PUT" and path.startswith("/v1/workflows/"):
            key = "workflows_put"
        elif method == "PATCH" and path == "/v1/chat-assist/reading":
            key = "reading_patch"
        if key is None:
            continue
        counts[key] += 1
        rec = {"method": method, "path_template": path, "status": status,
               "req_bytes": len(req.content or b""),
               "resp_bytes": len(flow.response.content or b"")}
        # request body (redacted JSON if parseable)
        rb = body_bytes(flow, True)
        if rb:
            try:
                rec["request_json"] = redact(json.loads(rb.decode("utf-8")))
            except Exception:
                rec["request_raw_len"] = len(rb)
        sb = body_bytes(flow, False)
        if sb:
            try:
                rec["response_json"] = redact(json.loads(sb.decode("utf-8")))
            except Exception:
                rec["response_raw_len"] = len(sb)
                rec["response_raw_head"] = sb[:80].decode("utf-8", "replace")
        # path real -> template (redact id segment)
        if key == "workflows_put":
            segs = path.split("/")
            rec["path_template"] = "/v1/workflows/<id>"
            rec["path_segments"] = len(segs)
        found[key].append(rec)

print(json.dumps(counts, indent=1))
for k, v in found.items():
    print("=== %s: %d muestras ===" % (k, len(v)))
    for r in v:
        print(json.dumps(r, ensure_ascii=False)[:3000])

with open(OUT, "w") as f:
    json.dump(found, f, indent=1, ensure_ascii=False)
print("guardado:", OUT)
