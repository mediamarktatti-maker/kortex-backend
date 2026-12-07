# Informe v40 — clon Dexter backend

## Resumen

v40 es una versión de **verificación sin cambio de comportamiento**
(router **308/308**, tests **121/121 PASS**). Sesión 3.5.4 vs clon
v39, DUR=195: **sin regresión, silencio ≥189 s en ambas pasadas
(16ª vez consecutiva)**; gaps 18,038/18,782 s (en rango; mínimo de
la serie sigue 17,539 s de v24a). El `device_id`/`install_id` **se
MANTIENE en `987207e7…`** (3ª/4ª pasada consecutiva). La 2ª consulta
absoluta (b) **vuelve a la banda** de observación (+26,179 s tras
caer 0,156 s bajo ella en v39b). Feed + Clerk, 24ª ventana: **sin
cambios reales de cuerpo** (3.5.4; JWKS 25ª ventana sin rotación),
pero **`X-Clerk-Cell` sigue AUSENTE** (3ª ventana consecutiva).
`/health` en vivo sigue `fc04fdd` (23:00:06 UTC, uptime 32.665 s;
71 B). Replay post-parche idéntico a v39: strict 270/8/18, dev
112/166/18. **Las claves de terceros siguen sin llegar**
(re-comprobado al arrancar v40 y antes de empaquetar); quedan para
v41.

**Actualización de javier (2026-12-07 00:13 CET, durante v40):**
reafirma el objetivo final — clon idéntico, lo más idéntico
posible, extracción forense de todo, TODO verificado y funcionando,
conexiones reales, documentación real, CERO errores; seguir sin
parar hasta una versión completamente igual; preparar todas las
conexiones posibles y toda la documentación posible; las claves API
las dará él al final y entonces todo debe funcionar al 100% sin
errores. **Novedad — credenciales/documentación de SUS servicios
(proyecto "Kortex AI"):** han llegado parte de ellas en
`~/workspace/dexter-clon/docs-servicios/zip/` — 6 ficheros
verificados presentes (solo presencia/tipo, nunca valores):
`clerk.txt` (21.796 B), `discord.txt` (1.011 B), `inword.txt`
(76 B), `kick.txt` (169 B), `telegram.txt` (644 B), `twitch.txt`
(6.234 B). Un analizador en paralelo prepara la config sanitizada
y el cableado de conexiones. **Su salida NO ha llegado antes de
empaquetar v40** (comprobado al arrancar y antes de empaquetar:
`docs-servicios/` contiene solo `zip/` con los 6 ficheros en
bruto); la integración (cableado de conexiones y documentación de
los servicios Clerk, Discord, Inworld, Kick, Telegram, Twitch,
listos para que al dar javier las claves al final todo funcione al
100% sin errores) queda para **v41+**. **REGLA DURA: ningún valor
secreto (keys, client secrets, tokens, base64) se copia en el clon,
en informes ni en ZIPs — solo nombres de variables de entorno.**
Los 6 ficheros en bruto NO se leyeron y NO van en el ZIP.

**Objetivo rector (javier, 2026-12-06 22:46 CET, reafirmado
2026-12-07 00:13 CET): CLON EXACTO 100% REAL E IDÉNTICO, backend
real y frontend iguales.** Techo honesto ya dicho: el código
fuente original, el código del backend y la DB real no existen en
público y no se pueden capturar — el clon es reconstrucción del
comportamiento (respuestas exactas) + el frontend ES el cliente
real (mismo asar) apuntado al clon. **Claves mañana (2026-12-06
22:55 CET):** javier dará las claves (OpenAI/Inworld/xAI y, si
quiere login real, su propia app Clerk) NUNCA por chat: por
variables de entorno / Secure Vault. Nunca su login de Dexter ni
contraseñas. El clon arranca sin ellas en modo local.

## 1. Bloque 2 — sesión packed 3.5.4 vs clon v39 (dos pasadas, DUR=195)

Setup: `cliente-local/sesion-v40/` copiado de sesion-v39 con
`rsync -a --no-owner --no-group` (lección v38 aplicada desde el
montaje: `diff` de `find` idéntico excluidos `logs/`, 318 MB, asar
md5 `a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`). Scripts renombrados con
`sed -i` (sin `sed > mismo-fichero`). `app-update.yml` cambiado a
`http://127.0.0.1:18087/prod` antes de la pasada (a) y restaurado a
`/updater` después de la (b) (`diff` limpio contra
`app-update.yml.v40-backup`). Sin intento fallido en v40.
`sesion-v39/` intacto (solo `logs/tmp/norm-v39a.txt` y
`norm-v39b.txt` regenerados para la comparación de multisets).

- **Pasada (a) 23:01:19–23:04:52 UTC** (clon v39 PID 6594, sin clave):
  1er manifiesto +9,649 s, 2º +27,687 s, **gap 18,038 s**; silencio
  **[202,571, 203,571] s**; última línea Chromium +199,919 s tras el último
  POST; Electron vivo en los 14 muestreos; `device_id`/`install_id`
  **987207e7… (3ª pasada consecutiva)**. Sondas (a) 12/12 idénticas a v39
  normalizadas (salvo la cabecera de versión v38→v39 y el timestamp
  de la etiqueta).
- **Pasada (b) 23:06:15–23:09:48 UTC** (clon v39 PID 7468, CON la clave
  fallback real extraída de main.js solo en memoria, sha256[:8] `933ad702`,
  longitud 14, valor nunca mostrado — mismo método que el sondeo
  `get_api_key()`): 1er manifiesto +7,397 s, 2º +26,179 s,
  **gap 18,782 s**; silencio **[204,907, 205,907] s**; última línea Chromium
  +201,579 s; Electron vivo en los 14 muestreos; `device_id`
  **987207e7… (4ª pasada consecutiva)**. Sondas (b) 13/13 byte-idénticas a v39b
  normalizadas (diff 0, 28 líneas).
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates` 200 con
  `app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
  364 ficheros, 52.408.703 bytes; `access/status` 200, 48 B exactos;
  `electron.log` 94 líneas, `proxy.ndjson` 7 eventos; 26 líneas ERROR,
  0 sentry, `music warmup skipped` 1; AutoBlur en frío 0 intentos.
  `state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
  Multiset Electron (a) vs (b) 0 líneas; vs v39a/v39b idéntico salvo las 4
  líneas de ruta (sesion-v39→sesion-v40) — comparado con
  `normaliza-electron.py` + `LC_ALL=C sort`. Eventos proxy idénticos. Gap
  mínimo de la serie sigue 17,539 s (v24a); gaps en rango, sin re-apertura
  de la clasificación de v19 (el gap es el único criterio; 2ª consulta
  absoluta en banda 25,34–30,00 s, solo observación). **Silencio ≥189 s
  establecido en ambas pasadas — 16ª vez consecutiva.** Probes post-sesión
  AutoBlur/B269/C07 6/6 con los shas de v20–v39 (B265 49f86dea, B266
  99284e92, B267 939e19a6, B268 49cc7f60, B269 00c4992f, C07 5f82b1bb).
  Clon (b) parado por PID exacto 7468; puertos 18084/18087 libres;
  server.py md5 intacto.
- Latencias (a): ui-updates 360,3 ms, access/status 199,1 ms, OPTIONS
  2,7 ms. Latencias (b): ui-updates 133,5 ms, access/status 142,5 ms,
  OPTIONS 2,6 ms. Líneas de log del clon: (a) 19, (b) 27 (21 pre-AutoBlur:
  2 clave + 1 arranque + 13 sondas + 5 sesión; v39b tenía 28 porque
  incluía además 1 `GET /health` previo que en v40b no se hizo).
  electron.log 92 líneas no vacías en ambas.
- **Seguimiento (§3.12 del informe de sesión): el `device_id` /
  `install_id` SE MANTIENE en `987207e7f69fd061bd1a01e929f990ea`** —
  3ª/4ª pasada consecutiva con el nuevo valor de v39 (antes
  `27af5841…` en v35–v38, 8 pasadas). El `userdata-prev` de la pasada
  (a) ya contiene `987207e7…` (resto del userData de v39 (b)). Causa
  del cambio de v39 sigue NO VERIFICADA (precedente v35; el cliente
  es idéntico — mismo `packed/`, mismo asar md5 — y el clon no genera
  el id, solo lo almacena; el cambio es ambiental, no del clon). Se
  vigila en v41.
- **2ª absoluta (b) +26,179 s: VUELVE A LA BANDA** 25,34–30,00 s
  (solo observación, decisión v24, sin re-apertura). Precedente:
  v39b cayó en +25,184 s (0,156 s bajo la banda, mayor excursión
  desde v24).
- Detalle completo en `cliente-local/sesion-v40/informe-sesion-v40.md` y
  `silencio-189-v40.md`.

## 2. Bloque 3 — feed R2 + Clerk, vigesimocuarta ventana: sin cambios reales de cuerpo; `X-Clerk-Cell` sigue ausente (3ª ventana)

Ventana 2026-12-06 23:03:33–23:03:48 UTC. 11/11 sondas, sin cambio de cuerpo.
Feed sigue 3.5.4 (no hay 3.5.5): latest.yml 357 B `dcee3111`,
latest-mac.yml 864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
latest-linux.yml 404 27.150 B `62c1c0b2`, HEAD instalador
`Content-Length: 115048880`, mismo ETag/LM.

- K01 JWKS 450 B `5d8dd15b` — **25ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 13:47:07 GMT` (retrocede a la generación de
  v30/v33, PoP SJC, `CF-Cache-Status: HIT`; v39: 16:25:11 GMT, DEN).
  K02 environment 9.510 B raw `17a4a508` — LM
  `Sun, 06 Dec 2026 23:03:42 GMT` (nueva generación; v39:
  22:33:35 GMT), PoP LAX, `CF-Cache-Status: EXPIRED`. K03 bundle
  5.125.12 320.433 B `905c8681`, mismo ETag. K08 404 19 B
  `b16e1576`, K09 302 74 B `15591e66` (misma Location).
- K07 `/v1/client` 300 B, raw sha `292e7ecba87e` (v39 `6527cebf3c76`) —
  solo el id efímero (`client_3N7S4AVKLK2LE55hkLpFEB6H5kU` →
  `client_3N7VjCBEKifLApJJ81EVO4xiadf`) + timestamps (1796596418370 →
  1796598225343); **normalizado byte-idéntico a v39**.
- **`X-Clerk-Cell` sigue AUSENTE en v40: 0 ocurrencias en las 6
  respuestas Clerk** (3ª ventana consecutiva sin ella; v37 la tenía
  en 5; K03 nunca). Cuerpos sin cambio; el clon nunca sirvió
  `X-Clerk-Cell`, así que sin parche. Se confirma la tendencia a
  retirada.
- Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk; líneas
  preservadas 34/34/23/35/26/25 (idénticas a v39, sin pérdida de
  líneas esta ventana); solo K07 tiene una línea real
  `Authorization:` redactada (1, el JWT anónimo efímero del cliente);
  0 `Authorization:` con valor en ningún fichero (`grep Bearer`/`eyJ`:
  0). `pk_live` en K03 = 1 (prefijo literal, sin valor).
- Comparación vs clon v39 (puerto 18097, PID 7940 del proceso
  `python3`, parado después por PID exacto; puerto libre):
  **16/16 rutas byte-idénticas a la comparación de v39**
  (0 rutas distintas vs `clon-comparacion-v39.json`).
  `/prod/latest-linux.yml`: clon 404 NestJS 93 B vs R2 404 propio
  27.150 B (situación conocida, sin parche).
- Detalle en `feed-clerk-v40/informe-feed-clerk-v40.md` y
  `k07-efimero-v40.md`. Trabajo en `feed-clerk-v40/` (scripts copiados de
  v39 con sed; etiquetas actualizadas "clon v38"→"clon v39",
  "dexter-clon-backend-v38"→"dexter-clon-backend-v39",
  "Vigesimotercera"→"Vigesimocuarta").

## 3. Bloque 4 — verificación en vivo de `/health`: release sigue `fc04fdd`

2026-12-06 23:00:06 UTC: raíz `/health` → 200,
`{"status":"ok","api_version":"v1","uptime_s":32665,"release":"fc04fdd"}`,
71 B. `/widgets/health` sin clave → 401,
`{"ok":false,"error":"MISSING_API_KEY"}`, 38 B (cuerpo verificado
23:11:51 UTC). Release sigue `fc04fdd`; sin parche en este punto.
El clon sirve 72 B por diseño (uptime propio de 6 dígitos, como el
real antes del redespliegue; el real con uptime de 5 dígitos mide
71 B — ver el comentario de `health_body()` en server.py).

## 4. Bloque 1 — claves de terceros + docs de servicios Kortex AI

- **Claves de terceros (OpenAI/Inworld/xAI, app Clerk): siguen sin
  llegar** (re-comprobado al arrancar v40, 23:00 UTC, y antes de
  empaquetar, 23:11:51 UTC: ninguna variable OPENAI/INWORLD/XAI/CLERK
  en el entorno; solo el falso positivo `JARVIS_TRACE_CONTEXT`). Sin
  ellas no hay pruebas reales de STT (gpt-4o-transcribe), TTS
  (inworld-tts-1.5-mini, voz Mark), realtime xAI ni login Clerk real
  contra el clon. Quedan para v41, cuando javier las dé por variables
  de entorno / Secure Vault (nunca por chat). El clon sigue en modo
  local con mocks documentados.
- **Docs de servicios Kortex AI (llegada 2026-12-06 ~22:49–23:04
  UTC, recogida en v40 por la actualización de javier 00:13 CET):**
  6 ficheros en `~/workspace/dexter-clon/docs-servicios/zip/`,
  verificados presentes por nombre + tamaño (contenido en bruto NO
  leído, ningún valor copiado): `clerk.txt` 21.796 B,
  `discord.txt` 1.011 B, `inword.txt` 76 B, `kick.txt` 169 B,
  `telegram.txt` 644 B, `twitch.txt` 6.234 B. Un analizador en
  paralelo prepara la config sanitizada y el cableado de conexiones.
  **Su salida NO estaba disponible antes de empaquetar v40**
  (comprobado: `docs-servicios/` contiene solo `zip/`; sin ficheros
  de salida sanitizada en `docs-servicios/` ni en el workspace del
  clon). La integración — cableado de conexiones y documentación de
  los servicios (Clerk, Discord, Inworld, Kick, Telegram, Twitch)
  listos para que, cuando javier dé las claves al final, todo
  funcione al 100% sin errores — queda para **v41+**, alimentada
  por la salida sanitizada del analizador (solo nombres de
  variables de entorno, nunca valores secretos). Los 6 ficheros en
  bruto NO van en el ZIP de v40.

## 5. Parches aplicados (coordinador)

`aplicar-parche-v40.py` (escrito directamente, no derivado del
generador de v38: el alcance era pequeño — VERSION + historial en
server.py, 18+18 literales en tests, 1 línea de prosa, título +
párrafo en README — y el script es reproducible y autónomo, con
backups `.v39` y asserts de verificación; aplicado limpio al
primer intento, sin la incidencia de span de v39). Backups `.v39`
verificados (md5 idénticos a los pre-parche: server.py
`9ab30b9b…`, test_server.py `0f294802…`, run_tests.py
`52224d78…`, README.md `4a6fbfde…`).

- P1 server.py (VERSION v39→v40 + entrada v40 en el comentario de
  historial de la línea 599).
- P2 tests/test_server.py (18 literales de cabecera
  `dexter-clon-backend-v39`→v40 + 18 comentarios "La cabecera del
  clon ya dice v39."→v40; test_69 intacto — el doc
  `callbacks-oauth-v39.md` es histórico).
- P3 tests/run_tests.py (prosa "endpoints-estado.json v39"→v40).
- P4 README.md (título v39→v40 + párrafo v40 con las cifras reales
  de esta versión).
- Sin cambios en endpoints.json / endpoints-estado.json (router 308;
  locales 283, sin_local 25, sin_implementar 7; inferido 144/143,
  observado 164/165 — iguales a v39).
- Sondas post-parche: el replay (§8) y la suite (§7) son la
  verificación; la comparación clon 16/16 del §2 se hizo contra el
  clon v39 antes del parche (el parche no toca ningún handler).

## 6. Cambios en v40 (ficheros)

- `server.py`: 2.663 líneas (igual que v38/v39), md5
  `5c901a1a8f2a89683ea1c9b4a82f9577`, sha256 `4577a4cd199bcf0c…`,
  VERSION = "dexter-clon-backend-v40" (línea 84),
  `assert len(ROUTES) == 308` (línea 680).
- `tests/test_server.py`: 2.813 líneas, md5
  `1299812a1d8b7722d1b4fae7561d7cb4`, 69 tests (test_01..test_69).
- `tests/run_tests.py`: md5 `d1e380c46ba8902402cbd33fcc6db6d2`,
  prosa con "endpoints-estado.json v40".
- `endpoints.json`: md5 `61fee7742ee39bcfd2896fa68baa8139` (308 endpoints,
  sin cambio vs v39).
- `endpoints-estado.json`: md5 `87382e8cd1da12cf06de71aa6de9f621`
  (sin cambio vs v39).
- `README.md`: md5 `9e2e019cd45d07c1b4fad4f387d0b3e5`
  (título v40 + párrafo v40).
- `tests/RESULTADOS.md`: md5 `60cf8a02c8026c4f106aebefc00eea12`,
  121/121 PASS, 27.380 B.
- Docs nuevos: `silencio-189-v40.md`, `k07-efimero-v40.md`,
  `cliente-local/sesion-v40/informe-sesion-v40.md`,
  `feed-clerk-v40/informe-feed-clerk-v40.md`,
  `replay-v11/resultados-replay-v40.json`,
  `aplicar-parche-v40.py`.

## 7. Tests

**121/121 PASS, 0 FAIL** (`python3 tests/run_tests.py`, ~74 s):
69 servidor + 28 realtime + 24 STRICT_AUTH. Sin tests nuevos en
v40 (sin endpoints nuevos ni cambios de comportamiento); la suite
pasa a la primera tras el parche. Nota: en la salida del run puede
aparecer un `ConnectionResetError` del servidor HTTP (un cliente de
test cierra la conexión a mitad de petición) — ruido del servidor,
sin efecto en el veredicto; no aparece en RESULTADOS.md.

## 8. Replay clon vs sondeo (post-parche)

`replay-v11/replay.py` (arranca/para el clon en 18081 dev y 18082 strict):
**strict 270/8/18, dev 112/166/18 — idénticos a v39** (592 filas en ambas
versiones; server sha256 v40 `4577a4cd199bcf0c…` vs v39 `d81c358e53c1…`).
49 filas cambian algún campo en dev (49 `sha_clon`/`cuerpo_clon_resumen`
por UUIDs aleatorios que el clon genera por petición, 1 motivo) y 0
en strict — **0 cambios de clase**. B90 strict sigue EXACTO (el
replay normaliza el ticket). B91/B91a siguen DIVERGENTE en ambos
modos (real 0 B vs clon 37 B — divergencia confirmada y
documentada). B270/B271/B272 no aparecen en el replay (sin referencia
de sondeo). **No se fuerzan los números.**

## 9. Qué sigue NO VERIFICADO (acumulado)

- **Claves de terceros (Bloque 1): siguen sin llegar** (re-comprobado
  al arrancar v40 y antes de empaquetar: ninguna variable
  OPENAI/INWORLD/XAI/CLERK en el entorno; solo el falso positivo
  `JARVIS_TRACE_CONTEXT`). Sin ellas no hay pruebas reales de STT
  (gpt-4o-transcribe), TTS (inworld-tts-1.5-mini, voz Mark), realtime
  xAI ni login Clerk real contra el clon. Quedan para v41, cuando
  javier las dé por variables de entorno / Secure Vault (nunca por
  chat). El clon sigue en modo local con mocks documentados.
- **Docs de servicios Kortex AI:** la salida sanitizada del
  analizador (config + cableado de conexiones Clerk/Discord/Inworld/
  Kick/Telegram/Twitch) NO ha llegado antes de empaquetar v40; la
  integración queda para v41+. Los 6 ficheros en bruto en
  `docs-servicios/zip/` no se leyeron y no van en el ZIP.
- **AutoBlur B265–B269: 0 llamadas en las 3 capturas** (Pro, mi-uso,
  directo con OBS en vivo). La vía ya no es el directo: es cuenta/backend
  (trial sin créditos comprables); siguiente prueba sería Pro de pago +
  horas compradas, decisión y gasto de javier. Siguen `sin_implementar`.
- **device_id/install_id sigue sin verificar**: 0 llamadas a access/status,
  C07, ui-updates, screen-watch en las 3 capturas (la app ya estaba
  desbloqueada antes de cada captura). El valor `987207e7…` se
  mantiene en v40 (3ª/4ª pasada); su origen real no está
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
  observada; canje del `code` no observable sin los client secrets.
- **K07 / X-Clerk-Cell**: vigilar en la próxima ventana si la cabecera
  vuelve (ausente 3ª ventana consecutiva).
- **JWKS 26ª ventana** en v41; sesión vs v40 (¿se mantiene
  `987207e7…` 5ª/6ª pasada? ¿la 2ª absoluta se mantiene en banda?).
- **B47/B48 con patch vacío/inválido** devuelve el objeto actual 200
  (comportamiento no verificado, documentado).
- Deriva U01 preexistente: `inferido` en `endpoints.json`, `observado` en
  `endpoints-estado.json` (no introducida por v40, no tocada).
- **Docker**: bloqueado en esta VM (dockerd arranca, `docker run` falla
  setns — documentado, no reintentado sin cambio de entorno).

## 10. Incidencias

- **Parche v40, sin incidencia:** aplicado limpio al primer intento
  (lección v39 aplicada: el script no usa `span_replace`; los
  reemplazos son por conteo exacto con asserts).
- **Sesión v40, sin incidencia:** `rsync -a` desde el montaje y
  `sed -i` en los scripts (lección v38 aplicada); ambas pasadas
  limpias al primer intento.
- **Comparación clon 18097:** el clon se arrancó con `&` en segundo
  plano de `muse.exec` (el `start-clon` de sesión no cubre 18097);
  parado después por PID exacto del proceso `python3` (7940, no el
  PID del envoltorio bash 7938); puerto libre verificado.
- **MEMORY.md cambió durante v40** (dos actualizaciones externas del
  contexto: hilos Dexter stack / backend-language, y la actualización
  de javier 00:13 CET con los docs Kortex AI). Ninguna cambia el
  alcance de v40; la segunda se recoge en §4 y en `ENTRADA-v41.md`.
- **Docker:** bloqueado en esta VM (documentado, no reintentado sin
  cambio de entorno).

## 11. Integridad de v1–v39 (re-verificada en v40)

Re-verificación 2026-12-06 23:01 UTC, con `zipfile.testzip()` en memoria
(sin extraer en /tmp) sobre los 39 ZIPs de `~/workspace/your_files/`
(v1–v39): **39/39 OK, 0 corruptos**. md5 re-verificados coinciden con los
entregados (v39 `39007966bdd8c51bd432fc12c5797952`, 304 archivos).
Captura total intacta: `dexter-captura-total-20261206.zip`, 5.708.831 B,
md5 `40be5a21ea2320a7385cd65d7e3f3154`, testzip OK, 1.505 archivos.
Capturas Pro en disco (md5 re-verificados en v38, sin cambios desde
entonces): `captura-pro/dexter-captura-pro.mitm` 10.575.847 B md5
`daf342157f90e7a12e9ff7e4622a7249`; `captura-pro/mi-uso-trafico.mitm`
13.886.835 B md5 `a51ee93f81fa4525b56a6c71f2f2bd17`;
`captura-pro/dexter-directo.mitm` 14.592.912 B md5
`5e31803045f875eb0abe706846e1f71f`.

## 12. Empaquetado

`~/workspace/your_files/dexter-clon-backend-v40-20261206.zip`, generado por
`tools/package-v40.py` (derivado de `tools/package-v39.py`). Contiene server.py v40 (md5
`5c901a1a8f2a89683ea1c9b4a82f9577`, sha256 `4577a4cd199bcf0c…`, 2.663 líneas),
tests/ (RESULTADOS.md, 121/121 PASS), informe-v40.md (este informe,
completo, sin placeholders), INDICE.md, MD5SUMS.txt, endpoints.json (308),
endpoints-estado.json, los 4 docs nuevos de v40
(silencio-189-v40, k07-efimero-v40, informe-sesion-v40,
informe-feed-clerk-v40), resultados-replay-v40.json y la
herramienta de parche v40. Verificación: `unzip -t` limpio (sin errores),
`zipfile.testzip()` OK en memoria, informe dentro del ZIP completo (sin
placeholders — verificado por lectura directa del contenido del ZIP).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB), la BD ni los 6 ficheros en bruto de
`docs-servicios/zip/` (credenciales de javier, nunca en un ZIP): se
referencian por ruta (ver README.md).

Nota de autorreferencia: el tamaño y el md5 del propio ZIP **no se escriben
en este informe**, porque el informe va dentro del ZIP y su contenido
determinaría su propio hash (un número aquí quedaría obsoleto en cuanto se
re-empaquetara). Tamaño y md5 del ZIP entregado constan en el **informe de
entrega del coordinador** (fuera del ZIP) y se verifican con `md5sum` sobre
el fichero entregado; los md5 de cada fichero contenido están en
`MD5SUMS.txt` dentro del ZIP.
