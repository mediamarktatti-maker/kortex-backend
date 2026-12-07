# Informe v34 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v34 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v33 (113/113 tests; `server.py`
md5 `c94efe08ead57c66e076c9a5294ed26a`). **Tests 114/114 PASS** (62 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_62`). `server.py` md5
**`90399aca6ad83c27a77d375d910c76d3`** (sha256 `3192d7dd…`);
`VERSION` = `dexter-clon-backend-v34`. Replay clon vs sondeo:
strict **272 EXACTO / 0 CLASE / 6 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/0/164/18 — **sin cambios respecto a v33** (los 6 DIVERGENTE
de strict siguen siendo los deliberados de v33: H01/H05/H06 por el
release `fc04fdd` y el host widgets muerto, T01, T04 y U01a).

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v33
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v34/informe-sesion-v34.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, décima vez
  consecutiva** ((a) [204,055, 205,055] s / (b) [204,222,
  205,222] s); gap 18,691/18,716 s — en rango, sin aviso (el mínimo
  de la serie sigue 17,539 s de v24a); clasificación v19 confirmada,
  NO reabierta; **`device_id` SE MANTIENE en `6ef83b0d…`**
  (10ª/11ª pasada consecutiva); causa del cambio de v30 sigue NO
  VERIFICADA. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v33.
  AutoBlur en frío: 0 intentos. Sin nuevo outlier de latencia.
  Propuesta: mantener DUR=195 en v35.
- **Bloque 2 — feed R2 + Clerk, decimoctava ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v34/informe-feed-clerk-v34.md`.
  **Hallazgo: LM de K01 vuelve a la generación de v31** (18:39:38 GMT,
  LAX, HIT); K02 pasa a una generación nueva (19:53:57 GMT, ATL,
  HIT). Cuerpos byte-idénticos, no es un cambio del backend; K07
  `/v1/client` solo cambia el id de cliente anónimo efímero +
  timestamps — normalizado, byte-idéntico a v33. JWKS 19ª ventana
  sin rotación. Comparación con el clon 16/16 byte-idéntica.
  **Lección v33 APLICADA en v34:** el script de redacción ya cubre
  `Authorization:` (`^Authorization:\s*\S+` →
  `Authorization: <redacted>`; K07, 1 línea; 0 `Authorization:` con
  valor en ningún fichero).
- **Bloque 3 — verificación en vivo de `/health` (release) antes de
  parchear: el release sigue `fc04fdd`** (2026-12-06 19:53:32 UTC:
  200, 71 B, uptime_s 21470; `/widgets/health` sin clave sigue 401
  38 B). Sin redespliegue desde v33, **sin parche en ese punto**.
- **Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO, pero con NOVEDAD de ruta.** La ruta del
  navegador sigue AGOTADA (cloud 20:13 CET y Chrome device 20:16
  CET). **Novedad 21:04 CET: SSH a su PC por Tailscale VERIFICADO**
  (jhons@100.119.235.93, `hostname` → EA666EALN, EXIT=0 en 2,8 s).
  Siguiente paso (pendiente de javier): él se loguea en la app
  Dexter de su PC SIN proxy primero (Clerk falla bajo MITM), luego
  instalar mitmproxy + certificado y capturar. No es parte de v34;
  no se usó ninguna credencial. B265–B269 + C07 + B178 siguen
  `sin_implementar` con evidencia.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v34.md` y
  `k07-efimero-v34.md`; `VERSION` v34; comentario del gate
  actualizado; literales de cabecera v33→v34 (count=13); **literal
  de `tests/run_tests.py` corregido: "realtime 26 tests" →
  "realtime 28 tests"** (matiz de informe-v33 §7; la suite realtime
  tiene 28 métodos; no se toca la suite); nuevo `test_62`. **Sin
  cambio de comportamiento**: router sigue 305/305, estado 305,
  `sin_implementar: 5`, `externo_501: 14`. El generador del parche
  tuvo 1 incidencia de herramienta (corregida, ver §10); el parche
  se verificó antes de ejecutar y se aplicó limpio.
- **Docker**: sigue BLOQUEADO (no re-probado en v34: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v33 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v33, 195 s
por pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito). Informe completo en
`cliente-local/sesion-v34/informe-sesion-v34.md`.

- Setup: `cliente-local/sesion-v34/` copiado de sesion-v33
  (packed 318 MB, asar md5 `a33e5397…`); scripts sed v33→v34;
  el texto "clon v32"/"Clon v32 propio" se corrigió a "clon
  v33"/"Clon v33 propio" **antes** de las sesiones;
  `app-update.yml` cambiado a `http://127.0.0.1:18087/prod`
  **antes** de la primera pasada, restaurado después (diff limpio
  vs `app-update.yml.v34-backup`). `sesion-v33/` intacto (0
  ficheros modificados).
- Pasada (a) 19:57:18–20:00:51 UTC; pasada (b) 20:03:35–20:07:09
  UTC. Clon v33 en 18087, PIDs 20161 (a) / 21096 (b), parados
  por PID exacto; puertos libres después. DUR=195, 14 muestreos,
  Electron vivo durante toda la sesión.
- **Gaps: (a) 18,691 s / (b) 18,716 s** (1ª +7,702/+8,218 s; 2ª
  +26,393/+26,934 s, dentro de la banda 25,34–30,00 s) — ambos
  > 17,5 s; clasificación v19 confirmada, NO reabierta.
  Serie: 47 sesiones, mínimo sigue 17,539 s (v24a).
- **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, décima vez
  consecutiva (v25–v34):** (a) [204,055, 205,055] s, (b)
  [204,222, 205,222] s. Ancla del proxy: [203,829, 204,829] /
  [204,110, 205,110] s. Última línea Chromium +201,250 s (a) /
  +200,946 s (b) tras el último POST.
- **`device_id`/`install_id` SE MANTIENE en `6ef83b0d…`**
  (completo `6ef83b0d14c824014cd131b6396702e3`) — 10ª/11ª pasada
  consecutiva (v30a, v30b, intento v31-updater, v31a, v31b, v32a,
  v32b, v33a, v33b, v34a, v34b); también verificado en el leveldb
  final de userData (a). Causa del cambio de v30 sigue NO
  VERIFICADA. Sondas (a) 12/12 con valores v33; (b) **13/13
  byte-idénticas** a v18–v33 (shas d0161c4b, cdf0999b, 91d4e3c2,
  eb034864, 8015aa08, f60254ae, dcee3111, ce6c11c5, 1fb253bc,
  5c81d915, 44136fa3, a57ba66f). Manifiesto md5 `236079a2…`,
  latest.yml md5 `be883356…`. Sondas AutoBlur/B269/C07 post-sesión
  6/6 con shas idénticos (`939e19a6`, `49f86dea`, `99284e92`,
  `49cc7f60`, `00c4992f`, `5f82b1bb`). AutoBlur en frío: 0 intentos.
  `electron.log` 94 líneas en ambas pasadas; `proxy.ndjson` 7
  eventos en ambas; multiset (a) vs (b) 0 líneas; multiset vs
  V33/V33b idéntico salvo 4 líneas de ruta (el diff ordenado de
  (a) mezcla reordenación de las mismas líneas por timing).
  `ui-updates` idénticos salvo `at` (e idénticos a v33a salvo
  `at`); `state.json` idéntico. Latencias, sin nuevo outlier:
  ui-updates 247,7/215,6 ms, access/status 229,6/116,8 ms,
  OPTIONS 10,5/6,1 ms (máximo de la serie access/status sigue
  318,9 ms de v32b). 0 401s en las sesiones. Logs del clon: (a)
  19 líneas, (b) 28 líneas (1 línea por petición real). Clave
  re-localizada: variable `Y1` (no `e1`), 1 ocurrencia en el
  segmento de 2.000 caracteres junto a PUBLIC KEY, sha256[:8]
  `933ad702`, len 14; `grep -c Y1` en main.js = 4.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene
  como valor de trabajo para v35.

## 2. Bloque 2 — feed R2 + Clerk, decimoctava ventana: sin cambios reales

Ventana 2026-12-06 19:53:55–19:54:08 UTC. Informe en
`feed-clerk-v34/informe-feed-clerk-v34.md`. Scripts copiados de
v33 por sed; comparación con el clon en el puerto 18097 (PID
19968, parado por PID exacto).

- **11/11 sondas sin cambio real de cuerpo.** Feed sigue 3.5.4
  (no hay 3.5.5): latest.yml 357 B `dcee3111`, latest-mac.yml
  864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
  latest-linux.yml 404 27.150 B `62c1c0b2`, instalador HEAD
  `Content-Length: 115048880`, mismo ETag/LM.
- K01 JWKS 450 B `5d8dd15b` — **19ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX, `CF-Cache-Status:
  HIT` — **misma generación que v31** (mismo instante y mismo PoP);
  cuerpo byte-idéntico. K02 environment 9.510 B raw `17a4a508`;
  LM 19:53:57 GMT, PoP ATL, `CF-Cache-Status: HIT` (v33: 19:32:05
  IAD EXPIRED). K03 320.433 B `905c8681`, K08 404 19 B `b16e1576`,
  K09 302 74 B `15591e66` (mismo Location
  `.../oauth/authorize/continue`). K07 300 B sha `029054c2`
  (v33 `afd7cb29`) — solo id efímero (`client_3N78eZUy…` vs
  `client_3N75zgFz…`) + timestamps (1796586840377 vs
  1796585528284); **normalizado byte-idéntico**.
- Comparación con el clon: **16/16 rutas byte-idénticas a v33**
  (cuerpos del feed byte-idénticos al real de hoy; Clerk con
  clave 404 NestJS 93/86/81/79/87 B; sin clave 401 38 B
  `d0161c4b`; `/prod/latest-linux.yml` clon 404 93 B vs R2 404
  27.150 B — situación conocida).
- Redacción: NEL (`report/v4?s=`) + set-cookie redactados en 6/6
  ficheros Clerk, líneas preservadas (34/34/23/35/26/25).
  **Lección v33 APLICADA:** el script `redact-headers-v34.py`
  ya incluye la regla `^Authorization:\s*\S+` →
  `Authorization: <redacted>` — en v34 Clerk devolvió el JWT del
  cliente efímero en K07 y quedó redactado por el script (1
  línea, 35 líneas preservadas; 0 `Authorization:` con valor en
  ningún fichero). El JWT era del cliente anónimo creado por la
  propia sonda (no de javier) y no se reproduce en ningún informe.
- C02/C04 siguen bloqueados (aprobación expirada desde v17/v18),
  no reintentados.

## 3. Bloque 3 — verificación en vivo de `/health`: release sigue `fc04fdd`

Antes de parchear, el coordinador verificó con curl el 2026-12-06
19:53:32 UTC: `GET /health` del backend real → **200, 71 B,
`{"status":"ok","api_version":"v1","uptime_s":21470,"release":"fc04fdd"}`**
— mismo release que v33 (sin redespliegue desde el de ~13:55 UTC).
`/widgets/health` sin clave sigue 401 38 B. **Sin parche en ese
punto.** El clon sirve `/health` 200, 72 B, release `fc04fdd`
(verificado por sonda directa post-parche en 18099; el uptime del
clon es de 6 dígitos desde su propio arranque, documentado desde
v4).

## 4. Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO, con novedad de ruta

Solo con la sesión Clerk firmada de javier. La ruta del navegador
está agotada (cloud 20:13 CET, Chrome device 20:16 CET). **Novedad
recibida durante v34 (21:04 CET, vía MEMORY.md): SSH a su PC por
Tailscale VERIFICADO** — jhons@100.119.235.93, `hostname` →
EA666EALN, EXIT=0 en 2,8 s, sin espera de aprobación; sshd como
servicio manual (OpenSSH MSI v10.4.0.0); helper de túnel en
`~/workspace/tools/tailscale-connect.py`. Siguiente paso (pendiente
de javier): él se loguea en la app Dexter de su PC SIN proxy primero
(Clerk falla bajo MITM), luego instalar mitmproxy + certificado y
capturar. **No es parte de v34 y no se hizo ningún acceso en esta
versión** (el coordinador no abrió ninguna sesión SSH; la
verificación la hizo otro agente y quedó registrada en MEMORY.md).
B265–B269 + C07 + B178 siguen `sin_implementar` con evidencia.

## 5. Parches aplicados (coordinador)

Script `aplicar-parche-v34.py` (reproducible; generado por
`tools/gen-parche-v34.py` desde `aplicar-parche-v33.py`; backups
`.v33` de los 4 ficheros tocados). Método anti-escape por
extracción: los textos viejos con comillas/barras/saltos se
extraen de los ficheros reales en tiempo de generación por
ancla única y se emiten con `repr()`; los nuevos se construyen
con `.replace()` o literales sin barra invertida.

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v34.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, décima vez
  consecutiva; gap 18,691/18,716 s — en rango, sin aviso;
  `device_id` SE MANTIENE en `6ef83b0d…`, 10ª/11ª pasada
  consecutiva) y `k07-efimero-v34.md` (K07 `/v1/client` solo id
  efímero + timestamps, normalizado byte-idéntico; LM K01
  18:39:38 GMT (LAX, misma generación que v31), K02 nueva LM
  19:53:57 GMT (ATL, HIT); JWKS 19ª ventana sin rotación;
  lección v33 APLICADA: `Authorization:` ya la redacta el
  script). Sin doc de release (el release sigue `fc04fdd`); el
  bloque `doc_release` de v33 se eliminó del script generado.
- **P3 — server.py**: `VERSION` v33 → v34; comentario del gate
  actualizado. **Sin cambio de comportamiento**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`.
  Sondas directas post-parche: `/health` 200, 72 B, release
  `fc04fdd`; `/widgets/health` sin clave 401 38 B; con clave 404
  86 B sha `f7f72b21` (ver §7).
- **P4 — tests**: literales de cabecera v33→v34 (count=13:
  test_49..test_61); **literal de `tests/run_tests.py`
  "realtime 26 tests" → "realtime 28 tests"** (la suite realtime
  tiene 28 métodos, verificados por conteo; no se toca la suite);
  **nuevo `test_62`**
  `test_62_silencio_189_dur195_v34_y_k07_y_authorization`
  (fragmentos del silencio, K07 y redacción `Authorization:` en
  los 2 docs nuevos; literal "realtime 28 tests"; router 305,
  B269 `sin_implementar`, C07 `externo_501`, cabecera v34).
  El harness `jreq` envía `X-API-Key: test` por defecto;
  `con_clave=False` la omite.
- **P5 — README**: título v34 + párrafo v34 (silencio 10ª vez,
  gaps, `device_id` 10ª/11ª, DUR=195 para v35, feed 18ª ventana,
  JWKS 19ª, K07, LM K01/K02, redacción `Authorization:` aplicada,
  release sigue `fc04fdd`, SSH Tailscale verificado 21:04 CET,
  tests 114/114). Las 4 menciones de release/widgets de v33 ya
  estaban aplicadas; sus `replace()` se eliminaron del script.

## 6. Cambios en v34 (ficheros)

- `server.py` (md5 `90399aca…`, sha256 `3192d7dd…`): `VERSION`
  v34; comentario del gate actualizado. Sin cambio de
  comportamiento.
- `silencio-189-v34.md`: nuevo.
- `k07-efimero-v34.md`: nuevo.
- `feed-clerk-v34/` (nuevo): `informe-feed-clerk-v34.md`,
  `sonda-feed-clerk-v34.py`, `compara-clon-v34.py`,
  `redact-headers-v34.py` (con la regla `Authorization:`),
  `resultados-v34.json`, `clon-comparacion-v34.json`, 11 sondas
  (cuerpos/cabeceras/metas), `clon-18097.log`, `clon-test.db`.
- `cliente-local/sesion-v34/` (nuevo): `informe-sesion-v34.md`,
  scripts sed v33→v34, `packed/` (318 MB, asar `a33e5397…`),
  logs de las dos pasadas, DBs propias, `app-update.yml.v34-backup`.
- `tests/test_server.py` (md5 `c59b5ab2…`): **nuevo `test_62`**;
  literales de cabecera (count=13) a v34.
- `tests/run_tests.py` (md5 `223667f3…`): literal "realtime 28 tests".
- `tests/RESULTADOS.md`: regenerado (114/114).
- `README.md` (md5 `9e173c86…`): título v34, párrafo v34, tests 114.
- Copias de seguridad: `server.py.v33`,
  `tests/test_server.py.v33`, `tests/run_tests.py.v33`,
  `README.md.v33`.
- Nuevos informes: `informe-v34.md` (este),
  `cliente-local/sesion-v34/informe-sesion-v34.md`,
  `feed-clerk-v34/informe-feed-clerk-v34.md`,
  `aplicar-parche-v34.py`, `ENTRADA-v35.md`,
  `replay-v11/resultados-replay-v34.json`,
  `tools/gen-package-v34.py`, `tools/package-v34.py`,
  `tools/gen-parche-v34.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`,
  `datos/`, `docker-compose.yml`.

## 7. Tests

**114/114 PASS** (`python3 tests/run_tests.py`, 62 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras el parche:
**114/114 directa, sin fallos**. `test_62` nuevo en verde a la
primera. (La salida muestra un `ConnectionResetError` del
`socketserver` del harness de tests, artefacto conocido sin efecto
en el resultado: 114/114 PASS, 0 FAIL.) Sondas directas post-parche
sobre el clon en 18099: `/health` 200, 72 B,
`{"status":"ok","api_version":"v1","uptime_s":100016,"release":"fc04fdd"}`;
`/widgets/health` sin clave 401 38 B
`{"ok":false,"error":"MISSING_API_KEY"}`; con clave 404 86 B sha
`f7f72b21` `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`.
Puerto libre después (PID parado; el servidor tardó >6 s en arrancar,
como en v33).

## 8. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v33.json` verificada intacta antes de
re-ejecutar, md5 `3a6bfcc7…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 0 | 164 | 18 |
| strict | **272** | 0 | **6** | 18 |

**Sin cambios respecto a v33** (592 filas, sin ningún cambio de
clase). Los 6 DIVERGENTE de strict siguen siendo H01 (release
`fc04fdd` del clon vs `8effdc3` de la referencia del sondeo;
el clon coincide con el backend en vivo), H05/H06 (host widgets
muerto), T01 (intake Sentry local 200 vs 401 del sondeo sin DSN),
T04 (traza Cloudflare en vivo) y U01a (referencia del sondeo
3.5.3 desactualizada; el clon sirve la 3.5.4 real actual).
B269/C07 no están en el sondeo. `resultados-replay.json`
actualizado; copia v33 en `resultados-replay-v33.json` (md5
`3a6bfcc7…`), copia v34 en `resultados-replay-v34.json` (md5
`d69f8b76…`). `server.py` sha256 del replay: `3192d7dd…` (=
el entregado).

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`. **Novedad v34: SSH a su PC por Tailscale
  VERIFICADO 21:04 CET** (jhons@100.119.235.93, EA666EALN);
  siguiente paso pendiente de javier: loguearse en la app Dexter
  de su PC sin proxy, luego mitmproxy + certificado y captura.
  La ruta del navegador sigue AGOTADA.
- Respuestas reales de los 7 sub-paths `/screen-watch/*`
  (exigen sesión Clerk firmada de javier; misma ruta).
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Contenido de un `settings.json` persistido real (con AutoBlur
  encendido por el usuario).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34 usaron el packed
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
  de hoy (decimoctava ventana 19:54 UTC).
- **Matiz nuevo de v34**: el LM de K01 vuelve a la generación de
  v31 (18:39:38 GMT, LAX) con el cuerpo byte-idéntico; K02 pasa
  a una generación nueva (19:53:57 GMT, ATL, HIT). En ventanas
  futuras seguir anotando LM + PoP sin alarmarse por retrocesos,
  avances ni cambios de PoP. **Y el `device_id` se mantiene en
  `6ef83b0d…` (10ª/11ª pasada consecutiva)**: vigilar en v35 si se
  mantiene (12ª/13ª pasada) o cambia de nuevo; la causa del cambio
  de v30 sigue NO VERIFICADA.
- **Aviso de v34 (vigilar en v35):** el gap mínimo de la serie
  sigue 17,539 s (v24a); los gaps de v34 (18,691/18,716 s) están en
  rango, sin aviso. Si un gap cae < 17,5 s se reabre la
  clasificación v19. **Y el release del backend real sigue
  `fc04fdd`**: el clon ya lo sigue; si el backend se redespliega
  de nuevo, el release del clon quedará desactualizado hasta la
  siguiente verificación en vivo de `/health`.
- Matiz cosmético pendiente (fuera del alcance del parche v34):
  `realtime/README-realtime.md:202` dice "26 tests" (la suite
  tiene 28 métodos); solo se corrigió el literal de
  `tests/run_tests.py` según ENTRADA-v34 §6.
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

1. **Incidencia de herramienta (generador del parche, 1 fallo,
   corregido antes de aplicar):** el `rep()` de P5 con
   `'"Tests 112/112, router 305/305."'` (con comillas) contó 1
   en vez de 2: el nuevo del párrafo es un prefijo de la cadena
   larga, sin cierre tras el punto. Corregido con el texto sin
   comillas (count=2) + un `rep()` aparte para `**v33 establece`
   → `**v34 establece` (ese fragmento queda fuera del ancla del
   párrafo). El parche generado se verificó antes de ejecutar
   (docs embebidos byte-idénticos, sintaxis OK con `-W error`,
   7 anclas críticas con sus conteos exactos: gate 1, VERSION 1,
   cabeceras 13/13, ancla test_62 1, "realtime 26 tests" 1,
   título README 1, "Tests 113/113" 1) y se aplicó limpio (RC=0).
   **Lección v34 (generadores):** al contar ocurrencias de un
   literal que es prefijo de una cadena larga, contar sin las
   comillas de cierre; y revisar que el ancla de un párrafo no
   deje fuera su prefijo (`**vNN establece`).
2. **Incidencia de sonda (sin efecto):** la primera sonda directa
   post-parche falló porque el servidor aún arrancaba (6 s no
   bastaron; en v33 pasó lo mismo con el puerto posicional);
   reintentada a los ~10 s y las 3 sondas dieron los valores
   esperados. El proceso quedó un momento escuchando tras el
   `kill` del PID del subshell (el PID real era otro, 23556,
   verificado con `ss -ltnp`); cerrado por PID exacto, puerto
   libre verificado.
3. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los tres bloques; el informe de sesión no
   contiene el valor de la clave; el informe de feed no contiene
   valores NEL sin redactar ni `Authorization:` con valor,
   verificado por el coordinador; el JWT del cliente efímero de
   K07 quedó redactado por el script y no se reproduce en ningún
   informe; el informe no contiene ninguna credencial SSH — solo
   el usuario/host de la verificación registrada en MEMORY.md).

## 11. Integridad de v1–v33 (re-verificada en v34)

Los 33 ZIPs de `~/workspace/your_files/dexter-clon-backend-v*-20261206.zip`
pasan `zipfile.testzip()` en memoria (sin extraer): 33/33 OK.
md5: v33 `6e5854a6…` (= el registrado en ENTRADA-v34.md), v32
`72b36d86…`, v31 `c9af5dd6…`, v30 `d3a71a8f…`, v24 `eac05a55…`
(= MEMORY.md), v17 `ba9e0d96…` (= MEMORY.md). Captura-total
intacta (md5 `40be5a21…`, no tocada en v34).
