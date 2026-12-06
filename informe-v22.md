# Informe v22 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v22 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v21 (101/101 tests; `server.py`
md5 `17bb27b0…`). **Tests 102/102 PASS** (50 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_50`). `server.py` md5
**`702690c5086d70ab1b58c30d699b57ac`** (sha256 `d2bff23b…`);
`VERSION` = `dexter-clon-backend-v22`. Replay clon vs sondeo:
strict **272 EXACTO / 3 CLASE / 3 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/3/161/18 — **idénticos a v18/v19/v20/v21, sin regresión**.

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v21
  (dos pasadas): VERIFICADO, sin regresión, sin parche.** AutoBlur
  en frío: 0 intentos. Informe en
  `cliente-local/sesion-v22/informe-sesion-v22.md` (610 líneas).
  **El matiz del silencio de v21 queda CERRADO**: con la ventana
  alargada a 185 s, el silencio desde el último POST es
  **[189,26, 190,26] s (a) / [190,55, 191,55] s (b)** — límite
  inferior >189 s en ambas pasadas (ver §1).
- **Bloque 2 — feed R2 + Clerk, sexta ventana: SIN CAMBIOS.**
  11/11 sondas byte-idénticas a v21. Informe en
  `feed-clerk-v22/informe-feed-clerk-v22.md` (268 líneas).
- **Bloque 3 — cierre del barrido: COMPLETADO. Cero endpoints
  nuevos.** Los 16 literales con comilla final verificados uno por
  uno (49 ocurrencias, 32 posiciones) + lazy chunks 3.5.3
  comparados chunk por chunk (73 vs 76). Corrección a v21 §3.4.1:
  `obsproject.com` pre-existe en 3.5.3. Informe en
  `revision-v22/informe-revision-v22.md` (270 líneas).
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: notas v22 en B91 (mapeo `/events"` completo) y B72
  (variante 3.5.3 = misma ruta), doc nuevo `cierre-barrido-v22.md`,
  `VERSION` v22, nuevo `test_50`. **Sin cambio de comportamiento
  del servidor**: router sigue 305/305, estado 305,
  `sin_implementar: 5`, `externo_501: 14`.
- **Docker**: sigue BLOQUEADO (no re-probado en v22: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v21 (dos pasadas)

Trabajador: cliente real 3.5.4 packed contra el clon v21, 180 s por
pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni escrito).

- Manifiesto OTA ×2 en ambas pasadas, 200, 65.621 B, md5
  `236079a2…`; `[ota] main_mismatch` byte-idéntico al real;
  `state.json` idéntico.
- 1 `POST /v1/access/status` → 200, **48 B exactos**; DB: 1
  `sesion_acceso` + 1 `evento_telemetria` por pasada (0
  `eventos_telemetria`).
- 1 `POST /v1/desktop/ui-updates` → 200 (324,1 ms (a) / 150,9 ms
  (b)); body real con `app_version` **3.5.4**, `files` 364,
  `bytes` 52.408.703.
- `electron.log` **94 líneas** en ambas (referencia 3.5.4);
  multiset (a) vs (b) diff **0**; vs V21/V21b diff 8 líneas = solo
  las 4 de ruta (`sesion-v22` vs `sesion-v21`).
  `proxy.ndjson` **7 eventos** en ambas.
- **AutoBlur en frío: 0 intentos** (0 `auto-blur`/`autoblur` en
  ambos logs, 0 `/v1/auto-blur/*` en clon, 0 filas nuevas).
  B265–B268 re-verificados por sonda: 404 NestJS exacto, shas
  idénticos a v20/v21 (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS
  94 B sha `00c4992f`; C07 `GET /v1/commerce/products` → 404
  NestJS 92 B sha `5f82b1bb`.
- Sondas (b): **13/13 byte-idénticas** a v18/v19/v20/v21. Sondas (a):
  12/12 con los valores de v21. Puerta: 401 MISSING/INVALID 38 B
  correctos; **0 401 en sesión**.
- Gap 1ª→2ª manifiesto: **18,669 s (a) / 18,730 s (b)** — ambos
  > 17,5 s; clasificación v19 **confirmada, no se reabre**.
  Observación nueva, no regresión: 1ª consulta de (b) en +6,831 s,
  nuevo mínimo de la serie (antes 7,34 s) — jitter de arranque del
  cliente (spawn→1ª 3,8 s vs 5,4 s en V21b); gap y 2ª absoluta en
  rango, latencias del clon en serie.
- **Clave `Y1` re-localizada** junto a PUBLIC KEY (1 única
  ocurrencia), sha256[:8] `933ad702`, longitud 14, byte-idéntica a
  3.5.3. Escaneo: el valor solo existe en `packed/resources/app.asar`
  (código del propio cliente); **0** en informe, scripts, logs y BDs.
- **Silencio ≥189 s — matiz de v21 CERRADO.** Ventana alargada a
  185 s (DUR=185). Método 1 (fin.txt − último POST, intervalo por
  precisión de segundo): **(a) [189,26, 190,26] s, (b) [190,55,
  191,55] s** — límite inferior >189 s en ambas. Método 2 (última
  línea Chromium con timestamp): 185,962 s (a) / 186,840 s (b) tras
  el último POST, cota inferior de actividad del cliente (no puede
  llegar a 189 por construcción: el harness mata el proceso ~3–4 s
  después). Método exacto documentado en el informe §3.2.
- **Desviación de puertos documentada**: clon en **18087** (libre,
  distinto de v21); el proxy quedó en **18084** porque el asar 3.5.4
  lleva esa base fijada en código (7 ocurrencias) — cambiarlo
  exigiría re-empaquetar y cambiaría el md5 de referencia del
  `main.js` (`d1f5f4c9…`). 18084 estaba libre.
- Limpieza: `app-update.yml` restaurado (diff limpio); 0 procesos
  propios; puertos libres; `sesion-v21/` intacta (0 ficheros
  modificados); paradas por PID exacto (81386/82298), sin `pkill -f`;
  nada en /tmp.
- **Verificado por el coordinador**: informe de 610 líneas
  presente; `electron.log` 94 líneas en ambas pasadas (verificado
  directo en disco); intervalos de silencio y shas de los 404
  presentes en el informe; `server.py` md5 intacto antes del
  parche v22.

**Parche: ninguno (comportamiento).**

## 2. Bloque 2 — feed R2 + Clerk, sexta ventana: sin cambios

- Ventana v22: 2026-12-06, 15:18:42–15:18:59 UTC (sexta del feed
  3.5.4; quinta de K03/K07/K08/K09). **11/11 sondas sin cambios.**
- Feed R2 sigue en 3.5.4: `latest.yml` 200, 357 B, sha
  `dcee3111…`, mismo ETag/LM — `cmp` byte-idéntico;
  `latest-mac.yml` 200, 864 B, sha `a7fb4f23…`; manifiesto OTA 200,
  65.621 B, sha `8015aa08…` (= `datos/manifest-envelope.json`,
  3.3.7); `latest-linux.yml` 404, 27.150 B, sha `62c1c0b2…`; HEAD
  instalador 3.5.4 200, `Content-Length: 115048880`, mismo ETag/LM.
  No hay 3.5.5 ni ningún cambio de sha/ETag.
- Clerk públicos byte-idénticos a v21: K01 JWKS 200, 450 B, sha
  `5d8dd15b…` (**7ª ventana sin rotación**: v5, v11, v17, v19, v20,
  v21, v22). Su `Last-Modified` avanza a 15:18:50 (hora de la
  sonda, `CF-Cache-Status: HIT`) — generación de copia edge, no
  revisión. K02 environment 200, 9.510 B crudo, sha `17a4a508…`
  (LM **retrocede** a 14:31:06, valor de v20, `HIT` esta vez vs
  `EXPIRED` en v21 — el edge sirvió otra copia en caché); K03
  bundle 5.125.12 200, 320.433 B, sha `905c8681…`, mismo ETag; K07
  `/v1/client` 200, 300 B, sha distinto solo por el id de cliente
  efímero y los timestamps — normalizados, byte-idéntico; K08
  `/sign-in` 404, 19 B, sha `b16e1576…`; K09 `/oauth/authorize`
  302, 74 B, sha `15591e66…`, misma `Location`.
- Comparación con el clon v21 (puerto 18096, PID 81221, parado por
  PID exacto): las 16 rutas byte-idénticas a la ventana v21; las 5
  rutas de feed + manifiesto sirven cuerpos **byte-idénticos** a los
  reales de hoy. Las rutas Clerk divergen como en v17 §3 (host
  distinto) y **la forma no cambió en nada**: sin clave 401 38 B
  `MISSING_API_KEY`; con clave 404 NestJS 93 B (JWKS), 86 B
  (environment), 81 B (client), 79 B (`/sign-in`), 87 B
  (`/oauth/authorize`) — tamaños idénticos a v21.
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propia
  27.150 B, misma situación conocida, sin parche.
- C02/C04 **bloqueados, no reintentados** (aprobación expirada
  desde v17/v18).
- Cabeceras redactadas (`set-cookie` ×11, `Authorization` JWT
  efímero de K07, NEL `s=…` ×6 → marcadores; verificación final 0
  valores reales en `.curl-headers`); 0 claves `pk_live`/`sk_live`
  en cuerpos guardados (solo el literal `"pk_live_"` del bundle K03).
- **Verificado por el coordinador**: informe y evidencia
  presentes en `feed-clerk-v22/` (40 ficheros);
  `resultados-v22.json` con los shas citados (latest.yml
  `dcee3111…`, latest-mac `a7fb4f23…`); `server.py` md5 intacto
  antes del parche v22; puerto 18096 libre al terminar.

**Parche: ninguno.**

## 3. Bloque 3 — cierre del barrido: 16 literales + lazy chunks 3.5.3

### 3.1 Los 16 literales: 16/16 CONFIRMADOS cubiertos

Verificados uno por uno con contexto de código literal (49
ocurrencias extraídas, 32 posiciones línea/chunk). Ninguno es una
llamada fetch real sin cubrir:

- `/assistant-settings"` → B172/B173 (GET+PATCH vía `nn()`,
  index L2381); la occ. AppShell es cola de
  `/orchestrator/realtime-context/assistant-settings` → B65.
- `/chat-assist"` → B47 (`zZ(e)=Rt("/chat-assist")`, GET por defecto).
- `/client"` → C06 (SDK Clerk: `_baseDelete({path:"/client"})`,
  `pathRoot`, allowlist).
- `/event"` → T03 (cola de `/v1/event`, telemetría Clerk POST).
- `/events"` → B49/B50 (`/chat-assist/events`) + B91
  (`/events?ticket=`, EventSource) + B205 (`/billing/events`) —
  **v21 citaba solo B91; mapeo completado** y fijado en la nota de
  B91 (P1).
- `/me"` → B01 (GET); B196 (`/billing/me`), B182 (`/founding/me`),
  C06 (Clerk).
- `/notifications"` → B145; las 3 ocurrencias son UI (tabla de
  rutas, navegación, React Router), 0 fetch.
- `/reminders"` → B142/B143/B144 (GET/POST/DELETE vía `nn()`,
  L743).
- `/scheduled-actions"` → B156/B157/B158 (+ B159 claimable).
- `/sign-in"` / `/sign-up"` → C06 (config Clerk + redirects UI).
- `/stream-manager"` → B117/B118/B119 (`moment/heard`,
  `went-live`, `setup-snapshot`) + B73 (realtime-context).
- `/user"` → C03 (`openExternal("https://accounts.dexterai.org/user")`,
  no fetch).
- `/verify"` → C04 (`/v1/verify` en allowlist) + C06 (internos Clerk).
- `/widgets"` → B222/B223/B224 (+ B225 rotate-token) vía `de()` =
  `nn()`; B256/B257 (`/designer/widgets`).
- `/workflows"` → B162–B166 (+ B167 duplicate, B169 capabilities).

Las demás colas de v21 §2.3 no se re-verificaron una por una:
ninguna generó duda razonable y el conjunto de no cubiertos 3.5.3
es idéntico al de 3.5.4 (ver §3.2).

### 3.2 Lazy chunks 3.5.3, chunk por chunk

**La caveat de v21 queda cerrada: los lazy chunks 3.5.3 SÍ existen
en local** (`~/workspace/dexter-forense/extraido/exe-asar/dist/assets/`,
73 chunks JS, index `index-DPvWmDWj.js` 5.434.668 B). Barrido completo
con la misma lógica de v21:

- **73 chunks (3.5.3) vs 76 (3.5.4)**; stems solo en 3.5.4:
  `AutoBlurNotice`, `image`, `scan` — **0 rutas API en los 3**.
- **`/v1/`: 6/6 idénticos. API: 317 vs 319. No cubiertos: 101 =
  101, conjuntos idénticos (diff vacío).**
- Solo 3.5.3: `/orchestrator/realtime-context/feature-discovery` —
  **misma ruta que la variante 3.5.4 con sufijo**
  `` `…${…"?can=auto_blur":""}` `` (B72), no una ruta que falte.
  Fijado en la nota de B72 (P1).
- Solo 3.5.4: `/auto-blur/status` (B267) y `/billing/blur-hours`
  (B269) — **nuevas en 3.5.4, ya en el router** (verificadas con
  contexto literal).
- Control cruzado con los nombres reales 3.5.3 (`tn`/`Dt`/`Tj`/`Da`,
  no `nn`/`da`/`Qj` — la primera pasada dio 0 args por buscar los
  nombres 3.5.4; corregido): **93 args, 3 no cubiertos, los 3
  artefactos** (`Dt('/music/tracks/')` falso positivo de template →
  B29/B30; `tn('/')` comparación de origen; `tn('/screen-watch')`
  artefacto del matcher → B178).
- `main.js`: `/v1/` 3/3 idénticos; API 14 vs 21; solo 3.5.4 = 4
  AutoBlur (B265–B268) + 3 artefactos clasificados en v21; **solo
  3.5.3 = 0**. `dist-electron` extra: 0 rutas en ambas versiones.

### 3.3 Corrección a v21 §3.4.1

El host `obsproject.com` **pre-existe en 3.5.3** (2×
`https://obsproject.com/download` en el index 3.5.3); lo nuevo en
3.5.4 es solo la URL `composite-blur.1780` (enlace "get plugin" de
AutoBlur, no un fetch). v21 decía que el enlace era nuevo "también
en el renderer" sin matizar que el host ya existía. Verificado por
el coordinador directo en disco (2 ocurrencias en
`index-DPvWmDWj.js`).

**Cero endpoints nuevos.** IDs verificados libres en los tres
ficheros: máximos B=269, C=7; libres siguientes **B270, C08 — no
se asigna ninguno**.

### 3.4 Verificado por el coordinador (directo en disco)

- `informe-revision-v22.md` (270 líneas) presente con las tablas de
  los 16 literales y la tabla chunk por chunk; evidencia
  `evidencia-barrido-353.json` con las claves citadas
  (`chunks_js_353`, `nn_353`, `cubiertos_api_353`…);
  `contexto-16-literales.txt` con las 49 ocurrencias.
- `obsproject`: 2 ocurrencias en el index 3.5.3 (corrección §3.3
  confirmada).

**Parche: solo documentación (P1+P2, §4). Ningún ID nuevo.**

## 4. Parches aplicados (coordinador)

Script `aplicar-parche-v22.py` (reproducible; backups `.v21` de
los 3 ficheros tocados):

- **P1 — spec B91 + B72**: notas v22 (mapeo `/events"` completo:
  B49/B50 + B91 + B205; variante 3.5.3 de B72 = misma ruta con otro
  sufijo). Totales del spec sin cambio (295).
- **P2 — doc nuevo**: `cierre-barrido-v22.md` (16 literales, lazy
  chunks 3.5.3, corrección obsproject, silencio ≥189 s cerrado).
- **P3 — server.py**: `VERSION` v21 → v22; comentario del gate
  actualizado (v19 + v20 + v21 + v22). **Sin cambio de
  comportamiento**: router 305/305, estado 305, locales 282,
  `sin_implementar: 5`, `externo_501: 14`.
- **P4 — tests**: **nuevo `test_50_barrido_cierre_v22`** (notas
  B91/B72 + router 305 + B269 `sin_implementar` + C07
  `externo_501` + cabecera `X-Dexter-Clon` v22). Corrección
  durante la suite: la primera ejecución dio 101/102 porque
  `test_49` afirmaba la cabecera v21; actualizado a v22 (misma
  pauta que el `test_13` de v20).
- **P5 — README**: título v22 + párrafo v22 (tests 102).

## 5. Cambios en v22 (ficheros)

- `server.py` (md5 `702690c5…`, sha256 `d2bff23b…`): `VERSION`
  v22; comentario del gate; docstring sin cambios.
- `spec/endpoints.json`: notas B91 + B72 (v22); totales sin cambio.
- `cierre-barrido-v22.md`: nuevo.
- `tests/test_server.py`: **nuevo `test_50`**; `test_49`
  actualizado a la cabecera v22.
- `tests/RESULTADOS.md`: regenerado (102/102).
- `README.md`: título v22, párrafo v22, tests 102.
- Copias de seguridad: `server.py.v21`,
  `spec/endpoints.json.v21`, `tests/test_server.py.v21`.
- Nuevos informes: `informe-v22.md` (este),
  `cliente-local/sesion-v22/informe-sesion-v22.md`,
  `feed-clerk-v22/informe-feed-clerk-v22.md`,
  `revision-v22/informe-revision-v22.md`,
  `aplicar-parche-v22.py`, `ENTRADA-v23.md`,
  `replay-v11/resultados-replay-v22.json`.
- Sin cambios: `endpoints.json`, `endpoints-estado.json`,
  `schema.sql`, `auth/`, `realtime/`, `datos/`,
  `docker-compose.yml`.

## 6. Tests

**102/102 PASS** (`python3 tests/run_tests.py`, 50 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras los parches:
**101/102** (`test_49` con el literal de cabecera v21);
corregido a v22, segunda ejecución **102/102 directa**.
`test_50` nuevo en verde a la primera. El traceback
`ConnectionResetError` que aparece en la salida es ruido de un
test que cierra conexiones a propósito; la suite reporta 0 fallos.

## 7. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v21.json` guardada ANTES de re-ejecutar,
lección v19 — verificada intacta contra el ZIP v21, md5
`a7e08693…`):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 3 | 161 | 18 |
| strict | **272** | 3 | **3** | 18 |

Idéntico a v18/v19/v20/v21. Los 3 DIVERGENTE siguen siendo U01a
(referencia del sondeo 3.5.3 desactualizada; el clon sirve la
3.5.4 real actual), T01 (intake Sentry local 200 vs 401 del
sondeo sin DSN) y T04 (traza Cloudflare en vivo). B269/C07 no
están en el sondeo. `resultados-replay.json` actualizado; copia
v21 en `resultados-replay-v21.json`, copia v22 en
`resultados-replay-v22.json`. `server.py` sha256 del replay:
`d2bff23b…` (= el entregado).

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
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22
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
  de hoy (sexta ventana 15:18 UTC).
- Las demás colas de v21 §2.3 (internos Clerk L6573–6581, bare de
  navegación, allowlist `XLe`, artefactos RegExp, assets webp,
  Sentry `/api`): clasificadas, no re-verificadas una por una; el
  conjunto de no cubiertos 3.5.3 es idéntico al de 3.5.4, lo que
  las respalda en conjunto pero no una por una.
- **CERRADO en v22**: silencio ≥189 s (§1); los 16 literales con
  comilla final (§3.1); lazy chunks 3.5.3 (§3.2); host
  `obsproject.com` pre-existente en 3.5.3 (§3.3).
- Resto de la lista acumulada (véase ENTRADA-v23.md §5): 429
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

1. **Primera suite 101/102 por el literal de cabecera de
   `test_49`** (afirmaba v21); actualizado a v22, segunda
   ejecución 102/102 (misma pauta que `test_13` en v20).
2. **Un fragmento de 3 caracteres del valor de la clave fallback
   apareció en una salida de herramienta intermedia del
   trabajador del bloque 1** al inspeccionar el asar. El fichero
   temporal del runtime se borró en el acto y el fragmento **no se
   copió a ningún fichero, informe, log persistente ni ZIP** —
   solo queda registrado su sha256 (`933ad702…`), como en v19/v21.
   Lección anotada en ENTRADA-v23: verificar literales solo con
   `grep -c` o `cut` parcial, y nunca inspeccionar el asar con
   herramientas que vuelquen contenido en bruto.
3. **MEMORY.md: el padre restauró las líneas v2, v18, v19, v20 y
   v21** que un worker externo había borrado (avisos del watcher
   durante la v22). No lo hice yo ni lo toqué; queda constancia de
   que la restauración la hizo el padre.
4. Un `muse.exec` del trabajador del bloque 3 devolvió exitCode 1
   sin salida útil; su informe final está completo y sus cifras
   re-verificadas por mí en disco.
