# Informe v41 — clon Dexter backend

## Resumen

v41 es una versión **con cambio de comportamiento deliberado**
(router **308/308**, tests **122/122 PASS**): los callbacks OAuth
**B271/B272 pasan de `sin_implementar` a `501_sin_clave`** con canje
real del `code` tras clave, y el bloque 1 Kortex AI queda cableado.
**Clerk queda completo**: la secret key llegó durante v41 (chat
00:29 CET + `clerk.txt` actualizado 00:30 CET, 283 líneas) y se
verificó en vivo contra la Backend API (**200**, instancia
`ins_3N719aulnRvgItgvm0SCtAG6WaR`, `development`). Sesión 3.5.4 vs
clon v40, DUR=195: **sin regresión, silencio ≥189 s en ambas pasadas
(17ª vez consecutiva)**; gaps 19,092/18,634 s (en rango; mínimo de
la serie sigue 17,539 s de v24a). El `device_id`/`install_id` **se
MANTIENE en `987207e7…`** (5ª/6ª pasada consecutiva). La 2ª consulta
absoluta (b) **se mantiene en la banda** (+26,766 s). Feed + Clerk,
25ª ventana: **sin cambios reales de cuerpo** (3.5.4; JWKS 26ª
ventana sin rotación), pero **`X-Clerk-Cell` sigue AUSENTE** (4ª
ventana consecutiva). `/health` en vivo sigue `fc04fdd` (23:18:29
UTC, uptime 33.766 s; 71 B). Replay post-parche idéntico a v40:
strict 270/8/18, dev 112/166/18. **OpenAI y xAI siguen sin llegar.**

**Actualizaciones de javier durante v41 (2026-12-07 00:25/00:29/00:30 CET):**
(1) pegó en el chat la Publishable key de Clerk (`pk_test_…`,
pública por diseño): es la MISMA que ya estaba en `clerk.txt`
(desarrollo, app `app_3N719bM3IxLlBwCaod23BVg2qfc`); **confirmado:
el clon NO la tenía configurada** — sirve el Clerk capturado de
Dexter, no el de Kortex (0 ocurrencias de `pk_test_`/`pk_live_` y 0
de la app ID en `server.py`); en v41 queda cableada como variable
de entorno `CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID` (presencia en
`/__clon/info`, sin valores). (2) pegó la Secret key (`sk_test_…`,
desarrollo): guardada por el padre en
`~/workspace/dexter-clon/docs-servicios/.env.clerk` (151 B, modo
600, junto a la publishable key) — **su valor NUNCA se reproduce en
ningún informe, log, código ni ZIP** (solo nombre de variable y
resultado apto/no apto). (3) subió `clerk.txt` actualizado (283
líneas, md5 `fcf3fe6b…`): ahora SÍ trae la secret key; huella sha256
`32a99b633cce3e3d…` — **coincide con la guardada en `.env.clerk`:
es la MISMA clave, no una rotación**. **Recomendación pendiente:
rotarla en el Dashboard de Clerk por haber pasado por el chat y
enviar la nueva como archivo.** **REGLA DURA: ningún valor secreto
(keys, client secrets, tokens, base64) se copia en el clon, en
informes ni en ZIPs — solo nombres de variables de entorno.** Los 6
ficheros en bruto de `docs-servicios/zip/` NO van en el ZIP.

**Objetivo rector (javier, 2026-12-06 22:46 CET, reafirmado
2026-12-07 00:13 CET): CLON EXACTO 100% REAL E IDÉNTICO, backend
real y frontend iguales.** Techo honesto ya dicho: el código
fuente original, el código del backend y la DB real no existen en
público y no se pueden capturar — el clon es reconstrucción del
comportamiento (respuestas exactas) + el frontend ES el cliente
real (mismo asar) apuntado al clon. **Claves (2026-12-06 22:55
CET):** javier dará las claves (OpenAI/Inworld/xAI y, si quiere
login real, su propia app Clerk) NUNCA por chat: por variables de
entorno / Secure Vault. Nunca su login de Dexter ni contraseñas. El
clon arranca sin ellas en modo local.

## 1. Bloque 1 — docs de servicios Kortex AI + Clerk completo (CON cambio)

La salida sanitizada del analizador **LLEGÓ durante la sesión
(a)** (23:22 UTC): `docs-servicios/INFORME-servicios.md` (16.927 B
+ addendum 00:30 CET) y `.env.example` (3.199 B, solo placeholders).
Resultado: **5 de 6 servicios verificados en vivo (solo lectura, 0
cambios)** — Telegram (@kortex_copilot_bot, `getMe` 200), Discord
(Kortex AI, grant 200 + `/oauth2/@me` 200), Twitch (grant 200 +
`validate` 200), Kick (KortexAI, grant 200 + `categories` 200),
Inworld (`GET /tts/v1/voices` 200, 447 voces); Clerk pendiente
entonces por falta de secret key. La secret key llegó después
(00:29/00:30 CET) y se verificó en v41 (§1.1).

### 1.1 Clerk — secret key verificada en vivo (solo lectura)

- `.env.clerk`: existe, 151 B, modo 600, 2 líneas —
  `CLERK_PUBLISHABLE_KEY` longitud 60, prefijo `pk_test_` ✓;
  `CLERK_SECRET_KEY` longitud 50, prefijo `sk_test_` ✓. Ninguna de
  las dos estaba en el entorno del proceso (verificado al arrancar).
- Verificación (`docs-servicios/verifica-clerk-v41.py`, vía curl —
  urllib agota el timeout contra el proxy, como en el analizador;
  la clave viaja solo por stdin del config de curl, nunca en disco,
  argv ni salida): `GET https://api.clerk.com/v1/instance` →
  **200**, `object: instance`, instancia
  `ins_3N719aulnRvgItgvm0SCtAG6WaR`, `environment_type: development`,
  `max_allowed_users: 100`. Detalle sanitizado en
  `docs-servicios/verificacion-clerk-v41.md` (0 valores secretos).
- `clerk.txt` actualizado: 283 líneas, md5 `fcf3fe6b…`, 1 ocurrencia
  de `sk_test_`, 0 de `pk_live_`/`sk_live_` (solo desarrollo). La
  huella de la clave coincide en ambos ficheros (misma clave, no
  rotación). **Clerk queda completo**: verificar JWTs y llamar a la
  Backend API ya son posibles de verdad (con la clave como variable
  de entorno, nunca en código ni ZIPs).
- **Publishable key del clon**: verificado por lectura de la
  configuración — `server.py` tiene 0 ocurrencias de `pk_test_`,
  `pk_live_` y de la app ID `app_3N719bM3IxLlBwCaod23BVg2qfc`: el
  clon sirve el Clerk capturado de Dexter (K02/K03 de la captura),
  no el de Kortex. En v41 la publishable key de Kortex queda
  cableada como `CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID` (presencia
  en `/__clon/info`); el cambio de Frontend API servida queda para
  cuando javier decida el override (v42).

### 1.2 Cableado v41 (código)

- **`/__clon/info` → `claves_configuradas`: 4 → 15 claves** (solo
  booleanos, nunca valores): `OPENAI_API_KEY`, `INWORLD_API_KEY`,
  `XAI_API_KEY`, `CLERK_SECRET_KEY` + 11 nuevas
  (`CLERK_PUBLISHABLE_KEY`, `CLERK_APP_ID`, `TELEGRAM_BOT_TOKEN`,
  `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`, `DISCORD_PUBLIC_KEY`,
  `DISCORD_BOT_TOKEN`, `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET`,
  `KICK_CLIENT_ID`, `KICK_CLIENT_SECRET`). Sin claves en el entorno,
  las 15 son `false` (test_25/test_70).
- **B271/B272 implementados (`501_sin_clave`, locales 283→285,
  sin_local 25→23)**: `GET /discord/oauth/callback` y `GET
  /auth/twitch/callback` ya no son `sin_implementar`. Sin `?code=` →
  400 `bad_body` (reconstruido; la respuesta real no se observó).
  Con `code` pero sin client secret/id → 501
  `sin_clave_configurada` (patrón `_voz_con_clave`). Con
  `DISCORD_CLIENT_SECRET`+`DISCORD_CLIENT_ID` (o `TWITCH_*`) → POST
  real al token endpoint del proveedor (`discord.com/api/oauth2/token`,
  `id.twitch.tv/oauth2/token`); en éxito 200 con resumen SIN tokens
  (los tokens nunca se devuelven ni se registran); en fallo del
  upstream → 502 `upstream_error`. Los tokens **no se persisten en
  v41** (TODO documentado en `integracion-kortex-v41.md`). Los dos
  callbacks quedan **exentos de la puerta X-API-Key** (como
  `/health`): Discord/Twitch redirigen un navegador, sin cabeceras
  de API. Verificado por smoke test (§7) y test_69/test_70.
- **`TWITCH_SCOPES_UNION` (35 scopes)** en `server.py` y en
  `/__clon/info` (`twitch_scopes_union` + `twitch_scopes_polls`
  opcionales): unión recomendada por el analizador (§3.5) — 30
  comunes Dexter/Kortex + `channel:bot` +
  `moderator:read:moderators` (solo Dexter) + `user:write:chat` +
  `user:bot` + `channel:read:moderators` (solo Kortex); opcionales
  de encuestas Kortex: `channel:manage:polls`, `channel:read:polls`
  (37 con polls).
- **Ya cableado antes de v41 (sin cambio)**: TTS Inworld real tras
  `INWORLD_API_KEY` (v17, `inworld-tts-1.5-mini`, voz Mark); STT
  OpenAI real tras `OPENAI_API_KEY` (B108); realtime xAI real tras
  `XAI_API_KEY` (B109); todos con 501 `sin_clave_configurada` sin
  la clave.
- **Documentación**: `docs-servicios/integracion-kortex-v41.md`
  (estado por servicio, qué cablea v41, cómo operar con variables
  de entorno, pendientes de javier). En el ZIP van también
  `INFORME-servicios.md`, `.env.example` y
  `verificacion-clerk-v41.md` (sanitizados, 0 valores secretos).
  NO van en el ZIP: `.env.clerk`, `verifica-clerk-v41.py` ni los 6
  ficheros en bruto de `docs-servicios/zip/`.
- **OpenAI y xAI siguen sin llegar** (re-comprobado al arrancar
  v41, antes de empaquetar y en el entorno: ninguna variable
  OPENAI/XAI; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe) ni
  realtime xAI contra el clon. Quedan para v42, cuando javier las
  dé por variables de entorno / Secure Vault (nunca por chat). El
  clon sigue en modo local con mocks documentados.

## 2. Bloque 2 — sesión packed 3.5.4 vs clon v40 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v41/` copiado de sesion-v40 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico excluidos `logs/`, 318 MB, asar
md5 `a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v41-backup`). Sin intento fallido en v41.
`sesion-v40/` intacto (solo `logs/tmp/norm-v40a.txt` y
`norm-v40b.txt` regenerados para la comparación de multisets).

- **Pasada (a) 23:19:24–23:22:58 UTC** (clon v40 PID 10376, sin clave):
  1er manifiesto +8,603 s, 2º +27,695 s, **gap 19,092 s**; silencio
  **[203,951, 204,951] s**; última línea Chromium +200,768 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **987207e7… (5ª pasada consecutiva)**. Sondas (a) 12/12 idénticas a v40
  normalizadas (salvo el timestamp de la línea de etiqueta).
- **Pasada (b) 23:24:19–23:27:53 UTC** (clon v40 PID 11267, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +8,132 s, 2º +26,766 s,
  **gap 18,634 s**; silencio **[204,286, 205,286] s**; última línea Chromium
  +201,200 s; Electron vivo en los 14 muestreos; `device_id`
  **987207e7… (6ª pasada consecutiva)**. Sondas (b) 13/13 idénticas a v40b
  (diff solo las 2 líneas de etiqueta v40b→v41b).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v40a/v40b idéntico salvo las 4
  líneas de ruta (sesion-v40→sesion-v41) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 17ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v40 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clon (b) parado por PID exacto 11267; puertos 18084/18087 libres;
  server.py md5 intacto.
- Latencias (a): ui-updates 216,7 ms, access/status 96,6 ms, OPTIONS
  2,8 ms. Latencias (b): ui-updates 271,9 ms, access/status 199,2 ms,
  OPTIONS 5,4 ms. Líneas de log del clon: (a) 19, (b) 27 (2 clave + 1 arranque + 13 sondas + 5 sesión + 6
  sondas AutoBlur post-sesión; igual que v40b).
  electron.log 92 líneas no vacías en ambas.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `987207e7f69fd061bd1a01e929f990ea`** —
  5ª/6ª pasada consecutiva con el nuevo valor de v39 (antes
  `27af5841…` en v35–v38, 8 pasadas). El `userdata-prev` de la pasada
  (a) ya contiene `987207e7…` (resto del userData de v40 (b)). Causa
  del cambio de v39 sigue NO VERIFICADA (precedente v35; el cliente
  es idéntico — mismo `packed/`, mismo asar md5 — y el clon no genera
  el id, solo lo almacena; el cambio es ambiental, no del clon). Se
  vigila en v42.
- **2ª absoluta (b) +26,766 s: SE MANTIENE EN LA BANDA** 25,34–30,00 s
  (solo observación, decisión v24, sin re-apertura). Precedente:
  v40b volvió a la banda con +26,179 s tras v39b (+25,184 s).
- Detalle completo en `cliente-local/sesion-v41/informe-sesion-v41.md` y
  `silencio-189-v41.md`.

## 3. Bloque 3 — feed R2 + Clerk, vigesimoquinta ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (4ª ventana)

Ventana 2026-12-06 23:21:36–23:21:51 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **26ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 11:48:28 GMT` (retrocede a la generación de
  v36, PoP ATL, `CF-Cache-Status: HIT`; v40: 13:47:07 GMT, SJC).
  K02 environment 9.510 B raw `17a4a508` — LM
  `Sun, 06 Dec 2026 23:21:44 GMT` (nueva generación; v40:
  23:03:42 GMT), PoP SJC, `CF-Cache-Status: HIT` (v40: LAX,
  EXPIRED). K03 bundle 5.125.12 320.433 B `905c8681`, mismo ETag.
  K08 404 19 B `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `5b3d51988f8c` (v40 `292e7ecba87e`) —
  solo el id efímero (`client_3N7VjCBEKifLApJJ81EVO4xiadf` →
  `client_3N7XvGWcGFxZGbEhwlZv8Qp1rUU`) + timestamps (1796598225343 →
  1796599307792); **normalizado byte-idéntico a v40**.
- **`X-Clerk-Cell` sigue AUSENTE en v41: 0 ocurrencias en las 6
  respuestas Clerk** (4ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v40, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (los 2 únicos `eyJ`
  del árbol son base64 dentro del cuerpo del manifiesto OTA U03,
  igual que en v40). `pk_live` en K03 = 1 (prefijo literal, sin valor).
- Comparación vs clon v40 (puerto 18097, PID 10979 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas byte-idénticas a la comparación de v40**
  (0 rutas distintas vs `clon-comparacion-v40.json`).
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propio
  27.150 B (situación conocida, sin parche).
- Detalle en `feed-clerk-v41/informe-feed-clerk-v41.md` y
  `k07-efimero-v41.md` (raíz del clon, lección v40). Trabajo en
  `feed-clerk-v41/` (scripts copiados de v40 con sed; etiquetas
  actualizadas "clon v39"→"clon v40",
  "dexter-clon-backend-v39"→"dexter-clon-backend-v40",
  "Vigesimocuarta"→"Vigesimoquinta").

## 4. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-06 23:18:29 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":33766,"release":"fc04fdd"}`,
71 B. `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
23:18:29 UTC). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).

## 5. Bloque 1 (continuación) — claves de terceros (OpenAI/xAI)

- **OpenAI (`OPENAI_API_KEY` — STT `gpt-4o-transcribe` + realtime) y
  xAI (`XAI_API_KEY` — realtime): siguen sin llegar**
  (re-comprobado al arrancar v41, antes de empaquetar y en el
  entorno: ninguna variable OPENAI/XAI; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT,
  TTS (Inworld sí tiene clave verificada, pero no puesta en el
  entorno del clon), realtime xAI ni login Clerk real contra el
  clon. Quedan para v42, cuando javier las dé por variables de
  entorno / Secure Vault (nunca por chat). El clon sigue en modo
  local con mocks documentados.
- **Inworld**: clave verificada en vivo por el analizador
  (`GET /tts/v1/voices` 200, 447 voces), pero **no puesta en el
  entorno del clon** (el valor vive solo en `inword.txt`; el cableado
  TTS real existe desde v17 y se activa exportando
  `INWORLD_API_KEY`). Con ella puesta, probar TTS real (voz Mark,
  `inworld-tts-1.5-mini`) contra el clon en v42.
- **Discord/Twitch/Kick/Telegram**: client secrets verificados en
  vivo por el analizador, pero **no puestos en el entorno del clon**
  (los valores viven solo en `docs-servicios/zip/*.txt`). El canje
  real B271/B272 se activa exportando `DISCORD_CLIENT_SECRET` /
  `TWITCH_CLIENT_SECRET` (+ IDs y redirect URIs). Sin ellos, el
  clon responde 501 `sin_clave_configurada` (test_69/test_70).

## 6. Parches aplicados (coordinador)

`aplicar-parche-v41.py` (escrito directamente, no derivado del
generador de v38: el alcance es mediano pero el script es
reproducible y autónomo, con backups `.v40` y asserts de
verificación; aplicado limpio al segundo intento — el primer
intento falló en P5 porque el ancla del párrafo v41 del README
aparece 2 veces en la misma línea (inicio y fin del párrafo v40);
restaurado desde los backups `.v40` (md5 verificados) y reaplicado
limpio con el ancla distinguida por `\n\n## Arranque rápido`).
Backups `.v40` verificados (md5 idénticos a los pre-parche:
server.py `5c901a1a…`, test_server.py `1299812a…`, run_tests.py
`d1e380c4…`, README.md `9e2e019c…`, endpoints-estado.json
`87382e8c…`).

- P1 server.py (VERSION v40→v41 + entrada v41 en el comentario de
  historial; ESPECIAL += B271/B272; `TWITCH_SCOPES_UNION` 35 +
  `TWITCH_SCOPES_POLLS` 2; `/__clon/info` claves 4→15 + scopes;
  método `_oauth_callback` + rama en `_especial`; callbacks exentos
  de la puerta X-API-Key; comentario `_local_path` actualizado).
- P2 endpoints-estado.json (B271/B272 `sin_implementar`→
  `501_sin_clave`, `local` false→true; resumen `501_sin_clave`
  2→4, `sin_implementar` 7→5, `local_http` 283→285).
- P3 tests/test_server.py (18 literales de cabecera
  `dexter-clon-backend-v40`→v41 + 18 comentarios "La cabecera del
  clon ya dice v40."→v41; `start_server` limpia las 11 vars nuevas
  de Kortex; test_13 283/25→285/23 + conteos; test_14 282→284
  requests; test_15 25→23 sin local sin B271/B272; test_69
  reescrito (implementados 501_sin_clave); test_70 nuevo (Kortex +
  Clerk completo)).
- P4 tests/run_tests.py (prosa 282/282→284/284, 283→285 locales,
  "endpoints-estado.json v40"→v41).
- P5 README.md (título v40→v41 + párrafo v41 con las cifras reales
  de esta versión).
- Sin cambios en endpoints.json (router 308; locales 283→285 por
  B271/B272, sin_local 25→23; inferido 143, observado 165 — iguales
  a v40).

## 7. Cambios en v41 (ficheros)

- `server.py`: 2.788 líneas (v40: 2.663), md5
  `bde5a854cd9b81f633bc1807597ba4e0`, sha256 `d4720c732c075203…`,
  VERSION = "dexter-clon-backend-v41" (línea 84),
  `assert len(ROUTES) == 308` (línea 680).
- `tests/test_server.py`: 2.868 líneas, md5
  `0257e4684a62686b1e0a326c87cd52cd`, 70 tests (test_01..test_70).
- `tests/run_tests.py`: md5 `3e50795cae629a480b1697600287897e`,
  prosa con "endpoints-estado.json v41" y 284/284 requests.
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v40).
- `endpoints-estado.json`: md5 `1c19b12602411599d47cf10b63019b2e`
  (B271/B272 501_sin_clave; locales 285).
- `README.md`: md5 `d994c14dd39666098738f2d1b3c06360`
  (título v41 + párrafo v41).
- `tests/RESULTADOS.md`: md5 `8fa6150e628e24a423223de145685a4b`,
  122/122 PASS.
- Docs nuevos: `silencio-189-v41.md`, `k07-efimero-v41.md`,
  `cliente-local/sesion-v41/informe-sesion-v41.md`,
  `feed-clerk-v41/informe-feed-clerk-v41.md`,
  `docs-servicios/integracion-kortex-v41.md`,
  `docs-servicios/verificacion-clerk-v41.md`,
  `docs-servicios/verifica-clerk-v41.py` (no va en el ZIP),
  `replay-v11/resultados-replay-v41.json`,
  `aplicar-parche-v41.py`.
- En el ZIP van además, sanitizados: `docs-servicios/INFORME-servicios.md`
  (17.434 B, con addendum 00:30 CET) y `docs-servicios/.env.example`
  (3.199 B, solo placeholders). NO van: `.env.clerk`,
  `verifica-clerk-v41.py` ni los 6 ficheros en bruto de
  `docs-servicios/zip/`.

## 8. Tests

**122/122 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~72 s):
70 servidor + 28 realtime + 24 STRICT_AUTH. Un test nuevo en v41
(test_70: Kortex + Clerk completo) y test_69 reescrito; test_13/
test_14/test_15 actualizados a 285 locales / 284 requests / 23 sin
local. La suite pasa a la primera tras el parche. Nota: en la
salida del run puede aparecer un `ConnectionResetError` del servidor
HTTP (un cliente de test cierra la conexión a mitad de petición) —
ruido del servidor, sin efecto en el veredicto; no aparece en
RESULTADOS.md.

Smoke test previo a la suite (clon v41 en 18098, parado por PID
exacto 12674): `/__clon/info` 15 claves todas `false`, scopes 35,
polls 2; B271 sin `code` y sin clave → 400; B272 con `code` sin
clave → 501 `sin_clave_configurada`; B271 con `code` + X-API-Key →
501. La puerta exenta de callbacks funciona (sin clave → 400, no
401).

## 9. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 270/8/18, dev 112/166/18 — idénticos a v40** (592 filas en ambas
versiones; server sha256 v41 `d4720c732c075203…` vs v40 `4577a4cd199bcf0c…`).
49 filas cambian algún campo en dev (49 `sha_clon`/`cuerpo_clon_resumen`
por UUIDs aleatorios que el clon genera por petición, 1 motivo) y 0
en strict — **0 cambios de clase**. B90 strict sigue EXACTO (el
replay normaliza el ticket). B91/B91a siguen DIVERGENTE en ambos
modos (real 0 B vs clon 37 B — divergencia confirmada y
documentada). B270/B271/B272 no aparecen en el replay (sin referencia
de sondeo). **No se fuerzan los números.**

## 10. Qué sigue NO VERIFICADO (acumulado)

- **OpenAI / xAI: siguen sin llegar** (re-comprobado al arrancar
  v41 y antes de empaquetar: ninguna variable OPENAI/XAI en el
  entorno; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe), TTS
  (Inworld sí tiene clave verificada, pero no puesta en el entorno
  del clon), realtime xAI ni login Clerk real contra el clon.
  Quedan para v42, cuando javier las dé por variables de entorno /
  Secure Vault (nunca por chat). El clon sigue en modo local con
  mocks documentados.
- **Canje real B271/B272 sin probar en vivo**: el código del canje
  existe y responde 501 sin clave, pero el intercambio real contra
  Discord/Twitch no se ha ejecutado (faltan los client secrets en
  el entorno del clon + las redirect URIs propias registradas).
  Queda para v42 cuando javier exporte las claves.
- **Clerk: rotación de la secret key pendiente** (pasó por el chat;
  javier debe rotarla en el Dashboard y enviar la nueva como
  archivo). Con la rotación, re-verificar la Backend API en v42.
- **Frontend API de Kortex**: el clon sigue sirviendo el Clerk
  capturado de Dexter; el override a la app de Kortex
  (`CLERK_PUBLISHABLE_KEY`/`CLERK_APP_ID`) queda para v42, cuando
  javier decida.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
- **device_id/install_id sigue sin verificar**: 0 llamadas a access/status,
  C07, ui-updates, screen-watch en las 3 capturas (la app ya estaba
  desbloqueada antes de cada captura). El valor `987207e7…` se
  mantiene en v41 (5ª/6ª pasada); su origen real no está
  verificado y la causa del cambio de v39 tampoco.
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
- **Callbacks OAuth Discord/Twitch** (B271/B272): respuesta real no
  observada; canje del `code` real no probado en vivo (falta la clave
  en el entorno + redirect URI propia). El 501/400 del clon es
  comportamiento documentado, no la respuesta real.
- **Twitch: confirmar que el Client ID es el de la app de Kortex**
  (el archivo no trae el nombre; la página pegada es de Dexter
  Forge). Discord: faltan scopes OAuth y bot token. Kick: falta
  redirect URI propia.
- **K07 / X-Clerk-Cell**: vigilar en la próxima ventana si la cabecera
  vuelve (ausente 4ª ventana consecutiva).
- **JWKS 27ª ventana** en v42; sesión vs v41 (¿se mantiene
  `987207e7…` 7ª/8ª pasada? ¿la 2ª absoluta se mantiene en banda?).
- **B47/B48 con patch vacío/inválido** devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v41, no tocada).
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 11. Incidencias

- **Parche v41, incidencia P5 (README) resuelta:** el primer intento
  falló porque el ancla "Tests 121/121, router 308/308." aparece 2
  veces en la misma línea (inicio y fin del párrafo v40); restaurado
  desde los backups `.v40` (md5 verificados) y reaplicado limpio con
  el ancla distinguida por `\n\n## Arranque rápido` (lección v39
  aplicada; nueva lección: `grep -c` cuenta LÍNEAS, no ocurrencias —
  verificar con `count()` en Python antes de fijar el ancla).
- **Sesión v41, sin incidencia:** `rsync -a` desde el montaje y
  `sed -i` en los scripts (lección v38 aplicada); ambas pasadas
  limpias al primer intento.
- **Comparación clon 18097:** el clon se arrancó con `&` en segundo
  plano de `muse.exec`; parado después por PID exacto del proceso
  `python3` (10979, no el PID del envoltorio bash 10977); puerto libre verificado.
- **Verificación Clerk, incidencia urllib resuelta:** `urllib` agota
  el timeout (20 s) contra el proxy al llamar a `api.clerk.com`
  (misma incidencia que el analizador en los POST a Discord/Twitch/
  Kick/Inworld); repetido con `curl -K -` (clave solo por stdin del
  config, nunca en disco/argv/salida) y pasó en <1 s con 200.
- **MEMORY.md cambió durante v41** (tres actualizaciones externas del
  contexto: servicios 5/6 verificados, publishable key pegada por
  javier, secret key guardada en `.env.clerk` + `clerk.txt`
  actualizado). Las tres se recogen en §1 y en `ENTRADA-v42.md`.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 12. Integridad de v1–v40 (re-verificada en v41)

Re-verificación 2026-12-06 23:38 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 40 ZIPs de `~/workspace/your_files/`
(v1–v40): **40/40 OK, 0 corruptos**. md5 re-verificados coinciden con los
entregados (v40 `f1ecab8dad57a509df33bfca541bbfb9`, 311 archivos).
Captura total intacta: `dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
Capturas Pro en disco (md5 re-verificados en v38, sin cambios desde
entonces): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 13. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v41-20261206.zip`, generado por
`tools/package-v41.py` (derivado de `tools/package-v40.py`). Contiene server.py v41 (md5
`bde5a854cd9b81f633bc1807597ba4e0`, sha256 `d4720c732c075203…`, 2.788 líneas),
tests/ (RESULTADOS.md, 122/122 PASS), informe-v41.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 6 docs nuevos de v41
(silencio-189-v41, k07-efimero-v41, informe-sesion-v41,
informe-feed-clerk-v41, integracion-kortex-v41,
verificacion-clerk-v41) + `docs-servicios/INFORME-servicios.md` y
`.env.example` (sanitizados), `ENTRADA-v41.md` y **`ENTRADA-v42.md`
DENTRO del ZIP** (lección v40: en v40 faltó la ENTRADA siguiente),
resultados-replay-v41.json y la herramienta de parche v41. Verificación:
`unzip -t` limpio (sin errores), `zipfile.testzip()` OK en memoria,
informe dentro del ZIP completo (sin placeholders — verificado por
lectura directa del contenido del ZIP, byte-idéntico al de disco) y
`ENTRADA-v42.md` presente dentro del ZIP. No incluye los 364 archivos
OTA (52 MB), los modelos ONNX, la copia parcheada del cliente (62 MB),
la BD, `.env.clerk`, `verifica-clerk-v41.py` ni los 6 ficheros en bruto
de `docs-servicios/zip/` (credenciales de javier, nunca en un ZIP): se
referencian por ruta (ver README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
