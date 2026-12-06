# Informe — cliente Dexter 3.5.4 (BLOQUE 2, v19)

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 2 de la v19
del clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~15:07–15:30
CET. Nada entregado a javier. Ningún fichero de producción del clon
tocado: todo el trabajo está bajo `cliente-354/`.

## 0. Veredicto

**La 3.5.4 es real, verificada byte a byte, y trae UNA novedad de
contrato: AutoBlur.** El feed sigue en 3.5.4 (sin 3.5.5), el manifiesto
OTA sigue en 3.3.7, y el resto del contrato backend **no cambia**:
misma base, misma clave fallback de la puerta X-API-Key (literal
idéntico, sha256 verificado), mismos call sites de R01/R02/T02/U01–U04,
`access/status` y `ui-updates` (solo renombrado de identificadores por
el re-bundle de esbuild).

Novedad: **4 endpoints nuevos** `POST /auto-blur/session/start`,
`POST /auto-blur/session/end`, `GET /auto-blur/status`,
`POST /auto-blur/notice` (misma base `/v1`, X-API-Key fallback +
Bearer Clerk), con un relay de detección cuya URL la entrega el
backend por sesión, un puente IPC `autoblur:*` nuevo en `preload.mjs`,
DNS-over-HTTPS en `net:diagnose`, y un servidor local de overlay en
127.0.0.1. Borrador de spec + estado en `spec-draft/` y parches
propuestos en `parches-propuestos.md` (P1/P2 aplicar, P3 = sin cambio
deliberado, ver §8).

## 1. Feed R2 re-verificado (paso 1)

Base `{R2}` = `https://pub-74bbdb71b8694c30a1d545f83a85ed5e.r2.dev`
(la misma de `feed-r2-v18.md`). Re-fetch 2026-12-06 ~14:07 UTC:

| Recurso | Status | Tamaño | sha256 | Veredicto |
|---|---|---|---|---|
| `GET /prod/latest.yml` | 200 | 357 B | `dcee31112cd941c59d8ac5d042944844e4c992fa72fac1f93ceebccd268806fc` | **idéntico a v18** |
| `GET /prod/latest-mac.yml` | 200 | 864 B | `a7fb4f235dda99ae7771d4303e4a5292ad1f4d8757cf2b3214de473dddb74fe0` | **idéntico a v18** |
| `GET /prod/renderer/manifest.json` | 200 | 65.621 B | `8015aa0899a4055cebc1080315e2fa56a78468a3cf1076cbc97965d949f3b217` | **idéntico a v18 (3.3.7)** |

`latest.yml`: `version: 3.5.4`, `Dexter-Windows-3.5.4-Setup.exe`,
size 115048880, `releaseDate: '2026-12-06T12:29:13.513Z'`, ETag
`"be883356f5ee2e1ef7b71c34f1224794"`, Last-Modified
`Sun, 06 Dec 2026 12:30:23 GMT`. `latest-mac.yml`: 4 artefactos
3.5.4 (x64/arm64 × zip/dmg), `releaseDate: '2026-12-06T12:28:07.544Z'`.
**No aparece 3.5.5.** ETags y Last-Modified iguales a v18: el feed es
estable desde las 13:26 UTC (tercera observación: 13:26, 13:54, ~14:07
UTC). `latest-linux.yml` no re-sondeado en este bloque (404 en v18).

## 2. Descargas y verificación sha512 (paso 2)

Descargas directas con curl desde esta VM (sin problema). Verificación
byte a byte contra los yml (base64 del sha512 del fichero == sha512
del yml):

| Artefacto | Tamaño | sha512 (hex) | sha512 vs yml |
|---|---|---|---|
| `Dexter-Windows-3.5.4-Setup.exe` | 115.048.880 B | `e15de35ea69da66c3afe37ea4ba644b4db3c1b3f0bef0e8930dadbfd331440adc8294f4786f297c4ea3dda5b5451681df328649f87f0036c5f990dd48c93fec4` | **COINCIDE** (`4V3jXqadpmw6/jfqS6ZEtNs8Gz8L7w6JMNrb/TMUQK3IKU9HhvKXxOo92ltUUWgd8yhkn4fwA2xfmQ3UjJP+xA==`) |
| `Dexter-Mac-3.5.4-x64-Installer.dmg` | 139.469.394 B | `5414e1c28fd83b2dd15bfa4387ea87fd26389dbba56a583a4819198e86699115bffc9df19680ff40b98b34b79c6db1d2c525c8c014a3652025915d9b62ebe3ad` | **COINCIDE** (`VBThwo/YOy3RW/pDh+qH/SY4nbulalg6SBkZjoZpkRW//J3xloD/QLmLNLecbbHSxSXIwBSjZSAlkV2bYuvjrQ==`) |

Variantes no descargadas (fuera del encargo): zip x64/arm64 y DMG arm64
de Mac (shas en el yml, no verificados contra fichero).

## 3. Extracción (paso 3)

Herramientas reutilizadas del forense v2 (sin instalar nada nuevo):
`~/workspace/dexter-forense/tools/7zz` (7-Zip 25.01) y
`@electron/asar` (`bin/asar.mjs`). Nada en `/tmp` (tmpfs 512 MB):
todo en `cliente-354/`. Ningún binario descargado ejecutado, solo
extracción.

Windows: NSIS → `$PLUGINSDIR/app-64.7z` (114.105.709 B, md5
`aa694c90588e15050056c108f319a17e`; 3.5.3: 114.053.905 B, md5
`ed89e3ac…`) → `exe-app/resources/app.asar` (**56.257.871 B**, md5
`4d51b11418c328e12a942827dc049a41`, sha256
`75d4062adff86cc87fb1db5f96c1d4260e36bbccd3aabf9b7a96cea62c8c51eb`;
3.5.3: 56.036.200 B, md5 `5127db1f…`; +221.671 B) → `exe-asar/`
(617 ficheros; 3.5.3: 614).

Mac x64: DMG → `dmg-hfs/Dexter 3.5.4/Dexter.app/Contents/Resources/app.asar`
(**56.241.454 B**, md5 `5ad86465dd25ff61ee50204ef61251b0`, sha256
`cd4f78f484595386816a9a470302a29247e2e1b8502c42d94ccc0a67b42b8076`)
→ `dmg-asar/` (556 ficheros; 3.5.3: 553).

`Dexter.exe`: mismo tamaño en ambas versiones (177.384.048 B) pero
md5 distinto (3.5.4 `5d7790da7b94d41318804a045c4621f9`; 3.5.3
`817b3d06f9aeb114b4dbcac4cc6c20d6`) — binario Electron reconstruido.
`app-update.yml` **byte-idéntico** (md5 `780061fa388886128e05f9178bff3f60`
en ambas): mismo feed genérico R2 `/prod`.
`package.json`: `version: 3.5.4`, mismas dependencias (bufferutil,
koffi, pngjs, uiohook-napi, utf-8-validate).

## 4. `main.js` 3.5.3 vs 3.5.4 — tabla comparativa

| Fichero | 3.5.3 | 3.5.4 | Cambio |
|---|---|---|---|
| `dist-electron/main.js` (Win y Mac, idéntico entre sí en cada versión) | 1.979.838 B, 52.680 líneas, md5 `c82b7e90a2a0f80b658f547a7b64f72e`, sha256 `c1ed0e58079a21137d9c7bd8b0050bf0dc2e97f09fe8619a121f60d2f5b170fa` | **2.115.671 B, 55.511 líneas**, md5 `d1f5f4c99cc59c6916b2bc1eb760f04e`, sha256 `afd7aa25a123cccd08394e4a96ae6ec75e8675886ae4f2027c2416f04294124f` | **+135.833 B, +2.831 líneas** |
| `dist-electron/preload.mjs` | 13.867 B, md5 `62c6732fa5576e3d676d0effa235485f` | **15.256 B**, md5 `d074b34fb397fd0e8e9aee811ed0ebb1` | +1.389 B: solo puente `autoBlur` nuevo + 1 canal `net:open-clock-settings` (resto renombrado) |
| `dist-electron/realtime-transport-worker.js` | 7.316 B, md5 `69c829ec6aa8809cc330deb967cf30cb` | **idéntico** (mismo md5) | sin cambio |
| `dist-electron/websocket-server-hGNvhR4L.js` | 92.786 B, md5 `fcb10033f9defed2bc559745edc159e0` | **idéntico** (mismo md5) | sin cambio |
| `dist/index.html` | md5 `871f34793122bc91d6c982aafcbf8a1e` | md5 `b11dfe26cb2d7b3656e59da30b55df63` (Win) / `60ae7ab15f86f38b352b58f8fd990c4b` (Mac) | solo hashes de assets (esperado) |

**Advertencia metodológica:** el `diff` por líneas es casi todo ruido:
1.010 hunks, +22.413/−19.582 líneas, porque esbuild re-empaquetó el
bundle renombrando TODOS los identificadores locales (`KG→y6`,
`QD→K1`, etc.). La comparación semántica se hizo por conjuntos de
literales, URLs, rutas y conteo de tokens, no por líneas. La inmensa
mayoría del diff es renombrado con semántica idéntica (verificado en
cada call site citado abajo).

### 4.1 Conteo de tokens (ocurrencias literales en `main.js`)

| Token | 3.5.3 | 3.5.4 | Lectura |
|---|---|---|---|
| `sentry` | 155 | 155 | sin cambio (DSN idéntico, sha256 `86016f5d…`, verificado por hash, no impreso) |
| `autoUpdater` / `checkForUpdates` | 30 / 13 | 30 / 13 | updater sin cambio |
| `update-available` / `update-downloaded` | 2 / 5 | 2 / 5 | sin cambio |
| `electron-updater` | 3 | 3 | sin cambio |
| `manifest.json` | 3 | 3 | OTA sin cambio |
| `realtime` | 19 | 19 | sin cambio |
| `api.openai.com` / `api.x.ai` | 1 / 1 | 1 / 1 | R01/R02 sin cambio (ver §6) |
| `ingest` | 5 | 5 | Sentry sin cambio |
| `X-API-Key` | 1 | **4** | +3 usos, todos AutoBlur (§5); el de `ui-updates` idéntico |
| `railway.app` (base backend) | 2 | **3** | +1 referencia: la del cliente AutoBlur (§5) |
| `/health` | 1 | **3** | +2: warm del relay + bucle de `net:diagnose` (§5) |
| `127.0.0.1` | 12 | **15** | +3, todas dentro del módulo AutoBlur: servidor local de overlay (§5.4) |
| `cloudflare-dns` / `dns.google` | 0 / 0 | **1 / 1** | DNS-over-HTTPS nuevo (§5.5) |
| `clerk` / `keygen` / `inworld` / `grok` | 10 / 2 / 2 / 0 | 10 / 2 / 2 / 0 | sin cambio |
| `ui-updates` | 1 | 1 | idéntico salvo renombrado (§6) |
| `access/status` | 0 | 0 | la ruta vive en el renderer, no en `main.js` (§7) |
| `3.5.3` / `3.5.4` (literales) | 0 / 0 | 0 / 0 | versión solo en `package.json` / `app.getVersion()` |

### 4.2 Rutas de backend (literales de path en `main.js`)

Diff de conjuntos de literales de ruta: **solo 4 rutas nuevas** en
3.5.4 (las de AutoBlur, §5.1). Ninguna ruta eliminada. El literal
`/events` que aparece como "nuevo" es el endpoint SSE del servidor
local de overlay (§5.4), no del backend. Las constantes OTA
`ota-files.json` / `ota-manifest.json` están presentes en ambas.

### 4.3 URLs nuevas en todo el cliente

Diff de conjuntos de URLs (`main.js` + renderer `index-*.js`): solo 4
añadidas, 0 eliminadas:

- `https://cloudflare-dns.com/dns-query` y `https://dns.google/dns-query`
  (DoH, §5.5).
- `https://obsproject.com/forum/resources/composite-blur.1780/` (enlace
  de referencia en la config del filtro OBS `obs_composite_blur`; no es
  un fetch).
- `http://127.0.0.1` (base de parseo de URLs del servidor local de
  overlay).

## 5. Lo nuevo: AutoBlur (la única novedad de contrato)

Módulo completo en `main.js` 3.5.4 (región ~118 KB: parsers `Jz/Qz/YMe`
líneas 52040–52049, cliente API clase `e$` línea 52062, transporte
relay clase `f$e` línea 52640, motor clase `q$e`, handlers `K$e`
línea 54469; base `d$` + clave fallback línea 53589). Renderer:
chunks nuevos `dist/assets/AutoBlurNotice-B0DCcPWj.js` (2.760 B, aviso
con enlace a la privacy-policy de dexterai.org) y dos iconos lucide
`scan-eye-CTBaCU9k.js` (633 B) e `image-ClAdTVu3.js` (441 B).
Preload: puente `autoBlur` completo (ver §5.3). Función: detectar
contenido NSFW en el frame del stream (OBS) y taparlo (boxes /
pixelate / blur) con una cadena de retardo de 6 etapas × 500 ms.

### 5.1 Endpoints nuevos (base `https://dexter-backend-prod.up.railway.app/v1`)

Cliente API `e$`: `fetchFn(`${base}${path}`)` con headers
`X-API-Key: <clave fallback>` + `Authorization: Bearer <token Clerk>`
+ `Content-Type: application/json` si hay body. `getToken` = token
Clerk de la identidad en memoria (renderer → `autoblur:set-identity`).
Timeouts: arranque 3 s, general 8 s. 401 → un reintento con token
fresco, luego `not_signed_in`. 404 → `no_backend` (auto-blur apagado).

| ID prop. | Método / ruta | Body | Respuesta que lee el cliente |
|---|---|---|---|
| B100 | POST `/auto-blur/session/start` | `{sensitivity: 'standard'\|'strict', client_version, platform}` | `{session_id*, detect_url*, warm_url?, sampling{fps, burst_fps, burst_ms, burst_max_ms, burst_hold_ms}?, limits{frame_max_bytes, max_open}?, meter{left_s, grace_left_s}?}`. Sin `session_id` o `detect_url` → `bad_answer`. |
| B101 | POST `/auto-blur/session/end` | `{session_id, reason}` | Ignorada (best-effort, `.catch(()=>{})`). |
| B102 | GET `/auto-blur/status` | — | `{notice_accepted, meter{left_s, grace_left_s} (raíz o en `meter`), bought_left_s, resets_at}` (parser `t$`). |
| B103 | POST `/auto-blur/notice` | `{}` | Igual que B102, con `noticeAccepted:true` forzado. |

Mapa de errores del cliente (`Jz`, `main.js:52040`): 401 `signed_out`
(token); 402 `plan_limit` + `why auto_blur_exhausted` /
`auto_blur_trial_used` → stop out-of-hours (`exhausted` /
`trial_used`); 403 `AUTO_BLUR_OFF` → stop refused (`off`); 409
`AUTO_BLUR_SESSION_ENDED` → `replaced` → stop, resto → restart; 429
`rate_limited` (retry); 502 `DETECTOR_UNAVAILABLE` (retry); 503
`not_configured` (stop refused); 400/413/415 `bad_request` (retry);
resto → retry con `code|error|why|reason` del cuerpo o `http_<status>`.

### 5.2 Relay de detección (URL por sesión, no ruta fija)

- `detect_url` y `warm_url` los entrega el backend en la respuesta de
  B100. El cliente exige `https:` (salvo `allowHttp`) y URL válida.
- Warm: `GET <warmPath>` con header `X-API-Key` (sin Bearer), timeout
  5 s, hasta 10 conexiones en paralelo (`warmConnections: 10`). El
  path es el pathname de `warm_url` si es mismo origen que
  `detect_url`; si no, el pathname de `detect_url` con `/detect`
  sustituido por `/health`.
- Detect: `POST <detect_url.pathname + ?session=<session_id>&sensitivity=<n>>`,
  headers `X-API-Key` + `Bearer <token Clerk>` + `Content-Type:
  <mime>`, body binario WebP/JPEG (PNG rechazado por el cliente),
  timeout 15 s, máx. 10 en vuelo. 401 → reintento con token fresco.
- Respuesta del detector (parseada por el cliente): `{boxes: [],
  count, at_least, presence, nsfw (number), refusal (bool), meter:
  {left_s, grace_left_s}}`.
- Defaults del motor (`Re`): muestreo 3 fps (boost 5 fps, hold 3 s),
  `nsfwCover 0.7`, `boxFoundMin 0.3`, `maxBoxes 16`, lado largo del
  modelo 960 px, calidad 75, `maxInFlight 10`. Overrides por entorno:
  `AUTOBLUR_ENABLED`, `AUTOBLUR_SENSITIVITY`, `AUTOBLUR_STYLE`,
  `AUTOBLUR_SAMPLE_FPS`, `AUTOBLUR_BOOST_FPS`, `AUTOBLUR_BOX_GROW`,
  `AUTOBLUR_LONG_SIDE`, `AUTOBLUR_IMAGE_QUALITY`,
  `AUTOBLUR_IMAGE_FORMAT`.

### 5.3 Puente IPC nuevo (`preload.mjs` + `main.js:54469`)

`exposeInMainWorld("autoBlur", …)` con invoke:
`autoblur:get-status`, `get-settings`, `refresh-hours`, `set-enabled`,
`accept-notice`, `retry-session`, `cover-now`, `set-sensitivity`
(`standard|strict`), `set-style` (`boxes|pixelate|blur`),
`set-identity` (userId + authToken, solo en memoria),
`ensure-armed`, `watch-status` / `unwatch-status`; y eventos
`autoblur:event:status` (1/s mientras haya watchers),
`autoblur:event:alert`, `autoblur:event:need-token`. El motor se
integra con OBS (cambio de escena vía `via_autoblur`, reconciliación
de escrituras, RestorePoints con `agent_session_id` — este último
campo ya existía en 3.5.3, 6/6 ocurrencias en ambas).

### 5.4 Servidor local de overlay (127.0.0.1, no es backend)

AutoBlur levanta un servidor HTTP local en 127.0.0.1 (puerto preferido
47811, const 17872 en el código de arranque) con rutas `GET /clock`
(`{now}`) y `GET /events?k=<token>` (SSE `text/event-stream`), ambas
con token (`403` sin él). Las 3 ocurrencias nuevas de `127.0.0.1`
pertenecen a este servidor. No afecta al contrato del clon.

### 5.5 DNS seguro + `net:diagnose`

Nuevo en `main.js` 3.5.4: `app.configureHostResolver({secureDnsMode:
"automatic", secureDnsServers: ["https://cloudflare-dns.com/dns-query",
"https://dns.google/dns-query"]})`, persistido en
`secure-dns.json` en userData, con limpieza de caché del resolver en
`defaultSession` y `persist:moderai`. `net:diagnose` ahora incluye el
paso `secure_dns` y un bucle de salud (`${e}/health`, hasta 8 intentos
× 1,5 s). Nuevo canal IPC `net:open-clock-settings` (send) que abre la
config de fecha/hora del SO (macOS `x-apple.systempreferences:…`,
Windows/Linux su equivalente; el literal de la URL es por plataforma).
El trace de Cloudflare (`https://www.cloudflare.com/cdn-cgi/trace`)
ya existía en 3.5.3 (1/1).

## 6. Lo que NO cambió

- **Puerta X-API-Key: SIN CAMBIO.** Misma base backend, misma clave
  fallback: el conjunto de literales alfanuméricos de 14 caracteres es
  idéntico en ambas versiones (6 valores, mismo sha256
  `933ad702b448b9f9` para el literal de la clave; valor nunca impreso
  en ningún fichero ni informe). Misma clave Ed25519 pública OTA
  (sha256 `603e72dc…` en ambas). La 3.5.4 añade una tercera referencia
  a la base (la de AutoBlur) y 3 usos del header (cliente API, warm
  del relay, detect del relay), pero la puerta es la misma.
- **R01 (OpenAI STT realtime): SIN CAMBIO.** Mismo call site:
  `new WebSocket("wss://api.openai.com/v1/realtime?intent=transcription",
  {headers: {Authorization: Bearer …}})`, `setNoDelay(true)` al abrir.
  Solo renombrado de variables.
- **R02 (xAI realtime): SIN CAMBIO.** Misma validación de endpoint
  (`wss:`, host `api.x.ai`, puerto vacío o 443, path `/v1/realtime`,
  sin usuario/clave) y mismo mensaje de error. Solo renombrado.
- **T02 (Sentry intake): SIN CAMBIO.** DSN idéntico (sha256
  `86016f5d…`), conteo `sentry` 155/155, `ingest` 5/5.
- **U01 (feed/latest.yml): SIN CAMBIO** para el clon: el clon ya sirve
  3.5.4 desde v18 y el feed real sigue 3.5.4 (§1).
- **U02 (OTA manifest): SIN CAMBIO.** Manifiesto 65.621 B, sha
  `8015aa08…`, sigue en 3.3.7 (§1). Literales `ota-files.json` /
  `ota-manifest.json` presentes en ambas.
- **U03/U04 (updater / ficheros OTA): SIN CAMBIO.** `autoUpdater`
  30/30, `checkForUpdates` 13/13, `update-available` 2/2,
  `update-downloaded` 5/5, `electron-updater` 3/3, `app-update.yml`
  byte-idéntico (§3).
- **`ui-updates`: SIN CAMBIO semántico.** Mismo `POST
  ${base}/desktop/ui-updates` con `Content-Type`, `...apiKey ?
  {"X-API-Key": apiKey} : {}`, `X-Client-Version`, `X-Client-Platform`,
  `AbortSignal.timeout(15s)`, vaciado del outbox si ok o 400. Solo
  renombrado (`QD→K1`, `RA→bx`, etc.).

## 7. Renderer (`dist/assets/index-*.js`)

- Bundle principal: 3.5.3 `index-DPvWmDWj.js` (4.994.511 B) →
  3.5.4 `index-qiTnUceY.js` (5.057.723 B, +63.212 B).
- **`/v1/` paths: conjunto idéntico** (`/v1/client/sync`,
  `/v1/designer/a/`, `/v1/event`, `/v1/realtime`,
  `/v1/tickets/accept`, `/v1/verify`). **Hosts idénticos** (mismo
  conjunto de 23, incl. `dexter-backend-prod.up.railway.app`,
  `dexter.up.railway.app`, `widgets.up.railway.app`). Única URL nueva:
  el enlace del foro OBS (§4.3).
- **`access/status`: SIN CAMBIO semántico.** Mismo `POST
  "/access/status"` con `{device_id}`, mismo parseo de la respuesta
  (`unlocked` → persistir). Único delta: el helper de fetch pasa de
  `Tj(e,t,n)` a `Qj(e,t,n,o=gce)` — el llamador `QS(e,t=gce)` acepta
  ahora un timeout configurable (antes fijo). Body y forma de la
  llamada idénticos; el contenido exacto del builder de cabeceras
  (`...Pn()` vs `...Vn()`) no se verificó por separado (ver §9).
- Chunks nuevos: solo los 3 de AutoBlur (§5). Ningún fichero del asar
  eliminado en ninguna plataforma (Win 614→617, Mac 553→556; las
  diferencias Win↔Mac son solo módulos nativos por plataforma:
  `koffi-win32-x64` / `koffi-darwin-arm64` y artefactos de build
  `bufferutil`/`uiohook-napi`).

## 8. Borrador de contrato + parches propuestos

Borrador **solo** en `cliente-354/spec-draft/` (no en `spec/` ni en
`endpoints-estado.json` de producción):

- `spec-draft/endpoints-auto-blur.json` — 4 entradas B100–B103 en el
  formato de `spec/endpoints.json` (JSON válido, verificado con
  `python3 -m json.tool`).
- `spec-draft/endpoints-estado-auto-blur.json` — 4 entradas de estado
  (`inferido`, `sin_implementar`, `local: false`).
- `parches-propuestos.md` — P1 (spec, aplicar), P2 (estado, aplicar
  con decisión sobre el valor nuevo `sin_implementar`), **P3
  (`server.py`: SIN CAMBIO deliberado — no hay ninguna respuesta real
  observada que replicar; el 404 NestJS actual del clon ya es la rama
  `no_backend` que el cliente maneja)**, P4 (resto sin cambio).

Resumen de `endpoints-estado.json` pasaría de 299 a 303 endpoints
(backend 274 → 278, inferido 179 → 183) al aplicar P1+P2.

## 9. NO VERIFICADO

- **Respuestas reales de B100–B103** (cuerpos 200, errores 402/403/
  409, `detect_url` efectivo): exigen sesión Clerk firmada; sin la
  cuenta de javier no se pueden sondar. El contrato es inferido solo
  del parser del cliente.
- **Host real del relay de detección**: `detect_url` lo entrega el
  backend por sesión; puede ser el propio backend u otro host. Sin
  B100 real, desconocido.
- **Si el backend real ya implementa `/auto-blur/*`** (200 vs 404):
  desconocido sin sondeo con sesión.
- Handshake WS R01/R02 en vivo (`101`, `session.created/updated`,
  deltas): igual que en v18, sigue sin clave (el código no cambió,
  pero la observación en vivo sigue pendiente).
- Contenido exacto del builder de cabeceras del renderer para
  `access/status` (`Pn()` en 3.5.4 vs `Vn()` en 3.5.3): solo se
  verificó la forma (`...builder()`), no el cuerpo.
- Default de `enabled` de AutoBlur sin ajustes persistidos (el store
  carga ajustes guardados; el default en frío no se aisló).
- Comportamiento en ejecución de la 3.5.4 (updater, OTA, sesión
  packed contra el clon): el código es idéntico en esas rutas, pero no
  se ejecutó el cliente 3.5.4 en este bloque (eso es el BLOQUE 1 de
  ENTRADA-v19, no este).
- Variantes Mac zip x64/arm64 y DMG arm64: shas en el yml, ficheros no
  descargados ni verificados.
- `latest-linux.yml` no re-sondeado en este bloque.

## 10. Evidencia y ficheros (todo bajo `~/workspace/dexter-clon/cliente-354/`)

| Fichero | Contenido |
|---|---|
| `informe-cliente-354.md` | Este informe |
| `parches-propuestos.md` | P1–P4 (borrador, sin aplicar) |
| `spec-draft/endpoints-auto-blur.json` | B100–B103, formato spec |
| `spec-draft/endpoints-estado-auto-blur.json` | B100–B103, formato estado |
| `latest-yml.body` / `.headers` | Feed 3.5.4, 357 B, sha `dcee3111…` |
| `latest-mac-yml.body` / `.headers` | Feed Mac 3.5.4, 864 B, sha `a7fb4f23…` |
| `manifest.body` / `.headers` | Manifiesto OTA 3.3.7, 65.621 B, sha `8015aa08…` |
| `Dexter-Windows-3.5.4-Setup.exe` + `win-setup.headers` | Instalador, 115.048.880 B, sha512 verificado (§2) |
| `Dexter-Mac-3.5.4-x64-Installer.dmg` + `dmg-x64.headers` | DMG x64, 139.469.394 B, sha512 verificado (§2) |
| `exe-nsis/` / `exe-app/` / `exe-asar/` | NSIS, app Electron, asar Win extraídos |
| `dmg-hfs/` / `dmg-asar/` | HFS y asar Mac x64 extraídos |
| `mainjs-353-vs-354.diff` (2.968.434 B) | Diff por líneas (ruido de re-bundle; ver §4) |
| `urls-353.txt` / `urls-354.txt`, `urls-render-353.txt` / `urls-render-354.txt` | Conjuntos de URLs comparados |
| `lits-353.txt` / `lits-354.txt`, `lits2-*.txt`, `lits.diff`, `lits2.diff` | Conjuntos de literales comparados |
| `win-asar-files.txt` / `mac-asar-files.txt`, `win-files-353.txt` / `win-files-354.txt` | Listas de ficheros del asar |
| `extract_literals.py` / `extract_literals2.py` | Scripts de extracción de literales usados |

Tamaño total de `cliente-354/`: ~1,1 GB (instaladores + extracciones
completas). Espacio libre restante en el volumen: 81 GB. Ningún
secreto impreso en ningún fichero de este bloque (la clave fallback
solo se cita por longitud —14 caracteres— y por el sha256 de su
literal, `933ad702b448b9f9`; la DSN de Sentry y la clave pública
Ed25519, igual: solo hashes `86016f5d…` / `603e72dc…`).
