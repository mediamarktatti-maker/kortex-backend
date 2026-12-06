# Informe v23 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v23 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v22 (102/102 tests; `server.py`
md5 `702690c5…`). **Tests 103/103 PASS** (51 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_51`). `server.py` md5
**`c1e99a80568d477e7b839151786c01a3`** (sha256 `cf01b54b…`);
`VERSION` = `dexter-clon-backend-v23`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21/v22, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v22
  (dos pasadas): VERIFICADO, sin regresión de comportamiento, sin
  parche.** Informe en
  `cliente-local/sesion-v23/informe-sesion-v23.md` (649 líneas).
  **Matiz de medida**: el literal de silencio ≥189 s **no queda
  establecido en v23** por el método fin.txt ([188,14, 189,14] s
  (a) / [187,51, 188,51] s (b)) — jitter de arranque del cliente,
  no un cambio del clon: cero peticiones tras el último POST en
  toda la ventana de 185 s en ambas pasadas (ver §1).
- **Bloque 2 — feed R2 + Clerk, séptima ventana: SIN CAMBIOS.**
  11/11 sondas sin cambios. Informe en
  `feed-clerk-v23/informe-feed-clerk-v23.md` (279 líneas).
- **Bloque 3 — cierre del barrido, 2ª parte: COMPLETADO. Cero
  endpoints nuevos.** Las demás colas de v21 §2.3 verificadas una
  por una con código literal (135 contextos). Informe en
  `revision-v23/informe-revision-v23.md` (323 líneas).
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: notas v23 en B232/B233, B250, B114 y B98; doc
  nuevo `cierre-barrido-v23.md`; `VERSION` v23; nuevo `test_51`.
  **Sin cambio de comportamiento del servidor**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v23: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v22 (dos pasadas)

Trabajador: cliente real 3.5.4 packed contra el clon v22, 180 s por
pasada, ventana DUR=185, feed `.../prod`, sin login, sin Clerk.
Pasada (a) SIN `DEXTER_CLON_API_KEY` y pasada (b) CON la clave real
(solo en memoria y en el entorno del proceso; valor nunca impreso
ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos** en ambas
  (161,6 ms (a) / 238,8 ms (b) — nuevo máximo de la serie, antes
  115,7–203,4 ms; latencia loopback, sin reintentos); DB: 1
  `sesion_acceso` + 1 `evento_telemetria` por pasada (0
  `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (191,4 ms (a) / 374,4 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703; payloads (a)/(b) idénticos salvo `at`.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  diff (a) vs (b) 0 líneas; vs V22/V22b 8 líneas = solo las 4 de
  ruta. `proxy.ndjson` **7 eventos** en ambas. 26 líneas `ERROR`
  en ambas (las de siempre), 0 `sentry`, 1 `music warmup skipped`.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon). B265–B268
  re-verificados por sonda: 404 NestJS exacto, shas idénticos a
  v20/v21/v22 (`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`).
  B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B sha
  `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
  sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21/v22.
  Sondas (a): 12/12 con los valores de v22. Puerta: 401
  MISSING/INVALID 38 B correctos; **0 401 en sesión**.
- Gap 1ª→2ª manifiesto: **18,560 s (a) / 18,582 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**. Novedad:
  2ª absoluta fuera por arriba en ambas (+27,285 s / +28,062 s;
  serie 25,54–26,82 s) y 1ª absoluta (b) +9,480 s (rango 6,83–9,11
  s) — nuevos máximos por jitter de arranque (spawn→1ª ~5,2 s (a)
  / ~5,9 s (b) vs 3,8 s en V22b). Propuesta del trabajador (§7):
  re-baselinar el rango absoluto de la 2ª consulta (p. ej.
  25,54–28,10 s) o ponderar el gap como criterio principal.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia en el segmento, `e1` ausente), longitud 14, sha256[:8]
  `933ad702`, byte-idéntica a 3.5.3. Escaneo en memoria de 197
  ficheros fuera de `packed/`: 0 contienen el valor (solo
  `packed/resources/app.asar`, código del propio cliente).
  `get_api_key()` del sondeo usa `e1` (3.5.3); adaptado a `Y1`
  como en v20–v22.
- **Silencio ≥189 s — matiz de medida (no regresión).** Ventana
  185 s (DUR=185). Método fin.txt − último POST (intervalo de 1 s
  por precisión de segundo): **(a) [188,14, 189,14] s, (b) [187,51,
  188,51] s** — límite inferior <189 s en ambas; el literal ≥189 s
  **no queda establecido en v23**. Con el ancla proxy — última
  respuesta — los intervalos son [187,978, 188,978] / [187,271,
  188,271] s; mismo veredicto. Última línea Chromium: 185,086 s
  (a) / 184,468 s (b) tras el último POST (cota inferior de
  actividad, no del silencio). **Invariante que SÍ se mantiene:**
  cero peticiones tras el último POST durante toda la ventana de
  observación de 185 s en ambas pasadas (proxy.ndjson 7 eventos y
  log del clon 5 líneas por sesión, sin nada después), Electron
  vivo en los 13 muestreos de cada pasada. Causa: el último POST
  cayó en +9,347 s (a) / +10,089 s (b) desde proxy_start, frente
  a +8,313 s / +7,470 s en v22. Con DUR=185 el margen del método
  es de apenas ~1 s sobre 189, así que un arranque lento lo rompe.
  Conclusión honesta: el cierre "≥189 s" de v22 era correcto para
  v22, pero **depende del jitter de arranque y no es un invariante
  del clon**. Propuesta: **DUR=190 en v24** (harness, no
  `server.py`) para restablecer ~5 s de margen.
- Limpieza: clones parados por PID exacto; ningún `pkill -f`;
  `app-update.yml` restaurado (diff limpio); `sesion-v22/`
  intacta (0 ficheros modificados); puertos libres; nada en /tmp.
- **Verificado por el coordinador**: informe de 649 líneas
  presente; intervalos de silencio y shas de los 404 presentes en
  el informe §3.2; `electron.log` 94 líneas en ambas pasadas
  (verificado directo en disco); `server.py` md5 intacto antes
  del parche v23.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, séptima ventana: sin cambios

- Ventana v23: 2026-12-06, 15:41:35–15:41:49 UTC (séptima del feed
  3.5.4; sexta de K03/K07/K08/K09). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico;
  `latest-mac.yml` 200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200,
  65.621 B, sha `8015aa08…` (= `datos/manifest-envelope.json`,
  3.3.7); `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag. El sha del cuerpo de
  la sonda HEAD cambia solo por `Date`/`CF-Ray`; el instalador es
  idéntico.
- Clerk públicos byte-idénticos a v22: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**8ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22, v23). Su `Last-Modified` retrocede a 14:31:04 (valor de
  v20, `CF-Cache-Status: HIT`) — oscilación de caché, no revisión.
  K02 environment 200, 9.510 B crudo, sha `17a4a508…` (LM avanza a
  14:56:43, valor de v21); K03 bundle 5.125.12 200, 320.433 B, sha
  `905c8681…`, mismo ETag; K07 `/v1/client` 200, 300 B, sha distinto
  solo por el id de cliente efímero y los timestamps — normalizados,
  byte-idéntico; K08 `/sign-in` 404, 19 B, sha `b16e1576…`; K09
  `/oauth/authorize` 302, 74 B, sha `15591e66…`, misma `Location`.
- Comparación con el clon v22 (puerto 18097, parado por PID
  exacto): las 16 rutas byte-idénticas a la ventana v22; las 5
  rutas de feed + manifiesto sirven cuerpos **byte-idénticos** a los
  reales de hoy. Las rutas Clerk divergen como en v17 §3 (host
  distinto) y **la forma no cambió en nada**: sin clave 401 38 B
  `MISSING_API_KEY` (sha `d0161c4b…`); con clave 404 NestJS 93 B
  (JWKS), 86 B (environment), 81 B (client), 79 B (`/sign-in`),
  87 B (`/oauth/authorize`) — tamaños idénticos a v22.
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
  presentes en `feed-clerk-v23/` (41 ficheros);
  `resultados-v23.json` con los shas citados (latest.yml
  `dcee3111…`, JWKS `5d8dd15b…`); `server.py` md5 intacto antes
  del parche v23; puerto 18097 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — cierre del barrido, 2ª parte: las demás colas de v21 §2.3

### 3.1 Resultados por tarea (135 contextos extraídos)

Verificados uno por uno con contexto de código literal. Ninguno es
una llamada fetch real sin cubrir:

1. **Internos Clerk (12 literales, 22 occ., index L6577–6580):
   12/12.** 16 occ. son C06 (vía `Ke._fetch` del SDK Clerk, nunca
   `nn()`), 1 es C07 (`/commerce/products`, `getPlans`). Las 5
   restantes son colas Dexter/UI: `/sessions"` L741 → **B232/B233**
   (`/designer/sessions`), `/create"` L1870 → **B153**
   (`/timers/create`), `/settings`` L741 → **B250** (PATCH
   `/designer/elements/{id}/settings`), `/settings":` L5914 → clave
   lazy de React Router.
2. **Colas de literales cubiertos (20 literales, 35 occ.): 20/20.**
   Cada una es la cola de una llamada `nn()`/`Rt()`/`Qj()`/`zo()`/
   `ma()`/`Ba()`/`Dt()`/`au()` ya en el router, con ID verificado
   en `endpoints.json` (p. ej. `/state"` → B114/B139/B135,
   `/usage"` → B98/B110, `/runs"` → B180/B170, `/account"` → N01,
   `/report"` → B94/B175, `/settings"` → B08 + 7 UI).
3. **Allowlist `XLe`: SIN CAMBIOS.** Exactamente
   `["/orchestrator/","/realtime/","/execute/","/designer/"]`
   (index L730); 2 ocurrencias reales (definición + uso en
   `onPlanLimit`); la 3ª es un falso positivo dentro de un blob
   base64 en L5914.
4. **Artefactos RegExp: 4/4, 0 rutas.** Tres son RegExp literales
   (`/chat/i`, `/discord/`, `/discord/i`). El cuarto
   (`/streams"{}.startsWith`) **no tiene forma cruda**: es un
   artefacto del propio escáner v21 (ternario de `RRt` en L5914:
   `:` es PATH_CHAR y `:t` se normaliza a `{}`).
5. **14 webp `/game/shoot-dexter/*`: assets, 0 fetch al backend.**
   Mapa de imports Vite `Mo` (14 claves) + mapa de sheets (14
   `file:`) en `ShootDexterPage` L1; 108 webp en `dist/assets`.
   Precisión: sí pasan por `fetch()`, pero de la URL local del mapa
   de imports → `createImageBitmap` (asset estático same-origin).
6. **Sentry `/api` L756: SDK Sentry.** `Y6e()`/`Q6e()` construyen
   `${host}/api/${projectId}/envelope/` → **T01/T02**. `/api"` con
   comilla de cierre tiene 0 ocurrencias en todo el index.
7. **Bare de navegación (59 nuevas + 9 compartidas): todas UI**,
   salvo 2 colas API ya cubiertas (`/rewards/chat` → **B193**,
   `/integrations/settings` → **B08**).

**Cero endpoints nuevos.** IDs verificados libres en los tres
ficheros: máximos B=269, C=7; libres siguientes **B270, C08 — no
se asigna ninguno**.

### 3.2 Precisiones a v21 §2.3 (fijadas en notas del spec, P1)

- (a) `/sessions"`: 2/5 occ. son Dexter (B232/B233), no Clerk.
- (b) `/settings``: no es Clerk, es B250.
- (c) `/settings"` conflaba tres literales distintos (`/settings'`
  L6580 Clerk, `/settings`` L741 B250, `/settings"` 8 occ.: B08 +
  7 UI).
- (d) `/streams"{}.startsWith` no es artefacto RegExp sino del
  escáner.
- (e) `/create"`: solo 1/2 occ. es Clerk; la otra es B153.
- (f) `/state"`: AppShell es B114 (no B121); `/polls/state` B139,
  `/giveaways/state` B135.
- (g) `/usage"` L730 es B98, solo L1400 es B110.
- (h) Los webp sí usan `fetch()` local.
- Nota estructural: `spec/endpoints.json` (295) no lleva la familia
  N; **N01** (`POST /access/account`) existe solo en
  `endpoints.json` y `endpoints-estado.json` (305). No es
  discrepancia de este bloque.

### 3.3 Verificado por el coordinador (directo en disco)

- `informe-revision-v23.md` (323 líneas) presente con las tablas
  por cola; `contexto-colas-v23.txt` (135 contextos, 150.493 B, 11
  redacciones `<14ch sha256:…>`); `recuentos-colas-v23.json` (67
  claves de literales).
- **0 ocurrencias del sha de la clave** (`933ad702`) en el
  contexto extraído — sin filtración. Index md5 `c0ced4cc…` (=
  v21, base sin cambios).

**Parche: solo documentación (P1+P2, §4). Ningún ID nuevo.**

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v23.py` (reproducible; backups `.v22` de
los 3 ficheros tocados):

- **P1 — spec B232/B233 + B250 + B114 + B98**: notas v23
  (precisiones del §3.2). Totales del spec sin cambio (295).
- **P2 — doc nuevo**: `cierre-barrido-v23.md` (135 contextos,
  precisiones a v21 §2.3, matiz del silencio ≥189 s en v23 con
  propuesta DUR=190 para v24).
- **P3 — server.py**: `VERSION` v22 → v23; comentario del gate
  actualizado (v19 + v20 + v21 + v22 + v23). **Sin cambio de
  comportamiento**: router 305/305, estado 305, locales 282,
  `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_51`**; `test_49` y `test_50`
  actualizados a la cabecera v23 (misma pauta que el `test_13` de
  v20 y el `test_49` de v22).
- **P5 — README**: título v23 + párrafo v23 (tests 103).

## 5. Cambios en v23 (ficheros)

- `server.py` (md5 `c1e99a80…`, sha256 `cf01b54b…`): `VERSION`
  v23; comentario del gate; docstring sin cambios.
- `spec/endpoints.json`: notas B232/B233 + B250 + B114 + B98
  (v23); totales sin cambio.
- `cierre-barrido-v23.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_51`**; `test_49` y
  `test_50` actualizados a la cabecera v23.
- `tests/RESULTADOS.md`: regenerado (103/103).
- `README.md`: título v23, párrafo v23, tests 103.
- Copias de seguridad: `server.py.v22`,
  `spec/endpoints.json.v22`, `tests/test_server.py.v22`.
- Nuevos informes: `informe-v23.md` (este),
  `cliente-local/sesion-v23/informe-sesion-v23.md`,
  `feed-clerk-v23/informe-feed-clerk-v23.md`,
  `revision-v23/informe-revision-v23.md`,
  `aplicar-parche-v23.py`, `ENTRADA-v24.md`,
  `replay-v11/resultados-replay-v23.json`.
- Sin cambios: `endpoints.json`, `endpoints-estado.json`,
  `schema.sql`, `auth/`, `realtime/`, `datos/`,
  `docker-compose.yml`.

## 6. Tests

**103/103 PASS** (`python3 tests/run_tests.py`, 51 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**101/103** (`test_49` y `test_50` con el literal de cabecera v22);
actualizados a v23, segunda ejecución **103/103 directa** (tras
un reinicio del runtime que interrumpió el primer reintento; el
reemplazo ya estaba aplicado y la re-ejecución fue limpia).
`test_51` nuevo en verde a la primera. El traceback
`ConnectionResetError` que aparece en la salida es ruido de un
test que cierra conexiones a propósito; la suite reporta 0 fallos.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v22.json` verificada intacta contra el ZIP v22
antes de re-ejecutar, md5 `3c9c4cec…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21/v22. Los 3 DIVERGENTE siguen siendo U01a
(referencia del sondeo 3.5.3 desactualizada; el clon sirve la
3.5.4 real actual), T01 (intake Sentry local 200 vs 401 del
sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v22 en `resultados-replay-v22.json`, copia v23 en
`resultados-replay-v23.json`. `server.py` sha256 del replay:
`cf01b54b…` (= el entregado).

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
  v23 usaron el packed Linux); variantes Mac zip/arm64 ejecutadas:
  no.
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
  de hoy (séptima ventana 15:41 UTC).
- **Matiz nuevo de v23**: el literal de silencio ≥189 s depende
  del jitter de arranque del cliente y no es un invariante del
  clon; en v23 el valor medido por fin.txt es 187,5–189,1 s con
  silencio total en ventana. Propuesta DUR=190 en v24 (§1).
- Resto de la lista acumulada (véase ENTRADA-v24.md §5): 429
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

1. **Primera suite 101/103 por los literales de cabecera de
   `test_49` y `test_50`** (afirmaban v22); actualizados a v23,
   segunda ejecución 103/103 (misma pauta que `test_13` en v20 y
   `test_49` en v22).
2. **Un reinicio del runtime interrumpió la ejecución** que
   aplicaba la corrección y re-corría la suite; el reemplazo de
   los literales ya estaba aplicado en disco y la re-ejecución
   posterior fue limpia (103/103). Sin pérdida de trabajo.
3. Ningún valor de secreto/token/key apareció en ninguna salida
   de herramienta de esta versión (verificación con `grep -c` y
   `cut` parcial en los tres bloques; 0 ocurrencias del sha de la
   clave en `contexto-colas-v23.txt`).
