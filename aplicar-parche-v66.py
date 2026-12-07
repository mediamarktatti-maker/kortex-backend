#!/usr/bin/env python3
"""Aplica el parche v66 al clon Dexter (v65 -> v66).

Cambios:
  P1 server.py VERSION v65->v66 + entrada v66 en el historial.
     (Sin cambio de comportamiento: el realtime Puter queda NO APTO
     por plan de pago — verificado en vivo en v66 — y no se cablea.)
  P2 tests/test_server.py: test_71 VERSION v66; 18 literales de
     cabecera v65->v66 + 18 comentarios "ya dice v65."->v66 (paso
     P4c2, mismo bump que v64/v65 — aplicar en el mismo paso);
     test_76 nuevo (realtime sin puente Puter con token presente).
  P3 tests/run_tests.py prosa v65->v66.
  P4 README.md titulo v66 + seccion v66.

Cada sustitucion verifica count() contra el texto ORIGINAL (leccion
v43/v64: para anclas multilinea, texto crudo exacto). Backups .v65
con md5.
"""
import hashlib
import shutil
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def backup(p: Path) -> None:
    b = p.with_suffix(p.suffix + ".v65")
    shutil.copy2(p, b)
    assert md5(b) == md5(p), f"backup md5 distinto: {p}"


def rep(txt: str, old: str, new: str, count: int = 1) -> str:
    n = txt.count(old)
    assert n == count, f"ancla count={n} esperado {count}: {old[:90]!r}"
    return txt.replace(old, new, 1)


# ---------------------------------------------------------------- server.py
srv = ROOT / "server.py"
backup(srv)
s = srv.read_text(encoding="utf-8")

# P1a VERSION
s = rep(s, 'VERSION = "dexter-clon-backend-v65"',
        'VERSION = "dexter-clon-backend-v66"')

# P1b historial: anadir la entrada v66 al final de la linea 610 (ancla unica v65)
lines = s.split("\n")
idx = [i for i, ln in enumerate(lines)
       if "gaps 18,897/18,831 s, silencio ≥189 s 41a vez consecutiva" in ln]
assert len(idx) == 1, f"linea historial v65: {len(idx)}"
i = idx[0]
assert lines[i].rstrip().endswith("con cambio):"), lines[i][-60:]
v66_hist = (" + v66 (realtime Puter NO APTO por plan de pago, medido en "
            "vivo: WS beta wss://api.puter.com/puterai/openai/v1/realtime "
            "abre el handshake en 0,71 s y Puter lo cierra con error "
            "subscription_required y codigo 1008 a los 0,72 s; SDK 2.6.5 "
            "sin modulo realtime (0 ocurrencias de 'realtime' en "
            "puter.cjs) y /drivers/call sin driver realtime "
            "(speech2speech es voice changer de una pasada, no sesion "
            "realtime); B97 sigue solo-OpenAI y B109 sigue solo-xAI "
            "(purpose transcri: OpenAI), test_76 nuevo; "
            "sesion 3.5.4 vs v65, DUR=195: gaps 19,142/19,067 s, "
            "silencio ≥189 s 42a vez consecutiva, device_id SE MANTIENE "
            "en 5154008e 2a/3a pasada (sin reinicio nuevo en v66; "
            "derivacion exacta pendiente), 2a absoluta (a) +26,592 s "
            "VUELVE A BANDA (v65a por debajo por 0,049 s); (b) +25,659 s "
            "en banda (a 0,319 s del borde inferior); sondas (b) "
            "ejecutadas dos veces por error de harness (segunda valida); "
            "feed + Clerk 50a ventana: 3.5.4, JWKS 51a ventana sin "
            "rotacion, X-Clerk-Cell ausente 29a vez, K07 normalizado "
            "byte-identico, K01 LM retrocede a 11:48:28 GMT ATL HIT con "
            "Age 73469 (34 lineas), K02 nueva generacion 08:12:59 GMT "
            "SJC HIT sin Age (34 lineas), K03 23 lineas; replay strict "
            "273/5/18 sin regresion; tests 128/128, router 308/308, "
            "sin cambio)")
lines[i] = lines[i].rstrip()[:-1] + v66_hist + ":"
s = "\n".join(lines)

srv.write_text(s, encoding="utf-8")
print(f"server.py parcheado: {len(s.splitlines())} lineas, md5 {md5(srv)}")

# ---------------------------------------------------------------- tests
tst = ROOT / "tests/test_server.py"
backup(tst)
t = tst.read_text(encoding="utf-8")

# P2a test_71 VERSION v66
t = rep(t, 'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v65")',
        'self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v66")')

# P2b 18 literales de cabecera v65->v66 + 18 comentarios "ya dice v65."->v66
# (mismo bump que P4c2 en v64/v65: aplicar en el MISMO paso que el parche,
# leccion v65 — el primer run post-parche de v65 fue 109/127 por olvidar el bump).
_n65 = t.count('"dexter-clon-backend-v65"')
assert _n65 == 18, f"literales cabecera v65: {_n65}"
t = t.replace('"dexter-clon-backend-v65"', '"dexter-clon-backend-v66"')
_ncom = t.count('ya dice v65.')
assert _ncom == 18, f"comentarios ya dice v65: {_ncom}"
t = t.replace('ya dice v65.', 'ya dice v66.')

# P2c test_76 nuevo antes de if __name__
new_test = '''    def test_76_realtime_sin_puente_puter_con_token(self):
        # v66 (realtime Puter NO APTO, medido en vivo): con
        # PUTER_AUTH_TOKEN presente y sin OPENAI_API_KEY ni
        # XAI_API_KEY, B97 y B109 siguen en 501 y el detalle nombra
        # SOLO la clave del proveedor real (B97: OPENAI_API_KEY;
        # B109 sin purpose: XAI_API_KEY — la efimera xAI; B109 con
        # purpose "transcri": OPENAI_API_KEY). El WS beta de Puter
        # exige plan de pago (error subscription_required, cierre
        # 1008) y /drivers/call no expone ningun driver realtime —
        # el puente Puter NO cubre el realtime. El token falso NUNCA
        # aparece en las respuestas.
        import tempfile
        import threading
        import subprocess
        import sys
        import time
        port = free_port()
        with tempfile.TemporaryDirectory(prefix="dexter-clon-rt66-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "rt66.db"
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY", "PUTER_AUTH_TOKEN",
                                "DEXTER_CLON_PUTER_API_ORIGIN")}
            env["DEXTER_CLON_DB"] = str(db)
            env["PUTER_AUTH_TOKEN"] = "test-puter-token-xyz"
            # Origen inalcanzable a proposito: el realtime no debe
            # llamar a Puter jamas (la puerta 501 lo rechaza antes).
            env["DEXTER_CLON_PUTER_API_ORIGIN"] = "http://127.0.0.1:1"
            proc = subprocess.Popen(
                [sys.executable, str(SERVER), "--port", str(port),
                 "--db", str(db), "--ota-dir", str(OTA_DIR)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                env=env, text=True)
            try:
                base = f"http://127.0.0.1:{port}"
                deadline = time.time() + 20
                while time.time() < deadline:
                    try:
                        with urllib.request.urlopen(base + "/health", timeout=2) as r:
                            if r.status == 200:
                                break
                    except Exception:
                        if proc.poll() is not None:
                            raise RuntimeError("servidor rt66 murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor rt66 no respondio a /health")

                def q(path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method="POST",
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, resp.read().decode()
                    except urllib.error.HTTPError as e:
                        return e.code, e.read().decode()

                # /__clon/info confirma el token presente (True).
                r = urllib.request.Request(base + "/__clon/info",
                                           headers={"X-API-Key": "test"})
                with urllib.request.urlopen(r, timeout=10) as resp:
                    info = json.loads(resp.read().decode())
                self.assertTrue(info["claves_configuradas"]["PUTER_AUTH_TOKEN"])
                self.assertFalse(info["claves_configuradas"]["OPENAI_API_KEY"])
                # B97 (OpenAI) y B109 (xAI sin purpose; OpenAI con
                # purpose "transcri"): 501, detalle solo la clave del
                # proveedor real — nunca PUTER_AUTH_TOKEN.
                for path, body, clave in [
                        ("/v1/dexter-chat/voice-turn", {"text": "hola"},
                         "OPENAI_API_KEY"),
                        ("/v1/realtime/client-secret", {},
                         "XAI_API_KEY"),
                        ("/v1/realtime/client-secret",
                         {"purpose": "transcri"}, "OPENAI_API_KEY")]:
                    status, raw = q(path, body)
                    self.assertEqual(status, 501, path)
                    obj = json.loads(raw)
                    self.assertEqual(obj["error"], "sin_clave_configurada")
                    self.assertIn(clave, obj["detalle"], path)
                    self.assertNotIn("PUTER_AUTH_TOKEN", obj["detalle"], path)
                    self.assertNotIn("test-puter-token-xyz", raw)
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

'''
t = rep(t, 'if __name__ == "__main__":', new_test + 'if __name__ == "__main__":')
tst.write_text(t, encoding="utf-8")
print(f"tests/test_server.py parcheado: {len(t.splitlines())} lineas, md5 {md5(tst)}")

# ---------------------------------------------------------------- run_tests.py
rt = ROOT / "tests/run_tests.py"
backup(rt)
r = rt.read_text(encoding="utf-8")
r = rep(r, "endpoints-estado.json v65", "endpoints-estado.json v66")
rt.write_text(r, encoding="utf-8")
print(f"tests/run_tests.py parcheado, md5 {md5(rt)}")

# ---------------------------------------------------------------- README.md
rd = ROOT / "README.md"
backup(rd)
d = rd.read_text(encoding="utf-8")
d = rep(d, "# Clon del backend de Dexter Copilot — v65",
        "# Clon del backend de Dexter Copilot — v66")
v66_sec = """## v66 — 2026-12-07

Realtime Puter NO APTO por plan de pago, medido en vivo (G-06/G-07 siguen cerrados por el puente; B97/B109 siguen solo-OpenAI): el WS beta `wss://api.puter.com/puterai/openai/v1/realtime` abre el handshake en 0,71 s y Puter lo cierra con `subscription_required` (código 1008) a los 0,72 s; el SDK 2.6.5 no trae módulo realtime (0 ocurrencias en `puter.cjs`) y `/drivers/call` no expone ningún driver realtime; test_76 nuevo guarda el veredicto en código (B97 sigue solo-OpenAI, B109 solo-xAI salvo purpose transcri). Sesión 3.5.4 vs v65 (DUR=195): gaps 19,142/19,067 s, silencio ≥189 s 42a vez consecutiva, device_id SE MANTIENE en 5154008e 2a/3a pasada (sin reinicio nuevo en v66; derivación exacta pendiente), 2a absoluta (a) +26,592 s VUELVE A BANDA tras caer por debajo en v65a; (b) +25,659 s en banda (a 0,319 s del borde inferior). Feed + Clerk 50a ventana: 3.5.4, JWKS 51a ventana sin rotación, X-Clerk-Cell ausente 29a vez, K07 normalizado byte-idéntico. Replay strict 273/5/18, dev 115/163/18, sin regresión. Tests 128/128, router 308/308. OpenAI/xAI siguen sin llegar; Clerk sin rotación.

"""
d = rep(d, "## v65 — 2026-12-07\n", v66_sec + "## v65 — 2026-12-07\n")
rd.write_text(d, encoding="utf-8")
print(f"README.md parcheado, md5 {md5(rd)}")
print("PARCHE v66 APLICADO")
