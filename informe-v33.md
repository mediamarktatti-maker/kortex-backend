# Informe v33 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v33 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v32 (112/112 tests; `server.py`
md5 `64de57e8b142993f794fe927949bb63f`). **Tests 113/113 PASS** (61 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_61`). `server.py` md5
**`c94efe08ead57c66e076c9a5294ed26a`** (sha256 `ddbd860a…`);
`VERSION` = `dexter-clon-backend-v33`. Replay clon vs sondeo:
strict **272 EXACTO / 0 CLASE / 6 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/0/164/18 — **cambio DELIBERADO y con evidencia** (H01/H05/H06
CLASE → DIVERGENTE; ver §8): el backend real se redesplegó
(release `8effdc3` → `fc04fdd`) y el host widgets murió; el clon
ahora modela el host backend en vivo, no la referencia vieja del
sondeo.

## Resumen

- **Bloque 1 — captura autenticada desde el navegador: FRACASÓ
  (ruta AGOTADA).** El navegador cloud no puede ejecutar
  JavaScript en la página (sin DevTools, sin consola), el token
  Clerk es inalcanzable y ninguna llamada autenticada pudo hacerse
  (20:13 CET). Su Chrome (device) tampoco puede (mismo bloqueo,
  20:16 CET). El login de javier quedó activo en su Chrome
  (verificado por redirección del sign-in). La consola manual
  tampoco serviría: el backend exige la X-API-Key global además
  del token Clerk y esa clave no se puede poner en un snippet.
  **Única ruta que queda** para las respuestas autenticadas Pro:
  Tailscale+SSH en su PC con la app de escritorio logueada (plan
  dado 19:52, sin confirmar). No es parte de v33 salvo que javier
  lo pida. B265–B269 + C07 + B178 siguen `sin_implementar` con
  evidencia.
- **Sub-bloque 1b — datos rescatados por navegación directa
  (20:13 CET, verificados en vivo por el coordinador con curl
  2026-12-06 19:16:32 UTC): `GET /health` del backend real →
  `{"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}`
  (200, 71 B) — release NUEVO, distinto de `8effdc3`; el backend
  se redesplegó ~13:55 UTC 2026-12-06. `GET /widgets/health` sin
  clave → 401, 38 B, `{"ok":false,"error":"MISSING_API_KEY"}`;
  con clave → 404 NestJS, 86 B, sha `f7f72b21`. El host widgets
  (`dexter-widgets.up.railway.app`) devuelve 404
  `{"status":"error","code":404,"message":"Application not found"}`
  — el servicio widgets parece dado de baja; su cuerpo 81 B ya no
  es observable en vivo. Evidencia en `captura-navegador-v33/` +
  `captura-navegador-v33.md`. **Parche aplicado con evidencia:**
  release `/health` `8effdc3` → `fc04fdd`; `/widgets/health`
  pierde la exención de la puerta y la rama 200/81 B (sin clave
  401 38 B; con clave 404 NestJS 86 B). Perfil Clerk de javier
  (dato del navegador, 20:13 CET): solo Google conectada, sin
  teléfono, sin contraseña.
- **Bloque 2 — sesión del cliente 3.5.4 packed contra el clon v32
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v33/informe-sesion-v33.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, novena vez
  consecutiva** ((a) [203,595, 204,595] s / (b) [203,646,
  204,646] s); gap 18,891/18,860 s — margen RECUPERADO tras el
  aviso de v32 (el (b) de v32 quedó a 0,127 s del umbral);
  clasificación v19 confirmada, NO reabierta; **`device_id` SE
  MANTIENE en `6ef83b0d…`** (8ª/9ª pasada consecutiva); causa del
  cambio de v30 sigue NO VERIFICADA. Sondas (a) 12/12 y (b)
  13/13 byte-idénticas a v18–v32. Sin nuevo outlier de latencia.
  Propuesta: mantener DUR=195 en v34.
- **Bloque 3 — feed R2 + Clerk, decimoséptima ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v33/informe-feed-clerk-v33.md`.
  **Hallazgo: LM de K01 RETROCEDE a una séptima generación
  distinta** (13:47:07 GMT, SJC — v32: 16:25:11 GMT, DEN);
  K02 pasa a una generación nueva (19:32:05 GMT, IAD, EXPIRED).
  Cuerpos byte-idénticos, no es un cambio del backend; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v32. JWKS 18ª ventana
  sin rotación. Comparación con el clon 16/16 byte-idéntica.
  **Hallazgo de redacción (lección v33):** el script de redacción
  NO cubría la cabecera `Authorization:` — en v33 Clerk devolvió
  un JWT del cliente efímero en K07 y el fichero se redactó a
  mano; en v34 añadir la regla `^Authorization:\s*\S+` al
  script. El JWT era del cliente anónimo creado por la propia
  sonda (no de javier) y no se reproduce en ningún informe.
- **Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO** (solo con la sesión Clerk firmada de
  javier; la ruta del navegador está agotada, ver Bloque 1).
  Documentado, sin parche.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v33.md`,
  `k07-efimero-v33.md` y `release-fc04fdd-widgets-v33.md`;
  `VERSION` v33; release `/health` `fc04fdd`; `/widgets/health`
  puerta + 404 NestJS; nuevo `test_61`; `test_31` reescrito.
  **Cambio de comportamiento DELIBERADO y verificado** (solo
  `/health` release y `/widgets/health`): router sigue 305/305,
  estado 305, `sin_implementar: 5`, `externo_501: 14`. El
  generador del parche tuvo 4 incidencias de herramienta
  (corregidas, ver §10); el parche se verificó antes de ejecutar
  y se aplicó limpio.
- **Docker**: sigue BLOQUEADO (no re-probado en v33: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — captura autenticada del navegador: FRACASÓ (ruta agotada) + sub-bloque 1b rescatado

### 1.1 Fracaso de la captura (20:13 y 20:16 CET)

javier se logueó él mismo en Dexter vía Google en el navegador
cloud (ningún agente vio su contraseña) y tiene PLAN PRO (dicho
por él 20:10 CET). Un agente con navegador intentó capturar las
respuestas reales autenticadas en solo lectura. **FRACASÓ a las
20:13 CET**: el navegador cloud no puede ejecutar JavaScript en
la página (sin DevTools, sin consola, el teclado solo llega a la
página), así que el token Clerk es inalcanzable y ninguna llamada
autenticada pudo hacerse. La tarea se movió a su Chrome (device),
donde javier tiene que loguearse otra vez para intentar la
captura. **Su Chrome TAMPOCO puede** (20:16 CET, mismo bloqueo:
sin DevTools, sin consola, sin barra de direcciones) — ruta de
captura por navegador **AGOTADA en los 3 navegadores**. Su login
sí quedó activo en su Chrome (verificado por redirección del
sign-in). La consola manual tampoco serviría: el backend exige
X-API-Key global además del token Clerk y esa clave no se puede
poner en un snippet.

**Única ruta que queda** para las respuestas autenticadas Pro
(AutoBlur, billing, entitlements, templates, `/v1/me`, C07,
screen-watch): Tailscale+SSH en su PC con la app de escritorio
logueada (plan dado 19:52, sin confirmar). No es parte de v33
salvo que javier lo pida.

### 1.2 Sub-bloque 1b — datos rescatados por navegación directa (verificados en vivo)

Por navegación directa (sin cuenta) se rescataron dos datos, y el
coordinador los verificó en vivo con curl el 2026-12-06
19:16:32 UTC. Evidencia en `captura-navegador-v33/` (cuerpos y
cabeceras reales) + `captura-navegador-v33.md` + script
`captura-navegador-v33/probe-widgets-con-clave.py`:

- `GET https://dexter-backend-prod.up.railway.app/health` (sin
  clave, exento de la puerta) → **200, 71 B,
  `{"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}`**
  — release NUEVO (era `8effdc3`, uptime 226945, 72 B en la
  captura total). El backend se redesplegó ~13:55 UTC
  2026-12-06; el cuerpo real ahora mide 71 B porque el uptime
  reiniciado tiene 5 dígitos. El clon mantiene uptime de 6
  dígitos desde su propio arranque → 72 B (el uptime exacto no
  es reproducible, documentado desde v4).
- `GET /widgets/health` en el host backend **sin clave → 401,
  38 B, `{"ok":false,"error":"MISSING_API_KEY"}`** (la puerta
  global cubre esta ruta en el host backend).
- Misma ruta **con la clave fallback** (sonda de solo lectura,
  clave solo en memoria, sha `933ad702`, len 14) → **404 NestJS,
  86 B, `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`,
  sha256[:8] `f7f72b21`.
- Host widgets `dexter-widgets.up.railway.app/widgets/health` →
  404 `{"status":"error","code":404,"message":"Application not found"}`
  (`x-railway-fallback: true`) — el servicio widgets separado
  parece dado de baja; su cuerpo 81 B ya no es observable en
  vivo.

**Decisión de parche (con evidencia, cambio deliberado):** el
clon modela el host backend, así que `/health` pasa de release
`8effdc3` a **`fc04fdd`**, y `/widgets/health` pierde su exención
de la puerta y su rama 200/81 B: sin clave → 401 38 B; con clave
→ 404 NestJS 86 B. `widgets_health_body()` eliminada (queda una
nota histórica). El cuerpo 81 B sigue documentado como observado
en la captura total H05/H06 (otro host, hoy muerto).

**Impacto en replay (esperado, no regresión):** H05/H06 pasan
CLASE → DIVERGENTE en strict (la referencia del sondeo es del
host widgets muerto; el clon ahora coincide con el host backend
en vivo). H01 también pasa CLASE → DIVERGENTE: la referencia del
sondeo trae release `8effdc3` y el clon sirve `fc04fdd` (el
clasificador cuenta el cambio de release como divergencia, no
solo el uptime). Ver §8.

## 2. Bloque 2 — sesión packed 3.5.4 vs clon v32 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v32, 195 s
por pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito). Informe completo en
`cliente-local/sesion-v33/informe-sesion-v33.md`.

- Setup: `cliente-local/sesion-v33/` copiado de sesion-v32
  (packed 318 MB, asar md5 `a33e5397…`); scripts sed v32→v33;
  el texto "clon v31"/"Clon v30 propio" se corrigió a "clon
  v32"/"Clon v32 propio" **antes** de las sesiones;
  `app-update.yml` cambiado a `http://127.0.0.1:18087/prod`
  **antes** de la primera pasada, restaurado después (diff limpio
  vs `app-update.yml.v33-backup`). `sesion-v32/` intacto (0
  ficheros modificados).
- Pasada (a) 19:19:40–19:23:13 UTC; pasada (b) 19:25:45–19:29:18
  UTC. Clon v32 en 18087, PIDs 14925 (a) / 15791 (b), parados
  por PID exacto; puertos libres después. DUR=195, 14 muestreos,
  Electron vivo durante toda la sesión.
- **Gaps: (a) 18,891 s / (b) 18,860 s** (1ª +8,550/+8,464 s; 2ª
  +27,441/+27,324 s, dentro de la banda 25,34–30,00 s) — ambos
  > 17,5 s; clasificación v19 confirmada, NO reabierta; margen
  recuperado tras el aviso de v32. Serie: 45 sesiones, mínimo
  sigue 17,539 s (v24a).
- **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, novena vez
  consecutiva (v25–v33):** (a) [203,595, 204,595] s, (b)
  [203,646, 204,646] s. Ancla del proxy: [203,443, 204,443] /
  [203,520, 204,520] s. Última línea Chromium +200,173 s (a) /
  +200,345 s (b) tras el último POST.
- **`device_id`/`install_id` SE MANTIENE en `6ef83b0d…`**
  (completo `6ef83b0d14c824014cd131b6396702e3`) — 8ª/9ª pasada
  consecutiva (v30a, v30b, intento updater v31, v31a, v31b, v32a,
  v32b, v33a, v33b); también verificado en el leveldb final de
  userData. Causa del cambio de v30 sigue **NO VERIFICADA**.
- Sondas (a) 12/12 con valores v32; (b) **13/13 byte-idénticas**
  a v18–v32 (shas d0161c4b, cdf0999b, 91d4e3c2, eb034864,
  8015aa08, f60254ae, dcee3111, ce6c11c5, 1fb253bc, 5c81d915,
  44136fa3, a57ba66f). Manifiesto md5 `236079a2…`, latest.yml md5
  `be883356…`. Sondas AutoBlur/B269/C07 post-sesión 6/6 con shas
  idénticos (`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`,
  `00c4992f`, `5f82b1bb`). AutoBlur en frío: 0 intentos.
  `electron.log` 94 líneas en ambas pasadas; `proxy.ndjson` 7
  eventos en ambas; diff (a) vs (b) 0 líneas; diff vs v32 8
  líneas = 4 líneas de rutas. `ui-updates` idénticos salvo `at`
  (e idénticos a v32a salvo `at`); `state.json` idéntico.
  Latencias, sin nuevo outlier: ui-updates 171,5/191,9 ms,
  access/status 155,8/129,3 ms, OPTIONS 2,2/3,5 ms (máximo de la
  serie access/status sigue 318,9 ms de v32b). 0 401s en las
  sesiones. Logs del clon: (a) 19 líneas, (b) 28 líneas (1 línea
  por petición real). Clave re-localizada: variable `Y1` (no
  `e1`), 1 ocurrencia en el segmento de 2.000 caracteres junto a
  PUBLIC KEY, sha256[:8] `933ad702`, len 14; `grep -c Y1` en
  main.js = 4.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene
  como valor de trabajo para v34.

## 3. Bloque 3 — feed R2 + Clerk, decimoséptima ventana: sin cambios reales

Ventana 2026-12-06 19:31:56–19:32:12 UTC. Informe en
`feed-clerk-v33/informe-feed-clerk-v33.md`. Scripts copiados de
v32 por sed; comparación con el clon en el puerto 18097 (PID
16948, parado por PID exacto).

- **11/11 sondas sin cambio real de cuerpo.** Feed sigue 3.5.4
  (no hay 3.5.5): latest.yml 357 B `dcee3111`, latest-mac.yml
  864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
  latest-linux.yml 404 27.150 B `62c1c0b2`, instalador HEAD
  `Content-Length: 115048880`, mismo ETag/LM.
- K01 JWKS 450 B `5d8dd15b` — **18ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 13:47:07 GMT`, PoP SJC, `CF-Cache-Status:
  HIT` — **séptima generación distinta de LM en siete
  ventanas, RETROCEDE respecto a v32** (16:25:11 GMT, DEN);
  mismo instante + PoP que v30 (misma generación cacheada, no un
  cambio). K02 environment 9.510 B raw `17a4a508`; LM 19:32:05
  GMT, PoP IAD, `CF-Cache-Status: EXPIRED` (v32: 19:02:08 ATL
  HIT). K03 320.433 B `905c8681`, K08 404 19 B `b16e1576`, K09
  302 74 B `15591e66` (mismo Location
  `.../oauth/authorize/continue`). K07 300 B sha `afd7cb29`
  (v32 `d1fada21`) — solo id efímero (`client_3N75zgFz…` vs
  `client_3N72Lq8R…`) + timestamps (1796585528284 vs
  1796583731528); **normalizado byte-idéntico**.
- Comparación con el clon: **16/16 rutas byte-idénticas a v32**
  (cuerpos del feed byte-idénticos al real de hoy; Clerk con
  clave 404 NestJS 93/86/81/79/87 B; sin clave 401 38 B
  `d0161c4b`; `/prod/latest-linux.yml` clon 404 93 B vs R2 404
  27.150 B — situación conocida).
- Redacción: NEL (`report/v4?s=`) + set-cookie redactados en 6/6
  ficheros Clerk, líneas preservadas (34/34/23/35/26/25).
  **Hallazgo (lección v33):** el script de redacción NO cubre la
  cabecera `Authorization:` — en v33 Clerk devolvió un JWT del
  cliente efímero en las cabeceras de K07; el fichero se redactó
  a mano a `Authorization: <redacted>` (1 línea, 35 líneas
  preservadas; 0 `Authorization:` con valor en ningún fichero).
  El JWT pertenecía al cliente anónimo efímero creado por la
  propia sonda (no de javier) y no se reproduce en ningún
  informe. **En v34, añadir `^Authorization:\s*\S+` →
  `Authorization: <redacted>` al script de redacción** (en v32
  el fichero ya venía redactado, así que el hueco era invisible
  hasta v33).
- C02/C04 siguen bloqueados (aprobación expirada desde v17/v18),
  no reintentados.

## 4. Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO

Solo con la sesión Clerk firmada de javier. La ruta del
navegador está agotada (§1.1); queda solo Tailscale+SSH en su PC
con la app de escritorio logueada, que no es parte de v33 salvo
que javier lo pida. Documentado con evidencia, sin parche.
B265–B269 + C07 + B178 siguen `sin_implementar` con evidencia.

## 5. Parches aplicados (coordinador)

Script `aplicar-parche-v33.py` (reproducible; generado por
`tools/gen-parche-v33.py` desde `aplicar-parche-v32.py`; backups
`.v32` de los 3 ficheros tocados). Método anti-escape por
extracción: los textos viejos con comillas/barras/saltos se
extraen de los ficheros reales en tiempo de generación por
ancla única y se emiten con `repr()`; los nuevos se construyen
con `.replace()` o literales sin barra invertida.

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v33.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, novena vez
  consecutiva; gap 18,891/18,860 s — margen recuperado tras el
  aviso de v32; `device_id` SE MANTIENE en `6ef83b0d…`, 8ª/9ª
  pasada consecutiva), `k07-efimero-v33.md` (K07 `/v1/client`
  solo id efímero + timestamps, normalizado byte-idéntico; LM
  K01 13:47:07 GMT (SJC) — séptima generación distinta en siete
  ventanas, RETROCEDE respecto a v32 —, K02 nueva LM 19:32:05
  GMT (IAD, EXPIRED); JWKS 18ª ventana sin rotación; hallazgo
  de redacción `Authorization:`) y
  `release-fc04fdd-widgets-v33.md` (release `fc04fdd`, puerta y
  404 NestJS en `/widgets/health`, captura del navegador
  agotada).
- **P3 — server.py**: `VERSION` v32 → v33; release `/health`
  `8effdc3` → `fc04fdd` (docstring del módulo, comentario de
  `health_body`, literal y comentario B263); `/widgets/health`
  eliminado de la exención de la puerta y de la condición del
  gate, rama 200 eliminada (cae en el 404 NestJS del router),
  función `widgets_health_body()` sustituida por nota histórica,
  comentarios de `_send_bytes` y del gate actualizados, assert
  de arranque eliminado; comentario del gate actualizado (v19 +
  … + v32 + v33). **Cambio de comportamiento DELIBERADO y
  verificado** (solo `/health` release y `/widgets/health`):
  router sigue 305/305, estado 305, `sin_implementar: 5`,
  `externo_501: 14`. Sondas directas post-parche: `/health`
  200, 72 B, release `fc04fdd`; `/widgets/health` sin clave 401
  38 B; con clave 404 86 B sha `f7f72b21` (ver §7).
- **P4 — tests**: literales de cabecera v32→v33 (count=12);
  `test_01` + docstring + `test_36` release `fc04fdd`;
  **`test_31` reescrito** como
  `test_31_widgets_health_puerta_404_v33` (sin clave → 401 38 B
  `MISSING_API_KEY`; con clave → 404 86 B sha `f7f72b21`,
  cuerpo NestJS exacto, `x-api-version` v1 presente);
  sección widgets de `test_39` reescrita (404 CON cabeceras
  x-*); **nuevo `test_61`**
  `test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets`
  (fragmentos del silencio, K07 y release en los 3 docs nuevos;
  router 305, B269 `sin_implementar`, C07 `externo_501`,
  cabecera v33). El harness `jreq` envía `X-API-Key: test` por
  defecto; `con_clave=False` la omite.
- **P5 — README**: título v33 + párrafo v33 (silencio 9ª vez,
  release, widgets puerta/404, gaps, `device_id` 8ª/9ª, DUR=195
  para v34, feed 17ª ventana, JWKS 18ª, K07, LM K01/K02,
  hallazgo `Authorization:`, captura del navegador agotada,
  tests 113/113) + 5 actualizaciones dirigidas (línea de
  release en la intro, fila widgets de la tabla, línea JSON de
  `/health`, fila de la tabla de evidencia de `/health`, línea
  byte-a-byte).

## 6. Cambios en v33 (ficheros)

- `server.py` (md5 `c94efe08…`, sha256 `ddbd860a…`): `VERSION`
  v33; release `/health` `fc04fdd`; `/widgets/health` puerta +
  404 NestJS (sin rama 200, sin `widgets_health_body()`).
- `silencio-189-v33.md`: nuevo.
- `k07-efimero-v33.md`: nuevo.
- `release-fc04fdd-widgets-v33.md`: nuevo.
- `captura-navegador-v33.md` + `captura-navegador-v33/`:
  nuevos (evidencia en vivo `/health` y `/widgets/health`).
- `tests/test_server.py` (md5 `6e2439cb…`): **nuevo `test_61`**;
  `test_31` reescrito; `test_01`, `test_36`, `test_39` y
  literales de cabecera (count=12) a v33.
- `tests/RESULTADOS.md`: regenerado (113/113).
- `README.md` (md5 `5cda4a97…`): título v33, párrafo v33, tests 113.
- Copias de seguridad: `server.py.v32`,
  `tests/test_server.py.v32`, `README.md.v32`.
- Nuevos informes: `informe-v33.md` (este),
  `cliente-local/sesion-v33/informe-sesion-v33.md`,
  `feed-clerk-v33/informe-feed-clerk-v33.md`,
  `aplicar-parche-v33.py`, `ENTRADA-v34.md`,
  `replay-v11/resultados-replay-v33.json`,
  `tools/gen-package-v33.py`, `tools/package-v33.py`,
  `tools/gen-parche-v33.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 7. Tests

**113/113 PASS** (`python3 tests/run_tests.py`, 61 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras el parche:
**113/113 directa, sin fallos**. `test_61` nuevo y `test_31`
reescrito en verde a la primera. (La salida muestra un
`ConnectionResetError` del `socketserver` del harness de tests,
artefacto conocido sin efecto en el resultado: 113/113 PASS, 0
FAIL.) Sondas directas post-parche sobre el clon en 18099:
`/health` 200, 72 B, `{"status":"ok","api_version":"v1","uptime_s":100001,"release":"fc04fdd"}`;
`/widgets/health` sin clave 401 38 B
`{"ok":false,"error":"MISSING_API_KEY"}`; con clave 404 86 B sha
`f7f72b21` `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`.
Puerto libre después (PID parado; el `fuser -k` cerró el resto).

Matiz: el texto fijo de `tests/run_tests.py` dice "realtime 26
tests" pero la suite realtime tiene 28 métodos (61+28+24=113);
el total 113/113 es el real. Corregir el literal en v34 (no se
toca en v33 para no invalidar la corrida).

## 8. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copias
`resultados-replay-v31.json` y `resultados-replay-v32.json`
verificadas intactas antes de re-ejecutar, md5 `e7f64d5a…` y
`9b7897f4…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 0 | 164 | 18 |
| strict | **272** | 0 | **6** | 18 |

**Cambio DELIBERADO, no regresión:** los únicos cambios de
clase respecto a v32 son H01, H05 y H06 CLASE → DIVERGENTE en
ambos modos (6 cambios en total; 592 filas, sin ningún otro
cambio). H05/H06: la referencia del sondeo es del host widgets
muerto (cuerpo 81 B); el clon ahora coincide con el host backend
en vivo (401 sin clave / 404 NestJS con clave). H01: la
referencia del sondeo trae release `8effdc3` (sha `0593e81c`);
el clon sirve `fc04fdd` (sha `af33a74d`), ambos 72 B — el clon
coincide con el backend real en vivo (71 B por uptime de 5
dígitos; el clon mantiene 72 B por su uptime de 6 dígitos,
documentado desde v4). Los otros 3 DIVERGENTE de strict siguen
siendo T01 (intake Sentry local 200 vs 401 del sondeo sin DSN),
T04 (traza Cloudflare en vivo) y U01a (referencia del sondeo
3.5.3 desactualizada; el clon sirve la 3.5.4 real actual).
B269/C07 no están en el sondeo. `resultados-replay.json`
actualizado; copia v32 en `resultados-replay-v32.json` (md5
`9b7897f4…`), copia v33 en `resultados-replay-v33.json` (md5
`3a6bfcc7…`). `server.py` sha256 del replay: `ddbd860a…` (=
el entregado).

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`. **La ruta del navegador para
  conseguirlas está AGOTADA (§1.1)**; queda solo Tailscale+SSH
  en su PC con la app de escritorio logueada.
- Respuestas reales de los 7 sub-paths `/screen-watch/*`
  (exigen sesión Clerk firmada de javier; misma ruta agotada).
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Contenido de un `settings.json` persistido real (con AutoBlur
  encendido por el usuario).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33 usaron el packed
  Linux); variantes Mac zip/arm64 ejecutadas: no.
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
  de hoy (decimoséptima ventana 19:32 UTC).
- **Matiz nuevo de v33**: el LM de K01 retrocede a una séptima
  generación distinta en siete ventanas (13:47:07 GMT, SJC) con
  el cuerpo byte-idéntico; K02 pasa a una generación nueva
  (19:32:05 GMT, IAD, EXPIRED). En ventanas futuras seguir
  anotando LM + PoP sin alarmarse por retrocesos, avances ni
  cambios de PoP. **Y el `device_id` se mantiene en `6ef83b0d…`
  (8ª/9ª pasada consecutiva)**: vigilar en v34 si se mantiene
  (10ª/11ª pasada) o cambia de nuevo; la causa del cambio de v30
  sigue NO VERIFICADA.
- **Aviso de v33 (vigilar en v34):** el gap mínimo de la serie
  sigue 17,539 s (v24a); el (b) de v33 (18,860 s) recupera
  margen tras el aviso de v32 (17,627 s). Si un gap cae < 17,5 s
  se reabre la clasificación v19. **Y el release del backend
  real cambió** (`8effdc3` → `fc04fdd`): el clon ya lo sigue; si
  el backend se redespliega de nuevo, el release del clon
  quedará desactualizado hasta la siguiente verificación en
  vivo de `/health`.
- Resto de la lista acumulada (véase ENTRADA-v34.md §5): 429
  real (línea cerrada en v16), Docker `compose up`, voz real
  STT/TTS (claves de javier), login Clerk real (cuenta de
  javier), SSE 200 headers (extrapolación), bucket exacto de
  `x-ratelimit-*`, CORS con `Origin`, puerta en OPTIONS/feed
  R2/`/widgets/health` en el host backend, `/health` con clave
  válida, validez de claves distintas del fallback, rate-limit
  bajo la puerta, S200 a largo plazo, B90 con Bearer válido,
  límites de rutas sin RL observado, B187, chunked contra el
  backend real, HEAD/TRACE tras el parche de log v13.

## 10. Incidencias

1. **Incidencia de herramienta (generador del parche, 4
   fallos encadenados, todos corregidos antes de aplicar):**
   (a) el fin del bloque P3 viejo se cortó en el primer
   argumento del `replace` del gate (el ancla `sin cambio):"`
   casaba el fin del primer argumento, no del segundo);
   corregido buscando `sin cambio):')` (el cierre del segundo
   argumento). (b) El fin del bloque P4 viejo se cortó en la
   primera línea de la llamada de dos líneas (`find("\n", pos)`
   cae en el salto de la primera línea); corregido buscando el
   salto **después** del marcador completo. (c) El fin del
   bloque `test_60` se cortó en su propia apertura (`find` de
   `'''\n` empezaba dentro de `test_60 = '''`); corregido
   empezando la búsqueda después de la apertura. (d) La llamada
   `p3('dst = path + ".v31"', ...)` operaba sobre `server.py`
   cuando es un cambio del propio script generado (nivel
   generador, no P3): la primera ejecución del parche falló en
   ese `replace` (0 ocurrencias en `server.py`) **sin modificar
   ningún fichero** (los md5 quedaron intactos y no se crearon
   backups); corregido como `rep()` del generador. Además, los
   docs embebidos se emiten ahora como `r"""..."""` para
   silenciar el `SyntaxWarning` por `\s` del doc K07 (el valor
   es correcto en ambos casos; el doc embebido sigue siendo
   byte-idéntico al fichero). El parche generado se verificó
   antes de ejecutar (docs embebidos byte-idénticos, sintaxis
   OK con `-W error`, `test_31` viejo solo en el argumento
   viejo) y se aplicó limpio (RC=0). **Lecciones v33
   (generadores):** al recortar un bloque viejo por ancla, el
   fin debe buscarse **después** del ancla completa (o del
   cierre de la llamada), nunca desde el inicio del ancla; y un
   cambio del propio script generado es `rep()` del generador,
   nunca `pN()` del parche.
2. **Incidencia de sonda (sin efecto):** la primera sonda
   directa post-parche falló porque `server.py` no acepta el
   puerto como argumento posicional (`--port`); reintentada
   con `--port 18099` y las 3 sondas dieron los valores
   esperados. El proceso quedó un momento escuchando tras el
   `kill` del PID del subshell (el PID real era otro); cerrado
   con `fuser -k`, puerto libre verificado.
3. **Matiz de harness (§7):** el texto fijo de
   `tests/run_tests.py` dice "realtime 26 tests" pero la suite
   realtime tiene 28 métodos (61+28+24=113). Corregir el
   literal en v34.
4. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los tres bloques; el informe de sesión no
   contiene el valor de la clave; el informe de feed no contiene
   valores NEL sin redactar ni `Authorization:` con valor,
   verificado por el coordinador; el JWT del cliente efímero de
   K07 se redactó a mano y no se reproduce en ningún informe).

## 11. Integridad de v1–v32 (re-verificada en v33)

Los 32 ZIPs de `~/workspace/your_files/dexter-clon-backend-v*-20261206.zip`
pasan `zipfile.testzip()` en memoria (sin extraer): 32/32 OK.
md5: v32 `72b36d86…` (= el registrado en ENTRADA-v33.md), v31
`c9af5dd6…`, v30 `d3a71a8f…`, v24 `eac05a55…` (= MEMORY.md), v17
`ba9e0d96…` (= MEMORY.md). Captura-total intacta (md5
`40be5a21…`, no tocada en v33).
