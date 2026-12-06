# Sesión v18 del clon Dexter — cliente packed contra el clon v17 (puerta de clave, regresión de integración)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v18/`.
Base: `informe-v17.md` entero, `ENTRADA-v18.md` (bloque 1),
`cliente-local/sesion-v15/informe-sesion-v15.md` (método).

## Veredicto

**VERIFICADO — sin regresión en ninguna de las dos pasadas.** El cliente
packed 3.5.3 contra el clon v17 (feed `.../prod`, 180 s, passthrough)
reproduce el patrón conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta igual que en V15 — manifiesto OTA
  ×2 con `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real, 1 POST
  `/v1/access/status` → 200, 48 B exactos, silencio ≥190 s.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída de `main.js` con el mismo método que
  `get_api_key()` del sondeo; valor nunca impreso ni escrito): el cliente
  pasa la validación exacta y reproduce el patrón idéntico — manifiesto
  ×2, 1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio ≥190 s.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`: `electron.log` 113 líneas y
`proxy.ndjson` 7 eventos en ambas, multiset idéntico a V4/V10/V12/V15
(diff ordenado 0 líneas), log del clon exactamente 1 línea por petición
real, cero peticiones nuevas, cero `GET /latest.yml`, cero `GET /health`.
**No se propone ningún parche.** `server.py` intacto, md5
`621bbd05035a38f5253b557aed24a7f0` (igual al inicio y al final).

## 0. Montaje (mismo procedimiento que v10/v12/v15)

- **Cliente packed** `sesion-v3/packed/` (sin tocar): runtime Electron
  30.5.1 + binario `Dexter` + `app.asar` parcheado a 127.0.0.1:18084.
  `app-update.yml` cambiado a `http://127.0.0.1:18083/prod` para las dos
  sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v18-backup` limpio, ver §6).
- **Clon v17** en 18083, `server.py` md5 `621bbd05…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v17`, router 299/299. DBs propias por pasada:
  `clon-sesion-v18.db` (a) y `clon-sesion-v18b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms (`logs/clon-sesion-v18.log`,
  `logs/clon-sesion-v18b.log`).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_aa04bef22cd8` y `proc_65ab9ed4c7fa`), sin `nohup … &` — lección
  de método de v10; parado al final con `process.kill` (SIGTERM, ver §6).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V18-passthrough/userdata-prev/` y `logs/V18b-passthrough/userdata-prev/`).
- **`run-sesion-v18.sh` / `run-sesion-v18b.sh` hacen `cd` a `sesion-v3`**
  antes de lanzar Electron (lección v10): `main.js` resolvió `.env.local`
  respecto a `sesion-v3/`, igual que en V4/V12/V15.
- Matiz cosmético de método **cerrado en v18**: el `sed v15→v18` esta vez
  SÍ renombró el literal `NOMBRE="V12-passthrough"` a
  `NOMBRE="V18-passthrough"` (y `V18b-passthrough` en la segunda pasada),
  como pedía ENTRADA-v18. Los directorios de logs son
  `logs/V18-passthrough/` y `logs/V18b-passthrough/`, con su cabecera
  correcta.
- **Pasada (b), lanzador**: `arranca-clon-v18b.py` extrae la clave real
  de `main.js` con el mismo regex que `get_api_key()` del sondeo, imprime
  solo su longitud (14) y la pone en `os.environ["DEXTER_CLON_API_KEY"]`
  antes de ejecutar `server.py` en el mismo proceso. `start-clon-v18b.sh`
  lo invoca. La clave no aparece en ningún fichero, informe ni log
  (verificado por grep: solo el nombre de la variable y
  `longitud=14`).

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 13:25:03–13:25:04 UTC

`probes-v18.sh` (adaptado de v15: sondas `/v1/*` con cabecera
`X-API-Key: test` de presencia, más sondas de puerta 0a–0c). Salida en
`logs/probes-v18.txt`.

| Sonda | Status | Bytes | Observación |
|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v17 activa |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v17 activa |
| 0c. `GET /` CON clave `test` (presencia) | 404 NestJS | 72 | `{"message":"Route GET:/ not found",…}` |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…` = sobre real |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | md5 `6295a226…` = `datos/latest.yml.real` |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` + `issues[]` | 1.167 | sin `x-ratelimit-*` (correcto) |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 `text/plain` | P3 (v11) sigue aplicado |
| 6. `POST /v1/screen-watchtest` | 404 NestJS exacto | 92 | P2 (v11) sigue aplicado |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `{"ok":true,"unlocked":true,"gate_enabled":false}`; RL 600/598/60 |

### 1b. Pasada (b), con clave real en entorno — 13:30:41 UTC

`probes-v18b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero). Salida en
`logs/probes-v18b.txt`. **12/12 byte-idénticos a la verificación del
coordinador en informe-v17 §bloque 1** (shas incluidos):

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0c. `GET /` CON clave `test` | 401 `INVALID_API_KEY` | 38 | `cdf0999b` | = real; rama INVALID activa |
| 0d. `GET /` CON clave real | 404 NestJS | 72 | `91d4e3c2` | = real (W07c) |
| 0e. `GET /v1/me` CON clave real | 200 | 24 | `eb034864` | `{"ok":false,"user":null}`; RL 600/599/60 |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | `8015aa08` | md5 `236079a2…` verificado aparte |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | `f60254ae` | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | `b02433fc` | md5 `6295a226…` |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` | 1.167 | `ce6c11c5` | sin RL |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 | `1fb253bc` | |
| 6. `POST /v1/screen-watchtest` | 404 NestJS | 92 | `5c81d915` | |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `a57ba66f` | body real 48 B |

Las sondas quedaron fuera de la ventana de cada sesión y no contaminan
sus conteos; en ambas pasadas el run esperó a que expirara la ventana RL
de 60 s (`WAIT_UNTIL`, 62 s) antes de arrancar Electron.

## 2. Sesiones — cronología (180 s cada una, feed `.../prod`)

Electron vivo en los 12 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 13:26:10–13:29:30 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 13:26:10.978 | 0,000 s | — |
| Electron spawn (pid 54761) | ~13:26:14 | ~+3,0 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **13:26:19.024** | +8,046 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 13:26:19.061 (clon) | +8,083 s | **+37 ms** tras el 1er manifiesto |
| `POST access/status` → 200 | 13:26:19.967 (clon) | +8,989 s | 152,1 ms; OPTIONS 204 previo (1,6 ms) |
| **2ª consulta manifiesto** | **13:26:37.405** | +26,427 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,381 s** |
| Fin de sesión | 13:29:30.153 | +199 s | silencio desde 13:26:19.967 (**190,2 s** desde el último POST; 172,7 s desde la última petición) |

### Pasada (b) — 13:31:49–13:35:08 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 13:31:49.714 | 0,000 s | — |
| Electron spawn (pid 55598) | ~13:31:53 | ~+3,3 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **13:31:57.053** | +7,339 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 13:31:57.132 (clon) | +7,418 s | **+79 ms** tras el 1er manifiesto |
| `POST access/status` → 200 | 13:31:57.993 (clon) | +8,279 s | 146,1 ms; OPTIONS 204 previo (2,4 ms) |
| **2ª consulta manifiesto** | **13:32:15.255** | +25,541 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,202 s** (ver §3.6) |
| Fin de sesión | 13:35:08.870 | +199 s | silencio desde 13:31:57.993 (**190,9 s** desde el último POST; 173,6 s desde la última petición) |

### Serie completa (15 sesiones con patrón ×2)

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
| **V18-passthrough (v17, sin variable) (a)** | **18,381 s** |
| **V18b-passthrough (v17, CON clave) (b)** | **18,202 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15. La 2ª consulta no re-loguea (dedup por
  `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12 y V15.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ (a y b)

- Proxy (a): 1 OPTIONS (204, 1,6 ms) + 1 POST → **200 en 152,1 ms** a
  las 13:26:19.965. Proxy (b): 1 OPTIONS (204, 2,4 ms) + 1 POST →
  **200 en 146,1 ms** a las 13:31:57.988. **Ningún otro POST en los
  ~190 s restantes de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar la fila de
  mi sonda chunked pre-sesión, ver §6): (a) nº 2, 13:26:19.966Z;
  (b) nº 2, 13:31:57.997Z; `device_id 07d4b22b…`, mismo id estable que
  P2b–R5/V4/V10/V12/V15. `unlocked: true`, `gate_enabled: false`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 250,6 ms**; (b): 1 POST → **200 en
  302,8 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` nº 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.3",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T13:26:19.040Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T13:31:57.100Z`; resto byte-idéntico.)
`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -ci "401|MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log` y `proxy.ndjson` de ambas pasadas; **0** menciones de
  `MISSING_API_KEY`/`INVALID_API_KEY` en los logs del clon de ambas
  pasadas (las sondas 401 previas se loguean como `GET /` sin el
  cuerpo, así que tampoco dejan rastro de error en el log).
- El cliente envía su clave fallback embebida en cada petición `/v1/`
  (el proxy la reenvía: `proxy.py` reenvía todas las cabeceras salvo
  hop-by-hop) y la puerta la acepta: en (a) por presencia, en (b) por
  igualdad exacta con `DEXTER_CLON_API_KEY`.

### 3.5 Log del clon 1 línea por petición real — SÍ (a y b)

- Ventana de cada sesión: exactamente 5 líneas para 5 peticiones
  reales (2 manifiestos, ui-updates, OPTIONS, access/status), sin
  duplicados ni líneas `None`.
- Log completo (a): 18 líneas = 1 arranque + 2 comprobaciones mías
  (health/raíz) + 10 sondas + 5 de sesión. Log completo (b): 22 líneas
  = 1 arranque + 3 comprobaciones mías (health, raíz sin clave, raíz
  con `test`) + 12 sondas + 1 md5 del manifiesto + 5 de sesión. En
  ambos casos, 1 línea por petición real.

### 3.6 El gap de (b), 18,202 s: 68 ms por debajo del mínimo previo — NO es desviación del clon

- El mínimo anterior de la serie era 18,27 s (R3, v3). El gap (b) es
  18,202 s, es decir, 68 ms por debajo. Modelo del disparador (v4,
  confirmado): `INe` inferido = 2ª consulta − 20,000 s; foco − `INe`
  = (b) 1,798 s, frente al rango observado en v3/v4 [0,85 s, 1,73 s].
  Es temporización del cliente bajo Xvfb (el foco de ventana llegó
  68 ms más tarde que el máximo anterior), no del clon: el orden de
  eventos, el contenido, los status y los cuerpos son idénticos, y las
  latencias de loopback varían igual en cada sesión (ui-updates
  +37 ms (a) / +79 ms (b) tras el 1er manifiesto, frente a 38–40 ms en
  v3, 40 ms en v10, 63 ms en v12; latencia del POST 250,6/302,8 ms
  frente a 403,7/287,5/180,2 ms en v4/v10/v12). El gap (a), 18,381 s
  (foco − `INe` = 1,619 s), cae dentro del rango previo. No se propone
  parche: no hay ningún comportamiento del clon que explique una
  desviación de 68 ms en el temporizador de foco del cliente.

### 3.7 `latest.yml` real 3.5.3 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante ninguna de
  las dos sesiones** (logs del clon: solo las 5 líneas de §2 por
  pasada; las únicas `GET /prod/latest.yml` son mis sondas
  pre-sesión; cero `GET /health` en todo el log de ambas pasadas).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10/v12/v15 y que en el run
  real). El `latest.yml` real 3.5.3 (357 B, servido por el clon v17)
  queda verificado en cable (§1) pero **no ejercitado por el cliente
  en Linux** — idéntico al real. Sin discrepancia.

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12 y v15

`electron.log`: **113 líneas en V18 (a), 113 en V18b (b), 113 en
V4-trigger, 113 en V10-passthrough, 113 en V12-passthrough, 113 en
V15-passthrough.** Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v18/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset idéntico (orden ignorado)**: `diff` de las líneas
  ordenadas entre V4 y V18 (a) = **0 líneas**; entre V12 y V18 (a) =
  **0 líneas**; entre V15 y V18 (a) = **0 líneas**; entre V4/V12/V15 y
  V18b (b) = **0 líneas**; entre V18 (a) y V18b (b) = **0 líneas**.
- **Diff ordenado V18 (a) vs V18b (b)**: solo desplazamientos de
  intercalado del mismo ruido asíncrono: líneas `dri3`/
  `InitializeSandbox()`, `bus.cc Failed to connect to the bus` y
  `[updater] checking (startup)` / `APPIMAGE env is not defined` en
  distinto orden. Las mismas líneas, mismo contenido. No es una
  desviación.

`proxy.ndjson`: **7 eventos en V18 (a), 7 en V18b (b), 7 en
V4-trigger, 7 en V10-passthrough, 7 en V12-passthrough, 7 en
V15-passthrough**, misma secuencia (`proxy_start`, `ui-updates`
req/resp 200, OPTIONS req/resp 204, `access/status` req/resp 200).
Latencias: `ui-updates` 250,6 ms (a) / 302,8 ms (b) (V4: 403,7 ms;
V10: 287,5 ms; V12: 180,2 ms; V15: 224,8 ms), `access/status` 152,1 ms
(a) / 146,1 ms (b) (V4: 152,5 ms; V10: 149,3 ms; V12: 115,7 ms; V15:
203,4 ms), OPTIONS 1,6 ms (a) / 2,4 ms (b) (V4: 1,8 ms; V10: 2,3 ms;
V12: 1,8 ms; V15: 1,6 ms) — latencias de loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
Cero POSTs extra, cero `GET /health` de diagnóstico, cero errores CORS
(passthrough, sin inyección), cero `[ota]` salvo el `main_mismatch`
esperado, cero 401 en ambas sesiones.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15)

- Manifiesto que ENCAJE + descarga `SNe` de 364 ficheros: imposible
  sin la clave privada Ed25519 de Dexter.
- `electron-updater` en Linux: sin discrepancia (no se consulta el
  `latest.yml` ni en real ni en clon).
- Login Clerk, voz realtime/STT/TTS: sin cambios respecto a v3.
- Valores exactos `x-ratelimit-remaining`/`reset` recibidos por el
  cliente: inferidos por mecanismo (ventana fresca → 599/60; las sondas
  previas expiraron antes de cada run), no registrados en log
  (`proxy.ndjson` no registra cabeceras de respuesta).
- `latest.yml` real ejercitado por el cliente: solo posible en
  Windows/macOS (en Linux el updater no lo pide).
- CORS con `Origin` (P3 solo cubre el caso sin `Origin`; el sondeo se
  hizo sin `Origin`).
- Camino chunked desde el propio cliente: Chromium no envía chunked
  en estos POST; verificado por sonda directa en cable (§1, sonda 7
  en ambas pasadas), no por el cliente.
- Comportamiento de la puerta ante `OPTIONS` con `Origin`
  (preflight): `do_OPTIONS` no pasa por `_dispatch_inner`; NO
  VERIFICADO en el real (informe-v17).

## 6. Limpieza final (verificada 13:35–13:36 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18083, 18084,
  18085, 18086 libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `621bbd05035a38f5253b557aed24a7f0`
  (igual al inicio y al final de ambas pasadas; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v18-backup` limpio).
- `clon-sesion-v18.db`: 1 `sesion_acceso` (la del cliente (a),
  13:26:19.966Z), 1 `evento_telemetria` (el `ui-updates` real).
  `clon-sesion-v18b.db`: 1 `sesion_acceso` (la del cliente (b),
  13:31:57.997Z), 1 `evento_telemetria` (el `ui-updates` real).
  Borradas: la fila nº 1 de mi sonda chunked pre-sesión en cada DB
  ((a) 13:25:04.080Z, (b) 13:30:41.667Z); conteo re-verificado en 1
  tras cada borrado.
- La clave real no quedó en ningún fichero: solo su longitud (14) en
  `logs/clon-sesion-v18b.log` y en la salida de `probes-v18b.py`;
  `grep` confirma que ningún fichero de `sesion-v18/` contiene el valor.
- v1–v17 y captura-total intactos (no se tocó nada fuera de
  `sesion-v18/` salvo el `app-update.yml` temporal, ya restaurado).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear en ninguna de las dos
pasadas. La puerta v17 se comporta en integración exactamente como en
el sondeo del coordinador (12/12 byte-idéntico en §1b), y el cliente
packed pasa en los dos modos (presencia y validación exacta) sin
cambiar un solo observable respecto a V15.

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v18/`)

- `informe-sesion-v18.md` (este archivo).
- `run-sesion-v18.sh`, `run-sesion-v18b.sh`, `start-clon-v18.sh`,
  `start-clon-v18b.sh`, `arranca-clon-v18b.py`, `probes-v18.sh`,
  `probes-v18b.py`, `normaliza-electron.py`,
  `app-update.yml.v18-backup`.
- `clon-sesion-v18.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v18b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v18.log` — log del clon (a): 18 líneas
  (arranque + 2 comprobaciones + 10 sondas + 5 de sesión).
- `logs/clon-sesion-v18b.log` — log del clon (b): 22 líneas
  (arranque + 3 comprobaciones + 12 sondas + 1 md5 manifiesto + 5 de
  sesión).
- `logs/probes-v18.txt` — salida completa de las 10 sondas previas (a).
- `logs/probes-v18b.txt` — salida completa de las 12 sondas previas (b).
- `logs/V18-passthrough/` — `electron.log` (113 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V18b-passthrough/` — idem para la pasada (b).
- `logs/electron-V18-norm.txt`, `logs/electron-V18-sorted.txt`,
  `logs/electron-V18b-norm.txt`, `logs/electron-V18b-sorted.txt`,
  `logs/electron-V15-norm.txt`, `logs/electron-V15-sorted.txt`
  (diffs 0 líneas contra V4/V12/V15 en ambas pasadas).
