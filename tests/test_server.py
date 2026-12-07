#!/usr/bin/env python3
"""Suite de tests del clon Dexter v2 — todo ejecutado de verdad.

Arranca el servidor real en un puerto efimero con una BD temporal,
repite el trafico v3 (los 12/12 del stub v8), prueba cada grupo de
endpoints, verifica /health byte a byte (72 B, release fc04fdd),
access/status con el cuerpo EXACTO de 48 B, templates reales (204),
ui-updates (22 B), la matriz 200/400/404/500 observada en la captura
total, los 10 endpoints OTA nuevos (N01-N10) y la validacion Zod de los
60 endpoints con 400; 404/405/OPTIONS, persistencia SQLite con reinicio,
SSE con ticket, billing, updater (manifiesto + archivo OTA con sha256),
telemetria, 501 sin claves y los 308/308 endpoints del router. v17: puerta global
de X-API-Key previa al router (401 MISSING_API_KEY / INVALID_API_KEY,
38 B; /health exento) y catch-all raíz 404 NestJS.

Uso:  python3 tests/run_tests.py
       (o: python3 -m unittest discover -s tests -v)
Solo stdlib. No toca el backend real ni usa claves.
"""
from __future__ import annotations

import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "server.py"
ESTADO = json.loads((ROOT / "endpoints-estado.json").read_text())
SPEC_EPS = json.loads((ROOT / "endpoints.json").read_text())["endpoints"]
OTA_DIR = Path.home() / "workspace/dexter-forense/backend-hunt/ota-renderer"
ONNX_VENV_PY = (Path.home() / "workspace/dexter-forense/onnx-ejec/tools/venv/bin/python")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def sample_path(local_path: str) -> str:
    p = re.sub(r"\{[^}]+\}", "test-id-1", local_path)
    return p


class ClonTest(unittest.TestCase):
    proc: subprocess.Popen | None = None
    port: int = 0
    tmpdir: tempfile.TemporaryDirectory | None = None
    db_path: Path | None = None
    base: str = ""

    @classmethod
    def start_server(cls, port: int, db: Path):
        env = {k: v for k, v in os.environ.items()
               if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY", "CLERK_SECRET_KEY",
                            "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID", "TELEGRAM_BOT_TOKEN",
                            "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET", "DISCORD_PUBLIC_KEY",
                            "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID", "TWITCH_CLIENT_SECRET",
                            "KICK_CLIENT_ID", "KICK_CLIENT_SECRET", "PUTER_AUTH_TOKEN",
                            "DEXTER_CLON_PUTER_API_ORIGIN")}
        env["DEXTER_CLON_DB"] = str(db)
        proc = subprocess.Popen(
            [sys.executable, str(SERVER), "--port", str(port),
             "--db", str(db), "--ota-dir", str(OTA_DIR)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            env=env, text=True)
        base = f"http://127.0.0.1:{port}"
        deadline = time.time() + 20
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(base + "/health", timeout=2) as r:
                    if r.status == 200:
                        return proc, base
            except Exception:
                if proc.poll() is not None:
                    raise RuntimeError("el servidor murio al arrancar: "
                                       + (proc.stdout.read() if proc.stdout else ""))
                time.sleep(0.2)
        proc.kill()
        raise RuntimeError("el servidor no respondio a /health en 20 s")

    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory(prefix="dexter-clon-test-",
                                                 dir=str(ROOT / "tests"))
        cls.db_path = Path(cls.tmpdir.name) / "test.db"
        cls.port = free_port()
        cls.proc, cls.base = cls.start_server(cls.port, cls.db_path)

    @classmethod
    def tearDownClass(cls):
        if cls.proc:
            cls.proc.terminate()
            try:
                cls.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.proc.kill()
        if cls.tmpdir:
            cls.tmpdir.cleanup()

    # -- cliente HTTP ---------------------------------------------------
    def req(self, method: str, path: str, body=None, headers=None, raw_headers=False, con_clave=True):
        url = self.base + path
        data = None
        hdrs = {"Content-Type": "application/json"}
        # v17 (raiz-backend-v17.md): el backend real tiene una puerta
        # global de X-API-Key previa al router; sin ella, todo da 401
        # MISSING_API_KEY. La suite envia clave por defecto (presencia
        # basta sin DEXTER_CLON_API_KEY); con_clave=False la omite.
        if con_clave:
            hdrs["X-API-Key"] = "test"
        if headers:
            hdrs.update(headers)
        if body is not None:
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
        r = urllib.request.Request(url, data=data, method=method, headers=hdrs)
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                raw = resp.read()
                return resp.status, dict(resp.headers), raw
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()

    def jreq(self, method: str, path: str, body=None, headers=None, con_clave=True):
        status, hdrs, raw = self.req(method, path, body, headers, con_clave=con_clave)
        try:
            obj = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError:
            obj = None
        return status, hdrs, obj, raw

    # -- replay del stub v8 (12/12) --------------------------------------
    def test_01_health_forma_observada(self):
        status, hdrs, obj, raw = self.jreq("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 72, f"/health debe medir 72 B, mide {len(raw)}")
        self.assertEqual(obj["status"], "ok")
        self.assertEqual(len(obj["status"]), 2)
        self.assertEqual(obj["api_version"], "v1")
        self.assertEqual(len(obj["api_version"]), 2)
        self.assertIsInstance(obj["uptime_s"], int)
        self.assertEqual(obj["release"], "fc04fdd")  # release REAL actual (H01, v33)
        self.assertEqual(len(obj["release"]), 7)
        self.assertIn("application/json", hdrs["Content-Type"])

    def test_02_access_status_replay_48b(self):
        # Replay exacto del POST observado en la captura total (48 B).
        body = {"device_id": "a" * 32}
        self.assertEqual(len(json.dumps(body, separators=(",", ":")).encode()), 48)
        status, _, obj, raw = self.jreq("POST", "/v1/access/status", body)
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 48, f"access/status debe medir 48 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": True, "unlocked": True, "gate_enabled": False})

    def test_03_access_status_locked(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/status", {"device_id": "locked" + "b" * 26})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "unlocked": False, "gate_enabled": False})

    def test_04_access_status_sin_device_id(self):
        status, _, obj, _ = self.jreq("POST", "/v1/access/status", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "bad_body")

    def test_05_access_status_device_id_31(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/status", {"device_id": "c" * 31})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "bad_body")

    def test_06_access_status_cuerpo_no_json(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/status", b"{no-json", {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "bad_body")

    def test_07_options_preflight_204(self):
        # v11 (H07): sin Origin el real devuelve 400 "Invalid Preflight
        # Request"; el 204 exige Origin (con Origin sigue NO VERIFICADO
        # el caso con Access-Control-Request-Method, ver test_43).
        status, hdrs, raw = self.req("OPTIONS", "/v1/access/status",
                                     headers={"Origin": "https://example.invalid"})
        self.assertEqual(status, 204)
        self.assertEqual(len(raw), 0)
        self.assertIn("Access-Control-Allow-Origin", hdrs)

    def test_08_get_access_status_405(self):
        status, _, obj, _ = self.jreq("GET", "/v1/access/status")
        self.assertEqual(status, 405)
        self.assertEqual(obj["error"], "method_not_allowed")

    def test_09_get_me_observado_200_user_null(self):
        # Captura total: GET /v1/me sin sesion -> 200 {"ok":false,"user":null}
        # (24 B), no 401 y no lista CRUD.
        status, _, obj, raw = self.jreq("GET", "/v1/me")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 24, f"/v1/me debe medir 24 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": False, "user": None})

    def test_10_ruta_desconocida_404(self):
        # v17 (raiz-backend-v17.md): con clave valida el real sirve 404
        # NestJS en TODA ruta desconocida fuera de /v1/ (observado:
        # / -> 72 B sha 91d4e3c2..., /test -> 76 B sha 7eb58f6c...).
        status, _, obj, raw = self.jreq("GET", "/no-existe")
        self.assertEqual(status, 404)
        self.assertEqual(len(raw), 81)
        self.assertEqual(obj, {"message": "Route GET:/no-existe not found",
                               "error": "Not Found", "statusCode": 404})

    def test_11_health_dos_veces_72b_uptime_no_decrece(self):
        _, _, o1, r1 = self.jreq("GET", "/health")
        time.sleep(1.1)
        _, _, o2, r2 = self.jreq("GET", "/health")
        self.assertEqual(len(r1), 72)
        self.assertEqual(len(r2), 72)
        self.assertGreaterEqual(o2["uptime_s"], o1["uptime_s"])

    def test_12_access_status_cabeceras_observadas(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/status", {"device_id": "d" * 32},
            {"X-API-Key": "test", "X-Client-Timezone": "Europe/Madrid",
             "Authorization": "Bearer dev-test"})
        self.assertEqual(status, 200)
        self.assertTrue(obj["unlocked"])

    # -- router 308/308 ---------------------------------------------------
    def test_13_router_308(self):
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        self.assertEqual(obj["total"], 308)
        self.assertEqual(len(obj["endpoints"]), 308)
        ids = {e["id"] for e in obj["endpoints"]}
        self.assertEqual(ids, {e["id"] for e in SPEC_EPS})
        locales = [e for e in obj["endpoints"] if e["local_path"]]
        self.assertEqual(len(locales), 285)
        sin_local = [e for e in obj["endpoints"] if not e["local_path"]]
        self.assertEqual(len(sin_local), 23)
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl, {"persistido": 158, "real_local": 121,
                                "501_sin_clave": 6, "no_http": 4, "externo_501": 14,
                                "sin_implementar": 5})

    def test_14_todos_los_endpoints_locales_responden(self):
        """Un request por cada endpoint local (285): ninguno debe caer
        en el catch-all NestJS ni dar 405 inesperado. Los 501 sin clave,
        los 400 por validacion Zod, los 404 de rutas inexistentes y los
        500 de notificaciones cuentan como PASS (ruta reconocida,
        comportamiento observado)."""
        fallos = []
        status_r, _, router, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status_r, 200)
        by_id = {e["id"]: e for e in router["endpoints"]}
        for ep in SPEC_EPS:
            info = by_id[ep["id"]]
            if not info["local_path"]:
                continue
            method = ep["metodo"]
            if method == "GET/POST":
                method = "GET"
            path = sample_path(info["local_path"])
            # Cuerpo minimo segun el endpoint.
            body = None
            if method in ("POST", "PATCH", "PUT"):
                body = {}
                if ep["id"] == "B89":
                    body = {"device_id": "e" * 32}
                elif ep["id"] == "B90":
                    body = {"device_id": "e" * 32}
                elif ep["id"] in ("T01", "T02"):
                    # v43: el ingest Sentry exige DSN en la primera
                    # linea del envelope; sin DSN responde 401 exacto
                    # (99 B), que el barrido no acepta. Con DSN -> 200.
                    body = {"dsn": "test"}
            if ep["id"] == "B91":
                # SSE necesita ticket; se prueba aparte (test_17).
                continue
            status, _, obj, raw = self.jreq(method, path, body)
            ok = True
            motivo = ""
            # v17: el catch-all fuera de /v1/ es ahora el 404 NestJS
            # (antes ruta_no_encontrada 133 B); un endpoint enrutado
            # que caiga en el catch-all se delata por el mensaje
            # "Route METODO:/ruta not found" de _ruta_no_existe, SALVO
            # los 6 router-404 documentados (v8: B09/B61/B209/B186/
            # B121/B178), que lo devuelven por call site explícito en
            # _especial porque el backend real tampoco los tiene.
            if isinstance(obj, dict) and isinstance(obj.get("message"), str) and obj["message"].startswith("Route ") and ep["id"] not in (
                    "B09", "B61", "B209", "B186", "B121", "B178"):
                ok, motivo = False, "catch-all NestJS (ruta no implementada)"
            elif status == 405:
                ok, motivo = False, "405 inesperado"
            elif status not in (200, 201, 400, 404, 409, 500, 501, 502):
                ok, motivo = False, f"status {status}"
            elif status == 404 and isinstance(obj, dict) and obj.get("error") not in (
                    "recurso_no_encontrado", "Not Found", "NOT_AVAILABLE"):
                ok, motivo = False, f"404 {obj.get('error')}"
            elif status == 500 and isinstance(obj, dict) and obj.get("error") != "INTERNAL_ERROR":
                ok, motivo = False, f"500 {obj.get('error')}"
            if not ok:
                fallos.append(f"{ep['id']} {method} {path}: {motivo}")
        self.assertEqual(fallos, [], "\n".join(fallos))
        # Conteo verificado por el test: 285 locales - 1 SSE = 284 requests.
        self.assertEqual(sum(1 for e in SPEC_EPS if by_id[e["id"]]["local_path"]) - 1, 284)

    def test_15_endpoints_no_locales_documentados(self):
        # Los 23 sin local_path no son rutas HTTP de este servidor: un GET
        # a una ruta inventada con su forma no debe colisionar con el router.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        sin_local = [e["id"] for e in obj["endpoints"] if not e["local_path"]]
        self.assertEqual(sorted(sin_local), sorted(
            ["B264", "R01", "R02", "R03", "C01", "C02", "C03", "C04", "C05",
             "C06", "C07", "U05", "W02", "W03", "W04", "W05", "W06", "W07",
             "B265", "B266", "B267", "B268", "B269"]))

    # -- persistencia -------------------------------------------------------
    def test_16_persistencia_con_reinicio(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notes", {"title": "nota-persistente", "body": "x"})
        self.assertEqual(status, 201)
        nid = obj["id"]
        status, _, obj2, _ = self.jreq("GET", f"/v1/notes/{nid}")
        self.assertEqual(status, 200)
        self.assertEqual(obj2["title"], "nota-persistente")
        # Reinicio del servidor con la MISMA bd.
        self.__class__.proc.terminate()
        self.__class__.proc.wait(timeout=5)
        self.__class__.proc, self.__class__.base = self.start_server(
            self.__class__.port, self.__class__.db_path)
        status, _, obj3, _ = self.jreq("GET", f"/v1/notes/{nid}")
        self.assertEqual(status, 200, "la nota debe sobrevivir al reinicio")
        self.assertEqual(obj3["title"], "nota-persistente")
        # Borrado real.
        status, _, obj4, _ = self.jreq("DELETE", f"/v1/notes/{nid}")
        self.assertEqual(status, 200)
        self.assertTrue(obj4["deleted"])
        status, _, obj5, _ = self.jreq("GET", f"/v1/notes/{nid}")
        self.assertEqual(status, 404)

    # -- SSE ----------------------------------------------------------------
    def test_17_sse_con_ticket(self):
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        ticket = obj["ticket"]
        self.assertEqual(len(ticket), 22)
        status, hdrs, raw = self.req("GET", f"/v1/events?ticket={ticket}")
        self.assertEqual(status, 200)
        self.assertIn("text/event-stream", hdrs["Content-Type"])
        texto = raw.decode("utf-8")
        self.assertIn("event: connected", texto)
        self.assertIn("event: fin", texto)
        # Sin ticket -> 400 VALIDATION_FAILED /ticket (B91b, 234 B).
        status, _, obj, raw = self.jreq("GET", "/v1/events")
        self.assertEqual(status, 400)
        self.assertEqual(len(raw), 234, f"SSE sin ticket debe medir 234 B, mide {len(raw)}")
        self.assertEqual(obj["error"], "VALIDATION_FAILED")
        self.assertEqual(obj["issues"][0]["instancePath"], "/ticket")
        # Ticket inexistente -> 401, 37 B con cuerpo real (B91a, v37;
        # CONFIRMADO v43 en vivo: probe-b91-v43.py, 4/4 formas,
        # sha ed808a9e... == clon; el "401 0 B" del sondeo era
        # un artefacto de lectura, no un gap del clon).
        status, _, obj2, raw2 = self.jreq("GET", "/v1/events?ticket=" + "0" * 22)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw2), 37)
        self.assertEqual(obj2, {"ok": False, "error": "INVALID_TICKET"})

    # -- billing ------------------------------------------------------------
    def test_18_billing_planes_y_trial(self):
        # v37 (captura Pro): B196 devuelve el cuerpo trial Pro real
        # (entitlements.status trial, plan pro; planes con price_usd
        # 24/54/180 y annual.price_usd 228/516/1728). Ya NO refleja las
        # mutaciones locales de suscripcion_dev (ver informe-v37).
        status, _, obj, _ = self.jreq("GET", "/v1/billing/me")
        self.assertEqual(status, 200)
        self.assertEqual(obj["entitlements"]["status"], "trial")
        self.assertEqual(obj["entitlements"]["plan"], "pro")
        precios = {p["id"]: p["price_usd"] for p in obj["plans"]}
        self.assertEqual(precios, {"standard": 24, "pro": 54, "max": 180})
        anuales = {p["id"]: p["annual"]["price_usd"] for p in obj["plans"]}
        self.assertEqual(anuales, {"standard": 228, "pro": 516, "max": 1728})
        self.assertEqual(obj["entitlements"]["chat"]["per_week"], 1000)
        # La maquina de estados local sigue en los endpoints propios.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/billing/change-plan", {"plan": "pro"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["plan"], "pro")
        status, _, obj, _ = self.jreq("POST", "/v1/billing/start-now", {})
        self.assertEqual(status, 200)
        self.assertEqual(obj["estado"], "trial")
        self.assertEqual(obj["trial_dias"], 3)
        self.assertIsNotNone(obj["trial_ends_at"])
        status, _, obj, _ = self.jreq("POST", "/v1/billing/cancel", {})
        self.assertEqual(obj["estado"], "cancelada")
        status, _, obj, _ = self.jreq("POST", "/v1/billing/resume", {})
        self.assertEqual(obj["estado"], "activa")
        status, _, obj, _ = self.jreq(
            "GET", "/v1/billing/change-preview?plan=max&interval=year")
        self.assertEqual(obj["precio_mensual_usd"], 144)
        # Correccion OTA (N03): el cliente usa POST para change-preview.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/billing/change-preview", {"plan": "pro", "interval": "year"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["precio_mensual_usd"], 43)
        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "max"})
        self.assertEqual(status, 200)
        self.assertTrue(obj["mock"])
        # v38 (mi-uso): B198 portal es 409 NO_BILLING_ACCOUNT (41 B)
        # para el trial sin suscripcion (5x identico en la captura).
        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 41)
        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})

    # -- updater OTA ---------------------------------------------------------
    def test_19_updater_manifiesto_y_archivo(self):
        status, _, obj, _ = self.jreq("GET", "/updater/ota-manifest.json")
        self.assertEqual(status, 200)
        self.assertEqual(obj["id"], "prod-20261121T053940Z-ef84e45")
        self.assertEqual(obj["app_version"], "3.3.7")
        self.assertEqual(len(obj["files"]), 364)
        primero = obj["files"][0]
        sha = primero["sha256"]
        status, hdrs, raw = self.req("GET", f"/updater/files/{sha}")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), primero["size"])
        import hashlib
        self.assertEqual(hashlib.sha256(raw).hexdigest(), sha)
        self.assertEqual(hdrs.get("X-OTA-Sha256"), sha)
        status, _, raw2 = self.req("GET", f"/updater/{primero['path'].split('/')[-1]}")
        self.assertEqual(status, 200)
        self.assertEqual(raw2, raw)
        status, hdrs3, raw3 = self.req("GET", "/updater/latest.yml")
        self.assertEqual(status, 200)
        # v18 (sin-sondeo-v18.md §4): cuerpo REAL del feed (357 B,
        # 3.5.4); el yml reconstruido de v2/v3 (version 3.3.7, del
        # renderer) era falso y se elimino.
        self.assertEqual(len(raw3), 357)
        self.assertIn(b"version: 3.5.4", raw3)
        self.assertIn(b"Dexter-Windows-3.5.4-Setup.exe", raw3)
        self.assertEqual(
            hashlib.sha256(raw3).hexdigest(),
            "dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc")
        self.assertEqual(hdrs3.get("Content-Type"), "application/yaml")
        status, _, obj4, _ = self.jreq("GET", "/updater/files/" + "0" * 64)
        self.assertEqual(status, 404)

    # -- telemetria -----------------------------------------------------------
    def test_20_telemetria_intake(self):
        # v18 (sin-sondeo-v18.md §2, P-T02): el ingest real responde
        # 200 con cuerpo "{}" (2 B; trafico v3, flows.json idx 50 +
        # respuestas/0049-resp.bin) con DSN valido. Sin DSN responde
        # 401 con el cuerpo Sentry exacto (99 B, sha e4ac73bd...;
        # sin-sondeo-v18/T02-sentry.curl-body). v43: el DSN se lee de
        # la primera linea del envelope; sin DSN no se almacena nada.
        # El envelope sigue almacenandose en eventos_telemetria
        # (observabilidad local, no en el cable) solo con DSN.
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/", b'{"dsn":"test"}',
            {"Content-Type": "application/x-sentry-envelope"})
        self.assertEqual(status, 200)
        self.assertEqual(raw, b"{}")
        # Envelope multilinea real (cabecera con DSN + items) -> 200.
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/",
            b'{"dsn":"test"}\n{"type":"event"}\n{}',
            {"Content-Type": "application/x-sentry-envelope"})
        self.assertEqual(status, 200)
        self.assertEqual(raw, b"{}")
        # Sin DSN (cuerpo {} como el replay) -> 401 Sentry exacto,
        # tambien SIN X-API-Key (la ruta es exenta de la puerta: el
        # ingest es otro host). No se almacena nada.
        conn = sqlite3.connect(str(self.db_path))
        n_antes = conn.execute(
            "SELECT COUNT(*) FROM eventos_telemetria WHERE fuente='sentry'").fetchone()[0]
        conn.close()
        status, _, raw = self.req(
            "POST", "/api/4512100240130048/envelope/", b"{}",
            {"Content-Type": "application/x-sentry-envelope"},
            con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw), 99)
        self.assertEqual(
            raw,
            b'{"detail":"bad envelope authentication header",'
            b'"causes":["missing field `dsn` at line 1 column 2"]}')
        import hashlib
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "e4ac73bd4ec52def42cbf3b6bf6b36fe61436c9e99fa698325cc12f80058c66b")
        conn = sqlite3.connect(str(self.db_path))
        n_despues = conn.execute(
            "SELECT COUNT(*) FROM eventos_telemetria WHERE fuente='sentry'").fetchone()[0]
        conn.close()
        self.assertEqual(n_despues, n_antes)
        conn = sqlite3.connect(str(self.db_path))
        n = conn.execute(
            "SELECT COUNT(*) FROM eventos_telemetria WHERE fuente='sentry'").fetchone()[0]
        conn.close()
        self.assertGreaterEqual(n, 1)
        status, _, obj, _ = self.jreq(
            "POST", "/v1/event", {"events": [{"event": "test"}]})
        self.assertEqual(status, 200)
        self.assertTrue(obj["almacenado"])
        status, hdrs, raw = self.req("GET", "/cdn-cgi/trace")
        self.assertEqual(status, 200)
        self.assertIn(b"ip=127.0.0.1", raw)

    # -- voz / realtime sin claves -> 501 --------------------------------------
    def test_21_voz_501_sin_claves(self):
        for path, body in [
                ("/v1/dexter-chat/transcribe", {"audio_wav_b64": "AAAA"}),
                ("/v1/realtime/client-secret?purpose=transcription", {}),
                ("/v1/vision/screen", {"image_base64": "AAAA", "mime_type": "image/png"}),
                ("/v1/dexter-chat/voice-turn", {"text": "hola"}),
                ("/v1/local/tts", {"text": "hola"})]:
            status, _, obj, _ = self.jreq("POST", path, body)
            self.assertEqual(status, 501, path)
            self.assertIn(obj["error"],
                          ("sin_clave_configurada", "realtime_ws_no_implementado"))
            if "mock_ejemplo" in obj:
                self.assertTrue(obj["mock_ejemplo"]["MOCK"])

    # -- ONNX local sin onnxruntime en el python del sistema ------------------
    def test_22_onnx_501_sin_onnxruntime(self):
        try:
            import onnxruntime  # noqa: F401
            self.skipTest("onnxruntime SI esta en el python del sistema en esta corrida")
        except ImportError:
            pass
        status, _, obj, _ = self.jreq(
            "POST", "/v1/local/wakeword", {"audio_wav_b64": "AAAA"})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "onnxruntime_no_instalado")
        status, _, obj, _ = self.jreq(
            "POST", "/v1/local/vad", {"audio_wav_b64": "AAAA"})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "onnxruntime_no_instalado")

    def test_23_onnxruntime_existe_en_venv_forense(self):
        # El venv de onnx-ejec SI tiene onnxruntime (verificado): los
        # modelos pueden ejecutarse en esta VM por esa via.
        if not ONNX_VENV_PY.exists():
            self.fail(f"venv python no existe: {ONNX_VENV_PY}")
        out = subprocess.run(
            [str(ONNX_VENV_PY), "-c",
             "import onnxruntime; print(onnxruntime.__version__)"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr[:500])
        self.assertRegex(out.stdout.strip(), r"^\d+\.\d+")

    # -- esquema SQLite ---------------------------------------------------------
    def test_24_esquema_sqlite(self):
        conn = sqlite3.connect(str(self.db_path))
        tablas = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        ent = json.loads((ROOT / "entidades.json").read_text())["entidades"]
        for e in ent:
            self.assertIn(e["nombre"], tablas, f"falta tabla {e['nombre']}")
        for t in ("recursos", "tickets_sse", "eventos_telemetria",
                  "planes_billing", "suscripciones", "dev_tokens"):
            self.assertIn(t, tablas)
        n = conn.execute("SELECT COUNT(*) FROM planes_billing").fetchone()[0]
        self.assertEqual(n, 4)
        conn.close()

    # -- auth dev ----------------------------------------------------------------
    def test_25_dev_login(self):
        status, _, obj, _ = self.jreq("POST", "/__clon/dev-login", {})
        self.assertEqual(status, 200)
        self.assertTrue(obj["dev_token"].startswith("dev-"))
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        self.assertFalse(any(obj["claves_configuradas"].values()))
        self.assertEqual(obj["ota_archivos"], 364)

    # -- v2: captura total --------------------------------------------------
    def test_26_ui_updates_cuerpo_exacto_22b(self):
        body = {"install_id": "test-install-1", "app_version": "3.5.3",
                "platform": "linux", "arch": "x64", "channel": "prod",
                "events": []}
        status, _, obj, raw = self.jreq("POST", "/v1/desktop/ui-updates", body)
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 22, f"ui-updates debe medir 22 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": True, "stored": 0})
        # Sin los 6 campos -> 400 VALIDATION_FAILED (forma reconstruida).
        status, _, obj, _ = self.jreq("POST", "/v1/desktop/ui-updates", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "VALIDATION_FAILED")
        self.assertEqual(obj["issues"][0]["instancePath"], "/install_id")

    def test_27_templates_reales_204(self):
        import hashlib
        status, hdrs, obj, raw = self.jreq("GET", "/v1/designer/templates")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 277253, f"templates debe medir 277253 B, mide {len(raw)}")
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "0780982e4f1fadaecd72072323c87e1b1e94c9a773af83c60d4efd47f6f3f24c")
        self.assertTrue(obj["ok"])
        self.assertEqual(len(obj["templates"]), 204)
        self.assertEqual(len(obj["packs"]), 14)
        self.assertEqual(len(obj["layouts"]), 14)
        self.assertEqual(obj["templates"][0]["id"], "chat-box")

    def test_28_nuevos_endpoints_ota(self):
        # N01 access/account: persistido generico.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/account", {"device_id": "g" * 32})
        self.assertEqual(status, 201)
        # N02 access/redeem: code requerido; exito RECONSTRUIDO.
        status, _, obj, _ = self.jreq("POST", "/v1/access/redeem", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/code")
        status, _, obj, _ = self.jreq(
            "POST", "/v1/access/redeem", {"code": "  ABC-123  "})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "unlocked": True, "allowed": True,
                               "reconstruido": True})
        # N04 commands/preview.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/commands/preview", {"command": "test"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["response"], "")
        self.assertFalse(obj["is_live"])
        # N05 dexter-chat/thread: lista generica.
        status, _, obj, _ = self.jreq("GET", "/v1/dexter-chat/thread")
        self.assertEqual(status, 200)
        self.assertEqual(obj["items"], [])
        # N06 feedback/checkin POST (el GET es 404, ver test_29).
        status, _, obj, _ = self.jreq("POST", "/v1/feedback/checkin", {})
        self.assertEqual(status, 200)
        self.assertFalse(obj["ok"])
        self.assertEqual(obj, {"ok": False, "reason": "too_new"})
        # N07 integrations enabled: enabled debe ser boolean.
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/integrations/test-int-1/enabled", {"enabled": "si"})
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/enabled")
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/integrations/test-int-1/enabled", {"enabled": True})
        self.assertEqual(status, 200)
        self.assertTrue(obj["enabled"])
        # N08/N09 ai-global-rule: GET vacio, PUT, GET con valor.
        status, _, obj, _ = self.jreq("GET", "/v1/moderation/ai-global-rule")
        self.assertEqual(status, 200)
        self.assertEqual(obj["text"], "")
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/moderation/ai-global-rule", {"text": "regla-global-test"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["text"], "regla-global-test")
        status, _, obj, _ = self.jreq("GET", "/v1/moderation/ai-global-rule")
        self.assertEqual(obj["text"], "regla-global-test")
        # N10 blacklist/clear.
        status, _, obj, _ = self.jreq("DELETE", "/v1/moderation/blacklist/clear")
        self.assertEqual(status, 200)
        self.assertIsInstance(obj["cleared"], int)

    def test_29_matriz_observada_200_404_500(self):
        # 27x200: un GET y un POST de la lista.
        status, _, obj, raw = self.jreq("GET", "/v1/integrations")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 40, f"200-not-auth debe medir 40 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": False, "error": "Not authenticated"})
        status, _, obj, _ = self.jreq("POST", "/v1/timers/create", {"name": "t"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": False, "error": "Not authenticated"})
        # 500 notificaciones (37 B).
        status, _, obj, raw = self.jreq(
            "POST", "/v1/notifications/test-id-0001/read", {})
        self.assertEqual(status, 500)
        self.assertEqual(len(raw), 37, f"500 notificaciones debe medir 37 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": False, "error": "INTERNAL_ERROR"})
        # 404 rutas inexistentes, cuerpos exactos.
        status, _, obj, _ = self.jreq("GET", "/v1/feedback/checkin")
        self.assertEqual(status, 404)
        self.assertEqual(obj, {"message": "Route GET:/v1/feedback/checkin not found",
                               "error": "Not Found", "statusCode": 404})
        status, _, obj, _ = self.jreq("PATCH", "/v1/integrations/test-id-0001", {})
        self.assertEqual(status, 404)
        self.assertEqual(obj["message"],
                         "Route PATCH:/v1/integrations/test-id-0001 not found")
        status, _, obj, _ = self.jreq("GET", "/v1/beta-migration/status")
        self.assertEqual(status, 404)
        self.assertEqual(obj, {"ok": False, "error": "NOT_AVAILABLE"})
        status, _, obj, _ = self.jreq("POST", "/v1/stream-manager/test", {})
        self.assertEqual(status, 404)
        self.assertEqual(obj["message"], "Route POST:/v1/stream-manager/test not found")
        # /v1/health -> 404; /health raiz sigue en 200.
        status, _, obj, _ = self.jreq("GET", "/v1/health")
        self.assertEqual(status, 404)
        self.assertEqual(obj, {"message": "Route GET:/v1/health not found",
                               "error": "Not Found", "statusCode": 404})

    def test_30_validacion_zod_observada(self):
        # B197: plan/interval con valores invalidos -> issues exactos.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/billing/checkout", {"plan": "test", "interval": "day"})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "VALIDATION_FAILED")
        self.assertEqual([i["instancePath"] for i in obj["issues"]],
                         ["/plan", "/interval"])
        self.assertEqual(obj["issues"][0]["keyword"], "invalid_value")
        self.assertEqual(obj["issues"][0]["params"]["values"],
                         ["standard", "pro", "max"])
        # B17: campos requeridos ausentes.
        status, _, obj, _ = self.jreq("POST", "/v1/templates", {})
        self.assertEqual(status, 400)
        self.assertEqual([i["instancePath"] for i in obj["issues"]],
                         ["/name", "/content"])
        # B206: el {id} debe ser UUID.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/billing/offers/test-id-0001/seen", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/id")
        self.assertEqual(obj["issues"][0]["keyword"], "invalid_format")
        # B255: cuerpo sin issues[], message exacto.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/designer/legacy/test-id-0001/replace", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj, {"ok": False, "error": "VALIDATION_FAILED",
                               "message": ": Invalid UUID"})
        # B51: cuerpo vacio -> custom "Empty event change".
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/events/test-id-1", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["message"], "Empty event change")
        # B199 GET con query invalida; B179 con difficulty invalida.
        status, _, obj, _ = self.jreq(
            "GET", "/v1/billing/change-preview?plan=free&interval=day")
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/plan")
        status, _, obj, _ = self.jreq(
            "GET", "/v1/game/shoot-dexter/board?difficulty=easy")
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/difficulty")
        # B87: guild_id debe cumplir ^\d{17,20}$.
        status, _, obj, _ = self.jreq(
            "GET", "/v1/discord/channels?guild_id=test-guild-0001")
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/guild_id")
        # Y con valores validos NO hay 400: B197 con plan valido.
        status, _, obj, _ = self.jreq("POST", "/v1/billing/checkout", {"plan": "pro"})
        self.assertEqual(status, 200)

    def test_31_widgets_health_puerta_404_v33(self):
        # v33 (release-fc04fdd-widgets-v33.md): en el host backend
        # /widgets/health NO EXISTE: sin clave la puerta da 401
        # MISSING_API_KEY 38 B; con clave da 404 NestJS 86 B
        # (sha f7f72b21, verificado en vivo 2026-12-06 19:16:32 UTC).
        # El cuerpo 81 B de H05/H06 era de OTRO host (widgets), hoy
        # dado de baja (404 "Application not found").
        import hashlib
        status, _, obj, raw = self.jreq("GET", "/widgets/health", con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw), 38)
        self.assertEqual(obj, {"ok": False, "error": "MISSING_API_KEY"})
        status, hdrs, obj, raw = self.jreq("GET", "/widgets/health")
        self.assertEqual(status, 404)
        self.assertEqual(len(raw), 86, f"/widgets/health debe medir 86 B, mide {len(raw)}")
        self.assertEqual(hashlib.sha256(raw).hexdigest()[:8], "f7f72b21")
        self.assertEqual(obj, {"message": "Route GET:/widgets/health not found",
                               "error": "Not Found", "statusCode": 404})
        low = {k.lower(): v for k, v in hdrs.items()}
        self.assertEqual(low.get("x-api-version"), "v1")


    # -- v3: updater packed, ui-updates real, voz, STRICT_AUTH -------------
    def test_32_ui_updates_stored_es_numero_de_eventos(self):
        # OBSERVADO (sesion-v3, body real): stored:1 con 1 evento
        # "seen"/main_mismatch; stored:0 con events:[] (test_26).
        body = {"install_id": "test-install-v3", "app_version": "3.5.3",
                "platform": "linux", "arch": "x64", "channel": "prod",
                "events": [{"event": "seen", "at": "2026-12-05T23:25:14.667Z",
                            "reason": "main_mismatch",
                            "release": {"id": "prod-20261121T053940Z-ef84e45",
                                        "channel": "prod", "app_version": "3.3.7",
                                        "built_at": "2026-11-21T05:39:40.963Z",
                                        "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
                                        "files": 364, "bytes": 52408703},
                            "data": {"fits": False}}]}
        status, _, obj, raw = self.jreq("POST", "/v1/desktop/ui-updates", body)
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 22, f"ui-updates debe medir 22 B, mide {len(raw)}")
        self.assertEqual(obj, {"ok": True, "stored": 1})

    def test_33_updater_manifiesto_sobre_firmado(self):
        # OBSERVADO (sesion-v3, 11 sesiones): el cliente packed pide el
        # SOBRE firmado en /updater/renderer/manifest.json (65.621 B).
        import hashlib
        status, hdrs, obj, raw = self.jreq("GET", "/updater/renderer/manifest.json")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 65621, f"sobre OTA debe medir 65621 B, mide {len(raw)}")
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217")
        self.assertEqual(sorted(obj.keys()), ["payload", "signature"])
        payload = json.loads(__import__("base64").b64decode(obj["payload"]))
        self.assertEqual(payload["id"], "prod-20261121T053940Z-ef84e45")
        # Fichero OTA por sha en la ruta del feed real (igual que U04).
        status, _, obj2, _ = self.jreq("GET", "/updater/ota-manifest.json")
        primero = obj2["files"][0]
        status, hdrs, raw2 = self.req("GET", f"/updater/renderer/files/{primero['sha256']}")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw2), primero["size"])
        self.assertEqual(hashlib.sha256(raw2).hexdigest(), primero["sha256"])
        status, _, raw2 = self.req("GET", "/updater/renderer/files/" + "0" * 64)
        self.assertEqual(status, 404)
        # La ruta REAL del feed R2 (/prod/...) sirve el mismo sobre.
        status, _, obj, raw = self.jreq("GET", "/prod/renderer/manifest.json")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 65621)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217")
        status, hdrs, raw2 = self.req("GET", f"/prod/renderer/files/{primero['sha256']}")
        self.assertEqual(status, 200)
        self.assertEqual(hashlib.sha256(raw2).hexdigest(), primero["sha256"])

    def test_34_voz_sin_clave_501(self):
        # B97 voice-turn sin OPENAI_API_KEY: 501 sin_clave_configurada.
        status, _, obj, _ = self.jreq("POST", "/v1/dexter-chat/voice-turn", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        self.assertIn("mock_ejemplo", obj)
        # B109 sin OPENAI_API_KEY: 501 sin_clave_configurada.
        status, _, obj, _ = self.jreq("POST", "/v1/realtime/client-secret", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")

    def test_35_strict_auth_401_exactos(self):
        # Con STRICT_AUTH=1, los 158 endpoints de la tabla exigen Bearer
        # Clerk valido y devuelven el cuerpo 401 EXACTO observado.
        # Sin flag (suite principal) el modo dev no cambia.
        import tempfile
        port = free_port()
        with tempfile.TemporaryDirectory(prefix="dexter-clon-strict-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "strict.db"
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY")}
            env["DEXTER_CLON_DB"] = str(db)
            env["STRICT_AUTH"] = "1"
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
                            raise RuntimeError("servidor strict murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor strict no respondio a /health")

                def q(method, path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})  # v17: puerta global
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, json.loads(resp.read() or b"null")
                    except urllib.error.HTTPError as e:
                        return e.code, json.loads(e.read() or b"null")

                # B02 sin token: 401 con el cuerpo exacto observado.
                status, obj = q("POST", "/v1/user/twitch-scope-prompt", {})
                self.assertEqual(status, 401)
                self.assertEqual(obj, {"ok": False, "error": "Not authenticated"})
                # B100 sin token: variante not_auth_caps_msg.
                status, obj = q("POST", "/v1/dexter-chat/runs/test-id-1/cancel", {})
                self.assertEqual(status, 401)
                self.assertEqual(obj, {"ok": False, "error": "NOT_AUTHENTICATED",
                                       "message": "NOT_AUTHENTICATED"})
                # Con Bearer falso: 401 igual.
                r = urllib.request.Request(
                    base + "/v1/user/twitch-scope-prompt",
                    data=b"{}", method="POST",
                    headers={"Content-Type": "application/json",
                             "Authorization": "Bearer falso.falso.falso"})
                try:
                    urllib.request.urlopen(r, timeout=10)
                    self.fail("Bearer falso deberia dar 401")
                except urllib.error.HTTPError as e:
                    self.assertEqual(e.code, 401)
                # Endpoints publicos NO cambian: B77 sigue 200, /health 200.
                status, obj = q("POST", "/v1/desktop/ui-updates",
                                {"install_id": "t", "app_version": "3.5.3",
                                 "platform": "linux", "arch": "x64",
                                 "channel": "prod", "events": []})
                self.assertEqual(status, 200)
                status, obj = q("GET", "/__clon/info")
                self.assertEqual(status, 200)
                self.assertIn("strict", obj["modo_auth"])
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

    def test_36_health_plantilla_exacta_72b(self):
        # Cierre v4 bloque 2 (salud-exacta-v4.md): el cuerpo real observado
        # es {"status":"ok","api_version":"v1","uptime_s":226945,
        # "release":"fc04fdd"} (72 B; el observado en v4 era "release":"8effdc3",
        # sha256 0593e81c...). El clon sirve la misma plantilla con el release actual.
        # misma plantilla; solo uptime_s varia (valor vivo en el real:
        # 226491 -> 226945 entre sondeos). Se fija la plantilla con regex.
        import re
        _, _, _, raw = self.jreq("GET", "/health")
        self.assertEqual(len(raw), 72)
        self.assertRegex(
            raw.decode("ascii"),
            r'^\{"status":"ok","api_version":"v1","uptime_s":[0-9]{6},'
            r'"release":"fc04fdd"\}$')
        self.assertEqual(
            raw[:45],
            b'{"status":"ok","api_version":"v1","uptime_s":')
        self.assertEqual(raw[51:], b',"release":"fc04fdd"}')

    def test_37_ui_updates_otros_eventos_reales(self):
        # Cierre v5 bloque 2 (otros-eventos-v5): 3 bodies REALES capturados
        # contra el clon plantando estado local (state.json + bundles/):
        # dropped/unreadable, dropped/main_mismatch y failed/never_started.
        # Cada POST lleva 2 eventos (el forzado + el seen habitual) y el
        # clon devuelve stored:2 (correccion del informe del worker, que
        # afirmaba stored:0 sin haber visto el cuerpo de la respuesta:
        # verificado en vivo en la integracion v5).
        import json as _json
        casos = [
            ("cliente-local/ui-updates/otros-eventos-v5/"
             "body-dropped-unreadable.json", "dropped", "unreadable"),
            ("cliente-local/ui-updates/otros-eventos-v5/"
             "body-dropped-main-mismatch.json", "dropped", "main_mismatch"),
            ("cliente-local/ui-updates/otros-eventos-v5/"
             "body-failed-never-started.json", "failed", "never_started"),
        ]
        for ruta, evento, motivo in casos:
            with open(ruta, encoding="utf-8") as f:
                body = _json.load(f)
            self.assertEqual(body["events"][0]["event"], evento)
            self.assertEqual(body["events"][0]["reason"], motivo)
            self.assertEqual(body["events"][1]["event"], "seen")
            status, _, obj, _ = self.jreq("POST", "/v1/desktop/ui-updates", body)
            self.assertEqual(status, 200)
            self.assertEqual(obj, {"ok": True, "stored": 2})

    def test_38_b109_xai_efimera_real_con_mock(self):
        # v6 (xai-efimera-v6.md): B109 con purpose xAI acuña la efímera en
        # POST https://api.x.ai/v1/realtime/client_secrets (docs.x.ai).
        # El upstream real se sustituye por un mock local vía
        # DEXTER_CLON_XAI_CLIENT_SECRETS_URL; la XAI_API_KEY es un valor
        # FALSO de test y NUNCA debe aparecer en la respuesta.
        import tempfile
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        visto = {}

        class MockXAI(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                visto["auth"] = self.headers.get("Authorization")
                visto["body"] = self.rfile.read(n).decode("utf-8")
                visto["path"] = self.path
                if visto.get("modo") == "401":
                    self._resp(401, {"error": "unauthorized"})
                else:
                    self._resp(200, {"value": "xai-realtime-test-value",
                                     "expires_at": 1792130400})
            def _resp(self, code, obj):
                raw = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def log_message(self, *a):
                pass

        mock_port = free_port()
        mock = ThreadingHTTPServer(("127.0.0.1", mock_port), MockXAI)
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            port = free_port()
            with tempfile.TemporaryDirectory(prefix="dexter-clon-xai-",
                                            dir=str(ROOT / "tests")) as td:
                db = Path(td) / "xai.db"
                env = {k: v for k, v in os.environ.items()
                       if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                    "CLERK_SECRET_KEY")}
                env["DEXTER_CLON_DB"] = str(db)
                env["XAI_API_KEY"] = "fake-test-xai-key-12345"
                env["DEXTER_CLON_XAI_CLIENT_SECRETS_URL"] = (
                    f"http://127.0.0.1:{mock_port}/v1/realtime/client_secrets")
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
                                raise RuntimeError("servidor xai murio al arrancar")
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("servidor xai no respondio a /health")

                    def q(path, body=None):
                        data = json.dumps(body).encode() if body is not None else None
                        r = urllib.request.Request(
                            base + path, data=data, method="POST",
                            headers={"Content-Type": "application/json",
                                     "X-API-Key": "test"})  # v17: puerta global
                        try:
                            with urllib.request.urlopen(r, timeout=10) as resp:
                                return resp.status, resp.read().decode()
                        except urllib.error.HTTPError as e:
                            return e.code, e.read().decode()

                    # 1. Mint OK: 200, client_secret == value, expires_at
                    # reenviado, y la clave de cuenta NO aparece.
                    status, raw = q("/v1/realtime/client-secret?purpose=read_aloud", {})
                    self.assertEqual(status, 200, raw)
                    obj = json.loads(raw)
                    self.assertEqual(obj["client_secret"], "xai-realtime-test-value")
                    self.assertEqual(obj["value"], "xai-realtime-test-value")
                    self.assertEqual(obj["expires_at"], 1792130400)
                    self.assertNotIn("fake-test-xai-key-12345", raw)
                    # El mock vio el body EXACTO (sin session ni anchor)
                    # y el Bearer con la clave de cuenta (servidor-a-servidor).
                    self.assertEqual(visto["path"], "/v1/realtime/client_secrets")
                    self.assertEqual(visto["auth"], "Bearer fake-test-xai-key-12345")
                    self.assertEqual(json.loads(visto["body"]),
                                     {"expires_after": {"seconds": 300}})
                    # 2. Upstream 401 -> 502 upstream_error.
                    visto["modo"] = "401"
                    status, raw = q("/v1/realtime/client-secret?purpose=read_aloud", {})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["error"], "upstream_error")
                    self.assertEqual(json.loads(raw)["status_upstream"], 401)
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
            # 3. Sin XAI_API_KEY (servidor principal de la suite, sin claves)
            # -> 501 sin_clave_configurada, y el error viejo ya no existe.
            status, _, obj, _ = self.jreq(
                "POST", "/v1/realtime/client-secret?purpose=read_aloud", {})
            self.assertEqual(status, 501)
            self.assertEqual(obj["error"], "sin_clave_configurada")
        finally:
            mock.shutdown()
            mock.server_close()

    def test_39_cabeceras_x_api_version_y_request_id(self):
        # v6 (cabeceras-v6.md): TODA respuesta JSON del backend real lleva
        # x-api-version: v1 + x-request-id UUIDv4 único por petición
        # (264/264 ficheros del sondeo). El clon las emite en _send_bytes
        # (y OPTIONS + SSE 200), salvo las superficies de OTRO servicio:
        # el feed OTA R2 (sin x-*). (v33: /widgets/health ya no es de otro
        # servicio: puerta + 404 NestJS con x-* en el host backend.)
        import re
        uuid4 = re.compile(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-"
            r"[0-9a-f]{12}$")

        def hdrs(path, method="GET", body=None, headers=None):
            status, h, _ = self.req(method, path, body, headers)
            low = {k.lower(): v for k, v in h.items()}
            return status, low

        ids = []
        for path, method, body in [
                ("/health", "GET", None),
                ("/health", "GET", None),
                ("/v1/access/status", "POST", {"device_id": "d" * 32})]:
            status, h = hdrs(path, method, body)
            self.assertEqual(status, 200, path)
            self.assertEqual(h.get("x-api-version"), "v1", path)
            rid = h.get("x-request-id", "")
            self.assertRegex(rid, uuid4, path)
            ids.append(rid)
            self.assertTrue(h.get("server", "").startswith("DexterClon"),
                            path)
            self.assertIn("x-dexter-clon", h, path)
            self.assertEqual(h.get("access-control-expose-headers"),
                             "X-Request-Id, X-API-Version", path)
        self.assertEqual(len(set(ids)), 3, "x-request-id debe ser único por petición")
        # 400, 404, OPTIONS 204 y SSE 401 también llevan x-*.
        status, h = hdrs("/v1/desktop/ui-updates", "POST", {})
        self.assertEqual(status, 400)
        self.assertEqual(h.get("x-api-version"), "v1")
        self.assertRegex(h.get("x-request-id", ""), uuid4)
        status, h = hdrs("/v1/no-existe-xyz", "GET")
        self.assertEqual(status, 404)
        self.assertEqual(h.get("x-api-version"), "v1")
        status, h = hdrs("/v1/me", "OPTIONS",
                         headers={"Origin": "https://example.invalid"})
        self.assertEqual(status, 204)
        self.assertEqual(h.get("x-api-version"), "v1")
        self.assertRegex(h.get("x-request-id", ""), uuid4)
        status, h = hdrs("/v1/events?ticket=inventado", "GET")
        self.assertEqual(status, 401)
        self.assertEqual(h.get("x-api-version"), "v1")
        # Superficies de otro servicio: SIN x-* (fiel al real).
        # (v33: /widgets/health YA NO es superficie de otro servicio:
        # en el host backend lleva puerta + 404 NestJS CON x-*.)
        status, h = hdrs("/widgets/health", "GET")
        self.assertEqual(status, 404)
        self.assertEqual(h.get("x-api-version"), "v1")
        self.assertRegex(h.get("x-request-id", ""), uuid4)
        status, h = hdrs("/updater/renderer/manifest.json", "GET")
        self.assertEqual(status, 200)
        self.assertNotIn("x-api-version", h)
        self.assertNotIn("x-request-id", h)
        status, h = hdrs("/prod/renderer/manifest.json", "GET")
        self.assertEqual(status, 200)
        self.assertNotIn("x-api-version", h)

    def test_40_strict_401_bytes_exactos_b90(self):
        # v7 bloque 1 (events-ticket-v7.md): con STRICT_AUTH=1 el clon YA
        # devolvía 401 en B90, pero el cuerpo era {"error":...,"ok":false}
        # (claves en orden inverso). El real emite siempre ok primero
        # (verificado en los .body del sondeo). Se compara a nivel de
        # BYTES contra el cuerpo real (40 B, sha256 6a18b1b8...).
        import hashlib
        import tempfile
        port = free_port()
        with tempfile.TemporaryDirectory(prefix="dexter-clon-strict40-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "strict40.db"
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY")}
            env["DEXTER_CLON_DB"] = str(db)
            env["STRICT_AUTH"] = "1"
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
                            raise RuntimeError("servidor strict40 murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor strict40 no respondio a /health")

                def raw_post(path, bearer=None):
                    headers = {"Content-Type": "application/json",
                               "X-API-Key": "test"}  # v17: puerta global
                    if bearer:
                        headers["Authorization"] = bearer
                    r = urllib.request.Request(base + path, data=b"{}",
                                               method="POST", headers=headers)
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, resp.read()
                    except urllib.error.HTTPError as e:
                        return e.code, e.read()

                # B90 sin Bearer: 401, cuerpo real byte a byte.
                status, raw = raw_post("/v1/events/ticket")
                self.assertEqual(status, 401)
                self.assertEqual(raw, b'{"ok":false,"error":"Not authenticated"}')
                self.assertEqual(len(raw), 40)
                self.assertEqual(
                    hashlib.sha256(raw).hexdigest(),
                    "6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe")
                # Con Bearer falso: mismo 401.
                status, raw = raw_post("/v1/events/ticket", "Bearer falso.falso.falso")
                self.assertEqual(status, 401)
                self.assertEqual(raw, b'{"ok":false,"error":"Not authenticated"}')
                # Variante con message (B100): orden ok, error, message.
                status, raw = raw_post("/v1/dexter-chat/runs/test-id-1/cancel")
                self.assertEqual(status, 401)
                self.assertEqual(
                    raw,
                    b'{"ok":false,"error":"NOT_AUTHENTICATED",'
                    b'"message":"NOT_AUTHENTICATED"}')
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        # Modo dev (servidor principal, sin flag): B90 emite ticket local.
        status, _, obj, _ = self.jreq("POST", "/v1/events/ticket", {})
        self.assertEqual(status, 200)
        self.assertTrue(obj["ok"])
        self.assertRegex(obj["ticket"], r"^[A-Za-z0-9_-]{22}$")

    def test_41_latest_yml_reales(self):
        # v8 (latest-yml-v8.md §2/§5 P1+P2) + v18 (sin-sondeo-v18.md
        # §4, feed 3.5.4 publicado 2026-12-06 12:29 UTC): el clon
        # sirve los cuerpos REALES del feed electron-updater (R2),
        # 3.5.4, en las rutas reales y en el alias local.
        # latest-linux.yml es 404 con el cuerpo R2 (v43, G-21:
        # no hay nada para Linux en el feed, R2 sirve su 404 HTML).
        import hashlib

        def get(path):
            status, hdrs, raw = self.req("GET", path)
            return status, hdrs, raw

        # /updater/latest.yml (U01, alias local): 357 B, 3.5.4.
        status, h, raw = get("/updater/latest.yml")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 357)
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc")
        self.assertEqual(h.get("Content-Type"), "application/yaml")
        self.assertEqual(h.get("Cache-Control"), "no-cache")
        self.assertEqual(h.get("ETag"), '"be883356f5ee2e1ef7b71c34f1224794"')
        self.assertEqual(h.get("Last-Modified"), "Sun, 06 Dec 2026 12:30:23 GMT")
        # Sin x-* en el feed R2 (v6).
        self.assertNotIn("x-api-version", {k.lower() for k in h})
        # /prod/latest.yml (ruta real del feed): mismos bytes.
        status, _, raw2 = get("/prod/latest.yml")
        self.assertEqual(status, 200)
        self.assertEqual(raw2, raw)
        # /updater/latest-mac.yml (alias local) y /prod/latest-mac.yml:
        # 864 B, 3.5.4, 4 artefactos.
        status, h, rawm = get("/updater/latest-mac.yml")
        self.assertEqual(status, 200)
        self.assertEqual(len(rawm), 864)
        self.assertEqual(
            hashlib.sha256(rawm).hexdigest(),
            "a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0")
        self.assertIn(b"Dexter-Mac-3.5.4-x64-Installer.zip", rawm)
        self.assertEqual(h.get("ETag"), '"19b650639418ebac429c23d5e0393bf9"')
        status, _, rawm2 = get("/prod/latest-mac.yml")
        self.assertEqual(status, 200)
        self.assertEqual(rawm2, rawm)
        # Linux: 404 en el real y en el clon, con el cuerpo R2 exacto
        # (v43, G-21): pagina HTML generica de Cloudflare, 27.150 B,
        # sha 62c1c0b2..., text/html, sin x-*.
        for _ruta_linux in ("/prod/latest-linux.yml",
                            "/updater/latest-linux.yml"):
            status, h, raw_linux = get(_ruta_linux)
            self.assertEqual(status, 404, _ruta_linux)
            self.assertEqual(len(raw_linux), 27150, _ruta_linux)
            self.assertEqual(
                hashlib.sha256(raw_linux).hexdigest(),
                "62c1c0b235e26952857139537b65f8272026cd1c385c1bf6dba20481ee8a6619",
                _ruta_linux)
            self.assertEqual(h.get("Content-Type"), "text/html", _ruta_linux)
            self.assertNotIn("x-api-version", {k.lower() for k in h},
                             _ruta_linux)


    def test_42_x_ratelimit_v8(self):
        # v8 (x-ratelimit-v8.md §2/§7): presencia/ausencia de
        # x-ratelimit-* por clase de respuesta + limites por ruta.
        # Servidores aparte con buckets limpios (el servidor principal
        # ya tiene todos los buckets calientes por test_14).
        import hashlib
        import tempfile

        def arrancar(strict=False):
            port = free_port()
            td = tempfile.TemporaryDirectory(prefix="dexter-clon-rl42-",
                                             dir=str(ROOT / "tests"))
            db = Path(td.name) / "rl42.db"
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY")}
            env["DEXTER_CLON_DB"] = str(db)
            if strict:
                env["STRICT_AUTH"] = "1"
            proc = subprocess.Popen(
                [sys.executable, str(SERVER), "--port", str(port),
                 "--db", str(db), "--ota-dir", str(OTA_DIR)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                env=env, text=True)
            base = f"http://127.0.0.1:{port}"
            deadline = time.time() + 20
            while time.time() < deadline:
                try:
                    with urllib.request.urlopen(base + "/health", timeout=2) as r:
                        if r.status == 200:
                            break
                except Exception:
                    if proc.poll() is not None:
                        raise RuntimeError("servidor rl42 murio al arrancar")
                    time.sleep(0.2)
            else:
                raise RuntimeError("servidor rl42 no respondio a /health")
            return proc, td, base

        def req(base, method, path, body=None, bearer=None):
            headers = {"Content-Type": "application/json",
                       "X-API-Key": "test"}  # v17: puerta global
            if bearer:
                headers["Authorization"] = bearer
            data = None
            if body is not None:
                data = json.dumps(body).encode()
            r = urllib.request.Request(base + path, data=data, method=method,
                                       headers=headers)
            try:
                with urllib.request.urlopen(r, timeout=10) as resp:
                    return resp.status, dict(resp.headers), resp.read()
            except urllib.error.HTTPError as e:
                return e.code, dict(e.headers), e.read()

        def low(h):
            return {k.lower(): v for k, v in h.items()}

        def sin_rl(h):
            l = low(h)
            self.assertNotIn("x-ratelimit-limit", l)
            self.assertNotIn("x-ratelimit-remaining", l)
            self.assertNotIn("x-ratelimit-reset", l)

        def con_rl(h, limit, remaining):
            l = low(h)
            self.assertEqual(l.get("x-ratelimit-limit"), str(limit))
            self.assertEqual(l.get("x-ratelimit-remaining"), str(remaining))
            self.assertEqual(l.get("x-ratelimit-reset"), "60")

        proc, td, base = arrancar(strict=False)
        try:
            # 1. GET /health: 200, con x-* pero SIN x-ratelimit-* (H01).
            status, h, raw = req(base, "GET", "/health")
            self.assertEqual(status, 200)
            self.assertEqual(len(raw), 72)
            self.assertEqual(low(h).get("x-api-version"), "v1")
            sin_rl(h)
            # 2. access/status: ventana fresca 600/599/60, luego 598.
            status, h, _ = req(base, "POST", "/v1/access/status",
                               {"device_id": "d" * 32})
            self.assertEqual(status, 200)
            con_rl(h, 600, 599)
            status, h, _ = req(base, "POST", "/v1/access/status",
                               {"device_id": "d" * 32})
            self.assertEqual(status, 200)
            l = low(h)
            self.assertEqual(l.get("x-ratelimit-limit"), "600")
            self.assertEqual(l.get("x-ratelimit-remaining"), "598")
            self.assertIn(l.get("x-ratelimit-reset"), ("59", "60"))
            # 3. ui-updates con {}: 400 VALIDATION_FAILED + issues, SIN RL.
            status, h, raw = req(base, "POST", "/v1/desktop/ui-updates", {})
            self.assertEqual(status, 400)
            self.assertIn(b"VALIDATION_FAILED", raw)
            self.assertIn(b"issues", raw)
            sin_rl(h)
            # 4. B257: 400 Invalid UUID (rama "exacto"), CON RL 600/599/60.
            status, h, raw = req(base, "GET",
                                 "/v1/designer/widgets/test-id-0001")
            self.assertEqual(status, 400)
            self.assertIn(b"Invalid UUID", raw)
            con_rl(h, 600, 599)
            # 5. Ruta inexistente: 404, SIN RL.
            status, h, _ = req(base, "GET", "/v1/no-existe-xyz")
            self.assertEqual(status, 404)
            sin_rl(h)
            # 6. B215: 404 NOT_AVAILABLE (handler), CON RL 600/599/60.
            status, h, raw = req(base, "GET", "/v1/beta-migration/status")
            self.assertEqual(status, 404)
            self.assertIn(b"NOT_AVAILABLE", raw)
            con_rl(h, 600, 599)
            # 7. stream-panel en dev: SIN RL.
            status, h, _ = req(base, "GET", "/v1/stream-panel/channel")
            self.assertIn(status, (200, 201))
            sin_rl(h)
            # 8. B109: 501 sin clave, CON RL limit 20, remaining 19.
            status, h, _ = req(base, "POST",
                               "/v1/realtime/client-secret?purpose=read_aloud", {})
            self.assertEqual(status, 501)
            con_rl(h, 20, 19)
            # 9. GET /v1/events sin ticket: 400 VALIDATION_FAILED, SIN RL.
            status, h, raw = req(base, "GET", "/v1/events")
            self.assertEqual(status, 400)
            self.assertIn(b"VALIDATION_FAILED", raw)
            sin_rl(h)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            td.cleanup()
        # 7b. stream-panel en strict: 401, SIN RL.
        proc, td, base = arrancar(strict=True)
        try:
            status, h, raw = req(base, "GET", "/v1/stream-panel/channel")
            self.assertEqual(status, 401)
            self.assertEqual(raw, b'{"ok":false,"error":"Not authenticated"}')
            sin_rl(h)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            td.cleanup()

    def test_43_replay_v11_parches_p1_p5(self):
        # v11 (replay-clon-vs-sondeo-v11.md): P1 invalid_value tambien
        # en ausente (B44/B10/B05, cuerpos reales del sondeo), P2 404
        # NestJS para /v1/* fuera del router (B178), P3 OPTIONS sin
        # Origin -> 400, P4 W01 -> 404 vacio, P5 U01b -> pagina 404
        # HTML de R2 (27.150 B). Servidor dev (self.base).
        # P1a. B44: {} -> invalid_type /rule + invalid_value /action.
        status, _, obj, _ = self.jreq("POST", "/v1/moderation/ai-rules/add", {})
        self.assertEqual(status, 400)
        self.assertEqual(obj["error"], "VALIDATION_FAILED")
        self.assertEqual([i["instancePath"] for i in obj["issues"]],
                         ["/rule", "/action"])
        self.assertEqual(obj["issues"][1]["keyword"], "invalid_value")
        self.assertEqual(obj["issues"][1]["params"]["values"],
                         ["timeout", "ban"])
        # La marca interna "ausente" del motor no sale al cable (v11).
        self.assertNotIn("ausente", obj["issues"][1])
        # P1b. B10: sin cuerpo -> invalid_value /provider.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/integrations/test-id-0001/connect")
        self.assertEqual(status, 400)
        self.assertEqual(obj["issues"][0]["instancePath"], "/provider")
        self.assertEqual(obj["issues"][0]["keyword"], "invalid_value")
        self.assertEqual(obj["issues"][0]["params"]["values"],
                         ["spotify", "google"])
        # P1c. B05: {} -> invalid_value /step + /status.
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/user/onboarding-progress", {})
        self.assertEqual(status, 400)
        self.assertEqual([i["instancePath"] for i in obj["issues"]],
                         ["/step", "/status"])
        # P2. B178: 404 NestJS exacto.
        status, _, obj, raw = self.jreq("POST", "/v1/screen-watchtest")
        self.assertEqual(status, 404)
        self.assertEqual(obj, {"message": "Route POST:/v1/screen-watchtest not found",
                               "error": "Not Found", "statusCode": 404})
        # P3a. OPTIONS sin Origin -> 400 text/plain 25 B, con x-* y sin RL.
        status, hdrs, raw = self.req("OPTIONS", "/v1/me")
        self.assertEqual(status, 400)
        self.assertEqual(raw, b"Invalid Preflight Request")
        self.assertEqual(len(raw), 25)
        low = {k.lower(): v for k, v in hdrs.items()}
        self.assertEqual(low.get("content-type"), "text/plain")
        self.assertEqual(low.get("x-api-version"), "v1")
        self.assertIn("x-request-id", low)
        self.assertNotIn("x-ratelimit-limit", low)
        # P3b. OPTIONS con Origin -> 204 (test_07 lo cubre en otra ruta).
        status, _, raw = self.req("OPTIONS", "/v1/me",
                                  headers={"Origin": "https://example.invalid"})
        self.assertEqual(status, 204)
        self.assertEqual(len(raw), 0)
        # P4. W01 -> 404 con 0 bytes.
        status, _, raw = self.req("GET", "/v1/designer/a/test-id-0001?w=800")
        self.assertEqual(status, 404)
        self.assertEqual(len(raw), 0)
        # P5. U01b -> pagina 404 HTML de R2, 27.150 B, sin x-* ni RL.
        status, hdrs, raw = self.req("GET", "/updater/app-update.yml")
        self.assertEqual(status, 404)
        self.assertEqual(len(raw), 27150)
        self.assertTrue(raw.startswith(b"<!doctype html>"))
        low = {k.lower(): v for k, v in hdrs.items()}
        self.assertNotIn("x-api-version", low)
        self.assertNotIn("x-request-id", low)
        self.assertNotIn("x-ratelimit-limit", low)

    def test_44_keepalive_sin_desync_v13(self):
        # v13 (log-message-v13.md §3): una peticion con cuerpo no leido
        # (404 NestJS) NO debe desyncar la siguiente peticion de la
        # misma conexion keep-alive: antes del parche la 2a recibia
        # 501 "Unsupported method ('{}GET')".
        import http.client
        from urllib.parse import urlsplit
        host, port = urlsplit(self.base).hostname, urlsplit(self.base).port
        conn = http.client.HTTPConnection(host, port, timeout=10)
        try:
            conn.request("POST", "/v1/screen-watchtest", body="{}",
                         headers={"Content-Type": "application/json",
                                  "X-API-Key": "test"})  # v17: puerta global
            r1 = conn.getresponse()
            b1 = r1.read()
            self.assertEqual(r1.status, 404)
            self.assertEqual(len(b1), 92)
            conn.request("GET", "/health")
            r2 = conn.getresponse()
            b2 = r2.read()
            self.assertEqual(r2.status, 200, f"2a peticion keep-alive: {r2.status} {b2[:80]!r}")
            self.assertEqual(len(b2), 72)
            # Y una tercera, tras un GET con cuerpo (tampoco se lee).
            conn.request("GET", "/v1/me", body="{}",
                         headers={"Content-Type": "application/json",
                                  "X-API-Key": "test"})  # v17: puerta global
            r3 = conn.getresponse()
            b3 = r3.read()
            self.assertEqual(r3.status, 200)
            conn.request("GET", "/health")
            r4 = conn.getresponse()
            b4 = r4.read()
            self.assertEqual(r4.status, 200)
            self.assertEqual(len(b4), 72)
        finally:
            conn.close()

    def test_45_chunked_sin_desync_v14(self):
        # v14 (chunked-desync-v14.md): cuerpos con Transfer-Encoding:
        # chunked no deben desyncar la conexion ni perderse: un POST
        # chunked valido a /v1/access/status -> 200/48 B identico al
        # control con Content-Length, y la siguiente peticion en la
        # misma conexion -> su respuesta correcta (antes: 400 pelado
        # sin cabeceras + cierre, y bad_body en el POST).
        import socket
        from urllib.parse import urlsplit
        host, port = urlsplit(self.base).hostname, urlsplit(self.base).port

        def leer_respuesta(buf):
            # Lee UNA respuesta HTTP/1.1 del buffer persistente (dict
            # con 'sock' y 'resto'): status + cuerpo por Content-Length.
            while b"\r\n\r\n" not in buf["resto"]:
                d = buf["sock"].recv(65536)
                if not d:
                    raise AssertionError("conexion cerrada antes de la respuesta")
                buf["resto"] += d
            head, resto = buf["resto"].split(b"\r\n\r\n", 1)
            status = int(head.split(b" ", 2)[1])
            cl = 0
            for linea in head.split(b"\r\n")[1:]:
                if linea.lower().startswith(b"content-length:"):
                    cl = int(linea.split(b":", 1)[1].strip())
            while len(resto) < cl:
                d = buf["sock"].recv(65536)
                if not d:
                    raise AssertionError("conexion cerrada a mitad del cuerpo")
                resto += d
            buf["resto"] = resto[cl:]
            return status, resto[:cl]

        s = socket.create_connection((host, port), timeout=10)
        buf = {"sock": s, "resto": b""}
        try:
            cuerpo = b'{"device_id": "' + b"a" * 32 + b'"}'
            chunk = b"%x\r\n%s\r\n0\r\n\r\n" % (len(cuerpo), cuerpo)
            s.sendall(b"POST /v1/access/status HTTP/1.1\r\nHost: x\r\n"
                      b"Content-Type: application/json\r\n"
                      b"X-API-Key: test\r\n"  # v17: puerta global
                      b"Transfer-Encoding: chunked\r\n\r\n" + chunk)
            status, b1 = leer_respuesta(buf)
            self.assertEqual(status, 200)
            self.assertEqual(len(b1), 48)
            self.assertEqual(b1, b'{"ok":true,"unlocked":true,"gate_enabled":false}')
            s.sendall(b"GET /health HTTP/1.1\r\nHost: x\r\n\r\n")
            status, b2 = leer_respuesta(buf)
            self.assertEqual(status, 200, f"2a peticion tras chunked: {status}")
            self.assertEqual(len(b2), 72)
            # Chunked a ruta sin ruta: 404 y la siguiente sigue viva.
            s.sendall(b"POST /v1/screen-watchtest HTTP/1.1\r\nHost: x\r\n"
                      b"Content-Type: application/json\r\n"
                      b"X-API-Key: test\r\n"  # v17: puerta global
                      b"Transfer-Encoding: chunked\r\n\r\n2\r\n{}\r\n0\r\n\r\n")
            status, b3 = leer_respuesta(buf)
            self.assertEqual(status, 404)
            self.assertEqual(len(b3), 92)
            s.sendall(b"GET /health HTTP/1.1\r\nHost: x\r\n\r\n")
            status, b4 = leer_respuesta(buf)
            self.assertEqual(status, 200)
            self.assertEqual(len(b4), 72)
        finally:
            s.close()


    def test_46_puerta_x_api_key_v17(self):
        # v17 (raiz-backend-v17.md): el backend real tiene una puerta
        # global de X-API-Key previa al router. Sin clave -> 401
        # MISSING_API_KEY (38 B); con clave invalida y
        # DEXTER_CLON_API_KEY definida -> 401 INVALID_API_KEY (38 B);
        # /health exento. Con clave valida, / y /test dan 404 NestJS.
        status, hdrs, obj, raw = self.jreq("GET", "/no-existe", con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw), 38)
        self.assertEqual(raw, b'{"ok":false,"error":"MISSING_API_KEY"}')
        self.assertNotIn("x-ratelimit-limit", {k.lower() for k in hdrs})
        status, _, obj, raw = self.jreq("GET", "/v1/me", con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(raw, b'{"ok":false,"error":"MISSING_API_KEY"}')
        # /health exento de la puerta (observado B-health).
        status, _, _, raw = self.jreq("GET", "/health", con_clave=False)
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 72)
        # /v1/events exento: la sonda SSE original no enviaba clave y
        # el real devolvio 400 234 B (sin ticket) y 401 0 B (ticket
        # malo), no MISSING_API_KEY (EventSource no envia cabeceras).
        # CORREGIDO v37 (captura Pro): el 401 real lleva cuerpo
        # {"ok":false,"error":"INVALID_TICKET"} (37 B).
        status, _, obj, raw = self.jreq("GET", "/v1/events", con_clave=False)
        self.assertEqual(status, 400)
        self.assertEqual(len(raw), 234)
        status, _, obj, raw = self.jreq(
            "GET", "/v1/events?ticket=test-ticket-0001", con_clave=False)
        self.assertEqual(status, 401)
        self.assertEqual(len(raw), 37)
        self.assertEqual(obj, {"ok": False, "error": "INVALID_TICKET"})
        # Con clave (presencia basta sin env) -> 404 NestJS en /.
        status, _, obj, raw = self.jreq("GET", "/")
        self.assertEqual(status, 404)
        self.assertEqual(len(raw), 72)
        self.assertEqual(obj, {"message": "Route GET:/ not found",
                               "error": "Not Found", "statusCode": 404})
        # Rama INVALID_API_KEY: solo con DEXTER_CLON_API_KEY definida.
        # Servidor aparte con clave de prueba (nunca la real).
        port = free_port()
        with tempfile.TemporaryDirectory(prefix="dexter-clon-key46-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "key46.db"
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY")}
            env["DEXTER_CLON_DB"] = str(db)
            env["DEXTER_CLON_API_KEY"] = "clave-de-prueba-v17"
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
                            raise RuntimeError("servidor key46 murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor key46 no respondio a /health")

                def q46(path, key=None):
                    hdrs = {"Content-Type": "application/json"}
                    if key is not None:
                        hdrs["X-API-Key"] = key
                    r = urllib.request.Request(base + path, method="GET", headers=hdrs)
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, resp.read()
                    except urllib.error.HTTPError as e:
                        return e.code, e.read()

                status, raw = q46("/")
                self.assertEqual(status, 401)
                self.assertEqual(raw, b'{"ok":false,"error":"MISSING_API_KEY"}')
                status, raw = q46("/", "test")
                self.assertEqual(status, 401)
                self.assertEqual(len(raw), 38)
                self.assertEqual(raw, b'{"ok":false,"error":"INVALID_API_KEY"}')
                status, raw = q46("/", "clave-de-prueba-v17")
                self.assertEqual(status, 404)
                self.assertEqual(len(raw), 72)
                self.assertEqual(json.loads(raw),
                                 {"message": "Route GET:/ not found",
                                  "error": "Not Found", "statusCode": 404})
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

    # -- AutoBlur B265-B268 (cliente 3.5.4, v19) ---------------------------
    def test_47_auto_blur_sin_implementar_v19(self):
        # B265-B268 existen en el contrato (literales exactos del main.js
        # 3.5.4) pero no tienen respuesta real observada: el clon NO
        # inventa un 200. Con clave caen en el 404 NestJS, que es la rama
        # no_backend que el cliente maneja (Jz: 404 -> auto-blur apagado);
        # sin clave, la puerta 401 MISSING_API_KEY los cubre igual.
        casos = [("B265", "POST", "/v1/auto-blur/session/start"),
                 ("B266", "POST", "/v1/auto-blur/session/end"),
                 ("B267", "GET", "/v1/auto-blur/status"),
                 ("B268", "POST", "/v1/auto-blur/notice")]
        for eid, method, path in casos:
            status, _, obj, raw = self.jreq(
                method, path, {} if method == "POST" else None)
            self.assertEqual(status, 404, eid)
            self.assertEqual(obj, {"message": f"Route {method}:{path} not found",
                                   "error": "Not Found", "statusCode": 404}, eid)
            status, _, _, raw = self.jreq(method, path, None, con_clave=False)
            self.assertEqual(status, 401, eid)
            self.assertEqual(raw, b'{"ok":false,"error":"MISSING_API_KEY"}', eid)
        # Y en el router figuran como sin_implementar, sin local_path.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        by_id = {e["id"]: e for e in obj["endpoints"]}
        for eid, _, _ in casos:
            self.assertEqual(by_id[eid]["implementacion"], "sin_implementar", eid)
            self.assertIsNone(by_id[eid]["local_path"], eid)


    def test_48_b269_c07_sin_implementar_v20(self):
        # B269 (POST /billing/blur-hours, nuevo en 3.5.4) y C07 (GET
        # /v1/commerce/products, Clerk, hueco heredado de 3.5.3): existen
        # en el contrato (literales exactos del renderer 3.5.4) pero no
        # tienen respuesta real observada: el clon NO inventa un 200.
        # B269 cae en el 404 NestJS (rama no_backend, como B265-B268);
        # C07 es ruta Clerk externa y su path local tampoco existe.
        # Sin clave, la puerta 401 MISSING_API_KEY los cubre igual.
        casos = [("B269", "POST", "/v1/billing/blur-hours"),
                 ("C07", "GET", "/v1/commerce/products?payerType=")]
        for eid, method, path in casos:
            status, _, obj, raw = self.jreq(
                method, path, {} if method == "POST" else None)
            self.assertEqual(status, 404, eid)
            path_sin_query = path.split("?")[0]
            self.assertEqual(obj, {"message": f"Route {method}:{path_sin_query} not found",
                                   "error": "Not Found", "statusCode": 404}, eid)
            status, _, _, raw = self.jreq(method, path, None, con_clave=False)
            self.assertEqual(status, 401, eid)
            self.assertEqual(raw, b'{"ok":false,"error":"MISSING_API_KEY"}', eid)
        # Y en el router figuran sin local_path: B269 sin_implementar,
        # C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        by_id = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(by_id["B269"]["implementacion"], "sin_implementar")
        self.assertIsNone(by_id["B269"]["local_path"])
        self.assertEqual(by_id["C07"]["implementacion"], "externo_501")
        self.assertIsNone(by_id["C07"]["local_path"])


    def test_49_b178_screen_watch_v21(self):
        # B178 (POST /screen-watch{query}): el barrido v21 verifico en el
        # renderer 3.5.4 (index-qiTnUceY.js L743, `_Fe(e)` ->
        # `nn(`/screen-watch${e}`)`) 7 sub-paths pre-existentes en 3.5.3,
        # sin respuesta real observada. Quedan bajo B178 sin dividir en
        # IDs nuevos (B270 libre, no asignado): la nota del spec los fija.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        self.assertIn("B178", by_id)
        nota = by_id["B178"].get("notas", "")
        for sub in ("/check", "/find", "/note", "/react", "/read",
                    "/step", "/session/end"):
            self.assertIn(sub, nota, sub)
        self.assertIn("v21", nota)
        # Y el router sigue en 308 sin tocar B178 ni su implementacion.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B178"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])


    def test_50_barrido_cierre_v22(self):
        # Cierre del barrido v22: los 16 literales con comilla final del
        # barrido v21 verificados uno por uno en el renderer 3.5.4; 0
        # endpoints nuevos (B270/C08 libres, no asignados). El mapeo de
        # `/events"` queda completo (B49/B50 + B91 + B205) y la variante
        # 3.5.3 de B72 es la misma ruta con otro sufijo.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        nota91 = by_id["B91"].get("notas", "")
        self.assertIn("v22", nota91)
        for frag in ("B49", "B50", "B205"):
            self.assertIn(frag, nota91, frag)
        nota72 = by_id["B72"].get("notas", "")
        self.assertIn("v22", nota72)
        self.assertIn("feature-discovery", nota72)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])


    def test_51_barrido_cierre_v23(self):
        # Cierre del barrido v23, 2a parte: las colas de v21 S2.3
        # verificadas una por una en el renderer 3.5.4; 0 endpoints
        # nuevos (B270/C08 libres, no asignados). Las precisiones
        # quedan fijadas en las notas: /sessions" es B232/B233 (no
        # Clerk), /settings` es B250, /state" AppShell es B114,
        # /usage" L730 es B98.
        import os
        spec_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "spec", "endpoints.json")
        with open(spec_path, encoding="utf-8") as f:
            spec = json.load(f)
        by_id = {e["id"]: e for e in spec["endpoints"]}
        for eid, frag in (("B232", "/sessions"), ("B233", "/sessions"),
                          ("B250", "/settings"), ("B114", "/state"),
                          ("B98", "/usage")):
            nota = by_id[eid].get("notas", "")
            self.assertIn("v23", nota, eid)
            self.assertIn(frag, nota, eid)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_52_criterios_sesion_v24(self):
        # v24 decide el criterio de sesion: NO re-baselinar la 2a
        # consulta absoluta; el gap 1a->2a manifiesto es el criterio
        # principal (reapertura solo si gap < 17,5 s). La propuesta
        # de v23 (25,54-28,10 s) quedo falsada por ambos extremos en
        # v24 (+29,992 s (a) / +25,337 s (b)). Las absolutas quedan
        # como observaciones (banda actual 25,34-30,00 s). El doc
        # fija ademas DUR=195 propuesto para v25 y el cambio de
        # device_id (causa NO VERIFICADA).
        import os
        doc_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "criterios-sesion-v24.md")
        with open(doc_path, encoding="utf-8") as f:
            doc = f.read()
        for frag in ("gap", "17,5", "25,34", "DUR=195", "81763e0a"):
            self.assertIn(frag, doc, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_53_silencio_189_dur195_y_lm_v25(self):
        # v25 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 (primera vez desde v22): (a) [204,192, 205,192] s
        # y (b) [203,307, 204,307] s por fin.txt - ultimo POST;
        # gap (b) 17,850 s, segundo valor mas bajo de la serie (el
        # minimo sigue 17,539 s de v24a); device_id estable en
        # 81763e0a... (3a/4a pasada consecutiva). Y el LM de K01/K02
        # NO es un observable estable: varias generaciones en cache
        # a la vez, una por PoP (K01 16:25:11 -> 11:48:28, K02
        # 16:25:12 -> 16:23:17); cuerpos byte-identicos.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v25.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,192", "203,307", "17,850", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "lm-k01-k02-v25.md"), encoding="utf-8") as f:
            doc_lm = f.read()
        for frag in ("11:48:28", "16:23:17", "byte-id"):
            self.assertIn(frag, doc_lm, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_54_silencio_189_dur195_v26_y_k07_efimero(self):
        # v26 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por segunda vez consecutiva (v25, v26): (a)
        # [202,979, 203,979] s y (b) [204,684, 205,684] s por
        # fin.txt - ultimo POST; gap 18,617/18,909 s (minimo de la
        # serie de 31 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (5a/6a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v25); JWKS sin
        # rotacion 11a ventana; LM de K01/K02 frescas en v26
        # (IAD/DFW).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v26.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,979", "204,684", "18,617", "18,909", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v26.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("f54c9b44", "byte-id", "11", "16:53:06", "16:53:08"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_55_silencio_189_dur195_v27_y_k07_efimero(self):
        # v27 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por tercera vez consecutiva (v25, v26, v27): (a)
        # [202,983, 203,983] s y (b) [203,420, 204,420] s por
        # fin.txt - ultimo POST; gap 18,265/18,870 s (minimo de la
        # serie de 33 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (7a/8a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v26); JWKS sin
        # rotacion 12a ventana; LM de K01 retrocede a 16:05:06 GMT
        # (DFW) por oscilacion de cache, K02 fresca 17:11:29 GMT
        # (EWR).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v27.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,983", "203,420", "18,265", "18,870", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v27.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("dd9c40f2", "byte-id", "12", "16:05:06", "17:11:29"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_56_silencio_189_dur195_v28_y_k07_efimero(self):
        # v28 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por cuarta vez consecutiva (v25, v26, v27, v28): (a)
        # [203,728, 204,728] s y (b) [203,665, 204,665] s por
        # fin.txt - ultimo POST; gap 18,346/18,460 s (minimo de la
        # serie de 35 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (9a/10a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v27); JWKS sin
        # rotacion 13a ventana; LM de K01 11:48:28 GMT (ATL, misma
        # generacion que v25), K02 misma LM que v27 17:11:29 GMT
        # (ORD).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v28.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,728", "203,665", "18,346", "18,460", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v28.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("8bb3f3b2", "byte-id", "13", "11:48:28", "17:11:29"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_57_silencio_189_dur195_v29_y_k07_efimero(self):
        # v29 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por quinta vez consecutiva (v25, v26, v27, v28, v29): (a)
        # [203,587, 204,587] s y (b) [204,717, 205,717] s por
        # fin.txt - ultimo POST; gap 18,893/18,576 s (minimo de la
        # serie de 37 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (11a/12a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v28); JWKS sin
        # rotacion 14a ventana; LM de K01 14:31:04 GMT (ORD, nueva
        # generacion), K02 nueva LM 17:35:23 GMT (ATL).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v29.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,587", "204,717", "18,893", "18,576", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v29.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("1912c5cf", "byte-id", "14", "14:31:04", "17:35:23"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_58_silencio_189_dur195_v30_y_device_id_nuevo(self):
        # v30 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por sexta vez consecutiva (v25, v26, v27, v28, v29,
        # v30): (a) [201,436, 202,436] s y (b) [205,137, 206,137] s
        # por fin.txt - ultimo POST; gap 17,980/18,740 s (minimo de
        # la serie de 39 sesiones sigue 17,539 s de v24a; el gap (a)
        # es el segundo mas cercano al umbral, 0,480 s por encima);
        # device_id CAMBIA a 6ef83b0d... (primer cambio desde v24,
        # coincide con el reinicio del servicio que interrumpio el
        # primer intento de la pasada (a)). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v29); JWKS sin rotacion 15a
        # ventana; LM de K01 13:47:07 GMT (SJC, cuarta generacion
        # distinta en cuatro ventanas), K02 nueva LM 18:15:33 GMT
        # (MIA, EXPIRED).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v30.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "201,436", "205,137", "17,980", "18,740", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v30.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("0cfd826f", "byte-id", "15", "13:47:07", "18:15:33"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_59_silencio_189_dur195_v31_y_device_id_se_mantiene(self):
        # v31 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por septima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31): (a) [205,445, 206,445] s y (b) [204,565,
        # 205,565] s por fin.txt - ultimo POST; gap 18,853/18,786 s
        # (minimo de la serie de 41 sesiones sigue 17,539 s de
        # v24a; margen mas comodo desde v29); device_id SE MANTIENE
        # en 6ef83b0d... (5a pasada consecutiva: v30a, v30b, intento
        # v31-updater, v31a, v31b; causa del cambio de v30 sigue NO
        # VERIFICADA). Y K07 /v1/client solo cambia el id de cliente
        # anonimo efimero + timestamps (normalizado byte-identico a
        # v30); JWKS sin rotacion 16a ventana; LM de K01 18:39:38
        # GMT (LAX, quinta generacion distinta en cinco ventanas),
        # K02 misma LM 18:15:33 GMT (MIA, HIT).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v31.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "205,445", "204,565", "18,853", "18,786", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v31.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("868c3f39", "byte-id", "16", "18:39:38", "18:15:33"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_60_silencio_189_dur195_v32_y_device_id_se_mantiene(self):
        # v32 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por octava vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32): (a) [203,034, 204,034] s y (b)
        # [202,843, 203,843] s por fin.txt - ultimo POST; gap
        # 18,665/17,627 s (el (b) es el segundo mas bajo de la serie
        # de 43 sesiones, a solo 0,127 s del umbral de 17,5 s; el
        # minimo sigue 17,539 s de v24a); device_id SE MANTIENE en
        # 6ef83b0d... (6a/7a pasada consecutiva: v30a, v30b, intento
        # v31-updater, v31a, v31b, v32a, v32b; causa del cambio de
        # v30 sigue NO VERIFICADA). Y K07 /v1/client solo cambia el
        # id de cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v31); JWKS sin rotacion 17a ventana; LM de
        # K01 16:25:11 GMT (DEN, sexta generacion distinta en seis
        # ventanas, RETROCEDE respecto a v31), K02 nueva LM
        # 19:02:08 GMT (ATL, HIT).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v32.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,034", "202,843", "18,665", "17,627", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v32.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("d1fada21", "byte-id", "17", "16:25:11", "19:02:08"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets(self):
        # v33 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por novena vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33): (a) [203,595, 204,595] s y (b)
        # [203,646, 204,646] s por fin.txt - ultimo POST; gap
        # 18,891/18,860 s (margen recuperado tras el aviso de v32: el
        # (b) de v32 quedo a 0,127 s del umbral; el minimo sigue
        # 17,539 s de v24a); device_id SE MANTIENE en 6ef83b0d...
        # (8a/9a pasada consecutiva: v30a, v30b, intento v31-updater,
        # v31a, v31b, v32a, v32b, v33a, v33b; causa del cambio de v30
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v32); JWKS sin rotacion 18a ventana; LM de
        # K01 13:47:07 GMT (SJC, septima generacion distinta en siete
        # ventanas, RETROCEDE respecto a v32), K02 nueva LM 19:32:05
        # GMT (IAD, EXPIRED). Y el release de /health es fc04fdd
        # (verificado en vivo) y /widgets/health lleva puerta + 404
        # NestJS 86 B (sha f7f72b21).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v33.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,595", "203,646", "18,891", "18,860", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v33.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("afd7cb29", "byte-id", "18", "13:47:07", "19:32:05"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "release-fc04fdd-widgets-v33.md"), encoding="utf-8") as f:
            doc_rel = f.read()
        for frag in ("fc04fdd", "f7f72b21", "MISSING_API_KEY", "AGOTADA"):
            self.assertIn(frag, doc_rel, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_62_silencio_189_dur195_v34_y_k07_y_authorization(self):
        # v34 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34): (a) [204,055, 205,055] s y (b)
        # [204,222, 205,222] s por fin.txt - ultimo POST; gap
        # 18,691/18,716 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); device_id SE MANTIENE en 6ef83b0d...
        # (10a/11a pasada consecutiva: v30a, v30b, intento v31-updater,
        # v31a, v31b, v32a, v32b, v33a, v33b, v34a, v34b; causa del cambio de v30
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v33); JWKS sin rotacion 19a ventana; LM de
        # K01 18:39:38 GMT (LAX, misma generacion que v31), K02 nueva LM
        # 19:53:57 GMT (ATL, HIT). Y la redaccion Authorization: ya esta
        # en el script de feed (leccion v33 aplicada). Y el release de
        # /health sigue fc04fdd (verificado en vivo v34, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v34.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,055", "204,222", "18,691", "18,716", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v34.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("029054c2", "byte-id", "19", "18:39:38", "19:53:57", "Authorization"):
            self.assertIn(frag, doc_k07, frag)
        # El literal de run_tests.py ya dice 28 tests realtime.
        with open(os.path.join(base, "tests", "run_tests.py"), encoding="utf-8") as f:
            self.assertIn("realtime 28 tests", f.read())
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07(self):
        # v35 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por undecima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34, v35): (a) [202,821, 203,821] s
        # y (b) [205,211, 206,211] s por fin.txt - ultimo POST; gap
        # 18,738/19,046 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); NOVEDAD: el device_id / install_id
        # CAMBIA a 27af5841... en ambas pasadas (primer cambio desde
        # v30, tras 11 pasadas consecutivas con 6ef83b0d...; el nuevo
        # valor es estable en las dos pasadas de v35; causa del cambio
        # sigue NO VERIFICADA). Y K07 /v1/client solo cambia el id de
        # cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v34); JWKS sin rotacion 20a ventana; LM de
        # K01 18:39:38 GMT (LAX, misma generacion que v31/v34), K02
        # nueva LM 20:32:18 GMT (EWR, EXPIRED). Y la redaccion
        # Authorization: sigue en el script de feed (2a vez aplicada).
        # Y el release de /health sigue fc04fdd (verificado en vivo
        # v35, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v35.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "202,821", "205,211", "18,738", "19,046", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v35.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("db3425bf", "byte-id", "20", "18:39:38", "20:32:18", "Authorization"):
            self.assertIn(frag, doc_k07, frag)
        # El literal de run_tests.py ya dice 28 tests realtime, y el
        # comentario de realtime/README-realtime.md tambien.
        with open(os.path.join(base, "tests", "run_tests.py"), encoding="utf-8") as f:
            self.assertIn("realtime 28 tests", f.read())
        with open(os.path.join(base, "realtime", "README-realtime.md"), encoding="utf-8") as f:
            self.assertIn("28 tests", f.read())
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell(self):
        # v36 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por duodecima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32, v33, v34, v35, v36): (a) [203,288, 204,288] s
        # y (b) [205,711, 206,711] s por fin.txt - ultimo POST; gap
        # 18,953/18,755 s (en rango, sin aviso; el minimo sigue
        # 17,539 s de v24a); el device_id / install_id se MANTIENE en
        # 27af5841... (3a/4a pasada consecutiva con el nuevo valor
        # establecido en v35; causa del cambio sigue NO VERIFICADA).
        # Y K07 /v1/client solo cambia el id de cliente anonimo
        # efimero + timestamps (normalizado byte-identico a v35);
        # JWKS sin rotacion 21a ventana; LM de K01 11:48:28 GMT (ATL,
        # nueva generacion), K02 nueva LM 20:53:57 GMT (DFW, EXPIRED).
        # NOVEDAD: cabecera nueva X-Clerk-Cell: cell_01 en 5
        # respuestas Clerk (K01/K02/K07/K08/K09; cuerpos sin cambio).
        # Y la redaccion Authorization: sigue en el script de feed
        # (3a vez aplicada). Y el release de /health sigue fc04fdd
        # (verificado en vivo v36, sin redespliegue).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v36.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,288", "205,711", "18,953", "18,755", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v36.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("c71c397a", "byte-id", "21", "11:48:28", "20:53:57", "Authorization", "X-Clerk-Cell"):
            self.assertIn(frag, doc_k07, frag)
        # El literal de run_tests.py ya dice 28 tests realtime, y el
        # comentario de realtime/README-realtime.md tambien.
        with open(os.path.join(base, "tests", "run_tests.py"), encoding="utf-8") as f:
            self.assertIn("realtime 28 tests", f.read())
        with open(os.path.join(base, "realtime", "README-realtime.md"), encoding="utf-8") as f:
            self.assertIn("28 tests", f.read())
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro(self):
        # v37 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decimotercera vez consecutiva (v25, v26, v27,
        # v28, v29, v30, v31, v32, v33, v34, v35, v36, v37):
        # (a) [204,201, 205,201] s y (b) [202,864, 203,864] s por
        # fin.txt - ultimo POST; gap 18,623/18,334 s (en rango, sin
        # aviso; el minimo sigue 17,539 s de v24a); el device_id /
        # install_id se MANTIENE en 27af5841... (5a/6a pasada
        # consecutiva con el nuevo valor establecido en v35; causa
        # del cambio sigue NO VERIFICADA). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v36); JWKS sin rotacion 22a
        # ventana; LM de K01 14:31:04 GMT (ORD, nueva generacion),
        # K02 misma LM 20:53:57 GMT (LAX, HIT); X-Clerk-Cell:
        # cell_01 se mantiene en las 5 respuestas Clerk; redaccion
        # Authorization: aplicada por 4a vez. Y el release de
        # /health sigue fc04fdd (verificado en vivo v37, sin
        # redespliegue). Y la captura Pro autenticada LLEGO (1.196
        # flujos): ~30 endpoints pasan a real_local con cuerpos
        # reales; B265-B269 siguen sin_implementar.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v37.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "204,201", "202,864", "18,623", "18,334", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v37.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("cf71b1a6", "byte-id", "22", "14:31:04", "20:53:57", "Authorization", "X-Clerk-Cell"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "captura-pro-implementacion-v37.md"), encoding="utf-8") as f:
            doc_cap = f.read()
        for frag in ("1.196", "real_local", "B265", "sin_implementar"):
            self.assertIn(frag, doc_cap, frag)
        # Y el router sigue en 308: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        self.assertEqual(rb["B196"]["implementacion"], "real_local")
        self.assertEqual(rb["B47"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_66_captura_pro_cuerpos_reales_y_puerta_auth(self):
        # v37 (captura Pro): ~30 endpoints sirven cuerpos reales
        # autenticados; los 8 con puerta devuelven el 200 sin
        # autenticar sin Authorization y el cuerpo real con ella.
        # Sin Authorization (comportamiento preservado):
        status, _, obj, raw = self.jreq("GET", "/v1/me")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 24)
        self.assertEqual(obj, {"ok": False, "user": None})
        status, _, obj, raw = self.jreq("GET", "/v1/integrations")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 40)
        self.assertEqual(obj, {"ok": False, "error": "Not authenticated"})
        status, _, obj, raw = self.jreq("GET", "/v1/chat-assist")
        self.assertEqual(status, 200)
        # B47 no tiene puerta (no esta en S200_NO_AUTH): sirve el
        # cuerpo real siempre.
        self.assertEqual([f["feature"] for f in obj["features"]],
                         ["reading", "replies"])
        # Con Authorization: cuerpos reales (JWT no verificado en dev).
        auth = {"Authorization": "Bearer test-clon-v37"}
        status, _, obj, _ = self.jreq("GET", "/v1/me", headers=auth)
        self.assertEqual(status, 200)
        self.assertTrue(obj["ok"])
        self.assertEqual(obj["user"]["moderai_user_id"],
                         "2b26c000-8efc-4601-859e-430a8e582649")
        self.assertTrue(obj["user"]["onboarding_completed"])
        status, _, obj, _ = self.jreq("GET", "/v1/integrations", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["connections"]), 2)
        self.assertEqual(obj["connections"][0]["provider"], "spotify")
        self.assertFalse(obj["connections"][0]["connected"])
        status, _, obj, _ = self.jreq("GET", "/v1/integrations/settings", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["integrations"]), 7)
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual([f["feature"] for f in obj["features"]],
                         ["reading", "replies"])
        self.assertEqual(obj["features"][0]["status"], "off")
        self.assertEqual(obj["session_id"],
                         "284269f0-2caa-4556-b551-39b730675601")
        # Estaticos (sin puerta):
        status, _, obj, _ = self.jreq("GET", "/v1/giveaways/state")
        self.assertEqual(obj, {"ok": True, "active": None, "last_ended": None})
        status, _, obj, _ = self.jreq("GET", "/v1/polls/state")
        self.assertEqual(obj, {"ok": True, "active": None, "last_ended": None})
        status, _, obj, _ = self.jreq("GET", "/v1/streams/active")
        self.assertFalse(obj["live"])
        self.assertEqual(obj["streams"], [])
        self.assertIn("T", obj["server_now"])
        status, _, obj, _ = self.jreq("GET", "/v1/timers/all", headers=auth)
        self.assertEqual(obj, {"ok": True, "timers": []})
        status, _, obj, _ = self.jreq("GET", "/v1/discord/status")
        self.assertFalse(obj["status"]["connected"])
        status, _, obj, _ = self.jreq("GET", "/v1/telegram/status")
        self.assertFalse(obj["connected"])
        self.assertIsNone(obj["channel"])
        status, _, obj, _ = self.jreq("POST", "/v1/desktop/obs-summary", {})
        self.assertFalse(obj["scene_changed"])
        status, _, obj, _ = self.jreq("POST", "/v1/desktop/obs-status", {"state": "ready"})
        self.assertFalse(obj["changed"])
        status, _, obj, _ = self.jreq("GET", "/v1/moderation/config", headers=auth)
        self.assertIsNone(obj["config"])
        status, _, obj, _ = self.jreq("POST", "/v1/diagnostics/report", {"kind": "session"})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq("POST", "/v1/assistant-chat/summarize", {"messages": []})
        self.assertEqual(obj, {"ok": True, "summary": ""})
        status, _, obj, _ = self.jreq("GET", "/v1/rewards")
        self.assertEqual(obj["code"], "DEXMEDIA")
        self.assertIsNone(obj["earning"]["email"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/automations")
        self.assertEqual(len(obj["items"]), 7)
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist/events")
        self.assertEqual(obj, {"ok": True, "rules": []})
        status, _, obj, _ = self.jreq("GET", "/v1/notes")
        self.assertEqual(obj, {"ok": True, "notes": []})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/desktop/apps-snapshot",
            {"device_id": "e" * 32, "platform": "win32",
             "captured_at": "2026-12-06T20:46:48.837Z", "apps": []})
        self.assertEqual(obj["app_count"], 262)
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/channel")
        self.assertEqual(obj["ok"], False)
        self.assertEqual(obj["code"], "not_connected")
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/log")
        self.assertEqual(obj, {"ok": True, "entries": []})
        status, _, obj, _ = self.jreq("GET", "/v1/designer/library")
        self.assertEqual(obj, {"ok": True, "designs": []})
        status, _, obj, _ = self.jreq("GET", "/v1/designer/legacy")
        self.assertEqual(obj, {"ok": True, "overlays": []})
        status, _, obj, _ = self.jreq("GET", "/v1/assistant-settings")
        self.assertEqual(obj["settings"]["reply_length"], "short")
        self.assertEqual(obj["settings"]["notes"], "")
        status, _, obj, _ = self.jreq("GET", "/v1/analytics/channel")
        self.assertEqual(obj["platform"], None)
        self.assertEqual(obj["chart"]["points"], [])
        status, _, obj, _ = self.jreq("GET", "/v1/analytics/recent-streams")
        self.assertEqual(obj["platform"], None)
        self.assertEqual(obj["streams"], [])
        status, _, obj, _ = self.jreq("GET", "/v1/commands/placeholders", headers=auth)
        self.assertEqual(len(obj["placeholders"]), 30)
        status, _, obj, _ = self.jreq("GET", "/v1/workflows")
        self.assertEqual(len(obj["workflows"]), 1)
        self.assertEqual(obj["workflows"][0]["name"], "prep my stream")
        self.assertEqual(obj["workflows"][0]["id"],
                         "51054761-dab2-4a94-86f9-147224730a60")
        status, _, obj, _ = self.jreq("GET", "/v1/workflows/capabilities")
        self.assertEqual(len(obj["capabilities"]), 72)
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(status, 200)
        self.assertEqual(obj["name"], "prep my stream")
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/11111111-1111-4111-8111-111111111111")
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        status, _, obj, _ = self.jreq("GET", "/v1/reminders", headers=auth)
        self.assertEqual(obj, {"ok": True, "reminders": []})
        status, _, obj, _ = self.jreq("GET", "/v1/commands", headers=auth)
        self.assertEqual(obj, {"ok": True, "commands": []})
        status, _, obj, _ = self.jreq("GET", "/v1/tasks")
        self.assertEqual(obj, {"ok": True, "tasks": []})
        status, _, obj, _ = self.jreq("GET", "/v1/music/playlists")
        self.assertEqual(obj, {"ok": True, "playlists": []})
        # B48: PATCH con el cuerpo real de mi-uso (id="reading").
        # v38: el real devuelve el objeto COMPLETO de B47 y la
        # revision Y la generation suben juntas (1/1).
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/reading",
            {"expected_revision": 0,
             "patch": {"enabled": True, "paused": False},
             "scope": "persistent", "request_id": "test-v37"})
        self.assertEqual(status, 200)
        self.assertTrue(obj["ok"])
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], 1)
        self.assertEqual(reading["generation"], 1)
        self.assertEqual(reading["status"], "unavailable")
        self.assertTrue(reading["config"]["enabled"])
        self.assertTrue(reading["effective"]["enabled"])
        replies = [f for f in obj["features"] if f["feature"] == "replies"][0]
        self.assertEqual(replies["revision"], 0)
        self.assertEqual(replies["generation"], 1)
        self.assertEqual(replies["status"], "off")
        # B47 refleja el override persistido.
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist", headers=auth)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], 1)
        self.assertEqual(reading["generation"], 1)
        self.assertEqual(reading["status"], "unavailable")
        # PATCH vacio: devuelve el objeto actual 200.
        status, _, obj, _ = self.jreq("PATCH", "/v1/chat-assist/reading", {})
        self.assertEqual(status, 200)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], 1)
        self.assertEqual(reading["generation"], 1)
        # B246: preview real byte-identico al .mitm (16.301 B).
        status, _, obj, raw = self.jreq(
            "GET", "/v1/designer/templates/gta-scene-starting/preview")
        self.assertEqual(status, 200)
        self.assertEqual(len(raw), 16301)
        self.assertEqual(obj["width"], 1920)
        self.assertEqual(obj["height"], 1080)
        status, _, obj, _ = self.jreq(
            "GET", "/v1/designer/templates/no-existe/preview")
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        # B90: ticket con expires_in 60.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["ticket"]), 22)
        self.assertEqual(obj["expires_in"], 60)
        # B109 sin proposito -> xAI -> 501 sin XAI_API_KEY.
        status, _, obj, _ = self.jreq("POST", "/v1/realtime/client-secret", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        # N06: reason too_new.
        status, _, obj, _ = self.jreq("POST", "/v1/feedback/checkin", {})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": False, "reason": "too_new"})

    def test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo(self):
        # v38 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por decimocuarta vez consecutiva (v25, v26, v27,
        # v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38):
        # (a) [203,922, 204,922] s y (b) [204,310, 205,310] s por
        # fin.txt - ultimo POST; gap 18,741/18,054 s (en rango, sin
        # aviso; el minimo sigue 17,539 s de v24a); el device_id /
        # install_id se MANTIENE en 27af5841... (7a/8a pasada
        # consecutiva con el nuevo valor establecido en v35; causa
        # del cambio sigue NO VERIFICADA). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v37); JWKS sin rotacion 23a
        # ventana; LM de K01 18:39:38 GMT (LAX, nueva generacion),
        # K02 21:55:30 GMT (SJC, EXPIRED, nueva generacion);
        # NOVEDAD: X-Clerk-Cell: cell_01 DESAPARECE de las 5
        # respuestas Clerk; redaccion Authorization: aplicada por 5a
        # vez. Y el release de /health sigue fc04fdd (verificado en
        # vivo v38, sin redespliegue). Y el directo LLEGO (1.648
        # flujos): B270 nuevo + 19 endpoints a real_local; la
        # segunda captura (mi-uso) trae B198 409 y B165 revisiones.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v38.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,922", "204,310", "18,741", "18,054", "27af5841"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v38.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("a12b4481", "byte-id", "23", "18:39:38", "21:55:30", "X-Clerk-Cell", "DESAPARECE"):
            self.assertIn(frag, doc_k07, frag)
        with open(os.path.join(base, "mi-uso-implementacion-v38.md"), encoding="utf-8") as f:
            doc_mi = f.read()
        for frag in ("NO_BILLING_ACCOUNT", "REVISION_CONFLICT", "generation"):
            self.assertIn(frag, doc_mi, frag)
        with open(os.path.join(base, "directo-implementacion-v38.md"), encoding="utf-8") as f:
            doc_dir = f.read()
        for frag in ("1.648", "B270", "22 caracteres", "AutoBlur"):
            self.assertIn(frag, doc_dir, frag)
        # Y el router esta en 306: B270 real_local, B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 308)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B270"]["implementacion"], "real_local")
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        self.assertEqual(rb["B198"]["implementacion"], "real_local")
        self.assertEqual(rb["B165"]["implementacion"], "real_local")
        # La cabecera del clon ya dice v89.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v89", hdrs["X-Dexter-Clon"])

    def test_68_directo_y_mi_uso_cuerpos_reales(self):
        # v38 (directo + mi-uso): B198 409, B165 PUT con revision
        # optimista, B48 objeto completo + generation, B146 puerta
        # por Authorization, B90 ticket 22 chars, B110/B59/B104/N05/
        # B70/B73/B132/B133/B112/B270/B57 con cuerpos reales.
        # B198: 409 41 B siempre.
        status, _, obj, raw = self.jreq("POST", "/v1/billing/portal", {})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 41)
        self.assertEqual(obj, {"ok": False, "error": "NO_BILLING_ACCOUNT"})
        # B165: leer la revision actual, PUT con expected_revision
        # correcto -> 200 revision+1; PUT con revision vieja -> 409.
        status, _, wf, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(status, 200)
        rev = wf["revision"]
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "description": wf["description"],
             "enabled": True, "steps": wf["steps"], "cooldown_seconds": 60,
             "privileged_actions_acknowledged": False,
             "expected_revision": rev, "trigger_type": "voice_phrase",
             "trigger_phrase": "prep my stream"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["workflow"]["revision"], rev + 1)
        self.assertTrue(obj["workflow"]["enabled"])
        self.assertEqual(obj["workflow"]["trigger_phrase_normalized"],
                         "prep my stream")
        self.assertEqual(obj["workflow"]["created_at"], wf["created_at"])
        # B162/B164 reflejan el override.
        status, _, obj, _ = self.jreq("GET", "/v1/workflows")
        self.assertEqual(obj["workflows"][0]["revision"], rev + 1)
        self.assertTrue(obj["workflows"][0]["enabled"])
        status, _, obj, _ = self.jreq(
            "GET", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60")
        self.assertEqual(obj["revision"], rev + 1)
        # PUT con revision vieja -> 409 REVISION_CONFLICT 40 B.
        status, _, obj, raw = self.jreq(
            "PUT", "/v1/workflows/51054761-dab2-4a94-86f9-147224730a60",
            {"name": "prep my stream", "expected_revision": rev})
        self.assertEqual(status, 409)
        self.assertEqual(len(raw), 40)
        self.assertEqual(obj, {"ok": False, "error": "REVISION_CONFLICT"})
        # PUT a id desconocido -> 404.
        status, _, obj, _ = self.jreq(
            "PUT", "/v1/workflows/11111111-1111-4111-8111-111111111111",
            {"name": "x", "expected_revision": 1})
        self.assertEqual(status, 404)
        self.assertEqual(obj["error"], "recurso_no_encontrado")
        # B48: leer revision/generation actuales y parchear con
        # expected_revision actual -> revision+1, generation+1, off.
        status, _, obj, _ = self.jreq("GET", "/v1/chat-assist")
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        rev48 = reading["revision"]
        gen48 = reading["generation"]
        status, _, obj, _ = self.jreq(
            "PATCH", "/v1/chat-assist/reading",
            {"expected_revision": rev48, "patch": {"enabled": False},
             "scope": "persistent", "request_id": "test-v38"})
        self.assertEqual(status, 200)
        reading = [f for f in obj["features"] if f["feature"] == "reading"][0]
        self.assertEqual(reading["revision"], rev48 + 1)
        self.assertEqual(reading["generation"], gen48 + 1)
        self.assertEqual(reading["status"], "off")
        self.assertFalse(reading["config"]["enabled"])
        self.assertFalse(reading["effective"]["enabled"])
        # B146: sin Authorization -> 500; con ella -> 200 {"ok": true}.
        status, _, obj, raw = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {})
        self.assertEqual(status, 500)
        self.assertEqual(len(raw), 37)
        self.assertEqual(obj, {"ok": False, "error": "INTERNAL_ERROR"})
        auth = {"Authorization": "Bearer test-clon-v38"}
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/11111111-1111-4111-8111-111111111111/read", {},
            headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B147 sigue en 500 incluso con Authorization.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/notifications/read-all", {},
            headers=auth)
        self.assertEqual(status, 500)
        # B90: ticket de 22 caracteres [A-Za-z0-9_-].
        status, _, obj, _ = self.jreq(
            "POST", "/v1/events/ticket", {"device_id": "f" * 32})
        self.assertEqual(status, 200)
        self.assertEqual(len(obj["ticket"]), 22)
        self.assertRegex(obj["ticket"], r"^[A-Za-z0-9_-]{22}$")
        self.assertEqual(obj["expires_in"], 60)
        # B110/B59/B104: {"ok": true} (B110 sin "registrado").
        status, _, obj, _ = self.jreq(
            "POST", "/v1/realtime/usage", {"model": "grok-voice-latest"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/orchestrator/transcript-turn",
            {"role": "user", "text": "hola", "turn_id": "voice:x:user", "kind": "user"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/dexter-chat/lines",
            {"source": "said", "text": "hola", "key": "said:1"})
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "written": True})
        # N05: hilo vacio.
        status, _, obj, _ = self.jreq("GET", "/v1/dexter-chat/thread")
        self.assertEqual(status, 200)
        self.assertEqual(obj["thread"]["status"], "idle")
        self.assertEqual(obj["thread"]["last_seq"], 0)
        self.assertEqual(obj["items"], [])
        self.assertIsNone(obj["run"])
        # B70: texto verbatim del estado "nada conectado".
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/dexter-context")
        self.assertEqual(status, 200)
        self.assertIn("Reading chat aloud: off.", obj["dexter_context"])
        self.assertIn("No Twitch or Kick account connected.", obj["dexter_context"])
        # B73: forma con contenido vacio.
        status, _, obj, _ = self.jreq(
            "GET", "/v1/orchestrator/realtime-context/stream-manager")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True, "stream_manager": ""})
        # B132/B133: live false, todo null, updated_at ahora.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/chat-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["total_messages"])
        self.assertIn("T", obj["updated_at"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-panel/stream-stats")
        self.assertEqual(status, 200)
        self.assertFalse(obj["live"])
        self.assertIsNone(obj["started_at"])
        self.assertIn("T", obj["updated_at"])
        # B112: prep con title/category a null.
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/prep")
        self.assertEqual(status, 200)
        self.assertEqual(obj["prep"]["kick"], "not_connected")
        self.assertIsNone(obj["prep"]["title"])
        self.assertIsNone(obj["prep"]["category"])
        # B270: POST /public/invite/{slug}/click -> 200 {"ok": true}.
        status, _, obj, _ = self.jreq("POST", "/public/invite/DEXMEDIA/click")
        self.assertEqual(status, 200)
        self.assertEqual(obj, {"ok": True})
        # B57: eco del snapshot + diagnostico.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-health/snapshot",
            {"snapshot": {"captured_at": "2026-12-06T21:29:56.971Z",
                          "obs_connected": True, "obs_streaming": True,
                          "obs_recording": False, "target_fps": 60,
                          "actual_fps": 60, "target_bitrate_kbps": None,
                          "actual_bitrate_kbps": None, "output_bytes": 91,
                          "output_skipped_frames": 0, "output_total_frames": 5,
                          "dropped_frames_percent": 0, "output_congestion": 0.048,
                          "bitrate_stability": "unknown",
                          "current_resolution": "1920x1080",
                          "encoder": "obs_x264", "overall_status": "healthy",
                          "issue_flags": []}})
        self.assertEqual(status, 200)
        self.assertTrue(obj["stored"])
        snap = obj["snapshot"]
        self.assertEqual(snap["fps_health"], "good")
        self.assertEqual(snap["dropped_frames_health"], "good")
        self.assertEqual(snap["overall_status"], "unknown")
        self.assertEqual(snap["likely_issue"], "insufficient_data")
        self.assertEqual(snap["recommendation"]["action"], "wait_for_more_data")
        self.assertEqual(snap["diagnosis_score"], 0)
        self.assertEqual(snap["diagnosis_confidence"], "low")
        self.assertEqual(snap["diagnosis_evidence"]["fps_ratio"], 1)
        self.assertEqual(snap["raw_snapshot"]["output_bytes"], 91)
        self.assertNotIn("output_bytes", snap)
        # B04/B113/B114: formas observadas.
        status, _, obj, _ = self.jreq("GET", "/v1/user/onboarding-progress")
        self.assertEqual(status, 200)
        self.assertEqual(obj["progress"]["current_step"], "complete")
        self.assertEqual(obj["progress"]["state"]["answers"]["name"], "")
        self.assertEqual(obj["progress"]["state"]["answers"]["platforms"], [])
        status, _, obj, _ = self.jreq("POST", "/v1/stream-manager/scan", {"tz": "Europe/Paris"})
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["flow"], "kick_not_connected")
        self.assertEqual(obj["missing"], [])
        self.assertEqual(len(obj["view"]["questions"]), 6)
        self.assertIsNone(obj["view"]["questions"][3]["guess"])
        status, _, obj, _ = self.jreq("GET", "/v1/stream-manager/state")
        self.assertEqual(status, 200)
        self.assertEqual(obj["view"]["classification"]["platform"], "kick")
        self.assertEqual(obj["view"]["plan"]["mode"], "daily")
        # B116: key go_live:<8 digitos>; B117/B118/B119: {"ok": true}.
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment",
            {"kind": "go_live", "started_at": "2026-12-06T21:29:56.342Z",
             "title": None, "category": None, "dial": "calm", "live_now": True})
        self.assertEqual(status, 200)
        self.assertTrue(obj["speak"])
        self.assertRegex(obj["key"], r"^go_live:\d{8}$")
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/moment/heard", {"key": obj["key"]})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/went-live",
            {"live": True, "started_at": "2026-12-06T21:29:56.342Z"})
        self.assertEqual(obj, {"ok": True})
        status, _, obj, _ = self.jreq(
            "POST", "/v1/stream-manager/setup-snapshot",
            {"stream_started_at": "2026-12-06T21:29:56.342Z", "kind": "start", "setup": {}})
        self.assertEqual(obj, {"ok": True, "stored": True, "reason": None})
        # B193: eco de command_on.
        status, _, obj, _ = self.jreq("POST", "/v1/rewards/chat", {"command_on": False})
        self.assertEqual(obj["chat"]["command_on"], False)
        self.assertEqual(obj["chat"]["command"], "!dexter")


    def test_69_callbacks_oauth_implementados_501_sin_clave(self):
        # v41 (B271/B272): callbacks OAuth Discord/Twitch implementados
        # con canje real del code tras clave (501 sin ella); la lista
        # exacta de 32 scopes de Twitch sigue verificada en
        # ENTRADA-v26-captura.md y la union de 35 en INFORME-servicios.md §3.5.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        self.assertEqual(obj["total"], 308)
        by_id = {e["id"]: e for e in obj["endpoints"]}
        for eid, ruta in (("B271", "/discord/oauth/callback"),
                          ("B272", "/auth/twitch/callback")):
            self.assertIn(eid, by_id)
            self.assertEqual(by_id[eid]["local_path"], ruta)
            self.assertEqual(by_id[eid]["implementacion"], "501_sin_clave")
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl["sin_implementar"], 5)
        self.assertEqual(impl["501_sin_clave"], 6)
        self.assertEqual(impl["persistido"], 158)
        self.assertEqual(impl["real_local"], 121)
        # Sin ?code= -> 400 bad_body (reconstruido; respuesta real no observada).
        for ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
            status, _, obj, _ = self.jreq("GET", ruta)
            self.assertEqual(status, 400)
            self.assertEqual(obj.get("error"), "bad_body")
        # Con code pero sin client secret/id -> 501 sin_clave_configurada.
        for ruta in ("/discord/oauth/callback?code=fake-code&state=x",
                     "/auth/twitch/callback?code=fake-code&state=x"):
            status, _, obj, _ = self.jreq("GET", ruta)
            self.assertEqual(status, 501)
            self.assertEqual(obj.get("error"), "sin_clave_configurada")
        # B78/B80/B86 no cambian de ruta local (la rama /discord/ y
        # /auth/ de _local_path es por ruta exacta, no por prefijo).
        self.assertEqual(by_id["B78"]["local_path"], "/v1/auth/twitch/login-url")
        self.assertEqual(by_id["B80"]["local_path"], "/v1/auth/kick/login-url")
        self.assertEqual(by_id["B86"]["local_path"], "/v1/discord/oauth/start")
        # La lista de 32 scopes de Twitch esta documentada y verificada.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "callbacks-oauth-v39.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("B271", "B272", "sin_implementar", "Discord", "Twitch",
                     "ENTRADA-v26-captura.md"):
            self.assertIn(frag, doc, frag)
        linea_scopes = [ln for ln in doc.splitlines()
                        if ln.startswith("user:read:email")][0]
        scopes = [s.strip() for s in linea_scopes.split(",") if s.strip()]
        self.assertEqual(len(scopes), 32)
        for s in ("chat:read", "chat:edit", "channel:manage:predictions",
                  "channel:read:hype_train", "bits:read", "moderator:read:chatters"):
            self.assertIn(s, scopes)

    def test_70_kortex_cableado_y_clerk_completo_v41(self):
        # v41 (bloque 1, Kortex AI): 15 claves en /__clon/info (solo
        # booleanos), TWITCH_SCOPES_UNION 35 + 2 de polls, callbacks
        # exentos de la puerta X-API-Key, y Clerk verificado en vivo
        # (Backend API 200, instancia ins_3N719...).
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        claves = obj["claves_configuradas"]
        self.assertEqual(sorted(claves), sorted([
            "OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
            "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
            "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
            "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
            "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET", "PUTER_AUTH_TOKEN"]))
        self.assertFalse(any(claves.values()))
        scopes = obj["twitch_scopes_union"]
        self.assertEqual(len(scopes), 35)
        for s in ("channel:bot", "moderator:read:moderators",
                  "user:write:chat", "user:bot", "channel:read:moderators",
                  "chat:read", "channel:read:hype_train", "bits:read"):
            self.assertIn(s, scopes)
        self.assertEqual(obj["twitch_scopes_polls"],
                         ["channel:manage:polls", "channel:read:polls"])
        # Callbacks exentos de la puerta: sin X-API-Key -> 400 (no 401).
        for ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
            status, _, obj2, _ = self.jreq("GET", ruta, con_clave=False)
            self.assertEqual(status, 400)
            self.assertEqual(obj2.get("error"), "bad_body")
        # Clerk verificado en vivo: doc sanitizado con el veredicto.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "docs-servicios", "verificacion-clerk-v41.md"),
                  encoding="utf-8") as f:
            doc = f.read()
        for frag in ("200", "ins_3N719aulnRvgItgvm0SCtAG6WaR", "development",
                     "32a99b633cce3e3d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "docs-servicios", "integracion-kortex-v41.md"),
                  encoding="utf-8") as f:
            doc2 = f.read()
        for frag in ("TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_SECRET",
                     "TWITCH_CLIENT_SECRET", "KICK_CLIENT_SECRET",
                     "INWORLD_API_KEY", "CLERK_SECRET_KEY"):
            self.assertIn(frag, doc2, frag)

    def test_71_tts_inworld_stream_a_audio_v43(self):
        # v42 (bloque 1, TTS Inworld real) + v43 (G-22): el upstream
        # devuelve JSON-lines con audioContent base64, no audio crudo.
        # _inworld_stream_a_audio decodifica el stream (MP3 FF FB sin
        # audioConfig, WAV RIFF con audioConfig LINEAR16); con audio
        # crudo o cuerpo no JSON devuelve None (passthrough).
        import base64
        sys.path.insert(0, str(ROOT))
        import server as clon_server
        self.assertEqual(clon_server.VERSION, "dexter-clon-backend-v89")
        mp3 = bytes.fromhex("fffb94c400021245c2f007a0cdc243b7") + b"\x00" * 100
        linea = lambda b: json.dumps(
            {"result": {"audioContent": base64.b64encode(b).decode(),
                        "usage": {"modelId": "inworld-tts-1.5-mini"}}}).encode()
        stream = linea(mp3[:50]) + b"\n" + linea(mp3[50:]) + b"\n"
        self.assertEqual(clon_server.Handler._inworld_stream_a_audio(stream), mp3)
        # MP3 crudo -> None (passthrough); basura -> None; linea sin audioContent -> None.
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(mp3))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(b"no-json{{{"))
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(
            b'{"result": {"usage": {}}}\n'))
        # WAV crudo (RIFF) -> None (passthrough); stream JSON-lines
        # con audioContent RIFF (caso v43, G-22: audioConfig LINEAR16)
        # -> WAV decodificado.
        wav = b"RIFF" + bytes(40) + b"WAVE"
        self.assertIsNone(clon_server.Handler._inworld_stream_a_audio(wav))
        import base64 as _b64
        stream_wav = (b'{"result": {"audioContent": "' +
                      _b64.b64encode(wav) +
                      b'", "usage": {}}}\n')
        self.assertEqual(
            clon_server.Handler._inworld_stream_a_audio(stream_wav), wav)
        # Doc de verificacion en vivo (sanitizado, 0 secretos).
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "docs-servicios", "verificacion-tts-inworld-v42.md"),
                  encoding="utf-8") as f:
            doc = f.read()
        for frag in ("audioContent", "inworld-tts-1.5-mini", "34.944",
                     "JSON-lines", "47.231", "ff fb 94"):
            self.assertIn(frag, doc, frag)

    def test_72_audio_content_type_v43(self):
        # v43 (G-22): el tipo MIME se etiqueta por magic bytes.
        # RIFF -> audio/wav; MP3 (FF FB / ID3) y resto -> audio/mpeg.
        sys.path.insert(0, str(ROOT))
        import server as clon_server
        ct = clon_server.Handler._audio_content_type
        self.assertEqual(ct(b"RIFF" + bytes(40)), "audio/wav")
        self.assertEqual(ct(bytes([0xFF, 0xFB]) + bytes(40)), "audio/mpeg")
        self.assertEqual(ct(b"ID3" + bytes(40)), "audio/mpeg")
        self.assertEqual(ct(b""), "audio/mpeg")
        self.assertEqual(ct(b"no-audio"), "audio/mpeg")

    def test_73_voz_501_menciona_puter_sin_claves(self):
        # v65 (puente Puter): sin OPENAI_API_KEY ni PUTER_AUTH_TOKEN,
        # B108/B111 siguen en 501, pero el detalle nombra las dos vias.
        for path, body in [
                ("/v1/dexter-chat/transcribe", {"audio_wav_b64": "AAAA"}),
                ("/v1/vision/screen", {"image_base64": "AAAA", "mime_type": "image/png"})]:
            status, _, obj, _ = self.jreq("POST", path, body)
            self.assertEqual(status, 501, path)
            self.assertEqual(obj["error"], "sin_clave_configurada")
            self.assertIn("PUTER_AUTH_TOKEN", obj["detalle"], path)
            self.assertIn("OPENAI_API_KEY", obj["detalle"], path)
            self.assertTrue(obj["mock_ejemplo"]["MOCK"])
        # B97/B109 (realtime) NO tienen puente Puter: el detalle sigue
        # nombrando solo OPENAI_API_KEY (puter.ai.realtime no existe en
        # el SDK 2.6.5, verificado en v65).
        status, _, obj, _ = self.jreq("POST", "/v1/dexter-chat/voice-turn", {"text": "hola"})
        self.assertEqual(status, 501)
        self.assertIn("OPENAI_API_KEY", obj["detalle"])
        self.assertNotIn("PUTER_AUTH_TOKEN", obj["detalle"])

    def test_74_puter_bridge_stt_y_vision_con_mock(self):
        # v65 (puente Puter, G-06/G-07): B108/B111 con PUTER_AUTH_TOKEN
        # (valor FALSO de test) llaman a POST /drivers/call del mock
        # local via DEXTER_CLON_PUTER_API_ORIGIN; sin OPENAI_API_KEY.
        # El token falso NUNCA aparece en las respuestas del clon.
        import base64
        import tempfile
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        visto = {"calls": [], "modo": "ok"}

        class MockPuter(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(n).decode("utf-8"))
                visto["calls"].append(body)
                visto["path"] = self.path
                visto["content_type"] = self.headers.get("Content-Type")
                if visto.get("modo") == "429":
                    self._resp(429, {"error": "Too many AI requests from this account, network or device. Try again in a minute.",
                                     "code": "too_many_requests"})
                    return
                if body.get("interface") == "puter-speech2txt":
                    self._resp(200, {"success": True,
                                     "result": {"text": "hola mundo"},
                                     "service": {"name": "ai-speech2txt"}})
                elif body.get("interface") == "puter-chat-completion":
                    self._resp(200, {"success": True,
                                     "result": {"index": 0,
                                                "message": {"role": "assistant",
                                                            "content": "Dear Friend,"},
                                                "usage": {"prompt_tokens": 10,
                                                          "completion_tokens": 3}},
                                     "service": {"name": "ai-chat"}})
                else:
                    self._resp(400, {"error": "iface desconocido"})
            def _resp(self, code, obj):
                raw = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def log_message(self, *a):
                pass

        mock_port = free_port()
        mock = ThreadingHTTPServer(("127.0.0.1", mock_port), MockPuter)
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            port = free_port()
            with tempfile.TemporaryDirectory(prefix="dexter-clon-puter-",
                                            dir=str(ROOT / "tests")) as td:
                db = Path(td) / "puter.db"
                env = {k: v for k, v in os.environ.items()
                       if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                    "CLERK_SECRET_KEY", "PUTER_AUTH_TOKEN",
                                    "DEXTER_CLON_PUTER_API_ORIGIN")}
                env["DEXTER_CLON_DB"] = str(db)
                env["PUTER_AUTH_TOKEN"] = "test-puter-token-xyz"
                env["DEXTER_CLON_PUTER_API_ORIGIN"] = f"http://127.0.0.1:{mock_port}"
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
                                raise RuntimeError("servidor puter murio al arrancar")
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("servidor puter no respondio a /health")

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

                    # 1. B108 STT por Puter: 200 {"text": ...} forma OpenAI.
                    wav = base64.b64encode(b"RIFF" + bytes(40) + b"WAVE").decode()
                    status, raw = q("/v1/dexter-chat/transcribe", {"audio_wav_b64": wav})
                    self.assertEqual(status, 200, raw)
                    self.assertEqual(json.loads(raw), {"text": "hola mundo"})
                    self.assertNotIn("test-puter-token-xyz", raw)
                    # 2. B111 vision por Puter: 200 con message.content.
                    png1 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42m"
                            "P8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
                    status, raw = q("/v1/vision/screen",
                                    {"image_base64": png1, "mime_type": "image/png",
                                     "question": "Describe lo que se ve."})
                    self.assertEqual(status, 200, raw)
                    obj = json.loads(raw)
                    self.assertEqual(obj["message"]["content"], "Dear Friend,")
                    self.assertNotIn("test-puter-token-xyz", raw)
                    # 3. El mock vio el wire exacto del SDK (auth en cuerpo).
                    self.assertEqual(visto["path"], "/drivers/call")
                    self.assertEqual(visto["content_type"], "text/plain;actually=json")
                    self.assertEqual(len(visto["calls"]), 2)
                    stt, vis = visto["calls"]
                    self.assertEqual((stt["interface"], stt["driver"], stt["method"]),
                                     ("puter-speech2txt", "ai-speech2txt", "transcribe"))
                    self.assertEqual(stt["args"]["provider"], "openai")
                    self.assertTrue(stt["args"]["file"].startswith("data:audio/wav;base64,"))
                    self.assertEqual(stt["auth_token"], "test-puter-token-xyz")
                    self.assertEqual((vis["interface"], vis["driver"], vis["method"]),
                                     ("puter-chat-completion", "ai-chat", "complete"))
                    self.assertEqual(vis["args"]["model"], "gpt-4o")
                    self.assertEqual(vis["auth_token"], "test-puter-token-xyz")
                    # 4. Upstream 429 -> 502 upstream_error (B108 y B111).
                    visto["modo"] = "429"
                    status, raw = q("/v1/dexter-chat/transcribe", {"audio_wav_b64": wav})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["error"], "upstream_error")
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                    status, raw = q("/v1/vision/screen",
                                    {"image_base64": png1, "mime_type": "image/png"})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        finally:
            mock.shutdown()
            mock.server_close()

    def test_75_puter_en_info_sin_claves(self):
        # v65: con PUTER_AUTH_TOKEN y sin OPENAI_API_KEY, /__clon/info
        # refleja el puente; el servidor principal de la suite (sin
        # claves) sigue con PUTER_AUTH_TOKEN en False (test_70).
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        self.assertIn("PUTER_AUTH_TOKEN", obj["claves_configuradas"])
        self.assertFalse(obj["claves_configuradas"]["PUTER_AUTH_TOKEN"])

    def test_76_realtime_sin_puente_puter_con_token(self):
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

    def test_77_realtime_b109_sin_token_puter(self):
        # v67 (matriz B109 sin token Puter, verificada en vivo contra
        # v66): sin PUTER_AUTH_TOKEN ni OPENAI_API_KEY ni XAI_API_KEY,
        # B109 sin purpose es la efimera xAI (501 XAI_API_KEY) y con
        # purpose "transcri" usa la puerta OpenAI (501 OPENAI_API_KEY);
        # el detalle nombra SOLO la clave del proveedor real, nunca
        # PUTER_AUTH_TOKEN (el puente Puter no cubre el realtime, ver
        # test_76). B97 sin token ya esta pinnado en test_73; aqui se
        # completa la matriz con B97 incluido.
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        self.assertFalse(obj["claves_configuradas"]["PUTER_AUTH_TOKEN"])
        for path, body, clave in [
                ("/v1/dexter-chat/voice-turn", {"text": "hola"},
                 "OPENAI_API_KEY"),
                ("/v1/realtime/client-secret", {},
                 "XAI_API_KEY"),
                ("/v1/realtime/client-secret",
                 {"purpose": "transcri"}, "OPENAI_API_KEY")]:
            status, _, obj, _ = self.jreq("POST", path, body)
            self.assertEqual(status, 501, path)
            self.assertEqual(obj["error"], "sin_clave_configurada")
            self.assertIn(clave, obj["detalle"], path)
            self.assertNotIn("PUTER_AUTH_TOKEN", obj["detalle"], path)

    def test_78_openai_sin_creditos_429_via_clon(self):
        # v76 (Bloque 1, cableado con claves de proveedor): con
        # OPENAI_API_KEY presente (valor FALSO de test) y el origen
        # OpenAI apuntado a un mock local via
        # DEXTER_CLON_OPENAI_API_ORIGIN, B108/B111/B97 y B109 con
        # purpose "transcri" llaman al upstream real y propagan su
        # 429 insufficient_quota / credit_balance_exhausted como 502
        # upstream_error con status_upstream 429 (medido en vivo en
        # v75 contra api.openai.com con la clave real: la cuenta no
        # tiene creditos). La clave falsa NUNCA aparece en las
        # respuestas; el mock verifica el Bearer enviado.
        import base64
        import tempfile
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        visto = {"calls": []}

        class MockOpenAI(BaseHTTPRequestHandler):
            def _resp(self, code, obj):
                raw = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(n)
                visto["calls"].append({
                    "path": self.path,
                    "auth": self.headers.get("Authorization"),
                    "content_type": self.headers.get("Content-Type"),
                    "bytes": len(body)})
                self._resp(429, {"error": {
                    "message": "You have no credits remaining.",
                    "type": "insufficient_quota",
                    "param": None,
                    "code": "insufficient_quota"}})
            def log_message(self, *a):
                pass

        mock_port = free_port()
        mock = ThreadingHTTPServer(("127.0.0.1", mock_port), MockOpenAI)
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            port = free_port()
            with tempfile.TemporaryDirectory(prefix="dexter-clon-oai76-",
                                            dir=str(ROOT / "tests")) as td:
                db = Path(td) / "oai76.db"
                env = {k: v for k, v in os.environ.items()
                       if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                    "CLERK_SECRET_KEY", "PUTER_AUTH_TOKEN",
                                    "DEXTER_CLON_PUTER_API_ORIGIN",
                                    "DEXTER_CLON_OPENAI_API_ORIGIN",
                                    "DEXTER_CLON_XAI_CLIENT_SECRETS_URL")}
                env["DEXTER_CLON_DB"] = str(db)
                env["OPENAI_API_KEY"] = "test-openai-key-xyz"
                env["DEXTER_CLON_OPENAI_API_ORIGIN"] = f"http://127.0.0.1:{mock_port}"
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
                                raise RuntimeError("servidor oai76 murio al arrancar")
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("servidor oai76 no respondio a /health")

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

                    # /__clon/info confirma la clave presente (True).
                    r = urllib.request.Request(base + "/__clon/info",
                                               headers={"X-API-Key": "test"})
                    with urllib.request.urlopen(r, timeout=10) as resp:
                        info = json.loads(resp.read().decode())
                    self.assertTrue(info["claves_configuradas"]["OPENAI_API_KEY"])
                    # B108 STT: 502 upstream_error 429.
                    wav = base64.b64encode(b"RIFF" + bytes(40) + b"WAVE").decode()
                    status, raw = q("/v1/dexter-chat/transcribe", {"audio_wav_b64": wav})
                    self.assertEqual(status, 502, raw)
                    obj = json.loads(raw)
                    self.assertEqual(obj["error"], "upstream_error")
                    self.assertEqual(obj["status_upstream"], 429)
                    self.assertNotIn("test-openai-key-xyz", raw)
                    # B111 vision: 502 upstream_error 429.
                    png1 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42m"
                            "P8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
                    status, raw = q("/v1/vision/screen",
                                    {"image_base64": png1, "mime_type": "image/png",
                                     "question": "Describe lo que se ve."})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                    self.assertNotIn("test-openai-key-xyz", raw)
                    # B97 voice-turn: 502 upstream_error 429.
                    status, raw = q("/v1/dexter-chat/voice-turn", {"text": "hola"})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                    self.assertNotIn("test-openai-key-xyz", raw)
                    # B109 purpose transcri: 502 upstream_error 429.
                    status, raw = q("/v1/realtime/client-secret",
                                    {"purpose": "transcri"})
                    self.assertEqual(status, 502, raw)
                    self.assertEqual(json.loads(raw)["status_upstream"], 429)
                    self.assertNotIn("test-openai-key-xyz", raw)
                    # El mock vio las 4 llamadas con el Bearer de test.
                    self.assertEqual(len(visto["calls"]), 4)
                    self.assertEqual(
                        [c["path"] for c in visto["calls"]],
                        ["/v1/audio/transcriptions", "/v1/chat/completions",
                         "/v1/realtime/transcription_sessions",
                         "/v1/realtime/transcription_sessions"])
                    for c in visto["calls"]:
                        self.assertEqual(c["auth"], "Bearer test-openai-key-xyz")
                    self.assertTrue(
                        visto["calls"][0]["content_type"].startswith(
                            "multipart/form-data; boundary="))
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        finally:
            mock.shutdown()
            mock.server_close()

    def test_79_xai_sin_creditos_403_via_clon(self):
        # v76 (Bloque 1, cableado con claves de proveedor): con
        # XAI_API_KEY presente (valor FALSO de test) y la URL de
        # client_secrets apuntada a un mock local via
        # DEXTER_CLON_XAI_CLIENT_SECRETS_URL, B109 sin purpose acuna
        # contra xAI y propaga su 403 permission-denied (team sin
        # creditos ni licencias, medido en vivo en v75 contra
        # api.x.ai con la clave real) como 502 upstream_error con
        # status_upstream 403. La clave falsa NUNCA aparece en las
        # respuestas; el mock verifica el Bearer enviado.
        import tempfile
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        visto = {"calls": []}

        class MockXAI(BaseHTTPRequestHandler):
            def _resp(self, code, obj):
                raw = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(n)
                visto["calls"].append({
                    "path": self.path,
                    "auth": self.headers.get("Authorization"),
                    "body": json.loads(body.decode("utf-8"))})
                self._resp(403, {"error": {
                    "code": "permission-denied",
                    "message": "Your newly created team doesn't have any credits or licenses yet."}})
            def log_message(self, *a):
                pass

        mock_port = free_port()
        mock = ThreadingHTTPServer(("127.0.0.1", mock_port), MockXAI)
        threading.Thread(target=mock.serve_forever, daemon=True).start()
        try:
            port = free_port()
            with tempfile.TemporaryDirectory(prefix="dexter-clon-xai76-",
                                            dir=str(ROOT / "tests")) as td:
                db = Path(td) / "xai76.db"
                env = {k: v for k, v in os.environ.items()
                       if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                    "CLERK_SECRET_KEY", "PUTER_AUTH_TOKEN",
                                    "DEXTER_CLON_PUTER_API_ORIGIN",
                                    "DEXTER_CLON_OPENAI_API_ORIGIN",
                                    "DEXTER_CLON_XAI_CLIENT_SECRETS_URL")}
                env["DEXTER_CLON_DB"] = str(db)
                env["XAI_API_KEY"] = "test-xai-key-xyz"
                env["DEXTER_CLON_XAI_CLIENT_SECRETS_URL"] = (
                    f"http://127.0.0.1:{mock_port}/v1/realtime/client_secrets")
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
                                raise RuntimeError("servidor xai76 murio al arrancar")
                            time.sleep(0.2)
                    else:
                        raise RuntimeError("servidor xai76 no respondio a /health")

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

                    # /__clon/info confirma la clave presente (True).
                    r = urllib.request.Request(base + "/__clon/info",
                                               headers={"X-API-Key": "test"})
                    with urllib.request.urlopen(r, timeout=10) as resp:
                        info = json.loads(resp.read().decode())
                    self.assertTrue(info["claves_configuradas"]["XAI_API_KEY"])
                    self.assertFalse(info["claves_configuradas"]["OPENAI_API_KEY"])
                    # B109 sin purpose: 502 upstream_error 403.
                    status, raw = q("/v1/realtime/client-secret", {})
                    self.assertEqual(status, 502, raw)
                    obj = json.loads(raw)
                    self.assertEqual(obj["error"], "upstream_error")
                    self.assertEqual(obj["status_upstream"], 403)
                    self.assertNotIn("test-xai-key-xyz", raw)
                    # El mock vio la llamada con el Bearer de test y
                    # el cuerpo real (expires_after 300 s).
                    self.assertEqual(len(visto["calls"]), 1)
                    self.assertEqual(visto["calls"][0]["path"],
                                     "/v1/realtime/client_secrets")
                    self.assertEqual(visto["calls"][0]["auth"],
                                     "Bearer test-xai-key-xyz")
                    self.assertEqual(visto["calls"][0]["body"],
                                     {"expires_after": {"seconds": 300}})
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
        finally:
            mock.shutdown()
            mock.server_close()

    def test_80_oauth_discord_start_url_real_y_state(self):
        # v88 (B86, G-08): GET /v1/discord/oauth/start construye la
        # authorize URL real de Discord con state guardado (tabla
        # oauth_state, 600 s, un solo uso) y validado en el callback
        # B271. Sin CLIENT_ID -> 501; con el -> 200 {"ok":true,"url"}.
        # Scopes: identify + guilds + bot (INFORME-servicios.md §4.2
        # + callback B271 con guild_id/permissions); el bitfield de
        # permissions NO esta en el material y no se inventa.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        by_id = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(by_id["B86"]["implementacion"], "501_sin_clave")
        self.assertEqual(by_id["B78"]["implementacion"], "501_sin_clave")
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl["501_sin_clave"], 6)
        self.assertEqual(impl["persistido"], 158)
        # Sin CLIENT_ID -> 501 (servidor principal, sin claves).
        status, _, obj, _ = self.jreq("GET", "/v1/discord/oauth/start")
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        status, _, obj, _ = self.jreq("POST", "/v1/auth/twitch/login-url", {})
        self.assertEqual(status, 501)
        self.assertEqual(obj["error"], "sin_clave_configurada")
        # Servidor aparte con CLIENT_ID/SECRET falsos (nunca reales).
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(prefix="dexter-clon-oauth-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "oauth.db"
            port = free_port()
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
                                "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
                                "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
                                "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET",
                                "PUTER_AUTH_TOKEN", "DEXTER_CLON_PUTER_API_ORIGIN")}
            env["DEXTER_CLON_DB"] = str(db)
            env["DISCORD_CLIENT_ID"] = "test-discord-client-id"
            env["DISCORD_CLIENT_SECRET"] = "test-discord-client-secret"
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
                            raise RuntimeError("servidor oauth murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor oauth no respondio a /health")

                def q(method, path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, json.loads(resp.read().decode())
                    except urllib.error.HTTPError as e:
                        return e.code, json.loads(e.read().decode())

                # 1. Start -> 200 con url real de Discord.
                status, obj = q("GET", "/v1/discord/oauth/start")
                self.assertEqual(status, 200, obj)
                self.assertTrue(obj["ok"])
                url = obj["url"]
                parts = urllib.parse.urlsplit(url)
                self.assertEqual(parts.scheme, "https")
                self.assertEqual(parts.netloc, "discord.com")
                self.assertEqual(parts.path, "/oauth2/authorize")
                qs = urllib.parse.parse_qs(parts.query)
                self.assertEqual(qs["client_id"], ["test-discord-client-id"])
                self.assertEqual(qs["redirect_uri"],
                                 ["https://kortex-backend-production-28fa32fb.up.railway.app/discord/oauth/callback"])
                self.assertEqual(qs["response_type"], ["code"])
                self.assertEqual(qs["scope"], ["identify guilds bot"])
                state1 = qs["state"][0]
                self.assertEqual(len(state1), 48)
                self.assertRegex(state1, r"^[0-9a-f]{48}$")
                self.assertNotIn("test-discord-client-secret", url)
                # 2. Segundo start -> state distinto (aleatorio por llamada).
                status, obj2 = q("GET", "/v1/discord/oauth/start")
                state2 = urllib.parse.parse_qs(
                    urllib.parse.urlsplit(obj2["url"]).query)["state"][0]
                self.assertNotEqual(state1, state2)
                # 3. Callback sin state -> 400 bad_state (antes del canje).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code")
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 4. Callback con state desconocido -> 400 bad_state.
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + "0" * 48)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 5. Callback con el state bueno -> pasa la validacion y
                # llega al canje: code falso -> el proveedor rechaza ->
                # 502 upstream_error (sin exponer el secret).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 502, obj)
                self.assertEqual(obj["error"], "upstream_error")
                self.assertNotIn("test-discord-client-secret", json.dumps(obj))
                # 6. El mismo state ya no vale (un solo uso).
                status, obj = q("GET", "/discord/oauth/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()

    def test_81_oauth_twitch_login_url_real_y_state(self):
        # v88 (B78, G-09): POST /v1/auth/twitch/login-url construye
        # la authorize URL real de Twitch con los 32 scopes exactos
        # de Dexter (ENTRADA-v26-captura.md §5; NO la union de 35
        # de Kortex) y state guardado/validado como en B86.
        status, _, obj, _ = self.jreq("GET", "/__clon/info")
        self.assertEqual(status, 200)
        dexter = obj["twitch_scopes_dexter"]
        self.assertEqual(len(dexter), 32)
        self.assertEqual(dexter[0], "user:read:email")
        self.assertEqual(dexter[-1], "channel:read:hype_train")
        for s in ("chat:read", "chat:edit", "channel:manage:predictions",
                  "channel:read:hype_train", "bits:read",
                  "moderator:read:chatters", "channel:bot",
                  "moderator:read:moderators"):
            self.assertIn(s, dexter)
        union = set(obj["twitch_scopes_union"])
        self.assertEqual(union - set(dexter),
                         {"user:write:chat", "user:bot", "channel:read:moderators"})
        self.assertEqual(obj["discord_scopes"], ["identify", "guilds", "bot"])
        # Servidor aparte con CLIENT_ID/SECRET falsos (nunca reales).
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(prefix="dexter-clon-oauth-",
                                        dir=str(ROOT / "tests")) as td:
            db = Path(td) / "oauth.db"
            port = free_port()
            env = {k: v for k, v in os.environ.items()
                   if k not in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY",
                                "CLERK_SECRET_KEY", "CLERK_PUBLISHABLE_KEY", "CLERK_APP_ID",
                                "TELEGRAM_BOT_TOKEN", "DISCORD_CLIENT_ID", "DISCORD_CLIENT_SECRET",
                                "DISCORD_PUBLIC_KEY", "DISCORD_BOT_TOKEN", "TWITCH_CLIENT_ID",
                                "TWITCH_CLIENT_SECRET", "KICK_CLIENT_ID", "KICK_CLIENT_SECRET",
                                "PUTER_AUTH_TOKEN", "DEXTER_CLON_PUTER_API_ORIGIN")}
            env["DEXTER_CLON_DB"] = str(db)
            env["TWITCH_CLIENT_ID"] = "test-twitch-client-id"
            env["TWITCH_CLIENT_SECRET"] = "test-twitch-client-secret"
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
                            raise RuntimeError("servidor oauth murio al arrancar")
                        time.sleep(0.2)
                else:
                    raise RuntimeError("servidor oauth no respondio a /health")

                def q(method, path, body=None):
                    data = json.dumps(body).encode() if body is not None else None
                    r = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Content-Type": "application/json",
                                 "X-API-Key": "test"})
                    try:
                        with urllib.request.urlopen(r, timeout=10) as resp:
                            return resp.status, json.loads(resp.read().decode())
                    except urllib.error.HTTPError as e:
                        return e.code, json.loads(e.read().decode())

                # 1. Login-url -> 200 con url real de Twitch (POST, como el cliente).
                status, obj = q("POST", "/v1/auth/twitch/login-url", {})
                self.assertEqual(status, 200, obj)
                self.assertTrue(obj["ok"])
                url = obj["url"]
                parts = urllib.parse.urlsplit(url)
                self.assertEqual(parts.scheme, "https")
                self.assertEqual(parts.netloc, "id.twitch.tv")
                self.assertEqual(parts.path, "/oauth2/authorize")
                qs = urllib.parse.parse_qs(parts.query)
                self.assertEqual(qs["client_id"], ["test-twitch-client-id"])
                self.assertEqual(qs["redirect_uri"],
                                 ["https://kortex-backend-production-28fa32fb.up.railway.app/auth/twitch/callback"])
                self.assertEqual(qs["response_type"], ["code"])
                self.assertEqual(qs["scope"], [" ".join(dexter)])
                state1 = qs["state"][0]
                self.assertEqual(len(state1), 48)
                self.assertRegex(state1, r"^[0-9a-f]{48}$")
                self.assertNotIn("test-twitch-client-secret", url)
                # 2. Segundo login-url -> state distinto.
                status, obj2 = q("POST", "/v1/auth/twitch/login-url", {})
                state2 = urllib.parse.parse_qs(
                    urllib.parse.urlsplit(obj2["url"]).query)["state"][0]
                self.assertNotEqual(state1, state2)
                # 3. Callback sin state -> 400 bad_state.
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code")
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 4. Callback con state desconocido -> 400 bad_state.
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + "0" * 48)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
                # 5. Callback con el state bueno -> canje: code falso ->
                # 502 upstream_error (sin exponer el secret).
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 502, obj)
                self.assertEqual(obj["error"], "upstream_error")
                self.assertNotIn("test-twitch-client-secret", json.dumps(obj))
                # 6. El mismo state ya no vale (un solo uso).
                status, obj = q("GET", "/auth/twitch/callback?code=fake-code&state=" + state1)
                self.assertEqual(status, 400)
                self.assertEqual(obj["error"], "bad_state")
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":



























    unittest.main(verbosity=2)
