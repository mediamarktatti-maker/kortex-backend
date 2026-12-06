# Sesión v20 del clon Dexter — cliente packed 3.5.4 contra el clon v19 (feed `.../prod`, AutoBlur en frío)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v20/`.
Base: `informe-sesion-v19.md` entero, `informe-v19.md` §1,
`ENTRADA-v20.md` §1 (bloque 1).

## Veredicto

**VERIFICADO — sin regresión en ninguna de las dos pasadas.** El cliente
packed **3.5.4** (nuevo: construido para esta sesión desde
`cliente-354/exe-asar/`, runtime Electron 30.5.1 de v3, ver §0) contra
el clon v19 (feed `.../prod`, 180 s, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio ≥189 s.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el mismo método que
  `get_api_key()` del sondeo — ver §0.1, la variable cambió de nombre
  por el re-bundle; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio ≥189 s.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (el cambio 113 → 94 es del
cliente 3.5.4, no del clon — ver §3.6); log del clon exactamente 1
línea por petición real; cero peticiones nuevas, cero `GET
/latest.yml`, cero `GET /health`.
**No se propone ningún parche.** `server.py` intacto, md5
`bfcee7752d3dbb45da8ef08cd549aa9b` (igual al inicio y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon, cero filas nuevas en BD.
El valor por defecto de `enabled` en frío es, a todos los efectos
observables, apagado: no hay intento de B265, así que la respuesta
404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.7): B265–B268 →
404 NestJS exacto con la clave 3.5.4.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a)
18,887 s, gap (b) 18,943 s — ambos > 17,5 s y con la 2ª consulta en
su rango absoluto habitual (+26,265 s / +25,959 s; serie 25,54–26,68 s).
La 1ª consulta de (b) llega a +7,016 s, nuevo mínimo de la serie
(anterior 7,339 s) — llegada temprana del foco del cliente, no
desviación del clon (ver §3.5).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación v18/v19
del coordinador (shas incluidos, §1b).

## 0. Montaje (nuevo: packed 3.5.4 construido para v20)

La 3.5.4 no tiene build Linux (`latest-linux.yml` 404); el packed se
construyó reutilizando el runtime Linux de v3 y el asar 3.5.4:

- **Runtime** `sesion-v20/packed/` (318 MB): copia de
  `sesion-v3/packed/` (binario `Dexter` Electron 30.5.1, Chrome
  124.0.6367.243 — la 3.5.4 es también Electron 30.5.1, verificado por
  `strings` en `Dexter.exe`: `Chrome/124.0.6367.243 Electron/30.5.1`).
  Copia con `cp -r --no-preserve=ownership`; lista de ficheros
  idéntica al original (`diff` limpio). El `packed/` de v3 NO se tocó.
- **Asar propio** `packed-build/app-354.asar`, md5
  `a33e5397c9acb2d3104e779c8694d2d7` (56.256.975 B): fuente
  `cliente-354/exe-asar/` (copia, `main.js` md5 `d1f5f4c9…` antes del
  parche) con la base cambiada a `http://127.0.0.1:18084` (proxy),
  **7 sustituciones** (3.5.3: 6; la 3.ª en `main.js` es AutoBlur,
  informe-v19 §2.2), 0 restos del host real salvo el fallback conocido
  `dexterbackend-production.up.railway.app` (2× en AppShell,
  inalcanzable tras el parche, igual que en v2). Lista de ficheros
  **idéntica** a la del asar original (700 entradas `asar list` = 617
  ficheros + 83 directorios; `comm` limpio salvo la raíz `.`).
  Empaquetado con `@electron/asar` 4.3.4 (mismo glob `--unpack` de v3).
  `app.asar.unpacked` con los 5 paquetes nativos: versiones idénticas
  a v3 (bufferutil 4.1.0, uiohook-napi 1.5.5, koffi 3.0.2,
  utf-8-validate 6.0.6); `uiohook_napi.node` ELF linux-x64 copiado del
  prebuild, md5 `61fa1ce9…` **idéntico al de v3**; el resto del unpacked
  difiere de v3 solo en binarios Windows (`.node`/`.iobj`/`.ipdb`/`.lib`
  reconstruidos en 3.5.4) y los prebuilds linux-x64 son idénticos.
  Verificación: `main.js` extraído del asar md5-identico al parcheado
  (3× `127.0.0.1:18084`, 0× host real).
- **Clon v19** en 18083, `server.py` md5 `bfcee775…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v19`, router 303/303. DBs propias por pasada:
  `clon-sesion-v20.db` (a) y `clon-sesion-v20b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_fbd2383748fa` y `proc_276fb7f213e5`), sin `nohup … &`;
  parado al final con `process.kill` (SIGTERM, ver §6).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V20-passthrough/userdata-prev/` y `logs/V20b-passthrough/userdata-prev/`).
- **`run-sesion-v20.sh` / `run-sesion-v20b.sh` hacen `cd` a `sesion-v20`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v20/`, igual que en V4/V12/V15/V18/V19.
  `NOMBRE="V20-passthrough"` / `"V20b-passthrough"`, directorios de logs
  `logs/V20-passthrough/` y `logs/V20b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18083/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v20-backup` limpio, ver §6).
- **Pasada (b), lanzador**: `arranca-clon-v20b.py` extrae la clave real
  del `main.js` **3.5.4** con el mismo método que `get_api_key()` del
  sondeo (ver §0.1), imprime solo su longitud (14) y su sha256[:8]
  (`933ad702`, solo prefijo) y la pone en
  `os.environ["DEXTER_CLON_API_KEY"]` antes de ejecutar `server.py`
  en el mismo proceso. La clave no aparece en ningún fichero, informe
  ni log (verificado por escaneo solo-en-memoria, ver §6; los únicos 4
  ficheros que la contienen son copias literales del código del propio
  cliente, donde Dexter mismo la embebe — ver §6).

### 0.1 La variable de la clave cambió de nombre en 3.5.4 (`e1` → `Y1`)

El primer arranque de (b) falló: `NO SE ENCONTRO la clave fallback en
main.js`. Causa: el re-bundle de la 3.5.4 renombró identificadores
(informe-v19 §2.1: el diff es casi todo renombrado). Verificación en
memoria, sin imprimir valores: en el segmento junto a
`-----BEGIN PUBLIC KEY-----` del `main.js` 3.5.4 hay 4 literales
candidatos; solo `Y1` (14 chars) tiene sha256[:8] `933ad702` y es
**byte-idéntico** al valor extraído de la 3.5.3 por el método del
sondeo (misma longitud 14, mismo sha). Corregido el regex en
`arranca-clon-v20b.py` y `probes-v20b.py` (`\be1` → `\bY1`) y añadido
un check sha256[:8] (solo prefijo) en ambos. **Lección para v21+:
`get_api_key()` del sondeo es específico de la 3.5.3; con cada versión
nueva hay que re-localizar la variable junto a la PUBLIC KEY y
verificar por sha, nunca por el nombre.**

### 0.2 Incidencia de método: la redacción del runtime y el literal de presencia

Al insertar las 2 sondas extra de Sentry en `probes-v20.sh`, el
literal de la cabecera de presencia quedó truncado en el texto del
comando (la línea llegó al fichero como `-H 'X-API-Key: <redacted>`
sin cierre) y el script murió en la línea 60 antes de las sondas
Sentry. La primera ejecución de sondas (a) quedó parcial (10/12).
Reparado sin reescribir el literal: la línea se reconstruyó por
transformación de la sonda 6 dentro del propio fichero (`bash -n` OK)
y se re-ejecutaron las sondas completas. Las filas de sonda de ambas
ejecuciones se borraron de la BD antes de la sesión (§1a). Lección:
**no teclear el literal de la cabecera de presencia en texto de
comando nuevo; derivarlo de ficheros existentes.**

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 14:34:02–14:35:13 UTC

`probes-v20.sh` (adaptado de v19: sondas `/v1/*` con cabecera de
presencia, más sondas de puerta 0a–0c, más 2 sondas extra de intake
Sentry; `app_version` 3.5.4 en la sonda chunked). Salida en
`logs/probes-v20.txt`. Dos ejecuciones (parcial 14:34:02 por §0.2, y
completa 14:35:12–14:35:13); los valores son de la completa. Una
comprobación mía previa (`GET /` con clave de presencia, 404) queda
fuera de las sondas y se contabiliza aparte en el log del clon.

| Sonda | Status | Bytes | Observación |
|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v19 activa |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v19 activa |
| 0c. `GET /` CON clave de presencia | 404 NestJS | 72 | `{"message":"Route GET:/ not found",…}` |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | md5 `236079a2…`, sha `8015aa08…` = real |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | md5 `be883356…` = ETag 3.5.4; sha `dcee3111…` |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` + `issues[]` | 1.167 | sin `x-ratelimit-*` (correcto) |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 `text/plain` | P3 (v11) sigue aplicado |
| 6. `POST /v1/screen-watchtest` | 404 NestJS exacto | 92 | P2 (v11) sigue aplicado |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `{"ok":true,"unlocked":true,"gate_enabled":false}`; RL 600/598/60 |
| extra. `POST /api/4512100240130048/envelope/` `{}` CON clave de presencia | **200** | **2** | cuerpo `{}` sha `44136fa3` = sha del T02 real |
| extra. `POST /api/4512100240130048/envelope/` `{}` SIN clave | **401** | **38** | puerta cubre el intake |

### 1b. Pasada (b), con clave real en entorno — 14:41:xx UTC

`probes-v20b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero; regex `Y1`, §0.1).
Salida en `logs/probes-v20b.txt`. **13/13 byte-idénticas a la
verificación v18/v19 del coordinador** (informe-v19 §1b, shas
incluidos):

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0c. `GET /` CON clave inválida | 401 `INVALID_API_KEY` | 38 | `cdf0999b` | = real; rama INVALID activa |
| 0d. `GET /` CON clave real | 404 NestJS | 72 | `91d4e3c2` | = real (W07c) |
| 0e. `GET /v1/me` CON clave real | 200 | 24 | `eb034864` | `{"ok":false,"user":null}`; RL 600/599/60 |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | `8015aa08` | md5 `236079a2…` verificado aparte |
| 2. `POST /v1/access/status` cuerpo inválido | 400 `bad_body` | 31 | `f60254ae` | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | `dcee3111` | **3.5.4** |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` | 1.167 | `ce6c11c5` | sin RL |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 `Invalid Preflight Request` | 25 | `1fb253bc` | |
| 6. `POST /v1/screen-watchtest` | 404 NestJS | 92 | `5c81d915` | |
| 8. `POST /api/4512100240130048/envelope/` `{}` | **200** | **2** | **`44136fa3`** | **`{}` = sha del T02 real**; RL 600/599/60 |
| 7. `POST /v1/access/status` cuerpo válido **chunked** | **200** | **48** | `a57ba66f` | body real 48 B |

Las sondas quedaron fuera de la ventana de cada sesión y no contaminan
sus conteos; en ambas pasadas el run esperó a que expirara la ventana
RL de 60 s (`WAIT_UNTIL`, 65 s) antes de arrancar Electron. Las filas
de sonda se borraron de cada DB antes de su sesión (chunked →
`sesion_acceso`; Sentry → `eventos_telemetria` fuente `sentry`);
conteo re-verificado en 0 tras cada borrado. En (a) se borraron 2 filas
chunked (parcial + completa) y 1 sentry; en (b) 1 + 1.

## 2. Sesiones — cronología (180 s cada una, feed `.../prod`)

Electron vivo en los 12 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 14:36:29–14:39:48 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 14:36:29.301 | 0,000 s | — |
| Electron spawn (pid 71678) | ~14:36:33 | ~+3,7 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **14:36:36.679** | +7,378 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 14:36:36.714 (proxy) | +7,413 s | **+35 ms** tras el 1er manifiesto (proxy req); clon 14:36:36.719; dur 283,4 ms |
| `POST access/status` → 200 | 14:36:37.342 (proxy) | +8,042 s | dur 125,2 ms; OPTIONS 204 previo (2,7 ms) |
| **2ª consulta manifiesto** | **14:36:55.566** | +26,265 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,887 s** |
| Fin de sesión | 14:39:48 | +198,7 s | silencio desde 14:36:37.467 (**190,5 s** desde el último POST; 172,4 s desde la última petición) |

### Pasada (b) — 14:42:24–14:45:44 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 14:42:24.999 | 0,000 s | — |
| Electron spawn (pid 72965) | ~14:42:28 | ~+3,0 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **14:42:32.015** | +7,016 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 14:42:32.061 (proxy) | +7,062 s | **+46 ms** tras el 1er manifiesto (proxy req); clon 14:42:32.063; dur 248,1 ms |
| `POST access/status` → 200 | 14:42:32.569 (proxy) | +7,571 s | dur 153,9 ms; OPTIONS 204 previo (6,1 ms) |
| **2ª consulta manifiesto** | **14:42:50.958** | +25,959 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,943 s** |
| Fin de sesión | 14:45:44 | +199,0 s | silencio desde 14:42:32.723 (**191,3 s** desde el último POST; 173,0 s desde la última petición) |

### Serie completa (19 sesiones con patrón ×2)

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
| V19-passthrough (v18, sin variable) (a) | 18,423 s |
| V19b-passthrough (v18, CON clave) (b) | 17,568 s |
| **V20-passthrough (v19, 3.5.4, sin variable) (a)** | **18,887 s** |
| **V20b-passthrough (v19, 3.5.4, CON clave) (b)** | **18,943 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19. La 2ª consulta no re-loguea (dedup por
  `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15, V18 y V19.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ (a y b)

- Proxy (a): 1 OPTIONS (204, 2,7 ms) + 1 POST → **200 en 125,2 ms** a
  las 14:36:37.342. Proxy (b): 1 OPTIONS (204, 6,1 ms) + 1 POST →
  **200 en 153,9 ms** a las 14:42:32.569. **Ningún otro POST en los
  ~190 s restantes de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar las filas
  de mis sondas chunked pre-sesión, ver §1/§6): (a) id 3,
  14:36:37.348Z; (b) id 2, 14:42:32.570Z; `device_id 07d4b22b…`,
  mismo id estable que P2b–R5/V4/V10/V12/V15/V18/V19. `data`:
  `{"ok": true, "unlocked": true, "gate_enabled": false}`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 283,4 ms**; (b): 1 POST → **200 en
  248,1 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18/V19 salvo `app_version` **3.5.4**:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.4",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T14:36:36.692Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T14:42:32.041Z`; resto byte-idéntico.)
`install_id` == `device_id` del `access/status` de la misma sesión.
`bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 AutoBlur en frío: el cliente NO intenta nada — SÍ (a y b)

- **Cero intentos de B265–B268 en ambas pasadas**: `grep -ci
  "auto.blur|autoblur"` en `electron.log` = **0** en (a) y (b);
  **0** líneas `/v1/auto-blur/*` en los logs del clon de ambas
  pasadas (ventana de sesión y log completo); 0 filas nuevas en BD
  atribuibles a AutoBlur. No hay línea `autoBlur` en el preload ni
  evento `status/alert/need-token` en frío.
- El comportamiento observado es exactamente el esperado por
  ENTRADA-v20 §1: sin `enabled`, el cliente no intenta B265. El
  valor por defecto de `enabled` en frío queda, por tanto, **apagado
  a efectos observables** (no hay ninguna otra señal en el log que lo
  contradiga; el cliente ni siquiera registra el puente en frío).
- La rama 404 NestJS deliberada del clon **no se ejercita por el
  cliente** en esta sesión, pero se re-verificó por sonda directa
  (§3.7).

### 3.5 Gap (a) 18,887 s / (b) 18,943 s: en rango — clasificación v19 CONFIRMADA, no se reabre

- Criterio de reapertura (informe-v19 §1): gap < 17,5 s **con** la 2ª
  consulta fuera de su rango absoluto (25,54–26,68 s). Aquí: gap (a)
  18,887 s y (b) 18,943 s — ambos > 17,5 s — y la 2ª consulta cae en
  su rango absoluto habitual (+26,265 s / +25,959 s). **No se cumple
  ninguna de las dos condiciones: la clasificación de v19 (timing de
  foco del cliente bajo Xvfb) queda confirmada.**
- Observación nueva: la **1ª consulta de (b) llega a +7,016 s, nuevo
  mínimo de la serie** (anterior mínimo 7,339 s; (a) +7,378 s, dentro
  del rango previo 7,34–9,11 s). Es llegada temprana del foco del
  cliente 3.5.4 (arranque algo más rápido), no desviación del clon:
  la 2ª consulta sigue en su rango absoluto y todos los observables
  del clon son idénticos. Se anota como nuevo mínimo para la serie.

### 3.6 `electron.log`: 94 líneas en ambas pasadas (antes 113) — cambio DEL CLIENTE 3.5.4, no del clon

`electron.log`: **94 líneas en V20 (a), 94 en V20b (b), 113 en
V4/V10/V12/V15/V18/V19.** Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v20/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset (a) vs (b): `diff` de las líneas ordenadas = 0 líneas.**
- **Diff ordenado vs V19/V19b: 47 líneas cambiadas en cada pasada**
  (mismo conteo en (a) y en (b)). Las 19 líneas que faltan se
  descomponen exactamente, todas del lado del cliente 3.5.4:
  - 2 líneas en blanco (ruido).
  - 4 líneas del bloque de fallo de Sentry en 3.5.3 (`"Sentry SDK
    failed to establish connection with the Electron main process."`
    + 3 avisos `- Ensure you have initialized the SDK…` /
    `- If you are bundling…` / `- If your renderers use custom
    sessions…`): en 3.5.4 **cero líneas `Sentry`/`sentry`** en el log
    — la inicialización de Sentry ya no loguea el fallo (el stack de
    carga de ClerkJS sigue presente, renombrado). El cliente no envía
    nada al intake local en sesión en ninguna versión (DSN al host
    real), así que esto no cambia ningún observable del clon.
  - 1 línea `----- Certificate i=1 (O=Hatch,CN=Hatch Sandbox Egress CA) -----`.
  - 2 líneas `CertVerifyProcBuiltin for www.youtube.com failed` /
    `ERROR: No matching issuer found`.
  - 1 línea `AttributionReportingCrossAppWeb cannot be enabled…`.
  - 1 línea `Failed to connect to the bus: Could not parse server address…` (ruido dbus: 12 en V20 vs 13 en V19).
  - 6 líneas de warmup de música 3.5.3 (`[main] music warmup
    starting…` / `done`, `[music] PLAYER_RELOAD { reason:
    'youtube_api_blocked' }`, `PLAYER_RELOAD_RESULT`, `WARMUP_DONE`,
    `WARMUP_START`): en 3.5.4, con perfil fresco, el warmup se
    **salta** (`[main] music warmup skipped: no music played lately`,
    1 línea) — sin intento de YouTube, sin `PLAYER_RELOAD`.
  - 2 líneas `handshake failed… net_error -202` (segunda ráfaga a
    +44 s en V19, ligada al intento de YouTube del warmup; en V20 la
    primera ráfaga de 8 sigue presente, 14:36:37–14:36:42).
  - Total: 2+4+1+2+1+1+6+2 = **19 líneas** ✓.
- El resto del diff son renombrados del re-bundle 3.5.4 (rutas
  `sesion-v20` vs `sesion-v3`, `index-qiTnUceY.js` vs
  `index-DPvWmDWj.js`, identificadores `pt/Ke/La/td/vs/wJ`, línea
  de fuente 764 vs 759) y desplazamientos de intercalado del mismo
  ruido asíncrono. **Ninguna línea nueva de error, reintento o
  petición al clon.**
- `proxy.ndjson`: **7 eventos en V20 (a), 7 en V20b (b), 7 en todas
  las sesiones anteriores**, misma secuencia (`proxy_start`,
  `ui-updates` req/resp 200, OPTIONS req/resp 204, `access/status`
  req/resp 200). Latencias: `ui-updates` 283,4 ms (a) / 248,1 ms (b)
  (serie: V4 403,7 ms; V10 287,5 ms; V12 180,2 ms; V15 224,8 ms; V18
  250,6/302,8 ms; V19 232,7/291,8 ms), `access/status` 125,2 ms (a) /
  153,9 ms (b) (serie 115,7–203,4 ms), OPTIONS 2,7 ms (a) / 6,1 ms (b)
  (serie 1,6–5,0 ms; 6,1 ms es el máximo de la serie pero latencia de
  loopback, sin significado) — latencias de loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno** salvo
el `music warmup skipped` documentado arriba. Cero POSTs extra, cero
`GET /health` de diagnóstico, cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado, cero 401
en ambas sesiones, cero peticiones al intake Sentry desde el cliente.

### 3.7 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -c "401|MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log` y `proxy.ndjson` de ambas pasadas; **0** menciones de
  `MISSING_API_KEY`/`INVALID_API_KEY` en los logs del clon de ambas
  pasadas.
- El cliente envía su clave fallback embebida en cada petición `/v1/`
  y la puerta la acepta: en (a) por presencia, en (b) por igualdad
  exacta con `DEXTER_CLON_API_KEY` (clave 3.5.4 byte-idéntica a la
  3.5.3, sha256[:8] `933ad702`, §0.1).

### 3.8 Log del clon 1 línea por petición real — SÍ (a y b)

- Ventana de cada sesión: exactamente 5 líneas para 5 peticiones
  reales (2 manifiestos, ui-updates, OPTIONS, access/status), sin
  duplicados ni líneas `None`.
- Log completo (a): 29 líneas = 1 arranque + 1 comprobación mía
  (`GET /`) + 10 sondas (ejecución parcial, §0.2) + 12 sondas
  (ejecución completa: 10 + 2 Sentry extra) + 5 de sesión. Log
  completo (b): 25 líneas = 2 líneas `[key]` + 1 arranque + 13
  sondas + 5 de sesión + **4 sondas AutoBlur post-sesión** (§3.9).
  En ambos casos, 1 línea por petición real.

### 3.9 Rama 404 NestJS de AutoBlur re-verificada por sonda directa (post-sesión, clon b con clave real)

Contra el clon v19 en 18083, con la clave 3.5.4 en memoria (mismo
método que §0.1; valor nunca impreso):

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| `GET /v1/auto-blur/status` | 404 NestJS | 91 | `939e19a6` | `{"message":"Route GET:/v1/auto-blur/status not found",…}` |
| `POST /v1/auto-blur/session/start` | 404 NestJS | 99 | `49f86dea` | idem, ruta POST |
| `POST /v1/auto-blur/session/end` | 404 NestJS | 97 | `99284e92` | idem |
| `POST /v1/auto-blur/notice` | 404 NestJS | 92 | `49cc7f60` | idem |

Los 4 son el 404 NestJS exacto del fall-through (rama
`no_backend`), igual que la verificación del coordinador en
informe-v19 §2.4 (los tamaños difieren solo por la longitud de la
ruta en el mensaje). Las 4 sondas no persisten nada: BD (b) sigue en
1 `sesion_acceso` + 1 `evento_telemetria` + 0 `eventos_telemetria`
tras ellas.

### 3.10 `latest.yml` 3.5.4 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante ninguna de
  las dos sesiones** (logs del clon: solo las 5 líneas de §2 por
  pasada; las únicas `GET /prod/latest.yml` son mis sondas
  pre-sesión; cero `GET /health` en todo el log de ambas pasadas).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18/v19). El
  `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido por el clon v19)
  queda verificado en cable (§1) pero **no ejercitado por el cliente
  en Linux** — idéntico al real. Sin discrepancia.

### 3.11 Intake Sentry `200 {}` — verificado en cable, no ejercitado por el cliente en sesión

- Sonda directa (§1a extra, §1b sonda 8): `POST
  /api/4512100240130048/envelope/` → **200, 2 B, `{}`**,
  sha `44136fa3` = sha del T02 real; con clave de presencia y con la
  clave real; sin clave → 401/38 B.
- En sesión: 0 peticiones al intake desde el cliente (el DSN del
  cliente apunta al host real `o4512096377634816.ingest.us.sentry.io`,
  no al clon). La fila `sentry` de mi sonda se borró antes de cada
  sesión y `eventos_telemetria` quedó en 0 tras ambas. El cambio P-T02
  de v18 queda verificado en cable pero **no observable en el patrón
  de sesión** — lo mismo que en v18/v19. Novedad v20: el cliente 3.5.4
  ya no loguea el fallo de conexión Sentry en `electron.log` (§3.6).

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12, v15, v18 y v19

Ver §3.6: 94 líneas en ambas pasadas (antes 113 en todas las
anteriores); multiset (a) vs (b) idéntico (diff 0); diff ordenado vs
V19/V19b = 47 líneas cambiadas en cada pasada, descompuesto en §3.6
(19 líneas menos, todas del cliente 3.5.4: warmup de música saltado,
silencio de Sentry, menos reintentos TLS a YouTube, ruido Chromium).
`proxy.ndjson` 7 eventos en ambas, misma secuencia que siempre.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15/v18/v19)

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
  verificado solo por sonda directa en cable (§1, §3.11). En 3.5.4 el
  log ya no muestra el fallo de conexión Sentry (§3.6).
- CORS con `Origin` (P3 solo cubre el caso sin `Origin`; el sondeo se
  hizo sin `Origin`).
- Camino chunked desde el propio cliente: Chromium no envía chunked
  en estos POST; verificado por sonda directa en cable (§1, sonda 7
  en ambas pasadas), no por el cliente.
- Comportamiento de la puerta ante `OPTIONS` con `Origin`
  (preflight): `do_OPTIONS` no pasa por `_dispatch_inner`; NO
  VERIFICADO en el real (informe-v17).
- **Respuestas reales de B265–B268 y host del relay de detección**:
  el cliente no las intenta en frío (sin `enabled`); siguen exigiendo
  sesión Clerk firmada de javier. El 404 NestJS deliberado del clon
  queda re-verificado en cable (§3.9).

## 6. Limpieza final (verificada 14:46–14:47 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18083, 18084,
  18085, 18086 libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `bfcee7752d3dbb45da8ef08cd549aa9b`
  (igual al inicio y al final de ambas pasadas; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v20-backup` limpio).
- `clon-sesion-v20.db`: 1 `sesion_acceso` (la del cliente (a),
  14:36:37.348Z), 1 `evento_telemetria` (el `ui-updates` real),
  0 `eventos_telemetria`. `clon-sesion-v20b.db`: 1 `sesion_acceso`
  (la del cliente (b), 14:42:32.570Z), 1 `evento_telemetria` (el
  `ui-updates` real), 0 `eventos_telemetria`. Borradas antes de cada
  sesión: las filas de mis sondas chunked pre-sesión en cada DB y las
  filas `sentry` de mis sondas de intake; conteo re-verificado en 0/1
  tras cada borrado. Las 4 sondas AutoBlur post-sesión no persistieron
  nada (conteo re-verificado tras ellas).
- La clave real no quedó en ningún fichero de autoría propia: solo su
  longitud (14) y su sha256[:8] (`933ad702`) en
  `logs/clon-sesion-v20b.log` y en la salida de `probes-v20b.py`;
  escaneo solo-en-memoria sobre todo `sesion-v20/`: **4 ficheros**
  contienen el valor, **todos ellos copias literales del código del
  propio cliente** donde Dexter mismo la embebe — `packed-build/
  app-src/dist-electron/main.js`, `packed-build/app-src/dist/assets/
  index-qiTnUceY.js`, `packed-build/app-354.asar` y
  `packed/resources/app.asar` — y **0** en el informe, los scripts,
  los logs, las salidas de sondas o las BDs. Verificado además que el
  valor está ya en el asar 3.5.4 prístino (`cliente-354/exe-asar/`,
  `main.js` e `index-qiTnUceY.js`) y en la 3.5.3 prístina, byte-idéntico
  en ambas. Solo el nombre de la variable (`Y1` en 3.5.4) aparece en
  los scripts.
- v1–v19 y captura-total intactos (no se tocó nada fuera de
  `sesion-v20/` salvo el `app-update.yml` temporal de la copia
  packed de v20, ya restaurado; el `packed/` de v3 no se tocó).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear en ninguna de las dos
pasadas. La puerta v19 se comporta en integración exactamente como en
el sondeo del coordinador (13/13 byte-idéntico en §1b, shas incluidos),
el feed 3.5.4 no introduce ningún comportamiento nuevo en el cliente
Linux, el intake Sentry responde `200 {}` byte-idéntico al real, el
cliente 3.5.4 pasa en los dos modos (presencia y validación exacta)
sin cambiar un solo observable del clon respecto a V19 — salvo el
`electron.log` de 94 líneas, explicado en §3.6 como cambio del
cliente (warmup de música saltado, silencio de Sentry, menos
reintentos TLS), y los gaps en rango con la clasificación v19
confirmada. AutoBlur en frío no se intenta: nada que parchear; B265–
B268 siguen bloqueados a la espera de la sesión Clerk de javier.

```diff
# (sin diff: no se propone ningún cambio en server.py)
```

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v20/`)

- `informe-sesion-v20.md` (este archivo).
- `run-sesion-v20.sh`, `run-sesion-v20b.sh`, `start-clon-v20.sh`,
  `start-clon-v20b.sh`, `arranca-clon-v20b.py`, `probes-v20.sh`,
  `probes-v20b.py`, `normaliza-electron.py`,
  `app-update.yml.v20-backup`.
- `packed/` — runtime Electron 30.5.1 + `app.asar` 3.5.4 (md5
  `a33e5397…`) + `app.asar.unpacked` (copia de v3, con el
  `uiohook_napi.node` ELF verificado md5 `61fa1ce9…`).
- `packed-build/` — `app-src/` (fuente 3.5.4 parcheada a 18084, 7
  sustituciones), `app-354.asar` (+ `.unpacked`),
  `parche-cliente-354.py`.
- `clon-sesion-v20.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v20b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v20.log` — log del clon (a): 29 líneas
  (arranque + 1 comprobación + 10 sondas parciales + 12 sondas
  completas + 5 de sesión).
- `logs/clon-sesion-v20b.log` — log del clon (b): 25 líneas
  (2 líneas `[key]` + arranque + 13 sondas + 5 de sesión + 4 sondas
  AutoBlur post-sesión).
- `logs/probes-v20.txt` — salida completa de las sondas previas (a)
  (parcial + completa, 10 + 12 incl. 2 Sentry extra).
- `logs/probes-v20b.txt` — salida completa de las 13 sondas previas (b),
  shas incluidos.
- `logs/tmp-manifest.json`, `logs/tmp-latest.yml` — cuerpos de sonda
  (manifiesto 65.621 B, `latest.yml` 3.5.4 357 B).
- `logs/asar354-list.txt`, `logs/exe-asar-list.txt` — listas de
  ficheros del asar construido y del asar original (idénticas salvo
  la raíz).
- `logs/V20-passthrough/` — `electron.log` (94 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V20b-passthrough/` — idem para la pasada (b).
- `logs/electron-V20-norm.txt`, `logs/electron-V20-sorted.txt`,
  `logs/electron-V20b-norm.txt`, `logs/electron-V20b-sorted.txt`
  (diff ordenado (a) vs (b) = 0 líneas; vs V19/V19b = 47 líneas
  cambiadas en cada pasada, descompuesto en §3.6).
