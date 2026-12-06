# Informe v24 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v24 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v23 (103/103 tests; `server.py`
md5 `c1e99a80…`). **Tests 104/104 PASS** (52 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_52`). `server.py` md5
**`32363b81cdc7201eea80a0f16b096e93`** (sha256 `59bae03a…`);
`VERSION` = `dexter-clon-backend-v24`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22/v23, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v23
  (dos pasadas, DUR=190): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v24/informe-sesion-v24.md`
  (727 líneas). **Decisión de esta versión: NO re-baselinar la 2ª
  consulta absoluta — el gap 1ª→2ª manifiesto es el criterio
  principal** (la propuesta de v23 queda falsada por ambos extremos
  en dos pasadas; ver §1). Silencio ≥189 s establecido solo en (b)
  por jitter de arranque; propuesta DUR=195 en v25.
- **Bloque 2 — feed R2 + Clerk, octava ventana: SIN CAMBIOS.**
  11/11 sondas sin cambios. Informe en
  `feed-clerk-v24/informe-feed-clerk-v24.md` (288 líneas).
- **Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de javier).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: doc nuevo `criterios-sesion-v24.md` (decisión del
  gap, silencio con DUR=190, propuesta DUR=195, cambio de
  `device_id`); `VERSION` v24; nuevo `test_52`. **Sin cambio de
  comportamiento del servidor**: router sigue 305/305, estado 305,
  `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v24: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v23 (dos pasadas, DUR=190)

Trabajador: cliente real 3.5.4 packed contra el clon v23, 180 s por
pasada, ventana DUR=190, feed `.../prod`, sin login, sin Clerk.
Pasada (a) SIN `DEXTER_CLON_API_KEY` y pasada (b) CON la clave real
(solo en memoria y en el entorno del proceso; valor nunca impreso
ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (180,1 ms (a) / 146,4 ms (b)); DB: 1 `sesion_acceso` + 1
  `evento_telemetria` por pasada (0 `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (298,3 ms (a) / 302,5 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff (a) vs (b) 0 líneas; vs V23 solo las 4 de ruta.
  `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR` en
  ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon). B265–B268
  re-verificados por sonda: 404 NestJS exacto, shas idénticos a
  v20/v21/v22/v23 (`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`).
  B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B sha
  `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22/v23.
  Sondas (a): 12/12 con los valores de v23. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- 1ª consulta manifiesto (desde proxy_start): **+12,453 s (a,
  nuevo máximo) / +7,119 s (b)**. 2ª consulta: **+29,992 s (a,
  nuevo máximo) / +25,337 s (b, nuevo mínimo)**.
- Gap 1ª→2ª manifiesto: **17,539 s (a) / 18,218 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. Aviso:
  el gap (a) 17,539 s es el **mínimo de toda la serie** (27
  sesiones, 17,539–19,147 s), a solo 0,039 s del umbral — vigilar
  en v25.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. Escaneo en memoria de 193
  ficheros fuera de `packed/`: 0 contienen el valor; el informe
  tampoco lo contiene (verificado).
- **Silencio ≥189 s con DUR=190 — establecido solo en (b).**
  Método fin.txt − último POST (intervalo de 1 s por precisión de
  segundo): **(a) [184,894, 185,894] s — NO establecido; (b)
  [189,919, 190,919] s — ESTABLECIDO.** Ancla proxy: [184,718,
  185,718] / [189,777, 190,777] s; mismo veredicto. Última línea
  Chromium: +181,121 s (a) / +186,459 s (b) tras el último POST.
  **Invariante que SÍ se mantiene:** cero peticiones tras el último
  POST durante toda la ventana de observación de 190 s en ambas
  pasadas, Electron vivo en los 13 muestreos de cada pasada. Causa:
  el último POST cayó en +13,032 s (a), nuevo máximo de la serie
  (v23: +9,35/+10,09 s; v22: +8,31/+7,47 s). Fin−proxy_start
  medido 197,9 s, o sea silencio ≈ DUR + 7,8 − t_últimoPOST. **Para
  cubrir 13,03 s hace falta DUR ≥ 194,2 s. Propuesta: DUR=195 en
  v25** (harness, no `server.py`).
- **Decisión sobre la propuesta de v23 §1 (re-baseline): NO
  re-baselinar; el gap es el criterio principal.** La propuesta de
  v23 (25,54–28,10 s) queda **falsada por ambos extremos en dos
  pasadas** (+29,992 por arriba, +25,337 por abajo). La 2ª absoluta
  es 1ª + gap y la 1ª es jitter puro (7,119 vs 12,453 s entre
  pasadas con 6 min de diferencia; spawn→1ª: ~3,4 s vs ~8,5 s). El
  gap es estable: serie de 27 sesiones 17,539–19,147 s.
  **Recomendación escrita en el informe §7: eliminar la
  conjunción; reapertura solo si gap < 17,5 s; las absolutas quedan
  como observaciones (banda actual 25,34–30,00 s), sin valor de
  pasa/falla.** Fijado en `criterios-sesion-v24.md` (P2).
- **Novedad: `device_id`/`install_id` cambió a `81763e0a…`**
  (antes `07d4b22b…`, estable desde P2b hasta V23). Mismo id nuevo
  en ambas pasadas pese a borrar `~/.config/Dexter` entre ellas;
  vive solo en el Local Storage del perfil fresco. No es regresión
  del clon (no asigna ni valida el id; `install_id` ==
  `device_id` en cada sesión). **Causa NO VERIFICADA.**
- Outlier: OPTIONS en (b) 48,6 ms (serie 1,6–6,1 ms), latencia
  loopback aislada, sin error ni reintento.
- Limpieza: clones parados por PID exacto; ningún `pkill -f`;
  `app-update.yml` restaurado (diff limpio); `sesion-v23/`
  intacta (0 ficheros modificados); puertos libres; nada en /tmp.
- **Verificado por el coordinador**: informe de 727 líneas
  presente; intervalos de silencio y shas de los 404 presentes en
  el informe §3.2; `electron.log` 94 líneas en ambas pasadas
  (verificado directo en disco); `server.py` md5 intacto antes
  del parche v24.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, octava ventana: sin cambios

- Ventana v24: 2026-12-06, 16:04:59–16:05:16 UTC (octava del feed
  3.5.4; séptima de K03/K07/K08/K09). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico;
  `latest-mac.yml` 200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200,
  65.621 B, sha `8015aa08…` (= `datos/manifest-envelope.json`,
  3.3.7); `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag. El sha del cuerpo de
  la sonda HEAD cambia solo por `Date`/`CF-Ray`; el instalador es
  idéntico.
- Clerk públicos byte-idénticos a v23: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**9ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23, v24). K02 environment 200, 9.510 B crudo, sha
  `17a4a508…`; K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K07 `/v1/client` 200, 300 B, sha
  `45560604…` — normalizado, byte-idéntico; K08 `/sign-in` 404,
  19 B, sha `b16e1576…`; K09 `/oauth/authorize` 302, 74 B, sha
  `15591e66…`, misma `Location`.
- **Matiz (no es un cambio)**: K01/K02 mueven su `Last-Modified`
  a generación fresca de la propia ventana: K01 `14:31:04 →
  16:05:06 GMT` (`CF-Cache-Status: HIT`), K02 `14:56:43 →
  16:05:08 GMT` (`CF-Cache-Status: EXPIRED`, copia caducada
  regenerada). Cuerpos byte-idénticos. Es la primera ventana que
  rompe la oscilación entre las dos copias de caché (serie K02:
  14:31:06 → 14:56:43 → 14:31:06 → 14:56:43 → 16:05:08).
- Comparación con el clon v23 (puerto 18097, parado por PID
  exacto): las 16 rutas byte-idénticas a la ventana v23; las 5
  rutas de feed + manifiesto sirven cuerpos **byte-idénticos** a los
  reales de hoy. Las rutas Clerk divergen como en v17 §3 (host
  distinto) y **la forma no cambió en nada**: sin clave 401 38 B
  `MISSING_API_KEY` (sha `d0161c4b…`); con clave 404 NestJS 93 B
  (JWKS), 86 B (environment), 81 B (client), 79 B (`/sign-in`),
  87 B (`/oauth/authorize`) — tamaños idénticos a v23.
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propia
  27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (0 valores reales de `__cf_bm`/`_cfuvid`/
  JWT en `.curl-headers`; 0 `set-cookie`/`Authorization` sin
  redactar; 0 `s=` NEL sin redactar); 0 claves `pk_live`/`sk_live`
  en cuerpos guardados (solo el literal `"pk_live_"` del bundle
  K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v24/` (41 ficheros);
  `resultados-v24.json` con los shas citados (latest.yml
  `dcee3111…`, JWKS `5d8dd15b…`); `server.py` md5 intacto antes
  del parche v24; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier: sondar `POST
/v1/auto-blur/session/start`, `POST /v1/billing/blur-hours`, `GET
/v1/commerce/products` y los 7 sub-paths `/screen-watch/*` reales
e implementar B265–B269 + C07 + B178 con los cuerpos reales (+
relay de detección AutoBlur + `settings.json` persistido real).
SIN su cuenta: documentar el bloqueo con evidencia y pasar al
siguiente bloque. Nunca usar credenciales que no haya dado él.
**Estado en v24: bloqueado, sin intento** (mismo que v18–v23).

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v24.py` (reproducible; backups `.v23` de
los 3 ficheros tocados):

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — doc nuevo**: `criterios-sesion-v24.md` (decisión del gap
  como criterio principal, silencio ≥189 s con DUR=190, propuesta
  DUR=195 en v25, cambio de `device_id`).
- **P3 — server.py**: `VERSION` v23 → v24; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23 + v24). **Sin cambio de
  comportamiento**: router 305/305, estado 305, locales 282,
  `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_52`**; `test_49`, `test_50` y
  `test_51` actualizados a la cabecera v24 (misma pauta que el
  `test_13` de v20 y el `test_49` de v22).
- **P5 — README**: título v24 + párrafo v24 (tests 104).

## 5. Cambios en v24 (ficheros)

- `server.py` (md5 `32363b81…`, sha256 `59bae03a…`): `VERSION`
  v24; comentario del gate; docstring sin cambios.
- `criterios-sesion-v24.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_52`**; `test_49`,
  `test_50` y `test_51` actualizados a la cabecera v24.
- `tests/RESULTADOS.md`: regenerado (104/104).
- `README.md`: título v24, párrafo v24, tests 104.
- Copias de seguridad: `server.py.v23`,
  `tests/test_server.py.v23`, `README.md.v23`.
- Nuevos informes: `informe-v24.md` (este),
  `cliente-local/sesion-v24/informe-sesion-v24.md`,
  `feed-clerk-v24/informe-feed-clerk-v24.md`,
  `aplicar-parche-v24.py`, `ENTRADA-v25.md`,
  `replay-v11/resultados-replay-v24.json`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 6. Tests

**104/104 PASS** (`python3 tests/run_tests.py`, 52 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**104/104 directa, sin fallos** (sin la pauta habitual de
literales de cabecera: los tres tests actualizados pasaron a la
primera). `test_52` nuevo en verde a la primera.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v23.json` verificada intacta contra el ZIP v23
antes de re-ejecutar, md5 `d82e897e…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22/v23. Los 3 DIVERGENTE siguen siendo
U01a (referencia del sondeo 3.5.3 desactualizada; el clon sirve la
3.5.4 real actual), T01 (intake Sentry local 200 vs 401 del
sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v23 en `resultados-replay-v23.json` (md5 `d82e897e…`), copia v24 en
`resultados-replay-v24.json` (md5 `f8907382…`). `server.py`
sha256 del replay: `59bae03a…` (= el entregado).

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
  v23/v24 usaron el packed Linux); variantes Mac zip/arm64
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
  de hoy (octava ventana 16:05 UTC).
- **Matiz nuevo de v24**: el literal de silencio ≥189 s depende
  del jitter de arranque del cliente y no es un invariante del
  clon; en v24 se estableció solo en (b) ([189,919, 190,919] s) y
  no en (a) ([184,894, 185,894] s). Propuesta DUR=195 en v25 (§1).
- **Novedad de v24**: el `device_id`/`install_id` del cliente
  cambió a `81763e0a…` (antes `07d4b22b…`); causa NO VERIFICADA.
- **Aviso de v24**: el gap (a) 17,539 s es el mínimo de la serie
  de 27 sesiones, a solo 0,039 s del umbral de 17,5 s — vigilar
  en v25; si un gap cae < 17,5 s se reabre la clasificación v19.
- Resto de la lista acumulada (véase ENTRADA-v25.md §5): 429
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

1. Un `muse.exec` del trabajador del bloque 1 devolvió exitCode 1
   sin salida útil; su informe está completo y sus cifras las
   re-verifiqué yo en disco (intervalos de silencio, shas de los
   404, `electron.log` 94 líneas).
2. Durante la comparación del bloque 2 había otro clon en marcha
   (PID 3479, puerto 18087, bloque 1 sesión-v24) — no tocado por
   el trabajador del bloque 2.
3. Ningún valor de secreto/token/key apareció en ninguna salida
   de herramienta de esta versión (verificación con `grep -c` y
   `cut` parcial en los dos bloques; el informe de sesión no
   contiene el valor de la clave, verificado por el trabajador).
