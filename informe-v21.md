# Informe v21 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v21 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v20 (100/100 tests; `server.py`
md5 `c4560865…`). **Tests 101/101 PASS** (49 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_49`). `server.py` md5
**`17bb27b08b488c03e30864384b7d5316`** (sha256 `faa9a033…`);
`VERSION` = `dexter-clon-backend-v21`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v20
  (dos pasadas): VERIFICADO, sin regresión, sin parche.** AutoBlur
  en frío: 0 intentos. Informe en
  `cliente-local/sesion-v21/informe-sesion-v21.md` (576 líneas).
  Matiz honesto: el silencio queda en **188,0–189,7 s** (límite
  inferior medido; el literal ≥189 s no queda establecido con
  certeza por la precisión de segundo del harness — ver §1).
- **Bloque 2 — feed R2 + Clerk, quinta ventana: SIN CAMBIOS.**
  11/11 sondas byte-idénticas a v20. Informe en
  `feed-clerk-v21/informe-feed-clerk-v21.md` (245 líneas).
- **Bloque 3 — segundo barrido de cobertura del renderer 3.5.4:
  COMPLETADO. Cero endpoints nuevos.** Los 76 chunks del renderer
  (v20 barrió solo 1 de 76) + los 4 de `dist-electron`. Las 3
  pistas abiertas de v20 quedan **cerradas con código literal**:
  builder `Pn()`, default en frío de AutoBlur, `Retry-After` /
  `x-ratelimit`. Dos correcciones a v20 (§3.4). Informe en
  `revision-v21/informe-revision-v21.md` (440 líneas).
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: nota B178 con los 7 sub-paths `/screen-watch/*`,
  dos documentos nuevos (`builder-pn-v21.md`,
  `autoblur-enabled-v21.md`), `VERSION` v21, nuevo `test_49`.
  **Sin cambio de comportamiento del servidor**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v21: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v20 (dos pasadas)

Trabajador: cliente real 3.5.4 packed contra el clon v20, 180 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos**; DB: 1
  `sesion_acceso` por pasada (id 2, `device_id 07d4b22b…` estable).
- 1 `POST /v1/desktop/ui-updates` → 200 (181,5 ms (a) / 183,9 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  multiset (a) vs (b) diff **0**; vs V20/V20b diff 8 líneas = solo
  las 4 de ruta (`sesion-v21` vs `sesion-v20`).
  `proxy.ndjson` **7 eventos** en ambas.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon, 0 filas nuevas).
  B265–B268 re-verificados por sonda: 404 NestJS exacto, shas
  idénticos a v20 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). **Novedad v20 re-verificada:** B269 `POST
  /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`; C07
  `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20. Sondas (a):
  12/12 con los valores de v20. Puerta: 401 MISSING/INVALID 38 B
  correctos; **0 401 en sesión**.
- Gap 1ª→2ª manifiesto: **18,642 s (a) / 17,852 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. Nota:
  2ª consulta de (b) en +26,822 s, 0,142 s sobre el máximo previo
  de la serie (1ª tardía +8,970 s + gap corto; cada componente en
  su rango).
- **Clave `Y1` re-localizada** junto a PUBLIC KEY, sha256[:8]
  `933ad702`, longitud 14, byte-idéntica a 3.5.3. Escaneo: el valor
  solo existe en `packed/resources/app.asar` (código del propio
  cliente); **0** en informe, scripts, logs y BDs.
- **Matiz — silencio**: por el método v20 (fin.txt − último POST)
  da **188,7 s (a) / 188,0 s (b) como límite inferior**, con
  fin.txt en precisión de segundo (valores reales 188,7–189,7 /
  188,0–189,0): el literal **≥189 s no queda establecido con
  certeza**. Es jitter del harness (~1–2 s; las dos pasadas de
  v20 ya diferían 0,8 s): cero peticiones tras el último POST en
  toda la ventana de 180 s, Electron vivo en los 12 muestreos,
  última línea Chromium 186,1 s (a) / 184,5 s (b) después del
  último POST. **No es regresión del clon.** Sugerencia para v22
  (informe-sesion-v21 §3.2/§7): alargar la ventana ~5 s o medir
  hasta la última línea Chromium.
- Limpieza: `app-update.yml` restaurado (diff limpio); 0 procesos
  propios; puertos 18083–18086 libres; `sesion-v20/` intacta (0
  ficheros modificados desde las 14:57); paradas por PID exacto
  (76370/77810), sin `pkill -f`; nada en /tmp.
- **Verificado por el coordinador**: informe de 576 líneas
  presente; `electron.log` 94 líneas en ambas pasadas según el
  informe; `server.py` md5 intacto antes del parche v21.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, quinta ventana: sin cambios

- Ventana v21: 2026-12-06, 14:56:34–14:56:49 UTC (quinta:
  13:26 / 13:54 / 14:07 / 14:31 / 14:56 UTC). **11/11 sondas sin
  cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico; `latest-mac.yml`
  200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha
  `8015aa08…` (= `datos/manifest-envelope.json`, 3.3.7);
  `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v20: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**6ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21). Novedad: su `Last-Modified` **retrocede** de 14:31:04
  (v20) a 11:48:28 (valor de v11) con `CF-Cache-Status: HIT` —
  confirma que el LM es la hora de generación de la copia servida
  por el edge, no una revisión del contenido. K02 environment
  200, 9.510 B crudo, sha `17a4a508…` (LM avanza a 14:56:43,
  `CF-Cache-Status: EXPIRED` — estado de caché, no contenido);
  K03 bundle 5.125.12 200, 320.433 B, sha `905c8681…`, mismo ETag;
  K07 `/v1/client` 200, 300 B, sha distinto solo por el id de
  cliente efímero y los timestamps — normalizados, byte-idéntico;
  K08 `/sign-in` 404, 19 B, sha `b16e1576…`; K09
  `/oauth/authorize` 302, 74 B, sha `15591e66…`, misma `Location`.
- Comparación con el clon v20 (puerto 18095, 32 GET, parado por
  PID exacto 76185): las 5 rutas de feed + manifiesto sirven
  cuerpos **byte-idénticos** a los reales de hoy. Las rutas Clerk
  divergen como en v17 §3 (host distinto) y **la forma no cambió
  en nada**: sin clave 401 38 B `MISSING_API_KEY`; con clave 404
  NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v20. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (NEL `s=…`, `set-cookie`,
  `Authorization` → marcadores; 0 valores reales restantes); 0
  claves `pk_live`/`sk_live` en cuerpos guardados (solo el
  literal `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v21/` (39 ficheros); `server.py` md5
  intacto antes del parche v21; puerto 18095 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — segundo barrido de cobertura del renderer 3.5.4

### 3.1 Cobertura (todos los chunks, no solo el index)

- `exe-asar` tiene 125 JS/MJS; v20 barrió solo 1 de los 76 chunks
  de `dist/assets`. v21 barre **los 76 + los 4 de
  `dist-electron`** (`barrido-v21.py`, basado en `barrido-v20.py`
  + 41 segmentos nuevos + control cruzado `nn()`/`da()`/`Qj()`).
- Renderer: `/v1/` **6/6 cubiertos**; API fuera de `/v1/`
  **218/319**; los 101 no cubiertos clasificados uno por uno —
  ninguno es una llamada fetch real sin cubrir (rutas UI de React
  Router, internos Clerk bajo C06, allowlist `XLe`, artefactos
  RegExp, 14 webp, colas de literales cubiertos; 16 se resuelven
  quitando la comilla final).
- Control cruzado `nn()`/`da()`/`Qj()`: **40/42** cubiertos; los
  2 restantes son artefactos (`nn('/')` es una comparación de
  origen, no una llamada; `nn('/screen-watch')` es un fallo del
  matcher — B178 lo cubre).
- **Hueco del escáner v20 (no del contrato): 14 rutas `nn(...)`
  reales no se escanearon** (`/assistant-settings`,
  `/scheduled-actions`, `/reminders`, `/workflows/draft`,
  `/wakeword/samples`, `/timers/*`, `/stream-manager/*`,
  `/polls/state`, `/notifications/preferences`,
  `/game/shoot-dexter/*`, `/diagnostics/report`,
  `/assistant-chat/summarize`) — **las 14 ya estaban en el router**
  (B172/B173, B156–B159, B142–B144, etc.). También se confirma
  `/notes` (B226–B230, vía `pi()` = `nn`) y `/diagnostics/upload`
  (B176).
- `/chat/moderation/*` y `/analytics/streams`: UI-only, salvo el
  `rerun` (B36, cubierto). `XLe` sin cambios. `main.js`: `/v1/`
  3/3, API 5/21 (16 no cubiertos, todos clasificados).
  `preload.mjs` y workers: 0 rutas, 0 hosts, 0 `fetch()`.
- **Cero endpoints nuevos.** IDs verificados libres en los tres
  ficheros: máximos B=269, C=7; libres siguientes **B270, C08 —
  no se asigna ninguno**.

### 3.2 Las tres pistas abiertas de v20, cerradas con código literal

- **`Pn()` (renderer L674):** `Pn() = {X-API-Key,
  X-Client-Timezone}` (zona IANA). La clave es fallback u override
  `IZ()` (vacío en este build → siempre fallback). El fallback es
  la misma clave ya documentada en v19 (sha256 `933ad702b448b9f9…`
  idéntico); **su valor no se imprime en ningún fichero ni
  informe**. 40 sitios `...Pn()` (billing, `access/status`,
  screen-watch, assistant-settings, resto de helpers).
  Documento nuevo: `builder-pn-v21.md`.
- **`enabled` AutoBlur en frío: `false`.** `t4.enabled: !1`
  (`main.js` L53528–53532, defaults `sensitivity: "standard"`,
  `style: "boxes"`, `removeScenesOnDisable: !0`);
  `settings.json` persistido manda sobre `t4`; solo el usuario lo
  enciende (toggle → IPC `autoblur:set-enabled`). Documento nuevo:
  `autoblur-enabled-v21.md`.
- **`Retry-After` / `x-ratelimit`: ningún código del cliente los
  emite.** `main.js`: 0/0; renderer: 1 `Retry-After`, lectura del
  SDK Sentry (pre-existente en 3.5.3); `x-ratelimit`: 0 en todo el
  cliente. El `: 0` de v20 §4.5 era el recuento. `x-ratelimit-*`
  es cabecera de respuesta del backend real (sondeo v8);
  `server.py` ya lleva 42 menciones (parche v8 aplicado).

### 3.3 `/screen-watch`: 7 sub-paths bajo B178

El cliente 3.5.4 llama a `_Fe(e)` → ``nn(`/screen-watch${e}`)``
(renderer L743) con 7 sub-paths: `/check`, `/find`, `/note`,
`/react`, `/read`, `/step`, `/session/end` — pre-existentes en
3.5.3, sin respuesta real observada. Quedan bajo B178 (`POST
/screen-watch{query}`, estado observado) sin dividir en IDs
nuevos, por recomendación del trabajador y decisión del
coordinador: dividirlos (B270–B276) no añade fidelidad sin
respuestas reales. La nota queda fijada en el spec (P1) y en
`test_49`.

### 3.4 Correcciones a v20

1. **Hosts del renderer**: el enlace al foro OBS
   (`composite-blur.1780`) es nuevo en 3.5.4 **también en el
   renderer** (v20 §3 decía 0/0 — incorrecto; 0 ocurrencias en
   3.5.3, 1 en 3.5.4, enlace "get plugin" de AutoBlur, no un
   fetch). `main.js`: solo-354 = 127.0.0.1, cloudflare-dns,
   dns.google, obsproject (como v19/v20).
2. **`Retry-After: 0`, `x-ratelimit: 0` (v20 §4.5)** eran el
   recuento de ocurrencias en el cliente, no valores literales
   (ver §3.2).

### 3.5 Verificado por el coordinador (directo en disco)

- `function Pn(){const e=mTe();return{...e?{"X-API-Key":e}:{},
  "X-Client-Timezone":MV()}}` en renderer L674 (literal
  presente); `mTe()` devuelve el fallback de 14 caracteres
  (sha256 `933ad702…`, valor no reproducido).
- ``screen-watch${e}`` en renderer L743 (`_Fe`); los 7
  sub-paths existen como literales (`"/check"`, `"/find"`,
  `"/note"`, `"/react"`, `"/read"`, `"/step"`,
  `"/session/end"`).
- `const t4 = { enabled: !1, sensitivity: "standard", style:
  "boxes", removeScenesOnDisable: !0, …` en main.js L53528.
- `Retry-After`: 1 ocurrencia en renderer, 0 en main.js;
  `x-ratelimit`: 0 en todo el cliente.

**Parche: solo documentación (P1+P2, §4). Ningún ID nuevo.**

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v21.py` (reproducible; backups `.v20` de
los 3 ficheros tocados):

- **P1 — spec B178**: nota v21 añadida a `spec/endpoints.json`
  (los 7 sub-paths + L743 + pre-existentes en 3.5.3 + sin
  respuesta real observada + B270 libre no asignado). Totales
  del spec sin cambio (295).
- **P2 — docs nuevos**: `builder-pn-v21.md` (literales
  `Pn()`/`mTe()`/`IZ()`/`MV()`, 40 sitios, sin valor de clave)
  y `autoblur-enabled-v21.md` (literales `t4`, override por
  `settings.json`, IPC `autoblur:set-enabled`).
- **P3 — server.py**: `VERSION` v20 → v21; comentario del gate
  actualizado (v19 + v20 + v21). **Sin cambio de
  comportamiento**: router 305/305, estado 305, locales 282,
  `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_49_b178_screen_watch_v21`**
  (nota B178 con los 7 sub-paths + router 305 + B178
  `real_local` + cabecera `X-Dexter-Clon` con v21). Corrección
  durante el parche: el primer borrador afirmaba
  `implementacion: "persistido"` para B178; el valor real es
  `"real_local"` (verificado en `endpoints-estado.json` antes de
  correr la suite).
- **P5 — README**: título v21 + párrafo v21 (tests 101).

## 5. Cambios en v21 (ficheros)

- `server.py` (md5 `17bb27b0…`, sha256 `faa9a033…`): `VERSION`
  v21; comentario del gate; docstring sin cambios.
- `spec/endpoints.json`: nota B178 (v21); totales sin cambio.
- `builder-pn-v21.md`, `autoblur-enabled-v21.md`: nuevos.
- `tests/test_server.py`: **nuevo `test_49`**; docstring 305/305.
- `tests/RESULTADOS.md`: regenerado (101/101).
- `README.md`: título v21, párrafo v21, tests 101.
- Copias de seguridad: `server.py.v20`,
  `spec/endpoints.json.v20`, `tests/test_server.py.v20`.
- Nuevos informes: `informe-v21.md` (este),
  `cliente-local/sesion-v21/informe-sesion-v21.md`,
  `feed-clerk-v21/informe-feed-clerk-v21.md`,
  `revision-v21/informe-revision-v21.md`,
  `aplicar-parche-v21.py`, `ENTRADA-v22.md`,
  `replay-v11/resultados-replay-v21.json`.
- Sin cambios: `endpoints.json`, `endpoints-estado.json`,
  `schema.sql`, `auth/`, `realtime/`, `datos/`,
  `docker-compose.yml`.

## 6. Tests

**101/101 PASS** (`python3 tests/run_tests.py`, 49 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**101/101 directa**. `test_49` nuevo en verde; `test_13` y
`test_15` sin cambios (305/305, 23 ids). El traceback
`ConnectionResetError` que aparece en la salida es ruido de un
test que cierra conexiones a propósito; la suite reporta 0 fallos.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v20.json` guardada ANTES de re-ejecutar,
lección v19 — verificada intacta contra el ZIP v20, md5
`ee051fab…`):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20. Los 3 DIVERGENTE siguen siendo U01a
(referencia del sondeo 3.5.3 desactualizada; el clon sirve la
3.5.4 real actual), T01 (intake Sentry local 200 vs 401 del
sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v20 en `resultados-replay-v20.json`, copia v21 en
`resultados-replay-v21.json`. `server.py` sha256 del replay:
`faa9a033…` (= el entregado).

## 8. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`.
- Respuestas reales de los 7 sub-paths `/screen-watch/*`
  (exigen sesión Clerk firmada de javier).
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Contenido de un `settings.json` persistido real (con AutoBlur
  encendido por el usuario).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21
  usaron el packed Linux); variantes Mac zip/arm64 ejecutadas: no.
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
  de hoy (quinta ventana 14:56 UTC).
- Los 16 literales del barrido v21 que se resuelven quitando la
  comilla final (clasificados como colas de literales cubiertos;
  no re-verificados uno por uno).
- Default en frío de `enabled` de AutoBlur: CERRADO en v21
  (`false`, §3.2); queda abierto solo el `settings.json`
  persistido real.
- Resto de la lista acumulada (véase ENTRADA-v22.md §5): 429
  real (línea cerrada en v16), Docker `compose up`, voz real
  STT/TTS (claves de javier), login Clerk real (cuenta de
  javier), SSE 200 headers (extrapolación), bucket exacto de
  `x-ratelimit-*`, CORS con `Origin`, puerta en OPTIONS/feed
  R2/`/widgets/health` en el host backend, `/health` con clave
  válida, validez de claves distintas del fallback, rate-limit
  bajo la puerta, S200 a largo plazo, B90 con Bearer válido,
  límites de rutas sin RL observado, B187, chunked contra el
  backend real, HEAD/TRACE tras el parche de log v13.

## 9. Incidencias

1. **Borrador de `test_49` con `implementacion` errónea**
   (coordinador): afirmaba `"persistido"` para B178; el valor
   real es `"real_local"` (verificado en
   `endpoints-estado.json`). Corregido antes de correr la suite;
   primera ejecución 101/101.
2. **El valor de la clave fallback apareció en una salida de
   herramienta del coordinador** al verificar el literal de
   `mTe()` con grep: la salida mostró el valor en claro. **No se
   copió a ningún fichero, informe, log persistente ni ZIP** —
   solo queda registrado su sha256 (`933ad702…`), como en v19.
   Se deja constancia; el valor no se reproduce en este informe.
3. **MEMORY.md: un worker externo volvió a borrar líneas del
   clon** (v2 y v18, según el aviso del trabajador del bloque 1
   y el watcher del sistema). No lo hice yo ni lo toqué; queda a
   decisión del padre restaurarlas. La v20 sí consta.
4. Un `muse.exec` del trabajador del bloque 3 devolvió exitCode
   1 en 3 ocasiones sin salida útil; su informe final está
   completo y sus cifras re-verificadas por mí en disco.
