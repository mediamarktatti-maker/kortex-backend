# Informe v27 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v27 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v26 (106/106 tests; `server.py`
md5 `f61b4a8c…`). **Tests 107/107 PASS** (55 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_55`). `server.py` md5
**`e23fc2de02e9ad4175321fa67162c689`** (sha256 `915e3c0e…`);
`VERSION` = `dexter-clon-backend-v27`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24/v25/v26, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v26
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v27/informe-sesion-v27.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, tercera vez
  consecutiva** ((a) [202,983, 203,983] s / (b) [203,420, 204,420] s);
  gap 18,265/18,870 s — clasificación v19 confirmada; `device_id`
  estable en `81763e0a…` (7ª/8ª pasada consecutiva). Propuesta:
  mantener DUR=195 en v28.
- **Bloque 2 — feed R2 + Clerk, undécima ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v27/informe-feed-clerk-v27.md`.
  **Hallazgo: LM de K01 retrocede** (16:05:06 GMT, DFW) por
  oscilación de generaciones en caché del edge — cuerpo
  byte-idéntico, no es un cambio del backend; K02 fresca 17:11:29
  GMT (EWR). K07 `/v1/client` solo cambia el id de cliente
  anónimo efímero + timestamps — normalizado, byte-idéntico a
  v26. JWKS 12ª ventana sin rotación.
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v27.md` y
  `k07-efimero-v27.md`; `VERSION` v27; nuevo `test_55`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v27: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v26 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v26, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (144,4 ms (a) / 124,1 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (252,3 ms (a) / 200,5 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V26/V26b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon salvo mis 6 sondas
  post-sesión en (b)). B265–B268 re-verificados por sonda: 404 NestJS exacto, shas idénticos a v20/v21/v22/v23/v24/v25/v26 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24/v25/v26. Sondas (a): 12/12 con los valores de v26. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+9,221 s (a) /
  +8,109 s (b)**. 2ª consulta: **+27,486 s (a) / +26,979 s (b)**.
- Gap 1ª→2ª manifiesto: **18,265 s (a) / 18,870 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (33 sesiones) sigue siendo 17,539 s (v24a);
  los gaps de v27 quedan 0,8–1,4 s por encima del umbral.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4.
  Escaneo en memoria de los ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS
  por tercera vez consecutiva (v25, v26, v27).** Método fin.txt −
  último POST (intervalo de 1 s por precisión de segundo): **(a)
  [202,983, 203,983] s; (b) [203,420, 204,420] s.** Ancla proxy:
  [202,842, 203,842] / [203,299, 204,299] s; mismo veredicto.
  Última línea Chromium: +200,001 s (a) / +201,243 s (b) tras el
  último POST. **Invariante que SÍ se mantiene:** cero peticiones
  tras el último POST durante toda la ventana de observación de
  195 s en ambas pasadas, Electron vivo en los 14 muestreos.
  fin − proxy_start 212,92 s (a) / 212,15 s (b), o sea silencio ≈
  DUR + 17 − t_últimoPOST. **Propuesta: mantener DUR=195 en v28**
  (cubre el peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` estable en `81763e0a…`** en ambas
  pasadas — séptima y octava consecutiva (v24a, v24b, v25a, v25b,
  v26a, v26b, v27a, v27b); el anterior `07d4b22b…` no vuelve. Causa del cambio
  (v24) sigue NO VERIFICADA. `install_id` == `device_id` en cada sesión.
- Outliers: ninguno. OPTIONS 2,8/2,5 ms en rango (serie 1,6–7,3 ms);
  `ui-updates` 252,3/200,5 ms y `access/status` 144,4/124,1 ms en rango.
- Limpieza: clones parados por PID exacto (14777 (a), 15639 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v26/` intacta (0 ficheros modificados); puertos
  18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe presente; intervalos
  de silencio, gaps, shas de los 404 y `device_id` truncado
  presentes en el informe; `server.py` md5 intacto antes del
  parche v27.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, undécima ventana: sin cambios reales

- Ventana v27: 2026-12-06, 17:11:20–17:11:35 UTC (undécima del feed
  3.5.4; décima de K03/K07/K08/K09). **11/11 sondas sin cambios
  de cuerpo.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM; `latest-mac.yml` 200, 864 B, sha
  `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha `8015aa08…` (=
  `datos/manifest-envelope.json`, 3.3.7); `latest-linux.yml` 404,
  27.150 B, sha `62c1c0b2…`; HEAD instalador 3.5.4 200,
  `Content-Length: 115048880`, mismo ETag/LM. No hay 3.5.5 ni
  ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v26: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**12ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25, v26, v27). K02 environment 200, 9.510 B
  crudo, sha `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`,
  misma `Location`.
- **Hallazgo (no es un cambio del backend): LM de K01 retrocede**
  a `16:05:06 GMT` (PoP DFW, `CF-Cache-Status: HIT`) frente a
  16:53:06 GMT (IAD) en v26 — otra generación en caché del edge,
  cuerpo byte-idéntico. K02 fresca: LM `17:11:29 GMT`, PoP EWR,
  `CF-Cache-Status: EXPIRED`. Fijado en `k07-efimero-v27.md`.
- **K07 `/v1/client` solo cambia el id de cliente anónimo
  efímero + timestamps.** Cuerpo 300 B, sha crudo `dd9c40f2…`;
  diff solo `response.id` (`client_3N6jPb70…` → `client_3N6ot…`)
  y `created_at` / `updated_at` (`1796574387619` →
  `1796577092261`). Normalizando id y timestamps,
  **byte-idéntico a v26**. Sin cookie de sesión, Clerk crea un
  cliente efímero por petición. Fijado en `k07-efimero-v27.md`.
- Comparación con el clon v26 (puerto 18097, parado por PID
  exacto del python 16598): las 16 rutas byte-idénticas a la
  ventana v26; las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk divergen
  como en v17 §3 (host distinto) y **la forma no cambió en nada**:
  sin clave 401 38 B `MISSING_API_KEY` (sha `d0161c4b…`); con clave
  404 NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v26. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
- Lección de harness: el arranque del clon de comparación con
  `&` dejó el `clon.pid` en el shell envoltorio (16596), no en el
  python (16598); en v28 arrancar en primer plano de `muse.exec`.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar; **conteo de líneas
  preservado en los 11 ficheros**, 0 truncados — lección v25
  aplicada: solo regex anclada a `report/v4?s=`); 0 claves
  `pk_live`/`sk_live` en cuerpos guardados (solo el literal
  `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v27/`; `resultados-v27.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); `server.py` md5 intacto antes del parche v27;
  puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v27: bloqueado, sin intento** (mismo que v18–v26).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v27.py` (reproducible; backups `.v26` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v27.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, tercera vez
  consecutiva; gap 18,265/18,870 s; `device_id` estable en
  `81763e0a…`) y `k07-efimero-v27.md` (K07 solo id efímero +
  timestamps, normalizado byte-idéntico; LM de K01 retrocede a
  16:05:06 GMT (DFW) por oscilación de caché, K02 fresca 17:11:29
  GMT (EWR); JWKS 12ª ventana sin rotación; lección de arranque
  del clon de comparación).
- **P3 — server.py**: `VERSION` v26 → v27; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25 + v26 + v27).
  **Sin cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_55`**; `test_49`, `test_50`,
  `test_51`, `test_52`, `test_53` y `test_54` actualizados a la
  cabecera v27 (misma pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v27 + párrafo v27 (tests 107).

## 5. Cambios en v27 (ficheros)

- `server.py` (md5 `e23fc2de…`, sha256 `915e3c0e…`): `VERSION`
  v27; comentario del gate; docstring sin cambios.
- `silencio-189-v27.md`: nuevo.
- `k07-efimero-v27.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_55`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53` y `test_54`
  actualizados a la cabecera v27.
- `tests/RESULTADOS.md`: regenerado (107/107).
- `README.md`: título v27, párrafo v27, tests 107.
- Copias de seguridad: `server.py.v26`,
  `tests/test_server.py.v26`, `README.md.v26`.
- Nuevos informes: `informe-v27.md` (este),
  `cliente-local/sesion-v27/informe-sesion-v27.md`,
  `feed-clerk-v27/informe-feed-clerk-v27.md`,
  `aplicar-parche-v27.py`, `ENTRADA-v28.md`,
  `replay-v11/resultados-replay-v27.json`,
  `tools/gen-package-v27.py`, `tools/package-v27.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**107/107 PASS** (`python3 tests/run_tests.py`, 55 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**107/107 directa, sin fallos**. `test_55` nuevo en verde a la
primera.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v26.json` verificada intacta antes de
re-ejecutar, md5 `ae1d8e9c…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24/v25/v26. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v26 en `resultados-replay-v26.json` (md5 `ae1d8e9c…`), copia v27 en
`resultados-replay-v27.json` (md5 `fab21ed5…`). `server.py`
sha256 del replay: `915e3c0e…` (= el entregado).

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
  v23/v24/v25/v26/v27 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (undécima ventana 17:11 UTC).
- **Matiz nuevo de v27**: el LM de K01 **retrocede** (16:05:06 GMT,
  DFW) frente a v26 (16:53:06 GMT, IAD) con el cuerpo
  byte-idéntico — otra generación en caché del edge; en ventanas
  futuras seguir anotando LM + PoP sin alarmarse por retrocesos.
- **Aviso de v27**: los gaps (18,265/18,870 s) quedan 0,8–1,4 s
  por encima del umbral de 17,5 s; el mínimo de la serie sigue
  17,539 s (v24a) — vigilar en v28; si un gap cae < 17,5 s se
  reabre la clasificación v19.
- Resto de la lista acumulada (véase ENTRADA-v28.md §5): 429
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

1. Ningún valor de secreto/token/key apareció en ninguna salida
   de herramienta de esta versión (verificación con `grep -c` y
   `cut` parcial en los dos bloques; el informe de sesión no
   contiene el valor de la clave, verificado por el trabajador;
   el informe de feed no contiene valores NEL sin redactar,
   verificado por el coordinador).
2. El arranque del clon de comparación (18097) con `&` dentro de
   un `muse.exec` guardó el `clon.pid` en el shell envoltorio
   (16596), no en el python (16598); el servidor se paró por el
   PID exacto del python y la comparación se ejecutó completa
   (16/16). Lección: lanzar el clon de comparación en primer
   plano de `muse.exec` (como las sesiones).
