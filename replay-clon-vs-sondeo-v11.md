# Replay completo clon vs sondeo — v11 bloque 1

**RECONSTRUIDO, no el backend real.** Fecha: 2026-12-06. Base: clon v10
(`server.py` SIN CAMBIOS desde v8, md5 `1ce6217fb4d6ce2e378ac34857b1316d`,
`VERSION dexter-clon-backend-v8`, 299 endpoints, tests 94/94 en v10).
**Ninguna petición al backend real**: los datos reales son los ya
capturados en `../dexter-forense/captura-total/sondeo-backend/resultados.json`
(296 entradas) + sus ficheros de respuesta en `respuestas/`.

## Método

Script: `replay-v11/replay.py` (stdlib; la X-API-Key fallback se extrae
de `main.js` solo a memoria, nunca se imprime ni se escribe).

- Por cada una de las 296 entradas del sondeo se lanza la misma petición
  contra el clon local: mismo método, misma ruta (con `test-id-0001`),
  mismo cuerpo (reconstruido con la misma `build_body()` de `sondeo.py`
  desde `contrato.json`; `device_id` fijo `0123456789…abcdef`, 32 hex,
  determinista en vez del aleatorio del sondeo) y mismas cabeceras
  (`X-API-Key` + `Dexter/3.5.3` en el barrido principal; sin clave en
  H01/H05/H06/H07/U01a/U01b/U03/T04; `Accept: text/event-stream` en
  B91a/B91b; `Accept`+`User-Agent` mínimos en T01/T03 — igual que en
  `sondeo.py` / `sondeo_extra.py`).
- Cuerpo real de referencia: fichero `.body` / `.curl-body` de
  `respuestas/` **exigiendo sha256 == `body_sha256` de `resultados.json`**;
  si no hay fichero con sha válido, `resumen` solo si su sha coincide.
  Dos defectos de datos encontrados y tratados (ver §5).
- Dos pasadas con clon fresco cada una (proceso + BD temporal nuevos,
  puertos 18081 dev y 18082 strict, parados al final, puertos libres
  confirmados): **dev** (defecto) y **STRICT_AUTH=1**. Un clon fresco por
  pasada implica un solo hit por bucket RL: `remaining = limit-1`,
  `reset = 60` en el clon. Los valores `remaining`/`reset` del real
  varían por tráfico real, así que la comparación RL es de **clase**:
  presencia de `x-ratelimit-*` + valor de `limit` (no `remaining`/`reset`).
- Clasificación: **EXACTO** (mismo status + cuerpo byte-idéntico +
  RL presencia/límite iguales) / **CLASE** (mismo status, misma forma
  tras enmascarar valores vivos: `uptime_s`, `timestamp`, `ts`, `t`,
  `request_id`) / **DIVERGENTE** (status o forma distintos, con causa) /
  **NO_COMPARABLE** (sin dato real: timeout, host externo, WS).
- Equivalencias locales para entradas fuera del host backend (rutas
  locales del clon documentadas en `server.py`): H05/H06 →
  `/widgets/health`; U01a → `/updater/latest.yml`; U01b →
  `/updater/app-update.yml`; U03 → `/updater/renderer/manifest.json`
  (sobre firmado, no `/updater/ota-manifest.json`: el sondeo U03 pidió
  `{R2}/prod/renderer/manifest.json`); T01 →
  `/api/4512100240130048/envelope/`; T03 → `/v1/event`;
  T04 → `/cdn-cgi/trace`.

## Conteos

| modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE | total |
|---|---|---|---|---|---|
| dev | 98 | 3 | 177 | 18 | 296 |
| strict (STRICT_AUTH=1) | 256 | 3 | 19 | 18 | 296 |

- **CLASE (3, en ambos modos)**: H01 (`uptime_s` vivo), H05 y H06
  (`timestamp` vivo). Todo lo demás comparable es byte-idéntico o
  divergente; no hay ningún otro cuerpo con valores vivos.
- **Dev → strict: 158 divergencias se cierran** (todas 401 del real
  que el modo dev responde 200/201/404/400/501 por diseño). Desglose
  dev de los 401 reales sin correspondencia: (401→200)×92,
  (401→201)×45, (401→404)×12, (401→400)×6, (401→501)×4 = 159, de los
  que solo T01 queda divergente en strict (es Sentry, no el backend;
  ver §4). **El modo STRICT_AUTH reproduce los 401 exactos en 158/158
  endpoints de la tabla** (`auth/401-observados.json`).
- **RL**: presencia+límite correctos en todos los EXACTO/CLASE. Solo
  10 filas con `rl_ok = false` (ambos modos): B05, B10, B11, B50, B75,
  B143, B151, B175 (el real 400 de validación NO lleva RL y el clon
  emite RL en su 200/201/`bad_body`; se cierran con el parche P1, que
  devuelve esos 400 con `ratelimit=False`), T01 (Sentry sin RL vs
  intake local con RL; sin parche) y U01b (R2 sin RL vs clon con RL;
  se cierra con el parche P5, `api_headers=False`).
- `x-request-id`: presente en el clon en todas las respuestas de la
  app; ausente (como en el real) solo en H05/H06, T04, U01a y U03
  (superficies de otro servicio, `api_headers=False` por diseño).
- Los 15 endpoints del contrato no sondeados quedan NO_COMPARABLE
  (sin dato real): R01, R02, C01, C02, C04, C05, C06, T02, U01, U02,
  U04, U05, W03, W04, W07 (apéndice A). U02 queda parcialmente
  cubierto: U01b ejercita su rama de fichero desconocido.

## Divergencias en strict (19): causas

### Grupo V — validación (13): UNA sola causa, parche P1

B05, B10, B11, B44, B45, B50, B74, B75, B143, B151, B170, B175, B189.
En los 13 el real devuelve 400 `VALIDATION_FAILED` con `issues[]`
exactos y el clon devuelve 200/201 (7 casos: B10, B11, B50, B75,
B143, B151, B175), 400 con `issues[]` incompletos (5 casos: B44,
B45, B74, B170, B189) o 400 `bad_body` (1 caso: B05, el genérico
PATCH exige `{id}` en ruta antes de validar).

Causa raíz única, verificada en el código: `_validar()` en
`server.py:301` aplica `invalid_value` **solo si el campo está
presente** (`if v is not _AUSENTE and v not in values`), pero el
servidor real emite `invalid_value` **también con el campo ausente**:
con cuerpo `{}` el real devuelve `/action invalid_value` (B44),
`/step` + `/status invalid_value` (B05), `/provider invalid_value`
con **sin cuerpo** (B10/B11). Las plantillas de los 13 ya existen
completas en `datos/validacion-observada.json` (60 entradas, sin
cambios necesarios): el motor es lo único que falla.

Simulación `replay-v11/sim-parche-p1.py` (importa el motor real y
ejecuta la variante parcheada en memoria sobre los 60 endpoints con
los mismos cuerpos del replay, sin tocar `server.py`):

- motor actual: **47/60** exactos; fallan los 13 listados.
- motor parcheado: **60/60 exactos, 0 regresiones** en los otros 47.

### B178 — 404 genérico vs 404 NestJS (parche P2)

Real 404, 92 B exactos:
`{"message":"Route POST:/v1/screen-watchtest not found","error":"Not Found","statusCode":404}`.
Clon 404 con forma propia `{"ok":false,"error":"ruta_no_encontrada",...}`.
La ruta `/v1/screen-watchtest` (typo del sondeo, sin `?query=test`)
no está en el router, así que cae en `_not_found()` genérico; las
rutas inexistentes **dentro** del contrato (B09, B61, B121, B186,
B209, B215, B216) y B178-corr (`/v1/screen-watch?query=test`) ya
devuelven el cuerpo NestJS exacto vía `_ruta_no_existe()` y son
EXACTO. Sin RL en ambos (404 de router), correcto.

### H07 — OPTIONS sin Origin (parche P3)

Real: OPTIONS `/v1/me` sin `Origin` ni
`Access-Control-Request-Method` → **400, 25 B, `text/plain`,
`Invalid Preflight Request`**, con `x-api-version` + `x-request-id`
y sin RL. Clon `do_OPTIONS()`: siempre **204**. Caso con `Origin`
NO VERIFICADO (el sondeo nunca lo envió; CORS sigue en la lista de
no verificados de v10): el parche solo cambia el caso sin `Origin`.

### W01 — overlay designer (parche P4)

Real: GET `/v1/designer/a/test-id-0001?w=800` → **404, 0 bytes**,
con RL 600/599/60 y `x-api-version`/`x-request-id`. Clon: **200**
con un mock JSON reconstruido (`_especial`, rama W01). El mock
existe para desarrollo local; el parche lo hace fiel al real a costa
de perder el mock (decisión del coordinador).

### U01b — 404 HTML de R2 (parche P5)

Real: GET `{R2}/prod/app-update.yml` → **404, 27.150 B, página HTML
genérica de Cloudflare R2** (`text/html`, sin `x-*`, sin RL; sha
verificado contra `resultados.json`). Clon `/updater/app-update.yml`
(rama U02, fichero desconocido) → **404 JSON 98 B
`recurso_no_encontrado`**, con RL y `x-*`. La página es genérica de
Cloudflare (solo URLs públicas de documentación de Cloudflare, sin
secretos) y puede guardarse como dato.

### T01 y T04 — sin parche (deliberado)

- **T01**: el real es **Sentry** (401 `bad envelope authentication
  header`, sin RL); el clon es un intake local (`200 {ok, almacenado,
  bytes}`, con RL) por diseño. No es el mismo servicio; igualarlo
  rompería el intake local. Sin parche.
- **T04**: el real es la traza viva de Cloudflare (266 B: `fl`, `h`,
  `ip`, `ts`, `uag`, `colo`… con valores vivos); el clon sirve una
  traza reconstruida (157 B, `uag=dexter-clon-backend-v1`, línea
  `# RECONSTRUIDO…`). Los valores vivos no se pueden igualar. Sin
  parche.

## Parches propuestos (SIN aplicar; los aplica el coordinador)

### P1 — `invalid_value` también en ausente (cierra 13/19)

Un cambio en `server.py`, función `_validar` (línea 338; ancla única
verificada con grep: 1 ocurrencia de `elif kw == "invalid_value":`),
más una línea del docstring (línea 309, única). Sin cambios de datos
(la tabla de 60 ya está completa) ni del `assert len(VALIDACION)==60`.

```diff
--- a/server.py
+++ b/server.py
@@
     Semantica derivada de lo observado (ver datos/validacion-observada.json):
       invalid_type 'received undefined' = campo requerido (falta -> 400);
-      invalid_value = enum, solo si el campo esta presente;
+      invalid_value = enum, tambien con el campo ausente (observado
+      en el replay v11: B44 /action con cuerpo {} -> invalid_value,
+      B05 /step+/status con {}, B10/B11 /provider sin cuerpo);
       too_small / invalid_format = solo si presente y viola la regla;
       custom = solo con cuerpo vacio.
     """
@@
         elif kw == "invalid_value":
-            if v is not _AUSENTE and v not in iss["params"]["values"]:
+            # OBSERVADO (replay v11): el real emite invalid_value tambien
+            # con el campo AUSENTE (B44 /action con cuerpo {}).
+            if v is _AUSENTE or v not in iss["params"]["values"]:
                 issues.append(iss)
```

Efecto verificado por simulación: 60/60 exactos, 0 regresiones; en
el replay, los 13 pasan a EXACTO en ambos modos y sus 8 RL
divergentes se cierran (el 400 de validación se envía con
`ratelimit=False`). Riesgo: un campo enum opcional ausente en una
llamada legítima pasaría a 400 — pero eso es exactamente lo observado
en el real para estos 60 esquemas; ningún otro endpoint cambia
(los 47 exactos siguen exactos en la simulación).

### P2 — 404 NestJS para rutas `/v1/*` fuera del router (cierra B178)

En `_dispatch`, el `else` final de la cadena `route is None`
(`server.py:956-958`; ancla desambiguada por el contexto del bloque
`/updater/renderer/files/` que la precede; hay 3 llamadas a
`self._not_found()` en el fichero: 957, 1086, 1107 — solo se toca la
de 957):

```diff
             else:
-                self._not_found()
+                if path.startswith("/v1/"):
+                    # OBSERVADO (replay v11, B178): ruta /v1/* fuera del
+                    # router -> 404 NestJS exacto, sin RL.
+                    self._send_json(404, self._ruta_no_existe(self.command, path))
+                else:
+                    self._not_found()
             return
```

No rompe tests: `test_10` usa `/no-existe` (raíz, sigue forma del
clon); los tests de `/v1/no-existe-xyz` solo afirman status 404,
`x-api-version` y ausencia de RL, todo intacto (la ruta no está en
el router, `_rl_key` es `None`).

### P3 — OPTIONS sin `Origin` → 400 (cierra H07)

En `do_OPTIONS` (`server.py:871`, único):

```diff
     def do_OPTIONS(self):
+        if not self.headers.get("Origin"):
+            # OBSERVADO (replay v11, H07): preflight sin Origin ->
+            # 400 "Invalid Preflight Request" (25 B, text/plain), con
+            # x-api-version + x-request-id, sin RL. Con Origin el
+            # comportamiento sigue NO VERIFICADO.
+            body = b"Invalid Preflight Request"
+            self.send_response(400)
+            self.send_header("Content-Type", "text/plain")
+            self.send_header("Content-Length", str(len(body)))
+            self.send_header("x-api-version", "v1")
+            self.send_header("x-request-id", str(uuid.uuid4()))
+            self.send_header("Access-Control-Allow-Credentials", "true")
+            self.send_header("Access-Control-Expose-Headers",
+                             "X-Request-Id, X-API-Version")
+            self.end_headers()
+            self.wfile.write(body)
+            return
         self.send_response(204)
         self.send_header("Content-Length", "0")
```

**Requiere actualizar el test** que afirma 204 para OPTIONS
`/v1/me` sin `Origin` (tests ~1008: `hdrs("/v1/me", "OPTIONS")`):
ese caso debe enviar `{"Origin": "https://example.invalid"}` para
seguir esperando 204, y añadirse un caso sin `Origin` que espere
400 + cuerpo exacto. La disyuntiva `Origin` vs
`Access-Control-Request-Method` como disparador no se puede resolver
con el dato observado (el sondeo no envió ninguno de los dos);
se eligió `Origin` (estándar preflight; el real varía por `Origin`).

### P4 — W01 → 404 vacío (cierra W01; con coste)

En `_especial`, rama W01 (`server.py:1358`, única):

```diff
         if eid == "W01":  # GET /v1/designer/a/{id}
-            rid = params.get("p0", "")
-            self._send_json(200, {
-                "ok": True, "id": rid, "reconstruido": True,
-                "html": "<!-- MOCK: widget designer reconstruido; el HTML real lo sirve el backend -->",
-                "nota": "Respuesta RECONSTRUIDA (MOCK). El widget real depende del backend Dexter."})
+            # OBSERVADO (replay v11, W01): el real devuelve 404 con
+            # 0 bytes (con RL 600/599/60 y x-*). Elimina el mock local.
+            self._send_bytes(404, b"", "application/json; charset=utf-8")
             return
```

`_send_bytes` con `api_headers` por defecto emite `x-api-version`,
`x-request-id` y RL (la ruta tiene `_rl_key`); en clon fresco el
primer hit da 599/60, igual que el real observado. Matiz cosmético:
el real no envía `Content-Type` con cuerpo vacío; el clon sí
(`_send_bytes` siempre lo pone). Sin impacto en tests (`test_14`
acepta 404 con cuerpo no-JSON para W01).

### P5 — 404 HTML de R2 para fichero desconocido del updater (cierra U01b)

1. Guardar la página capturada como dato (sin secretos; solo URLs
   públicas de Cloudflare):
   `cp ../dexter-forense/captura-total/sondeo-backend/respuestas/updater/U01b-get-pub-74bbdb71b8694c30a1d545f83a85ed5e-r2-dev-prod-app-update-yml.body datos/r2-404.html`
   (27.150 B, sha256 verificado contra `resultados.json`).
2. En `_updater`, rama U02 (`server.py:1724-1726`, ancla única
   `Archivo no presente en el manifiesto OTA.`):

```diff
             f = OTA_BY_PATH.get(archivo) or OTA_BY_BASE.get(archivo)
             if f is None:
-                self._send_json(404, {"ok": False, "error": "recurso_no_encontrado",
-                                      "detalle": "Archivo no presente en el manifiesto OTA."})
+                # OBSERVADO (replay v11, U01b): R2 devuelve su pagina
+                # 404 HTML generica (27.150 B), sin x-* ni RL.
+                self._send_bytes(404, R2_404_HTML_BYTES, "text/html",
+                                 api_headers=False)
                 return
```

con la carga del dato junto a `LATEST_YML_BYTES` (mismo patrón que
`latest.yml.real`, con assert de longitud 27150 y de sha256).
Alcance: solo la rama U02 (fichero desconocido); la rama
`/updater/renderer/files/` con sha desconocido y U04 quedan como
están (sin dato real). No rompe tests (`test_14` acepta 404 no-JSON).

## Defectos de datos del sondeo encontrados (no del clon)

1. **B244**: `body_sha256` en `resultados.json` está **truncado**
   (`0780982e4f1fadae...`, 19 caracteres; único caso entre 296).
   El cuerpo real completo existe (`.curl-body`, 277.253 B, sha
   `0780982e…f3f24c`, idéntico a `datos/templates-reales.json`).
   El replay lo resolvió por prefijo y el clon es **EXACTO**
   (277.253 B byte-idénticos).
2. **B187**: `body_sha256` en `resultados.json` es el sha de la
   cadena vacía (`e3b0c442…`) con `bytes: 228`: corresponde al
   primer intento (timeout, 0 B leídos), no al reintento. El cuerpo
   real es el `.retry-body` (228 B, sha `b4fafa14…` en su
   `.retry-meta`), y el reintento se hizo con cuerpo `{}` (no con
   el cuerpo del contrato `{"key":"test"}`). El replay envía `{}` y
   resuelve el cuerpo desde el `.retry-body`: **EXACTO** en ambos
   modos (el motor actual ya lo reproduce; la simulación lo confirma
   60/60 con el parche y 47/60 sin él por los otros 13).

## Qué queda NO VERIFICADO

- Los 15 endpoints del contrato sin sondeo (apéndice A) y los 18
  NO_COMPARABLE del replay (hosts externos, timeouts, WS OBS).
- `remaining`/`reset` exactos bajo tráfico real (comparación solo
  de presencia+límite, por diseño).
- Comportamiento con sesión real (Bearer Clerk válido): el replay es
  sin Bearer, como el sondeo. Con Bearer, los 27 S200 y los 159 de
  la tabla 401 pueden divergir (rama incondicional del clon, anotado
  en v7); solo javier puede verificarlo.
- OPTIONS con `Origin` (H07), 429 real, Docker, voz/STT/TTS
  (lista acumulada de v10, sin cambios).

## Archivos

- `replay-v11/replay.py` — script del replay (2 pasadas, dev+strict).
- `replay-v11/resultados-replay.json` — 592 filas (296 × 2 modos) con
  status/cuerpo/sha/RL de ambos lados y clasificación.
- `replay-v11/sim-parche-p1.py` — simulación del parche P1 (60/60).
- `replay-v11/replay-dev.db`, `replay-v11/replay-strict.db` — BD
  temporales de cada pasada (clon fresco por pasada).
- `server.py` NO modificado (md5 `1ce6217fb4d6ce2e378ac34857b1316d`
  verificado antes y después). Puertos 18081/18082 libres al final.

## Tabla completa de clasificación (296 filas del sondeo)

Clase dev / clase strict por entrada. Motivo = motivo de la fila
strict (si dev difiere, se indica entre paréntesis). La tabla tiene
295 pares (id, url) para 296 entradas del sondeo: B264 está
duplicado en `resultados.json` (dos entradas idénticas,
`ws://127.0.0.1:4455`, una de `sondeo.py` y otra de
`sondeo_extra.py`; ambas NO_COMPARABLE).

| ID | Método | Ruta local | Real | Dev | Strict | Clase dev | Clase strict | Motivo |
|---|---|---|---|---|---|---|---|---|
| B01 | GET | `/v1/me` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B02 | POST | `/v1/user/twitch-scope-prompt` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B03 | POST | `/v1/user/onboarding-complete` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B04 | GET | `/v1/user/onboarding-progress` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B05 | PATCH | `/v1/user/onboarding-progress` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | claves real-solo=['issues'] clon-solo=['detalle']; error: real='"VALIDATION_FAILED"' clon='"bad_body"' |
| B06 | PATCH | `/v1/user/onboarding-state` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B07 | GET | `/v1/integrations` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B08 | GET | `/v1/integrations/settings` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B09 | PATCH | `/v1/integrations/test-id-0001` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B10 | POST | `/v1/integrations/test-id-0001/connect` | 400 | 200 | 200 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 200 |
| B11 | POST | `/v1/integrations/test-id-0001/disconnect` | 400 | 200 | 200 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 200 |
| B12 | GET | `/v1/gmail/drafts/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B13 | PATCH | `/v1/gmail/drafts/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B14 | POST | `/v1/gmail/drafts/test-id-0001/send` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B15 | POST | `/v1/gmail/drafts/test-id-0001/discard` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B16 | GET | `/v1/templates` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B17 | POST | `/v1/templates` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B18 | PATCH | `/v1/templates/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B19 | DELETE | `/v1/templates/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B20 | GET | `/v1/music/playlists` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B21 | POST | `/v1/music/playlists` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B22 | GET | `/v1/music/playlists/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B23 | PATCH | `/v1/music/playlists/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B24 | DELETE | `/v1/music/playlists/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B25 | POST | `/v1/music/playlists/test-id-0001/tracks` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B26 | PUT | `/v1/music/playlists/test-id-0001/order` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B27 | DELETE | `/v1/music/playlists/test-id-0001/tracks/test-track-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B28 | PATCH | `/v1/music/playlists/test-id-0001/tracks/test-track-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B29 | POST | `/v1/music/tracks/test-id-0001/resolve` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B30 | POST | `/v1/music/tracks/search` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B31 | POST | `/v1/music/import/youtube` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B32 | POST | `/v1/music/import/screenshots` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B33 | GET | `/v1/analytics/channel?from=2026-01-01&to=2026-01-02&platform=twitch` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B34 | GET | `/v1/analytics/recent-streams?limit=1&from=2026-01-01&to=2026-01-02&platform=twitch` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B35 | GET | `/v1/analytics/stream/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B36 | POST | `/v1/analytics/streams/test-id-0001/rerun` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B37 | GET | `/v1/moderation/config` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B38 | PATCH | `/v1/moderation/config` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B39 | GET | `/v1/moderation/blacklist` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B40 | POST | `/v1/moderation/blacklist/add` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B41 | POST | `/v1/moderation/blacklist/add-many` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B42 | DELETE | `/v1/moderation/blacklist/delete/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B43 | GET | `/v1/moderation/ai-rules` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B44 | POST | `/v1/moderation/ai-rules/add` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | issues: real='[{"keyword": "invalid_type", "instancePath": "/rule", "schemaPath": "#/rule/invalid_type", "message": "Invalid input: ex' clon='[{"keyw… |
| B45 | PATCH | `/v1/moderation/ai-rules/test-id-0001` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | issues: real='[{"keyword": "invalid_type", "instancePath": "/rule", "schemaPath": "#/rule/invalid_type", "message": "Invalid input: ex' clon='[{"keyw… |
| B46 | DELETE | `/v1/moderation/ai-rules/delete/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B47 | GET | `/v1/chat-assist` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B48 | PATCH | `/v1/chat-assist/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B49 | GET | `/v1/chat-assist/events` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B50 | POST | `/v1/chat-assist/events` | 400 | 201 | 201 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 201 |
| B51 | PATCH | `/v1/chat-assist/events/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B52 | DELETE | `/v1/chat-assist/events/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B53 | POST | `/v1/chat-assist/control` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B54 | POST | `/v1/chat-assist/speech/test-id-0001/claim` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B55 | POST | `/v1/chat-assist/speech/test-id-0001/ack` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B56 | POST | `/v1/chat-assist/speech/release` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B57 | POST | `/v1/stream-health/snapshot` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B58 | POST | `/v1/orchestrator/interpret` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B59 | POST | `/v1/orchestrator/transcript-turn` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B60 | GET | `/v1/orchestrator/jobs/test-job-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B61 | GET | `/v1/orchestrator/websearch-job/test-id-0001` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B62 | POST | `/v1/orchestrator/obs-exec-report` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B63 | POST | `/v1/orchestrator/youtube-exec-report` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B64 | POST | `/v1/orchestrator/desktop-exec-report` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B65 | GET | `/v1/orchestrator/realtime-context/assistant-settings` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B66 | GET | `/v1/orchestrator/realtime-context/streamer-profile` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B67 | GET | `/v1/orchestrator/realtime-context/community-profile` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B68 | GET | `/v1/orchestrator/realtime-context/user-profile` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B69 | GET | `/v1/orchestrator/realtime-context/short-term` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B70 | GET | `/v1/orchestrator/realtime-context/dexter-context` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B71 | GET | `/v1/orchestrator/realtime-context/execution-history` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B72 | GET | `/v1/orchestrator/realtime-context/feature-discovery` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B73 | GET | `/v1/orchestrator/realtime-context/stream-manager` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B74 | POST | `/v1/desktop/apps-snapshot` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | issues: real='[{"keyword": "invalid_type", "instancePath": "/device_id", "schemaPath": "#/device_id/invalid_type", "message": "Invalid' clon='[{"keyw… |
| B75 | POST | `/v1/desktop/obs-status` | 400 | 201 | 201 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 201 |
| B76 | POST | `/v1/desktop/obs-summary` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B77 | POST | `/v1/desktop/ui-updates` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B78 | POST | `/v1/auth/twitch/login-url` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B79 | DELETE | `/v1/auth/twitch/disconnect` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B80 | POST | `/v1/auth/kick/login-url` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B81 | DELETE | `/v1/auth/kick/disconnect` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B82 | GET | `/v1/telegram/status` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B83 | POST | `/v1/telegram/connect` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B84 | POST | `/v1/telegram/disconnect` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B85 | GET | `/v1/discord/status?refresh=1` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B86 | GET | `/v1/discord/oauth/start` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B87 | GET | `/v1/discord/channels?guild_id=test-guild-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B88 | POST | `/v1/discord/disconnect` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B89 | POST | `/v1/access/status` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B90 | POST | `/v1/events/ticket` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B91 | GET | `/v1/events?ticket=test-ticket-0001` | 401 | 401 | 401 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B92 | POST | `/v1/execute/step` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B93 | POST | `/v1/execute/music/resolve` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B94 | POST | `/v1/execute/report` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B95 | POST | `/v1/execute/tool-log` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B96 | POST | `/v1/dexter-chat/messages` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B97 | POST | `/v1/dexter-chat/voice-turn` | 401 | 501 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 501] |
| B98 | POST | `/v1/dexter-chat/voice-turn/usage` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B99 | POST | `/v1/dexter-chat/answers` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B100 | POST | `/v1/dexter-chat/runs/test-id-0001/cancel` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B101 | GET | `/v1/dexter-chat/desktop-requests/pending` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B102 | POST | `/v1/dexter-chat/desktop-requests/test-id-0001/claim` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B103 | POST | `/v1/dexter-chat/desktop-requests/test-id-0001/result` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B104 | POST | `/v1/dexter-chat/lines` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B105 | POST | `/v1/dexter-chat/notifications/test-id-0001/show` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B106 | POST | `/v1/dexter-chat/leo/test-id-0001/show` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B107 | POST | `/v1/dexter-chat/unprompted` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B108 | POST | `/v1/dexter-chat/transcribe` | 401 | 501 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 501] |
| B109 | POST | `/v1/realtime/client-secret?purpose=read_aloud` | 401 | 501 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 501] |
| B110 | POST | `/v1/realtime/usage` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B111 | POST | `/v1/vision/screen` | 401 | 501 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 501] |
| B112 | GET | `/v1/stream-manager/prep` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B113 | POST | `/v1/stream-manager/scan` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B114 | GET | `/v1/stream-manager/state` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B115 | POST | `/v1/stream-manager/intro` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B116 | POST | `/v1/stream-manager/moment` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B117 | POST | `/v1/stream-manager/moment/heard` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B118 | POST | `/v1/stream-manager/went-live` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B119 | POST | `/v1/stream-manager/setup-snapshot` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B120 | POST | `/v1/stream-manager/did` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B121 | POST | `/v1/stream-manager/test` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B122 | GET | `/v1/stream-panel/channel` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B123 | PATCH | `/v1/stream-panel/channel` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B124 | GET | `/v1/stream-panel/categories?query=test` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B125 | GET | `/v1/stream-panel/automations` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B126 | GET | `/v1/stream-panel/log?limit=1&since=2026-01-01` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B127 | POST | `/v1/stream-panel/lease` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B128 | DELETE | `/v1/stream-panel/lease` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B129 | GET | `/v1/stream-panel/chat/recent?limit=1` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B130 | GET | `/v1/stream-panel/vision/recent?limit=1` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B131 | POST | `/v1/stream-panel/chat/send` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B132 | GET | `/v1/stream-panel/chat-stats?platform=twitch` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B133 | GET | `/v1/stream-panel/stream-stats` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B134 | POST | `/v1/twitch/chat/send` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B135 | GET | `/v1/giveaways/state` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B136 | POST | `/v1/giveaways/start` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B137 | POST | `/v1/giveaways/stop` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B138 | POST | `/v1/giveaways/reroll` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B139 | GET | `/v1/polls/state` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B140 | POST | `/v1/polls/start` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B141 | POST | `/v1/polls/stop` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B142 | GET | `/v1/reminders` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B143 | POST | `/v1/reminders` | 400 | 201 | 201 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 201 |
| B144 | DELETE | `/v1/reminders/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B145 | GET | `/v1/notifications?unread=false&limit=1` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B146 | POST | `/v1/notifications/test-id-0001/read` | 500 | 500 | 500 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B147 | POST | `/v1/notifications/read-all` | 500 | 500 | 500 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B148 | POST | `/v1/notifications/test-id-0001/dismiss` | 500 | 500 | 500 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B149 | POST | `/v1/notifications/dismiss-all` | 500 | 500 | 500 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B150 | GET | `/v1/notifications/preferences` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B151 | PUT | `/v1/notifications/preferences/test-id-0001` | 400 | 200 | 200 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 200 |
| B152 | GET | `/v1/timers/all` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B153 | POST | `/v1/timers/create` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B154 | PATCH | `/v1/timers/update/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B155 | DELETE | `/v1/timers/delete/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B156 | GET | `/v1/scheduled-actions` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B157 | POST | `/v1/scheduled-actions` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B158 | DELETE | `/v1/scheduled-actions/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B159 | GET | `/v1/scheduled-actions/claimable` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B160 | POST | `/v1/scheduled-actions/test-id-0001/claim` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B161 | POST | `/v1/scheduled-actions/test-id-0001/result` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B162 | GET | `/v1/workflows` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B163 | POST | `/v1/workflows` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B164 | GET | `/v1/workflows/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B165 | PUT | `/v1/workflows/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B166 | DELETE | `/v1/workflows/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B167 | POST | `/v1/workflows/test-id-0001/duplicate` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B168 | POST | `/v1/workflows/draft` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B169 | GET | `/v1/workflows/capabilities` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B170 | POST | `/v1/workflows/runs` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | issues: real='[{"keyword": "invalid_type", "instancePath": "/workflow_id", "schemaPath": "#/workflow_id/invalid_type", "message": "Inv' clon='[{"keyw… |
| B171 | PATCH | `/v1/workflows/runs/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B172 | GET | `/v1/assistant-settings` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B173 | PATCH | `/v1/assistant-settings` | 401 | 400 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 400] |
| B174 | POST | `/v1/assistant-chat/summarize` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B175 | POST | `/v1/diagnostics/report` | 400 | 201 | 201 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 201 |
| B176 | POST | `/v1/diagnostics/upload` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B177 | POST | `/v1/wakeword/samples` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B178 | POST | `/v1/screen-watchtest` | 404 | 404 | 404 | DIVERGENTE | DIVERGENTE | claves real-solo=['message', 'statusCode'] clon-solo=['clon', 'nota', 'ok']; error: real='"Not Found"' clon='"ruta_no_encontrada"' |
| B179 | GET | `/v1/game/shoot-dexter/board?difficulty=easy` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B180 | POST | `/v1/game/shoot-dexter/runs` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B181 | POST | `/v1/game/shoot-dexter/scores` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B182 | GET | `/v1/founding/me` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B183 | POST | `/v1/founding/discord/start` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B184 | POST | `/v1/founding/discord/typed` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B185 | POST | `/v1/founding/welcome-seen` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B186 | GET | `/v1/feedback/checkin` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B187 | POST | `/v1/feedback/checkin/heard` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B188 | GET | `/v1/feedback/survey` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B189 | POST | `/v1/feedback/survey` | 400 | 400 | 400 | DIVERGENTE | DIVERGENTE | issues: real='[{"keyword": "invalid_value", "instancePath": "/version", "schemaPath": "#/version/invalid_value", "message": "Invalid i' clon='[{"keyw… |
| B190 | GET | `/v1/rewards?name=test` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B191 | POST | `/v1/rewards/code` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B192 | POST | `/v1/rewards/test-id-0001/choose` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B193 | POST | `/v1/rewards/chat` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B194 | GET | `/v1/rewards/status` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B195 | POST | `/v1/rewards/seen` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B196 | GET | `/v1/billing/me?fresh=false` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B197 | POST | `/v1/billing/checkout` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B198 | POST | `/v1/billing/portal` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B199 | GET | `/v1/billing/change-preview?plan=free&interval=day` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B200 | POST | `/v1/billing/change-plan` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B201 | POST | `/v1/billing/start-now` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B202 | POST | `/v1/billing/cancel` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B203 | POST | `/v1/billing/credits` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B204 | POST | `/v1/billing/resume` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B205 | POST | `/v1/billing/events` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B206 | POST | `/v1/billing/offers/test-id-0001/seen` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B207 | POST | `/v1/billing/offers/test-id-0001/close` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B208 | POST | `/v1/billing/offers/test-id-0001/claim` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B209 | POST | `/v1/agent/frontend-report` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B210 | POST | `/v1/greeting/compose` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B211 | POST | `/v1/greeting/spoke` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B212 | POST | `/v1/proactive/desktop-snapshot` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B213 | POST | `/v1/proactive/spoke` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B214 | GET | `/v1/streams/active` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B215 | GET | `/v1/beta-migration/status` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B216 | POST | `/v1/beta-migration/start` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B217 | GET | `/v1/commands` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B218 | POST | `/v1/commands` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B219 | PATCH | `/v1/commands/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B220 | DELETE | `/v1/commands/test-id-0001` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B221 | GET | `/v1/commands/placeholders` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B222 | GET | `/v1/widgets` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B223 | POST | `/v1/widgets` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B224 | PATCH | `/v1/widgets/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B225 | POST | `/v1/widgets/test-id-0001/rotate-token` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B226 | GET | `/v1/notes?test` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B227 | GET | `/v1/notes/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B228 | POST | `/v1/notes` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B229 | PATCH | `/v1/notes/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B230 | DELETE | `/v1/notes/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B231 | GET | `/v1/tasks?test` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B232 | GET | `/v1/designer/sessions` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B233 | POST | `/v1/designer/sessions` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B234 | GET | `/v1/designer/sessions/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B235 | PATCH | `/v1/designer/sessions/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B236 | DELETE | `/v1/designer/sessions/test-id-0001` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B237 | GET | `/v1/designer/sessions/test-id-0001/items?after=0&limit=1` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B238 | POST | `/v1/designer/sessions/test-id-0001/messages` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B239 | POST | `/v1/designer/sessions/test-id-0001/answers` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B240 | POST | `/v1/designer/sessions/test-id-0001/notes` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B241 | POST | `/v1/designer/runs/test-id-0001/cancel` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B242 | POST | `/v1/designer/runs/test-id-0001/continue` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B243 | GET | `/v1/designer/brand-kit` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B244 | GET | `/v1/designer/templates` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B245 | POST | `/v1/designer/templates/test-id-0001/add` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B246 | GET | `/v1/designer/templates/test-id-0001/preview` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B247 | POST | `/v1/designer/assets` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B248 | GET | `/v1/designer/elements` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B249 | DELETE | `/v1/designer/elements/test-id-0001` | 401 | 404 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 404] |
| B250 | PATCH | `/v1/designer/elements/test-id-0001/settings` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B251 | POST | `/v1/designer/elements/test-id-0001/test-event` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B252 | POST | `/v1/designer/elements/gone` | 401 | 201 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 201] |
| B253 | GET | `/v1/designer/library` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B254 | GET | `/v1/designer/legacy` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B255 | POST | `/v1/designer/legacy/test-id-0001/replace` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B256 | GET | `/v1/designer/widgets` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B257 | GET | `/v1/designer/widgets/test-id-0001` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B258 | POST | `/v1/designer/widgets/test-id-0001/actions` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B259 | GET | `/v1/designer/activity?reports=test` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B260 | GET | `/v1/designer/desktop-requests/pending` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B261 | POST | `/v1/designer/desktop-requests/test-id-0001/claim` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B262 | POST | `/v1/designer/desktop-requests/test-id-0001/result` | 401 | 200 | 401 | DIVERGENTE | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) [dev: DIVERGENTE: status real 401 vs clon 200] |
| B263 | GET | `/v1/health` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B264 | WS | `—` | None | — | — | NO_COMPARABLE | NO_COMPARABLE | sin dato real (status None/timeout/TCP) |
| H01 | GET | `/health` | 200 | 200 | 200 | CLASE | CLASE | misma forma tras enmascarar valores vivos |
| H02 | GET | `/v1/health` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| H03 | GET | `—` | 404 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo dexterbackend-production.up.railway.app (fuera del clon backend) |
| H04 | GET | `—` | None | — | — | NO_COMPARABLE | NO_COMPARABLE | sin dato real (status None/timeout/TCP) |
| H05 | GET | `/widgets/health` | 200 | 200 | 200 | CLASE | CLASE | misma forma tras enmascarar valores vivos |
| H06 | GET | `/widgets/health` | 200 | 200 | 200 | CLASE | CLASE | misma forma tras enmascarar valores vivos |
| H07 | OPTIONS | `/v1/me` | 400 | 204 | 204 | DIVERGENTE | DIVERGENTE | status real 400 vs clon 204 |
| H08 | POST | `/v1/access/status` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B91a | GET | `/v1/events?ticket=test-ticket-0001` | 401 | 401 | 401 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B91b | GET | `/v1/events` | 400 | 400 | 400 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| W01 | GET | `/v1/designer/a/test-id-0001?w=800` | 404 | 200 | 200 | DIVERGENTE | DIVERGENTE | status real 404 vs clon 200 |
| W07a | GET | `—` | 200 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo dexter.up.railway.app (fuera del clon backend) |
| W07b | GET | `—` | 404 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo dexter.up.railway.app (fuera del clon backend) |
| W07c | GET | `—` | 404 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo widgets.up.railway.app (fuera del clon backend) |
| W07d | GET | `—` | 404 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo widgets.up.railway.app (fuera del clon backend) |
| W02 | GET | `—` | 200 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo www.youtube.com (fuera del clon backend) |
| W03a | GET | `—` | 200 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo www.youtube-nocookie.com (fuera del clon backend) |
| W03b | GET | `—` | 200 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo i.ytimg.com (fuera del clon backend) |
| W04a | GET | `—` | 403 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo api.deezer.com (fuera del clon backend) |
| W04b | GET | `—` | 403 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo api.deezer.com (fuera del clon backend) |
| W05 | GET | `—` | 200 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo open.spotify.com (fuera del clon backend) |
| W06 | GET | `—` | 404 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo music.apple.com (fuera del clon backend) |
| R03 | POST | `—` | None | — | — | NO_COMPARABLE | NO_COMPARABLE | sin dato real (status None/timeout/TCP) |
| C03 | GET | `—` | 403 | — | — | NO_COMPARABLE | NO_COMPARABLE | host externo accounts.dexterai.org (fuera del clon backend) |
| T01 | POST | `/api/4512100240130048/envelope/` | 401 | 200 | 200 | DIVERGENTE | DIVERGENTE | status real 401 vs clon 200 |
| T03 | POST | `—` | None | — | — | NO_COMPARABLE | NO_COMPARABLE | sin dato real (status None/timeout/TCP) |
| T04 | GET | `/cdn-cgi/trace` | 200 | 200 | 200 | DIVERGENTE | DIVERGENTE | real 266B (no JSON) vs clon 157B (no JSON) |
| U01a | GET | `/updater/latest.yml` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| U01b | GET | `/updater/app-update.yml` | 404 | 404 | 404 | DIVERGENTE | DIVERGENTE | real 27150B (no JSON) vs clon 98B (no JSON) |
| U03 | GET | `/updater/renderer/manifest.json` | 200 | 200 | 200 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |
| B178-corr | POST | `/v1/screen-watch?query=test` | 404 | 404 | 404 | EXACTO | EXACTO | cuerpo byte-identico (sha del cuerpo real resuelto) |

## Apéndice A — endpoints del contrato sin sondeo (NO_COMPARABLE, sin dato real)

| ID | Método | Ruta (contrato) |
|---|---|---|
| R01 | WSS | `wss://api.openai.com/v1/realtime?intent=transcription` |
| R02 | WSS | `wss://api.x.ai/v1/realtime?model={model}[&conversation_id={id}]` |
| C01 | GET | `https://{frontendApi}/npm/@clerk/clerk-js@{version}/dist/clerk.{variante}browser.js` |
| C02 | POST | `https://{frontendApi}/v1/client/sync?redirect_url={urlActual}` |
| C04 | POST | `https://{frontendApi}/v1/verify | https://{frontendApi}/v1/tickets/accept` |
| C05 | IPC | `clerk-oauth:open | clerk-oauth:ready | clerk-oauth:callback | clerk-token:get | clerk-token:set` |
| C06 | GET/POST | `https://{frontendApi}/v1/client/* | /me/* | /sign-in | /sign-up | /oauth/authorize | /verify/* | /factor-one | /factor-two | ...` |
| T02 | POST | `https://o4512096377634816.ingest.us.sentry.io/api/4512100240130048/envelope/` |
| U01 | GET | `{feed}/latest.yml` |
| U02 | GET | `{feed}/{archivo}` |
| U04 | GET | `{origen}/{fichero OTA}` |
| U05 | GET | `https://api.keygen.sh/v1/accounts/{account}/artifacts?product={product}` |
| W03 | GET | `https://www.youtube-nocookie.com/embed/{videoId} | https://i.ytimg.com/{ruta} | https://s.ytimg.com/{ruta}` |
| W04 | GET | `https://api.deezer.com/{playlist|album}/{id}` |
| W07 | GET | `https://dexter.up.railway.app/{ruta} -> https://widgets.up.railway.app/{ruta}` |

Nota: U01/U02/U04 no se sondearon como tales, pero U01a (R2 `latest.yml`), U03 (manifiesto OTA) y U01b (rama U02 de fichero desconocido) sí tienen dato real y están en la tabla principal.
