#!/usr/bin/env python3
"""Extrae de la captura Pro (.mitm) SOLO lo necesario para el clon v37.

- B47: nombres de claves de features[0] (nunca valores).
- B246: HTML completo de cada preview (8 plantillas) a
  datos/captura-pro/previews/<template-id>.html.
- B109: nombres de claves de la respuesta 200 (nunca valores).
- B91: cuerpo del 401 (ya conocido) y del 200 con ticket fresco.

NUNCA imprime ni guarda valores de secretos/tokens/tickets/JWT.
Los HTML de preview son plantillas publicas de diseno (srcdoc), sin
datos personales; se guardan tal cual (son el cuerpo real observado).
"""
import json
import os
import sys

sys.path.insert(0, "/home/hatch/workspace/dexter-clon/.venv-mitm/lib/python3.12/site-packages")

from mitmproxy.io import FlowReader  # noqa: E402

BASE = "/home/hatch/workspace/dexter-clon"
MITM = os.path.join(BASE, "captura-pro/dexter-captura-pro.mitm")
OUTDIR = os.path.join(BASE, "datos/captura-pro/previews")
os.makedirs(OUTDIR, exist_ok=True)

seen = {}
with open(MITM, "rb") as f:
    reader = FlowReader(f)
    for flow in reader.stream():
        if not hasattr(flow, "request") or flow.response is None:
            continue
        method = flow.request.method
        path = flow.request.path.split("?")[0]
        try:
            flow.response.decode()
        except Exception:
            pass
        if method == "POST" and path == "/v1/realtime/client-secret" and flow.response.status_code == 200 and "b109" not in seen:
            body = json.loads(flow.response.content)
            print("B109 keys:", list(body.keys()))
            print("B109 provider:", body.get("provider"), "| expires_at type:", type(body.get("expires_at")).__name__)
            seen["b109"] = True
        elif method == "GET" and path == "/v1/chat-assist" and "b47" not in seen:
            body = json.loads(flow.response.content)
            print("B47 keys:", list(body.keys()))
            print("B47 features[0] keys:", list(body["features"][0].keys()))
            print("B47 features:", [ft["feature"] for ft in body["features"]])
            seen["b47"] = True
        elif method == "GET" and path == "/v1/events" and flow.response.status_code == 200 and "b91-200" not in seen:
            c = flow.response.content or b""
            print("B91 200 body len:", len(c), "| ctype:", flow.response.headers.get("content-type"))
            seen["b91-200"] = True
        elif method == "GET" and path.startswith("/v1/designer/templates/") and path.endswith("/preview"):
            tid = path.split("/")[4]
            if tid not in seen and flow.response.status_code == 200:
                html = flow.response.content
                out = os.path.join(OUTDIR, tid + ".html")
                with open(out, "wb") as g:
                    g.write(html)
                print("B246", tid, "->", out, len(html), "B")
                seen[tid] = len(html)

print("extraidos:", sorted(seen.keys()))
