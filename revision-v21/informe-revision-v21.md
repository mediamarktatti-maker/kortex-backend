# Informe revisión v21 — BLOQUE 3: segundo barrido de cobertura del renderer 3.5.4 + pistas abiertas

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 3 de la v21 del
clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~15:56–16:30 CET.
Nada entregado a javier. **Ningún fichero de producción del clon tocado**
(no se editaron `server.py`, `endpoints.json`, `spec/endpoints.json` ni
`endpoints-estado.json`): todo el trabajo está bajo `revision-v21/`.

## 0. Veredicto

**Cero endpoints nuevos. Cobertura confirmada, con tres pistas abiertas
cerradas y dos correcciones a v20.**

- **Renderer, segunda pasada (los 76 chunks JS, no solo el index):**
  `/v1/` 6/6 cubiertos; rutas API fuera de `/v1/` 218/319 cubiertas; los
  101 no cubiertos se clasifican uno por uno (§2.3) y **ninguno es una
  llamada fetch real sin cubrir**.
- **Control cruzado independiente (`nn()`/`da()`/`Qj()`): 40/42 args
  literales cubiertos; los 2 restantes son artefactos** (comparación de
  origen, y B178 con un fallo del matcher — §2.4).
- **El escáner de v20 tenía un hueco: 14 rutas `nn(...)` reales del
  renderer no se escanearon** (segmentos fuera de su lista). Las 14
  **sí estaban en el router** (B172/B173, B156–B158, B142–B144, etc.):
  hueco del escáner, no del contrato. Corregido en el barrido v21 (§2.2).
- **`/chat/moderation/*` y `/analytics/streams`: confirmados UI-only**,
  salvo el `rerun` (B36, cubierto). Allowlist `XLe` sin cambios.
- **`main.js`: `/v1/` 3/3; API fuera de `/v1/` 5/21** (16 no cubiertos,
  todos clasificados; 10 son artefactos nuevos de mi escaneo ampliado).
- **Pista `Pn()` — CERRADA con código literal** (§4.1): `Pn()` =
  `X-API-Key` (fallback u override) + `X-Client-Timezone` (zona IANA).
  La clave fallback es la misma ya documentada en v19 (mismo sha256);
  su valor **no se imprime en ningún fichero ni en este informe**.
- **Pista `enabled` AutoBlur — CERRADA** (§4.2): **en frío es `false`**.
  Default `t4.enabled: !1` (main.js L53528); solo el usuario lo enciende.
- **Pista `Retry-After` / `x-ratelimit` — CERRADA** (§4.3): ningún código
  del cliente emite `Retry-After: 0` ni `x-ratelimit: 0`. El `: 0` de
  v20 §4.5 era el recuento (0 ocurrencias). La única `Retry-After` del
  cliente es una lectura del SDK Sentry; `x-ratelimit-*` es cabecera de
  respuesta del backend real (sondeo v8).
- **Hosts nuevos: 1 URL, no un host nuevo — y es una corrección a v20.**
  El enlace al foro OBS (`composite-blur.1780`) es nuevo en 3.5.4
  **también en el renderer** (v20 §3 decía 0/0 — incorrecto). No es un
  fetch: es el enlace "get plugin" de AutoBlur (§5).
- **Propuestas de parche: NINGUNA con ID nuevo.** B270 y C08 quedan
  libres y sin asignar. La única familia con matiz es `/screen-watch`
  (7 sub-paths bajo B178, pre-existentes en 3.5.3): se deja la decisión
  al coordinador (§6).

## 1. Base verificada

| Fichero | Verificación |
|---|---|
| `cliente-354/exe-asar/dist-electron/main.js` | 2.115.671 B, 55.511 líneas, md5 `d1f5f4c99cc59c6916b2bc1eb760f04e` (= v20; idéntico al de `dmg-asar/`) |
| `cliente-354/exe-asar/dist/assets/index-qiTnUceY.js` (renderer index) | 5.506.544 B, 6.581 líneas, md5 `c0ced4cc2d9bf4731e6eb22828714ff0`, mtime 2026-12-06 14:10 (sin cambios desde v20). Nota de medida: v20 §1 y el barrido v21 cuentan **caracteres** tras decodificar UTF-8 (5.057.723), no bytes; lo mismo en main.js (2.112.358 chars vs 2.115.671 B) |
| `endpoints.json` (router) | **305 endpoints** (B269 y C07 ya aplicados por el coordinador tras v20); máximo numérico B=269, C=7, N=10, R=3, T=4, U=5, W=7 |
| `spec/endpoints.json` | 295 endpoints; mismos máximos |
| `endpoints-estado.json` | 305 endpoints; mismos máximos |
| **IDs libres verificados en los TRES ficheros** | **B270 libre, C08 libre** (y todos los superiores) |

**Método:** `barrido-v21.py` = `barrido-v20.py` v3 (escaneo RAW +
matcher) con (a) `API_FIRST` ampliado con 41 segmentos nuevos
(`assistant`, `scheduled-actions`, `reminders`, `workflows`,
`wakeword`, `timers`, `stream-manager`, `polls`, `notifications`,
`game`, `diagnostics`, `assistant-chat`, `moderation`, `streams`,
`blur`, …); (b) barrido de **todos** los chunks JS de `dist/assets`
(76) y de `dist-electron` entero (4 ficheros); (c) extracción directa
de args literales de `nn()`/`da()`/`Qj()` como control cruzado
independiente del escaneo por segmentos. Script y salida completa en
`revision-v21/barrido-v21.py` y `revision-v21/barrido-v21.log`;
evidencia JSON del barrido en
`revision-v21/evidencia-barrido-v21.json`; evidencia de las pistas en
`revision-v21/evidencia-pistas-v21.json`.

## 2. Tarea 1 — Segundo barrido del renderer 3.5.4 (todos los chunks)

### 2.1 Inventario de chunks: v20 barrió 1 de 76

`exe-asar` contiene 125 ficheros JS/MJS: 4 en `dist-electron`, **76 en
`dist/assets`**, 2 en `dist/wakeword`, 43 en `node_modules` (librerías
de terceros: koffi, pngjs, uiohook-napi, bufferutil, utf-8-validate,
node-gyp-build). v20 barrió solo `index-qiTnUceY.js`; **los otros 75
chunks JS no se barrieron nunca hasta este bloque**. v21 los barre
todos (8,8 MB de JS en total; el index son 5,5 MB).

Control de los no barridos: `dist/wakeword/capture.worklet.js` 0
menciones de backend/`/v1/`/fetch; `ort-wasm-simd-threaded.mjs` solo
`fetch(a/b, {credentials:"same-origin"})` para cargar binarios wasm
(ONNX Runtime, no API); `node_modules`: 0 menciones de
`dexter-backend`/`railway.app`, 0 `/v1/` en `koffi/index.js`.

Por chunk (solo los que aportan literales): index 6 `/v1/` + 277 API;
AppShell 32 API; ShootDexterPage 14 API (webp); NotchPage 4; pollsApi
4; SettingsPage 3; WidgetsPage 3; ChatPage 2; MusicPage 2;
PlaylistPage 2; TemplatesPage 2; AnalyticsPage 1; StreamAnalyticsPage
1; playErrors 1; presets 1; useStreamPanelActive 1. El resto, 0.
**`/v1/`: 0 literales en los 75 chunks distintos del index.**

### 2.2 El hueco del escáner v20: 14 rutas `nn(...)` no escaneadas (pero cubiertas)

Comparando los args literales de `nn(...)` del index contra la
evidencia v20, estas 14 rutas **no aparecían en v20** porque sus
primeros segmentos no estaban en `API_FIRST`:

| Ruta | Cubre |
|---|---|
| `/assistant-settings` (GET + PATCH) | B172, B173 |
| `/scheduled-actions`, `/scheduled-actions/claimable` | B156–B159 |
| `/reminders` | B142–B144 |
| `/workflows/draft` | B164–B166, B168 |
| `/wakeword/samples` | B177 |
| `/timers/create`, `/timers/all` | B153, B152 |
| `/stream-manager/prep`, `/stream-manager/did` | B112/B121, B120/B121 |
| `/polls/state` | B139 |
| `/notifications/preferences` | B150, B151 |
| `/game/shoot-dexter/scores`, `/game/shoot-dexter/runs` | B181, B180 |
| `/diagnostics/report` | B175 |
| `/assistant-chat/summarize` | B174 |

**Las 14 estaban ya en el router.** Es un hueco del escáner v20, no
del contrato; el barrido v21 las re-escanea y las confirma cubiertas.
Lección para el próximo barrido: el control cruzado por `nn()`/`da()`/
`Qj()` es obligatorio, no opcional — el escaneo por segmentos depende
de una lista manual.

Hallazgo lateral del mismo control: **`/notes` también se sirve por
`pi()` (= `nn` exportado como `eC`)** desde `NotesPage-DrYfTup3.js`
(`fetch(pi('/notes…'))`, `pi('/notes/${id}')`, `pi('/notes')` POST):
cubierto por B226–B230 (+ B240). Y **`/diagnostics/upload`** (Settings
→ `fetch(nt('/diagnostics/upload'))`): cubierto por B176.

### 2.3 Rutas API fuera de `/v1/` en el renderer (todos los chunks): 218/319

**Cubiertas (218):** todas las familias del contrato, incluidas las 14
de §2.2, `/notes` (B226–B230), `/diagnostics/upload` (B176),
`/analytics/streams/{id}/rerun` (B36, §2.4), `/polls/start|stop`
(B140/B141, chunk `pollsApi`), `/workflows/*` (B162–B171),
`/screen-watch` (B178, §2.5), `/billing/blur-hours` (B269, ya aplicado).

**No cubiertas (101), clasificadas:**

- **16 se resuelven quitando la comilla/backtick final** (artefacto de
  mi escaneo ampliado, que captura `"/segmento"`): `/assistant-settings"`
  → B172/B173, `/chat-assist"` → B47/B48, `/client"` → C06, `/event"` →
  T03, `/events"` → B91, `/me"` → B01/C06, `/notifications"` → B145,
  `/reminders"` → B142–B144, `/scheduled-actions"` → B156–B158,
  `/sign-in"`/`/sign-up"` → C06, `/stream-manager"` → B121, `/user"` →
  C03, `/verify"` → C04/C06, `/widgets"` → B222–B224, `/workflows"` →
  B162–B166.
- **Rutas UI de React Router (sin fetch):** `/chat/*` (commands,
  moderation + 6 sub-rutas, read-aloud, replies, saved-messages,
  timers), `/analytics/streams` y `/analytics/streams/{}` (la ruta con
  `:streamId`; el fetch es solo el `rerun` B36), `/music`,
  `/music/playlist`, `/music/{}`,
  `/chat/saved-messages` (también en los chunks ChatPage y
  TemplatesPage), `/stream-panel` (bare, en AppShell/NotchPage/
  useStreamPanelActive). `StreamAnalyticsPage` tiene **0 `fetch()`** y
  0 ocurrencias de `analytics/streams`: es UI pura; los datos llegan
  por los helpers del index (B33–B36).
- **Internos del SDK Clerk (grupo C06, que los agrupa por nota
  expresa: "no se documentan una a una"):** `/checkouts"`,
  `/external_accounts"`, `/payment_sources"`, `/sessions"`,
  `/sign_ins"`, `/sign_ups"`, `/totp"`, `/products"` (este último es
  la cola de `/commerce/products`, C07), `/create"`, `/settings'`,
  `/settings\``, `/settings":` — todos en la región clerk-js L6573–
  6581 (p. ej. `destroy()` → `_baseDelete({path:"/client"})`,
  `delete()` → `_baseDelete({path:"/me"})`).
- **Colas de literales cubiertos** (el segmento es el último trozo de
  una llamada `nn()` mayor): `/create"` (`/timers/create`),
  `/all"` (`/timers/all`), `/draft"` (`/workflows/draft`), `/did"`
  (`/stream-manager/did`), `/claimable"` (`/scheduled-actions/
  claimable`), `/prep"` (`/stream-manager/prep`), `/state"`
  (`/polls/state`), `/preferences"` (`/notifications/preferences`),
  `/samples"` (`/wakeword/samples`), `/runs"`/`/scores"`
  (`/game/shoot-dexter/*`), `/account"` (`/access/account`),
  `/report"` (`/execute/report`, `/diagnostics/report`), `/tool-log"`
  (`/execute/tool-log`), `/transcribe"` (`/dexter-chat/transcribe`),
  `/usage"` (`/realtime/usage`), `/summarize"`
  (`/assistant-chat/summarize`), `/obs-summary"`
  (`/desktop/obs-summary`), `/stream-stats"`, `/settings"` (L6580
  Clerk; L741 template de designer).
- **Allowlist `XLe` (no son llamadas):** `/designer`, `/execute`,
  `/orchestrator` (L730; el 4.º, `/realtime/`, sí casa con el router).
- **Artefactos RegExp del escáner:** `/chat/i.test`, `/discord/.test`,
  `/discord/i.test`, `/streams"{}.startsWith`.
- **Assets:** 14 `.webp` de `/game/shoot-dexter/*` en
  `ShootDexterPage` (sprites del minijuego, no API).
- **Sentry:** `/api` (L756, constructor de URL `/api/` + `projectId` +
  `/envelope/` → T01/T02).
- **Bare de navegación:** `/analytics"`, `/chat"`, `/music"`,
  `/notifications":`, `/polls"`, `/streams"`, `/streams":`,
  `/moderation"`, `/analytics":`, `/chat":`, `/settings":`.

**Cero llamadas fetch reales sin cubrir en los 76 chunks.**

### 2.4 Control cruzado `nn()`/`da()`/`Qj()`: 40/42 cubiertos

42 args literales distintos en todos los chunks. Cubiertos 40. Los 2
restantes:

1. `nn('/')` (index L1440): `new URL(nn("/")).origin` — comparación de
   origen en el allowlist de URLs de billing (`Gnt`), **no es una
   llamada API**.
2. `nn('/screen-watch')` (index L743): **artefacto del matcher**
   (véase §2.5); la familia está cubierta por B178.

Todos los `fetch()` de los chunks no-index pasan por helpers
importados del index (`nn`/`Dt`/etc.) o cargan assets locales
(sprites, audio, modelos ONNX/wasm). Ningún chunk construye una URL
de backend por su cuenta.

### 2.5 `/screen-watch`: 7 sub-paths bajo B178 (pre-existentes en 3.5.3)

El cliente 3.5.4 llama a `_Fe(e)` → `nn(`/screen-watch${e}`)` vía
`Lae` (POST, `...Pn()`, Bearer opcional, timeout 30 s o keepalive).
Sub-paths llamados: **`/check`, `/find`, `/note`, `/react`, `/read`,
`/step`, `/session/end`** (vía `pg(...)` y `e.post("/session/end",
{keepalive:!0})`). **Idéntico en 3.5.3** (`oBe`/`Kie` en
`index-DPvWmDWj.js`): no es nuevo en 3.5.4. B178
(`POST /screen-watch{query}`, estado observado) documenta la familia.
Dos precisiones: (a) el matcher no casa `/screen-watch` con B178
porque `{query}` va pegado al último segmento (`screen-watch{}` es un
solo segmento); (b) `server.py` L1212 responde 404 a B178 con la ruta
base + query, así que los sub-paths caen en ese mismo 404 deliberado
(B178-corr). Sin respuesta real observada de ningún sub-path.

### 2.6 `/chat/moderation/*`, `/analytics/streams`, `XLe`

- **`/chat/moderation/*`:** solo rutas UI (index L5914) + claves i18n
  `moderation.*` + categorías de log. En chunks: `ChatPage` carga la
  configuración de moderación vía el store de chat-assist (helpers del
  index, B47–B56); `AutomationsPanel`/`notchProtocol` usan
  `"/chat?tab=moderation"` como enlace. **0 fetch a
  `/chat/moderation/*` en los 76 chunks.**
- **`/analytics/streams`:** ruta UI, **salvo el `rerun`**: `jLe(e,t)
  { return da(e, `/analytics/streams/${encodeURIComponent(t)}/rerun`,
  {method:"POST", body:{}}) }` (index L730) → **cubierto por B36**.
- **Allowlist `XLe`:** `["/orchestrator/","/realtime/","/execute/",
  "/designer/"]` — idéntica a v20, 2 ocurrencias en el index.

## 3. Tarea 2 — Re-barrido de `main.js` 3.5.4 (y resto de `dist-electron`)

**`/v1/`: 3/3 cubiertos** (idéntico a v20). **Rutas API fuera de
`/v1/`: 5/21 cubiertos** (los 5 de v20: 4 AutoBlur B265–B268 +
`ui-updates` B77). Los 16 no cubiertos:

- **6 ya clasificados en v20** (no-API): `/api` (Sentry), `/api/
  client-request.md`, `/api/errors.html` (docs en comentarios),
  `/api/v3{}` (GitHub), `/api/v4` (GitLab), `/plans/prepare` (cliente
  interno de planes firmados, sin base Railway).
- **10 nuevos de mi escaneo ampliado, todos clasificados:**
  `/clock"` L53508 y `/events"` L53510 (checks `pathname ===` del
  servidor overlay local); `/game"` L55330 (`loadURL(.../game?win=
  game)` / hash, no API); `/health"` L52709 (warm-path
  `/detect` → `/health`) y `/health\`` L51956/L51991 (sonda
  `fetch(${e}/health)` del bucle `net:diagnose`); `/prod\`` L46849
  (sufijo `/beta` → `/prod` en URL, no ruta); `/realtime"` L46984
  (validación xAI, R02 — el literal `/v1/` ya estaba cubierto);
  `/settings"` L24175 (`steam://open/settings`, etiqueta UI);
  `/sign-in"` L55102 (`function Vd(e = "/sign-in")`, default Clerk,
  grupo C06); `/draft/2020-12/schema` L14428 (`$schema` de
  json-schema.org, no API).

`preload.mjs`, `realtime-transport-worker.js` y
`websocket-server-hGNvhR4L.js`: **0 literales `/v1/`, 0 rutas API, 0
hosts, 0 `fetch()`**. (El websocket-server es el servidor overlay
local: escucha, no llama.)

## 4. Pistas abiertas de v20 §6 — las tres cerradas

### 4.1 Contenido exacto de `Pn()` (renderer index L674)

```js
function Pn(){const e=mTe();return{...e?{"X-API-Key":e}:{}, "X-Client-Timezone":MV()}}
function mTe(){const e=IZ();return e?e.key:<fallback de 14 caracteres>}
function IZ(){try{const e="".trim();return!e||localStorage.getItem(OV)!=="1"?null:{url:e.replace(/\/+$/g,""),key:"".trim()}}catch{return null}}
function MV(){try{return Intl.DateTimeFormat().resolvedOptions().timeZone||""}catch{return""}}
```

- **`Pn()` devuelve exactamente dos cabeceras:** `X-API-Key` (solo si
  hay clave) y `X-Client-Timezone` (zona IANA del sistema, o `""`).
- **La clave es el fallback o el override `IZ()`:** en este build el
  override está vacío (`""`), así que `IZ()` siempre devuelve `null`
  y **siempre se usa el fallback**. El fallback tiene 14 caracteres y
  su **sha256 es `933ad702b448b9f9727ab738c0a96a8048cde4ae901def12d737b1a955f9aacb`**,
  idéntico al citado en v19 para main.js: **es la misma clave fallback
  en renderer y main**. Su valor no se imprime en ningún fichero ni en
  este informe (regla vigente).
- **40 sitios de llamada `...Pn()`** en el index: `Qj`
  (`access/status`), `da` (billing), `Lae` (screen-watch), `tme`/`$mt`
  (`assistant-settings`) y el resto de helpers `nn()`. Confirmado:
  **billing y `access/status` comparten `Pn()`**, y lo comparte
  también todo el resto de llamadas al backend. Cierra la pista
  pendiente de v19 §9 y v20 §7.

### 4.2 Default en frío del flag `enabled` de AutoBlur: `false`

```js
// main.js L53528
t4 = {
  enabled: !1,
  sensitivity: "standard",
  style: "boxes",
  removeScenesOnDisable: !0,
  noticeAcceptedBy: null,
  installId: null
}
```

- `class F$e` (L53548–53576): `settingsFile =
  <userData>/autoblur/settings.json`; `loadSettings() { return {
  ...t4, ...u$(this.settingsFile) ?? {} }; }` — **el fichero
  persistido manda sobre `t4`; sin `settings.json`, `enabled` es
  `false`**.
- `setEnabled` (L53864–53865) persiste el cambio y reconcilia (o
  desarma con `removeScenesOnDisable`); `getSettings()` L53889 y
  `getStatus()` L53897 (`enabled: this.settings.enabled`) lo exponen;
  todo el gating (pre-arm L53808, reconcile L53812/L53828, decisiones
  OBS L54089/L54117/L54316) exige `settings.enabled`.
- Renderer (`SettingsPage`, `Kt`): `P=(status?.enabled)??(settings?.
  enabled)??!1` — también cae a `false`; el toggle llama
  `window.autoBlur.setEnabled(!0/!1)` (IPC `autoblur:set-enabled`,
  L54470).
- **Conclusión: en frío AutoBlur está APAGADO.** Solo lo enciende el
  usuario desde Settings. (Coherente con `noticeAcceptedBy: null` y
  con que `setEnabled(true)` pase por `ensureNoticeAccepted`.)

### 4.3 `Retry-After: 0`, `x-ratelimit: 0` — no existen como literales

- **`main.js`: 0 ocurrencias de `Retry-After` y 0 de `x-ratelimit`**
  (insensible a mayúsculas). El `: 0` de informe-v20 §4.5 era el
  **recuento**, no un valor literal.
- **Renderer index: exactamente 1 ocurrencia de `Retry-After`**,
  dentro del **transporte fetch del SDK Sentry** embebido:
  `headers:{"x-sentry-rate-limits":c.headers.get("X-Sentry-Rate-Limits"),
  "retry-after":c.headers.get("Retry-After")}` — **lee** la cabecera
  de la respuesta de ingest Sentry; no la emite. La misma ocurrencia
  existe en el renderer 3.5.3 (1): pre-existente, no nuevo.
- **`x-ratelimit`: 0 ocurrencias en todo el cliente 3.5.4** (main +
  index + 76 chunks). Ningún código del cliente emite
  `x-ratelimit: 0` ni `Retry-After: 0`.
- **Origen real de `x-ratelimit-*`:** cabecera de **respuesta del
  backend real** (Railway), observada en el sondeo v8
  (`x-ratelimit-v8.md` §2–§3): la app emite
  `x-ratelimit-limit/remaining/reset` en toda respuesta salvo 400 de
  validación, 404 de router, `/v1/stream-panel/*` y `GET /health`
  raíz; límite por defecto 600, ventana 60 s. `server.py` actual ya
  contiene 42 menciones `ratelimit` (parche v8 aplicado).
- Relacionado en main.js L37200: `Tve(r,p) ?
  e.recordDroppedEvent("ratelimit_backoff", p) : a.push(d)` — evento
  interno del SDK Sentry, no cabecera Dexter.

## 5. Tarea 4 — Hosts nuevos 3.5.3 → 3.5.4 (con `urls-*.txt` de v19)

Diff con los propios ficheros (`urls-353.txt` 42, `urls-354.txt` 46,
`urls-render-353.txt` 44, `urls-render-354.txt` 45):

| Conjunto | Solo 3.5.4 | Solo 3.5.3 |
|---|---|---|
| `main.js` | `127.0.0.1`, `cloudflare-dns.com`, `dns.google`, `obsproject.com` | — |
| renderer | **`obsproject.com`** (enlace al foro) | — |

- Los 4 de `main.js` son los ya documentados en v19 §4.3 / v20 §3
  (overlay local, DoH Cloudflare+Google, enlace del foro OBS);
  presencia verificada en main.js 3.5.4: `127.0.0.1` ×15,
  `cloudflare-dns.com/dns-query` ×1, `dns.google/dns-query` ×1,
  `composite-blur` ×1 (línea añadida del diff, L63420: `url:
  "https://obsproject.com/forum/resources/composite-blur.1780/"`).
- **Corrección a v20 §3:** su tabla decía renderer 0/0. **Incorrecto.**
  El enlace al foro OBS es nuevo también en el renderer: 0
  ocurrencias de `composite-blur` en `index-DPvWmDWj.js` (3.5.3) y 1
  en `index-qiTnUceY.js` (3.5.4, `const SNe="https://obsproject.com/
  forum/resources/composite-blur.1780/"`, enlace "get plugin" de
  AutoBlur). **No es un fetch** (es `openExternal`), así que no es un
  host de API nuevo; pero es una URL nueva del cliente. Caveat: los
  lazy chunks 3.5.3 no están disponibles en local; la afirmación se
  apoya en `urls-render-353.txt` + el index 3.5.3.
- Control cruzado: el barrido v21 encuentra 45 hosts en main.js frente
  a 31 del `urls-354.txt`; la diferencia son fragmentos de plantillas
  (`${...}`), variantes con puerto (`127.0.0.1:4455`,
  `127.0.0.1:${this.port}`) y el DSN Sentry con userinfo — **ningún
  host real fuera del txt**.

## 6. Propuestas de parche — NINGUNA con ID nuevo

**B270 libre y C08 libre en los tres ficheros; no se asigna ninguno.**
Motivo: el segundo barrido no encuentra **ninguna** ruta `/v1/` nueva
(9/9 cubiertas: 3 main + 6 renderer), ninguna llamada fetch real sin
cubrir en los 76 chunks, ningún host de API nuevo y ningún
comportamiento nuevo. Los únicos hallazgos son clasificaciones y
precisiones, no endpoints:

- **`/screen-watch` (B178):** los 7 sub-paths (§2.5) son llamadas
  reales sin respuesta observada, pero pre-existen en 3.5.3 y B178 ya
  documenta la familia con estado observado. Si el coordinador quiere
  un ID por sub-path, los siguientes libres serían **B270–B276**
  (`/check`, `/find`, `/note`, `/react`, `/read`, `/step`,
  `/session/end`), todos como `sin_implementar`/`externo_501` sin
  handler (nunca inventar un 200). Recomendación de este bloque: **no
  dividir** — B178 ya los agrupa y el clon los 404a todos por igual;
  anotar los sub-paths en la nota de B178.
- **Correcciones de documentación (sin cambio de IDs):** (a) v20 §3,
  fila renderer: añadir el enlace al foro OBS como URL nueva; (b)
  nota de B178: listar los 7 sub-paths y el artefacto del matcher
  (`{query}` pegado); (c) nota de C06: los bare paths Clerk
  (`/client`, `/me`, `/sessions`, …) ya caen bajo su agrupación, sin
  acción; (d) nota metodológica: el próximo barrido debe incluir el
  control `nn()`/`da()`/`Qj()` (las 14 rutas de §2.2 se le escaparon
  al escaneo por segmentos de v20).

## 7. NO VERIFICADO (acumulado de este bloque)

- Respuesta real 200 de ningún endpoint nuevo (no hay endpoints
  nuevos que verificar).
- Si el backend real implementa los sub-paths `/screen-watch/*` (200
  vs 404): desconocido sin sondeo con sesión (B178-corr solo sondeó
  la ruta base con query).
- Contenido de `settings.json` persistido en una instalación real
  (el default en frío es `false` por código; un usuario que ya
  encendió AutoBlur tiene `enabled: true` persistido — no observable
  sin su máquina).
- Lazy chunks 3.5.3 no disponibles en local: la novedad del enlace al
  foro OBS en el renderer se apoya en `urls-render-353.txt` + index
  3.5.3, no en un barrido completo de los chunks 3.5.3.
- Clave pública Ed25519 OTA: no re-verificada en este bloque (sigue
  v19: sha `603e72dc…`).

## 8. Ficheros entregados (todo bajo `~/workspace/dexter-clon/revision-v21/`)

| Fichero | Contenido |
|---|---|
| `informe-revision-v21.md` | Este informe |
| `barrido-v21.py` | Script del barrido (v20 v3 + 41 segmentos + todos los chunks + control `nn()`/`da()`/`Qj()`) |
| `barrido-v21.log` | Salida completa del barrido (3/3, 6/6, 5/21, 218/319, hosts, control `nn()`) |
| `evidencia-barrido-v21.json` | Evidencia JSON: literales con líneas por chunk, hosts, cubiertos/no cubiertos |
| `evidencia-pistas-v21.json` | Evidencia JSON de las pistas: `Pn()`/`mTe()`/`IZ()`/`MV()` literales, `t4`, `Retry-After`, sub-paths screen-watch, diff de hosts |

Ficheros de producción del clon: **intactos, sin editar**. Procesos
propios: **0 en ejecución**. Ningún secreto impreso en ningún fichero
de este bloque (la clave fallback solo se cita por su sha256 ya
publicado en v19, `933ad702b448b9f9…`).
