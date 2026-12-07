# Informe v36 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v36 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v35 (115/115 tests; `server.py`
md5 `de1293ee4c10ae553063a6208610d174`). **Tests 116/116 PASS** (64 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_64`). `server.py` md5
**`4dfd40586e44a0f308c3f4942b121e27`** (sha256 `66420a9d…`);
`VERSION` = `dexter-clon-backend-v36`. Replay clon vs sondeo:
strict **272 EXACTO / 0 CLASE / 6 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/0/164/18 — **sin cambios respecto a v35** (los 6 DIVERGENTE
de strict siguen siendo los deliberados de v33: H01/H05/H06 por el
release `fc04fdd` y el host widgets muerto, T01, T04 y U01a).

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v35
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v36/informe-sesion-v36.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, duodécima vez
  consecutiva** ((a) [203,288, 204,288] s / (b) [205,711, 206,711] s);
  gap 18,953/18,755 s — en rango, sin aviso (el mínimo de la serie
  sigue 17,539 s de v24a); clasificación v19 confirmada, NO
  reabierta; **el `device_id` / `install_id` se MANTIENE en
  `27af5841…`** (3ª/4ª pasada consecutiva con el nuevo valor
  establecido en v35; causa del cambio de v35 NO VERIFICADA).
  Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v35. AutoBlur en frío: 0 intentos.
  Observación de latencia: OPTIONS de (b) 27,0 ms (nuevo máximo de la
  serie para OPTIONS; sin efecto). Propuesta: mantener DUR=195 en v37.
- **Bloque 2 — feed R2 + Clerk, vigésima ventana: SIN CAMBIOS
  reales de cuerpo.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v36/informe-feed-clerk-v36.md`.
  **NOVEDAD (solo cabeceras): `X-Clerk-Cell: cell_01`** aparece en
  las 5 respuestas Clerk K01/K02/K07/K08/K09 (K03 sin ella); cuerpos
  byte-idénticos, sin parche. JWKS 21ª ventana sin rotación; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v35. LM K01 11:48:28 GMT
  (ATL, nueva generación), K02 nueva LM 20:53:57 GMT (DFW, EXPIRED).
  Comparación con el clon 16/16 byte-idéntica. **Redacción
  `Authorization:` aplicada por 3ª vez** (K07, 1 línea; 0
  `Authorization:` con valor en ningún fichero).
- **Bloque 3 — verificación en vivo de `/health` (release) antes de
  parchear: el release sigue `fc04fdd`** (2026-12-06 20:44:57 UTC:
  200, 71 B, `{"status":"ok","api_version":"v1","uptime_s":24555,"release":"fc04fdd"}`;
  `/widgets/health` sin clave sigue 401 38 B). Sin redespliegue desde
  v35, **sin parche en ese punto**.
- **Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO, `.mitm` sigue sin llegar.** La captura mitmproxy
  sigue GRABANDO en su PC desde 21:32 CET y javier eligió a las
  21:37 CET que el coordinador controle la app a distancia (capturas
  + clic, solo navegación) para abrir AutoBlur, plantillas y
  facturación. **Comprobado al arrancar v36 y antes de empaquetar:
  el `.mitm` con tráfico Pro NO ha llegado a este workspace.**
  Es trabajo de otra vía; **en v36 no se hizo ningún acceso SSH**.
  B265–B269 + C07 + B178 siguen `sin_implementar` con evidencia.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v36.md` y
  `k07-efimero-v36.md`; `VERSION` v36; comentario del gate
  actualizado; literales de cabecera v35→v36 (**count=15**, no 14:
  test_49..test_63 son 15 tests — el conteo 14 de v35 era el de antes
  de añadir test_63); **nuevo `test_64`**. **Sin cambio de
  comportamiento**: router sigue 305/305, estado 305,
  `sin_implementar: 5`, `externo_501: 14`. El generador del parche
  no tuvo incidencias en v36.
- **Docker**: sigue BLOQUEADO (no re-probado en v36: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v35 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v35, 195 s
por pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito). Informe completo en
`cliente-local/sesion-v36/informe-sesion-v36.md`.

- Setup: `cliente-local/sesion-v36/` copiado de sesion-v35
  (packed 318 MB, asar md5 `a33e5397…`); scripts sed v35→v36;
  el texto "clon v34"/"Clon v34 propio" se corrigió a "clon
  v35"/"Clon v35 propio" **antes** de las sesiones;
  `app-update.yml` cambiado a `http://127.0.0.1:18087/prod`
  **antes** de la primera pasada, restaurado después (diff limpio
  vs `app-update.yml.v36-backup`). `sesion-v35/` intacto (0
  ficheros modificados).
- Pasada (a) 20:47:01–20:50:34 UTC; pasada (b) 20:52:46–20:56:20
  UTC. Clon v35 en 18087, PIDs 6805 (a) / 7812 (b), parados
  por PID exacto; puertos libres después. DUR=195, 14 muestreos,
  Electron vivo durante toda la sesión.
- **Gaps: (a) 18,953 s / (b) 18,755 s** (1ª +8,912/+7,014 s; 2ª
  +27,865/+25,769 s, dentro de la banda 25,34–30,00 s) — ambos
  > 17,5 s; clasificación v19 confirmada, NO reabierta.
  Serie: 51 sesiones, mínimo sigue 17,539 s (v24a).
- **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, duodécima vez
  consecutiva (v25–v36):** (a) [203,288, 204,288] s, (b)
  [205,711, 206,711] s. Ancla del proxy: mismos intervalos (la
  última respuesta del proxy coincide con el último POST del clon).
  Última línea Chromium +200,039 s (a) / +202,932 s (b) tras el último POST.
- **El `device_id` / `install_id` se MANTIENE en `27af5841…`** en
  ambas pasadas — 3ª/4ª pasada consecutiva con el nuevo valor
  establecido en v35. Verificado también en el leveldb final de
  (a) (contiene `27af5841`, NO `6ef83b0d`). Causa del cambio de
  v35 sigue NO VERIFICADA. Sondas (a) 12/12 con valores v35; (b)
  **13/13 byte-idénticas** a v18–v35 (shas d0161c4b, cdf0999b,
  91d4e3c2, eb034864, 8015aa08, f60254ae, dcee3111, ce6c11c5,
  1fb253bc, 5c81d915, 44136fa3, a57ba66f). Manifiesto md5
  `236079a2…`, latest.yml md5 `be883356…`. Sondas AutoBlur/B269/C07
  post-sesión 6/6 con shas idénticos (`939e19a6`, `49f86dea`,
  `99284e92`, `49cc7f60`, `00c4992f`, `5f82b1bb`). AutoBlur en frío:
  0 intentos. `electron.log` 94 líneas en ambas pasadas;
  `proxy.ndjson` 7 eventos en ambas; multiset (a) vs (b) 0 líneas;
  multiset vs V35/V35b idéntico salvo 4 líneas de ruta.
  `ui-updates` idénticos salvo `at`; `state.json` idéntico.
  Latencias: ui-updates 209,5/355,6 ms, access/status 202,5/186,3 ms,
  OPTIONS 1,8/**27,0 ms** (el OPTIONS de (b) es el nuevo máximo de la
  serie para OPTIONS — v35 la situaba en 1,6–10,5 ms —; solo latencia
  de preflight, sin efecto; máximo de la serie access/status sigue
  318,9 ms de v32b). 0 401s en las sesiones. Logs del clon: (a)
  18 líneas, (b) 27 líneas (1 línea por petición real). Clave
  re-localizada: variable `Y1` (no `e1`), 1 ocurrencia en el
  segmento de 2.000 caracteres junto a PUBLIC KEY, sha256[:8]
  `933ad702`, len 14; `grep -c Y1` en main.js = 4.
- Matiz de harness: las consultas al manifiesto NO pasan por el
  proxy (0 líneas `manifest` en `proxy.ndjson` en v36 **y en
  v35/v34**); van directas al clon y sus tiempos se toman del log del
  clon. Comportamiento establecido, no un cambio. Sin incidencia de
  `normaliza-electron.py` en v36 (redirección `>` desde el
  principio, lección v35).
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v37.

## 2. Bloque 2 — feed R2 + Clerk, vigésima ventana: sin cambios reales de cuerpo

Ventana 2026-12-06 20:53:47–20:54:03 UTC. Informe en
`feed-clerk-v36/informe-feed-clerk-v36.md`. Scripts copiados de
v35 por sed; comparación con el clon en el puerto 18097 (PID
8505, parado por PID exacto).

- **11/11 sondas sin cambio real de cuerpo.** Feed sigue 3.5.4
  (no hay 3.5.5): latest.yml 357 B `dcee3111`, latest-mac.yml
  864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
  latest-linux.yml 404 27.150 B `62c1c0b2`, instalador HEAD
  `Content-Length: 115048880`, mismo ETag/LM.
- K01 JWKS 450 B `5d8dd15b` — **21ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 11:48:28 GMT`, PoP ATL, `CF-Cache-Status:
  HIT` — **nueva generación** (v35: 18:39:38 GMT, LAX). K02
  environment 9.510 B raw `17a4a508`; LM 20:53:57 GMT, PoP DFW,
  `CF-Cache-Status: EXPIRED` (v35: 20:32:18 GMT, EWR, EXPIRED).
  K03 320.433 B `905c8681`, K08 404 19 B `b16e1576`, K09 302 74 B
  `15591e66` (mismo Location `.../oauth/authorize/continue`). K07
  300 B sha `c71c397a` (v35 `db3425bf`) — solo id efímero
  (`client_3N7FwvxLInL0n…` vs `client_3N7DJ…`) + timestamps
  (1796590440342 vs 1796589141790); **normalizado byte-idéntico**.
- **NOVEDAD (solo cabeceras): `X-Clerk-Cell: cell_01`** en las 5
  respuestas Clerk K01/K02/K07/K08/K09 (K03 sin ella); cuerpos
  byte-idénticos. Sin parche: el clon no reproduce las cabeceras
  reales de Clerk en esas rutas (401 sin clave / 404 NestJS con
  clave, divergencia de host documentada desde v17). Vigilar en
  v37 si el valor se mantiene.
- Comparación con el clon: **16/16 rutas byte-idénticas a v35**
  (cuerpos del feed byte-idénticos al real de hoy; Clerk con
  clave 404 NestJS 93/86/81/79/87 B; sin clave 401 38 B
  `d0161c4b`; `/prod/latest-linux.yml` clon 404 93 B vs R2 404
  27.150 B — situación conocida). Sin incidencia de harness en
  v36 (el clon se arrancó ANTES de la comparación — lección v35).
- Redacción: NEL (`report/v4?s=`) + set-cookie redactados en 6/6
  ficheros Clerk, líneas preservadas (35/35/23/36/27/26 — la +1
  respecto a v35 es la cabecera nueva `X-Clerk-Cell`).
  **Redacción `Authorization:` aplicada por 3ª vez:** el script
  `redact-headers-v36.py` ya incluye la regla
  `^Authorization:\s*\S+` → `Authorization: <redacted>` — en v36
  Clerk devolvió el JWT del cliente efímero en K07 y quedó
  redactado por el script (1 línea; 0 `Authorization:` con valor
  en ningún fichero). El JWT era del cliente anónimo creado por la
  propia sonda (no de javier) y no se reproduce en ningún informe.
- C02/C04 siguen bloqueados (aprobación expirada desde v17/v18),
  no reintentados.

## 3. Bloque 3 — verificación en vivo de `/health`: release sigue `fc04fdd`

Antes de parchear, el coordinador verificó con curl el 2026-12-06
20:44:57 UTC: `GET /health` del backend real → **200, 71 B,
`{"status":"ok","api_version":"v1","uptime_s":24555,"release":"fc04fdd"}`**
— mismo release que v35 (sin redespliegue desde el de ~13:55 UTC).
`/widgets/health` sin clave sigue 401 38 B. **Sin parche en ese
punto.** El clon sirve `/health` 200, 72 B, release `fc04fdd`
(verificado por sonda directa post-parche en 18099; el uptime del
clon es de 6 dígitos desde su propio arranque, documentado desde
v4).

## 4. Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO, `.mitm` sigue sin llegar

Solo con la sesión Clerk firmada de javier. La ruta del navegador
está agotada (cloud 20:13 CET, Chrome device 20:16 CET).
**La captura mitmproxy sigue GRABANDO en su PC** — mitmproxy 12.3.1
vía pip, CA instalada en LocalMachine\Root (thumbprint `533BE360…`;
BORRAR al terminar), mitmdump detached pid 4732 en 0.0.0.0:8080,
archivo `C:\Users\jhons\dexter-captura-pro.mitm` (363.960 B a las
21:32, 9 procesos Dexter). Dexter en `E:\dexter\Dexter.exe` NO se
relanzó (GUI por SSH queda invisible) — proxy del sistema WinINET
en vivo (ProxyEnable=1, 127.0.0.1:8080, `<local>`) que Dexter recogió
sin reiniciar. Filtro al guardar: solo hosts Dexter. Al cerrar:
restaurar proxy original, borrar la CA, parar mitmdump y traer el
`.mitm`. **javier eligió a las 21:37 CET que el coordinador controle
la app a distancia** (capturas de pantalla + clic; solo navegación,
prohibido comprar/iniciar sesión de AutoBlur/desloguear) para abrir
AutoBlur, plantillas y facturación. **Comprobado al arrancar v36
(20:44 UTC) y antes de empaquetar (21:04:18 UTC): el `.mitm` con
tráfico Pro NO ha llegado a este workspace** (solo existe el
`.mitm` de la captura total forense de v3, distinto fichero).
Pendiente: generar tráfico Pro y traer el `.mitm`. Es trabajo de
otra vía; **en v36 no se hizo ningún acceso SSH**. B265–B269 + C07
+ B178 siguen `sin_implementar` con evidencia.

## 5. Parches aplicados (coordinador)

Script `aplicar-parche-v36.py` (reproducible; generado por
`tools/gen-parche-v36.py` desde `aplicar-parche-v35.py`; backups
`.v35` de los 4 ficheros tocados). Método anti-escape por
extracción: los textos viejos con comillas/barras/saltos se
extraen de los ficheros reales en tiempo de generación por
ancla única y se emiten con `repr()`; los nuevos se construyen
con `.replace()` o literales sin barra invertida.

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v36.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, duodécima vez
  consecutiva; gap 18,953/18,755 s — en rango, sin aviso;
  `device_id` se MANTIENE en `27af5841…` 3ª/4ª pasada consecutiva;
  causa del cambio de v35 NO VERIFICADA; observación OPTIONS
  27,0 ms) y `k07-efimero-v36.md` (K07 `/v1/client` solo id
  efímero + timestamps, normalizado byte-idéntico; LM K01
  11:48:28 GMT (ATL, nueva generación), K02 nueva LM 20:53:57 GMT
  (DFW, EXPIRED); JWKS 21ª ventana sin rotación; NOVEDAD cabecera
  `X-Clerk-Cell: cell_01` en 5 respuestas Clerk; redacción
  `Authorization:` aplicada por 3ª vez). Sin doc de release (el
  release sigue `fc04fdd`).
- **P3 — server.py**: `VERSION` v35 → v36; comentario del gate
  actualizado. **Sin cambio de comportamiento**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`.
  Sondas directas post-parche: `/health` 200, 72 B, release
  `fc04fdd`; `/widgets/health` sin clave 401 38 B; con clave 404
  86 B sha `f7f72b21` (ver §7).
- **P4 — tests**: literales de cabecera v35→v36 (**count=15**:
  test_49..test_63 son 15 tests — corrección del conteo 14 de
  v35, que era el de antes de añadir test_63); el literal "28
  tests" de `realtime/README-realtime.md` ya se corrigió en v35,
  no se toca; **nuevo `test_64`**
  `test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell`
  (fragmentos del silencio, del `device_id` que se mantiene, de
  K07, de `X-Clerk-Cell` y de la redacción `Authorization:` en los
  2 docs nuevos; literales "realtime 28 tests" y "28 tests";
  router 305, B269 `sin_implementar`, C07 `externo_501`, cabecera
  v36). El harness `jreq` envía `X-API-Key: test` por defecto;
  `con_clave=False` la omite.
- **P5 — README**: título v36 + párrafo v36 (silencio 12ª vez,
  gaps, `device_id` se mantiene en `27af5841…`, DUR=195 para v37,
  feed 20ª ventana, JWKS 21ª, K07, LM K01/K02, `X-Clerk-Cell`,
  redacción `Authorization:` por 3ª vez, release sigue `fc04fdd`,
  `.mitm` Pro sigue sin llegar, tests 116).

## 6. Cambios en v36 (ficheros)

- `server.py` (md5 `4dfd4058…`, sha256 `66420a9d…`): `VERSION`
  v36; comentario del gate actualizado. Sin cambio de
  comportamiento.
- `silencio-189-v36.md`: nuevo.
- `k07-efimero-v36.md`: nuevo.
- `feed-clerk-v36/` (nuevo): `informe-feed-clerk-v36.md`,
  `sonda-feed-clerk-v36.py`, `compara-clon-v36.py`,
  `redact-headers-v36.py` (con la regla `Authorization:`),
  `resultados-v36.json`, `clon-comparacion-v36.json`, 11 sondas
  (cuerpos/cabeceras/metas), `clon-18097.log`, `clon-test.db`,
  `clon-18099.log`, `clon-test-v36.db`.
- `cliente-local/sesion-v36/` (nuevo): `informe-sesion-v36.md`,
  scripts sed v35→v36, `packed/` (318 MB, asar `a33e5397…`),
  logs de las dos pasadas, DBs propias, `app-update.yml.v36-backup`,
  `app-update.yml.v36-orig`.
- `tests/test_server.py` (md5 `67bfed22…`): **nuevo `test_64`**;
  literales de cabecera (count=15) a v36.
- `tests/RESULTADOS.md`: regenerado (116/116).
- `README.md` (md5 `bec94321…`): título v36, párrafo v36, tests 116.
- Copias de seguridad: `server.py.v35`,
  `tests/test_server.py.v35`, `README.md.v35`.
- Nuevos informes: `informe-v36.md` (este),
  `cliente-local/sesion-v36/informe-sesion-v36.md`,
  `feed-clerk-v36/informe-feed-clerk-v36.md`,
  `aplicar-parche-v36.py`, `ENTRADA-v37.md`,
  `replay-v11/resultados-replay-v36.json`,
  `tools/gen-package-v36.py`, `tools/package-v36.py`,
  `tools/gen-parche-v36.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 7. Tests

**116/116 PASS** (`python3 tests/run_tests.py`, 64 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras el parche:
**116/116 directa, sin fallos**. `test_64` nuevo en verde a la
primera. (Una traza `ConnectionResetError` en la salida del runner
es un artefacto benigno del servidor de pruebas, como en versiones
anteriores; el resultado es 116/116 PASS, 0 FAIL.) Sondas directas
post-parche sobre el clon en 18099: `/health` 200, 72 B,
`{"status":"ok","api_version":"v1","uptime_s":100009,"release":"fc04fdd"}`;
`/widgets/health` sin clave 401 38 B
`{"ok":false,"error":"MISSING_API_KEY"}`; con clave 404 86 B sha
`f7f72b21` `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`.
Puerto libre después (PID parado; el servidor tardó >6 s en arrancar,
como en v35).

## 8. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v35.json` verificada intacta antes de
re-ejecutar, md5 `c546a0d2…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 0 | 164 | 18 |
| strict | **272** | 0 | **6** | 18 |

**Sin cambios respecto a v35** (592 filas, sin ningún cambio de
clase). Los 6 DIVERGENTE de strict siguen siendo H01 (release
`fc04fdd` del clon vs `8effdc3` de la referencia del sondeo;
el clon coincide con el backend en vivo), H05/H06 (host widgets
muerto), T01 (intake Sentry local 200 vs 401 del sondeo sin DSN),
T04 (traza Cloudflare en vivo) y U01a (referencia del sondeo
3.5.3 desactualizada; el clon sirve la 3.5.4 real actual).
B269/C07 no están en el sondeo. `resultados-replay.json`
actualizado; copia v35 en `resultados-replay-v35.json` (md5
`c546a0d2…`), copia v36 en `resultados-replay-v36.json` (md5
`46fcc6bc…`). `server.py` sha256 del replay: `66420a9d…` (=
el entregado).

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`. **La captura mitmproxy sigue GRABANDO
  en su PC desde 21:32 CET** (mitmdump pid 4732,
  `C:\Users\jhons\dexter-captura-pro.mitm`) y **javier eligió a las
  21:37 CET que el coordinador controle la app a distancia**
  (capturas + clic, solo navegación) para abrir AutoBlur, plantillas
  y facturación. **El `.mitm` con tráfico Pro sigue SIN LLEGAR a
  este workspace** (comprobado al arrancar v36 y antes de
  empaquetar). Si esa vía genera tráfico Pro, v37 podrá implementar
  B265–B269 + C07 + B178 con cuerpos reales. En v36 no se hizo
  ningún acceso SSH.
- Respuestas reales de los 7 sub-paths `/screen-watch/*`
  (exigen sesión Clerk firmada de javier; misma ruta).
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Contenido de un `settings.json` persistido real (con AutoBlur
  encendido por el usuario).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 usaron el packed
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
  de hoy (vigésima ventana 20:53 UTC).
- **Matiz nuevo de v36**: la cabecera `X-Clerk-Cell: cell_01`
  aparece en 5 respuestas Clerk (K01/K02/K07/K08/K09); cuerpos sin
  cambio, sin parche. Vigilar en v37 si el valor se mantiene.
- **Matiz de v36**: el `device_id` / `install_id` se MANTIENE en
  `27af5841…` (3ª/4ª pasada consecutiva con el nuevo valor); la
  causa del cambio de v35 sigue NO VERIFICADA.
- **Aviso de v36 (vigilar en v37):** el gap mínimo de la serie
  sigue 17,539 s (v24a); los gaps de v36 (18,953/18,755 s) están en
  rango, sin aviso. Si un gap cae < 17,5 s se reabre la
  clasificación v19. **Y el release del backend real sigue
  `fc04fdd`**: el clon ya lo sigue; si el backend se redespliega
  de nuevo, el release del clon quedará desactualizado hasta la
  siguiente verificación en vivo de `/health`.
- Resto de la lista acumulada (véase ENTRADA-v36.md §5): 429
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

1. **Incidencia de redacción (docs, sin efecto en resultados,
   corregida antes de empaquetar):** la primera versión de
   `k07-efimero-v36.md` §4 y de `informe-feed-clerk-v36.md` §6
   decía que la redacción `Authorization:` se aplicaba "en los 6
   ficheros (1 línea por fichero)"; la verificación por `grep -c`
   mostró que solo K07 devuelve una cabecera `Authorization:` con
   valor (el JWT del cliente efímero, redactado a 1 línea) y que
   en los otros 5 ficheros la única aparición es el nombre en
   `access-control-expose-headers`. Corregido en ambos docs a la
   formulación exacta (igual que en v35). **Lección v36 (docs):**
   el contador que imprime el script de redacción no distingue
   "cabecera redactada" de "nombre mencionado": verificar siempre
   el contenido real de los ficheros con `grep -c` antes de
   escribir el informe.
2. **Matiz de harness (sonda post-parche, sin efecto):** una
   sonda post-parche escribió su cuerpo (86 B) en `/tmp` en vez de
   bajo el workspace; el fichero se borró de inmediato y la
   verificación se repitió por sha en memoria. **Lección v36
   (harness):** ni siquiera los cuerpos pequeños de sonda van a
   `/tmp`: todo bajo `~/workspace/dexter-clon/`.
3. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los tres bloques; el informe de sesión no
   contiene el valor de la clave; el informe de feed no contiene
   valores NEL sin redactar ni `Authorization:` con valor,
   verificado por el coordinador; el JWT del cliente efímero de
   K07 quedó redactado por el script y no se reproduce en ningún
   informe; el informe no contiene ninguna credencial SSH — solo
   el usuario/host de la verificación registrada en MEMORY.md).
   **Nota:** el `device_id` completo vive solo en las DBs y en el
   leveldb del userData de la sesión; los informes usan solo el
   prefijo truncado `27af5841…`.

## 11. Integridad de v1–v35 (re-verificada en v36)

Los 35 ZIPs de `~/workspace/your_files/dexter-clon-backend-v*-20261206.zip`
pasan `zipfile.testzip()` en memoria (sin extraer): 35/35 OK.
md5: v35 `7f90589b…` (= el registrado en ENTRADA-v36.md), v34
`84263bcce53330168b1ba75bc65437ab` (= el registrado en
ENTRADA-v35.md), v33 `6e5854a6…` (= el registrado en ENTRADA-v34.md),
v32 `72b36d86…`, v31 `c9af5dd6…`, v30 `d3a71a8f…`, v24 `eac05a55…`
(= MEMORY.md), v17 `ba9e0d96…` (= MEMORY.md). Captura-total
intacta (md5 `40be5a21…`, no tocada en v36).
