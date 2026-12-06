# Clon del backend de Dexter Copilot — v39

> **Despliegue en Railway:** ver [`DEPLOY-RAILWAY.md`](DEPLOY-RAILWAY.md)
> (repo https://github.com/mediamarktatti-maker/kortex-backend, rama
> `main`). Cambio único vs v39: `server.py` acepta `HOST`/`PORT`
> (Railway inyecta `PORT`; en local sigue `127.0.0.1:18080`).
> Excluidos del repo: `replay-v11/` y `feed-clerk-v*/` (historial, no código).

**RECONSTRUIDO, no el backend real.** Reimplementación local (Python 3 stdlib
únicamente, SQLite) del contrato v8 de 289 endpoints **+ 10 endpoints del JS
OTA 3.3.7 que no están en v8 (N01–N10) + AutoBlur B265–B268 (v19) + B269/C07 (v20) + B270 (v38) + B271/B272 (v39) = 308 endpoints**, con los hallazgos
de la captura total 2026-12-06 aplicados: cuerpos reales observados
(`access/status` 48 B, `ui-updates` 22 B, catálogo de 204 plantillas,
`/health` 72 B con release `fc04fdd` (actualizado en vivo v33; en la captura total era `8effdc3`)), matriz 200/400/404/500 del sondeo
directo y validación Zod observada en 60 endpoints. **v3 añade**: el sobre
OTA firmado servido en la ruta real del feed (`/prod/renderer/manifest.json`,
65.621 B — el cliente packed reproduce `main_mismatch` idéntico al real),
`ui-updates` con `stored` = nº de eventos, puente realtime/STT/TTS
(`realtime/`, con mocks locales), B97 voice-turn real con clave OpenAI, y
modo `STRICT_AUTH=1` que reproduce los 159 endpoints 401 con JWT Clerk RS256.
**v4 cierra dos NO VERIFICADO de v3 sin tocar el servidor**: el disparador
de la 2ª consulta del manifiesto OTA (foco de ventana + temporizador
`startup` de 20 s, verificado en vivo) y `GET /health` byte a byte (72 B,
solo `uptime_s` varía por ser un valor vivo), con `test_36` fijando la
plantilla. **v5 cierra dos NO VERIFICADO más**: el JWKS de Clerk
re-observado en vivo (byte a byte idéntico, sin rotación desde el 6 de
noviembre) y 3 bodies reales nuevos de `ui-updates`
(`dropped`/`unreadable`, `dropped`/`main_mismatch`,
`failed`/`never_started`, capturados plantando estado local), con
`test_37` que fija `stored:2` para los POST de 2 eventos. **v6
desbloquea B109**: la efímera xAI SÍ tiene endpoint público
(`POST api.x.ai/v1/realtime/client_secrets`, docs.x.ai) — la premisa
de v3 era falsa; `_b109_xai()` la acuña con `XAI_API_KEY` y
`mint_xai_ephemeral_key()` en el puente, con `test_38` + 2 tests de
mint contra mock local. **v7 cierra los dos bloques de fidelidad de
errores que quedaban**: B90 `POST /v1/events/ticket` sin sesión ya era
401 en modo `STRICT_AUTH=1` — solo faltaba el orden de claves del
cuerpo 401 (el real emite siempre `ok` primero); las 4 variantes de
`auth/401-observados.json` pasan a `ok`-first, con lo que los 158
endpoints strict son ahora byte-exactos, fijado por `test_40`
(comparación de bytes contra el cuerpo real de 40 B, sha256
`6a18b1b8…`); y el conjunto `S200_NO_AUTH` queda re-verificado 27/27
contra el sondeo (ningún otro endpoint devuelve 200 sin sesión fuera
de los clasificados; 43/43 200 clasificados, resto 0). **v8 aplica
`x-ratelimit-*` con regla determinista por clase de respuesta (266/266
sin excepciones: sin RL solo validación de esquema 400, 404 de router,
`stream-panel` y `/health` raíz) y límites por ruta (600 por defecto +
10 especiales: B109/B198/B201/B204/B238/B239 20, B111 30, B113 6, B196
60, B210 10; ventana fija 60 s, `test_42`); y sirve los `latest.yml` /
`latest-mac.yml` REALES del feed electron-updater (3.5.3, 357/864 B,
sha256 verificados) en las 4 rutas, con `latest-linux.yml` en 404 como
el real (`test_41`). **v9 es solo verificación, sin cambios de
código**: 429 NO OBSERVADA con 10 peticiones a B113 (el balanceador
reparte por instancia; un solo cliente no agota el bucket de 6),
S200 27/27 ESTABLE en segunda ventana (2026-12-06 11:30 UTC) y feed
R2 SIN CAMBIOS en 3.5.3. **v10 también es solo verificación, sin
cambios de código**: auditoría de `reprobe_curl.json` SIN discrepancia
real — `status_curl` engañoso (200) en 52/57, `status_curl_real` y
`status_lines` correctos en 57/57, correcciones aditivas aplicadas
(flag `status_curl_enganoso` en el JSON + los 57 `.curl-meta` y
parser de `reprobe_curl.py` corregido a la última línea HTTP) — y
sesión del cliente packed 3.5.3 contra el clon v8 VERIFICADA sin
regresión (manifiesto OTA ×2, gap 18,603 s, `main_mismatch`
byte-idéntico al real, 1 access/status 48 B, 1 ui-updates 200,
silencio ≥179 s; `x-ratelimit-*` sin efecto en el cliente);
`server.py` sin cambios desde v8 (md5
`1ce6217f…`), tests 94/94 re-ejecutados en verde. **v11 aplica los 5
parches del replay completo clon vs sondeo** (P1 `invalid_value` en
ausente solo en los 14 pares observados, P2 404 NestJS para `/v1/*`
fuera del router, P3 OPTIONS sin `Origin` → 400, P4 W01 → 404 vacío,
P5 página 404 HTML de R2 para fichero desconocido del updater):
strict 273 EXACTO / 3 CLASE / 2 DIVERGENTE (T01, T04, deliberados) /
18 NO_COMPARABLE; JWKS de Clerk sin rotación (byte-idéntico,
2026-12-06); `server.py` md5 `2ec63a5a…`, tests 95/95 en verde.
**v12 es solo verificación, sin cambios de código**: B178
registrado en `reprobe_curl.json` (57 → 58 entradas, `ms` null con
nota) + etiqueta `server_sha256` del replay corregida, y sesión del
cliente packed 3.5.3 contra el clon v11 VERIFICADA sin regresión
(manifiesto OTA ×2, gap 18,470 s, 1 access/status 48 B, 1 ui-updates
200, silencio ≥189 s; la diferencia cosmética `.env.local` de v10
queda cerrada); `server.py` sin cambios desde v11 (md5
`2ec63a5a…`), tests 95/95 re-ejecutados en verde. **v13 cierra el
ruido `log_message` (1 línea por petición) y el desync keep-alive**
(drenaje del cuerpo no leído en `_dispatch`/`do_OPTIONS`; la 2ª
petición de la misma conexión ya recibe su respuesta correcta en
vez del 501 espurio; replay strict 273/3/2/18 sin regresión) y
verifica el feed R2 SIN CAMBIOS en 3.5.3; `server.py` md5
`36180b74…`, tests 96/96 en verde. **v14 cierra los cuerpos
chunked** (decodificación RFC 9112 en `_read_body` + drenaje
chunked en `_drenar_cuerpo`; un POST chunked válido ya da 200/48 B
idéntico al control Content-Length y la siguiente petición
keep-alive recibe su respuesta correcta) y verifica S200 en
tercera ventana ESTABLE (27/27); replay strict 273/3/2/18 sin
regresión; `server.py` md5 `621bbd05…`, tests 98/98 en verde. **v17 cierra el mayor hallazgo
desde v8: puerta global `X-API-Key` previa al router** (401
`MISSING_API_KEY`/`INVALID_API_KEY`, 38 B; `/health` exento) **+
catch-all raíz 404 NestJS + exención SSE `/v1/events`**; replay
strict 273/3/2/18 sin regresión; Clerk públicos segunda ventana
(JWKS sin rotación, environment byte-idéntico, bundle 5.125.12).
**v18 actualiza el feed a Dexter 3.5.4** (publicado 2026-12-06
12:29 UTC; `latest.yml`/`latest-mac.yml` reales en las 4 rutas,
verificado en vivo dos veces) **y el intake Sentry responde `200
{}` como el real** (evidencia: tráfico v3, `flows.json` idx 50 +
`0049-resp.bin`); T02 sondado (401 byte-idéntico a T01), R01/R02
documentados sin clave (handshake WS sin respuesta; controles GET
405/401), U04 cubierto, U05 sin URL; sesión packed vs v17 sin
regresión en dos pasadas (con y sin clave real); replay strict
272/3/3/18 — U01a diverge solo porque la referencia del sondeo es
la 3.5.3 desactualizada. `server.py` md5 `1ec336af…`, tests 98/98
en verde. **v19 registra AutoBlur del cliente 3.5.4** (B265–B268:
`session/start`, `session/end`, `status`, `notice` + relay de
detección + puente IPC + DoH; instaladores 3.5.4 Win y DMG x64
descargados y sha512 verificados; `main.js` 3.5.4 md5 `d1f5f4c9…`),
**sin implementar los handlers** (sin respuesta real observada:
el 404 NestJS del fall-through es la rama `no_backend` que el
cliente maneja) y con un gate en `_local_path` que impide el CRUD
genérico; sesión packed vs v18 sin regresión en dos pasadas
(Sentry intake 200 `{}` como el real); feed + Clerk tercera
ventana sin cambios (3.5.4, JWKS sin rotación); replay strict
272/3/3/18 sin regresión. `server.py` md5 `bfcee775…`, tests 99/99
en verde. **v20 registra dos huecos del barrido de cobertura del cliente
3.5.4** (B269 `POST /billing/blur-hours`, compra de horas AutoBlur, nuevo
en 3.5.4; C07 `GET /v1/commerce/products`, getPlans de clerk-js, hueco
heredado de 3.5.3), **sin implementar los handlers** (sin respuesta real
observada); sesión packed del cliente 3.5.4 contra el clon v19 sin
regresión en dos pasadas (AutoBlur en frío: 0 intentos; `electron.log` 94
líneas por cambios del cliente, no del clon); variantes Mac 3.5.4 (zip
x64/arm64 + DMG arm64, sha512 4/4, `main.js` idéntico en las 4); feed +
Clerk cuarta ventana sin cambios (3.5.4, JWKS sin rotación, 5ª ventana);
Docker sigue bloqueado (setns); replay strict 272/3/3/18 sin regresión.
`server.py` md5 `c4560865…`, tests 100/100 en verde.
Arranca en cualquier máquina con `python3 server.py`. Solo localhost.
Sin credenciales, sin cuentas, sin logins reales. **v21 cierra tres NO VERIFICADO de v20 sin tocar ningún handler**: el builder de cabeceras `Pn()` (`{X-API-Key, X-Client-Timezone}`, renderer L674, 40 sitios), el default en frío de AutoBlur (`enabled: false`, `t4` en main.js L53528), y que el cliente NO emite `Retry-After`/`x-ratelimit` (el `: 0` de v20 era un recuento); además documenta los 7 sub-paths `/screen-watch/*` bajo B178 (renderer L743) y corrige el conteo de hosts del renderer v20 (el enlace OBS `composite-blur.1780` es nuevo en 3.5.4 también ahí). Sesión packed 3.5.4 vs v20 sin regresión, feed + Clerk 5ª ventana sin cambios, barrido completo de los 76 chunks del renderer: 0 endpoints nuevos. Tests 101/101, router 305/305. **v22 cierra el barrido de cobertura sin tocar ningún handler**: los 16 literales con comilla final del barrido v21 verificados uno por uno en el renderer 3.5.4 (mapeo de `/events"` completado: B49/B50 + B91 + B205) y los lazy chunks 3.5.3 comparados chunk por chunk (73 vs 76, 0 rutas nuevas; solo 3.5.4: B267 y B269, ya en el router); corrige además el host `obsproject.com`, que pre-existe en 3.5.3 (solo la URL `composite-blur.1780` es nueva). El matiz del silencio de v21 queda cerrado: sesión packed 3.5.4 vs v21 con ventana de 185 s mide [189,26, 190,26] s (a) y [190,55, 191,55] s (b) desde el último POST. Feed + Clerk 6ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 7ª ventana). Tests 102/102, router 305/305. **v23 cierra el barrido de cobertura, 2ª parte, sin tocar ningún handler**: las demás colas de v21 §2.3 verificadas una por una en el renderer 3.5.4 (135 contextos: 12 internos Clerk, 20 colas de literales, allowlist `XLe` sin cambios, artefactos RegExp, 14 webp de `/game/shoot-dexter/*`, Sentry `/api` y bare de navegación; 0 endpoints nuevos) con precisiones a v21 (`/sessions"` es B232/B233, `/settings`` es B250, `/state"` AppShell es B114, `/usage"` L730 es B98). Sesión packed 3.5.4 vs v22 sin regresión de comportamiento, aunque el literal ≥189 s no queda establecido en v23 por jitter de arranque ([188,14, 189,14] s (a) / [187,51, 188,51] s por fin.txt; cero peticiones tras el último POST en toda la ventana de 185 s); propuesta DUR=190 en v24. Feed + Clerk 7ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 8ª ventana). Tests 103/103, router 305/305. **v24 decide el criterio de sesión sin tocar ningún handler**: la propuesta de re-baseline de v23 (2ª consulta absoluta 25,54–28,10 s) queda falsada por ambos extremos en v24 (+29,992 s (a) / +25,337 s (b)); el gap 1ª→2ª manifiesto es el criterio principal (reapertura solo si gap < 17,5 s; serie de 27 sesiones 17,539–19,147 s) y las absolutas quedan como observaciones (banda 25,34–30,00 s). Sesión packed 3.5.4 vs v23 con DUR=190: silencio ≥189 s establecido solo en (b) ([189,919, 190,919] s; (a) [184,894, 185,894] s por jitter de arranque, último POST en +13,032 s); cero peticiones tras el último POST en toda la ventana de 190 s en ambas pasadas; propuesta DUR=195 en v25. Novedad: el `device_id`/`install_id` del cliente cambió a `81763e0a…` (antes `07d4b22b…`, causa NO VERIFICADA, no es regresión del clon). Feed + Clerk 8ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 9ª ventana). Tests 104/104, router 305/305. **v25 establece el silencio ≥189 s en ambas pasadas con DUR=195, primera vez desde v22, sin tocar ningún handler**: (a) [204,192, 205,192] s y (b) [203,307, 204,307] s desde el último POST; gap 18,635/17,850 s (el (b) es el segundo valor más bajo de la serie de 29 sesiones; el mínimo sigue 17,539 s de v24a, a 0,039 s del umbral — vigilar en v26); `device_id` estable en `81763e0a…` (3ª/4ª pasada consecutiva); propuesta: mantener DUR=195 en v26. Feed + Clerk 9ª ventana sin cambios (3.5.4 sigue, JWKS sin rotación, 10ª ventana); hallazgo: el `Last-Modified` de K01/K02 NO es un observable estable — varias generaciones en caché a la vez, una por PoP (K01 16:25:11 → 11:48:28, K02 16:25:12 → 16:23:17), cuerpos byte-idénticos. Tests 105/105, router 305/305. **v26 establece el silencio ≥189 s en ambas pasadas con DUR=195 por segunda vez consecutiva, sin tocar ningún handler**: (a) [202,979, 203,979] s y (b) [204,684, 205,684] s desde el último POST; gap 18,617/18,909 s (mínimo de la serie de 31 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (5ª/6ª pasada consecutiva); propuesta: mantener DUR=195 en v27. Feed + Clerk 10ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 11ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v25); LM de K01/K02 frescas en v26 (IAD/DFW). Tests 106/106, router 305/305. **v27 establece el silencio ≥189 s en ambas pasadas con DUR=195 por tercera vez consecutiva, sin tocar ningún handler**: (a) [202,983, 203,983] s y (b) [203,420, 204,420] s desde el último POST; gap 18,265/18,870 s (mínimo de la serie de 33 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (7ª/8ª pasada consecutiva); propuesta: mantener DUR=195 en v28. Feed + Clerk 11ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 12ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v26); LM de K01 retrocede a 16:05:06 GMT (DFW) por oscilación de caché del edge, K02 fresca 17:11:29 GMT (EWR). Tests 107/107, router 305/305. **v28 establece el silencio ≥189 s en ambas pasadas con DUR=195 por cuarta vez consecutiva, sin tocar ningún handler**: (a) [203,728, 204,728] s y (b) [203,665, 204,665] s desde el último POST; gap 18,346/18,460 s (mínimo de la serie de 35 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (9ª/10ª pasada consecutiva); propuesta: mantener DUR=195 en v29. Feed + Clerk 12ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 13ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v27); LM de K01 11:48:28 GMT (ATL, misma generación que v25), K02 misma LM que v27 17:11:29 GMT (ORD). Tests 108/108, router 305/305. **v29 establece el silencio ≥189 s en ambas pasadas con DUR=195 por quinta vez consecutiva, sin tocar ningún handler**: (a) [203,587, 204,587] s y (b) [204,717, 205,717] s desde el último POST; gap 18,893/18,576 s (mínimo de la serie de 37 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (11ª/12ª pasada consecutiva); propuesta: mantener DUR=195 en v30. Feed + Clerk 13ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 14ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v28); LM de K01 14:31:04 GMT (ORD, nueva generación), K02 nueva LM 17:35:23 GMT (ATL). Tests 109/109, router 305/305. **v30 establece el silencio ≥189 s en ambas pasadas con DUR=195 por sexta vez consecutiva, sin tocar ningún handler**: (a) [201,436, 202,436] s y (b) [205,137, 206,137] s desde el último POST; gap 17,980/18,740 s (el (a) es el segundo más cercano al umbral de la serie de 39 sesiones, 0,480 s por encima; mínimo sigue 17,539 s de v24a); novedad: el `device_id`/`install_id` CAMBIA a `6ef83b0d…` (primer cambio desde v24; coincide con el reinicio del servicio que interrumpió el primer intento de la pasada (a); causa NO VERIFICADA; el id vive en Local Storage, clave `dexter.access.unlocked`); propuesta: mantener DUR=195 en v31. Feed + Clerk 14ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 15ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v29); LM de K01 13:47:07 GMT (SJC, cuarta generación distinta en cuatro ventanas), K02 nueva LM 18:15:33 GMT (MIA, EXPIRED). Tests 110/110, router 305/305. **v31 establece el silencio ≥189 s en ambas pasadas con DUR=195 por séptima vez consecutiva, sin tocar ningún handler**: (a) [205,445, 206,445] s y (b) [204,565, 205,565] s desde el último POST; gap 18,853/18,786 s (margen más cómodo desde v29; mínimo de la serie de 41 sesiones sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (5ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); incidencia de harness: el primer intento de la pasada (a) corrió con feed `.../updater` y se repitió entero con `.../prod` (lección v31); propuesta: mantener DUR=195 en v32. Feed + Clerk 15ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 16ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v30); LM de K01 18:39:38 GMT (LAX, quinta generación distinta en cinco ventanas), K02 misma LM 18:15:33 GMT (MIA, HIT). Tests 111/111, router 305/305. **v32 establece el silencio ≥189 s en ambas pasadas con DUR=195 por octava vez consecutiva, sin tocar ningún handler**: (a) [203,034, 204,034] s y (b) [202,843, 203,843] s desde el último POST; gap 18,665/17,627 s (el (b) es el segundo más bajo de la serie de 43 sesiones, a solo 0,127 s del umbral de 17,5 s; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (6ª/7ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; `access/status` (b) 318,9 ms, nuevo máximo de la serie (observación, no regresión); propuesta: mantener DUR=195 en v33. Feed + Clerk 16ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 17ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v31); LM de K01 16:25:11 GMT (DEN, sexta generación distinta en seis ventanas, RETROCEDE respecto a v31), K02 nueva LM 19:02:08 GMT (ATL, HIT). Tests 112/112, router 305/305. **v33 establece el silencio ≥189 s en ambas pasadas con DUR=195 por novena vez consecutiva; release `/health` `8effdc3` → `fc04fdd` (verificado en vivo 2026-12-06 19:16:32 UTC: redespliegue del backend ~13:55 UTC, uptime 19249 s) y `/widgets/health` pasa a puerta + 404 NestJS 86 B (sin clave 401 `MISSING_API_KEY`; el cuerpo 81 B de H05/H06 era de otro host, hoy dado de baja)** — sin tocar ningún otro handler: (a) [203,595, 204,595] s y (b) [203,646, 204,646] s desde el último POST; gap 18,891/18,860 s (margen recuperado tras el aviso de v32: el (b) de v32 quedó a 0,127 s del umbral de 17,5 s; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (8ª/9ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31/v32 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v34. Feed + Clerk 17ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 18ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v32); LM de K01 13:47:07 GMT (SJC, séptima generación distinta en siete ventanas, RETROCEDE respecto a v32 — mismo instante y PoP que v30), K02 nueva LM 19:32:05 GMT (IAD, EXPIRED); hallazgo de redacción: la cabecera `Authorization:` JWT de K07 no la cubría el script (redactada a mano; lección v33). Captura autenticada por navegador AGOTADA (cloud 20:13 CET y Chrome 20:16 CET no pueden ejecutar JavaScript); única vía que queda para las respuestas Pro: Tailscale+SSH en su PC con la app logueada. Tests 113/113, router 305/305. **v34 establece el silencio ≥189 s en ambas pasadas con DUR=195 por décima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 19:53:32 UTC: uptime 21470 s, 71 B; sin redespliegue desde v33) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [204,055, 205,055] s y (b) [204,222, 205,222] s desde el último POST; gap 18,691/18,716 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (10ª/11ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31/v32/v33 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v35. Feed + Clerk 18ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 19ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v33); LM de K01 18:39:38 GMT (LAX, misma generación que v31), K02 nueva LM 19:53:57 GMT (ATL, HIT); lección v33 APLICADA: la cabecera `Authorization:` ya la redacta el script de feed (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). SSH a su PC por Tailscale VERIFICADO 21:04 CET (jhons@100.119.235.93, EA666EALN): la captura autenticada Pro queda pendiente de que él se loguee en la app de su PC sin proxy. Tests 114/114, router 305/305. **v35 establece el silencio ≥189 s en ambas pasadas con DUR=195 por undécima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 20:18:19 UTC: uptime 22958 s, 71 B; sin redespliegue desde v34) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [202,821, 203,821] s y (b) [205,211, 206,211] s desde el último POST; gap 18,738/19,046 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); NOVEDAD: el `device_id`/`install_id` CAMBIA a `27af5841…` en ambas pasadas (primer cambio desde v30, tras 11 pasadas consecutivas con `6ef83b0d…`; el nuevo valor es estable en las dos pasadas de v35; causa NO VERIFICADA); lección v31/v32/v33/v34 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; sin outlier nuevo de latencia; propuesta: mantener DUR=195 en v36. Feed + Clerk 19ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 20ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v34); LM de K01 18:39:38 GMT (LAX, misma generación que v31/v34), K02 nueva LM 20:32:18 GMT (EWR, EXPIRED); redacción `Authorization:` aplicada por 2ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Captura mitmproxy GRABANDO en su PC desde 21:32 CET (mitmdump pid 4732, `C:/Users/jhons/dexter-captura-pro.mitm`, 363.960 B a las 21:32): pendiente que javier use la app para generar tráfico Pro y traer el `.mitm`. Tests 115/115, router 305/305. **v36 establece el silencio ≥189 s en ambas pasadas con DUR=195 por duodécima vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 20:44:57 UTC: uptime 24555 s, 71 B; sin redespliegue desde v35) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — sin tocar ningún handler: (a) [203,288, 204,288] s y (b) [205,711, 206,711] s desde el último POST; gap 18,953/18,755 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (3ª/4ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v31/v32/v33/v34/v35 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; observación de latencia: OPTIONS de (b) 27,0 ms (nuevo máximo de la serie para OPTIONS, sin efecto); propuesta: mantener DUR=195 en v37. Feed + Clerk 20ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 21ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v35); LM de K01 11:48:28 GMT (ATL, nueva generación), K02 nueva LM 20:53:57 GMT (DFW, EXPIRED); NOVEDAD: cabecera nueva `X-Clerk-Cell: cell_01` en 5 respuestas Clerk (K01/K02/K07/K08/K09; cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 3ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Captura mitmproxy GRABANDO en su PC desde 21:32 CET (mitmdump pid 4732, `C:/Users/jhons/dexter-captura-pro.mitm`): el `.mitm` con tráfico Pro SIGUE SIN LLEGAR (comprobado al arrancar v36 y antes de empaquetar); el bloque 4 queda para v37. Tests 116/116, router 305/305. **v37 establece el silencio ≥189 s en ambas pasadas con DUR=195 por decimotercera vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 21:06:36 UTC: uptime 25861 s, 71 B; sin redespliegue desde v36) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — con cambio de comportamiento: la captura mitmproxy Pro autenticada LLEGO (cerrada 22:14 CET, 1.196 flujos, ~36 min, trial Pro hasta el 9 dic) y ~30 endpoints pasan de `inferido`/`persistido` a `observado`/`real_local` con cuerpos reales (B01/B07/B08/B37/B142/B152/B217/B221 con puerta por `Authorization`; B47/B48 con estado persistido; B246 con los 9 previews HTML reales; B196 con el cuerpo trial Pro; B90 con `expires_in: 60`; B91 401 con cuerpo `INVALID_TICKET`; B109 sin proposito -> xAI; N06 `too_new`): (a) [204,201, 205,201] s y (b) [202,864, 203,864] s desde el último POST; gap 18,623/18,334 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (5ª/6ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v31/v32/v33/v34/v35/v36 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; lección v37: ordenar multisets con `LC_ALL=C` al comparar entre versiones; sin outlier nuevo de latencia (OPTIONS máximo de la serie sigue 27,0 ms de v36b); propuesta: mantener DUR=195 en v38. Feed + Clerk 21ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 22ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v36); LM de K01 14:31:04 GMT (ORD, nueva generación), K02 misma LM 20:53:57 GMT (LAX, HIT); `X-Clerk-Cell: cell_01` se mantiene en las 5 respuestas Clerk (cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 4ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Corrección: el INFORME de la captura decía que el preview gta-scene-starting medía 48.903 B — el `.mitm` dice 16.301 B (verificado). B265–B269 (AutoBlur), C07 y B178 siguen sin evidencia real (0 llamadas en la captura); la segunda captura (mi-uso, 1.132 flujos) y la del DIRECTO (en curso desde 22:27 CET) quedan para v38. Tests 118/118, router 305/305. **v38 establece el silencio ≥189 s en ambas pasadas con DUR=195 por decimocuarta vez consecutiva; release `/health` sigue `fc04fdd` (verificado en vivo 2026-12-06 21:50:20 UTC: uptime 28477 s, 72 B; sin redespliegue desde v37) y `/widgets/health` sigue en puerta + 404 NestJS 86 B (sin cambio)** — con cambio de comportamiento: la captura mitmproxy del DIRECTO LLEGO (cerrada 23:00 CET, 1.648 flujos, ~29 min, plataforma Kick) y el router crece 305 -> 306 con B270 (POST /public/invite/{slug}/click, publico, 2x 200 `{ok:true}`) + 19 endpoints pasan de `inferido`/`persistido` a `observado`/`real_local` con cuerpos reales (B04/B104/B110/B112/B113/B114/B116/B117/B118/B119/B132/B133/B193/B57/B59/B70/B73/N05/B165; B198 409 `NO_BILLING_ACCOUNT` para el trial sin suscripcion; B165 PUT con revision optimista 409 `REVISION_CONFLICT`; B48 devuelve el objeto completo con revision y generation subiendo juntas; B146 con puerta por `Authorization`; B57 eco del snapshot + diagnostico): (a) [203,922, 204,922] s y (b) [204,310, 205,310] s desde el último POST; gap 18,741/18,054 s (en rango, sin aviso; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` se MANTIENE en `27af5841…` (7ª/8ª pasada consecutiva con el nuevo valor; causa del cambio de v35 NO VERIFICADA); lección v38: el `cp -a` de `packed/` puede detenerse a mitad sin avisar — verificar con `diff` de `find` o `rsync -a` antes de lanzar la sesión; sin outlier nuevo de latencia salvo ui-updates (b) 551,8 ms (nuevo máximo de la serie, sin efecto); propuesta: mantener DUR=195 en v39. Feed + Clerk 22ª ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotación, 23ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v37); LM de K01 18:39:38 GMT (LAX, nueva generación), K02 21:55:30 GMT (SJC, EXPIRED, nueva generación); NOVEDAD: la cabecera `X-Clerk-Cell: cell_01` DESAPARECE de las 5 respuestas Clerk (cuerpos sin cambio, sin parche); redacción `Authorization:` aplicada por 5ª vez (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero). Corrección: el ticket SSE real tiene 22 caracteres `[A-Za-z0-9_-]` (5 muestras, 3 en la captura Pro + 2 en el directo) — el clon emitía 32 hex desde v7 por invención propia. B91 stream 200 real es 0 bytes también en directo (el clon mantiene los eventos demo, divergencia documentada). AutoBlur B265–B269, C07, B178, ui-updates y access/status siguen en 0 en las 3 capturas (también con OBS en directo); `device_id` sigue sin verificar. Tests 120/120, router 306/306. **v39 registra los callbacks OAuth Discord/Twitch como B271/B272 documentados sin_implementar (sin respuesta inventada; lista exacta de 32 scopes de Twitch verificada en ENTRADA-v26-captura.md), sin tocar ningun handler**: silencio >=189 s ESTABLECIDO EN AMBAS pasadas con DUR=195 por decimoquinta vez consecutiva ((a) [202,882, 203,882] s y (b) [205,889, 206,889] s); gap 18,824/19,040 s (en rango, sin aviso; minimo sigue 17,539 s de v24a); NOVEDAD: el device_id/install_id CAMBIA a 987207e7... en ambas pasadas (1a/2a con el nuevo valor; causa NO VERIFICADA); la 2a consulta absoluta (b) cae en +25,184 s, 0,156 s bajo la banda de observacion (solo observacion, decision v24, sin re-apertura). Feed + Clerk 23a ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotacion, 24a ventana); X-Clerk-Cell sigue AUSENTE (2a ventana consecutiva); LM de K01 retrocede a 16:25:11 GMT (DEN), K02 nueva LM 22:33:35 GMT (MIA, HIT); K07 /v1/client solo cambia el id de cliente anonimo efimero + timestamps (normalizado byte-identico a v38); redaccion Authorization: aplicada por 6a vez (K07, 1 linea; 0 Authorization: con valor en ningun fichero); release /health sigue fc04fdd (verificado en vivo 22:47:00 UTC: uptime 31877 s, 71 B, 5 digitos post-redespliegue); claves de terceros (OpenAI/Inworld/xAI, app Clerk) siguen sin llegar (se esperan manana). Tests 121/121, router 308/308.

## Arranque rápido

```bash
python3 server.py                  # http://127.0.0.1:18080
python3 server.py --port 18081 --db /ruta/dexter-clon.db
```

Variables de entorno:

| Variable | Defecto | Uso |
|---|---|---|
| `DEXTER_CLON_HOST` | `127.0.0.1` | Host de escucha |
| `DEXTER_CLON_PORT` | `18080` | Puerto |
| `DEXTER_CLON_DB` | `./dexter-clon.db` | Archivo SQLite |
| `DEXTER_CLON_OTA_DIR` | `~/workspace/dexter-forense/backend-hunt/ota-renderer` | 364 archivos OTA extraídos |
| `DEXTER_CLON_OTA_MANIFEST` | `./ota-manifest.json` | Manifiesto OTA decodificado |
| `OPENAI_API_KEY` | — | STT `gpt-4o-transcribe`, vision, client-secret realtime |
| `INWORLD_API_KEY` | — | TTS `inworld-tts-1.5-mini` voz Mark |
| `XAI_API_KEY` | — | xAI `grok-voice-latest` voz perseus |
| `CLERK_SECRET_KEY` | — | Reservada; el login Clerk real NO está implementado en v2 |

Sin claves el servidor arranca igual; los endpoints de voz responden **501
`sin_clave_configurada`** con un ejemplo `MOCK` documentado (nunca real).
Los valores de las claves **nunca** se imprimen ni se registran.

## Arquitectura

```
server.py            Servidor HTTP (stdlib: http.server + sqlite3). Carga
                     endpoints.json (305) y construye el router en arranque.
                     Router: 305/305 entradas; 282 con ruta HTTP local,
                     23 sin equivalente local (WS/WSS/IPC/hosts externos).
schema.sql           SQLite generado desde entidades.json: 39 tablas de
                     entidades RECONSTRUIDAS + 6 tablas del clon
                     (recursos, tickets_sse, eventos_telemetria,
                     planes_billing, suscripciones, dev_tokens).
                     Sin cambios en v2: los 10 endpoints nuevos usan `recursos`.
endpoints.json       Contrato v8 (289 endpoints) + 10 endpoints OTA N01-N10
                     + AutoBlur B265-B268 (v19) + B269/C07 (v20)
                     (305 en total), con estados observados y las 8
                     correcciones de schemas de la captura total.
datos/templates-reales.json
                     Cuerpo EXACTO de GET /v1/designer/templates (B244):
                     277.253 B, 204 plantillas, sha256 0780982e…; se sirve tal cual.
datos/validacion-observada.json
                     Reglas Zod OBSERVADAS de los 60 endpoints con 400
                     (81 issues exactos), extraídas por tools/extraer-validacion.py.
entidades.json       39 entidades, 350 campos, TODAS RECONSTRUIDO.
ota-manifest.json    Manifiesto OTA real decodificado (prod-20261121…, 3.3.7,
                     364 archivos). Los 364 archivos NO van en este ZIP:
                     se sirven desde DEXTER_CLON_OTA_DIR con sha256.
endpoints-estado.json Estado de implementación por endpoint (generado).
tools/build.py       Generador determinista de schema.sql y endpoints-estado.json.
tools/extraer-validacion.py
                     Extrae datos/validacion-observada.json desde la captura total.
tools/actualizar-v2.py
                     Aplica los hallazgos de la captura total a endpoints.json
                     y endpoints-estado.json (N01-N10, estados, correcciones).
tests/               Suite unittest (31 tests) + RESULTADOS.md con la salida real.
docker-compose.yml   NO VERIFICADO (Docker no existe en la VM de construcción).
```

### Cómo decide cada request

1. `OPTIONS` → 204 (preflight, como el observado en v3).
2. Ruta del contrato + método correcto → handler.
3. Ruta del contrato + método erróneo → 405 `method_not_allowed`.
4. Ruta fuera del contrato → 404 `ruta_no_encontrada`.
5. Rutas exactas antes que parametrizadas (`/updater/ota-manifest.json`
   antes que `/updater/{archivo}`).
6. **Matriz observada (captura total 2026-12-06), antes que el handler:**
   `GET /v1/me` → 200 `{"ok":false,"user":null}`; 27 endpoints → 200
   `{"ok":false,"error":"Not authenticated"}`; B146–B149 → 500
   `INTERNAL_ERROR`; 9 rutas inexistentes → 404 con el cuerpo exacto
   observado; 60 endpoints con validación Zod → 400 `VALIDATION_FAILED`
   con los `issues[]` exactos cuando el cuerpo/query/path no valida.
7. SSE: sin ticket → 400 `VALIDATION_FAILED /ticket`; ticket inventado →
   401 con cuerpo vacío (0 B).

### Comportamiento por grupo

| Grupo | Endpoints | Implementación v2 |
|---|---|---|
| backend | 279 | 119/305 con base observada en la captura total (cuerpos exactos, matriz 200/400/404/500, validación Zod) + billing real con SQLite + resto CRUD genérico persistido en `recursos` |
| realtime | 3 | WSS OpenAI/xAI: sin equivalente HTTP (documentados). Inworld TTS: 501 sin `INWORLD_API_KEY`; con clave, intento real por HTTP (esquema de auth NO VERIFICADO) |
| clerk | 7 | Hosts externos (Frontend API Clerk, accounts.dexterai.org): sin equivalente local. Auth en modo desarrollo: `POST /__clon/dev-login` emite un token `dev-…` (NO es un token Clerk) |
| telemetría | 4 | Intake local: Sentry envelope y Clerk telemetry se guardan en `eventos_telemetria`; `/cdn-cgi/trace` devuelve texto reconstruido |
| updater | 5 | Manifiesto OTA real + los 364 archivos desde disco con verificación sha256; `latest.yml` generado (reconstruido) |
| widgets | 7 | `GET /v1/designer/a/{id}` local (MOCK documentado); `GET /widgets/health` → en el host backend NO EXISTE: sin clave 401 `MISSING_API_KEY` 38 B, con clave 404 NestJS 86 B (v33, verificado en vivo; el cuerpo 81 B de H05/H06 era de otro host, hoy dado de baja); YouTube/Deezer/Spotify/Apple Music: hosts externos, sin equivalente local |

### Endpoints especiales (comportamiento real)

- `GET /health` → 200, JSON de **72 B exactos**:
  `{"status":"ok","api_version":"v1","uptime_s":<creciente>,"release":"fc04fdd"}`
  (H01, captura total; el release es el valor REAL; el uptime del clon crece
  desde su propio arranque). `GET /v1/health` → 404
  `Route GET:/v1/health not found` (H02).
- `POST /v1/access/status` → `{"device_id": "<string 32>"}` → 200, cuerpo
  **EXACTO de 48 B**: `{"ok":true,"unlocked":true,"gate_enabled":false}`
  (B89, tres lecturas independientes; el gate está desactivado). Se persiste
  la sesión en `sesion_acceso`.
- `POST /v1/desktop/ui-updates` → request real `{install_id, app_version,
  platform, arch, channel, events}` → 200 **exacto de 22 B**:
  `{"ok":true,"stored":0}` (B77, sha256 9ce05e9f…). Timeout del cliente 15 s.
  El clon valida los 6 campos (400 `VALIDATION_FAILED` si faltan; la forma
  del 400 es RECONSTRUIDA) y guarda copia local, pero reporta `stored:0`
  como el real.
- `GET /v1/designer/templates` → 200, catálogo **REAL de 204 plantillas**
  (277.253 B, sha256 0780982e…, 14 packs, 14 layouts), servido tal cual
  desde `datos/templates-reales.json` (B244). OJO: B16 es otro endpoint
  (`GET /v1/templates`, 401); no confundir.
- `POST /v1/events/ticket` → emite ticket (32 hex); `GET /v1/events?ticket=`
  → SSE real (stream finito de demostración: `connected`, `heartbeat`,
  `ejemplo`, `fin`). Sin ticket → 400 `VALIDATION_FAILED /ticket` (234 B,
  B91b); ticket inventado → 401 con cuerpo vacío (B91a).
- **Matriz observada sin sesión**: `GET /v1/me` → 200
  `{"ok":false,"user":null}` (24 B); 27 endpoints → 200
  `{"ok":false,"error":"Not authenticated"}` (40 B) en vez de 401;
  B146–B149 → 500 `{"ok":false,"error":"INTERNAL_ERROR"}` (37 B);
  9 rutas inexistentes → 404 (B09, B61, B121 solo `/test`, B178, B186,
  B209 con `Route … not found`; B215/B216 con `{"ok":false,"error":
  "NOT_AVAILABLE"}`); 60 endpoints → 400 `VALIDATION_FAILED` con los
  `issues[]` Zod exactos observados (enums, UUIDs, `too_small`, tipos
  requeridos) — ver `datos/validacion-observada.json`.
- **Los 10 endpoints OTA (N01–N10)**: `POST /access/account`,
  `POST /access/redeem` (valida `code`, responde `{ok, unlocked, allowed}`
  RECONSTRUIDO), `POST /billing/change-preview` (el cliente usa POST via
  Da; el GET de B199 sigue vivo), `POST /commands/preview`,
  `GET /dexter-chat/thread`, `POST /feedback/checkin` (el GET de B186 es
  404), `PATCH /integrations/{id}/enabled`, `GET+PUT
  /moderation/ai-global-rule`, `DELETE /moderation/blacklist/clear`.
- Billing → planes verificados en la web: Free $0 / Standard $24 / Pro $54 /
  MAX $180 al mes; anual −20% ($19/$43/$144); trial 3 días. Checkout y
  portal son **MOCK** (sin Stripe real). `POST /billing/change-preview`
  acepta cuerpo `{plan, interval}` además de query.
- `POST /v1/local/wakeword` y `/v1/local/vad` → ejecutan los modelos ONNX
  extraídos con sus protocolos reales (wakeword: ventana 25600, hop 1280,
  umbral 0.88; VAD: chunks [1,576] = 64 historial + 512 nuevas, estado
  recurrente). Si `onnxruntime` no está instalado → 501 explicándolo.
  En esta VM el venv forense `dexter-forense/onnx-ejec/tools/venv` sí lo
  tiene (onnxruntime 1.32.0, verificado en tests).
- `POST /v1/dexter-chat/transcribe` (OpenAI `gpt-4o-transcribe`),
  `POST /v1/realtime/client-secret`, `POST /v1/vision/screen` → con clave,
  llamada real al upstream por HTTP; sin clave, 501 + ejemplo MOCK.
  `POST /v1/dexter-chat/voice-turn` (B97) → con `OPENAI_API_KEY` pide la
  efímera de transcripción a OpenAI y devuelve `{ok, live, key, turnId}`;
  sin clave, 501 + ejemplo MOCK. El turno WS lo atiende `RealtimeBridge`
  (`realtime/`); con `--realtime-mock` se sirven mocks locales.
  B109 con propósito xAI (`read_aloud`) → con `XAI_API_KEY` acuña la
  efímera real en `POST https://api.x.ai/v1/realtime/client_secrets`
  (docs.x.ai, ephemeral-tokens) y devuelve
  `{ok, client_secret, value, expires_at}`; sin clave, 501
  `sin_clave_configurada`. La forma `{value, expires_at}` sigue
  NO VERIFICADA en vivo (sin clave en esta VM).

### Meta-endpoints del clon (NO forman parte de los 308)

- `GET /__clon/router` → tabla completa del router (305 entradas, estado,
  `local_path`).
- `GET /__clon/info` → versión, rutas, claves configuradas (solo booleanos),
  disponibilidad de onnxruntime.
- `POST /__clon/dev-login` → token de desarrollo `dev-…`.
- `GET /widgets/health` → 200, 81 B, `{"status":"ok","service":
  "dexter-widgets","timestamp":…}` (observado H05/H06; prefijo documentado
  del clon, el host real es otro).

## Apuntar el cliente local al clon

El cliente Dexter usa `https://dexter-backend-prod.up.railway.app/v1` como
base (ver `spec/cliente.json`, 10 puntos de redirección a localhost). Para
usar el clon hay que redirigir esa base a `http://127.0.0.1:18080/v1` en el
entorno de pruebas (proxy local o edición de la base en el cliente). El clon
**no** modifica el cliente ni toca la red del sistema: solo escucha en
localhost. Sin certificado TLS: el cliente en producción espera HTTPS; en
local, el punto de redirección debe hacerse en el propio cliente o con un
proxy con certificado local. **VERIFICADO en v3**: el cliente real 3.5.3
packed arranca contra el clon (sesiones V3-manifest y V3-manifest-prod):
1 POST `access/status` → 200 (48 B) + silencio, manifiesto OTA ×2 y
`main_mismatch` con `ui-updates` real (ver `cliente-local/sesion-v3/`).

## Qué es EXTRAÍDO vs RECONSTRUIDO

| Pieza | Origen | Estado |
|---|---|---|
| Contrato de 289 endpoints | `dexter-forense/v8-work/contrato/` | EXTRAÍDO (del JS del cliente) |
| 10 endpoints OTA (N01–N10) | JS OTA 3.3.7 (`ota-renderer/endpoints-ota.json`, `no_en_v8`) | EXTRAÍDO (literales + file:line; respuestas RECONSTRUIDAS salvo donde se indica) |
| Manifiesto OTA (3.3.7, 364 archivos, 52.408.703 B) | R2 `prod/renderer/manifest.json`, firma Ed25519 válida | EXTRAÍDO (verificado 364/364 sha256) |
| Modelos ONNX wakeword + Silero VAD | Cliente extraído | EXTRAÍDO (wakeword 0,9774 DETECTADO; VAD 23/62 ventanas) |
| Precios $0/$24/$54/$180 + trial 3 días | Web dexter-web | EXTRAÍDO (web pública) |
| `GET /health` 72 B, release `fc04fdd` | Verificado en vivo v33 (antes H01, captura total, con `8effdc3`) | OBSERVADO (uptime exacto del real no reproducible) |
| `POST /v1/access/status` 48 B exactos | Sondeo captura total (B89, 3 lecturas) | OBSERVADO |
| `POST /v1/desktop/ui-updates` 22 B + request real | Tráfico + sondeo (B77) | OBSERVADO |
| `GET /v1/designer/templates` 204 plantillas, 277.253 B | Sondeo captura total (B244) | OBSERVADO (cuerpo servido tal cual) |
| Matriz 200/400/404/500 + issues Zod | Sondeo captura total (278/289 probados) | OBSERVADO (60×400 con issues exactos) |
| 8 correcciones de schemas (sH sin timeout, Dt AppShell, Gn, timeouts) | `schemas/informe-schemas.md` §7 | OBSERVADO (file:line) |
| Todo el resto de respuestas | Lo que lee/envía el cliente | RECONSTRUIDO |
| Esquema SQLite (39 entidades, 350 campos) | Generado desde el contrato | RECONSTRUIDO (la BD real: 0 archivos en el material) |
| Login Clerk / JWT | — | NO IMPLEMENTADO (modo dev documentado) |
| Claves OpenAI/Inworld/xAI | Variables de entorno del usuario | NO INCLUIDAS (501 sin ellas) |

## Límites honestos (v3)

1. **Login real no implementado**: con `STRICT_AUTH=1` el clon verifica JWT
   Clerk RS256 contra el JWKS observado y reproduce los 158 endpoints 401
   con el cuerpo exacto del sondeo (B91 SSE ya daba 401), pero no hay
   usuarios Clerk ni tokens reales en el material: con token válido los
   endpoints devuelven los datos mock/persistidos del clon. Sin flag, modo
   desarrollo v2 (sin verificación).
2. **Claves de terceros**: sin `OPENAI_API_KEY` / `INWORLD_API_KEY` /
   `XAI_API_KEY` no hay STT, TTS ni realtime reales (501). Con claves, B97
   emite la efímera OpenAI, B109 acuña la efímera xAI en
   `api.x.ai/v1/realtime/client_secrets` (docs.x.ai; forma `{value,
   expires_at}` NO VERIFICADA en vivo) y el puente `realtime/` habla WSS
   con los proveedores. Inworld TTS usa `Authorization: Basic`
   (corrección a v8, que decía Bearer).
3. **DB real**: 0 archivos en el material; el esquema es reconstruido desde
   el contrato. Los tipos `DESCONOCIDO` se guardan como TEXT + JSON completo
   en la columna `data`.
4. **8 rutas v8 sin resolver** (contrato.md §6, resumen §7.8): siguen
   **NO VERIFICADAS** — nombres `latest.yml`/`latest-mac.yml` (inferidos
   del SDK electron-updater, sin literales); `/v1/realtime` como ruta
   Dexter (solo existe el WSS de OpenAI); `/v1/verify` y
   `/v1/tickets/accept` como rutas Dexter (solo allowlist de Clerk);
   `/v1/client/sync` (ruta del SDK Clerk, no del backend);
   `/v1/event` como ruta Dexter (telemetría del SDK Clerk);
   `/analytics/streams` (solo ruta SPA, sin call site backend); todas las
   respuestas del servidor (inferidas, ninguna visible en el cliente);
   esquema exacto de la cabecera `Authorization` de Inworld TTS.
5. **OTA**: el manifiesto es de la app 3.3.7, anterior a la instalada 3.5.3.
   `main_hash` opaco; la clave privada Ed25519 no existe (no se puede
   firmar como Dexter, ni servir un manifiesto que encaje). `latest.yml` es
   generado, no el real. El cliente packed contra el clon v3 reproduce
   `main_mismatch` byte a byte (sesión V3-manifest-prod).
6. **Docker**: `docker-compose.yml` incluido pero **NO VERIFICADO** — en esta
   VM ningún contenedor puede arrancar (el sandbox bloquea `setns`;
   documentado con evidencia en `docker/README-docker.md`). Verificar en
   una máquina con Docker funcional.
7. **Cliente conectado**: VERIFICADO en v3 — el cliente real 3.5.3 packed
   arranca contra el clon (sesiones V3-manifest y V3-manifest-prod, 180 s):
   1 POST `access/status` → 200 (48 B) + silencio, manifiesto OTA ×2 y
   `main_mismatch` con `ui-updates` real.
8. **Migración beta**: los valores de URL/clave de `tZ` están redactados en
   el material — **NO VERIFICADOS**, no se inventan.
9. **Validación con cuerpo vacío**: en los 60 endpoints con 400, las reglas
    `invalid_value`/`too_small`/`invalid_format` solo se aplican si el campo
    está presente (es lo observado: el sondeo enviaba dummies); un campo
    ausente de tipo enum no dispara 400 salvo que el issue observado diga
    `received undefined` (campo requerido). Los 400 de B77 y de N02/N07/N09
    son RECONSTRUIDOS en forma Zod (ningún request inválido de esos
    endpoints fue sondeado).
10. **B121**: solo se conocen como válidos los sub-paths `/intro`,
    `/remember`, `/prep-rule` (vistos en el JS); cualquier otro sub-path
    devuelve 404 (RECONSTRUIDO a partir del 404 de `/test`).
11. **Reintentos del sondeo**: bucle interno [2,4,6] s + timeout 10 s y ciclo
    externo [5,10,20,30] s verificados al milisegundo contra el clon
    (sesiones R1–R5); el reintento a 1 ms tras un cierre es de Chromium a
    nivel de transporte, no del bucle JS (sesión R3c).

## Tests

```bash
python3 tests/run_tests.py
```

100 tests, salida real en `tests/RESULTADOS.md` (48 de servidor + 28 realtime
+ 24 STRICT_AUTH). Incluye: replay 12/12 del stub v8,
`/health` 72 B byte a byte (release `fc04fdd`), `access/status`
48 B exactos, `ui-updates` 22 B con `stored` = nº de eventos, templates
reales 204 (sha256), matriz 200/400/404/500 observada, validación Zod de
los 60 endpoints, los 10 endpoints OTA, 1 request por cada endpoint local
(281 + SSE), persistencia con reinicio, SSE con ticket, billing, updater
con sha256 (sobre firmado 65.621 B en la ruta real del feed + alias local),
telemetría, 501 sin claves, ONNX 501, esquema SQLite, STRICT_AUTH 401
exactos y mocks realtime.

## Regenerar

```bash
python3 tools/build.py   # schema.sql + endpoints-estado.json desde spec/
python3 tools/extraer-validacion.py   # datos/validacion-observada.json desde la captura
python3 tools/actualizar-v2.py        # endpoints.json + endpoints-estado.json (v2)
```
