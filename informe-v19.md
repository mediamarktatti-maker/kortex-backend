# Informe v19 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v19 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v18 (98/98 tests; `server.py`
md5 `1ec336af…`). **Tests 99/99 PASS** (47 servidor + 28 realtime
+ 24 STRICT_AUTH; sin tests nuevos salvo `test_47`). `server.py`
md5 **`bfcee7752d3dbb45da8ef08cd549aa9b`** (sha256 `46a2a309…`);
`VERSION` = `dexter-clon-backend-v19`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente packed contra el clon v18 (dos
  pasadas): VERIFICADO, sin regresión, sin parche.** Informe en
  `cliente-local/sesion-v19/informe-sesion-v19.md` (481 líneas).
- **Bloque 2 — cliente Dexter 3.5.4: COMPLETADO. Hallazgo mayor:
  AutoBlur** — 4 endpoints nuevos (B265–B268) + relay de detección
  + puente IPC + DoH. Informe en
  `cliente-354/informe-cliente-354.md` + `parches-propuestos.md`.
  **Parches P1 (spec) y P2 (estado) aplicados por el coordinador**;
  P3 (server.py) SIN CAMBIO deliberado (sin respuesta real
  observada, el 404 actual ya es la rama `no_backend`).
- **Bloque 3 — feed R2 + Clerk, tercera ventana: SIN CAMBIOS.**
  11/11 sondas byte-idénticas a v17/v18. Informe en
  `feed-clerk-v19/informe-feed-clerk-v19.md` (199 líneas).
- **Corrección C-TOTALES (coordinador):** los `totales` de
  `endpoints.json` (router) llevaban desactualizados desde v2
  (sumaban 289, no 299). Recomputados desde la lista: 303.

## 1. Bloque 1 — sesión packed vs clon v18 (dos pasadas)

Trabajador: sesión del cliente real 3.5.3 (copia local parcheada)
contra el clon v18, 180 s por pasada, feed `.../prod`, sin login,
sin Clerk. Pasada (a) SIN `DEXTER_CLON_API_KEY` (solo presencia)
y pasada (b) CON la clave real (solo en memoria y en el entorno
del proceso; valor nunca impreso ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, `main_mismatch`
  byte-idéntico al real (`prod-20261121T053940Z-ef84e45`).
- 1 `POST /v1/access/status` → 200, 48 B exactos; silencio
  189,7 s (a) / 189,3 s (b).
- 1 `POST /v1/desktop/ui-updates` → 200 con el body real
  completo, persistido en BD.
- `electron.log` 113 líneas y `proxy.ndjson` 7 eventos en ambas
  pasadas, multiset idéntico a V4/V12/V15/V18 (diff ordenado 0
  líneas); log del clon 5 líneas / 5 peticiones en cada ventana
  (1 por petición); 0 `GET /latest.yml`, 0 `GET /health`;
  **0 401 `MISSING_API_KEY`/`INVALID_API_KEY` en ninguna sesión**.
- **Novedades v18 verificadas en cable**: feed 3.5.4 servido por
  el clon (`latest.yml` 357 B, sha `dcee3111…`) pero el cliente
  Linux no lo pide — ningún comportamiento nuevo; intake Sentry
  `POST /api/4512100240130048/envelope/` → **200, 2 B, `{}`**,
  sha `44136fa3` = sha del T02 real, y 401/38 B sin clave. El
  cliente no toca el intake en sesión (0 líneas en ventana, 0
  filas `sentry` en BD).
- Sondas previas: (b) **13/13 byte-idénticas** a la verificación
  v18 del coordinador.
- **Única anomalía: gap (b) 17,568 s — nuevo mínimo de la serie**
  (anterior mínimo 18,202 s en V18b; gap (a) 18,423 s, en rango).
  Clasificado por el trabajador como **timing de foco del cliente
  bajo Xvfb, no desviación del clon**, con evidencia en §3.6 de su
  informe: la 2ª consulta cae en su rango absoluto habitual
  (+26,678 s desde `proxy_start`; serie 25,54–26,68 s) y es la 1ª
  la que llega más tarde que nunca (+9,110 s; serie 7,34–9,11 s);
  todos los observables del clon son idénticos y ningún cambio de
  v18 puede mover ese temporizador (ni el feed 3.5.4 ni el Sentry
  los toca el cliente en sesión). **No se propone parche.** Nota
  para próximas sesiones: si un gap futuro cae por debajo de
  17,5 s con la 2ª consulta fuera de su rango absoluto, reabrir
  la clasificación.
- Limpieza: `app-update.yml` restaurado a `.../updater` (diff
  limpio); 0 procesos propios; puertos 18083–86 libres;
  `server.py` md5 intacto; BDs 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada; escaneo solo-en-memoria: **0
  ficheros** de `sesion-v19/` contienen el valor de la clave.
- **Verificado por el coordinador**: ambos `electron.log` 113
  líneas; ambos `proxy.ndjson` 7 eventos; `main_mismatch` 1× en
  cada log; `server.py` md5 `1ec336af…` intacto antes y después.

**Parche: ninguno.**

## 2. Bloque 2 — cliente Dexter 3.5.4 (AutoBlur)

### 2.1 Descargas y verificación

- Feed R2 re-fetch ~14:07 UTC: sigue en 3.5.4, sin 3.5.5.
  `latest.yml` 357 B sha `dcee3111…`, `latest-mac.yml` 864 B sha
  `a7fb4f23…`, manifiesto OTA 65.621 B sha `8015aa08…` (3.3.7) —
  los tres byte-idénticos a v18.
- **Instaladores descargados y sha512 verificado contra los yml
  (coinciden)**: Win `Dexter-Windows-3.5.4-Setup.exe`
  115.048.880 B (hex `e15de35e…`); DMG x64 139.469.394 B (hex
  `5414e1c2…`). Extraídos con 7zz + `@electron/asar` del forense
  v2, todo en `cliente-354/` (nada en /tmp).
- **Verificado por el coordinador**: sha512 de ambos instaladores
  recalculado y comparado con el base64 de los yml (`True`/`True`);
  `main.js` 3.5.4 md5 `d1f5f4c9…` idéntico en Win y Mac.
- **`main.js` 3.5.4: 2.115.671 B, 55.511 líneas, md5
  `d1f5f4c9…`, sha256 `afd7aa25…`** (3.5.3: 1.979.838 B, md5
  `c82b7e90…`), idéntico Win/Mac. `preload.mjs` 15.256 B (era
  13.867 B); `realtime-transport-worker.js` y `websocket-server`
  **idénticos**; `app-update.yml` byte-idéntico; `Dexter.exe`
  mismo tamaño, md5 distinto. El diff por líneas (1.010 hunks)
  es casi todo renombrado de identificadores por el re-bundle;
  la comparación se hizo por conjuntos de literales/URLs/rutas.

### 2.2 Lo nuevo: AutoBlur (4 endpoints + relay + IPC + DoH)

- **B265 `POST /auto-blur/session/start`**
  `{sensitivity, client_version, platform}` → `{session_id*,
  detect_url*, warm_url?, sampling?, limits?, meter?}`;
  **B266 `POST /auto-blur/session/end`**; **B267 `GET
  /auto-blur/status`**; **B268 `POST /auto-blur/notice`** —
  misma base `/v1`, X-API-Key fallback + Bearer Clerk, timeouts
  3 s/8 s, 401 con un reintento con token fresco. Mapa de errores
  del cliente documentado (`Jz`, `main.js:52040`): 402
  `plan_limit` → `auto_blur_exhausted`/`trial_used`, 403
  `AUTO_BLUR_OFF`, 409 `AUTO_BLUR_SESSION_ENDED`, 429, 502
  `DETECTOR_UNAVAILABLE`, 503 `not_configured`, 400/413/415.
- **Relay de detección:** URL por sesión (`detect_url`/`warm_url`
  del B265); warm `GET` con X-API-Key; detect `POST
  ?session=…&sensitivity=…` con X-API-Key + Bearer, WebP/JPEG;
  respuesta `{boxes, count, at_least, presence, nsfw, refusal,
  meter}`.
- **Preload:** puente `autoBlur` completo (13 invokes
  `autoblur:*` + eventos status/alert/need-token) + canal nuevo
  `net:open-clock-settings`; 3 chunks renderer nuevos
  (AutoBlurNotice + 2 iconos lucide).
- **Extra local (no backend):** DNS-over-HTTPS (Cloudflare +
  Google, `secureDnsMode: automatic`), servidor local de overlay
  en 127.0.0.1 (`/clock`, `/events` SSE con token), env overrides
  `AUTOBLUR_*`.
- **Sin cambio:** R01/R02 (mismos call sites WS), T02 (DSN
  idéntico, sha `86016f5d…`), U01–U04 (contadores `autoUpdater`
  30/30, `checkForUpdates` 13/13, manifiesto igual),
  `ui-updates` (idéntico salvo renombrado), renderer `/v1/` y
  hosts idénticos. `access/status` (renderer) igual salvo que el
  helper ahora acepta timeout configurable.
- **Puerta X-API-Key sin cambio:** misma clave fallback (literal
  de 14 chars, sha256 `933ad702…` idéntico en ambas; valor jamás
  impreso), misma clave pública Ed25519 (sha `603e72dc…`), misma
  base backend. La 3.5.4 solo añade una 3.ª referencia a la base
  y 3 usos del header, todos AutoBlur.

### 2.3 Corrección del coordinador: los IDs NO eran B100–B103

El borrador del trabajador proponía B100–B103 afirmando que "el
máximo backend actual es B99; no hay colisión". **Falso**:
B100–B103 ya existen en el contrato v8 (B100 `POST
/dexter-chat/runs/{id}/cancel`, B101 `GET
/dexter-chat/desktop-requests/pending`, B102 `POST
/dexter-chat/desktop-requests/{id}/claim`, B103 `POST
/dexter-chat/desktop-requests/{id}/result`). Los ids backend van
de B01 a B264 (264 endpoints). **Corregido por el coordinador:
AutoBlur = B265–B268** (siguientes libres en los tres ficheros,
verificado). Los borradores en `cliente-354/spec-draft/` quedan
corregidos con los IDs finales. Lección para v20: comprobar la
disponibilidad de un ID por máximo numérico, no por máximo
lexicográfico (`"B99" > "B264"` como cadena).

### 2.4 Parches aplicados (P1, P2) y P3 sin cambio

- **P1 APLICADO**: 4 entradas B265–B268 en `spec/endpoints.json`
  (289 → 293) y en `endpoints.json` del router (299 → 303),
  con `totales` recomputados desde la lista (véase §4).
- **P2 APLICADO**: 4 entradas en `endpoints-estado.json` (299 →
  303) con el valor nuevo **`implementacion: "sin_implementar"`**
  y `local: false`. Resumen actualizado (total 303,
  `sin_implementar: 4`, backend 278, inferido 183, `local_http`
  282).
- **P3 SIN CAMBIO (deliberado, propuesta del trabajador
  aceptada)**: ningún handler nuevo en `server.py`. No existe
  ninguna respuesta real observada de estos 4 endpoints (ni
  tráfico v3, ni sondeo: exigen sesión Clerk firmada).
  Implementar un 200 inventado violaría la regla de precisión.
  Hoy el clon responde con el 404 NestJS del fall-through, que
  es exactamente la rama `no_backend` que el cliente maneja
  (`Jz`: 404 → auto-blur apagado). Para implementarlos de verdad
  hace falta: sesión Clerk firmada de javier → `POST
  /v1/auto-blur/session/start` real (detect_url, sampling,
  limits, meter) → implementar B265–B268 con los cuerpos reales
  + relay de detección (host hoy desconocido).
- **Gate en `_local_path` (coordinador)**: si
  `ESTADO[id] == "sin_implementar"` → `local_path None`. Sin
  este gate, el router habría servido los 4 como CRUD genérico
  persistido (200 inventado). Con el gate, caen en el 404 NestJS
  y el conteo de locales sigue en 282.
- **Verificado por el coordinador en cable** (servidor v19 real,
  puerto 18093): `GET /v1/auto-blur/status` con clave → 404
  `{"message":"Route GET:/v1/auto-blur/status not found",
  "error":"Not Found","statusCode":404}`; `POST
  /v1/auto-blur/session/start` con clave → 404 NestJS exacto;
  sin clave → 401 `MISSING_API_KEY`; `/__clon/router` total
  303, B265–B268 con `implementacion: sin_implementar` y
  `local_path: null`. Servidor parado, puerto libre.

## 3. Bloque 3 — feed R2 + Clerk, tercera ventana: sin cambios

- Ventana v19: 2026-12-06, 14:07:21–14:07:37 UTC (tercera:
  13:26 / 13:54 / 14:07 UTC). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico a v18;
  `latest-mac.yml` 200, 864 B, sha `a7fb4f23…`; manifiesto OTA
  200, 65.621 B, sha `8015aa08…` (= `datos/manifest-envelope.json`,
  3.3.7); `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`;
  HEAD instalador 3.5.4 200, 115.048.880 B, mismo ETag/LM. No hay
  3.5.5 ni ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v17: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (4ª ventana, sin rotación); K02 environment 200,
  9.510 B crudo, sha `17a4a508…` (crudo y redactado byte-idénticos;
  el `Last-Modified` avanzó a 14:07:30 GMT con `CF-Cache-Status:
  HIT`, pero el cuerpo crudo es idéntico — sigue la hora de
  generación, no una revisión del contenido); K03 bundle
  5.125.12 200, 320.433 B, sha `905c8681…`, mismo ETag; K07
  `/v1/client` 200, 300 B, sha distinto solo por el id de cliente
  efímero y los timestamps — normalizados, byte-idéntico; K08
  `/sign-in` 404, 19 B, sha `b16e1576…`; K09 `/oauth/authorize`
  302, 74 B, sha `15591e66…`.
- Comparación con el clon v18 (puerto 18092, levantado y parado):
  las 4 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk
  divergen como en v17 §3 (host distinto: 401 sin clave / 404
  NestJS con clave vs 200/404/302 de Clerk) — esperado, sin
  parche. Única forma divergente anotada: `/prod/latest-linux.yml`
  — clon 404 NestJS 93 B vs R2 404 página propia 27.150 B;
  mismo status, cuerpo de cada host, igual que Clerk: no se
  propone parche (sería fidelidad al host equivocado).
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18). Registrado en el informe §5.
- **Verificado por el coordinador**: re-fetch independiente de
  `latest.yml` (357 B, sha `dcee3111…`, mismo ETag/LM) — tercera
  confirmación del feed 3.5.4 hoy.
- **Parche: ninguno.**

## 4. Corrección C-TOTALES (coordinador)

Al aplicar P1, el assert de coherencia del script falló: los
`totales` de `endpoints.json` (router) **no sumaban 299**.
Comprobación: `spec/endpoints.json` coherente (289, MATCH), pero
el router guardaba los `totales` de la spec (289) aunque su lista
tenía 299 — desactualizados desde v2, cuando se añadieron los 10
OTA (N01–N10) sin recomputar `totales`. Los valores reales
recomputados a 299 eran: backend 274 (no 264), inferido 180 /
observado 119 (no 283/6), POST 149 / GET 102 / PATCH 21 / DELETE
18 / PUT 4, con_literal 294 (no 284). **Corregido en v19:
`totales` recomputados desde la lista en ambos ficheros** (spec
293: backend 268, inferido 287, observado 6, GET 101, POST 147,
con_literal 288; router 303: backend 278, inferido 184,
observado 119, GET 103, POST 152, PATCH 21, DELETE 18, PUT 4,
con_literal 298). El resumen de `endpoints-estado.json` sí era
coherente (299) y solo se actualizó con los 4 nuevos. Lección
para v20: al editar ficheros de endpoints, recomputar `totales`
desde la lista, no parchear los contadores a mano.

## 5. Cambios en v19 (ficheros)

- `server.py` (md5 `bfcee775…`, sha256 `46a2a309…`): `VERSION`
  v19; asserts 299 → 303 (ENDPOINTS y ROUTES); gate
  `sin_implementar` en `_local_path`; nota "303 endpoints" en el
  catch-all; docstring (contrato + AutoBlur = 303).
- `endpoints.json` (router): 299 → 303 (B265–B268), `totales`
  recomputados (corrección C-TOTALES).
- `spec/endpoints.json`: 289 → 293 (B265–B268), `totales`
  recomputados.
- `endpoints-estado.json`: 299 → 303 (B265–B268
  `sin_implementar`, `local: false`); resumen actualizado.
- `tests/test_server.py`: `test_13_router_299` →
  `test_13_router_303` (303/303, locales 282, sin_local 21,
  `sin_implementar: 4`); `test_15` lista de 21 ids; **nuevo
  `test_47_auto_blur_sin_implementar_v19`** (404 NestJS exacto
  con clave + 401 sin clave + router); docstring 299 → 303.
- `tests/run_tests.py`: resumen 299 → 303, 180/299 → 184/303.
- `README.md`: título v19, párrafo v19, tests 99.
- Copias de seguridad: `endpoints.json.v18`,
  `spec/endpoints.json.v18`, `endpoints-estado.json.v18`.
- Nuevos informes: `informe-v19.md` (este),
  `cliente-354/informe-cliente-354.md` +
  `parches-propuestos.md` + `spec-draft/` (IDs corregidos a
  B265–B268), `feed-clerk-v19/informe-feed-clerk-v19.md`,
  `cliente-local/sesion-v19/informe-sesion-v19.md`,
  `ENTRADA-v20.md`, `replay-v11/resultados-replay-v19.json`.
- Sin cambios: `schema.sql`, `auth/`, `realtime/`, `datos/`
  salvo nada, `docker-compose.yml`.

## 6. Tests

**99/99 PASS** (`python3 tests/run_tests.py`, 47 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
99/99 directa, sin fallos. `test_47` nuevo en verde; `test_13`
y `test_15` actualizados en verde; `test_14` sin cambios (282
locales - 1 SSE = 281 requests). El traceback
`ConnectionResetError` que aparece en la salida es ruido de un
test que cierra conexiones a propósito; la suite reporta 0
fallos.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18 (y a v11–v17 salvo U01a). Los 3 DIVERGENTE
siguen siendo U01a (referencia del sondeo 3.5.3 desactualizada;
el clon sirve la 3.5.4 real actual), T01 (intake Sentry local
200 vs 401 del sondeo sin DSN) y T04 (traza Cloudflare en vivo).
B265–B268 no están en el sondeo (no existían en 3.5.3): no
entran en la comparación. `resultados-replay.json` actualizado;
copia v18 en `resultados-replay-v18.json`, copia v19 en
`resultados-replay-v19.json`. `server.py` sha256 del replay:
`46a2a309…` (= el entregado).

## 8. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268 y host del relay de detección
  (exigen sesión Clerk firmada de javier); si el backend real ya
  implementa `/auto-blur/*`.
- Ejecución del cliente 3.5.4 (el binario nuevo no se ha
  ejecutado; la sesión v19 usó el 3.5.3). Variantes Mac zip/arm64
  de 3.5.4 sin descargar ni comparar.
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
  de hoy (tercera ventana 14:07 UTC).
- Default en frío de `enabled` de AutoBlur; contenido exacto
  del builder de cabeceras de `access/status` en el renderer.
- Resto de la lista acumulada (véase ENTRADA-v20.md §4): 429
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

1. **Borrador con IDs en colisión (bloque 2)**: el trabajador
   propuso B100–B103 afirmando que el máximo backend era B99;
   B100–B103 ya son dexter-chat en v8. Corregido por el
   coordinador a B265–B268 antes de aplicar (véase §2.3). Los
   borradores en disco quedan corregidos.
2. **`totales` del router desactualizados desde v2** (véase §4):
   detectado por el assert del script de aplicación; corregido
   por recomputo desde la lista en ambos ficheros.
3. **Sobrescritura accidental de `resultados-replay-v18.json`
   (coordinador)**: al copiar el replay actual a `-v18.json`
   tras la corrida v19. Restaurado exacto desde el ZIP v18
   (sha `0b193a9c…`, fecha 14:00:23 UTC, 604.998 B); copia v19
   guardada aparte con sha `46a2a309…`, fecha 14:25:23 UTC.
   Conteos idénticos en ambas.
4. **Gap (b) 17,568 s en la sesión v19**: nuevo mínimo de la
   serie; clasificado como timing de foco Xvfb por el trabajador
   (§1), con criterio de reapertura documentado.
5. **Incidencia del trabajador (bloque 2)**: un `muse.exec`
   devolvió `exitCode: 1` sin salida útil en el registro; el
   informe final del trabajador está completo y verificado por el
   coordinador (shas, tamaños y md5 re-verificados). Se deja
   constancia; el trabajo no quedó bloqueado.
