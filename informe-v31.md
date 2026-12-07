# Informe v31 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v31 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v30 (110/110 tests; `server.py`
md5 `4c33a106e99f3067f4372ad4a8523c72`). **Tests 111/111 PASS** (59 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_59`). `server.py` md5
**`eb44f921c5f08d53abfd927b08ebbecb`** (sha256 `77cefa88…`);
`VERSION` = `dexter-clon-backend-v31`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v30
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v31/informe-sesion-v31.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, séptima vez
  consecutiva** ((a) [205,445, 206,445] s / (b) [204,565, 205,565] s);
  gap 18,853/18,786 s — margen más cómodo desde v29 (mínimo de la
  serie de 41 sesiones sigue 17,539 s de v24a); clasificación v19
  confirmada; **`device_id` SE MANTIENE en `6ef83b0d…`** (5ª pasada
  consecutiva); causa del cambio de v30 sigue NO VERIFICADA.
  Incidencia de harness: el primer intento de la pasada (a) corrió
  con feed `.../updater` y se repitió entero con `.../prod`
  (lección v31). Propuesta: mantener DUR=195 en v32.
- **Bloque 2 — feed R2 + Clerk, decimoquinta ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v31/informe-feed-clerk-v31.md`.
  **Hallazgo: LM de K01 pasa a una generación nueva**
  (18:39:38 GMT, LAX — quinta LM distinta en cinco ventanas);
  K02 mantiene la LM de v30 (18:15:33 GMT, MIA, HIT). Cuerpos
  byte-idénticos, no es un cambio del backend; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v30. JWKS 16ª ventana sin rotación.
  Comparación con el clon hecha en primer plano (lección v27 aplicada;
  incidencia transitoria 0/0 B en la primera ejecución, repetida OK).
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v31.md` y
  `k07-efimero-v31.md`; `VERSION` v31; nuevo `test_59`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`. Incidencia del
  parche: la primera ejecución falló en el comentario del gate
  (el argumento viejo apuntaba a v29 en vez de a v30); restaurado
  `server.py` desde el backup y re-ejecutado limpio (ver §9).
- **Docker**: sigue BLOQUEADO (no re-probado en v31: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v30 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v30, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (123,4 ms (a) / 116,3 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (212,1 ms (a) / 174,4 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V30/V30b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon salvo mis 6 sondas
  post-sesión en (b)). B265–B268 re-verificados por sonda: 404 NestJS exacto, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24/v25/v26/v27/v28/v29/v30. Sondas (a): 12/12 con los valores de v30. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+6,791 s (a) /
  +7,820 s (b)**. 2ª consulta: **+25,644 s (a) / +26,606 s (b)** —
  ambas dentro de la banda 25,34–30,00 s.
- Gap 1ª→2ª manifiesto: **18,853 s (a) / 18,786 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (41 sesiones) sigue siendo 17,539 s (v24a);
  los gaps de v31 quedan 1,353 s (a) / 1,286 s (b) por encima del
  umbral — el margen más cómodo desde v29.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4
  (un conteo por regex de ocurrencias da 5 porque una línea
  contiene `Y1` dos veces — el valor de referencia es el `grep -c`).
  Escaneo en memoria de los ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS
  por séptima vez consecutiva (v25, v26, v27, v28, v29, v30, v31).** Método fin.txt −
  último POST (intervalo de 1 s por precisión de segundo): **(a)
  [205,445, 206,445] s; (b) [204,565, 205,565] s.** Ancla proxy:
  [205,325, 206,325] / [204,508, 205,508] s; mismo veredicto.
  Última línea Chromium: +202,043 s (a) / +201,177 s (b) tras el
  último POST. **Invariante que SÍ se mantiene:** cero peticiones
  tras el último POST durante toda la ventana de observación de
  195 s en ambas pasadas, Electron vivo en los 14 muestreos.
  fin − proxy_start [212,848, 213,848] s (a) / [213,069, 214,069] s (b), o sea silencio ≈
  DUR + 17 − t_últimoPOST. **Propuesta: mantener DUR=195 en v32**
  (cubre el peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` SE MANTIENE en `6ef83b0d…`** en ambas
  pasadas — quinta pasada consecutiva con ese id (v30a, v30b,
  intento v31-updater, v31a, v31b). Verificado también en el
  leveldb del userData previo de cada pasada. Causa del cambio
  de v30 sigue NO VERIFICADA (en v31 no hubo reinicio del servicio
  y el id se mantuvo). `install_id` == `device_id` en cada sesión.
- **Incidencia de harness (v31): primer intento de la pasada (a)
  con feed `.../updater`.** Al copiar `packed/` de `sesion-v30`
  (donde `app-update.yml` ya estaba restaurado a `.../updater`)
  no se aplicó el cambio a `.../prod` antes de la primera pasada:
  el cliente consultó `GET /updater/renderer/manifest.json` ×2,
  el payload `ui-updates` llevó `channel: "updater"` y la línea
  `[ota]` fue `reason: 'other_channel'`. El resto del patrón fue
  idéntico (94 líneas, 7 eventos, 0 auto-blur, gap 18,960 s,
  silencio [204,548, 205,548] s). Preservado como evidencia
  (`logs/V31-passthrough-updater/` + `logs/clon-sesion-v31-updater.log` +
  `clon-sesion-v31-updater.db`); la pasada se repitió entera desde
  cero con `/prod`. **Lección v31**: al copiar `packed/` de la
  versión anterior, cambiar `app-update.yml` a `.../prod` ANTES de
  arrancar la primera pasada y verificar el canal en el primer
  `ui-updates`.
- Outliers: ninguno — las dos absolutas caen dentro de la banda
  25,34–30,00 s y los gaps son los más cómodos desde v29.
  OPTIONS 3,9/3,5 ms en rango (serie 1,6–7,3 ms);
  `ui-updates` 212,1/174,4 ms y `access/status` 123,4/116,3 ms en rango.
- Limpieza: clones parados por PID exacto (6501 (a), 7389 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v30/` intacta (0 ficheros modificados desde el inicio de
  v31); puertos 18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe presente; intervalos
  de silencio, gaps, shas de los 404 y `device_id` truncado
  presentes en el informe; `server.py` md5 intacto antes del
  parche v31.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, decimoquinta ventana: sin cambios reales

- Ventana v31: 2026-12-06, 18:39:31–18:39:46 UTC (decimoquinta del feed
  3.5.4; decimocuarta de K03/K07/K08/K09). **11/11 sondas sin cambios
  de cuerpo.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM; `latest-mac.yml` 200, 864 B, sha
  `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha `8015aa08…` (=
  `datos/manifest-envelope.json`, 3.3.7); `latest-linux.yml` 404,
  27.150 B, sha `62c1c0b2…`; HEAD instalador 3.5.4 200,
  `Content-Length: 115048880`, mismo ETag/LM. No hay 3.5.5 ni
  ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v30: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**16ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25, v26, v27, v28, v29, v30, v31). K02 environment 200, 9.510 B
  crudo, sha `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`,
  misma `Location`.
- **Hallazgo (no es un cambio del backend): LM de K01 pasa a una
  generación nueva** — K01 a `18:39:38 GMT` (PoP LAX,
  `CF-Cache-Status: HIT`) frente a 13:47:07 GMT (SJC) en v30:
  **quinta LM distinta en cinco ventanas**; K02 mantiene la LM de
  v30 (`18:15:33 GMT`, MIA) y solo cambia `CF-Cache-Status`
  (EXPIRED → HIT). Cuerpos byte-idénticos. Es la oscilación de
  generaciones documentada en v25: el LM NO es un observable
  estable. Fijado en `k07-efimero-v31.md`.
- **K07 `/v1/client` solo cambia el id de cliente anónimo
  efímero + timestamps.** Cuerpo 300 B, sha crudo `868c3f39…`;
  diff solo `response.id` (`client_3N6wgglR…` → `client_3N6zcHEq…`)
  y `created_at` / `updated_at` (`1796580937188` →
  `1796582382718`). Normalizando id y timestamps,
  **byte-idéntico a v30**. Sin cookie de sesión, Clerk crea un
  cliente efímero por petición. Fijado en `k07-efimero-v31.md`.
- Comparación con el clon v30 (puerto 18097, arrancado **en primer
  plano de `muse.exec`**, python PID 8309, parado por PID exacto
  — lección v27 aplicada; sin `head` en el pipe — lección v29):
  **las 16 rutas byte-idénticas a la ventana v30** (mismos status,
  bytes y sha256); las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk divergen
  como en v17 §3 (host distinto) y **la forma no cambió en nada**:
  sin clave 401 38 B `MISSING_API_KEY` (sha `d0161c4b…`); con clave
  404 NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v30. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
  Incidencia transitoria: la primera ejecución de la comparación
  dio 0/0 B en las 16 rutas (curl sin conexión en ese instante);
  el clon estaba escuchando y la repetición inmediata dio los
  valores correctos.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar; **conteo de líneas
  preservado en los 6 ficheros**, 0 truncados — lección v25
  aplicada: solo regex anclada a `report/v4?s=`); 0 claves
  `pk_live`/`sk_live` en cuerpos guardados (solo el literal
  `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v31/`; `resultados-v31.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); K07 normalizado byte-idéntico (verificado por
  comparación JSON normalizada); `server.py` md5 intacto antes
  del parche v31; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v31: bloqueado, sin intento** (mismo que v18–v30).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v31.py` (reproducible; backups `.v30` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v31.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, séptima vez
  consecutiva; gap 18,853/18,786 s; `device_id` SE MANTIENE en
  `6ef83b0d…`, 5ª pasada consecutiva; incidencia de harness: primer
  intento de la pasada (a) con feed `.../updater`, lección v31) y
  `k07-efimero-v31.md` (K07 `/v1/client` solo id efímero +
  timestamps, normalizado byte-idéntico; LM K01 18:39:38 GMT (LAX)
  — quinta generación distinta en cinco ventanas —, K02 misma LM
  18:15:33 GMT (MIA, HIT); JWKS 16ª ventana sin rotación;
  comparación clon con incidencia transitoria 0/0 B, repetida OK).
- **P3 — server.py**: `VERSION` v30 → v31; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25 + v26 + v27 + v28 + v29 + v30 + v31).
  **Sin cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
  Incidencia del parche: la primera ejecución falló en el
  comentario del gate (el argumento viejo del generador apuntaba
  a la línea de v29 en vez de a la de v30, que es la que está en
  `server.py`); `server.py` restaurado desde `server.py.v30`,
  argumento corregido y re-ejecutado limpio a la primera (ver §9).
- **P4 — tests**: **nuevo `test_59`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56`, `test_57` y `test_58` actualizados a la cabecera v31
  (misma pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v31 + párrafo v31 (tests 111).

## 5. Cambios en v31 (ficheros)

- `server.py` (md5 `eb44f921…`, sha256 `77cefa88…`): `VERSION`
  v31; comentario del gate; docstring sin cambios.
- `silencio-189-v31.md`: nuevo.
- `k07-efimero-v31.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_59`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56`, `test_57` y `test_58` actualizados a la cabecera v31.
- `tests/RESULTADOS.md`: regenerado (111/111).
- `README.md`: título v31, párrafo v31, tests 111.
- Copias de seguridad: `server.py.v30`,
  `tests/test_server.py.v30`, `README.md.v30`.
- Nuevos informes: `informe-v31.md` (este),
  `cliente-local/sesion-v31/informe-sesion-v31.md`,
  `feed-clerk-v31/informe-feed-clerk-v31.md`,
  `aplicar-parche-v31.py`, `ENTRADA-v32.md`,
  `replay-v11/resultados-replay-v31.json`,
  `tools/gen-package-v31.py`, `tools/package-v31.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**111/111 PASS** (`python3 tests/run_tests.py`, 59 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**111/111 directa, sin fallos**. `test_59` nuevo en verde a la
primera. (La salida muestra un `ConnectionResetError` del
`socketserver` del harness de tests, artefacto conocido sin
efecto en el resultado: 111/111 PASS, 0 FAIL.)

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copias
`resultados-replay-v29.json` y `resultados-replay-v30.json`
verificadas intactas antes de re-ejecutar, md5 `a0ed97c0…` y
`5383764a…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v30 en `resultados-replay-v30.json` (md5 `5383764a…`), copia v31 en
`resultados-replay-v31.json` (md5 `e7f64d5a…`). `server.py`
sha256 del replay: `77cefa88…` (= el entregado).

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
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29/v30/v31 usaron el packed Linux); variantes Mac zip/arm64
  ejecutadas: no.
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
  de hoy (decimoquinta ventana 18:39 UTC).
- **Matiz nuevo de v31**: el LM de K01 pasa a una quinta
  generación distinta en cinco ventanas (18:39:38 GMT, LAX) con el
  cuerpo byte-idéntico; K02 mantiene la LM de v30 (18:15:33 GMT,
  MIA). En ventanas futuras seguir anotando LM + PoP sin alarmarse
  por retrocesos, avances ni cambios de PoP.
- **Aviso de v31**: los gaps de v31 (18,853/18,786 s) son los más
  cómodos desde v29 (1,353/1,286 s por encima del umbral de
  17,5 s); el mínimo de la serie sigue 17,539 s (v24a) — vigilar
  en v32; si un gap cae < 17,5 s se reabre la clasificación v19.
  **Y el `device_id` se mantiene en `6ef83b0d…` (5ª pasada
  consecutiva)**: vigilar en v32 si se mantiene (6ª/7ª pasada) o
  cambia de nuevo; la causa del cambio de v30 sigue NO VERIFICADA
  (en v31 no hubo reinicio del servicio y el id se mantuvo).
- Resto de la lista acumulada (véase ENTRADA-v32.md §5): 429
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

1. **Harness de sesión (§0.2 de la sesión): primer intento de la
   pasada (a) con feed `.../updater`.** Al copiar `packed/` de
   `sesion-v30` no se aplicó el cambio de `app-update.yml` a
   `.../prod` antes de la primera pasada; el cliente consultó el
   manifiesto por `/updater` (canal `updater`,
   `reason: 'other_channel'`). La pasada se repitió entera desde
   cero con `/prod`; el intento quedó preservado como evidencia.
   **Lección v31**: cambiar `app-update.yml` a `.../prod` ANTES
   de arrancar la primera pasada y verificar el canal en el
   primer `ui-updates`.
2. **Incidencia transitoria en la comparación feed/clon:** la
   primera ejecución de `compara-clon-v31.py` dio 0/0 B en las 16
   rutas (curl sin conexión en ese instante); el clon estaba
   escuchando y la repetición inmediata dio los valores correctos
   (16/16 byte-idénticos a v30). Sin efecto en el resultado.
3. **Incidencia del parche:** la primera ejecución de
   `aplicar-parche-v31.py` falló en el comentario del gate: el
   generador del parche había dejado el argumento viejo apuntando
   a la línea de v29, pero `server.py` ya lleva la línea de v30
   (el generador cogió la primera línea `# + v24…` del script
   v30, que es el argumento viejo, en vez de la segunda, que es
   el argumento nuevo). `server.py` restaurado desde
   `server.py.v30`, argumento corregido a la línea de v30
   (verificado literalmente presente en `server.py`) y
   re-ejecutado limpio (RC=0). **Lección v31 (generadores):** al
   generar un parche desde el anterior, el argumento viejo de un
   `replace` de comentario acumulado es la línea del argumento
   NUEVO del parche anterior, no la del viejo.
4. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los dos bloques; el informe de sesión no
   contiene el valor de la clave, verificado por el trabajador;
   el informe de feed no contiene valores NEL sin redactar,
   verificado por el coordinador). Matiz: un conteo por regex de
   ocurrencias de `Y1` da 5 frente al `grep -c` = 4 (una línea
   contiene `Y1` dos veces) — el valor de referencia sigue siendo
   el `grep -c`.
