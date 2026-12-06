# Sesión v19 del clon Dexter — cliente packed contra el clon v18 (feed 3.5.4 + intake Sentry `200 {}`)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v19/`.
Base: `informe-sesion-v18.md` entero, `informe-v18.md` §1,
`cliente-local/sesion-v15/informe-sesion-v15.md` (método).

## Veredicto

**VERIFICADO — sin regresión en ninguna de las dos pasadas.** El cliente
packed 3.5.3 contra el clon v18 (feed `.../prod`, 180 s, passthrough)
reproduce el patrón conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta igual que en V15/V18 — manifiesto OTA
  ×2 con `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real, 1 POST
  `/v1/access/status` → 200, 48 B exactos, silencio ≥189 s.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída de `main.js` con el mismo método que
  `get_api_key()` del sondeo; valor nunca impreso ni escrito): el cliente
  pasa la validación exacta y reproduce el patrón idéntico — manifiesto
  ×2, 1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio ≥189 s.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`: `electron.log` 113 líneas y
`proxy.ndjson` 7 eventos en ambas, multiset idéntico a V4/V10/V12/V15/V18
(diff ordenado 0 líneas), log del clon exactamente 1 línea por petición
real, cero peticiones nuevas, cero `GET /latest.yml`, cero `GET /health`.
**No se propone ningún parche.** `server.py` intacto, md5
`1ec336afb1fa57fce1d49a42db656ee0` (igual al inicio y al final).

**Novedades v18 ejercitadas en esta sesión:**

- **Feed 3.5.4**: el clon sirve `latest.yml` 3.5.4 (357 B, sha
  `dcee3111…`, ETag `"be883356f5ee2e1ef7b71c34f1224794"`), verificado en
  cable por sonda (§1). El cliente Linux 3.5.3 **no lo pide** (cero
  `GET /latest.yml` en sesión, igual que en v18 y que en el run real),
  así que el cambio de feed no produce ningún comportamiento nuevo en
  la sesión.
- **Intake Sentry `200 {}`**: verificado por sonda directa en ambas
  pasadas (§1a sonda extra, §1b sonda 8): `POST
  /api/4512100240130048/envelope/` → **200, 2 B, cuerpo `{}`, sha
  `44136fa3`** — byte-idéntico al T02 real (informe-v18 §2.1); sin
  clave → 401/38 B (la puerta cubre el intake). El cliente no envía
  nada al intake local durante la sesión (su DSN apunta al host real;
  0 líneas `envelope` en la ventana de sesión de ambos logs del clon,
  0 filas `sentry` en ambas BD tras la sesión).

**Única anomalía numérica: el gap de (b), 17,568 s, nuevo mínimo de la
serie** (anterior 18,202 s en V18b; ver §3.6). Clasificado como
**timing de foco del cliente bajo Xvfb, no desviación del clon**, con
evidencia: la 2ª consulta cae en su rango absoluto habitual (+26,678 s
desde `proxy_start`, serie 25,54–26,68 s) y es la 1ª consulta la que
llega más tarde que nunca (+9,110 s, serie 7,34–9,11 s); orden,
contenido, estados, cuerpos y multiset de `electron.log` son idénticos.
No se propone parche.

## 0. Montaje (mismo procedimiento que v10/v12/v15/v18)

- **Cliente packed** `sesion-v3/packed/` (sin tocar): runtime Electron
  30.5.1 + binario `Dexter` + `app.asar` parcheado a 127.0.0.1:18084.
  `app-update.yml` cambiado a `http://127.0.0.1:18083/prod` para las dos
  sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v19-backup` limpio, ver §6).
- **Clon v18** en 18083, `server.py` md5 `1ec336af…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v18`, router 299/299. DBs propias por pasada:
  `clon-sesion-v19.db` (a) y `clon-sesion-v19b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms (`logs/clon-sesion-v19.log`,
  `logs/clon-sesion-v19b.log`).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_8c19337617d4` y `proc_21cc4dbcc6b8`), sin `nohup … &` — lección
  de método de v10; parado al final con `process.kill` (SIGTERM, ver §6).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V19-passthrough/userdata-prev/` y `logs/V19b-passthrough/userdata-prev/`).
- **`run-sesion-v19.sh` / `run-sesion-v19b.sh` hacen `cd` a `sesion-v3`**
  antes de lanzar Electron (lección v10): `main.js` resolvió `.env.local`
  respecto a `sesion-v3/`, igual que en V4/V12/V15/V18.
  `NOMBRE="V19-passthrough"` / `"V19b-passthrough"`, directorios de logs
  `logs/V19-passthrough/` y `logs/V19b-passthrough/`.
- **Pasada (b), lanzador**: `arranca-clon-v19b.py` extrae la clave real
  de `main.js` con el mismo regex que `get_api_key()` del sondeo, imprime
  solo su longitud (14) y la pone en `os.environ["DEXTER_CLON_API_KEY"]`
  antes de ejecutar `server.py` en el mismo proceso. `start-clon-v19b.sh`
  lo invoca. La clave no aparece en ningún fichero, informe ni log
  (verificado por escaneo solo-en-memoria: 0 ficheros, ver §6).
- **Desviación de método respecto a v18 (mejora, no regresión)**:
  `probes-v19.sh` ya no escribe en `/tmp` (`/tmp` es tmpfs de 512 MB):
  el manifiesto y el `latest.yml` de sonda van a
  `logs/tmp-manifest.json` y `logs/tmp-latest.yml` dentro de `sesion-v19/`.
- **Sonda nueva**: `probes-v19b.py` añade la sonda 8 (intake Sentry,
  novedad v18). Por el orden de inserción se imprime antes que la sonda 7
  en `logs/probes-v19b.txt`; cosmético, sin efecto en los resultados.

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 14:07:36–14:07:51 UTC

`probes-v19.sh` (adaptado de v18: sondas `/v1/*` con cabecera
`X-API-Key: test` de presencia, más sondas de puerta 0a–0c, más sonda
extra de intake Sentry). Salida en `logs/probes-v19.txt`.
Una comprobación mía previa (`GET /v1/me` con clave `test`, 200)
queda fuera de las sondas y se contabiliza aparte en el log del clon.

| Sonda | Status | Bytes | Observación |
|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v18 activa |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v18 activa |
| 0c. `GET /` CON clave `test` (presencia) | 404 NestJS | 72 | `{"message":"Route GET:/ not found",…}` |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…` = sobre real |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | md5 `be883356…` = ETag 3.5.4; sha `dcee3111…` (ver §1b) |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` + `issues[]` | 1.167 | sin `x-ratelimit-*` (correcto) |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 `text/plain` | P3 (v11) sigue aplicado |
| 6. `POST /v1/screen-watchtest` | 404 NestJS exacto | 92 | P2 (v11) sigue aplicado |
| extra. `POST /api/4512100240130048/envelope/` `{}` CON clave `test` | **200** | **2** | cuerpo `{}` (novedad v18) |
| extra. `POST /api/4512100240130048/envelope/` `{}` SIN clave | **401** | **38** | puerta cubre el intake |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `{"ok":true,"unlocked":true,"gate_enabled":false}`; RL 600/598/60 |

### 1b. Pasada (b), con clave real en entorno — 14:13:07 UTC

`probes-v19b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero). Salida en
`logs/probes-v19b.txt`. **13/13 byte-idénticos a la verificación del
coordinador en informe-v18 §1b** (shas incluidos); la sonda 8 es nueva
y coincide con el sha del T02 real:

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0c. `GET /` CON clave `test` | 401 `INVALID_API_KEY` | 38 | `cdf0999b` | = real; rama INVALID activa |
| 0d. `GET /` CON clave real | 404 NestJS | 72 | `91d4e3c2` | = real (W07c) |
| 0e. `GET /v1/me` CON clave real | 200 | 24 | `eb034864` | `{"ok":false,"user":null}`; RL 600/599/60 |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | `8015aa08` | md5 `236079a2…` verificado aparte |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | `f60254ae` | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | `dcee3111` | **3.5.4** (feed nuevo v18) |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` | 1.167 | `ce6c11c5` | sin RL |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 | `1fb253bc` | |
| 6. `POST /v1/screen-watchtest` | 404 NestJS | 92 | `5c81d915` | |
| 8. `POST /api/4512100240130048/envelope/` `{}` | **200** | **2** | **`44136fa3`** | **`{}` = sha del T02 real** (informe-v18 §2.1); RL 600/599/60 |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `a57ba66f` | body real 48 B |

Las sondas quedaron fuera de la ventana de cada sesión y no contaminan
sus conteos; en ambas pasadas el run esperó a que expirara la ventana RL
de 60 s (`WAIT_UNTIL`, 65 s) antes de arrancar Electron. Las filas de
sonda se borraron de cada DB antes de su sesión (chunked →
`sesion_acceso`; Sentry → `eventos_telemetria` fuente `sentry`);
conteo re-verificado en 0 tras cada borrado.

## 2. Sesiones — cronología (180 s cada una, feed `.../prod`)

Electron vivo en los 12 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 14:09:01–14:12:20 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 14:09:01.520 | 0,000 s | — |
| Electron spawn (pid 61370) | ~14:09:05 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **14:09:09.562** | +8,042 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 14:09:09.691 (proxy) | +8,170 s | **+129 ms** tras el 1er manifiesto (proxy req); clon 14:09:09.695 |
| `POST access/status` → 200 | 14:09:10.256 (proxy) | +8,735 s | 194,2 ms; OPTIONS 204 previo (5,0 ms) |
| **2ª consulta manifiesto** | **14:09:27.985** | +26,465 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,423 s** |
| Fin de sesión | 14:12:20 | +198,5 s | silencio desde 14:09:10.259 (**189,7 s** desde el último POST; 172,0 s desde la última petición) |

### Pasada (b) — 14:14:18–14:17:37 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 14:14:18.002 | 0,000 s | — |
| Electron spawn (pid 62422) | ~14:14:21 | ~+3,0 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **14:14:27.112** | +9,110 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 14:14:27.151 (proxy) | +9,149 s | **+39 ms** tras el 1er manifiesto (proxy req); clon 14:14:27.155 |
| `POST access/status` → 200 | 14:14:27.722 (proxy) | +9,721 s | 200,7 ms; OPTIONS 204 previo (2,4 ms) |
| **2ª consulta manifiesto** | **14:14:44.680** | +26,678 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **17,568 s** (ver §3.6) |
| Fin de sesión | 14:17:37 | +199 s | silencio desde 14:14:27.726 (**189,3 s** desde el último POST; 172,3 s desde la última petición) |

### Serie completa (17 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| V4-trigger (v3, feed `.../prod`) | 19,147 s |
| V10-passthrough (v8, feed `.../prod`) | 18,603 s |
| V12-passthrough (v11, feed `.../prod`) | 18,470 s |
| V15-passthrough (v14, feed `.../prod`) | 18,780 s |
| V18-passthrough (v17, sin variable) (a) | 18,381 s |
| V18b-passthrough (v17, CON clave) (b) | 18,202 s |
| **V19-passthrough (v18, sin variable) (a)** | **18,423 s** |
| **V19b-passthrough (v18, CON clave) (b)** | **17,568 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18. La 2ª consulta no re-loguea (dedup por
  `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15 y V18.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ (a y b)

- Proxy (a): 1 OPTIONS (204, 5,0 ms) + 1 POST → **200 en 194,2 ms** a
  las 14:09:10.256. Proxy (b): 1 OPTIONS (204, 2,4 ms) + 1 POST →
  **200 en 200,7 ms** a las 14:14:27.722. **Ningún otro POST en los
  ~189 s restantes de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar la fila de
  mi sonda chunked pre-sesión, ver §1b/§6): (a) id 2, 14:09:10.257Z;
  (b) id 2, 14:14:27.724Z; `device_id 07d4b22b…`, mismo id estable que
  P2b–R5/V4/V10/V12/V15/V18. `data`:
  `{"ok": true, "unlocked": true, "gate_enabled": false}`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 232,7 ms**; (b): 1 POST → **200 en
  291,8 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T14:09:09.573Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T14:14:27.118Z`; resto byte-idéntico.)
`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -c "401|MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log` y `proxy.ndjson` de ambas pasadas; **0** menciones de
  `MISSING_API_KEY`/`INVALID_API_KEY` en los logs del clon de ambas
  pasadas. (Nota de método: un `grep 401` crudo sobre el log del clon
  da falsos positivos por el `4512100240130048` del path Sentry; el
  conteo correcto es sobre `MISSING_API_KEY`/`INVALID_API_KEY` = 0.)
- El cliente envía su clave fallback embebida en cada petición `/v1/`
  (el proxy la reenvía: `proxy.py` reenvía todas las cabeceras salvo
  hop-by-hop) y la puerta la acepta: en (a) por presencia, en (b) por
  igualdad exacta con `DEXTER_CLON_API_KEY`.

### 3.5 Log del clon 1 línea por petición real — SÍ (a y b)

- Ventana de cada sesión: exactamente 5 líneas para 5 peticiones
  reales (2 manifiestos, ui-updates, OPTIONS, access/status), sin
  duplicados ni líneas `None`.
- Log completo (a): 19 líneas = 1 arranque + 1 comprobación mía
  (`GET /v1/me`) + 10 sondas + 2 Sentry extra + 5 de sesión. Log
  completo (b): 20 líneas = 1 línea `[key]` + 1 arranque + 13 sondas
  + 5 de sesión. En ambos casos, 1 línea por petición real.

### 3.6 El gap de (b), 17,568 s: 634 ms por debajo del mínimo previo — NO es desviación del clon

- El mínimo anterior de la serie era 18,202 s (V18b, v18). El gap (b)
  es 17,568 s, es decir, 634 ms por debajo — una desviación mayor que
  la de V18b (68 ms). Modelo del disparador (v4, confirmado):
  `INe` inferido = 2ª consulta − 20,000 s; foco − `INe` = (b) **2,432 s**,
  frente al rango observado en v3/v4 [0,85 s, 1,73 s] y V18b 1,798 s;
  (a) 1,577 s, dentro del rango previo.
- **Evidencia de que es timing de foco del cliente bajo Xvfb y no del
  clon:**
  1. La **2ª consulta cae en su rango absoluto habitual**: +26,678 s
     desde `proxy_start` (serie: V18a 26,427 s; V18b 25,541 s; V19a
     26,465 s) — el temporizador de 20 s no disparó antes; es la
     **1ª consulta la que llega más tarde que nunca**: +9,110 s
     (serie: 7,339–8,046 s). El gap se estrecha porque el foco (1ª
     consulta) llegó tarde respecto a `INe`, no porque el clon
     respondiera antes.
  2. **Todos los observables del clon son idénticos**: mismos status,
     mismos cuerpos, mismas filas de BD, mismo multiset de
     `electron.log` (diff ordenado 0 líneas, §4), misma secuencia de
     eventos del proxy; latencias de loopback en rango
     (ui-updates 232,7/291,8 ms frente a 180,2–403,7 ms en la serie;
     access/status 194,2/200,7 ms frente a 115,7–203,4 ms).
  3. **Ningún cambio de v18 puede mover ese temporizador**: el feed
     3.5.4 no lo pide el cliente Linux (cero `GET /latest.yml` en
     sesión) y el intake Sentry tampoco lo toca el cliente en sesión
     (0 líneas `envelope` en la ventana de sesión; 0 filas `sentry`
     en ambas BD). El clon sirve el manifiesto bajo demanda; no hay
     ningún camino por el que adelante o retrase el foco del cliente.
  4. El gap (a), 18,423 s, cae dentro del rango previo — la misma
     versión del clon, la misma tarde, en la pasada sin clave.
- No se propone parche: no hay ningún comportamiento del clon que
  explique una desviación de 634 ms en el temporizador de foco del
  cliente. Se deja constancia como **nuevo mínimo de la serie** para
  las próximas sesiones: si un gap futuro vuelve a caer por debajo de
  17,5 s con la 2ª consulta fuera de su rango absoluto (25,5–26,7 s),
  reabrir la clasificación.

### 3.7 `latest.yml` 3.5.4 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante ninguna de
  las dos sesiones** (logs del clon: solo las 5 líneas de §2 por
  pasada; las únicas `GET /prod/latest.yml` son mis sondas
  pre-sesión, 14:07:36 y 14:13:07; cero `GET /health` en todo el log
  de ambas pasadas).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18 y que en el
  run real). El `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido
  por el clon v18) queda verificado en cable (§1) pero **no
  ejercitado por el cliente en Linux** — idéntico al real. Sin
  discrepancia. El cliente 3.5.3 recibiría `update-available` contra
  el feed real, pero en Linux eso no se traduce en ninguna petición
  observable.

### 3.8 Intake Sentry `200 {}` — verificado en cable, no ejercitado por el cliente en sesión

- Sonda directa (§1a extra, §1b sonda 8): `POST
  /api/4512100240130048/envelope/` → **200, 2 B, `{}`**,
  sha `44136fa3` = sha del T02 real; con clave `test` (presencia) y
  con la clave real; sin clave → 401/38 B.
- En sesión: 0 peticiones al intake desde el cliente (el DSN del
  cliente apunta al host real `o4512096377634816.ingest.us.sentry.io`,
  no al clon; el proxy solo reenvía `/v1/*` y el tráfico OTA al clon).
  La fila `sentry` de mi sonda se borró antes de cada sesión y
  `eventos_telemetria` quedó en 0 tras ambas. El cambio P-T02 de v18
  queda verificado en cable pero **no observable en el patrón de
  sesión** — lo mismo que en v18.

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12, v15 y v18

`electron.log`: **113 líneas en V19 (a), 113 en V19b (b), 113 en
V4-trigger, 113 en V10-passthrough, 113 en V12-passthrough, 113 en
V15-passthrough, 113 en V18 (a) y 113 en V18b (b).** Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v19/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset idéntico (orden ignorado)**: `diff` de las líneas
  ordenadas entre V18 y V19 (a) = **0 líneas**; entre V18 y V19b (b) =
  **0 líneas**; entre V18b y V19b (b) = **0 líneas**; entre V19 (a) y
  V19b (b) = **0 líneas**. (Por transitividad, también 0 contra
  V4/V12/V15 como en v18.)
- **Diff ordenado**: solo desplazamientos de intercalado del mismo
  ruido asíncrono (`dri3`/`InitializeSandbox()`,
  `bus.cc Failed to connect to the bus`, `[updater] checking (startup)`
  / `APPIMAGE env is not defined` en distinto orden). Las mismas
  líneas, mismo contenido. No es una desviación.

`proxy.ndjson`: **7 eventos en V19 (a), 7 en V19b (b), 7 en
V4-trigger, 7 en V10-passthrough, 7 en V12-passthrough, 7 en
V15-passthrough, 7 en V18 (a) y 7 en V18b (b)**, misma secuencia (`proxy_start`, `ui-updates`
req/resp 200, OPTIONS req/resp 204, `access/status` req/resp 200).
Latencias: `ui-updates` 232,7 ms (a) / 291,8 ms (b) (V4: 403,7 ms;
V10: 287,5 ms; V12: 180,2 ms; V15: 224,8 ms; V18: 250,6/302,8 ms),
`access/status` 194,2 ms (a) / 200,7 ms (b) (V4: 152,5 ms; V10:
149,3 ms; V12: 115,7 ms; V15: 203,4 ms; V18: 152,1/146,1 ms),
OPTIONS 5,0 ms (a) / 2,4 ms (b) (V4: 1,8 ms; V10: 2,3 ms; V12:
1,8 ms; V15: 1,6 ms; V18: 1,6/2,4 ms) — latencias de loopback, sin
significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
Cero POSTs extra, cero `GET /health` de diagnóstico, cero errores CORS
(passthrough, sin inyección), cero `[ota]` salvo el `main_mismatch`
esperado, cero 401 en ambas sesiones, cero peticiones al intake Sentry
desde el cliente.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15/v18)

- Manifiesto que ENCAJE + descarga `SNe` de 364 ficheros: imposible
  sin la clave privada Ed25519 de Dexter.
- `electron-updater` en Linux: sin discrepancia (no se consulta el
  `latest.yml` ni en real ni en clon; el `update-available` de 3.5.4
  para el cliente 3.5.3 solo es observable en Windows/macOS).
- Login Clerk, voz realtime/STT/TTS: sin cambios respecto a v3.
- Valores exactos `x-ratelimit-remaining`/`reset` recibidos por el
  cliente: inferidos por mecanismo (ventana fresca → 599/60; las sondas
  previas expiraron antes de cada run), no registrados en log
  (`proxy.ndjson` no registra cabeceras de respuesta).
- `latest.yml` 3.5.4 ejercitado por el cliente: solo posible en
  Windows/macOS (en Linux el updater no lo pide).
- Respuesta del ingest Sentry en vivo a un envelope válido desde el
  propio cliente: el cliente no envía al intake local en sesión;
  verificado solo por sonda directa en cable (§1, §3.8).
- CORS con `Origin` (P3 solo cubre el caso sin `Origin`; el sondeo se
  hizo sin `Origin`).
- Camino chunked desde el propio cliente: Chromium no envía chunked
  en estos POST; verificado por sonda directa en cable (§1, sonda 7
  en ambas pasadas), no por el cliente.
- Comportamiento de la puerta ante `OPTIONS` con `Origin`
  (preflight): `do_OPTIONS` no pasa por `_dispatch_inner`; NO
  VERIFICADO en el real (informe-v17).

## 6. Limpieza final (verificada 14:17–14:19 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18083, 18084,
  18085, 18086 libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `1ec336afb1fa57fce1d49a42db656ee0`
  (igual al inicio y al final de ambas pasadas; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v19-backup` limpio).
- `clon-sesion-v19.db`: 1 `sesion_acceso` (la del cliente (a),
  14:09:10.257Z), 1 `evento_telemetria` (el `ui-updates` real),
  0 `eventos_telemetria` (plural). `clon-sesion-v19b.db`: 1
  `sesion_acceso` (la del cliente (b), 14:14:27.724Z), 1
  `evento_telemetria` (el `ui-updates` real), 0 `eventos_telemetria`.
  Borradas antes de cada sesión: la fila de mi sonda chunked
  pre-sesión en cada DB y la fila `sentry` de mi sonda de intake;
  conteo re-verificado en 0/1 tras cada borrado.
- La clave real no quedó en ningún fichero: solo su longitud (14) en
  `logs/clon-sesion-v19b.log` y en la salida de `probes-v19b.py`;
  escaneo solo-en-memoria (clave extraída de `main.js` sin imprimirla,
  búsqueda binaria sobre todo `sesion-v19/`): **0 ficheros contienen
  el valor**. Solo el nombre de la variable aparece (scripts y un
  comentario en `probes-v19.txt`).
- v1–v18 y captura-total intactos (no se tocó nada fuera de
  `sesion-v19/` salvo el `app-update.yml` temporal, ya restaurado).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear en ninguna de las dos
pasadas. La puerta v18 se comporta en integración exactamente como en
el sondeo del coordinador (13/13 byte-idéntico en §1b, shas incluidos),
el feed 3.5.4 no introduce ningún comportamiento nuevo en el cliente
Linux, el intake Sentry responde `200 {}` byte-idéntico al real, y el
cliente packed pasa en los dos modos (presencia y validación exacta)
sin cambiar un solo observable respecto a V18 — salvo el gap de (b),
clasificado en §3.6 como timing de foco Xvfb con evidencia, sin parche.

```diff
# (sin diff: no se propone ningún cambio en server.py)
```

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v19/`)

- `informe-sesion-v19.md` (este archivo).
- `run-sesion-v19.sh`, `run-sesion-v19b.sh`, `start-clon-v19.sh`,
  `start-clon-v19b.sh`, `arranca-clon-v19b.py`, `probes-v19.sh`,
  `probes-v19b.py`, `normaliza-electron.py`,
  `app-update.yml.v19-backup`.
- `clon-sesion-v19.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v19b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v19.log` — log del clon (a): 19 líneas
  (arranque + 1 comprobación + 10 sondas + 2 Sentry extra + 5 de sesión).
- `logs/clon-sesion-v19b.log` — log del clon (b): 20 líneas
  (línea `[key]` + arranque + 13 sondas + 5 de sesión).
- `logs/probes-v19.txt` — salida completa de las 10 sondas previas (a)
  + 2 sondas extra de intake Sentry.
- `logs/probes-v19b.txt` — salida completa de las 13 sondas previas (b),
  shas incluidos.
- `logs/tmp-manifest.json`, `logs/tmp-latest.yml` — cuerpos de sonda
  (manifiesto 65.621 B, `latest.yml` 3.5.4 357 B).
- `logs/V19-passthrough/` — `electron.log` (113 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V19b-passthrough/` — idem para la pasada (b).
- `logs/electron-V19-norm.txt`, `logs/electron-V19-sorted.txt`,
  `logs/electron-V19b-norm.txt`, `logs/electron-V19b-sorted.txt`,
  `logs/electron-V18-norm.txt`, `logs/electron-V18-sorted.txt`,
  `logs/electron-V18b-norm.txt`, `logs/electron-V18b-sorted.txt`
  (diffs 0 líneas contra V18/V18b en ambas pasadas).
