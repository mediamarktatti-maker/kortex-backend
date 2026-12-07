# Informe v30 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v30 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v29 (109/109 tests; `server.py`
md5 `8cab002e4d83613495d06ec2a63dbd7b`). **Tests 110/110 PASS** (58 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_58`). `server.py` md5
**`4c33a106e99f3067f4372ad4a8523c72`** (sha256 `9d5d79d3…`);
`VERSION` = `dexter-clon-backend-v30`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v29
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v30/informe-sesion-v30.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, sexta vez
  consecutiva** ((a) [201,436, 202,436] s / (b) [205,137, 206,137] s);
  gap 17,980/18,740 s — el (a) es el segundo más cercano al umbral
  de la serie de 39 sesiones (0,480 s por encima); clasificación v19
  confirmada; **`device_id` CAMBIA a `6ef83b0d…`** (primer cambio
  desde v24; coincide con el reinicio del servicio que interrumpió
  el primer intento de la pasada (a); causa NO VERIFICADA). Propuesta:
  mantener DUR=195 en v31.
- **Bloque 2 — feed R2 + Clerk, decimocuarta ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v30/informe-feed-clerk-v30.md`.
  **Hallazgo: LM de K01 y K02 pasan a generaciones nuevas**
  (K01 13:47:07 GMT, SJC — cuarta LM distinta en cuatro ventanas;
  K02 18:15:33 GMT, MIA, EXPIRED) por oscilación de generaciones en caché del edge — cuerpos
  byte-idénticos, no es un cambio del backend; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v29. JWKS 15ª ventana sin rotación.
  Comparación con el clon hecha en primer plano (lección v27 aplicada;
  sin incidencia `head -5` esta vez).
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v30.md` y
  `k07-efimero-v30.md`; `VERSION` v30; nuevo `test_58`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v30: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v29 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v29, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (175,7 ms (a) / 133,3 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (283,6 ms (a) / 381,9 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V29/V29b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon salvo mis 6 sondas
  post-sesión en (b)). B265–B268 re-verificados por sonda: 404 NestJS exacto, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24/v25/v26/v27/v28/v29. Sondas (a): 12/12 con los valores de v29. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+10,437 s (a) /
  +6,531 s (b)** — la (b) es el nuevo mínimo de la serie (antes
  6,83 s). 2ª consulta: **+28,417 s (a) / +25,271 s (b)** — la (b)
  queda 0,069 s por debajo del extremo inferior de la banda
  25,34–30,00 s (observación de jitter, no criterio).
- Gap 1ª→2ª manifiesto: **17,980 s (a) / 18,740 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (39 sesiones) sigue siendo 17,539 s (v24a);
  el gap (a) es el segundo más cercano al umbral (0,480 s por
  encima).
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4
  (un conteo por regex de ocurrencias da 5 porque una línea
  contiene `Y1` dos veces — el valor de referencia es el `grep -c`).
  Escaneo en memoria de los ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS
  por sexta vez consecutiva (v25, v26, v27, v28, v29, v30).** Método fin.txt −
  último POST (intervalo de 1 s por precisión de segundo): **(a)
  [201,436, 202,436] s; (b) [205,137, 206,137] s.** Ancla proxy:
  [201,264, 202,264] / [205,007, 206,007] s; mismo veredicto.
  Última línea Chromium: +198,492 s (a) / +201,952 s (b) tras el
  último POST. **Invariante que SÍ se mantiene:** cero peticiones
  tras el último POST durante toda la ventana de observación de
  195 s en ambas pasadas, Electron vivo en los 14 muestreos.
  fin − proxy_start [212,318, 213,318] s (a) / [212,438, 213,438] s (b), o sea silencio ≈
  DUR + 17 − t_últimoPOST. **Propuesta: mantener DUR=195 en v31**
  (cubre el peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` CAMBIA a `6ef83b0d…`** en ambas
  pasadas — primer cambio desde v24 (el `81763e0a…` se mantuvo 12
  pasadas consecutivas, v24a–v29b). El cambio coincide con el
  reinicio del servicio de las ~18:01 UTC que interrumpió el
  primer intento de la pasada (a): el userData del intento
  interrumpido (creado antes del reinicio) aún llevaba
  `81763e0a…`, y los dos userData frescos creados después del
  reinicio llevan `6ef83b0d…`. **Dónde vive el id (nuevo en v30):**
  Local Storage del renderer, clave `dexter.access.unlocked`,
  origen `http://127.0.0.1:17872`. Causa del cambio sigue NO
  VERIFICADA. `install_id` == `device_id` en cada sesión.
- **Incidencia de harness (v30): reinicio del servicio.** El primer
  intento de la pasada (a) murió a las ~18:01 UTC (SIGTERM al clon
  PID 25750 y al script de sesión en t+145 s, sin `fin.txt`).
  Preservado como evidencia (`logs/V30-passthrough-int1/` +
  `logs/clon-sesion-v30-int1.log`); la pasada se repitió entera
  desde cero (sondas repetidas, DB limpiada). Sus datos parciales
  estaban en rango (gap 18,729 s; `ui-updates` 192,3 ms;
  `access/status` 155,6 ms; OPTIONS 3,2 ms; 0 auto-blur).
- Outliers: ninguno salvo los dos de jitter anotados en §3.5 de la
  sesión (1ª absoluta (b) +6,531 s, nuevo mínimo; 2ª absoluta (b)
  +25,271 s, 0,069 s bajo la banda) — ninguno es el criterio de
  reapertura. OPTIONS 3,4/2,3 ms en rango (serie 1,6–7,3 ms);
  `ui-updates` 283,6/381,9 ms y `access/status` 175,7/133,3 ms en rango.
- Limpieza: clones parados por PID exacto (1837 (a), 2774 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v29/` intacta (0 ficheros modificados desde el inicio de
  v30); puertos 18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe presente; intervalos
  de silencio, gaps, shas de los 404 y `device_id` truncado
  presentes en el informe; `server.py` md5 intacto antes del
  parche v30.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, decimocuarta ventana: sin cambios reales

- Ventana v30: 2026-12-06, 18:15:31–18:15:50 UTC (decimocuarta del feed
  3.5.4; decimotercera de K03/K07/K08/K09). **11/11 sondas sin cambios
  de cuerpo.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM; `latest-mac.yml` 200, 864 B, sha
  `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha `8015aa08…` (=
  `datos/manifest-envelope.json`, 3.3.7); `latest-linux.yml` 404,
  27.150 B, sha `62c1c0b2…`; HEAD instalador 3.5.4 200,
  `Content-Length: 115048880`, mismo ETag/LM. No hay 3.5.5 ni
  ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v29: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**15ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25, v26, v27, v28, v29, v30). K02 environment 200, 9.510 B
  crudo, sha `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`,
  misma `Location`.
- **Hallazgo (no es un cambio del backend): LM de K01 y K02 pasan
  a generaciones nuevas** — K01 a `13:47:07 GMT` (PoP SJC,
  `CF-Cache-Status: HIT`) frente a 14:31:04 GMT (ORD) en v29:
  **cuarta LM distinta en cuatro ventanas** (ni la de v27 16:05:06
  GMT DFW ni la antigua de v25/v28 11:48:28 GMT ATL); K02 a
  `18:15:33 GMT` (PoP MIA, `CF-Cache-Status: EXPIRED`) frente a 17:35:23 GMT (ATL)
  en v29. Cuerpos byte-idénticos. Es la oscilación de
  generaciones documentada en v25: el LM NO es un observable
  estable. Fijado en `k07-efimero-v30.md`.
- **K07 `/v1/client` solo cambia el id de cliente anónimo
  efímero + timestamps.** Cuerpo 300 B, sha crudo `0cfd826f…`;
  diff solo `response.id` (`client_3N6rnlyG…` → `client_3N6wgglR…`)
  y `created_at` / `updated_at` (`1796578526038` →
  `1796580937188`). Normalizando id y timestamps,
  **byte-idéntico a v29**. Sin cookie de sesión, Clerk crea un
  cliente efímero por petición. Fijado en `k07-efimero-v30.md`.
- Comparación con el clon v29 (puerto 18097, arrancado **en primer
  plano de `muse.exec`**, python PID 3859, parado por PID exacto
  — lección v27 aplicada; sin `head` en el pipe — lección v29):
  **las 16 rutas byte-idénticas a la ventana v29** (mismos status,
  bytes y sha256); las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk divergen
  como en v17 §3 (host distinto) y **la forma no cambió en nada**:
  sin clave 401 38 B `MISSING_API_KEY` (sha `d0161c4b…`); con clave
  404 NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v29. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar; **conteo de líneas
  preservado en los 6 ficheros**, 0 truncados — lección v25
  aplicada: solo regex anclada a `report/v4?s=`); 0 claves
  `pk_live`/`sk_live` en cuerpos guardados (solo el literal
  `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v30/`; `resultados-v30.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); K07 normalizado byte-idéntico (verificado por
  comparación JSON normalizada); `server.py` md5 intacto antes
  del parche v30; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v30: bloqueado, sin intento** (mismo que v18–v29).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v30.py` (reproducible; backups `.v29` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v30.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, sexta vez
  consecutiva; gap 17,980/18,740 s; `device_id` CAMBIA a
  `6ef83b0d…` tras el reinicio del servicio; incidencia del
  reinicio) y `k07-efimero-v30.md` (K07 `/v1/client` solo id
  efímero + timestamps, normalizado byte-idéntico; LM K01
  13:47:07 GMT (SJC) y K02 18:15:33 GMT (MIA, EXPIRED) — nuevas
  generaciones, cuarta LM distinta en cuatro ventanas para K01;
  JWKS 15ª ventana sin rotación; comparación clon en primer plano,
  sin incidencia `head -5`).
- **P3 — server.py**: `VERSION` v29 → v30; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25 + v26 + v27 + v28 + v29 + v30).
  **Sin cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
  Incidencia del parche: ninguna (ejecución limpia a la primera).
- **P4 — tests**: **nuevo `test_58`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56` y `test_57` actualizados a la cabecera v30
  (misma pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v30 + párrafo v30 (tests 110).

## 5. Cambios en v30 (ficheros)

- `server.py` (md5 `4c33a106…`, sha256 `9d5d79d3…`): `VERSION`
  v30; comentario del gate; docstring sin cambios.
- `silencio-189-v30.md`: nuevo.
- `k07-efimero-v30.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_58`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56` y `test_57` actualizados a la cabecera v30.
- `tests/RESULTADOS.md`: regenerado (110/110).
- `README.md`: título v30, párrafo v30, tests 110.
- Copias de seguridad: `server.py.v29`,
  `tests/test_server.py.v29`, `README.md.v29`.
- Nuevos informes: `informe-v30.md` (este),
  `cliente-local/sesion-v30/informe-sesion-v30.md`,
  `feed-clerk-v30/informe-feed-clerk-v30.md`,
  `aplicar-parche-v30.py`, `ENTRADA-v31.md`,
  `replay-v11/resultados-replay-v30.json`,
  `tools/gen-package-v30.py`, `tools/package-v30.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**110/110 PASS** (`python3 tests/run_tests.py`, 58 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**110/110 directa, sin fallos**. `test_58` nuevo en verde a la
primera.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v29.json` verificada intacta antes de
re-ejecutar, md5 `a0ed97c0…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v29 en `resultados-replay-v29.json` (md5 `a0ed97c0…`), copia v30 en
`resultados-replay-v30.json` (md5 `5383764a…`). `server.py`
sha256 del replay: `9d5d79d3…` (= el entregado).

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
  v23/v24/v25/v26/v27/v28/v29/v30 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (decimocuarta ventana 18:15 UTC).
- **Matiz nuevo de v30**: el LM de K01 **y** de K02 pasan a
  generaciones nuevas (K01 13:47:07 GMT SJC, K02 18:15:33 GMT MIA,
  EXPIRED) — cuarta LM distinta en cuatro ventanas para K01 — con los
  cuerpos byte-idénticos. En ventanas futuras seguir anotando LM
  + PoP sin alarmarse por retrocesos, avances ni cambios de PoP.
- **Aviso de v30**: el gap (a) (17,980 s) es el segundo más cercano
  al umbral de 17,5 s de toda la serie (0,480 s por encima); el
  mínimo de la serie sigue 17,539 s (v24a) — vigilar en v31; si un
  gap cae < 17,5 s se reabre la clasificación v19. **Y el
  `device_id` cambió a `6ef83b0d…`**: vigilar en v31 si se mantiene
  (3ª/4ª pasada) o cambia de nuevo; la causa sigue NO VERIFICADA
  (pista nueva: coincide con el reinicio del servicio de las
  ~18:01 UTC).
- Resto de la lista acumulada (véase ENTRADA-v31.md §5): 429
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

1. **Reinicio del servicio (~18:01 UTC)**: mató el primer intento
   de la pasada (a) en t+145 s (SIGTERM al clon PID 25750 y al
   script de sesión; sin `fin.txt`). La pasada se repitió entera
   desde cero con datos completos y en rango. El intento quedó
   preservado como evidencia (`V30-passthrough-int1` +
   `clon-sesion-v30-int1.log`). **Lección v30**: si un reinicio
   mata una sesión a mitad de ventana, preservar el intento y
   repetir la pasada entera (sondas incluidas, DB limpiada).
2. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los dos bloques; el informe de sesión no
   contiene el valor de la clave, verificado por el trabajador;
   el informe de feed no contiene valores NEL sin redactar,
   verificado por el coordinador). Matiz: un conteo por regex de
   ocurrencias de `Y1` da 5 frente al `grep -c` = 4 (una línea
   contiene `Y1` dos veces) — el valor de referencia sigue siendo
   el `grep -c`.
3. Parche: ejecución limpia a la primera (sin la incidencia del
   `replace` del comentario del gate de v29).
