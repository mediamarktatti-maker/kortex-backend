# Informe v28 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v28 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v27 (107/107 tests; `server.py`
md5 `e23fc2de02e9ad4175321fa67162c689`). **Tests 108/108 PASS** (56 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_56`). `server.py` md5
**`ea7591c96a866b6571862b6d7a852556`** (sha256 `5ecc3ca1…`);
`VERSION` = `dexter-clon-backend-v28`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v27
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v28/informe-sesion-v28.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, cuarta vez
  consecutiva** ((a) [203,728, 204,728] s / (b) [203,665, 204,665] s);
  gap 18,346/18,460 s — clasificación v19 confirmada; `device_id`
  estable en `81763e0a…` (9ª/10ª pasada consecutiva). Propuesta:
  mantener DUR=195 en v29.
- **Bloque 2 — feed R2 + Clerk, duodécima ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v28/informe-feed-clerk-v28.md`.
  **Hallazgo: LM de K01 vuelve a la generación antigua**
  (11:48:28 GMT, ATL — la misma LM que la generación antigua de
  v25) por oscilación de generaciones en caché del edge — cuerpo
  byte-idéntico, no es un cambio del backend; K02 misma LM que v27
  (17:11:29 GMT) servida desde otro PoP (EWR → ORD). K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v27. JWKS 13ª ventana sin rotación.
  Comparación con el clon hecha en primer plano (lección v27 aplicada).
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v28.md` y
  `k07-efimero-v28.md`; `VERSION` v28; nuevo `test_56`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v28: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v27 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v27, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (203,3 ms (a) / 141,9 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (185,1 ms (a) / 277,8 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V27/V27b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon salvo mis 6 sondas
  post-sesión en (b)). B265–B268 re-verificados por sonda: 404 NestJS exacto, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24/v25/v26/v27. Sondas (a): 12/12 con los valores de v27. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+8,769 s (a) /
  +8,258 s (b)**. 2ª consulta: **+27,115 s (a) / +26,718 s (b)**.
- Gap 1ª→2ª manifiesto: **18,346 s (a) / 18,460 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (35 sesiones) sigue siendo 17,539 s (v24a);
  los gaps de v28 quedan 0,8–1,0 s por encima del umbral.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4.
  Escaneo en memoria de los ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS
  por cuarta vez consecutiva (v25, v26, v27, v28).** Método fin.txt −
  último POST (intervalo de 1 s por precisión de segundo): **(a)
  [203,728, 204,728] s; (b) [203,665, 204,665] s.** Ancla proxy:
  [203,579, 204,579] / [203,527, 204,527] s; mismo veredicto.
  Última línea Chromium: +200,368 s (a) / +200,613 s (b) tras el
  último POST. **Invariante que SÍ se mantiene:** cero peticiones
  tras el último POST durante toda la ventana de observación de
  195 s en ambas pasadas, Electron vivo en los 14 muestreos.
  fin − proxy_start 212,99 s (a) / 212,53 s (b), o sea silencio ≈
  DUR + 17 − t_últimoPOST. **Propuesta: mantener DUR=195 en v29**
  (cubre el peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` estable en `81763e0a…`** en ambas
  pasadas — novena y décima consecutiva (v24a, v24b, v25a, v25b,
  v26a, v26b, v27a, v27b, v28a, v28b); el anterior `07d4b22b…` no vuelve. Causa del cambio
  (v24) sigue NO VERIFICADA. `install_id` == `device_id` en cada sesión.
- Outliers: ninguno. OPTIONS 4,1/2,2 ms en rango (serie 1,6–7,3 ms);
  `ui-updates` 185,1/277,8 ms y `access/status` 203,3/141,9 ms en rango.
- Limpieza: clones parados por PID exacto (18356 (a), 19294 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v27/` intacta (0 ficheros modificados); puertos
  18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe presente; intervalos
  de silencio, gaps, shas de los 404 y `device_id` truncado
  presentes en el informe; `server.py` md5 intacto antes del
  parche v28.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, duodécima ventana: sin cambios reales

- Ventana v28: 2026-12-06, 17:20:44–17:20:58 UTC (duodécima del feed
  3.5.4; undécima de K03/K07/K08/K09). **11/11 sondas sin cambios
  de cuerpo.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM; `latest-mac.yml` 200, 864 B, sha
  `a7fb4f23…`; manifiesto OTA 200, 65.621 B, sha `8015aa08…` (=
  `datos/manifest-envelope.json`, 3.3.7); `latest-linux.yml` 404,
  27.150 B, sha `62c1c0b2…`; HEAD instalador 3.5.4 200,
  `Content-Length: 115048880`, mismo ETag/LM. No hay 3.5.5 ni
  ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v27: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**13ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25, v26, v27, v28). K02 environment 200, 9.510 B
  crudo, sha `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K08 `/sign-in` 404, 19 B, sha
  `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha `15591e66…`,
  misma `Location`.
- **Hallazgo (no es un cambio del backend): LM de K01 vuelve a la
  generación antigua** a `11:48:28 GMT` (PoP ATL, `CF-Cache-Status:
  HIT`) frente a 16:05:06 GMT (DFW) en v27 — **la misma LM que la
  generación antigua de v25** — otra copia en caché del edge,
  cuerpo byte-idéntico. K02 misma LM que v27: `17:11:29 GMT`,
  PoP ORD (`CF-Cache-Status: HIT`) frente a EWR/EXPIRED en v27:
  la misma generación vista desde otro PoP. Fijado en
  `k07-efimero-v28.md`.
- **K07 `/v1/client` solo cambia el id de cliente anónimo
  efímero + timestamps.** Cuerpo 300 B, sha crudo `8bb3f3b2…`;
  diff solo `response.id` (`client_3N6ot…` → `client_3N6q2Eg7…`)
  y `created_at` / `updated_at` (`1796577092261` →
  `1796577655451`). Normalizando id y timestamps,
  **byte-idéntico a v27**. Sin cookie de sesión, Clerk crea un
  cliente efímero por petición. Fijado en `k07-efimero-v28.md`.
- Comparación con el clon v27 (puerto 18097, arrancado **en primer
  plano de `muse.exec`**, python PID 18991, parado por PID exacto
  — lección v27 aplicada): las 16 rutas byte-idénticas a la
  ventana v27; las 5 rutas de feed + manifiesto sirven cuerpos
  **byte-idénticos** a los reales de hoy. Las rutas Clerk divergen
  como en v17 §3 (host distinto) y **la forma no cambió en nada**:
  sin clave 401 38 B `MISSING_API_KEY` (sha `d0161c4b…`); con clave
  404 NestJS 93 B (JWKS), 86 B (environment), 81 B (client), 79 B
  (`/sign-in`), 87 B (`/oauth/authorize`) — tamaños idénticos a
  v27. `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404
  propia 27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar; **conteo de líneas
  preservado en los 11 ficheros**, 0 truncados — lección v25
  aplicada: solo regex anclada a `report/v4?s=`); 0 claves
  `pk_live`/`sk_live` en cuerpos guardados (solo el literal
  `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v28/`; `resultados-v28.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); K07 normalizado byte-idéntico (verificado por
  comparación JSON normalizada); `server.py` md5 intacto antes
  del parche v28; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v28: bloqueado, sin intento** (mismo que v18–v27).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v28.py` (reproducible; backups `.v27` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v28.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, cuarta vez
  consecutiva; gap 18,346/18,460 s; `device_id` estable en
  `81763e0a…`) y `k07-efimero-v28.md` (K07 `/v1/client` solo id
  efímero + timestamps, normalizado byte-idéntico; LM de K01
  11:48:28 GMT (ATL) — misma generación que v25 —, K02 misma LM
  que v27 17:11:29 GMT (ORD); JWKS 13ª ventana sin rotación;
  comparación clon en primer plano, lección v27 aplicada).
- **P3 — server.py**: `VERSION` v27 → v28; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25 + v26 + v27 + v28).
  **Sin cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_56`**; `test_49`, `test_50`,
  `test_51`, `test_52`, `test_53`, `test_54` y `test_55`
  actualizados a la cabecera v28 (misma pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v28 + párrafo v28 (tests 108).

## 5. Cambios en v28 (ficheros)

- `server.py` (md5 `ea7591c9…`, sha256 `5ecc3ca1…`): `VERSION`
  v28; comentario del gate; docstring sin cambios.
- `silencio-189-v28.md`: nuevo.
- `k07-efimero-v28.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_56`**; `test_49`,
  `test_50`, `test_51`, `test_52`, `test_53`, `test_54` y
  `test_55` actualizados a la cabecera v28.
- `tests/RESULTADOS.md`: regenerado (108/108).
- `README.md`: título v28, párrafo v28, tests 108.
- Copias de seguridad: `server.py.v27`,
  `tests/test_server.py.v27`, `README.md.v27`.
- Nuevos informes: `informe-v28.md` (este),
  `cliente-local/sesion-v28/informe-sesion-v28.md`,
  `feed-clerk-v28/informe-feed-clerk-v28.md`,
  `aplicar-parche-v28.py`, `ENTRADA-v29.md`,
  `replay-v11/resultados-replay-v28.json`,
  `tools/gen-package-v28.py`, `tools/package-v28.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**108/108 PASS** (`python3 tests/run_tests.py`, 56 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**108/108 directa, sin fallos**. `test_56` nuevo en verde a la
primera.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v27.json` verificada intacta antes de
re-ejecutar, md5 `fab21ed5…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24/v25/v26/v27. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v27 en `resultados-replay-v27.json` (md5 `fab21ed5…`), copia v28 en
`resultados-replay-v28.json` (md5 `1770b2b6…`). `server.py`
sha256 del replay: `5ecc3ca1…` (= el entregado).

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
  v23/v24/v25/v26/v27/v28 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (duodécima ventana 17:20 UTC).
- **Matiz nuevo de v28**: el LM de K01 **vuelve a la generación
  antigua** (11:48:28 GMT, ATL) — la misma LM que la generación
  antigua de v25 — con el cuerpo byte-idéntico; K02 mantiene su LM
  (17:11:29 GMT) pero servida desde otro PoP (ORD, HIT) que en v27
  (EWR, EXPIRED). En ventanas futuras seguir anotando LM + PoP sin
  alarmarse por retrocesos ni cambios de PoP.
- **Aviso de v28**: los gaps (18,346/18,460 s) quedan 0,8–1,0 s
  por encima del umbral de 17,5 s; el mínimo de la serie sigue
  17,539 s (v24a) — vigilar en v29; si un gap cae < 17,5 s se
  reabre la clasificación v19.
- Resto de la lista acumulada (véase ENTRADA-v29.md §5): 429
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
2. Ninguna: el clon de comparación (18097) se arrancó en primer
   plano de `muse.exec` como pedía la lección v27 (python PID
   18991, parado por PID exacto); sin incidencias de harness en v28.
