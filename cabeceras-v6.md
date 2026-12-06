# Dexter clon backend — cabeceras de respuesta (bloque 1, v6)

**Fecha:** 2026-12-06. **Base:** v5 (299 endpoints, tests 87/87).
**`server.py` NO editado** — md5 `0bec5e9b440c9291b7d88b87f4df1e68`
(igual que en v3/v5) antes y después de este trabajo. Este informe es para
el coordinador; el coordinador aplica el parche.

## 0. Método y fuentes exactas

- Real: `~/workspace/dexter-forense/captura-total/sondeo-backend/` —
  `resultados.json` (296 filas), `informe-sondeo.md` y
  `respuestas/<grupo>/<slug>.{headers,curl-headers}`. Sondeo 2026-12-06
  ~00:24–00:45 CET (relojes del servidor: sáb 05 dic 2026 23:24–23:43 GMT),
  1 req/s, sin token Clerk, cabeceras de cliente Dexter/3.5.3, **sin
  cabecera `Origin`** en las peticiones (ver §5, caveat CORS).
- Real (complemento): `~/workspace/dexter-forense/captura-total/trafico/flows*.json`
  (51/55/44/28/27 flujos: solo `status`, **sin cabeceras**) y los
  `.mitm` binarios, que sí contienen `x-api-version` (2–3 ocurrencias por
  captura) pero **ningún `text/event-stream`** — el stream SSE real nunca
  se abrió (sin ticket válido).
- Clon: lectura de `~/workspace/dexter-clon/server.py` (líneas citadas) +
  verificación en vivo 2026-12-06 10:56 GMT: servidor arrancado en
  `127.0.0.1:18099` con DB temporal `/tmp/dexter-clon-v6-headers-test.db`,
  `curl -D -` contra 9 rutas, **parado al final, puerto 18099 libre
  confirmado, DB temporal borrada**. `server.py` intacto (md5 re-verificado).

Conteo de la muestra real: 297 ficheros de cabeceras, **289 no vacíos**;
8 vacíos (0 B, artefacto urllib — ver §1.4). Los `n` de las tablas son
**ficheros de cabeceras no vacíos**, no endpoints: hay duplicados
(B244 ×3 ficheros, B178 ×2). Donde un denominador es de endpoints lo digo.

## 1. Cabeceras del backend real por familia

### 1.1 Backend Railway (`dexter-backend-prod.up.railway.app/v1`) — JSON

Regla general: **toda respuesta JSON del backend lleva el mismo juego
completo**, con independencia del status. `Cache-Control` no aparece nunca
(0/264 ficheros backend).

| Familia (ficheros no vacíos) | `x-api-version` | `x-request-id` | `Server` | `Content-Type` | `Cache-Control` | `x-ratelimit-*` |
|---|---|---|---|---|---|---|
| 200 (33 fich.; 31 endpoints + dup. B244) | 33/33 = `v1` | 33/33, UUIDv4, únicos | 33/33 `railway-hikari` | 33/33 `application/json; charset=utf-8` | 0/33 | 33/33, `limit: 600` |
| 400 (59 fich.; 60 endpoints) | 59/59 = `v1` | 59/59, UUIDv4, únicos | 59/59 `railway-hikari` | 59/59 `application/json; charset=utf-8` | 0/59 | **2/59** (solo B255, B257; `limit: 600`) |
| 401 (158 fich.; 159 endpoints) | 158/158 = `v1` | 158/158, UUIDv4, únicos | 158/158 `railway-hikari` | 158/158 `application/json; charset=utf-8` | 0/158 | 147/158; faltan 11, todos `stream-panel` (B122–B130, B132, B133) |
| 404 (10 fich.) | 10/10 = `v1` | 10/10, UUIDv4, únicos | 10/10 `railway-hikari` | 10/10 `application/json; charset=utf-8` | 0/10 | **2/10** (solo B215, B216) |
| 500 (4 fich.; B146–B149 notificaciones) | 4/4 = `v1` | 4/4, UUIDv4, únicos | 4/4 `railway-hikari` | 4/4 `application/json; charset=utf-8` | 0/4 | 4/4, `limit: 600` |

Juego completo presente en **264/264 ficheros backend con
`x-request-id`** (únicos los 264; lo mismo para `x-railway-request-id`,
264/264 únicos):

```
access-control-allow-credentials: true
access-control-expose-headers: X-Request-Id, X-API-Version
content-type: application/json; charset=utf-8
date: Sat, 05 Dec 2026 23:xx:xx GMT          (hora del servidor)
server: railway-hikari
vary: Origin                                  (ver excepción abajo)
x-api-version: v1
x-railway-request-id: <22 car., [A-Za-z0-9_-]>  (p. ej. wrIKIo3ZTAeoEtT3jq4OvQ)
x-railway-edge: <lax1|jfk1|mia1|ord1|sjc1|iad1>
x-hikari-trace: <edge>.<código>               (p. ej. lax1.ez9k)
x-request-id: <UUIDv4>                        (p. ej. c61342bf-61c0-4706-b6fd-65057c4e75d5)
content-length: <n>
[x-ratelimit-limit: 600 | x-ratelimit-remaining: 597–599 | x-ratelimit-reset: 1–60]
[connection: close]                           (solo en ficheros .curl-headers; artefacto del proxy/curl, no del app)
```

**Formato de `x-request-id`: UUID versión 4 verificado.** En los 264
ficheros backend el valor cumple
`^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`
(264/264) y es **único por petición** (264 valores distintos en 264
ficheros, incluidas las 3 lecturas independientes de `access/status`:
B89, H08 y barrido). Es, por tanto, reproducible en forma con
`uuid.uuid4()` — no hace falta copiar ningún valor concreto (y no debe
hacerse: cada petición real genera uno nuevo).

**Anomalías observadas (sin causa verificada — NO se propone parchearlas):**

- `x-ratelimit-*` falta en 57/59 ficheros 400, en 8/10 ficheros 404 y en
  los 11 `stream-panel` 401, pero está en 33/33 200, 4/4 500 y 147/158
  401. Los 400 con ratelimit son solo B255/B257 (designer); los 404 con
  ratelimit son solo B215/B216 (beta-migration). En 401 el `limit` no
  siempre es 600: 137× `600`, 6× `20`, 1× `30`, 1× `6`, 1× `60`, 1× `10`
  (límites distintos por ruta/grupo). `x-ratelimit-reset` varía 1–60.
  Causa NO VERIFICADA (¿middleware distinto por ruta? ¿orden
  auth→validación→ratelimit?). **Fuera del alcance de este bloque.**
- `vary`: 200 → `Origin` 30/33, `accept-encoding` 3/33; 400 →
  `accept-encoding` 38/59, `Origin` 21/59; 401/404/500 → `Origin` siempre.
  Patrón inconsistente, probablemente del proxy/CDN. NO se propone
  reproducirlo.

#### Ejemplos nominales (una muestra por endpoint clave; los UUID son efímeros, no secretos)

| ID | Ruta | Status | `x-api-version` / `x-request-id` (muestra) | `x-ratelimit-*` |
|---|---|---|---|---|
| B89 | `POST /v1/access/status` | 200, 48 B | `v1` / `6ad5163d-db0d-4f6a-88d8-9786df1bef9c` | 600 / 597 / 51 |
| B77 | `POST /v1/desktop/ui-updates` | 200, 22 B | `v1` / `90d8f35f-7ff1-4b0d-9cc7-9c5dcf54b736` | 600 / 597 / 5 |
| B244 | `GET /v1/designer/templates` | 200, 277.253 B | `v1` / `ad55d364-ec28-4998-b369-69756a36a7fe` | 600 / 597 / 34; `vary: accept-encoding` (no `Origin`) |
| B01 | `GET /v1/me` | 200, 24 B `{"ok":false,"user":null}` | `v1` / `c61342bf-61c0-4706-b6fd-65057c4e75d5` | 600 / 599 / 60 |
| B146–B149 | notificaciones | 500, 37 B `INTERNAL_ERROR` | `v1` / p. ej. `fa9ee045-8096-43aa-9f0f-4e182cd4decf` | 600 / 599 / 60 |
| B09 | `PATCH /v1/integrations/{id}` | 404 `Route … not found` | `v1` / `22711385-c391-4381-a1a9-1d14ac21cb79` | — (sin ratelimit) |
| B215/B216 | beta-migration | 404 `NOT_AVAILABLE` | `v1` / p. ej. `ecc8e5a7-3eda-4f3b-8d07-e2a69bc8652a` | 600 / 599 / 60 |
| B263 | `GET /v1/health` | 404 (el health real es raíz) | `v1` / `de2fcbb3-1537-4872-8cad-d0c414d05456` | — (sin ratelimit) |

### 1.2 Health

| Caso | Status | `x-api-version` | `x-request-id` | `Server` | Notas |
|---|---|---|---|---|---|
| H01 `GET /health` (raíz, backend) | 200, 72 B | `v1` | UUIDv4 `e4df7c91-6a73-43e2-9c36-ceecfab7be18` | `railway-hikari` | Juego completo backend **excepto ratelimit (ausente)** |
| H02 `GET /v1/health` | 404, 81 B | `v1` | UUIDv4 `df54edb8-f53e-4a70-a418-ac7279e645e7` | `railway-hikari` | Juego completo backend, sin ratelimit |
| H05 `dexter.up.railway.app/health` | 200, 81 B `{"service":"dexter-widgets",…}` | **ausente** | **ausente** | `railway-hikari` | Sin `expose`/`allow-credentials`; sí `x-railway-request-id/edge/trace`, `vary: Origin` |
| H06 `widgets.up.railway.app/health` | 200, 81 B (mismo servicio) | **ausente** | **ausente** | `railway-hikari` | Igual que H05 |
| H07 `OPTIONS /v1/me` (sin preflight) | 400, 25 B `Invalid Preflight Request`, `Content-Type: text/plain` | `v1` | UUIDv4 `6ae5c21c-40e4-45e5-80ee-17c05e5654fb` | `railway-hikari` | Juego completo backend, sin ratelimit |
| H03 host fallback `dexterbackend-production…/health` | 404, 101 B | **ausente** | **ausente** | `railway-hikari` | `Cache-Control: public, max-age=5`, `x-railway-fallback: true`, `Content-Type: application/json` (sin charset); es la plataforma Railway, no la app |
| H08 `POST /v1/access/status` (re-sondeo) | 200, 48 B | `v1` | UUIDv4 `33c8ddd0-c707-4451-9a19-6573bd11aee8` | `railway-hikari` | Juego completo + ratelimit 600/598/1 |

Conclusión health: el `/health` del **backend** sí lleva
`x-api-version`/`x-request-id`; el `/health` del servicio **widgets**
(H05/H06, otro servicio) no los lleva. El clon sirve ambos en el mismo
proceso: si el parche se aplica en `_send_bytes`, el health de widgets
del clon llevará las dos cabeceras aunque el real de widgets no las
lleve — divergencia menor y a favor de la uniformidad; se deja anotada
para el coordinador (alternativa: eximir las rutas widgets, no
recomendada: complica el código por 2 cabeceras).

### 1.3 SSE (`GET /v1/events?ticket=`)

| Caso | Status | Cabeceras |
|---|---|---|
| B91a ticket inventado | 401, 0 B | **NO VERIFICADO** — `.headers` 0 B (urllib cerró sin cabeceras; no hay `.curl-headers`) |
| B91b sin ticket | 400, 234 B `VALIDATION_FAILED /ticket` | **NO VERIFICADO** — `.headers` 0 B; body sí guardado |
| Stream 200 real (con ticket válido) | — | **NO VERIFICADO** — nunca se abrió: requiere sesión Clerk; `flows.json` no guarda cabeceras; en los `.mitm` no hay ningún `text/event-stream` |

Lo único afirmable del SSE real es el rechazo (401 con 0 B, 400 con
`VALIDATION_FAILED`). Las cabeceras de un stream 200 real
(`Content-Type: text/event-stream`, `Cache-Control`, `x-api-version`,
`x-request-id`) son **NO VERIFICADO** y no se inventan.

### 1.4 Updater (R2 / Cloudflare, no Railway-app)

| Caso | Status | `Server` | `Content-Type` | `Cache-Control` | `x-api-version` / `x-request-id` |
|---|---|---|---|---|---|
| U01a `prod/latest.yml` | 200, 357 B | `cloudflare` | `application/yaml` | `no-cache` | ausentes |
| U03 manifiesto OTA `prod/renderer/manifest.json` | 200, 65.621 B | `cloudflare` | `application/json` | `no-cache` | ausentes |
| U01b `prod/app-update.yml` | 404 (HTML del host widgets) | `cloudflare` | `text/html` | — | ausentes |

También: `ETag`, `Last-Modified`, `Accept-Ranges: bytes` en U01a/U03.
El clon sirve el manifiesto OTA y los ficheros OTA desde `_send_bytes`/
`_serve_ota_file` (mismo proceso): con el parche propuesto llevarán
`x-api-version`/`x-request-id` aunque el R2 real no las lleve.
Divergencia menor anotada (mismo motivo que §1.2); no se propone
eximirlas.

### 1.5 Widgets / terceros (fuera del backend; resumen)

- W01 `GET /v1/designer/a/{id}?w=800` (host backend) → 404, 0 B, **juego
  completo backend** (`v1`, UUIDv4 `b4fa844e-…`, ratelimit 600/599/60).
- W07a `GET dexter.up.railway.app/` → 200 HTML 497 B: `railway-hikari`,
  sin `x-api-version`/`x-request-id`, `vary: accept-encoding`.
- W07b–W07d (`/test`, raíz widgets) → 404 JSON: `railway-hikari`, sin
  `x-api-version`/`x-request-id`.
- Externos: YouTube (`ESF`/`sffe`), Deezer 403 (`AkamaiGHost`),
  Spotify (`envoy`), Apple Music 404 (`daiquiri/5`) — cada uno con sus
  cabeceras propias, sin `x-api-version`/`x-request-id`. No son clonables
  ni relevantes para `server.py`.
- Clerk C03 `accounts.dexterai.org/user` → 403 reto Cloudflare
  (`Server: cloudflare`, `text/html`); sin `x-*`.
- Telemetría: T01 Sentry → 401 `Server: nginx`, `application/json`, sin
  `x-*`; T04 Cloudflare trace → 200 `Server: cloudflare`, `text/plain`,
  sin `x-*`.

### 1.6 Ficheros de cabeceras vacíos (0 B) — por qué algunos `n` no cuadran

8 ficheros `.headers` vacíos: B90 (401, sin `.curl-headers`), B91/B91a/B91b
(SSE), B264 (TCP rechazado), H04 (timeout), R03 (timeout), T03 (timeout).
Son artefactos del cliente urllib/proxy (informe-sondeo §10: urllib
trunca/cierra en ~57 endpoints; curl los rescató en 57/57, pero B90 y el
SSE no tienen `.curl-headers`). **No** son respuestas sin cabeceras del
servidor: en todos los casos con `.curl-headers` disponible, el juego
completo está presente (0 `.curl-headers` sin `x-api-version`).

## 2. Cabeceras del clon (v5, verificado en vivo 2026-12-06 10:56 GMT)

Servidor local `127.0.0.1:18099`, `server.py` md5 `0bec5e9b…`,
`VERSION = "dexter-clon-backend-v3"`. Respuesta real observada (todas las
rutas JSON probadas: `/health`, `/v1/access/status`, `/v1/me`,
`/v1/integrations`, `POST /v1/desktop/ui-updates` → 400,
`/v1/no-existe-xyz` → 404, `/v1/designer/templates`):

```
HTTP/1.1 200 OK
Server: DexterClon/1.0 Python/3.12.3
Date: Sun, 06 Dec 2026 10:56:36 GMT
Content-Type: application/json; charset=utf-8
Content-Length: <n>
X-Dexter-Clon: dexter-clon-backend-v3 reconstruido
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, PATCH, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, X-API-Key, X-Client-Timezone, Authorization, X-Billing-Direct, X-Billing-Free, Idempotency-Key, X-Client-Type, X-Client-Platform, X-Client-Version
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: X-Api-Version, Content-Length
```

| Ruta / caso (clon) | `x-api-version` | `x-request-id` | `Server` | Otras |
|---|---|---|---|---|
| JSON 200/400/404 (`_send_json` → `_send_bytes`, líneas 664–676) | **ausente** | **ausente** | `DexterClon/1.0 Python/3.12.3` | `X-Dexter-Clon`, CORS ×5, `Content-Length`, `Date` auto; `Expose-Headers` nombra `X-Api-Version` pero la cabecera no existe (incoherencia) |
| SSE 401 ticket inválido (`_send_bytes`, l. 1383) | ausente | ausente | idem | `Content-Length: 0` |
| SSE 400 sin ticket (`_send_json`, l. ~1375) | ausente | ausente | idem | Body `VALIDATION_FAILED` idéntico al real |
| SSE 200 (código, ls. 1385–1392) | ausente | ausente | idem | `Content-Type: text/event-stream; charset=utf-8`, `Cache-Control: no-cache`, `X-Dexter-Clon`, CORS; sin `Content-Length` (streaming). **En vivo NO VERIFICADO** (no hay ticket válido en el test) |
| `OPTIONS` 204 (ls. 751–756) | ausente | ausente | idem | `Content-Length: 0`, CORS ×5; **sin `X-Dexter-Clon`** |
| OTA manifiesto / ficheros (`_send_bytes`, `_serve_ota_file`) | ausente | ausente | idem | `X-OTA-Sha256` extra en ficheros OTA |

Notas sobre el clon:

- `Server: DexterClon/1.0 Python/3.12.3`: `server_version =
  "DexterClon/1.0"` (l. 657); `BaseHTTPRequestHandler` añade
  ` Python/3.12.3` automáticamente (`sys_version`). El `Date` también es
  automático de `BaseHTTPRequestHandler`. Ninguno de los dos es código
  propio del clon.
- `uuid` **ya está importado** (l. 78: `import uuid`) y se usa en el
  código; no hace falta ningún import nuevo.
- Matiz de status (preexistente, fuera de este bloque): en modo por
  defecto el clon devuelve **200** `{"ok":false,"error":"Not authenticated"}`
  para los 158 endpoints con auth (server.py ls. 41, 809, 857), mientras el
  real devuelve 401; solo el SSE y `STRICT_AUTH=1` devuelven 401 reales.
  El parche de cabeceras se aplica igual a esos 200 vía `_send_json`.
- `CORS_HEADERS` (ls. 468–475) expone hoy `X-Api-Version, Content-Length`
  pero **no** `X-Request-Id`: tras añadir la cabecera, un cliente de
  navegador no podría leer `x-request-id` sin actualizar esta lista.

## 3. Diff propuesto para `server.py` (NO aplicado)

Tres puntos de envío + un ajuste CORS. No se toca `server_version`, no
se quita `X-Dexter-Clon`, no se añade nada de Railway (`x-railway-*`,
`x-ratelimit-*`, `x-hikari-trace`).

### 3.1 `_send_bytes` — cubre `_send_json` y todos los JSON/bytes/OTA/SSE-401 (ls. 668–676)

```diff
     def _send_bytes(self, status: int, body: bytes, ctype: str, extra=()):
         self.send_response(status)
         self.send_header("Content-Type", ctype)
         self.send_header("Content-Length", str(len(body)))
         self.send_header("X-Dexter-Clon", VERSION + " reconstruido")
+        self.send_header("x-api-version", "v1")
+        self.send_header("x-request-id", str(uuid.uuid4()))
         for k, v in list(CORS_HEADERS) + list(extra):
             self.send_header(k, v)
         self.end_headers()
         if body and self.command != "HEAD":
             self.wfile.write(body)
```

Justificación: un `uuid4()` nuevo **por llamada** = un `x-request-id`
único por respuesta, que es exactamente lo observado en el real (264/264
únicos, todos UUIDv4). `uuid` ya importado (l. 78). Valor fijo `v1`
(33/33, 59/59, 158/158… en el real; el body `/health` del clon ya dice
`"api_version":"v1"`).

### 3.2 `do_OPTIONS` — 204 (ls. 751–756)

```diff
     def do_OPTIONS(self):
         self.send_response(204)
         self.send_header("Content-Length", "0")
+        self.send_header("x-api-version", "v1")
+        self.send_header("x-request-id", str(uuid.uuid4()))
         for k, v in CORS_HEADERS:
             self.send_header(k, v)
         self.end_headers()
```

Justificación: el real responde al `OPTIONS` con el juego completo
(H07: 400 con `x-api-version` + `x-request-id`; el 204 de v3 no se
reprodujo, así que el 204-con-cabeceras es la mejor aproximación
verificada disponible — el status 204 en sí sigue NO VERIFICADO contra
el real actual).

### 3.3 SSE 200 — envío manual (ls. 1385–1392)

```diff
         self.send_response(200)
         self.send_header("Content-Type", "text/event-stream; charset=utf-8")
         self.send_header("Cache-Control", "no-cache")
         self.send_header("X-Dexter-Clon", VERSION + " reconstruido")
+        self.send_header("x-api-version", "v1")
+        self.send_header("x-request-id", str(uuid.uuid4()))
         for k, v in CORS_HEADERS:
             self.send_header(k, v)
         self.end_headers()
```

Justificación: coherencia con el resto; **pero** las cabeceras del stream
200 real son NO VERIFICADO (§1.3), así que estas dos líneas son una
extrapolación razonable, no una reproducción verificada. Si el
coordinador prefiere rigor estricto, puede dejar el SSE 200 fuera del
parche y anotarlo como NO VERIFICADO pendiente de un ticket válido.

### 3.4 `CORS_HEADERS` — exponer la cabecera nueva (ls. 468–475)

```diff
-    ("Access-Control-Expose-Headers", "X-Api-Version, Content-Length"),
+    ("Access-Control-Expose-Headers", "X-Request-Id, X-API-Version"),
```

Justificación: el real expone exactamente `X-Request-Id, X-API-Version`
(264/264 ficheros backend). El valor actual del clon (`X-Api-Version,
Content-Length`) expone una cabecera que no existe y omite la que se
añade. Cambio acompañante; si el coordinador lo rechaza, el parche 3.1
sigue siendo válido pero `x-request-id` no sería legible desde JS en
navegador. (No se propone tocar `Allow-Origin: *` ni `Allow-Methods`/
`Allow-Headers`: el sondeo real se hizo **sin `Origin`**, así que no se
puede afirmar que el real no los envíe con `Origin` presente — ver §5.)

## 4. Qué quedaría divergente a propósito (decisión documentada)

| Divergencia | Real | Clon tras el parche | Motivo / quién decide |
|---|---|---|---|
| `Server` | `railway-hikari` | `DexterClon/1.0 Python/3.12.3` | **No se propone cambiarlo**: impersonar el host/plataforma. Decisión del coordinador; el `Python/3.12.3` lo añade `BaseHTTPRequestHandler` solo. |
| `X-Dexter-Clon: dexter-clon-backend-v3 reconstruido` | ausente | presente en JSON/SSE (no en OPTIONS) | **Deliberado**: el clon se identifica como clon. No se propone quitarlo. |
| `x-railway-request-id`, `x-railway-edge`, `x-hikari-trace` | presentes siempre (264/264) | ausentes | Plataforma Railway, no reproducible por la app; el `x-railway-request-id` es opaco (22 car.) y único por petición. No propuesto. |
| `x-ratelimit-limit/remaining/reset` | presentes en 200 (33/33), 500 (4/4), 147/158 401; ausentes en 57/59 400, 8/10 404, 11 stream-panel 401 | ausentes | Contadores dinámicos con límites por ruta (600/20/30/…) y patrón de ausencia sin causa verificada (§1.1). **No propuesto**: requiere investigación propia (¿qué rutas limitan? ¿ventana? ¿por IP/clave?). |
| `vary` | `Origin` (casi siempre) o `accept-encoding` (inconsistente) | ausente | Patrón del real inconsistente (200: 30/3; 400: 21/38); no reproducible con una regla simple. No propuesto. |
| CORS `Allow-Origin/Methods/Headers` | no observados (sondeo sin `Origin`) | `*` + métodos + cabeceras | Comparación NO VERIFICADA por el diseño del sondeo; no se propone quitarlos (el cliente local los necesita). |
| Health widgets / OTA con `x-*` | H05/H06 y R2 **sin** `x-api-version`/`x-request-id` | **con** (si el parche va en `_send_bytes`) | Uniformidad del clon en un solo proceso vs. fidelidad por servicio. Divergencia menor a favor de la simplicidad; alternativa (eximir rutas) no recomendada. |
| SSE 200 | NO VERIFICADO | con `x-*` si se aplica §3.3 | Extrapolación, no reproducción verificada. |
| `Date` | hora del servidor real | hora de la VM (auto) | Automático en ambos; sin acción. |
| `Cache-Control` en JSON | ausente (0/264) | ausente | Ya coincide; no tocar. |
| `Content-Length` | siempre en JSON | siempre en JSON | Ya coincide. |

## 5. Caveats y NO VERIFICADO

1. **SSE 200 real**: cabeceras NO VERIFICADO (§1.3). Sin ticket válido
   (requiere sesión Clerk) no hay forma de observarlas con el material.
2. **CORS con `Origin`**: el sondeo no envió `Origin`; no se puede
   afirmar que el real omita `Access-Control-Allow-Origin` (0/264
   ficheros backend lo llevan, pero todos sin `Origin` en la petición).
   La comparación CORS completa es NO VERIFICADO.
3. **`x-ratelimit-*`**: presencia/ausencia por familia y límites por ruta
   observados, causa NO VERIFICADA. No entra en este parche.
4. **OPTIONS 204 real**: v3 lo vio en 204; el sondeo actual solo
   reprodujo OPTIONS como 400 `Invalid Preflight Request` (H07, sin
   cabeceras de preflight). El 204-con-cabeceras del clon sigue sin
   contraparte verificada actual.
5. **`Connection: close`**: aparece solo en `.curl-headers` (proxy/curl),
   no es cabecera de la app; no se reproduce.
6. **Muestreo**: los `n` son ficheros de cabeceras, con duplicados
   (B244 ×3, B178 ×2); los porcentajes clave (`x-api-version` 100%,
   UUIDv4 100%, unicidad 264/264) son robustos a esos duplicados.

## 6. Verificación propuesta tras aplicar el parche (para el coordinador)

Nuevo test (p. ej. `test_38`): arrancar el clon, `GET /health` dos veces
y `POST /v1/access/status` una vez; comprobar en las 3 respuestas:
`x-api-version == "v1"`, `x-request-id` presente, con formato UUIDv4
(`^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`)
y **distinto en cada respuesta**; `Server` sigue siendo
`DexterClon/1.0…` y `X-Dexter-Clon` sigue presente. Repetir la lectura de
cabeceras en un 400 (`POST /v1/desktop/ui-updates` con `{}`), un 404
(ruta inexistente), un `OPTIONS` (204) y el SSE 401 (ticket inventado).
Criterio de aceptación: 0 regresiones en los 87 tests v5 + el test nuevo
en verde.

## 7. Estado del trabajo

- `server.py` **no modificado** (md5 `0bec5e9b440c9291b7d88b87f4df1e68`
  verificado antes y después). v1–v5 y `captura-total` intactos (solo
  lectura). Ningún ZIP extraído ni verificado en `/tmp` (no se tocó
  ningún ZIP). Servidor de pruebas parado; puerto 18099 libre; DB
  temporal y ficheros temporales borrados. Nada entregado a javier.
- Único archivo escrito: este informe
  (`~/workspace/dexter-clon/cabeceras-v6.md`).
