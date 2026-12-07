# Informe v25 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v25 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v24 (104/104 tests; `server.py`
md5 `32363b81…`). **Tests 105/105 PASS** (53 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_53`). `server.py` md5
**`4a84a1497d29ea632bdb671b57c3d8ea`** (sha256 `17f807fc…`);
`VERSION` = `dexter-clon-backend-v25`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23/v24, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v24
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v25/informe-sesion-v25.md`
  (683 líneas). **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS,
  primera vez desde v22** ([204,192, 205,192] s (a) / [203,307,
  204,307] s (b)); gap 18,635/17,850 s — clasificación v19
  confirmada; `device_id` estable en `81763e0a…` (3ª/4ª pasada
  consecutiva). Propuesta: mantener DUR=195 en v26.
- **Bloque 2 — feed R2 + Clerk, novena ventana: SIN CAMBIOS.**
  11/11 sondas sin cambios. Informe en
  `feed-clerk-v25/informe-feed-clerk-v25.md` (354 líneas).
  **Hallazgo: el `Last-Modified` de K01/K02 NO es un observable
  estable** — varias generaciones en caché a la vez, una por PoP;
  cuerpos byte-idénticos.
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v25.md` y
  `lm-k01-k02-v25.md`; `VERSION` v25; nuevo `test_53`. **Sin cambio
  de comportamiento del servidor**: router sigue 305/305, estado
  305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v25: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v24 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v24, 195 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (151,3 ms (a) / 115,5 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (659,2 ms (a) / 202,2 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff ordenado (a) vs (b) 0 líneas; vs V24/V24b solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon). B265–B268
  re-verificados por sonda: 404 NestJS exacto, shas idénticos a
  v20/v21/v22/v23/v24 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
  sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23/
  v24. Sondas (a): 12/12 con los valores de v24. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+7,597 s (a) /
  +8,467 s (b)**. 2ª consulta: **+26,232 s (a) / +26,317 s (b)**.
- Gap 1ª→2ª manifiesto: **18,635 s (a) / 17,850 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. El
  mínimo de la serie (29 sesiones) sigue siendo 17,539 s (v24a);
  el gap (b) de v25 (17,850 s) es el **segundo valor más bajo** —
  vigilar en v26.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. `grep -c Y1` en main.js = 4.
  Escaneo en memoria de 193 ficheros fuera de `packed/`: 0
  contienen el valor; el informe tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=195 — ESTABLECIDO EN AMBAS PASADAS.**
  Método fin.txt − último POST (intervalo de 1 s por precisión de
  segundo): **(a) [204,192, 205,192] s; (b) [203,307, 204,307] s.**
  Ancla proxy: [204,044, 205,044] / [203,197, 204,197] s; mismo
  veredicto. Última línea Chromium: +200,818 s (a) / +200,233 s (b)
  tras el último POST. **Invariante que SÍ se mantiene:** cero
  peticiones tras el último POST durante toda la ventana de
  observación de 195 s en ambas pasadas, Electron vivo en los 14
  muestreos. Primera vez desde v22 que el literal se establece en
  las dos pasadas (v23: ninguna; v24: solo (b)). Con DUR=195 el
  bucle llega a t+205 (14 muestreos, no 13); fin−proxy_start
  213,05 s (a) / 212,39 s (b), o sea silencio ≈ DUR + 18 −
  t_últimoPOST. **Propuesta: mantener DUR=195 en v26** (cubre el
  peor jitter observado con ~10 s de margen).
- **`device_id`/`install_id` estable en `81763e0a…`** en ambas
  pasadas — tercera y cuarta consecutiva (v24a, v24b, v25a, v25b);
  el anterior `07d4b22b…` no vuelve. Causa del cambio (v24) sigue
  NO VERIFICADA. `install_id` == `device_id` en cada sesión.
- Outliers (no regresiones): `ui-updates` (a) 659,2 ms — nuevo
  máximo de la serie (anterior 403,7 ms, V4); una sola petición,
  sin error ni reintento. (b) 202,2 ms en rango. OPTIONS 3,7/3,9 ms
  en rango.
- Limpieza: clones parados por PID exacto (7597 (a), 8599 (b));
  ningún `pkill -f`; `app-update.yml` restaurado (diff limpio);
  `sesion-v24/` intacta (0 ficheros modificados); puertos
  18084/18087 libres; nada en /tmp.
- **Verificado por el coordinador**: informe de 683 líneas
  presente; intervalos de silencio, gaps, shas de los 404 y
  `device_id` truncado presentes en el informe; `server.py` md5
  intacto antes del parche v25.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, novena ventana: sin cambios

- Ventana v25: 2026-12-06, 16:26:16–16:26:31 UTC (novena del feed
  3.5.4; octava de K03/K07/K08/K09). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico;
  `latest-mac.yml` 200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200,
  65.621 B, sha `8015aa08…` (= `datos/manifest-envelope.json`,
  3.3.7); `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v24: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**10ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24, v25). K02 environment 200, 9.510 B crudo, sha
  `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K07 `/v1/client` 200, 300 B, sha
  `0970acc9…` — normalizado, byte-idéntico; K08 `/sign-in` 404,
  19 B, sha `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha
  `15591e66…`, misma `Location`.
- **Hallazgo (no es un cambio de cuerpo): el `Last-Modified` de
  K01/K02 NO es un observable estable.** Dos pasadas con ~70 s de
  diferencia sirvieron copias distintas, cuerpo idéntico en todos
  los casos: K01 LM `16:25:11 GMT` (fresca, PoP DEN) y luego
  **`11:48:28 GMT`** (copia de la ventana v11, ~4,5 h de
  antigüedad, `CF-Cache-Status: HIT`, PoP ATL); K02 LM `16:25:12
  GMT` (fresca, PoP EWR) y luego **`16:23:17 GMT`** (HIT, PoP IAD)
  — tercera generación, distinta del par oscilante 14:31:06/
  14:56:43 de v20–v23. Series: K01 14:31:04 → 16:05:06 → 16:25:11
  → 11:48:28; K02 14:31:06 → 14:56:43 → 14:31:06 → 14:56:43 →
  16:05:08 → 16:25:12 → 16:23:17. Lectura: varias generaciones en
  caché a la vez, una por PoP de Cloudflare (CF-Ray de la ventana:
  ATL/IAD/MIA/ORD). En v24 la generación fresca rompió la
  oscilación; en v25 vuelve con más generaciones. **Un LM antiguo
  no es señal de nada mientras el cuerpo sea byte-idéntico.** En
  ventanas futuras basta anotar LM + PoP. Fijado en
  `lm-k01-k02-v25.md`.
- Comparación con el clon v24 (puerto 18097, parado por PID
  exacto): las 16 rutas byte-idénticas a la ventana v24; las 5
  rutas de feed + manifiesto sirven cuerpos **byte-idénticos** a los
  reales de hoy. Las rutas Clerk divergen como en v17 §3 (host
  distinto) y **la forma no cambió en nada**: sin clave 401 38 B
  `MISSING_API_KEY` (sha `d0161c4b…`); con clave 404 NestJS 93 B
  (JWKS), 86 B (environment), 81 B (client), 79 B (`/sign-in`),
  87 B (`/oauth/authorize`) — tamaños idénticos a v24.
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propia
  27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (6/6 ficheros Clerk con `s=<REDACTED>`; 0
  `set-cookie`/`Authorization` sin redactar — verificado por el
  coordinador: los 2 `set-cookie` de K01 son `<redacted>` y el
  `Authorization` de K02 es solo el nombre en
  `access-control-expose-headers`; 0 valores NEL sin redactar en
  ficheros); 0 claves `pk_live`/`sk_live` en cuerpos guardados
  (solo el literal `"pk_live_"` del bundle K03).
- Incidencia (§9 del informe): la primera regex de redacción
  (`s=[^"}\]]+` genérica) truncó la cola de 4 ficheros de
  cabeceras; detectado por conteo de líneas; se re-sondeó completo
  (la doble pasada es la que documenta la oscilación) y se redactó
  con regex anclada a `report/v4?s=`. Lección anotada para v26.
  Durante el diagnóstico, una salida de herramienta mostró valores
  NEL sin redactar en pantalla; no se copiaron a ningún fichero ni
  informe.
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v25/`; `resultados-v25.json` con los
  shas citados (11 sondas; latest.yml `dcee3111…`, JWKS
  `5d8dd15b…`); `server.py` md5 intacto antes del parche v25;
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
**Estado en v25: bloqueado, sin intento** (mismo que v18–v24).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v25.py` (reproducible; backups `.v24` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v25.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, primera vez desde
  v22; gap 17,850 s segundo valor más bajo; `device_id` estable
  en `81763e0a…`) y `lm-k01-k02-v25.md` (LM de K01/K02 no es un
  observable estable; varias generaciones por PoP; lección de
  redacción para v26).
- **P3 — server.py**: `VERSION` v24 → v25; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24 + v25). **Sin
  cambio de comportamiento**: router 305/305, estado 305,
  locales 282, `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_53`**; `test_49`, `test_50`,
  `test_51` y `test_52` actualizados a la cabecera v25 (misma
  pauta que el `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v25 + párrafo v25 (tests 105).

## 5. Cambios en v25 (ficheros)

- `server.py` (md5 `4a84a149…`, sha256 `17f807fc…`): `VERSION`
  v25; comentario del gate; docstring sin cambios.
- `silencio-189-v25.md`: nuevo.
- `lm-k01-k02-v25.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_53`**; `test_49`,
  `test_50`, `test_51` y `test_52` actualizados a la cabecera v25.
- `tests/RESULTADOS.md`: regenerado (105/105).
- `README.md`: título v25, párrafo v25, tests 105.
- Copias de seguridad: `server.py.v24`,
  `tests/test_server.py.v24`, `README.md.v24`.
- Nuevos informes: `informe-v25.md` (este),
  `cliente-local/sesion-v25/informe-sesion-v25.md`,
  `feed-clerk-v25/informe-feed-clerk-v25.md`,
  `aplicar-parche-v25.py`, `ENTRADA-v26.md`,
  `replay-v11/resultados-replay-v25.json`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**105/105 PASS** (`python3 tests/run_tests.py`, 53 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**105/105 directa, sin fallos**. `test_53` nuevo en verde a la
primera.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v24.json` verificada intacta contra el ZIP v24
antes de re-ejecutar, md5 `f8907382…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23/v24. Los 3 DIVERGENTE siguen
siendo U01a (referencia del sondeo 3.5.3 desactualizada; el clon
sirve la 3.5.4 real actual), T01 (intake Sentry local 200 vs 401
del sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v24 en `resultados-replay-v24.json` (md5 `f8907382…`), copia v25 en
`resultados-replay-v25.json` (md5 `3a1dd8b5…`). `server.py`
sha256 del replay: `17f807fc…` (= el entregado).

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
  v23/v24/v25 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (novena ventana 16:26 UTC).
- **Matiz nuevo de v25**: el `Last-Modified` de K01/K02 no es un
  observable estable (varias generaciones en caché a la vez, una
  por PoP); en ventanas futuras basta anotar LM + PoP.
- **Aviso de v25**: el gap (b) 17,850 s es el segundo valor más
  bajo de la serie de 29 sesiones; el mínimo sigue 17,539 s
  (v24a), a 0,039 s del umbral de 17,5 s — vigilar en v26; si un
  gap cae < 17,5 s se reabre la clasificación v19.
- Resto de la lista acumulada (véase ENTRADA-v26.md §5): 429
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
2. La primera regex de redacción del bloque 2 truncó la cola de
   4 ficheros de cabeceras; detectado por conteo de líneas,
   re-sondeado completo y redactado con regex anclada a
   `report/v4?s=` (lección anotada para v26 en
   `lm-k01-k02-v25.md`).
