# Informe v32 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v32 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v31 (111/111 tests; `server.py`
md5 `eb44f921c5f08d53abfd927b08ebbecb`). **Tests 112/112 PASS** (60 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_60`). `server.py` md5
**`64de57e8b142993f794fe927949bb63f`** (sha256 `476e8530…`);
`VERSION` = `dexter-clon-backend-v32`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v31
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v32/informe-sesion-v32.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, octava vez
  consecutiva** ((a) [203,034, 204,034] s / (b) [202,843, 203,843] s);
  gap 18,665/17,627 s — el (b) es el segundo más bajo de la serie de
  43 sesiones, a solo 0,127 s del umbral (mínimo de la serie sigue
  17,539 s de v24a); clasificación v19 confirmada; **`device_id` SE
  MANTIENE en `6ef83b0d…`** (6ª/7ª pasada consecutiva); causa del
  cambio de v30 sigue NO VERIFICADA. **Sin incidencia de harness:
  la lección v31 se aplicó** (el cambio de `app-update.yml` a
  `.../prod` se hizo ANTES de la primera pasada; la pasada (a) fue
  válida al primer intento). Observación: `access/status` (b)
  318,9 ms, nuevo máximo de la serie (sin desviación de
  comportamiento). Propuesta: mantener DUR=195 en v33.
- **Bloque 2 — feed R2 + Clerk, decimosexta ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v32/informe-feed-clerk-v32.md`.
  **Hallazgo: LM de K01 RETROCEDE a una sexta generación distinta**
  (16:25:11 GMT, DEN — v31: 18:39:38 GMT, LAX); K02 pasa a una
  generación nueva (19:02:08 GMT, ATL — v31: 18:15:33 GMT, MIA).
  Cuerpos byte-idénticos, no es un cambio del backend; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v31. JWKS 17ª ventana sin rotación.
  Comparación con el clon sin incidencia (a la primera).
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v32.md` y
  `k07-efimero-v32.md`; `VERSION` v32; nuevo `test_60`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`. Incidencia de
  herramienta: la primera ejecución del generador del parche falló
  en el regex del docstring (el shebang precede al docstring);
  corregido y regenerado limpio (ver §9).
- **Docker**: sigue BLOQUEADO (no re-probado en v32: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v31 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v31, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (159,8 ms (a) / 318,9 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (302,4 ms (a) / 236,2 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V31/V31b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon salvo mis 6 sondas
  post-sesión en (b)). B265–B268 re-verificados por sonda: 404 NestJS exacto, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24/v25/v26/v27/v28/v29/v30/v31. Sondas (a): 12/12 con los valores de v31. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+8,606 s (a) /
  +9,049 s (b)**. 2ª consulta: **+27,271 s (a) / +26,676 s (b)** —
  ambas dentro de la banda 25,34–30,00 s.
- Gap 1ª→2ª manifiesto: **18,665 s (a) / 17,627 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (43 sesiones) sigue siendo 17,539 s (v24a);
  el gap (b) es el segundo más bajo de la serie, a 0,127 s del
  umbral — vigilar en v33.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4
  (un conteo por regex de ocurrencias da 5 porque una línea
  contiene `Y1` dos veces — el valor de referencia es el `grep -c`).
  Escaneo en memoria de los ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS
  por octava vez consecutiva (v25, v26, v27, v28, v29, v30, v31, v32).** Método fin.txt −
  último POST (intervalo de 1 s por precisión de segundo): **(a)
  [203,034, 204,034] s; (b) [202,843, 203,843] s.** Ancla proxy:
  [202,879, 203,879] / [202,529, 203,529] s; mismo veredicto.
  Última línea Chromium: +200,330 s (a) / +199,804 s (b) tras el
  último POST. **Invariante que SÍ se mantiene:** cero peticiones
  tras el último POST durante toda la ventana de observación de
  195 s en ambas pasadas, Electron vivo en los 14 muestreos.
  fin − proxy_start [212,400, 213,400] s (a) / [212,381, 213,381] s (b), o sea silencio ≈
  DUR + 17,4 − t_últimoPOST. **Propuesta: mantener DUR=195 en v33**
  (cubre el peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` SE MANTIENE en `6ef83b0d…`** en ambas
  pasadas — sexta y séptima pasada consecutiva con ese id (v30a, v30b,
  intento v31-updater, v31a, v31b, v32a, v32b). Verificado también en el
  leveldb del userData previo de cada pasada. Causa del cambio
  de v30 sigue NO VERIFICADA (en v32 no hubo reinicio del servicio
  y el id se mantuvo). `install_id` == `device_id` en cada sesión.
- **Sin incidencia de harness en v32.** Lección v31 aplicada: el
  cambio de `app-update.yml` a `.../prod` se hizo inmediatamente
  después de copiar `packed/`, antes de arrancar el clon y antes
  de la primera sonda; la pasada (a) fue válida al primer intento
  (canal `prod`, `reason: 'main_mismatch'`). Matiz cosmético: los
  scripts copiados de v31 por `sed` conservaban el texto `clon v30`
  en las líneas `say` de los `run-sesion-v32*.sh` y en la cabecera
  de `probes-autoblur-v32b.py` (el clon es v31); corregido a
  `clon v31` tras las sesiones para que la copia a v33 herede el
  texto correcto. Los `run.log` ya escritos conservan el texto
  viejo; sin efecto en los resultados.
- Outliers: `access/status` (b) **318,9 ms, nuevo máximo de la
  serie** (anterior 238,8 ms) — un solo dato de latencia, sin
  desviación de comportamiento (mismo status, mismo cuerpo 48 B,
  mismo patrón); se anota como observación, no como regresión.
  OPTIONS 2,0/5,5 ms en rango (serie 1,6–7,3 ms);
  `ui-updates` 302,4/236,2 ms y `access/status` (a) 159,8 ms en rango.
- Limpieza: clones parados por PID exacto (10366 (a), 11299 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v31/` intacta (0 ficheros modificados desde el inicio de
  v32); puertos 18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe presente; intervalos
  de silencio, gaps, shas de los 404 y `device_id` truncado
  presentes en el informe; `server.py` md5 intacto antes del
  parche v32.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, decimosexta ventana: sin cambios reales

- Ventana v32: 2026-12-06, 19:01:59–19:02:15 UTC (decimosexta del feed
  3.5.4; decimoquinta de K03/K07/K08/K09). **11/11 sondas sin cambios
  de cuerpo.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM; `latest-mac.yml` 200, 864 B, sha
  `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha `8015aa08…` (=
  `datos/manifest-envelope.json`, 3.3.7); `latest-linux.yml` 404,
  27.150 B, sha `62c1c0b2…`; HEAD instalador 3.5.4 200,
  `Content-Length: 115048880`, mismo ETag/LM. No hay 3.5.5 ni
  ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v31: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**17ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25, v26, v27, v28, v29, v30, v31, v32). K02 environment 200, 9.510 B
  crudo, sha `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`,
  misma `Location`.
- **Hallazgo (no es un cambio del backend): LM de K01 RETROCEDE a
  una sexta generación distinta** — K01 a `16:25:11 GMT` (PoP DEN,
  `CF-Cache-Status: HIT`) frente a 18:39:38 GMT (LAX) en v31:
  **sexta LM distinta en seis ventanas, y retrocede en el tiempo**;
  K02 pasa a una generación nueva (`19:02:08 GMT`, ATL, HIT) frente
  a 18:15:33 GMT (MIA) en v31. Cuerpos byte-idénticos. Es la
  oscilación de generaciones documentada en v25: el LM NO es un
  observable estable. Fijado en `k07-efimero-v32.md`.
- **K07 `/v1/client` solo cambia el id de cliente anónimo
  efímero + timestamps.** Cuerpo 300 B, sha crudo `d1fada21…`;
  diff solo `response.id` (`client_3N6zcHEq…` → `client_3N72Lq8R…`)
  y `created_at` / `updated_at` (`1796582382718` →
  `1796583731528`). Normalizando id y timestamps,
  **byte-idéntico a v31**. Sin cookie de sesión, Clerk crea un
  cliente efímero por petición. Fijado en `k07-efimero-v32.md`.
- Comparación con el clon v31 (puerto 18097, arrancado **en primer
  plano de `muse.exec`**, python PID 12340, parado por PID exacto
  — lección v27 aplicada; sin `head` en el pipe — lección v29):
  **las 16 rutas byte-idénticas a la ventana v31** (mismos status,
  bytes y sha256); las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk divergen
  como en v17 §3 (host distinto) y **la forma no cambió en nada**:
  sin clave 401 38 B `MISSING_API_KEY` (sha `d0161c4b…`); con clave
  404 NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v31. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
  **Sin incidencia transitoria en v32** (la comparación dio los
  valores correctos a la primera; en v31 la primera ejecución dio
  0/0 B).
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar; **conteo de líneas
  preservado en los 6 ficheros** (34/34/23/35/26/25), 0 truncados — lección v25
  aplicada: solo regex anclada a `report/v4?s=`); 0 claves
  `pk_live`/`sk_live` en cuerpos guardados (solo el literal
  `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v32/`; `resultados-v32.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); K07 normalizado byte-idéntico (verificado por
  comparación JSON normalizada); `server.py` md5 intacto antes
  del parche v32; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v32: bloqueado, sin intento** (mismo que v18–v31).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v32.py` (reproducible; generado por
`tools/gen-parche-v32.py` desde `aplicar-parche-v31.py`; backups `.v31` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v32.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, octava vez
  consecutiva; gap 18,665/17,627 s — el (b) segundo más bajo de la
  serie de 43 sesiones, a 0,127 s del umbral; `device_id` SE
  MANTIENE en `6ef83b0d…`, 6ª/7ª pasada consecutiva; lección v31
  aplicada sin incidencia; `access/status` (b) 318,9 ms, nuevo
  máximo de la serie) y `k07-efimero-v32.md` (K07 `/v1/client`
  solo id efímero + timestamps, normalizado byte-idéntico; LM K01
  16:25:11 GMT (DEN) — sexta generación distinta en seis ventanas,
  RETROCEDE respecto a v31 —, K02 nueva LM 19:02:08 GMT (ATL,
  HIT); JWKS 17ª ventana sin rotación; comparación clon sin
  incidencia, a la primera).
- **P3 — server.py**: `VERSION` v31 → v32; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25 + v26 + v27 + v28 + v29 + v30 + v31 + v32).
  **Sin cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
  Incidencia de herramienta: la primera ejecución del generador
  del parche falló en el regex del docstring del módulo (el
  shebang precede al docstring y el ancla `^"""` no casaba);
  corregido el ancla y regenerado limpio a la primera (ver §9).
  El argumento viejo del gate se extrajo de `server.py` (línea
  v31) y se verificó literalmente presente antes de ejecutar
  (lección v31 aplicada).
- **P4 — tests**: **nuevo `test_60`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56`, `test_57`, `test_58` y `test_59` actualizados a la cabecera v32
  (misma pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v32 + párrafo v32 (tests 112).

## 5. Cambios en v32 (ficheros)

- `server.py` (md5 `64de57e8…`, sha256 `476e8530…`): `VERSION`
  v32; comentario del gate; docstring sin cambios.
- `silencio-189-v32.md`: nuevo.
- `k07-efimero-v32.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_60`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54`,
  `test_55`, `test_56`, `test_57`, `test_58` y `test_59` actualizados a la cabecera v32.
- `tests/RESULTADOS.md`: regenerado (112/112).
- `README.md`: título v32, párrafo v32, tests 112.
- Copias de seguridad: `server.py.v31`,
  `tests/test_server.py.v31`, `README.md.v31`.
- Nuevos informes: `informe-v32.md` (este),
  `cliente-local/sesion-v32/informe-sesion-v32.md`,
  `feed-clerk-v32/informe-feed-clerk-v32.md`,
  `aplicar-parche-v32.py`, `ENTRADA-v33.md`,
  `replay-v11/resultados-replay-v32.json`,
  `tools/gen-package-v32.py`, `tools/package-v32.py`,
  `tools/gen-parche-v32.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**112/112 PASS** (`python3 tests/run_tests.py`, 60 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**112/112 directa, sin fallos**. `test_60` nuevo en verde a la
primera. (La salida muestra un `ConnectionResetError` del
`socketserver` del harness de tests, artefacto conocido sin
efecto en el resultado: 112/112 PASS, 0 FAIL.)

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copias
`resultados-replay-v30.json` y `resultados-replay-v31.json`
verificadas intactas antes de re-ejecutar, md5 `5383764a…` y
`e7f64d5a…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v31 en `resultados-replay-v31.json` (md5 `e7f64d5a…`), copia v32 en
`resultados-replay-v32.json` (md5 `9b7897f4…`). `server.py`
sha256 del replay: `476e8530…` (= el entregado).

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
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (decimosexta ventana 19:02 UTC).
- **Matiz nuevo de v32**: el LM de K01 retrocede a una sexta
  generación distinta en seis ventanas (16:25:11 GMT, DEN) con el
  cuerpo byte-idéntico; K02 pasa a una generación nueva (19:02:08
  GMT, ATL). En ventanas futuras seguir anotando LM + PoP sin
  alarmarse por retrocesos, avances ni cambios de PoP.
- **Aviso de v32**: el gap (b) de v32 (17,627 s) es el segundo más
  bajo de la serie de 43 sesiones, a solo 0,127 s del umbral de
  17,5 s; el mínimo de la serie sigue 17,539 s (v24a) — vigilar
  en v33; si un gap cae < 17,5 s se reabre la clasificación v19.
  **Y el `device_id` se mantiene en `6ef83b0d…` (6ª/7ª pasada
  consecutiva)**: vigilar en v33 si se mantiene (8ª/9ª pasada) o
  cambia de nuevo; la causa del cambio de v30 sigue NO VERIFICADA
  (en v32 no hubo reinicio del servicio y el id se mantuvo).
- Resto de la lista acumulada (véase ENTRADA-v33.md §5): 429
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

1. **Matiz cosmético de harness (§0.2 de la sesión): los scripts
   copiados de v31 por `sed` conservaban el texto `clon v30`.**
   Las líneas `say` de los `run-sesion-v32*.sh` y la cabecera de
   `probes-autoblur-v32b.py` decían `clon v30` cuando el clon es
   v31. Corregido a `clon v31` tras las sesiones para que la copia
   a v33 herede el texto correcto. Los `run.log` ya escritos
   conservan el texto viejo; sin efecto en los resultados.
2. **Incidencia de herramienta (generador del parche):** la
   primera ejecución de `tools/gen-parche-v32.py` falló en el
   regex del docstring del módulo (`^"""` no casa porque el
   shebang `#!/usr/bin/env python3` precede al docstring).
   Corregido el ancla (buscar `"""Parche v31` sin ancla) y
   regenerado limpio a la primera. El parche generado se verificó
   antes de ejecutar (argumento viejo del gate = línea v31,
   literalmente presente en `server.py`; docs embebidos
   byte-idénticos a los ficheros) y se aplicó limpio a la primera
   (RC=0). **Lección v32 (generadores):** al casar el docstring de
   un script con shebang, no anclar a `^` al inicio del fichero.
3. **Observación de latencia (no incidencia):** `access/status`
   (b) 318,9 ms, nuevo máximo de la serie (anterior 238,8 ms) —
   un solo dato, sin desviación de comportamiento.
4. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los dos bloques; el informe de sesión no
   contiene el valor de la clave, verificado por el trabajador;
   el informe de feed no contiene valores NEL sin redactar,
   verificado por el coordinador). Matiz: un conteo por regex de
   ocurrencias de `Y1` da 5 frente al `grep -c` = 4 (una línea
   contiene `Y1` dos veces) — el valor de referencia sigue siendo
   el `grep -c`.

## 10. Integridad de v1–v31 (re-verificada en v32)

Los 31 ZIPs de `~/workspace/your_files/dexter-clon-backend-v*-20261206.zip`
pasan `zipfile.testzip()` en memoria (sin extraer): 31/31 OK.
md5: v31 `c9af5dd6…` (= el registrado en ENTRADA-v31.md), v30
`d3a71a8f…`, v24 `eac05a55…` (= MEMORY.md), v17 `ba9e0d96…` (=
MEMORY.md). Captura-total intacta (no tocada en v32).

## 11. Novedad posterior al cierre de los bloques (20:08 CET, no es parte de v32)

javier se LOGUEÓ en Dexter vía Google en el navegador cloud (él
mismo, con takeover; su contraseña no fue vista por ningún agente).
Cloudflare bloqueó el cloud 1 (Turnstile en bucle, ~9 intentos); el
cloud 2 abrió `accounts.dexterai.org/sign-in` sin bloqueo. El login
web NO loguea la app de escritorio: la sesión vive en ese navegador.
Siguiente paso en marcha (agente con navegador): leer desde ese
navegador las respuestas reales autenticadas (`GET /v1/me`, `POST
/v1/access/status`, templates, `/auto-blur/status`, billing) para el
clon — solo lectura, token nunca fuera del navegador. La captura del
tráfico de la app de escritorio sigue necesitando Tailscale+SSH en
su PC o la app logueada allí. **Efecto en v32: ninguno** (los
bloques 1–2 cerraron 18:50–19:02 UTC, antes del login; el bloque 3
sigue documentado como bloqueado en §3). **Efecto en v33: el bloque
3 tiene por fin una vía concreta** — ver `ENTRADA-v33.md` §3.
