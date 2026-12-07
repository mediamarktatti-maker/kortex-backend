# Informe v35 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** v35 del clon (trabajo en
`~/workspace/dexter-clon/`). Base: v34 (114/114 tests; `server.py`
md5 `90399aca6ad83c27a77d375d910c76d3`). **Tests 115/115 PASS** (63 servidor + 28 realtime
+ 24 STRICT_AUTH; nuevo `test_63`). `server.py` md5
**`de1293ee4c10ae553063a6208610d174`** (sha256 `9e55cb14…`);
`VERSION` = `dexter-clon-backend-v35`. Replay clon vs sondeo:
strict **272 EXACTO / 0 CLASE / 6 DIVERGENTE / 18 NO_COMPARABLE**,
dev 114/0/164/18 — **sin cambios respecto a v34** (los 6 DIVERGENTE
de strict siguen siendo los deliberados de v33: H01/H05/H06 por el
release `fc04fdd` y el host widgets muerto, T01, T04 y U01a).

## Resumen

- **Bloque 1 — sesión del cliente 3.5.4 packed contra el clon v34
  (dos pasadas, DUR=195): VERIFICADO, sin regresión, sin parche.**
  Informe en `cliente-local/sesion-v35/informe-sesion-v35.md`.
  **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, undécima vez
  consecutiva** ((a) [202,821, 203,821] s / (b) [205,211, 206,211] s);
  gap 18,738/19,046 s — en rango, sin aviso (el mínimo de la serie
  sigue 17,539 s de v24a); clasificación v19 confirmada, NO
  reabierta; **NOVEDAD: el `device_id` / `install_id` CAMBIA a
  `27af5841…`** en ambas pasadas — primer cambio desde v30, tras 11
  pasadas consecutivas con `6ef83b0d…`; el nuevo valor es estable en
  las dos pasadas de v35; causa NO VERIFICADA. Sondas (a) 12/12 y
  (b) 13/13 byte-idénticas a v18–v34. AutoBlur en frío: 0 intentos.
  Sin nuevo outlier de latencia. Propuesta: mantener DUR=195 en v36.
- **Bloque 2 — feed R2 + Clerk, decimonovena ventana: SIN CAMBIOS
  reales.** 11/11 sondas sin cambios de cuerpo. Informe en
  `feed-clerk-v35/informe-feed-clerk-v35.md`.
  **Hallazgo: LM de K01 sigue en la generación de v31/v34**
  (18:39:38 GMT, LAX, HIT); K02 pasa a una generación nueva
  (20:32:18 GMT, EWR, EXPIRED). Cuerpos byte-idénticos, no es un
  cambio del backend; K07 `/v1/client` solo cambia el id de cliente
  anónimo efímero + timestamps — normalizado, byte-idéntico a v34.
  JWKS 20ª ventana sin rotación. Comparación con el clon 16/16
  byte-idéntica. **Redacción `Authorization:` aplicada por 2ª vez**
  (K07, 1 línea; 0 `Authorization:` con valor en ningún fichero).
- **Bloque 3 — verificación en vivo de `/health` (release) antes de
  parchear: el release sigue `fc04fdd`** (2026-12-06 20:18:19 UTC:
  200, 71 B, `{"status":"ok","api_version":"v1","uptime_s":22958,"release":"fc04fdd"}`;
  `/widgets/health` sin clave sigue 401 38 B). Sin redespliegue desde
  v34, **sin parche en ese punto**.
- **Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch
  reales: BLOQUEADO, pero con NOVEDAD de ruta.** La ruta del
  navegador sigue AGOTADA. **Novedad 21:32 CET: la captura mitmproxy
  YA ESTÁ GRABANDO en su PC** (mitmdump pid 4732 en 0.0.0.0:8080,
  `C:\Users\jhons\dexter-captura-pro.mitm`, 363.960 B a las 21:32, 9
  procesos Dexter; proxy del sistema WinINET 127.0.0.1:8080 recogido
  por Dexter sin relanzar; CA en LocalMachine\Root — BORRAR al
  terminar). Pendiente: que javier use la app para generar tráfico
  Pro y traer el `.mitm`. **Novedad 21:37 CET: javier eligió que el
  coordinador controle la app a distancia** (capturas de pantalla +
  clic; solo navegación, prohibido comprar/iniciar sesión de
  AutoBlur/desloguear) para abrir AutoBlur, plantillas y
  facturación. Es trabajo de otra vía; **en v35 no se hizo ningún
  acceso SSH**. B265–B269 + C07 + B178 siguen `sin_implementar` con
  evidencia.
- **Parches aplicados (P1 datos, P2 docs, P3 server.py, P4 tests,
  P5 README)**: docs nuevos `silencio-189-v35.md` y
  `k07-efimero-v35.md`; `VERSION` v35; comentario del gate
  actualizado; literales de cabecera v34→v35 (count=14); **literal
  de `realtime/README-realtime.md:202` corregido: "26 tests" →
  "28 tests"** (matiz de informe-v34 §9; la suite realtime tiene 28
  métodos; el literal de `run_tests.py` ya se corrigió en v34);
  nuevo `test_63`. **Sin cambio de comportamiento**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`. El
  generador del parche tuvo 1 incidencia de herramienta (corregida,
  ver §10); el parche se verificó antes de ejecutar y se aplicó
  limpio.
- **Docker**: sigue BLOQUEADO (no re-probado en v35: re-probado
  en v20 con el mismo error terminal; sin cambio de entorno).

## 1. Bloque 1 — sesión packed 3.5.4 vs clon v34 (dos pasadas, DUR=195)

Trabajador: cliente real 3.5.4 packed contra el clon v34, 195 s
por pasada, feed `.../prod`, sin login, sin Clerk. Pasada (a) SIN
`DEXTER_CLON_API_KEY` y pasada (b) CON la clave real (solo en
memoria y en el entorno del proceso; valor nunca impreso ni
escrito). Informe completo en
`cliente-local/sesion-v35/informe-sesion-v35.md`.

- Setup: `cliente-local/sesion-v35/` copiado de sesion-v34
  (packed 318 MB, asar md5 `a33e5397…`); scripts sed v34→v35;
  el texto "clon v33"/"Clon v33 propio" se corrigió a "clon
  v34"/"Clon v34 propio" **antes** de las sesiones;
  `app-update.yml` cambiado a `http://127.0.0.1:18087/prod`
  **antes** de la primera pasada, restaurado después (diff limpio
  vs `app-update.yml.v35-backup`). `sesion-v34/` intacto (0
  ficheros modificados).
- Pasada (a) 20:20:26–20:23:59 UTC; pasada (b) 20:27:27–20:31:00
  UTC. Clon v34 en 18087, PIDs 2115 (a) / 3089 (b), parados
  por PID exacto; puertos libres después. DUR=195, 14 muestreos,
  Electron vivo durante toda la sesión.
- **Gaps: (a) 18,738 s / (b) 19,046 s** (1ª +9,118/+6,584 s; 2ª
  +27,856/+25,630 s, dentro de la banda 25,34–30,00 s) — ambos
  > 17,5 s; clasificación v19 confirmada, NO reabierta.
  Serie: 49 sesiones, mínimo sigue 17,539 s (v24a).
- **Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS, undécima vez
  consecutiva (v25–v35):** (a) [202,821, 203,821] s, (b)
  [205,211, 206,211] s. Ancla del proxy: [202,679, 203,679] /
  [205,053, 206,053] s. Última línea Chromium +199,415 s (a) /
  +202,154 s (b) tras el último POST.
- **NOVEDAD: `device_id` / `install_id` CAMBIA a `27af5841…`** en
  ambas pasadas — primer cambio desde v30, tras 11 pasadas
  consecutivas con `6ef83b0d…` (v30a–v34b); el nuevo valor es
  estable en las dos pasadas de v35. Verificado también en el
  leveldb final de (a) (contiene `27af5841`, NO `6ef83b0d`).
  Descartado: `/etc/machine-id` (`0a595979…`), `~/.config/` y
  `~/.cache` fuera de Dexter (sin el id viejo), la caída del túnel
  Tailscale ~20:18 UTC (de vuelta ~20:25 UTC, el id NO revierte
  en (b)). Causa del cambio sigue NO VERIFICADA. Sondas (a)
  12/12 con valores v34; (b) **13/13 byte-idénticas** a v18–v34
  (shas d0161c4b, cdf0999b, 91d4e3c2, eb034864, 8015aa08, f60254ae,
  dcee3111, ce6c11c5, 1fb253bc, 5c81d915, 44136fa3, a57ba66f).
  Manifiesto md5 `236079a2…`, latest.yml md5 `be883356…`. Sondas
  AutoBlur/B269/C07 post-sesión 6/6 con shas idénticos
  (`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`, `00c4992f`,
  `5f82b1bb`). AutoBlur en frío: 0 intentos. `electron.log` 94
  líneas en ambas pasadas; `proxy.ndjson` 7 eventos en ambas;
  multiset (a) vs (b) 0 líneas; multiset vs V34/V34b idéntico salvo
  4 líneas de ruta (el diff ordenado de (a) mezcla reordenación
  de la misma línea por timing). `ui-updates` idénticos salvo `at`;
  `state.json` idéntico. Latencias, sin nuevo outlier:
  ui-updates 216,7/238,2 ms, access/status 210,0/160,2 ms,
  OPTIONS 3,2/2,1 ms (máximo de la serie access/status sigue
  318,9 ms de v32b). 0 401s en las sesiones. Logs del clon: (a)
  19 líneas, (b) 27 líneas (1 línea por petición real). Clave
  re-localizada: variable `Y1` (no `e1`), 1 ocurrencia en el
  segmento de 2.000 caracteres junto a PUBLIC KEY, sha256[:8]
  `933ad702`, len 14; `grep -c Y1` en main.js = 4.
- Matiz de harness: las consultas al manifiesto NO pasan por el
  proxy (0 líneas `manifest` en `proxy.ndjson` en v35 **y en
  v34**); van directas al clon y sus tiempos se toman del log del
  clon. Comportamiento establecido, no un cambio.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene
  como valor de trabajo para v36.

## 2. Bloque 2 — feed R2 + Clerk, decimonovena ventana: sin cambios reales

Ventana 2026-12-06 20:32:08–20:32:25 UTC. Informe en
`feed-clerk-v35/informe-feed-clerk-v35.md`. Scripts copiados de
v34 por sed; comparación con el clon en el puerto 18097 (PID
4268, parado por PID exacto).

- **11/11 sondas sin cambio real de cuerpo.** Feed sigue 3.5.4
  (no hay 3.5.5): latest.yml 357 B `dcee3111`, latest-mac.yml
  864 B `a7fb4f23`, manifiesto 65.621 B `8015aa08`,
  latest-linux.yml 404 27.150 B `62c1c0b2`, instalador HEAD
  `Content-Length: 115048880`, mismo ETag/LM.
- K01 JWKS 450 B `5d8dd15b` — **20ª ventana sin rotación**; LM
  `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX, `CF-Cache-Status:
  HIT` — **misma generación que v31/v34** (mismo instante y mismo
  PoP); cuerpo byte-idéntico. K02 environment 9.510 B raw
  `17a4a508`; LM 20:32:18 GMT, PoP EWR, `CF-Cache-Status: EXPIRED`
  (v34: 19:53:57 GMT, ATL, HIT). K03 320.433 B `905c8681`, K08 404
  19 B `b16e1576`, K09 302 74 B `15591e66` (mismo Location
  `.../oauth/authorize/continue`). K07 300 B sha `db3425bf`
  (v34 `029054c2`) — solo id efímero (`client_3N7DJ…` vs
  `client_3N78eZUy…`) + timestamps (1796589141790 vs
  1796586840377); **normalizado byte-idéntico**.
- Comparación con el clon: **16/16 rutas byte-idénticas a v34**
  (cuerpos del feed byte-idénticos al real de hoy; Clerk con
  clave 404 NestJS 93/86/81/79/87 B; sin clave 401 38 B
  `d0161c4b`; `/prod/latest-linux.yml` clon 404 93 B vs R2 404
  27.150 B — situación conocida). Incidencia de harness (sin
  efecto): la primera ejecución de `compara-clon-v35.py` se hizo
  sin arrancar el clon (16 rutas a 0 B); repetida con el clon vivo
  en 18097, 16/16 OK.
- Redacción: NEL (`report/v4?s=`) + set-cookie redactados en 6/6
  ficheros Clerk, líneas preservadas (34/34/23/35/26/25).
  **Redacción `Authorization:` aplicada por 2ª vez:** el script
  `redact-headers-v35.py` ya incluye la regla
  `^Authorization:\s*\S+` → `Authorization: <redacted>` — en v35
  Clerk devolvió el JWT del cliente efímero en K07 y quedó
  redactado por el script (1 línea, 35 líneas preservadas; 0
  `Authorization:` con valor en ningún fichero). El JWT era del
  cliente anónimo creado por la propia sonda (no de javier) y no
  se reproduce en ningún informe.
- C02/C04 siguen bloqueados (aprobación expirada desde v17/v18),
  no reintentados.

## 3. Bloque 3 — verificación en vivo de `/health`: release sigue `fc04fdd`

Antes de parchear, el coordinador verificó con curl el 2026-12-06
20:18:19 UTC: `GET /health` del backend real → **200, 71 B,
`{"status":"ok","api_version":"v1","uptime_s":22958,"release":"fc04fdd"}`**
— mismo release que v34 (sin redespliegue desde el de ~13:55 UTC).
`/widgets/health` sin clave sigue 401 38 B. **Sin parche en ese
punto.** El clon sirve `/health` 200, 72 B, release `fc04fdd`
(verificado por sonda directa post-parche en 18099; el uptime del
clon es de 6 dígitos desde su propio arranque, documentado desde
v4).

## 4. Bloque 4 — AutoBlur / B269 / C07 / sub-paths screen-watch reales: BLOQUEADO, con novedad de ruta

Solo con la sesión Clerk firmada de javier. La ruta del navegador
está agotada (cloud 20:13 CET, Chrome device 20:16 CET).
**Novedad recibida durante v35 (21:32 CET, vía MEMORY.md): la
captura mitmproxy YA ESTÁ GRABANDO en su PC** — mitmproxy 12.3.1
vía pip, CA instalada en LocalMachine\Root (thumbprint `533BE360…`;
BORRAR al terminar), mitmdump detached pid 4732 en 0.0.0.0:8080,
archivo `C:\Users\jhons\dexter-captura-pro.mitm` (9.812 → 250.655 B
en 90 s; 363.960 B verificado a las 21:32, mitmdump vivo, 9
procesos Dexter). Dexter en `E:\dexter\Dexter.exe` NO se relanzó
(GUI por SSH queda invisible) — proxy del sistema WinINET en vivo
(ProxyEnable=1, 127.0.0.1:8080, `<local>`) que Dexter recogió sin
reiniciar. Filtro al guardar: solo hosts Dexter. Al cerrar:
restaurar proxy original, borrar la CA, parar mitmdump y traer el
`.mitm`. **Novedad 21:37 CET: javier eligió que el coordinador
controle la app a distancia** (capturas de pantalla + clic; solo
navegación, prohibido comprar/iniciar sesión de AutoBlur/
desloguear) para abrir AutoBlur, plantillas y facturación.
Pendiente: generar tráfico Pro y traer el `.mitm`. Es trabajo de
otra vía; **en v35 no se hizo ningún acceso SSH** (el coordinador
no abrió ninguna sesión SSH; la verificación y el montaje los hizo
otro agente y quedaron registrados en MEMORY.md). B265–B269 + C07
+ B178 siguen `sin_implementar` con evidencia.

## 5. Parches aplicados (coordinador)

Script `aplicar-parche-v35.py` (reproducible; generado por
`tools/gen-parche-v35.py` desde `aplicar-parche-v34.py`; backups
`.v34` de los 4 ficheros tocados). Método anti-escape por
extracción: los textos viejos con comillas/barras/saltos se
extraen de los ficheros reales en tiempo de generación por
ancla única y se emiten con `repr()`; los nuevos se construyen
con `.replace()` o literales sin barra invertida.

- **P1 — spec: sin cambios.** 0 endpoints nuevos (B270/C08
  libres, no asignados).
- **P2 — docs nuevos**: `silencio-189-v35.md` (silencio ≥189 s
  establecido en ambas pasadas con DUR=195, undécima vez
  consecutiva; gap 18,738/19,046 s — en rango, sin aviso;
  `device_id` CAMBIA a `27af5841…` en ambas pasadas, primer cambio
  desde v30; causa NO VERIFICADA) y `k07-efimero-v35.md` (K07
  `/v1/client` solo id efímero + timestamps, normalizado
  byte-idéntico; LM K01 18:39:38 GMT (LAX, misma generación que
  v31/v34), K02 nueva LM 20:32:18 GMT (EWR, EXPIRED); JWKS 20ª
  ventana sin rotación; redacción `Authorization:` aplicada por
  2ª vez). Sin doc de release (el release sigue `fc04fdd`).
- **P3 — server.py**: `VERSION` v34 → v35; comentario del gate
  actualizado. **Sin cambio de comportamiento**: router sigue
  305/305, estado 305, `sin_implementar: 5`, `externo_501: 14`.
  Sondas directas post-parche: `/health` 200, 72 B, release
  `fc04fdd`; `/widgets/health` sin clave 401 38 B; con clave 404
  86 B sha `f7f72b21` (ver §7).
- **P4 — tests**: literales de cabecera v34→v35 (count=14:
  test_49..test_62); **literal de
  `realtime/README-realtime.md:202` corregido: "26 tests" →
  "28 tests"** (matiz de informe-v34 §9; la suite realtime tiene
  28 métodos, verificados por conteo; no se toca la suite; el
  literal de `tests/run_tests.py` ya se corrigió en v34);
  **nuevo `test_63`**
  `test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07`
  (fragmentos del silencio, del cambio de `device_id`, de K07 y
  de la redacción `Authorization:` en los 2 docs nuevos; literal
  "realtime 28 tests"; literal "28 tests" en README-realtime;
  router 305, B269 `sin_implementar`, C07 `externo_501`, cabecera
  v35). El harness `jreq` envía `X-API-Key: test` por defecto;
  `con_clave=False` la omite.
- **P5 — README**: título v35 + párrafo v35 (silencio 11ª vez,
  gaps, `device_id` CAMBIA a `27af5841…`, DUR=195 para v36, feed
  19ª ventana, JWKS 20ª, K07, LM K01/K02, redacción
  `Authorization:` por 2ª vez, release sigue `fc04fdd`, captura
  mitmproxy grabando en su PC desde 21:32 CET, tests 115).

## 6. Cambios en v35 (ficheros)

- `server.py` (md5 `de1293ee…`, sha256 `9e55cb14…`): `VERSION`
  v35; comentario del gate actualizado. Sin cambio de
  comportamiento.
- `silencio-189-v35.md`: nuevo.
- `k07-efimero-v35.md`: nuevo.
- `feed-clerk-v35/` (nuevo): `informe-feed-clerk-v35.md`,
  `sonda-feed-clerk-v35.py`, `compara-clon-v35.py`,
  `redact-headers-v35.py` (con la regla `Authorization:`),
  `resultados-v35.json`, `clon-comparacion-v35.json`, 11 sondas
  (cuerpos/cabeceras/metas), `clon-18097.log`, `clon-test.db`.
- `cliente-local/sesion-v35/` (nuevo): `informe-sesion-v35.md`,
  scripts sed v34→v35, `packed/` (318 MB, asar `a33e5397…`),
  logs de las dos pasadas, DBs propias, `app-update.yml.v35-backup`.
- `tests/test_server.py` (md5 `abe152b5…`): **nuevo `test_63`**;
  literales de cabecera (count=14) a v35.
- `tests/run_tests.py`: sin cambios (literal "realtime 28 tests"
  ya aplicado en v34).
- `realtime/README-realtime.md` (md5 `61351dae…`): literal "26
  tests" → "28 tests" (línea 202).
- `tests/RESULTADOS.md`: regenerado (115/115).
- `README.md` (md5 `a8469382…`): título v35, párrafo v35, tests 115.
- Copias de seguridad: `server.py.v34`,
  `tests/test_server.py.v34`, `tests/run_tests.py.v33` (de v34, sin
  tocar en v35), `README.md.v34`, `realtime/README-realtime.md.v34`.
- Nuevos informes: `informe-v35.md` (este),
  `cliente-local/sesion-v35/informe-sesion-v35.md`,
  `feed-clerk-v35/informe-feed-clerk-v35.md`,
  `aplicar-parche-v35.py`, `ENTRADA-v36.md`,
  `replay-v11/resultados-replay-v35.json`,
  `tools/gen-package-v35.py`, `tools/package-v35.py`,
  `tools/gen-parche-v35.py`.
- Sin cambios: `spec/endpoints.json`, `endpoints.json`,
  `endpoints-estado.json`, `schema.sql`, `auth/`, `realtime/`
  (salvo el literal del README), `datos/`, `docker-compose.yml`.

## 7. Tests

**115/115 PASS** (`python3 tests/run_tests.py`, 63 servidor + 28
realtime + 24 STRICT_AUTH). Primera ejecución tras el parche:
**115/115 directa, sin fallos**. `test_63` nuevo en verde a la
primera. Sondas directas post-parche sobre el clon en 18099:
`/health` 200, 72 B,
`{"status":"ok","api_version":"v1","uptime_s":100023,"release":"fc04fdd"}`;
`/widgets/health` sin clave 401 38 B
`{"ok":false,"error":"MISSING_API_KEY"}`; con clave 404 86 B sha
`f7f72b21` `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`.
Puerto libre después (PID parado; el servidor tardó >6 s en arrancar,
como en v34).

## 8. Replay clon vs sondeo (post-parche)

Re-ejecutado por el coordinador (`replay-v11/replay.py`, 2
pasadas dev+strict, sin peticiones al backend real; copia
`resultados-replay-v34.json` verificada intacta antes de
re-ejecutar, md5 `d69f8b76…` — lección v19):

| Modo | EXACTO | CLASE | DIVERGENTE | NO_COMPARABLE |
|---|---|---|---|---|
| dev | 114 | 0 | 164 | 18 |
| strict | **272** | 0 | **6** | 18 |

**Sin cambios respecto a v34** (592 filas, sin ningún cambio de
clase). Los 6 DIVERGENTE de strict siguen siendo H01 (release
`fc04fdd` del clon vs `8effdc3` de la referencia del sondeo;
el clon coincide con el backend en vivo), H05/H06 (host widgets
muerto), T01 (intake Sentry local 200 vs 401 del sondeo sin DSN),
T04 (traza Cloudflare en vivo) y U01a (referencia del sondeo
3.5.3 desactualizada; el clon sirve la 3.5.4 real actual).
B269/C07 no están en el sondeo. `resultados-replay.json`
actualizado; copia v34 en `resultados-replay-v34.json` (md5
`d69f8b76…`), copia v35 en `resultados-replay-v35.json` (md5
`c546a0d2…`). `server.py` sha256 del replay: `9e55cb14…` (=
el entregado).

## 9. Qué sigue NO VERIFICADO (acumulado)

- Respuestas reales de B265–B268, B269 y host del relay de
  detección (exigen sesión Clerk firmada de javier); si el
  backend real ya implementa `/auto-blur/*` y
  `/billing/blur-hours`. **Novedad v35: la captura mitmproxy YA
  ESTÁ GRABANDO en su PC desde 21:32 CET** (mitmdump pid 4732,
  `C:\Users\jhons\dexter-captura-pro.mitm`; 363.960 B a las 21:32)
  y **javier eligió a las 21:37 CET que el coordinador controle la
  app a distancia** (capturas + clic, solo navegación) para abrir
  AutoBlur, plantillas y facturación. Si esa vía genera tráfico
  Pro, v36 podrá implementar B265–B269 + C07 + B178 con cuerpos
  reales. En v35 no se hizo ningún acceso SSH.
- Respuestas reales de los 7 sub-paths `/screen-watch/*`
  (exigen sesión Clerk firmada de javier; misma ruta).
- Respuesta real de C07 (`GET /v1/commerce/products`, Clerk
  Frontend API; exige sesión Clerk).
- Contenido de un `settings.json` persistido real (con AutoBlur
  encendido por el usuario).
- Ejecución del cliente 3.5.4 en Mac (las sesiones v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35 usaron el packed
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
  de hoy (decimonovena ventana 20:32 UTC).
- **Matiz nuevo de v35**: el `device_id` / `install_id` CAMBIA a
  `27af5841…` en ambas pasadas (primer cambio desde v30, tras 11
  pasadas con `6ef83b0d…`); el nuevo valor es estable en las dos
  pasadas de v35. Descartado: `/etc/machine-id`, `~/.config/` y
  `~/.cache` fuera de Dexter, la caída del túnel Tailscale. **La
  causa del cambio sigue NO VERIFICADA**; vigilar en v36 si se
  mantiene `27af5841…` o cambia de nuevo.
- **Aviso de v35 (vigilar en v36):** el gap mínimo de la serie
  sigue 17,539 s (v24a); los gaps de v35 (18,738/19,046 s) están en
  rango, sin aviso. Si un gap cae < 17,5 s se reabre la
  clasificación v19. **Y el release del backend real sigue
  `fc04fdd`**: el clon ya lo sigue; si el backend se redespliega
  de nuevo, el release del clon quedará desactualizado hasta la
  siguiente verificación en vivo de `/health`.
- Matiz cosmético pendiente: ninguno (el literal
  `realtime/README-realtime.md:202` "26 tests" quedó corregido en
  v35; el de `run_tests.py` se corrigió en v34).
- Resto de la lista acumulada (véase ENTRADA-v35.md §5): 429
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
   corregido antes de aplicar):** la primera versión de
   `tools/gen-parche-v35.py` emitía la ruta Windows del `.mitm`
   con barras simples (`C:\Users\...`) dentro de una cadena
   Python del script generado — `\U` es un escape Unicode y el
   `aplicar-parche-v35.py` habría dado `SyntaxError`. Detectado
   en la revisión previa (el `repr()` de la línea mostraba 4
   barras literales en el generado); corregido en el generador
   usando barras normales (`C:/Users/jhons/dexter-captura-pro.mitm`,
   0 barras invertidas en el fichero generado) y regenerado;
   sintaxis OK con `-W error` y anclas verificadas antes de
   ejecutar (docs embebidos byte-idénticos, 7 anclas críticas con
   sus conteos exactos: gate 1, VERSION 1, cabeceras 14/14, ancla
   test_63 1, "26 tests" en README-realtime 1, título README 1,
   "Tests 114/114" 1). El parche se aplicó limpio (RC=0).
   **Lección v35 (generadores):** nunca emitir rutas Windows con
   barras invertidas en un script generado: usar barras normales
   (`C:/...`) o construirlas con `chr(92)`; verificar el nivel de
   barras con `repr()` antes de ejecutar el generado.
2. **Incidencia de harness (sesión, sin efecto):** la primera
   invocación de `normaliza-electron.py` pasó el fichero de salida
   como segundo argumento y el script lo trató como entrada
   (volcó el log normalizado a stdout y falló); repetido con
   redirección `>` como en v34, los 2 ficheros ordenados quedaron
   bien. **Lección v35 (harness):** `normaliza-electron.py`
   vuelca a stdout; siempre con redirección `>`, nunca con
   segundo argumento.
3. **Incidencia de harness (feed, sin efecto):** la primera
   ejecución de `compara-clon-v35.py` se hizo sin arrancar el clon
   en 18097 y devolvió 16 rutas a 0 B (sha del cuerpo vacío);
   repetida con el clon vivo, 16/16 byte-idénticas a v34.
   **Lección v35 (harness):** `compara-clon-vNN.py` NO arranca el
   clon: verificar el puerto 18097 en escucha antes de ejecutarlo.
4. **Incidencia de sonda (sin efecto):** la primera sonda directa
   post-parche se lanzó con la DB en `/tmp` (regla dura: nada en
   `/tmp`); parada antes de sondar, reiniciada con la DB bajo
   `~/workspace/dexter-clon/` y las 4 sondas dieron los valores
   esperados. **Lección v35 (harness):** la DB de sonda va bajo
   el workspace, nunca en `/tmp`.
5. Ningún valor de secreto/token/key apareció en ningún fichero
   ni informe de esta versión (verificación con `grep -c` y
   `cut` parcial en los tres bloques; el informe de sesión no
   contiene el valor de la clave; el informe de feed no contiene
   valores NEL sin redactar ni `Authorization:` con valor,
   verificado por el coordinador; el JWT del cliente efímero de
   K07 quedó redactado por el script y no se reproduce en ningún
   informe; el informe no contiene ninguna credencial SSH — solo
   el usuario/host de la verificación registrada en MEMORY.md).

## 11. Integridad de v1–v34 (re-verificada en v35)

Los 34 ZIPs de `~/workspace/your_files/dexter-clon-backend-v*-20261206.zip`
pasan `zipfile.testzip()` en memoria (sin extraer): 34/34 OK.
md5: v34 `84263bcce53330168b1ba75bc65437ab` (= el registrado en
ENTRADA-v35.md), v33 `6e5854a6…` (= el registrado en ENTRADA-v34.md),
v32 `72b36d86…`, v31 `c9af5dd6…`, v30 `d3a71a8f…`, v24 `eac05a55…`
(= MEMORY.md), v17 `ba9e0d96…` (= MEMORY.md). Captura-total
intacta (md5 `40be5a21…`, no tocada en v35).
