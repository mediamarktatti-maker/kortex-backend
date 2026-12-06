"""Sonda de solo lectura: GET /widgets/health en el host backend real CON la clave fallback del cliente (misma que el cliente envia; extraida solo a memoria desde main.js 3.5.4, valor nunca impreso ni escrito). Imprime solo status, bytes y sha."""
import hashlib, re, urllib.request
MAIN_JS = "/home/hatch/workspace/dexter-clon/cliente-354/exe-asar/dist-electron/main.js"
src = open(MAIN_JS, encoding="utf-8", errors="ignore").read()
i = src.find("-----BEGIN PUBLIC KEY-----")
seg = src[i:i + 2000]
m = re.search(r'\bY1\s*=\s*"([^"]{8,64})"', seg)
assert m, "clave no encontrada"
key = m.group(1)
print("sha clave[:8] =", hashlib.sha256(key.encode()).hexdigest()[:8], "len =", len(key))
req = urllib.request.Request("https://dexter-backend-prod.up.railway.app/widgets/health",
                             headers={"X-API-Key": key})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read()
        print("status =", r.status, "bytes =", len(body), "sha256[:8] =", hashlib.sha256(body).hexdigest()[:8])
        print("body =", body[:200])
except urllib.error.HTTPError as e:
    body = e.read()
    print("status =", e.code, "bytes =", len(body), "sha256[:8] =", hashlib.sha256(body).hexdigest()[:8])
    print("body =", body[:200])
