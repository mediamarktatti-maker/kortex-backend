# Informe revisión v22 — BLOQUE 3: cierre del barrido de cobertura (16 literales + lazy chunks 3.5.3)

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 3 de la v22 del
clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~16:19–16:30 CET.
Nada entregado a javier. **Ningún fichero de producción del clon tocado**
(no se editaron `server.py`, `endpoints.json`, `spec/endpoints.json` ni
`endpoints-estado.json`): todo el trabajo está bajo `revision-v22/`.

## 0. Veredicto

**Cero endpoints nuevos. Los 16 literales quedan verificados uno por uno
con código literal, y la comparación chunk por chunk 3.5.3 ↔ 3.5.4 no
encuentra ninguna ruta API presente en 3.5.3 que falte en 3.5.4.**

- **Tarea 1 — 16/16 CONFIRMADOS cubiertos.** Cada literal se localizó en
  el chunk 3.5.4 con su contexto (49 ocurrencias con contexto extraído,
  32 posiciones línea/chunk de la evidencia v21). Ninguno es una llamada
  fetch real sin cubrir: 10 son llamadas reales a rutas del router, 4 son
  internos Clerk bajo C06/C03/C04, 2 son rutas UI de React Router, y el
  resto son colas (sufijos) de literales mayores ya cubiertos. Dos
  precisiones corrigen el mapeo de v21 §2.3 (`/events"` y
  `/assistant-settings"`, ver §2).
- **Tarea 2 — lazy chunks 3.5.3 SÍ disponibles en local** (la caveat de
  v21 §7 queda cerrada): `~/workspace/dexter-forense/extraido/exe-asar/
  dist/assets/` tiene los **73 chunks JS 3.5.3** (index
  `index-DPvWmDWj.js`, 5.434.668 B, 6.577 líneas). Barrido completo con la
  misma lógica de v21: **/v1/ 6/6 idénticos; API 317 (3.5.3) vs 319
  (3.5.4); no cubiertos 101 = 101, conjuntos idénticos (diff vacío)**.
  La única ruta "solo 3.5.3" es la misma ruta que en 3.5.4 lleva sufijo
  de plantilla (B72). Las dos rutas "solo 3.5.4" ya están en el router
  (B267, B269). Los 3 chunks nuevos de 3.5.4 tienen 0 rutas API.
- **Control cruzado 3.5.3 con sus nombres reales** (`tn`/`Dt`/`Tj`/`Da`,
  no `nn`/`da`/`Qj`): 93 args, 3 no cubiertos, los 3 artefactos
  (ver §3.3). La primera pasada del script dio 0 args porque buscaba los
  nombres 3.5.4 — corregido, no ocultado.
- **Corrección a v21 §5:** el host `obsproject.com` **pre-existe en
  3.5.3** (2× `https://obsproject.com/download`); lo nuevo en 3.5.4 es
  solo la URL concreta `composite-blur.1780` (ver §3.4).
- **IDs libres re-verificados en los TRES ficheros: B270 libre, C08
  libre** (máximos B=269, C=7 en los tres). **No se propone ningún ID
  nuevo.**

## 1. Base verificada

| Fichero | Verificación |
|---|---|
| `cliente-354/exe-asar/dist/assets/index-qiTnUceY.js` | 5.506.544 B, 6.581 líneas (md5 v21 `c0ced4cc…`, sin cambios) |
| `dexter-forense/extraido/exe-asar/dist/assets/index-DPvWmDWj.js` | 5.434.668 B, 6.577 líneas (renderer 3.5.3) |
| `dexter-forense/extraido/exe-asar/dist/assets/` | **73 chunks JS 3.5.3** (vs 76 en 3.5.4) |
| `endpoints.json` / `spec/endpoints.json` / `endpoints-estado.json` | 305 / 295 / 305; máximos B=269, C=7 en los tres; **B270 y C08 libres en los tres** |
| `cliente-354/urls-render-353.txt` / `urls-render-354.txt` | 44 / 45 URLs (v19); la única URL nueva 3.5.4 es `composite-blur.1780` |

**Método Tarea 1:** `extraer-contexto-16.py` extrae ±450 caracteres
alrededor de cada ocurrencia de los 16 literales en su chunk/línea de la
evidencia v21 (49 ocurrencias, 32 posiciones). Redacción: todo literal
entrecomillado de exactamente 14 caracteres se sustituye por su
sha256[:8] — **ninguno coincide con `933ad702` (sha de la clave
fallback)**, así que ningún valor de clave aparece en ningún fichero.
La clave pública Clerk `pk_live_…` que aparece en el contexto de
`/sign-in"` se redactó a posteriori (3 ocurrencias → `pk_live_
<REDACTADO>`); es clave pública por diseño, pero no se reproduce su
valor. **Método Tarea 2:** `barrido-353.py` (misma lógica de
barrido-v21.py: `scan_paths`/`norm_path`/`API_FIRST`/`covers`) contra
los 73 chunks 3.5.3 + `main.js` 3.5.3, comparado chunk por chunk (por
stem, sin el hash) contra la evidencia v21 de 3.5.4.

## 2. Tarea 1 — los 16 literales, uno por uno

Contexto completo en `revision-v22/contexto-16-literales.txt` (49
ocurrencias). Abreviaturas: `nn()` = constructor de URL base del
backend (`${base}/v1${path}`); `Rt()` = wrapper fetch con Bearer +
`...Pn()` (sin `method` → GET); `Dt()`/`da()` = equivalentes en
AppShell/WidgetsPage; `de()` en WidgetsPage = `nn` exportado como
`eC` (v21 §2.2); `Ki` en AppShell = `ey` exportada como `dE` =
`Rt("/me", GET)` (verificado en el `export{...ey as dE...}` del index,
L6581).

| # | Literal | Ocurrencias (chunk, línea) | Contexto / función | Cubre | Veredicto |
|---|---|---|---|---|---|
| 1 | `/assistant-settings"` | AppShell L27; index L2381 (×2) | Index: `fetch(nn("/assistant-settings"), GET)` (`ome`) y PATCH (`xF`), headers `tme`/`$mt` (Bearer + `Pn()`). AppShell: cola de `"/orchestrator/realtime-context/assistant-settings"` (mapa `f_`) | **B172** GET, **B173** PATCH; la cola AppShell → **B65** | CONFIRMADO |
| 2 | `/chat-assist"` | index L674 | `zZ(e){return Rt("/chat-assist",e)}` — GET por defecto de `Rt()` | **B47** GET `/chat-assist` | CONFIRMADO |
| 3 | `/client"` | index L6577 (×2), L6578 | SDK Clerk embebido: `destroy()` → `_baseDelete({path:"/client"})`; `pathRoot:"/client"`; `Ufe=["/client","/waitlist"]` | **C06** (agrupa internos Clerk por nota expresa) | CONFIRMADO |
| 4 | `/event"` | index L6573 | Cola de `"/v1/event"`: telemetría Clerk `fetch(new URL("/v1/event", endpoint), POST {events})` | **T03** POST `clerk-telemetry.com/v1/event` | CONFIRMADO |
| 5 | `/events"` | index L674 (×3), L730 | L674: 2× cola de `"/chat-assist/events"` (GET `hT`, POST `tCe`); 1× `nn("/events")?ticket=` → `new EventSource` (`QZ`). L730: cola de `"/billing/events"` (`$Le`, POST) | **B49/B50** (chat-assist/events), **B91** GET `/events?ticket=` (EventSource), **B205** POST `/billing/events` | CONFIRMADO (v21 citaba solo B91; el mapeo completo es B49/B50 + B91 + B205) |
| 6 | `/me"` | AppShell L27; index L674, L730, L1440, L6578 (×4) | Index L674: `ey(e){return Rt("/me",e,{method:"GET"})}` = `Ki` en AppShell (la ocurrencia AppShell es solo el string de error `"Failed to load /me"`). L730: cola de `"/billing/me"` (`RLe`). L1440: cola de `"/founding/me"` (`Bnt`). L6578: `pathRoot:"/me"` ×4 del SDK Clerk | **B01** GET `/me`; **B196** `/billing/me`; **B182** `/founding/me`; **C06** (Clerk) | CONFIRMADO |
| 7 | `/notifications"` | index L730, L1868, L5914 (×3) | Las 3 son UI, 0 fetch: tabla de rutas `{id:"notifications",route:"/notifications"}` (L730), navegación `e("/notifications")` (L1868), React Router `"/notifications":()=>import("./NotificationsPage…")` (L5914). La llamada API es `/notifications?unread…` | **B145** GET `/notifications?unread&limit` (la ruta API; las ocurrencias bare son UI) | CONFIRMADO |
| 8 | `/reminders"` | index L743 (×2), L5914 (×2) | L743: `fetch(nn("/reminders"), GET)` (`BBe`), POST (`jMt`), DELETE `` `/reminders/${t}` `` (`BMt`). L5914: redirect UI `["/reminders","/notes?tab=reminders"]` (tabla `r2t`) | **B142/B143/B144** | CONFIRMADO |
| 9 | `/scheduled-actions"` | index L1338 (×2) | `fetch(nn("/scheduled-actions"), GET)` (`T9e`), POST (`C9e`), DELETE `` `/scheduled-actions/${id}` `` (`E9e`); misma línea: `/scheduled-actions/claimable` (`fPt`) | **B156/B157/B158** (+ **B159** claimable) | CONFIRMADO |
| 10 | `/sign-in"` | index L5914 (×2), L6581 (×2) | L5914: redirect UI `<Xw to="/sign-in">` (×2). L6581: config Clerk `afterSignOutUrl:"/sign-in"`, `signInUrl:"/sign-in"` (junto a `signUpUrl`, `publishableKey pk_live_…` redactado) | **C06** (config Clerk + redirects) | CONFIRMADO |
| 11 | `/sign-up"` | index L6581 | Config Clerk `signUpUrl:"/sign-up"` (misma línea que #10) | **C06** | CONFIRMADO |
| 12 | `/stream-manager"` | AppShell L27 (×2) | Cola de llamadas reales: `Dt(e,"/stream-manager/moment/heard")`, `"/stream-manager/went-live"`, `"/stream-manager/setup-snapshot"`; y cola de `"/orchestrator/realtime-context/stream-manager"` (mapa `f_`) | **B117/B118/B119** (las tres llamadas) + **B112/B120/B121** (familia) y **B73** (realtime-context) | CONFIRMADO |
| 13 | `/user"` | SettingsPage L1 | `openExternal("https://accounts.dexterai.org/user")` (botón "abrir cuenta") — no es fetch | **C03** GET `https://accounts.dexterai.org/user` | CONFIRMADO |
| 14 | `/verify"` | index L6575, L6577, L6578 | L6575: cola de `"/v1/verify"` en allowlist `Us=["/v1/verify","/v1/tickets/accept"]`. L6577: `this.path()+"/verify"` (Clerk `sendCaptchaToken`). L6578: `"/client/sessions/".concat(id,"/verify")` (Clerk `startVerification`) | **C04** (`/v1/verify`, `/v1/tickets/accept`); **C06** (internos Clerk) | CONFIRMADO |
| 15 | `/widgets"` | WidgetsPage L1 (×2), index L741, L5914 | WidgetsPage: `fetch(de("/widgets"), GET)` (`ui`), POST (`hi`), PATCH `` `/widgets/${a}` `` (`We`), + `/widgets/${a}/rotate-token` (`xi`). Index L741: cola de `"/designer/widgets"` (`nBe`, GET). L5914: redirect UI `["/activities/widgets","/designs/legacy-widgets"]` | **B222/B223/B224** (+ **B225** rotate-token); **B256/B257** (designer/widgets) | CONFIRMADO |
| 16 | `/workflows"` | index L1872 (×2), L5914 | L1872: `au(e,"/workflows")` GET (`tF`) y POST (`Lpe`); `au(e,`/workflows/${id}`)` GET/PUT/DELETE (`Ppe`/`Dx`/`Mrt`); `/workflows/capabilities` (`Mpe`); `/workflows/${id}/duplicate` (`Prt`). L5914: redirect UI `["/workflows","/routines"]` | **B162/B163/B164/B165/B166** (+ **B167** duplicate, **B169** capabilities) | CONFIRMADO |

**Cero llamadas fetch reales sin cubrir entre los 16.** Todas las rutas
reales que aparecen como colas (`/chat-assist/events`, `/billing/events`,
`/billing/me`, `/founding/me`, `/designer/widgets`,
`/workflows/capabilities`, `/workflows/{id}/duplicate`,
`/scheduled-actions/claimable`, `/widgets/{id}/rotate-token`,
`/stream-manager/moment/heard|went-live|setup-snapshot`,
`/orchestrator/realtime-context/*`) ya estaban en el router y se
verificaron una por una en `endpoints.json` (§1: B49–B52, B65–B73, B117–
B121, B159, B167, B169, B182, B196, B205, B225, B256–B257).

**Otras colas de v21 §2.3 no re-verificadas una por una:** no generó
duda razonable ninguna — el conjunto de no cubiertos 3.5.3 es idéntico
al de 3.5.4 (diff vacío, §3.2) y las 16 ya cubren los casos con llamada
real. Se dejan como están y se citan: `/create"` (`/timers/create`),
`/all"` (`/timers/all`), `/draft"` (`/workflows/draft`), `/did"`
(`/stream-manager/did`), `/claimable"`, `/prep"`, `/state"`
(`/polls/state`), `/preferences"`, `/samples"`, `/runs"`/`/scores"`,
`/account"`, `/report"`, `/tool-log"`, `/transcribe"`, `/usage"`,
`/summarize"`, `/obs-summary"`, `/stream-stats"`, `/settings"` (Clerk
L6580 / template designer L741), `/checkouts"`, `/external_accounts"`,
`/payment_sources"`, `/sessions"`, `/sign_ins"`, `/sign_ups"`,
`/totp"`, `/products"` (cola de `/commerce/products`, C07).

## 3. Tarea 2 — lazy chunks 3.5.3, chunk por chunk

Material 3.5.3 real usado (no `urls-render-353.txt` solo):
`~/workspace/dexter-forense/extraido/exe-asar/dist/assets/` — **73
chunks JS**; index `index-DPvWmDWj.js` (5.434.668 B, 6.577 líneas).
Evidencia en `revision-v22/evidencia-barrido-353.json` y
`revision-v22/comparacion-chunks-353-354.json`; log en
`revision-v22/barrido-353.log`.

### 3.1 Totales

| Conjunto | 3.5.3 | 3.5.4 | Diff |
|---|---|---|---|
| Chunks JS `dist/assets` | 73 | 76 | +3 en 3.5.4: `AutoBlurNotice`, `image`, `scan` — **0 rutas API en los 3** |
| `/v1/` únicos (renderer) | 6 | 6 | **idénticos, 0 diff** |
| API fuera de `/v1/` únicos (renderer) | 317 | 319 | ver §3.2 |
| API cubiertos por el router | 216/317 | 218/319 | **no cubiertos 101 = 101, conjuntos idénticos (diff vacío)** |
| `/v1/` cubiertos | 6/6 | 6/6 | — |
| `main.js` `/v1/` | 3 | 3 | idénticos: `/v1/accounts/{}/artifacts`, `/v1/realtime`, `/v1/voice{}` |
| `main.js` API fuera de `/v1/` | 14 | 21 | ver §3.5 |
| `dist-electron` extra (preload, realtime-transport-worker, websocket-server) | 0 rutas, 0 fetch | 0 rutas, 0 fetch | — |
| Hosts renderer (conjuntos) | 45 | 45 | **idénticos** (ver §3.4) |

### 3.2 Tabla chunk por chunk (76 stems; solo difieren 2)

Los 74 stems restantes tienen **0 diferencias** en `/v1/` y en API
(ver `comparacion-chunks-353-354.json` completo). Los 2 que difieren:

| Stem | 3.5.3 (fichero) | 3.5.4 (fichero) | API 353 / 354 | Solo 3.5.3 | Solo 3.5.4 | Veredicto |
|---|---|---|---|---|---|---|
| `AppShell` | `AppShell-w-TrG6Rt.js` | `AppShell-M_Jx7ZqE.js` | 32 / 32 | `/orchestrator/realtime-context/feature-discovery` | `/orchestrator/realtime-context/feature-discovery{}` | **Misma ruta (B72).** La diferencia es solo la normalización: en 3.5.4 el literal es un template con sufijo opcional `` `…/feature-discovery${window.autoBlur?"?can=auto_blur":""}` `` (L27 AppShell 3.5.4); en 3.5.3 es el string plano (L144972 AppShell 3.5.3). No es una ruta que falte. |
| `index` | `index-DPvWmDWj.js` | `index-qiTnUceY.js` | 275 / 277 | — | `/auto-blur/status`, `/billing/blur-hours` | **Nuevas en 3.5.4, ya en el router: B267** (GET `/auto-blur/status`, `fetch(nn(...))` L748, con `Pn()` + Bearer opcional) y **B269** (POST `/billing/blur-hours`, `da(...)` L730). Verificado con contexto literal. |

Chunks nuevos en 3.5.4 (`AutoBlurNotice-B0DCcPWj.js`,
`image-ClAdTVu3.js`, `scan-eye-CTBaCU9k.js`): **0 `/v1/`, 0 API, 0
hosts** — no aportan rutas. Ningún stem existe solo en 3.5.3.

**¿Alguna ruta API presente en 3.5.3 que falte en 3.5.4? No.** La única
entrada "solo 3.5.3" es la variante sin sufijo de B72. **¿Algún literal
nuevo en 3.5.3 no cubierto por el router? No:** los 101 no cubiertos
3.5.3 son exactamente los 101 de 3.5.4 (mismas categorías v21 §2.3:
rutas UI, internos Clerk, colas, artefactos RegExp, 14 webp, Sentry,
bare de navegación), y el control cruzado §3.3 no añade ninguno.

### 3.3 Control cruzado 3.5.3 con sus nombres reales

El builder de URLs 3.5.3 **no se llama `nn`**: es **`tn`** (index
3.5.3 L669: `function tn(e){…return`${cV()}/${rV}${t}`}`); el wrapper
es **`Dt`** (= `Rt`), acceso es **`Tj`** (= `Qj`), billing es **`Da`**
(= `da`). La primera pasada de `barrido-353.py` buscó `nn`/`da`/`Qj` y
dio 0 args — **resultado vacío, no "todo cubierto"** — y se corrigió
buscando `tn`/`Dt`/`Tj`/`Da` (93 args, guardados en
`revision-v22/nn-args-353.json`).

- **93 args literales, 90 cubiertos, 3 no cubiertos — los 3 artefactos:**
  1. `Dt('/music/tracks/')` L669 — **falso positivo del regex**: el
     código real es `` Dt(`/music/tracks/${id}/resolve`, POST) `` y
     `Dt("/music/tracks/search", POST)`; el regex capturó el prefijo
     del template hasta el `${`. Cubiertos por **B29** y **B30**.
  2. `tn('/')` L1435 — `new URL(tn("/")).origin`, comparación de
     origen en el allowlist de billing (`vtt`), **no es una llamada**
     (idéntico al artefacto 3.5.4, v21 §2.4).
  3. `tn('/screen-watch')` L738 — **falso positivo del matcher**: el
     código real es `` tn(`/screen-watch${e}`) `` dentro de `oBe(e)`
     (idéntico a 3.5.4 L743 `_Fe`); la familia la cubre **B178**.
     Confirma además que `/screen-watch` pre-existe en 3.5.3 con la
     misma estructura (`oBe`/`Kie`, POST, keepalive, `"/session/end"`).
- Los 7 sub-paths `/screen-watch/*` existen en 3.5.3 (mismo `oBe`/
  `Kie`); los clips `screen-watch-clips/cut-N.wav` también pre-existen
  en 3.5.3 (assets locales, no API).

### 3.4 Hosts — corrección a v21 §5

- **Renderer: conjuntos de hosts idénticos en 3.5.3 y 3.5.4** (45 y 45,
  diff vacío en ambos sentidos). **v21 §5 decía que `obsproject.com`
  era "solo 3.5.4" en el renderer — impreciso:** el host pre-existe en
  3.5.3 con **2 ocurrencias de `https://obsproject.com/download`**
  (index 3.5.3 L2459 y L5833). Lo nuevo en 3.5.4 es solo la URL
  concreta **`https://obsproject.com/forum/resources/composite-blur.1780/`**
  (index 3.5.4 L730; 0 en 3.5.3; 3ª ocurrencia del host en 3.5.4). La
  tabla de URLs de v19 (`urls-render-353.txt` 44 vs `urls-render-354.txt`
  45) ya lo reflejaba bien a nivel URL; la corrección es solo a nivel
  host.
- **`main.js`: solo 3.5.4 añade hosts reales** — `127.0.0.1`,
  `cloudflare-dns.com`, `dns.google`, `obsproject.com` (ya
  documentados en v19 §4.3 / v20 §3 / v21 §5; 3.5.3 solo aporta
  fragmentos de plantilla `${Eb…}`). Sin cambios respecto a v21.

### 3.5 `main.js` 3.5.3 vs 3.5.4

- `/v1/`: 3/3 idénticos. API: 14 (3.5.3) vs 21 (3.5.4).
- **Solo 3.5.4 (7):** `/auto-blur/notice`, `/auto-blur/session/end`,
  `/auto-blur/session/start`, `/auto-blur/status` → **B268, B266, B265,
  B267** (AutoBlur nuevo en 3.5.4, ya en el router); `/clock"`,
  `/events"`, `/health"` → artefactos ya clasificados en v21 §3
  (checks `pathname ===`, warm-path `/detect` → `/health`).
- **Solo 3.5.3 (0):** ninguna ruta. Nada que falte en 3.5.4.

## 4. Propuestas de parche — NINGUNA con ID nuevo

**B270 libre y C08 libre en los tres ficheros; no se asigna ninguno.**
Motivo: los 16 literales están cubiertos; la comparación 3.5.3 ↔ 3.5.4
no encuentra ninguna ruta API en 3.5.3 ausente en 3.5.4 ni ningún
literal nuevo sin cubrir; los 3 chunks nuevos de 3.5.4 tienen 0 rutas;
`main.js` solo añade AutoBlur (ya en el router) y artefactos.

Precisiones de documentación (sin cambio de IDs) que el coordinador
puede aplicar si lo ve útil:
- (a) v21 §2.3, fila `/events"`: el mapeo completo es B49/B50
  (`/chat-assist/events`) + B91 (`/events?ticket=`, EventSource) +
  B205 (`/billing/events`), no solo B91.
- (b) v21 §2.3, fila `/assistant-settings"`: la ocurrencia de AppShell
  es cola de `/orchestrator/realtime-context/assistant-settings`
  (B65); las llamadas reales están en el index (B172/B173).
- (c) v21 §5, fila renderer: el host `obsproject.com` pre-existe en
  3.5.3 (2× `/download`); lo nuevo en 3.5.4 es solo la URL
  `composite-blur.1780`.
- (d) Nota metodológica: el control cruzado por helpers debe usar los
  nombres minificados de cada versión (`tn`/`Dt`/`Tj`/`Da` en 3.5.3,
  `nn`/`Rt`/`Qj`/`da` en 3.5.4); buscar solo los nombres 3.5.4 en 3.5.3
  da 0 args (vacío, no cobertura).

## 5. NO VERIFICADO (acumulado de este bloque)

- Respuesta real 200 de ningún endpoint nuevo (no hay endpoints nuevos
  que verificar).
- Las respuestas reales de B267/B269 y del resto de AutoBlur siguen sin
  observarse (exigen sesión Clerk firmada de javier; B265–B269 están
  como `sin_implementar`/`externo_501` sin respuesta real observada).
- Contenido de un `settings.json` persistido real (fuera de este bloque).
- La clave pública Ed25519 OTA no se re-verificó en este bloque (sigue
  v19: sha `603e72dc…`).

## 6. Ficheros entregados (todo bajo `~/workspace/dexter-clon/revision-v22/`)

| Fichero | Contenido |
|---|---|
| `informe-revision-v22.md` | Este informe |
| `extraer-contexto-16.py` | Script de extracción de contexto de los 16 literales (con redacción por sha256) |
| `contexto-16-literales.txt` | Contexto literal de las 49 ocurrencias (52.249 B; `pk_live_…` redactado; 0 valores de clave) |
| `barrido-353.py` | Barrido 3.5.3 + comparación chunk por chunk (misma lógica que barrido-v21.py) |
| `barrido-353.log` | Salida completa del barrido (73 vs 76 chunks, diffs, cobertura 216/317) |
| `evidencia-barrido-353.json` | Evidencia JSON: per-chunk 3.5.3, `/v1/`/API/hosts, cubiertos/no cubiertos, comparación |
| `comparacion-chunks-353-354.json` | Tabla por stem (76 stems): nº rutas, solo-353, solo-354 |
| `nn-args-353.json` | Args literales `tn`/`Dt`/`Tj`/`Da` del index 3.5.3 (93 args) |

Ficheros de producción del clon: **intactos, sin editar**. Procesos
propios: **0 en ejecución**. Nada en /tmp. Ningún secreto impreso en
ningún fichero de este bloque (la clave fallback solo se cita por su
sha256 ya publicado en v19, `933ad702b448b9f9…`, y ningún literal de 14
caracteres del contexto tiene ese sha).
