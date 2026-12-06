# Informe v20 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v20 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v19 (99/99 tests; `server.py`
md5 `bfcee775…`). **Tests 100/100 PASS** (48 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_48`). `server.py` md5
**`c45608653fdc0bf0cb5aa4ed5ed5ef86`** (sha256 `fdfe706f…`);
`VERSION` = `dexter-clon-backend-v20`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v19
  (dos pasadas): VERIFICADO, sin regresión, sin parche.** Primera
  sesión con el cliente 3.5.4 (no existe build Linux: packed
  construido con el runtime Electron 30.5.1 de v3 + asar 3.5.4
  reempaquetado). AutoBlur en frío: 0 intentos. Informe en
  `cliente-local/sesion-v20/informe-sesion-v20.md` (603 líneas).
- **Bloque 2 — variantes Mac de 3.5.4 (zip + arm64): COMPLETADO.
  Sin parche.** Las 4 variantes existen; sha512 4/4; `main.js`
  idéntico en las 4. Informe en
  `cliente-354/variantes-mac-v20/informe-variantes-mac-v20.md`
  (278 líneas).
- **Bloque 3 — feed R2 + Clerk, cuarta ventana: SIN CAMBIOS.**
  11/11 sondas byte-idénticas a v19. Informe en
  `feed-clerk-v20/informe-feed-clerk-v20.md` (231 líneas).
- **Bloque 6 — barrido de cobertura 3.5.4: COMPLETADO. Dos huecos
  reales, parcheados.** B269 (nuevo en 3.5.4) y C07 (heredado de
  3.5.3), ambos como `sin_implementar`/`externo_501` sin handler
  (sin respuesta real observada). Informe en
  `revision-v20/informe-revision-v20.md`.
- **Parches aplicados (P1 datos, P2 estado, P3 tests, P4
  server.py)**: B269 + C07 en spec (293 → 295) y router
  (303 → 305), `totales` recomputados desde la lista; estado
  (303 → 305, `sin_implementar: 5`, `externo_501: 14`);
  `server.py` VERSION v20 + asserts 305; nuevo `test_48`.
- **Docker**: sigue BLOQUEADO (re-probado en v20: `dockerd`
  arranca, `docker run` falla `setns: operation not permitted`).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v19 (dos pasadas)

Trabajador: cliente real 3.5.4 packed contra el clon v19, 180 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni escrito).

- La 3.5.4 no tiene build Linux: packed construido con el runtime
  Electron 30.5.1 de v3 (copia, `sesion-v3` intacto) + asar 3.5.4
  reempaquetado con `@electron/asar` 4.3.4. `app.asar` md5
  `a33e5397…` (56.256.975 B), lista de ficheros idéntica al asar
  original (700 entradas = 617 ficheros + 83 dirs), parche a
  `127.0.0.1:18084` con **7 sustituciones** (la 3.ª en `main.js`
  es AutoBlur), 0 restos del host real, `main.js` md5 `d1f5f4c9…`
  antes del parche.
- Manifiesto OTA ×2 en ambas pasadas, `main_mismatch`
  byte-idéntico al real (`prod-20261121T053940Z-ef84e45`).
- 1 `POST /v1/access/status` → 200, 48 B exactos; silencio
  190,5 s (a) / 191,3 s (b).
- 1 `POST /v1/desktop/ui-updates` → 200 con el body real
  completo, con `app_version` **3.5.4**.
- `electron.log` **94 líneas** y `proxy.ndjson` 7 eventos en ambas
  pasadas; log del clon 5 líneas / 5 peticiones en cada ventana
  (1 por petición); 0 `GET /latest.yml`, 0 `GET /health`;
  **0 401 `MISSING_API_KEY`/`INVALID_API_KEY` en ninguna sesión**.
- Gap 1ª→2ª manifiesto: **18,887 s (a) / 18,943 s (b)** — ambos
  >17,5 s y ambas 2ª consultas en rango absoluto (25,54–26,68 s):
  **clasificación v19 CONFIRMADA, no se reabre**. Nota: la 1ª
  consulta de (b) a +7,016 s es nuevo mínimo de la serie (anterior
  7,339 s) — llegada temprana del foco del cliente 3.5.4, no
  desviación del clon.
- **AutoBlur en frío: el cliente 3.5.4 NO intenta nada** — 0
  `auto-blur`/`autoblur` en `electron.log` (ambas pasadas), 0
  `/v1/auto-blur/*` en los logs del clon. `enabled` en frío es
  apagado a efectos observables, como se esperaba. La rama 404
  NestJS deliberada no se ejercita por el cliente, pero se
  re-verificó por sonda directa con la clave 3.5.4: B265–B268 →
  **404 NestJS exacto** (91/99/97/92 B), sin persistir nada en BD.
- Sondas previas: (b) **13/13 byte-idénticas** a la verificación
  v18/v19 del coordinador.
- **Desviación documentada con cifras: `electron.log` 94 líneas
  (antes 113 en todas las sesiones).** Descompuesto exactamente
  (−19): 2 en blanco + 4 del bloque de fallo Sentry 3.5.3 (en
  3.5.4 **cero líneas Sentry** — la init ya no loguea el fallo) +
  1 línea de certificado + 2 `CertVerifyProcBuiltin` YouTube + 1
  `AttributionReporting` + 1 dbus + 6 de warmup de música (en
  3.5.4, con perfil fresco, `[main] music warmup skipped: no music
  played lately` — sin intento de YouTube, sin `PLAYER_RELOAD`) +
  2 `handshake failed` de la segunda ráfaga. Diff ordenado (a) vs
  (b) = **0 líneas**; vs V19/V19b = 47 líneas cambiadas en cada
  pasada (renombrados del re-bundle + lo anterior). **Cambio del
  cliente, no del clon; ningún observable del clon cambia.**
- **Lección (variable de la clave)**: la variable de la clave
  cambió de nombre en 3.5.4 (`e1` → `Y1`): el primer arranque de
  (b) falló con `NO SE ENCONTRO la clave`. Verificado en memoria:
  `Y1`, 14 chars, sha256[:8] `933ad702`, **byte-idéntica a la
  3.5.3**. Regex corregido en `arranca-clon-v20b.py` y
  `probes-v20b.py` + check sha. Lección anotada: `get_api_key()`
  del sondeo es específico de la 3.5.3; cada versión nueva exige
  re-localizar la variable junto a la PUBLIC KEY y verificar por
  sha.
- Limpieza: `app-update.yml` restaurado a `.../updater` (diff
  limpio); 0 procesos propios; puertos 18083–86 libres;
  `server.py` md5 intacto; BDs 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada, mismo `device_id 07d4b22b…`.
  Escaneo solo-en-memoria: **4 ficheros** contienen el valor de
  la clave, **todos copias literales del código del propio
  cliente** donde Dexter mismo la embebe (ya está en el asar 3.5.4
  prístino y en la 3.5.3 prístina, byte-idéntica); **0** en
  informe, scripts, logs, salidas de sondas o BDs.
- **Verificado por el coordinador**: ambos `electron.log` 94
  líneas; ambos `proxy.ndjson` 7 eventos (contados directamente
  en disco); `main.js` md5 `d1f5f4c9…` en el asar original.

**Parche: ninguno.**

## 2. Bloque 2 — variantes Mac de 3.5.4 (zip + arm64)

- `latest-mac.yml` re-fetcheado 2026-12-06 14:31:10 UTC: **864 B,
  sha256 `a7fb4f23…`, byte-idéntico al de v19** (mismo ETag/LM,
  sigue 3.5.4, sin 3.5.5). **Las 4 variantes existen**: zip x64
  135.336.026 B, zip arm64 127.301.251 B, DMG x64 139.469.394 B
  (ya en v19), DMG arm64 131.441.934 B.
- **sha512 verificados 4/4 True (MATCH)**: zip x64 hex
  `921bb56e…`, zip arm64 `b1b1b7db…`, DMG arm64 `b2e273e4…`,
  DMG x64 `5414e1c2…` (re-verificado contra el fichero de v19).
- **`main.js` idéntico en las 4: md5 `d1f5f4c9…`** (2.115.671 B,
  55.511 líneas, sha256 `afd7aa25…`; `cmp` byte a byte x64 vs
  arm64: idéntico). `preload.mjs` idéntico en las 4 (15.256 B,
  md5 `d074b34f…`). `app.asar` 56.241.454 B en las 4; md5 x64
  `5ad86465…`, arm64 `b058ea7b…`.
- Árbol asar (556 ficheros): zip = DMG dentro de cada arquitectura
  (0 diffs). x64 vs arm64: **solo 10 ficheros `.node`** — los 3
  `build/Release` son el binario de la arquitectura correcta
  (x86_64 vs arm64, verificado con `file`), y los 7 prebuilds son
  los mismos binarios upstream re-firmados por build (bloque CMS
  ~4.565 B al final; firmas x64 12:26:03/04Z vs arm64
  12:23:59/12:24:00Z). Cero diferencias JS.
- `Dexter.app`: binario principal 37.280 B (x86_64) vs 70.000 B
  (arm64); Electron Framework 169.355.856 B vs 149.246.880 B;
  `v8_context_snapshot.x86_64.bin` vs `.arm64.bin`;
  `CodeResources` idéntico entre zip y DMG de la misma arch.
  Zip vs DMG difieren solo en 225 streams xattr HFS
  (`:com.apple.cs.*`); 0 ficheros reales con tamaño distinto.
- `app-update.yml` Mac idéntico en las 4 (md5 `ae64655a…`); el
  `780061fa…` de v19 §3 es el de Windows (añade `publisherName`),
  no una discrepancia Mac. `app.asar.unpacked` (127 ficheros):
  idéntico dentro de cada arch; entre archs solo los mismos 10
  `.node`.
- **NO VERIFICADO**: validez de la firma macOS (Developer ID /
  notarización) — `codesign` no existe en esta VM Linux; solo
  presencia de `_CodeSignature` e igualdad de `CodeResources`
  por arquitectura.
- **Verificado por el coordinador**: `main.js` md5 `d1f5f4c9…`
  en zip x64 y zip arm64 (spot check directo) e igual al del
  asar Windows de v19.
- Limpieza: 0 procesos propios; nada en /tmp; todo bajo
  `variantes-mac-v20/` (1,5 GB: 3 instaladores, yml +
  cabeceras, extracciones, 3 asares, evidencias).

**Parche: ninguno.** `main.js` byte-idéntico en las 4 variantes →
sin endpoints, literales, URLs ni comportamientos nuevos respecto
a v19. La arm64 no aporta nada al contrato backend.

## 3. Bloque 3 — feed R2 + Clerk, cuarta ventana: sin cambios

- Ventana v20: 2026-12-06, 14:30:49–14:31:13 UTC (cuarta:
  13:26 / 13:54 / 14:07 / 14:31 UTC). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico; `latest-mac.yml`
  200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha
  `8015aa08…` (= `datos/manifest-envelope.json`, 3.3.7);
  `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag. La 3.5.4 es estable
  en 4 ventanas.
- Clerk públicos byte-idénticos a v19: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**5ª ventana sin rotación**: v5, v11, v17, v19,
  v20; solo el `Last-Modified` avanzó a 14:31:04 GMT, hora de
  generación); K02 environment 200, 9.510 B crudo, sha
  `17a4a508…` (crudo y redactado byte-idénticos; LM avanzó a
  14:31:06 GMT, `CF-Cache-Status: EXPIRED` — era HIT; estado de
  caché, no contenido); K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K07 `/v1/client` 200, 300 B, sha
  distinto solo por el id de cliente efímero y los timestamps —
  normalizados, byte-idéntico; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`.
- Comparación con el clon v19 (puerto 18094, levantado y parado):
  las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk
  divergen como en v17 §3 (host distinto) y **la forma no cambió
  en nada**: sin clave 401 38 B `MISSING_API_KEY`; con clave 404
  NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños/shas idénticos
  a v19. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Incidencia menor del trabajador: al parar el clon, el
  `pkill -f "server.py --port 18094"` mató también su propia
  sesión `muse.exec` (el patrón coincidía con su línea de
  comando). El servidor quedó parado igualmente (verificado por
  `ss`/`ps`, md5 intacto). Lección: parar por PID exacto en vez
  de por patrón.
- **Verificado por el coordinador**: `server.py` md5 `bfcee775…`
  intacto antes y después (según el informe del trabajador);
  informe y evidencia presentes en `feed-clerk-v20/` (38 ficheros).

**Parche: ninguno.**

## 4. Bloque 6 — barrido de cobertura 3.5.4

### 4.1 Cobertura de literales `/v1/`

- **main.js 3.5.4** (md5 `d1f5f4c9…` re-verificado, idéntico
  Win/Mac): **3 literales únicos, 3/3 cubiertos** —
  `/v1/accounts/{}/artifacts` → U05 (L31904), `/v1/realtime` →
  R01/R02 (L20369, L46984), `/v1/voice:stream` → R03 (L25020, por
  sufijo).
- **Renderer** `index-qiTnUceY.js` (barrido extra para cerrar la
  cobertura): **6 únicos, 6/6 cubiertos** — `client/sync` → C02,
  `designer/a/{id}` → W01 (L741), `event` → T03, `realtime` →
  R01/R02, `tickets/accept` + `verify` → C04. Conjunto idéntico
  al de v19 §7.
- **Fuera de `/v1/`:** main.js 5/11 cubiertos (AutoBlur B265–B268
  en sus líneas exactas + `ui-updates` → B77); renderer 137/159
  cubiertos. Los 6 no cubiertos de main.js son no-API (docs
  Electron/Node, GitHub `/api/v3`, GitLab `/api/v4`, constructor
  Sentry, `workspace/plans/prepare` = cliente interno de planes
  firmados `SD_*`, sin base Railway). Los otros 20 no cubiertos
  del renderer están clasificados uno por uno: rutas UI de React
  Router (`/chat/moderation/*`, `/analytics/streams`), allowlist
  `XLe`, constructor Sentry, y 2 artefactos del escáner (RegExp
  `/chat/i.test`, `/discord/.test`).

### 4.2 Dos huecos reales (IDs verificados libres en los 3 ficheros)

- **B269 — `POST /billing/blur-hours`** (renderer L730):
  `buyBlurHours` → `VLe` → `da(e,"/billing/blur-hours",
  {body:{hours:t},idempotent:n})`; método POST (body presente),
  cabeceras Bearer + `X-Billing-Direct: "1"` +
  `X-Billing-Free: "2"` + `...Pn()` + `Idempotency-Key`, base
  `{backend}/v1` (`RV="v1"`). Respuesta parseada por `$m`:
  `{ok:true, entitlements}` o `{ok:false, action_url}`.
  **Nuevo en 3.5.4: 0 ocurrencias en el renderer 3.5.3.**
- **C07 — `GET /v1/commerce/products?payerType=`** (Clerk
  Frontend API, renderer L6578): `getPlans` vía `Ke._fetch`
  (clerk-js, base `{frontendApi}/v1`); C06 no lo cubre. Presente
  ya en 3.5.3: hueco heredado.
- **Verificado por el coordinador (directo en disco)**: literal
  `/billing/blur-hours` en `cliente-354/exe-asar/dist/assets/
  index-qiTnUceY.js:730` (función `VLe` + llamador
  `buyBlurHours` en L1440/L1867); `blur-hours` **0 ocurrencias**
  en el renderer 3.5.3 (exe y dmg asar); `/commerce/products`
  en L6578 (`getPlans`, `Ke._fetch`, `payerType`) y **1
  ocurrencia** en el renderer 3.5.3; el builder `da()` verificado
  (Bearer + `X-Billing-Direct`/`X-Billing-Free` + `...Pn()` +
  `Idempotency-Key` si idempotent; POST si hay body). IDs B269 y
  C07 libres en router, spec y estado (máx. numérico B=268,
  C=6).

### 4.3 Hosts y comportamientos nuevos: 0

- **Hosts nuevos: 0.** Diff 3.5.3 → 3.5.4 con los propios
  `urls-*.txt` de v19: main.js solo los 4 ya documentados
  (`127.0.0.1`, `cloudflare-dns.com`, `dns.google`,
  `obsproject.com`); renderer 0/0.
- **Comportamientos nuevos: 0.** Todo informe-v19 §2.2
  re-verificado sin cambios, con líneas: puerta X-API-Key (4
  usos; clave fallback re-verificada por hash: sha256
  `933ad702b448b9f9…`, valor jamás impreso), `ui-updates`
  L47700–47711 (15 s, drain en ok/400), AutoBlur (3 s/8 s, warm
  5 s L52654, detect `timeoutMs: 15e3` L52174 con todos los
  defaults `Re` idénticos, mapa `Jz` L52042), DoH, bucle
  `net:diagnose` **8 × 1,5 s exactos**, overlay (`47811`/`17872`,
  `/clock`, `/events` SSE), preload 13 invokes `autoblur:*` +
  `net:open-clock-settings`, updater 30/13, `access/status`
  `gce=1e4`. Dos precisiones nuevas: el timeout de
  `access/status` **ya era 10 s en 3.5.3** (`b7e=1e4`), solo se
  hizo configurable; `auto-blur` son 29 líneas / 31 ocurrencias
  (v19 contó líneas). `Retry-After: 0`, `x-ratelimit: 0`. Dato
  nuevo: billing y `access/status` **comparten el builder `Pn()`**.

### 4.4 Docker: sigue BLOQUEADO

Re-probado hoy: Docker 29.1.3, sin daemon ni plugin `compose`;
`dockerd --iptables=false --bridge=none --storage-driver=vfs`
arranca OK, `docker load` OK, pero `docker run` falla con el
mismo error terminal de v3/v16: `runc create failed: …
join container mntns: setns: operation not permitted`. Limpieza
verificada: 0 procesos, socket ausente, data-root borrado.
Incidencia menor: el `pkill -f` del intento mató también el
shell del propio exec (su línea contenía el patrón); el daemon
ya estaba parado por PID y se verificó que no quedó nada.

## 5. Parches aplicados (coordinador)

Script `aplicar-parche-v20.py` (reproducible, con verificación de
recomputo antes de aplicar; backups `.v19` de los 3 ficheros):

- **P1 — spec + router**: B269 y C07 añadidos (spec 293 → 295,
  router 303 → 305), `totales` recomputados desde la lista
  (router: backend 279, clerk 7, inferido 186, observado 119,
  POST 153, GET 104, con_literal 300; spec: backend 269, clerk 7,
  inferido 289, observado 6, POST 148, GET 102, con_literal 290).
  El recomputo reprodujo los totales v19 exactos antes de aplicar
  (sanity check).
- **P2 — estado**: B269 `sin_implementar` + C07 `externo_501`
  (como C01–C04/C06), ambos `local: false` (303 → 305;
  `sin_implementar: 5`, `externo_501: 14`, inferido 185,
  observado 120, `local_http` 282 sin cambio). El gate de
  `_local_path` (v19) cubre B269 automáticamente: sin handler,
  cae en el 404 NestJS. C07 no tiene `local_path` por ser grupo
  clerk (como C02/C06).
- **P3 — sin cambio deliberado en handlers**: ningún handler
  nuevo en `server.py` para B269/C07. No existe ninguna respuesta
  real observada de estos 2 endpoints; implementar un 200
  inventado violaría la regla de precisión. Hoy el clon responde
  con el 404 NestJS del fall-through, que es exactamente la rama
  que el cliente maneja (`$m` → `throw Md("unexpected_bill…")`
  en B269; SDK Clerk en C07). Para implementarlos de verdad hace
  falta: sesión Clerk firmada de javier → `POST
  /v1/billing/blur-hours` real y `GET /v1/commerce/products`
  real.
- **P4 — server.py**: `VERSION` v20; asserts 303 → 305
  (ENDPOINTS y ROUTES); nota del catch-all 303 → 305; comentario
  del gate actualizado (v19 + v20).
- **P5 — tests**: `test_13_router_303` → `test_13_router_305`
  (305/305, locales 282, sin_local 23, `por_implementacion`
  actualizado); `test_15` lista de 23 ids (añadidos B269, C07);
  **nuevo `test_48_b269_c07_sin_implementar_v20`** (404 NestJS
  exacto con clave + 401 sin clave + router); `run_tests.py`
  303 → 305, 184/303 → 186/305.
- **Verificado por el coordinador en cable** (servidor v20 real,
  puerto efímero, BD temporal borrada): `POST
  /v1/billing/blur-hours` con clave → 404 `{"message":"Route
  POST:/v1/billing/blur-hours not found","error":"Not
  Found","statusCode":404}`; sin clave → 401 `MISSING_API_KEY`;
  `GET /v1/commerce/products?payerType=` con clave → 404 NestJS
  exacto; sin clave → 401; `/__clon/router` total 305.
  Servidor parado, puerto libre.

## 6. Cambios en v20 (ficheros)

- `server.py` (md5 `c4560865…`, sha256 `fdfe706f…`): `VERSION`
  v20; asserts 303 → 305; gate comment; docstring (305
  endpoints); catch-all nota.
- `endpoints.json` (router): 303 → 305 (B269, C07), `totales`
  recomputados.
- `spec/endpoints.json`: 293 → 295 (B269, C07), `totales`
  recomputados.
- `endpoints-estado.json`: 303 → 305 (B269 `sin_implementar`,
  C07 `externo_501`); resumen actualizado.
- `tests/test_server.py`: `test_13` 305, `test_15` 23 ids,
  **nuevo `test_48`**; docstring 305/305.
- `tests/run_tests.py`: resumen 305/305, 186/305.
- `README.md`: título v20, párrafo v20, tests 100, endpoints 305.
- Copias de seguridad: `endpoints.json.v19`,
  `spec/endpoints.json.v19`, `endpoints-estado.json.v19`.
- Nuevos informes: `informe-v20.md` (este),
  `cliente-354/variantes-mac-v20/informe-variantes-mac-v20.md`,
  `feed-clerk-v20/informe-feed-clerk-v20.md`,
  `cliente-local/sesion-v20/informe-sesion-v20.md`,
  `revision-v20/informe-revision-v20.md`,
  `aplicar-parche-v20.py`, `ENTRADA-v21.md`,
  `replay-v11/resultados-replay-v20.json`.
- Sin cambios: `schema.sql`, `auth/`, `realtime/`, `datos/`,
  `docker-compose.yml`.

## 7. Tests

**100/100 PASS** (`python3 tests/run_tests.py`, 48 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
99/100 por el assert de `por_implementacion` en `test_13` (aún
con los valores v19: externo_501 13 / sin_implementar 4);
corregido a 14/5, segunda ejecución **100/100 directa**.
`test_48` nuevo en verde; `test_13` y `test_15` actualizados en
verde; `test_14` sin cambios (282 locales - 1 SSE = 281
requests). El traceback `ConnectionResetError` que aparece en la
salida es ruido de un test que cierra conexiones a propósito; la
suite reporta 0 fallos.

## 8. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v19.json` guardada ANTES de re-ejecutar,
lección v19 — verificada intacta contra el ZIP v19, md5
`ab21ec96…`):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19 (y a v11–v17 salvo U01a). Los 3 DIVERGENTE
siguen siendo U01a (referencia del sondeo 3.5.3 desactualizada;
el clon sirve la 3.5.4 real actual), T01 (intake Sentry local
200 vs 401 del sondeo sin DSN) y T04 (traza Cloudflare en vivo).
B269/C07 no están en el sondeo (no existían en 3.5.3 / no se
sondeó Clerk): no entran en la comparación. `resultados-replay.json`
actualizado; copia v19 en `resultados-replay-v19.json`, copia v20
en `resultados-replay-v20.json`. `server.py` sha256 del replay:
`fdfe706f…` (= el entregado).

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`.
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20 usaron el
  packed Linux); variantes Mac zip/arm64 ejecutadas: no.
- Validez de la firma macOS (Developer ID / notarización) de las
  4 variantes 3.5.4 (sin `codesign` en esta VM).
- Handshake WS R01/R02 con credenciales (`101`,
  `session.created/updated`, deltas de audio/transcripción,
  `function_call_arguments.done`): solo con claves de javier.
- Respuesta del ingest Sentry en vivo a un envelope válido
  (200 `{}` solo evidenciado por tráfico v3, no por sonda).
- Descarga `SNe` de los 364 archivos OTA y eventos
  `downloaded`/`applied`/`started` (clave privada Ed25519).
- U05 contra `api.keygen.sh` (sin URL concreta; sin evidencia de
  uso por Dexter).
- C02/C04 (POST Clerk sin sesión): aprobación expirada, no
  reintentados.
- Estabilidad temporal de K03/K07/K08/K09 y de la 3.5.4 más allá
  de hoy (cuarta ventana 14:31 UTC).
- Default en frío de `enabled` de AutoBlur (en frío es apagado a
  efectos observables; el valor por defecto del flag no se leyó);
  contenido exacto del builder de cabeceras `Pn()` (compartido por
  billing y `access/status`).
- Resto de la lista acumulada (véase ENTRADA-v21.md §4): 429
  real (línea cerrada en v16), Docker `compose up`, voz real
  STT/TTS (claves de javier), login Clerk real (cuenta de
  javier), SSE 200 headers (extrapolación), bucket exacto de
  `x-ratelimit-*`, CORS con `Origin`, puerta en OPTIONS/feed
  R2/`/widgets/health` en el host backend, `/health` con clave
  válida, validez de claves distintas del fallback, rate-limit
  bajo la puerta, S200 a largo plazo, B90 con Bearer válido,
  límites de rutas sin RL observado, B187, chunked contra el
  backend real, HEAD/TRACE tras el parche de log v13.

## 10. Incidencias

1. **Primera ejecución de tests 99/100** (coordinador): el
   assert de `por_implementacion` en `test_13` quedó con los
   valores v19 (externo_501 13 / sin_implementar 4). Corregido
   a 14/5; segunda ejecución 100/100.
2. **Variable de la clave en 3.5.4 (`e1` → `Y1`)** (bloque 1):
   el primer arranque de la pasada (b) falló; re-localizada
   junto a la PUBLIC KEY y verificada por sha (`933ad702`).
   Lección: `get_api_key()` es específico de la 3.5.3.
3. **`pkill -f` mató la sesión del propio trabajador** (bloques
   3 y 6): el patrón coincidía con la línea de comando del
   `muse.exec`. Lección: parar servidores por PID exacto.
4. **Incidencia del trabajador (bloque 2)**: un `muse.exec`
   devolvió `exitCode: null, exitSignal: 15` (SIGTERM por el
   `process.kill` del registro); el informe final está completo
   y verificado por el coordinador (shas, tamaños y md5
   re-verificados). Se deja constancia; el trabajo no quedó
   bloqueado.
