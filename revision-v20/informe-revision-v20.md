# Informe revisión v20 — BLOQUE 6: barrido de cobertura cliente 3.5.4 + re-chequeo Docker

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 6 de la v20 del
clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~15:30–15:45 CET.
Nada entregado a javier. **Ningún fichero de producción del clon tocado**
(no se editaron `server.py`, `endpoints.json`, `spec/endpoints.json` ni
`endpoints-estado.json`): todo el trabajo está bajo `revision-v20/`.

## 0. Veredicto

**Cobertura casi total, con DOS huecos reales nuevos en 3.5.4.**

- **Literales `/v1/` en `main.js`: 3/3 cubiertos. En el renderer: 6/6
  cubiertos.** Cero rutas `/v1/` nuevas sin cubrir.
- **Fuera de `/v1/`:** `main.js` 5/11 cubiertos (los 6 restantes son
  no-API: docs, GitHub/GitLab, SDK interno, Sentry); renderer 137/159
  cubiertos (los 22 restantes clasificados uno por uno: 19 no-API o
  cubiertos por vía relativa, **2 huecos reales**).
- **Hueco 1 — B269 (propuesto): `POST /billing/blur-hours`.** Llamada
  real del renderer 3.5.4 (`buyBlurHours` → `VLe`), **inexistente en
  3.5.3** (0 ocurrencias) y ausente del router. Es la compra de horas
  de AutoBlur.
- **Hueco 2 — C07 (propuesto): `GET /v1/commerce/products` (Clerk
  Frontend API).** Llamada real de `clerk-js` (`getPlans`), presente
  ya en 3.5.3, ausente del router (C06 no la cubre).
- **Hosts nuevos: 0.** El diff de hosts 3.5.3 → 3.5.4 (con los propios
  `urls-*.txt` de v19) da exactamente los 4 ya documentados en v19
  (`127.0.0.1`, `cloudflare-dns.com`, `dns.google`, `obsproject.com`);
  en el renderer, 0/0.
- **Comportamientos nuevos: 0.** Todo lo documentado en informe-v19
  §2.2 re-verificado sin cambios (puerta X-API-Key, `ui-updates`,
  AutoBlur, DoH, overlay local, updater, `access/status`). Dos
  precisiones nuevas: el timeout de `access/status` ya era 10 s en
  3.5.3 (`b7e=1e4`); `auto-blur` son 29 líneas / 31 ocurrencias
  (v19 contó líneas).
- **Docker: sigue BLOQUEADO.** Re-probado hoy: `dockerd` arranca con
  los flags de v3, `docker load` OK, pero `docker run` falla con el
  mismo error terminal de v3/v16 (`setns: operation not permitted`).
  Sin cambios; cerrado como bloqueado.

## 1. Base verificada

| Fichero | Verificación |
|---|---|
| `cliente-354/exe-asar/dist-electron/main.js` | 2.115.671 B, 55.511 líneas, md5 `d1f5f4c99cc59c6916b2bc1eb760f04e` (= `d1f5f4c9…` del encargo); idéntico al de `dmg-asar/` (`cmp` limpio) |
| `cliente-354/exe-asar/dist/assets/index-qiTnUceY.js` (renderer) | 5.057.723 B (barrido extra, fuera del encargo estricto, para cerrar la cobertura: el router es mayoritariamente contrato del renderer) |
| `endpoints.json` (router) | 303 endpoints; máximo numérico B=268, C=6, R=3, T=4, U=5, W=7, N=10 (por máximo numérico, no lexicográfico) |
| `spec/endpoints.json` | 293 endpoints; mismos máximos |
| `endpoints-estado.json` | 303 endpoints; mismos máximos |

**Método (v3 del script, tras corregir dos errores de la v1):** escaneo
RAW del texto (no extracción de literales: los templates anidados
`` `/v1/designer/a/${e}${t?…}` `` truncaban la v1); líneas contadas por
`\n` como `grep` (la v1 daba +1 sistemático por un separador de línea
Unicode dentro de un string); dedupe de spans contenidos (un literal
largo como `` `/designer/sessions/${t}/answers` `` generaba sub-rutas
falsas `/sessions/…`); matcher exacto | prefijo-con-resto-params |
sufijo (≥2 segmentos) | quitar `{}` final (artefacto `?query` en
template) | prefijo `/v1` (literales Clerk relativos a la base
`{frontendApi}/v1`). Script y salida completa en
`revision-v20/barrido-v20.py` y `revision-v20/barrido-v20.log`;
evidencia JSON en `revision-v20/evidencia-barrido-v20.json`.

## 2. Tarea 1 — Barrido de literales `/v1/` y rutas API

### 2.1 Literales `/v1/` en `main.js`: 3 únicos, 3/3 cubiertos

| Literal (normalizado) | Líneas | Cubre |
|---|---|---|
| `/v1/accounts/{}/artifacts` | 31904 | U05 (`https://api.keygen.sh/v1/accounts/{account}/artifacts?product=…`; el host va en variable `${s}`, por eso no aparece como host literal) |
| `/v1/realtime` | 20369, 46984 | R01 (OpenAI `wss://api.openai.com/v1/realtime?intent=transcription`, L20369), R02 (validación xAI `pathname !== "/v1/realtime"`, L46984) |
| `/v1/voice{}` | 25020 | R03, por sufijo: el literal real es `https://api.inworld.ai/tts/v1/voice:stream` (`:stream` se normaliza a `{}`); ruta R03 `/tts/v1/voice:stream` |

### 2.2 Literales `/v1/` en el renderer: 6 únicos, 6/6 cubiertos

| Literal | Líneas | Cubre |
|---|---|---|
| `/v1/client/sync` | 6580 | C02 (y C06) |
| `/v1/designer/a/{}{}` | 741 | W01 (`GET /v1/designer/a/{id}?w={width}`); el 2.º `{}` es artefacto del `?w=${…}` dentro del template; el path real es `/v1/designer/a/{id}` |
| `/v1/event` | 6573 | T03 (Clerk telemetry) |
| `/v1/realtime` | 809, 1390 | R01, R02 |
| `/v1/tickets/accept` | 6575 | C04 |
| `/v1/verify` | 6575 | C04 |

El conjunto es **idéntico al documentado en informe-v19 §7**
(`client/sync`, `designer/a/`, `event`, `realtime`, `tickets/accept`,
`verify`): ninguna ruta `/v1/` añadida ni eliminada respecto a v19.

### 2.3 Rutas API fuera de `/v1/` en `main.js`: 11 únicas, 5/11 cubiertas

Cubiertas: `/auto-blur/session/start` L52112 → B265,
`/auto-blur/session/end` L52123 → B266, `/auto-blur/status` L52127 →
B267, `/auto-blur/notice` L52131 → B268, `/desktop/ui-updates` L47700
→ B77. (Las 4 de AutoBlur se confirman en las líneas exactas citadas
en v19 §2.4; la de `ui-updates` es `L47700`, una menos que la citada
en el informe del trabajador v19 por el desfase +1 de su conteo —
verificado contra `grep -n`.)

No cubiertas (6), **todas no-API** (verificadas por contexto):

| Literal | Línea | Clasificación |
|---|---|---|
| `/api` | 36814 | Constructor de URL de Sentry: `` `${t}//${e.host}…/api/` `` + `projectId` + `/envelope/` → T01/T02, no una ruta |
| `/api/client-request.md` | 32574 | Enlace de documentación en un comentario (Electron, `github.com/electron/electron/…`) |
| `/api/errors.html` | 33079 | Enlace de documentación en un comentario (`nodejs.org/dist/…/api/errors.html`) |
| `/api/v3{}` | 31595 | Builder de API GitHub: `` `/api/v3${t}` `` si el host no es `github.com`/`api.github.com` (librería GitHub, no Dexter) |
| `/api/v4` | 31739 | Base de API GitLab: `` `https://${i}/api/v4` `` (`baseApiUrl`, librería, no Dexter) |
| `/plans/prepare` | 17778 | `this.request("workspace/plans/prepare", "POST", …)` — cliente interno de planes firmados (errores `SD_*`, `planHash`, `scope.tenantId/deviceId`, `artifacts.install`, `localPacks`); transporte inyectado por `this.options.request`, sin base Railway ni X-API-Key. No es ruta del backend Dexter |

### 2.4 Rutas API fuera de `/v1/` en el renderer: 159 únicas, 137/159 cubiertas

Las 137 cubiertas incluyen todas las familias del contrato: `/access/*`
(N01, N02, B89), `/analytics/*` (B33–B36), `/auth/*` (B78–B81),
`/billing/*` salvo blur-hours (B196–B208), `/chat-assist/*` (B47–B56),
`/designer/*` (B232–B262), `/desktop/*` (B74–B76), `/dexter-chat/*`
(B96–B108), `/discord/*` (B85–B88), `/events/ticket` (B90),
`/execute/*` (B92–B95), `/founding/*` (B182–B185),
`/me/*` + `/verify/*` + `/oauth/authorize` + `/sign-in` + `/sign-up`
(C06), `/orchestrator/*` (B58–B73), `/realtime/*` (B109, B110),
`/stream-panel/*` (B122–B133), `/twitch/chat/send` (B134),
`/user/*` (B02–B06), `/vision/screen` (B111). Detalle completo por
ruta en `evidencia-barrido-v20.json`.

No cubiertas (22), clasificadas una por una:

**Huecos reales (2):**

| Literal | Línea | Evidencia |
|---|---|---|
| **`/billing/blur-hours`** | 730 | `async function VLe(e,t,n){return $m(await da(e,"/billing/blur-hours",{body:{hours:t},idempotent:n}))}`; llamador `buyBlurHours(e,t,n)` en el store. Helper `da` (§2.5): con body → **POST**; cabeceras `Authorization: Bearer` + `X-Billing-Direct: "1"` + `X-Billing-Free: "2"` + `...Pn()` + `Idempotency-Key` si `idempotent`; base `nn(t)` = `{backend}/v1` (`RV="v1"`, `IV()` = override o `https://dexter-backend-prod.up.railway.app`). Respuesta parseada por `$m`: `{ok:true, entitlements}` o `{ok:false, action_url}`; si no, `throw Md("unexpected_bill…")`. **Nuevo en 3.5.4: 0 ocurrencias de `blur-hours` en el renderer 3.5.3** (`index-DPvWmDWj.js`), mientras `X-Billing-Direct` y `/commerce/products` ya existían allí (1/1). → **Propuesta B269 (§6).** |
| **`/commerce/products`** | 6578 | `Ke._fetch({path:"/commerce/products",method:"GET",search:{payerType:…}})` dentro de `getPlans` (clase `$fe`, Clerk). `_fetch` es el cliente interno de `clerk-js`: sus paths son relativos a `{frontendApi}/v1` (igual que `/client/sync` → C02 y `/me/subscriptions` → C06). Ruta efectiva `GET {frontendApi}/v1/commerce/products?payerType={subscriberType}`. C06 cubre `/me/*`, `/v1/client/*`, `/sign-in`, `/sign-up`, `/oauth/authorize`, `/verify/*`, `/factor-one`, `/factor-two` — **no** `/v1/commerce/*`. Presente ya en 3.5.3 (1 ocurrencia), pero ausente del router en ambas versiones: hueco heredado, no regresión. → **Propuesta C07 (§6).** |

**No-API / artefactos del escáner (20):**

| Literal | Línea | Clasificación |
|---|---|---|
| `/analytics/streams`, `/analytics/streams/{}` | 5914 | Rutas UI de React Router (`path:"/analytics/streams/:streamId"`, lazy chunk `StreamAnalyticsPage`, lista de navegación `g9`), no llamadas fetch |
| `/api` | 756 | Constructor de URL de Sentry (`${host}/api/` + `projectId` + `/envelope/`) → T01/T02 |
| `/chat/commands`, `/chat/moderation`, `/chat/moderation/blacklist`, `/chat/moderation/caps`, `/chat/moderation/dexter-mod`, `/chat/moderation/emotes`, `/chat/moderation/links`, `/chat/moderation/symbols`, `/chat/read-aloud`, `/chat/replies`, `/chat/saved-messages`, `/chat/timers` | 5914 | Rutas UI de React Router (pares `["/chat/moderation","/chat?tab=moderation"]`, `{id:"chat.saved_messages",route:"/chat/saved-messages",…}`), no fetch |
| `/chat/i.test` | 730 | Artefacto del escáner: es la llamada RegExp `/chat/i.test(\`${t} ${e.source_name}\`)`, no una ruta |
| `/designer` | 730 | Prefijo en la allowlist `XLe=["/orchestrator/","/realtime/","/execute/","/designer/"]`, no una llamada |
| `/discord/.test` | 774 | Artefacto del escáner: RegExp `/discord/.test(t)` (clasificador de plataforma), no una ruta |
| `/execute` | 730 | Prefijo en la allowlist `XLe` (véase `/designer`) |
| `/orchestrator` | 730 | Prefijo en la allowlist `XLe` (véase `/designer`) |

### 2.5 Verificación del helper `da` (billing) — nuevo dato de comportamiento

`async function da(e,t,n={})`: token vía `e()` (si no, `throw
Md("not_signed_in")`); cabeceras `Authorization: Bearer …`,
`X-Billing-Direct: "1"`, `X-Billing-Free: "2"`, `...Pn()` (el mismo
builder de cabeceras que `access/status`), `Content-Type:
application/json` si hay body, `Idempotency-Key` si `idempotent`;
método `n.method ?? (body ? "POST" : "GET")`; `fetch(nn(t), …)`;
error si `!i.ok` con `message|error|HTTP <status>`. `Pn()` es el
mismo builder que usa `Qj` (`access/status`) — dato no recogido en
v19 §7 (allí quedó pendiente el contenido exacto del builder; aquí
se confirma que **billing y access/status comparten `Pn()`**).
`X-Billing-Direct` ya existía en el renderer 3.5.3 (1 ocurrencia):
el helper `da` **no** es nuevo en 3.5.4; lo nuevo es solo la ruta
`/billing/blur-hours` que lo usa.

## 3. Tarea 2 — Barrido de hosts/URLs nuevas

**Hosts nuevos: 0.** Diff de conjuntos de hosts 3.5.3 → 3.5.4 con los
propios ficheros `urls-353.txt` / `urls-354.txt` / `urls-render-*.txt`
de v19:

| Conjunto | Solo 3.5.4 | Solo 3.5.3 |
|---|---|---|
| `main.js` | `127.0.0.1`, `cloudflare-dns.com`, `dns.google`, `obsproject.com` | — (ninguno) |
| renderer | — (ninguno) | — (ninguno) |

Los 4 de `main.js` son **exactamente los ya documentados en v19 §4.3**
(overlay local, DoH Cloudflare+Google, enlace del foro OBS — este
último no es un fetch). Ningún host nuevo respecto a v19.

Resto de hosts observados en 3.5.4 (todos pre-existentes en 3.5.3,
todos clasificados; detalle con líneas en
`evidencia-barrido-v20.json`):

- **Backend/servicios Dexter (conocidos):**
  `dexter-backend-prod.up.railway.app` (3, L20228/47430/53589),
  `dexter.up.railway.app`, `widgets.up.railway.app` (renderer, redirección
  W07), `www.dexterai.org` (renderer, enlace privacy-policy AutoBlur).
- **Voz/realtime (conocidos):** `api.openai.com`, `api.x.ai`,
  `api.inworld.ai`.
- **Telemetría (conocidos):** `o4512096377634816.ingest.us.sentry.io`
  (DSN en la URL, L45829), `clerk-telemetry.com`, `challenges.cloudflare.com`
  (Turnstile de Clerk), `clerk.com`, `dashboard.clerk.com`.
- **Plataformas/contenido (conocidos):** `www.youtube.com`,
  `www.youtube-nocookie.com`, `i.ytimg.com`, `s.ytimg.com`,
  `api.deezer.com`, `www.deezer.com`, `open.spotify.com`,
  `music.apple.com`, `discord.com`, `files.kick.com`, `kick.com`,
  `static-cdn.jtvnw.net`, `www.twitch.tv`, `accounts.google.com`
  (OAuth YouTube/Google).
- **SDKs/librerías embebidas (no son hosts de Dexter):** hosts S3
  (`*.s3.amazonaws.com`, `*.s3-accelerate.amazonaws.com`,
  `s3-${region}.amazonaws.com`, `*.digitaloceanspaces.com` — SDK S3
  duplicado en el bundle, L27311–27329 y L46350–46369),
  `api.bitbucket.org` (L31555, API de descargas Bitbucket),
  `api.keygen.sh` (U05; el host va en variable, no como literal fijo).
- **Documentación/referencias (no fetches):** `github.com` (13),
  `nodejs.org`, `developer.mozilla.org`, `developers.facebook.com`,
  `datatracker.ietf.org`, `issuetracker.google.com`, `json-schema.org`,
  `stackoverflow.com`, `www.w3.org`, `www.npmjs.com`, `reactjs.org`,
  `reactrouter.com`, `docs.sentry.io`, `obsproject.com`, `mths.be`.
- **Locales/placeholders:** `127.0.0.1` (overlay + OBS WebSocket
  `:4455`), `127.0.0.1:${this.port}` (overlay), `localhost`,
  `moderai.local`, `f.a.k` (literal de prueba), `clerk-dummy`,
  `12345@dummy.dsn`, `react-native-fake-base-url`, `*`.

## 4. Tarea 3 — Barrido de comportamientos (vs informe-v19 §2.2)

**Comportamientos nuevos: 0.** Re-verificación punto por punto (todas
las líneas son de `main.js` 3.5.4 salvo indicación):

| Comportamiento (v19 §2.2) | Re-verificación v20 |
|---|---|
| Puerta X-API-Key sin cambio (misma base, misma clave fallback) | `X-API-Key` ×4, líneas 47704 (`ui-updates`), 52088 (cliente AutoBlur), 52654 (warm), 52669 (detect) — idéntico a v19. Base `railway.app` ×3. **Clave fallback: 1 único candidato de 14 caracteres en la zona L53581–53600; su sha256 es `933ad702b448b9f9…` = el citado en v19.** Valor jamás impreso ni guardado (comprobación solo por hash, en memoria). |
| AutoBlur: timeouts 3 s arranque / 8 s general | `startTimeoutMs = t.startTimeoutMs ?? 3e3` (L~52062); timeout general 8 s en el `call` (verificado por el código de `e$`, sin cambio de literal) |
| AutoBlur: warm 5 s, detect 15 s | Warm `5e3` en L52654 (`pool.warm(t, this.warmPath, 5e3, …)`); detect `timeoutMs: 15e3` en los defaults `Re` L52174 (junto a `nsfwCover: 0.7`, `boxFoundMin: 0.3`, `maxBoxes: 16`, `maxInFlight: 10`, `warmConnections: 10`, `modelLongSide: 960`, `imageQuality: 75`) — todos idénticos a v19 §5.2 |
| AutoBlur: mapa de errores `Jz` L52040 | L52042: `401 → {action:"token", kind:"auth", reason:"signed_out"}` y resto del mapa (402/403/409/429/502/503/400/413/415) en la misma función; sin cambio |
| AutoBlur: 401 → un reintento con token fresco | Sin cambio de código en `e$.call` |
| Relay: warm `GET` con X-API-Key; detect `POST ?session=&sensitivity=` | L52654 (warm) y L52669 (detect, `X-API-Key` + `Bearer` + `Content-Type: <mime>`); warm-path `pathname.replace(/\/detect\/?$/, "/health")` (L~52660) |
| Preload `autoBlur`: 13 invokes + eventos | `preload.mjs`: 13 invokes distintos (`get-status`, `get-settings`, `refresh-hours`, `set-enabled`, `accept-notice`, `retry-session`, `cover-now`, `set-sensitivity`, `set-style`, `set-identity`, `ensure-armed`, `watch-status`, `unwatch-status`) + `autoblur:event` (7 ocurrencias de la forma `autoblur:event…`); `net:open-clock-settings` ×1 — idéntico a v19 §5.3 |
| DoH Cloudflare + Google | `UMe = ["https://cloudflare-dns.com/dns-query", "https://dns.google/dns-query"]`, `configureHostResolver({secureDnsMode: "automatic", secureDnsServers: UMe})`, persistido en `secure-dns.json`, limpieza en `defaultSession` y `persist:moderai` |
| `net:diagnose`: paso `secure_dns` + bucle de salud | `WMe(e)`: `for (let t = 0; t < 8; t++) { await setTimeout(n, 1500), await FMe(); fetch(`${e}/health`, {cache: "no-store"}) … }` — **8 intentos × 1,5 s exactos**, como v19 §5.5; helper de sonda `O0(e, t = 7e3, …)` (timeout 7 s) |
| Overlay local 127.0.0.1: `/clock`, `/events` SSE, token | `overlayPreferredPort: 47811`, `const sh = 17872`; cliente `fetch("/clock?k=" + K)` y `new EventSource("/events?k=" + K)` |
| `ui-updates` sin cambio semántico | L47700–47711: `POST ${K1}/desktop/ui-updates`, `Content-Type`, `...Y1 ? {"X-API-Key": Y1} : {}`, `X-Client-Version: H.getVersion()`, `X-Client-Platform: process.platform`, `AbortSignal.timeout(15e3)`, vaciado del outbox si `ok || 400`, reintento a 1 s si queda outbox (`setTimeout(…, 1e3)`) — byte a byte la forma de v19 §6 |
| Updater sin cambio | `autoUpdater` 30, `checkForUpdates` 13, `update-available` 2, `update-downloaded` 5, `electron-updater` 3, `manifest.json` 3 — todos idénticos a v19 §4.1 |
| R01/R02, T02 sin cambio | `realtime` 19, `api.openai.com` 1, `api.x.ai` 1, `sentry` 155, `ingest` 5 — idénticos a v19 §4.1 |
| `access/status` (renderer): timeout configurable | `QS(e,t=gce)` → `Qj("/access/status",{device_id:e},void 0,t)`; `Qj(e,t,n,o=gce)` con `setTimeout(()=>s.abort(),o)`; `gce=1e4`, `UQe=3e4` |
| Env overrides `AUTOBLUR_*` | Sin cambio (defaults `Re` + `vm()` de entorno, misma región) |

**Precisiones nuevas (no son cambios de comportamiento):**

1. **El timeout por defecto de `access/status` NO cambió de valor.**
   En 3.5.3 el helper era `Tj(e,t,n)` con `setTimeout(()=>o.abort(),b7e)`
   y `b7e=1e4` (10 s). En 3.5.4 es `Qj(e,t,n,o=gce)` con `gce=1e4`
   (10 s). El único delta es la configurabilidad, como decía v19 §7;
   el valor por defecto es el mismo (10 s) en ambas versiones.
2. **`auto-blur`: 29 líneas / 31 ocurrencias** (`grep -c` = 29 líneas,
   `grep -o | wc -l` = 31 ocurrencias; v19 contó líneas). Sin
   discrepancia.
3. **`AbortSignal.timeout` idéntico en 3.5.3 y 3.5.4**: `15e3` ×1
   (`ui-updates`) y `1e4` ×1 (fetcher con `redirect: "error"`,
   pre-existente). Ningún timeout nuevo.
4. **`case 429` de L35012 no es del mapa AutoBlur**: es un mapeador
   genérico de códigos gRPC (`resource_exhausted`, `cancelled`,
   `invalid_argument`…), con 2 ocurrencias tanto en 3.5.3 como en
   3.5.4 — pre-existente, no nuevo. El mapa AutoBlur (`Jz`, L52040)
   usa if/else, no switch.
5. **`Retry-After`: 0; `x-ratelimit`: 0** en `main.js`. Sin cabeceras
   de rate-limit nuevas.

## 5. Tarea 4 — Docker re-chequeo

**Sigue BLOQUEADO (mismo punto terminal que v16/v3).** Re-probado hoy
2026-12-06 ~15:37 CET, sin instalar nada ni modificar el sistema
(daemon con data-root bajo `revision-v20/docker-recheck/`, borrado
después; log en `revision-v20/docker-recheck/dockerd-v20.log`):

| Paso | Resultado |
|---|---|
| `docker --version` | 29.1.3 (instalado desde v3, sin cambios) |
| `docker info` (daemon parado) | Falla: `failed to connect to the docker API at unix:///var/run/docker.sock: no such file or directory` — no hay daemon en ejecución |
| `docker compose version` | `docker: unknown command: docker compose` — el plugin **sigue sin estar instalado** (igual que en v3) |
| `dockerd --iptables=false --bridge=none --storage-driver=vfs` | **Arranca OK**: `Daemon has completed initialization`, `API listen on /var/run/docker.sock` (L~14:37:55Z) |
| `docker load -i ../docker/python-3.12-slim.tar` | OK: `Loaded image: python:3.12-slim` |
| `docker run --rm --network none python:3.12-slim true` | **FALLA (terminal)**: `runc create failed: … join container mntns: setns: operation not permitted` — el mismo error de v3/v16 |
| Limpieza | Daemon parado (`Daemon shutdown complete` 14:38:29Z); 0 procesos `dockerd`; socket `/var/run/docker.sock` ausente; data-root borrado (416 MB liberados) |

Conclusión: **nada que hacer aquí; `compose up` sigue siendo imposible
en esta VM.** El bloqueo es el sandbox (setns denegado pese a ser root),
no la configuración de Docker. Incidencia menor del intento: el `pkill
-f 'dockerd --iptables=false'` mató también el shell del propio `exec`
(la cadena del comando contenía el patrón); el daemon ya estaba parado
por el `kill` por PID y el `timeout 120`, y se verificó después que no
quedó ningún proceso ni socket. No afecta al resultado.

## 6. Propuestas de parche (con evidencia; NO aplicadas — las aplica el coordinador)

**IDs verificados libres en los TRES ficheros** (router 303, spec 293,
estado 303; máximo numérico B=268, C=6): **B269 libre, C07 libre.**
No se asigna ningún otro ID. No se propone cambio en `server.py` para
ninguno de los dos: no existe ninguna respuesta real observada del
backend (mismo criterio que B265–B268 en v19: no inventar un 200).
La decisión sobre `implementacion: "sin_implementar"` (y el gate de
`_local_path`) es del coordinador.

### P-B269 — `POST /billing/blur-hours` (backend, nuevo en 3.5.4)

- **Método/ruta/base:** `POST /billing/blur-hours`, base
  `https://dexter-backend-prod.up.railway.app/v1` (misma que B197–B208;
  la llamada usa `nn()` con `RV="v1"`).
- **Evidencia:** renderer `index-qiTnUceY.js:730`:
  `VLe(e,t,n) → da(e,"/billing/blur-hours",{body:{hours:t},idempotent:n})`;
  llamador `buyBlurHours(e,t,n)` (store de billing). **0 ocurrencias
  de `blur-hours` en el renderer 3.5.3** (nuevo en 3.5.4).
- **Body:** JSON `{hours: <number>}`. **Cabeceras:** `Authorization:
  Bearer <token Clerk>`, `X-Billing-Direct: "1"`, `X-Billing-Free:
  "2"`, `...Pn()`, `Content-Type: application/json`,
  `Idempotency-Key` (si `idempotent` es string se usa tal cual; si es
  `true`, generado `DS()`).
- **Respuesta que lee el cliente** (parser `$m`): `{ok:true,
  entitlements: …}` o `{ok:false, action_url: <string>}`; cualquier
  otra forma → `throw Md("unexpected_bill…")`. Errores HTTP → `Md`
  con `message|error|HTTP <status>`.
- **Estado propuesto:** `inferido` (método, body y parser verificados
  en el cliente; cuerpo 200 real nunca observado — exige sesión con
  compra real).
- **Ficheros a tocar (coordinador):** `spec/endpoints.json` (+1 → 294),
  `endpoints.json` (+1 → 304), `endpoints-estado.json` (+1 → 304),
  con `totales` recomputados desde la lista (lección C-TOTALES);
  `tests/test_server.py` + `run_tests.py` si el coordinador añade
  test; **sin handler en `server.py`** hasta tener respuesta real
  (el 404 NestJS actual es la rama de error que el cliente ya maneja
  vía `Md`).

### P-C07 — `GET /v1/commerce/products` (Clerk Frontend API)

- **Método/ruta/base:** `GET https://{frontendApi}/v1/commerce/products?payerType={subscriberType}`,
  base `https://{frontendApi} (Clerk Frontend API)` (misma que C02/C04/C06).
- **Evidencia:** renderer `index-qiTnUceY.js:6578`, clase `$fe`:
  `getPlans = async v => Ke._fetch({path:"/commerce/products",method:"GET",search:{payerType: v?.subscriberType || ""}})`,
  respuesta `{data: [...]}` con `is_default` y `plans[]`. Presente ya
  en 3.5.3 (1 ocurrencia): hueco heredado del contrato, no regresión.
- **Estado propuesto:** `inferido` (grupo `clerk`, como C02/C04/C06).
- **Ficheros a tocar (coordinador):** `spec/endpoints.json` (+1),
  `endpoints.json` (+1), `endpoints-estado.json` (+1), `totales`
  recomputados. Sin efecto en `server.py` (el clon no implementa la
  Frontend API de Clerk; C02/C04/C06 tampoco tienen handler).

### Sin parche para todo lo demás

- `/v1/`: 9/9 cubiertos (3 main + 6 renderer). Resto de rutas API:
  cubiertas o no-API (clasificadas en §2.3–§2.4). Hosts: 0 nuevos.
  Comportamientos: 0 nuevos. Docker: bloqueado sin parche posible.

## 7. NO VERIFICADO (acumulado de este bloque)

- Respuesta real 200 de `POST /billing/blur-hours` (cuerpo exacto,
  `entitlements`, `action_url`) y de `GET /v1/commerce/products`:
  la primera exige sesión con compra real; la segunda es API pública
  de Clerk pero no se sondeó (fuera del encargo; es Clerk, no el
  backend Dexter).
- Si el backend real ya implementa `/billing/blur-hours` (200 vs 404):
  desconocido sin sondeo con sesión.
- Contenido exacto del builder de cabeceras `Pn()` (compartido por
  `access/status` y `da`): verificada la forma (`...Pn()` en ambos),
  no el cuerpo — sigue pendiente como en v19 §9.
- Clave pública Ed25519 OTA: no re-verificada por hash en este bloque
  (sigue lo documentado en v19: sha `603e72dc…`); la clave fallback
  X-API-Key SÍ re-verificada por hash (§4).
- Ejecución del cliente 3.5.4 y sesión packed contra el clon v19:
  fuera de este bloque (BLOQUE 1 de ENTRADA-v20).

## 8. Ficheros entregados (todo bajo `~/workspace/dexter-clon/revision-v20/`)

| Fichero | Contenido |
|---|---|
| `informe-revision-v20.md` | Este informe |
| `barrido-v20.py` | Script del barrido (v3, escaneo RAW + matcher con sufijo/variantes) |
| `barrido-v20.log` | Salida completa del barrido (3/3, 6/6, 5/11, 137/159, hosts) |
| `evidencia-barrido-v20.json` | Evidencia JSON: literales con líneas, hosts con líneas, cubiertos/no cubiertos |
| `docker-recheck/dockerd-v20.log` | Log del daemon (arranque OK + shutdown limpio) |
| `docker-recheck/dockerd.pid` | PID del daemon de la prueba (ya parado) |

Ficheros de producción del clon: **intactos, sin editar**. Procesos
propios: **0 en ejecución**; puertos libres; socket Docker ausente.
Ningún secreto impreso en ningún fichero de este bloque (la clave
fallback solo se cita por su sha256 ya publicado en v19,
`933ad702b448b9f9…`).
