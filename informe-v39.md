# Informe v39 — clon Dexter backend

## Resumen

v39 registra los **callbacks OAuth de Discord y Twitch** (llegaron
23:21/23:26 CET durante v38, pegados por javier) como **B271 y B272
documentados `sin_implementar`, sin respuesta inventada**. Router
**306 → 308** (locales 283, sin_local 23 → 25). La **lista exacta de
32 scopes de Twitch queda VERIFICADA** en `ENTRADA-v26-captura.md`
(mtime 22:27, posterior a v38 — en v38 no estaba verificada) y se
integra en la documentación de Twitch del clon.

Sesión 3.5.4 vs clon v38, DUR=195: **sin regresión, silencio ≥189 s
en ambas pasadas (15ª vez consecutiva)**; gaps 18,824/19,040 s (en
rango; mínimo de la serie sigue 17,539 s de v24a). **CAMBIO: el
`device_id`/`install_id` CAMBIA a `987207e7…`** en ambas pasadas
(antes `27af5841…` en v35–v38, 8 pasadas; causa NO VERIFICADA). La
2ª consulta absoluta (b) cae en +25,184 s, 0,156 s bajo la banda de
observación 25,34–30,00 s — solo observación (decisión v24), sin
re-apertura. Feed + Clerk, 23ª ventana: **sin cambios reales de
cuerpo** (3.5.4; JWKS 24ª ventana sin rotación), pero
**`X-Clerk-Cell` sigue AUSENTE** (2ª ventana consecutiva).
`/health` en vivo sigue `fc04fdd` (22:32:55 UTC, uptime 31.033 s;
22:47:00 UTC, uptime 31.877 s; 71 B, 5 dígitos post-redespliegue).
**Tests 121/121 PASS** (69 servidor + 28 realtime + 24
STRICT_AUTH; nuevo test_69). Replay post-parche idéntico a v38:
strict 270/8/18, dev 112/166/18. **Las claves de terceros siguen sin
llegar** (re-comprobado al arrancar v39 y antes de empaquetar);
quedan para v40.

**Objetivo rector (javier, 2026-12-06 22:46 CET): CLON EXACTO 100% REAL E
IDÉNTICO, backend real y frontend iguales.** Techo honesto ya dicho: el código
fuente original, el código del backend y la DB real no existen en público y no
se pueden capturar — el clon es reconstrucción del comportamiento (respuestas
exactas) + el frontend ES el cliente real (mismo asar) apuntado al clon.
**Claves mañana (2026-12-06 22:55 CET):** javier dará las claves
(OpenAI/Inworld/xAI y, si quiere login real, su propia app Clerk) NUNCA por
chat: por variables de entorno / Secure Vault. Nunca su login de Dexter ni
contraseñas. El clon arranca sin ellas en modo local.

## 1. Bloque 3 — sesión packed 3.5.4 vs clon v38 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v39/` copiado de sesion-v38 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico, 318 MB, asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v39-backup`). Sin intento fallido en v39. `sesion-v38/`
intacto (0 ficheros modificados desde las 22:30 UTC).

- **Pasada (a) 22:35:55–22:39:28 UTC** (clon v38 PID 2422, sin clave):
  1er manifiesto +9,443 s, 2º +28,267 s, **gap 18,824 s**; silencio
  **[202,882, 203,882] s**; última línea Chromium +199,254 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **987207e7… (nuevo, 1ª pasada)**. Sondas (a) 12/12 byte-idénticas a v38
  normalizadas (salvo la cabecera de versión v37→v38).
- **Pasada (b) 22:40:04–22:43:37 UTC** (clon v38 PID 3084, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +6,144 s, 2º +25,184 s,
  **gap 19,040 s**; silencio **[205,889, 206,889] s**; última línea Chromium
  +202,430 s; Electron vivo en los 14 muestreos; `device_id`
  **987207e7… (2ª pasada)**. Sondas (b) 13/13 byte-idénticas a v38b
  normalizadas (salvo la etiqueta de fin).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v38a/v38b idéntico salvo las 4
  líneas de ruta (sesion-v38→sesion-v39) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 15ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v38 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clon (b) parado por PID exacto 3084; puerto 18087 libre; server.py md5
  intacto.
- Latencias (a): ui-updates 168,0 ms, access/status 129,3 ms, OPTIONS
  3,3 ms. Latencias (b): ui-updates 210,6 ms, access/status 128,5 ms,
  OPTIONS 2,5 ms. Líneas de log del clon: (a) 19, (b) 28 (17 pre-sesión:
  2 clave + 1 arranque + 1 health + 13 sondas; 5 sesión; 6 probes
  autoblur). electron.log 92 líneas no vacías en ambas.
- **CAMBIO (§3.12 del informe de sesión): el `device_id` /
  `install_id` CAMBIA de `27af5841…` (v35–v38, 8 pasadas) a
  `987207e7f69fd061bd1a01e929f990ea`** — idéntico en (a) y (b), tanto
  en `sesion_acceso` (access/status) como en el payload de
  `ui-updates` (`install_id`), y guardado en el Local Storage del
  cliente (leveldb del userData post-(b)). El `userdata-prev` de la
  pasada (a) aún contiene `27af5841…` (resto de v38 (b)). Causa NO
  VERIFICADA (precedente v35; el cliente es idéntico — mismo
  `packed/`, mismo asar md5 — y el clon no genera el id, solo lo
  almacena; el cambio es ambiental, no del clon). Se vigila en v40.
- **2ª absoluta (b) +25,184 s: 0,156 s bajo la banda** 25,34–30,00 s
  (solo observación, decisión v24, sin valor de pasa/falla).
  Precedente: v24b cayó en +25,337 s (0,003 s bajo la banda); v39b
  es la mayor excursión bajo la banda desde v24. No reabre la
  clasificación.
- Detalle completo en `cliente-local/sesion-v39/informe-sesion-v39.md` y
  `silencio-189-v39.md`.

## 2. Bloque 4 — feed R2 + Clerk, vigesimotercera ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente

Ventana 2026-12-06 22:33:25–22:33:42 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **24ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 16:25:11 GMT` (retrocede a una generación anterior
  servida por otro PoP; v38: 18:39:38 GMT, LAX), PoP DEN,
  `CF-Cache-Status: HIT`. K02 environment 9.510 B raw
  `17a4a508` — LM `Sun, 06 Dec 2026 22:33:35 GMT` (nueva generación; v38:
  21:55:30 GMT), PoP MIA, `CF-Cache-Status: HIT` (v38: EXPIRED). K03 bundle 5.125.12
  320.433 B `905c8681`, mismo ETag. K08 404 19 B `b16e1576`, K09 302 74 B
  `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `6527cebf3c76` (v38 `a12b4481e17a`) —
  solo el id efímero (`client_3N7NQxQGeeBDGgnFD1pCbErUMIm` →
  `client_3N7S4AVKLK2LE55hkLpFEB6H5kU`) + timestamps (1796594133490 →
  1796596418370); **normalizado byte-idéntico a v38**.
- **`X-Clerk-Cell` sigue AUSENTE en v39: 0 ocurrencias en las 6
  respuestas Clerk** (2ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v38, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (`grep Bearer`/`eyJ`:
  0). `pk_live` en K03 = 1 (prefijo literal, sin valor).
- Comparación vs clon v38 (puerto 18097, PID 2215, parado después;
  puerto libre): **16/16 rutas byte-idénticas a la comparación de v38**
  (0 rutas distintas vs `clon-comparacion-v38.json`).
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propio
  27.150 B (situación conocida, sin parche).
- Detalle en `feed-clerk-v39/informe-feed-clerk-v39.md` y
  `k07-efimero-v39.md`. Trabajo en `feed-clerk-v39/` (scripts copiados de
  v38 con sed; etiquetas actualizadas "clon v37"→"clon v38",
  "dexter-clon-backend-v37"→"dexter-clon-backend-v38").

## 3. Bloque 5 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-06 22:32:55 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":31033,"release":"fc04fdd"}`,
71 B. Re-verificado 22:47:00 UTC: uptime 31.877 s, 71 B (medido dos
veces con `curl` y una con Python: cuerpo exacto de 71 B, sin salto
de línea final). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).
`/widgets/health` sin clave → 401, 38 B (sin cambio).

## 4. Bloque 2 — callbacks OAuth de Discord y Twitch (B271/B272)

### 4.1 Las rutas entran en el router como documentadas

- **B271 `GET /discord/oauth/callback`** (raíz, sin /v1; params
  code/state/iss/guild_id/permissions) y **B272
  `GET /auth/twitch/callback`** (raíz, sin /v1; params
  code/scope/state). Los `code` son de un solo uso, caducan en ~10 min
  y necesitan el client secret de Dexter — no reutilizables, **no se
  guarda ningún valor**.
- Estado **inferido** en ambos ficheros (precedente B265–B269: todo
  `sin_implementar` es inferido; la ruta y los parámetros se
  observaron en vivo, pero la respuesta no) + implementacion
  **sin_implementar**, local False, **sin respuesta inventada**: la
  ruta no tiene `local_path` y cae en el 404 NestJS (verificado por
  sonda post-parche: con clave 404 94 B / 92 B; sin clave 401
  `MISSING_API_KEY` por la puerta global).
- Router **306 → 308** (locales 283, sin_local 23 → 25;
  sin_implementar 5 → 7). endpoints.json: inferido 142 → 144,
  observado 164; por_grupo backend 280 → 282; por_metodo GET 104 →
  106; sin_literal 6 → 8. endpoints-estado.json: inferido 141 → 143,
  observado 165; la deriva U01 (1) se mantiene, sin tocar.
- `_local_path` gana una rama por **ruta exacta** para las dos rutas
  (devuelve la ruta sin prefijo `/v1`). NO por prefijo `/discord/` ni
  `/auth/`: B86 `/discord/oauth/start` y B78/B80 `/auth/*/login-url`
  ya enrutan bajo `/v1/` y un prefijo genérico las rompería
  (verificado: B78 201, B80 201, B86 200 tras el parche). La rama
  queda dormida mientras B271/B272 sean `sin_implementar`
  (early-return `None` antes de llegar a ella) y documenta el
  enrutado para cuando dejen de serlo — como el `/public/` de B270
  en v38. test_69 fija que B78/B80/B86 no cambian de ruta local.

### 4.2 La lista de 32 scopes de Twitch — VERIFICADA en v39

En v38 la lista quedó citada como anotada en
`ENTRADA-v26-captura.md` pero **NO VERIFICADA**: ese fichero tenía
mtime 21:13 (anterior a las URLs de las 23:21/23:26 CET) y no
contenía ni "callback" ni la lista. En v39 el fichero tiene mtime
22:27 y **SÍ contiene la lista exacta de 32 scopes** (sección 5) y
la sección 4 del callback de Discord — verificado por `grep -c`
y lectura completa. La lista (nombres de permisos públicos, no
secretos) está en `callbacks-oauth-v39.md` y en las notas de B272,
copia literal del fichero (32 nombres, mismo orden): user:read:email,
moderation:read, moderator:read:chatters, chat:read, chat:edit,
channel:read:subscriptions, channel:manage:broadcast,
channel:read:editors, moderator:manage:banned_users,
moderator:manage:chat_messages, moderator:manage:chat_settings,
channel:manage:vips, channel:read:vips, clips:edit,
channel:edit:commercial, moderator:read:moderators,
channel:manage:raids, moderator:manage:announcements, channel:bot,
bits:read, moderator:read:followers, channel:moderate,
moderator:read:blocked_terms, moderator:read:unban_requests,
moderator:read:warnings, moderator:read:vips,
channel:manage:moderators, channel:manage:predictions,
channel:read:predictions, channel:manage:schedule, channel:read:goals,
channel:read:hype_train. test_69 extrae la línea del doc y afirma
32 scopes.

### 4.3 Qué queda NO VERIFICADO (callbacks)

- La respuesta real de ambos callbacks (redirect con qué cuerpo /
  status / Location): no observada; solo la URL de entrada.
- El intercambio `code` → token con Discord/Twitch: exige los
  client secrets de Dexter; no observable sin ellos.
- Si el backend valida `state`/`iss`/`guild_id`/`permissions` y
  cómo: no observable sin una captura del callback.

## 5. Parches aplicados (coordinador)

`aplicar-parche-v39.py` (escrito directamente, no derivado del
generador de v38: el alcance era pequeño — 2 entradas de spec, 1 doc,
6 reemplazos en server.py, tests y README — y el generador de v38
tiene 1.271 líneas; el script es reproducible y autónomo, con
backups `.v38` y asserts de verificación; la lección del span
fallido de esta versión queda en §10). Backups `.v38` verificados
(md5 idénticos a los pre-parche).

- P1 spec: B271 + B272 nuevos (estado inferido,
  implementacion sin_implementar, local False) + entradas en
  `discrepancias_sin_literal`; totales recomputados (308; backend
  282; inferido 144/143; GET 106; sin_literal 8).
- P2 doc nuevo: `callbacks-oauth-v39.md` (B271/B272 + 32 scopes +
  verificación de la lista + por qué la rama es por ruta exacta).
  Los docs `silencio-189-v39.md` y `k07-efimero-v39.md` ya existían
  (bloques 3 y 4, anteriores al parche) y no se tocan aquí.
- P3 server.py (VERSION + gate + `_local_path` exacto + asserts 308).
- P4 tests (literales de cabecera v38→v39, count=18 verificado con
  `grep -c`; test_13 router 308; total 306→308 en test_49..test_65 +
  test_67, count=18; comentarios "Y el router sigue en 305"→308,
  count=17; test_15: 23→25 sin local + B271/B272 en la lista; nuevo
  test_69; run_tests.py 306/306→308/308 y prosa obsoleta corregida
  con las cifras reales de v39: 143/308 RECONSTRUIDAS, 165/308 con
  base observada, release fc04fdd).
- P5 README (título v39 + intro = 308 endpoints + meta-endpoints 308
  + párrafo v39).
- Sondas post-parche (clon v39, puerto 18099, parado al final por PID
  exacto 5771): /health 200, 72 B, fc04fdd; B271 404 NestJS 94 B /
  B272 404 NestJS 92 B (con clave; sin clave 401); B78 201 / B80 201
  / B86 200 (sin regresión); B198 409 41 B; B270 200 `{"ok": true}`;
  B90 ticket de 22 caracteres nanoid; B146 sin Auth 500 37 B / con
  Auth 200; B114 flow kick_not_connected; router 308/283/25.

## 6. Cambios en v39 (ficheros)

- `server.py`: 2.663 líneas (v38: 2.655), md5
  `9ab30b9b1a30afb44c9f056da3b1d5b6`, sha256 `d81c358e53c1…`,
  VERSION = "dexter-clon-backend-v39" (línea 84),
  `assert len(ROUTES) == 308` (línea 672).
- `tests/test_server.py`: 2.813 líneas, md5
  `0f29480229a31b956e3cc81aa3fcf942`, 69 tests (test_01..test_69).
- `tests/run_tests.py`: md5 `52224d78df8ecd335f4ea46b46c62dd9`,
  prosa corregida (143/308, 165/308, fc04fdd).
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints).
- `endpoints-estado.json`: md5 `87382e8cd1da12cf06de71aa6de9f621`.
- `README.md`: md5 `4a6fbfde73ed0dbc6761e8084a6e4cca`.
- `tests/RESULTADOS.md`: md5 `a52f80f64720b673b33f5038beb71852`,
  121/121 PASS, 27.380 B.
- Docs nuevos: `callbacks-oauth-v39.md`, `silencio-189-v39.md`,
  `k07-efimero-v39.md`,
  `cliente-local/sesion-v39/informe-sesion-v39.md`,
  `feed-clerk-v39/informe-feed-clerk-v39.md`,
  `replay-v11/resultados-replay-v39.json`,
  `aplicar-parche-v39.py`.

## 7. Tests

**121/121 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~69 s):
69 servidor + 28 realtime + 24 STRICT_AUTH. Nuevo test_69
(callbacks B271/B272 documentados + 404 NestJS + B78/B80/B86 sin
cambio + 32 scopes).

Primera aplicación del parche falló en P4 (ver §10); tras restaurar
desde los backups `.v38` y reaplicar limpio: **121/121 PASS a la
primera** (sin fallos de tests). Nota: en la salida del run aparece
un `ConnectionResetError` del servidor HTTP (un cliente de test
cierra la conexión a mitad de petición) — ruido del servidor, sin
efecto en el veredicto; no aparece en RESULTADOS.md.

## 8. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 270/8/18, dev 112/166/18 — idénticos a v38** (592 filas en ambas
versiones; server sha256 v39 `d81c358e53c1…` vs v38 `e64e7435b86b…`).
51 filas cambian algún campo en dev (49 `sha_clon`/`cuerpo_clon_resumen`
por UUIDs aleatorios que el clon genera por petición, 1 motivo, 2
`rl_clon_reset` por el paso del tiempo) — **0 cambios de clase**.
B90 strict sigue EXACTO (el replay normaliza el ticket). B91/B91a siguen
DIVERGENTE en ambos modos (real 0 B vs clon 37 B — divergencia confirmada y
documentada). B270/B271/B272 no aparecen en el replay (sin referencia de
sondeo). **No se fuerzan los números.**

## 9. Qué sigue NO VERIFICADO (acumulado)

- **Claves de terceros (Bloque 1): siguen sin llegar** (re-comprobado
  al arrancar v39 y antes de empaquetar: ninguna variable
  OPENAI/INWORLD/XAI/CLERK en el entorno; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  (gpt-4o-transcribe), TTS (inworld-tts-1.5-mini, voz Mark), realtime
  xAI ni login Clerk real contra el clon. Quedan para v40, cuando
  javier las dé por variables de entorno / Secure Vault (nunca por
  chat). El clon sigue en modo local con mocks documentados.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
- **device_id/install_id sigue sin verificar**: 0 llamadas a access/status,
  C07, ui-updates, screen-watch en las 3 capturas (la app ya estaba
  desbloqueada antes de cada captura). El valor `987207e7…` es nuevo
  en v39 (antes `27af5841…` 8 pasadas); su origen real no está
  verificado y la causa del cambio tampoco.
- **Voz (audio/WSS) no capturable por el método WinINET**: 0 flujos
  directos a OpenAI/Inworld/xAI, 0 websockets en las 3 capturas. Solo el
  lado backend de la voz quedó (transcript-turn, realtime/usage,
  realtime-context, dexter-chat/lines).
- **B73 contenido real no reproducible**: contexto largo generado por
  usuario (6.920–7.043 B, con hechos personales); el clon sirve
  `stream_manager: ""`.
- **B91 demo vs vacío**: el real envía 0 eventos en ventana tranquila
  (confirmado en directo); el clon mantiene eventos demo (necesarios para
  test_17 y para probar SSE). Divergencia confirmada, no un bug.
- **B48 `expected_revision` distinto**: caso 409 no observado; el clon
  ignora expected_revision.
- **B146 ambigüedad id-vs-auth**: la puerta por Authorization sigue el
  patrón de dualidad, pero la hipótesis alternativa (id existe) no está
  descartada.
- **B57 umbrales** (fps ratio ≥0,9, dropped==0, congestion <1): una sola
  muestra sana; no verificados.
- **B104 no acumula el thread**: lines devuelve written true sin poblar
  el thread N05 (gap documentado).
- **B196 cuerpo de Pro de pago**: todo lo observado es TRIAL (subscription
  null); el cuerpo de pago sigue inferido.
- **Callbacks OAuth Discord/Twitch** (§4.3): respuesta real no
  observada; canje del `code` no observable sin los client secrets.
- **K07 / X-Clerk-Cell**: vigilar en la próxima ventana si la cabecera
  vuelve (ausente 2ª ventana consecutiva).
- **JWKS 25ª ventana** en v40; sesión vs v39 (¿se mantiene
  `987207e7…` 3ª/4ª pasada? ¿la 2ª absoluta vuelve a la banda?).
- **B47/B48 con patch vacío/inválido** devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v39, no tocada).
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 10. Incidencias

- **Parche v39, primera aplicación:** falló en P4, en el assert del
  span de la prosa de `run_tests.py` (`"186/305" in old_prosa`). Causa:
  `span_replace` conserva el ancla de inicio en el fichero y mi bloque
  nuevo re-incluía la primera línea de la prosa — el fichero quedó con
  la línea vieja duplicada. Siguiendo el precedente de v37/v38, TODOS
  los ficheros se restauraron desde los backups `.v38` (md5 verificados
  de vuelta a los originales v38: server.py `fcbed55b…`,
  test_server.py `f4f209d3…`, endpoints.json `7fdec8c7…`,
  endpoints-estado.json `8fae7f54…`, run_tests.py `fb9c5f18…`),
  se corrigió el generador (el bloque nuevo del span de prosa ya no
  re-incluye la primera línea — esa línea se sustituye antes con un
  `replace()` aparte, como la línea `def` de test_13 — y el assert
  comprueba `"119/305"` y `"8effdc3"`), se regeneró y se reaplicó
  limpio. **Lección v39 (generador): `span_replace` conserva el ancla
  de inicio — el bloque nuevo NO debe re-incluirla; si el bloque
  nuevo necesita cambiar la primera línea, sustituirla antes con un
  `replace()` aparte.**
- **Sesión v39, sin incidencia:** `rsync -a` desde el montaje y
  `sed -i` en los scripts (lección v38 aplicada); ambas pasadas
  limpias al primer intento.
- **MEMORY.md no cambió durante v39** (sin llegadas nuevas de javier
  durante la versión; las claves siguen pendientes).
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 11. Integridad de v1–v38 (re-verificada en v39)

Re-verificación 2026-12-06 22:54 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 38 ZIPs de `~/workspace/your_files/`
(v1–v38): **38/38 OK, 0 corruptos**. md5 re-verificados coinciden con los
entregados (v38 `d4f2b46d7b4e0729750a950b26e30cbb`, 295 archivos).
Captura total intacta: `dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
Capturas Pro en disco (md5 re-verificados en v38, sin cambios desde
entonces): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 12. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v39-20261206.zip`, generado por
`tools/package-v39.py` (derivado de `tools/package-v38.py`). Contiene server.py v39 (md5
`9ab30b9b1a30afb44c9f056da3b1d5b6`, sha256 `d81c358e53c1…`, 2.663 líneas),
tests/ (RESULTADOS.md, 121/121 PASS), informe-v39.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 3 docs nuevos de v39
(callbacks-oauth-v39, silencio-189-v39, k07-efimero-v39),
informes de sesión y feed-clerk v39, resultados-replay-v39.json y la
herramienta de parche v39. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP completo (sin
placeholders — verificado por lectura directa del contenido del ZIP).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB) ni la BD: se referencian por ruta (ver
README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
