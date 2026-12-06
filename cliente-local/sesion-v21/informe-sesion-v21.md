# Sesión v21 del clon Dexter — cliente packed 3.5.4 contra el clon v20 (feed `.../prod`, AutoBlur en frío)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v21/`.
Base: `informe-sesion-v20.md` entero, `informe-v20.md` §1,
`ENTRADA-v21.md` §1 (bloque 1).

## Veredicto

**VERIFICADO — sin regresión en ninguna de las dos pasadas.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v20`, `app.asar` md5 `a33e5397…` idéntico) contra el clon v20
(feed `.../prod`, 180 s, passthrough) reproduce el patrón conocido al
completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20 —
  variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
  `933ad702`, §0.1; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio en toda la
  ventana.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4, no 113); log
del clon exactamente 1 línea por petición real; cero peticiones nuevas,
cero `GET /latest.yml`, cero `GET /health` en ventana de sesión.
**No se propone ningún parche.** `server.py` intacto, md5
`c45608653fdc0bf0cb5aa4ed5ed5ef86` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon, cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20. **Novedad
v20 re-verificada:** B269 `POST /v1/billing/blur-hours` → 404 NestJS
(94 B, sha `00c4992f`) y C07 `GET /v1/commerce/products` → 404 NestJS
(92 B, sha `5f82b1bb`) — ambos registrados sin handler, sin respuesta
real observada, sin inventar 200.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a)
18,642 s, gap (b) 17,852 s — ambos > 17,5 s. La 2ª consulta de (b)
cae en +26,822 s, 0,142 s por encima del máximo previo de la serie
(26,68 s), pero el criterio de reapertura exige la conjunción
(gap < 17,5 s **con** 2ª fuera de rango) y el gap no la cumple: es
1ª consulta tardía (+8,970 s, dentro de su rango 7,34–9,11 s) +
gap corto (17,852 s, 2º más corto de la serie tras V19b 17,568 s),
no desviación del clon (ver §3.5).

**Única nota marginal: el silencio por el método v20 (fin.txt −
último POST) da 188,7 s (a) y 188,0 s (b) como límite inferior, con
fin.txt en precisión de segundo (valores reales 188,7–189,7 y
188,0–189,0) — el literal ≥189 s no queda establecido con certeza.**
Es jitter del harness (~1–2 s entre pasadas; las dos de v20 difirieron
0,8 s entre sí), no un cambio de comportamiento: cero peticiones tras
el último POST en toda la ventana de 180 s, Electron vivo en los 12
muestreos, última línea Chromium 186,1 s (a) / 184,5 s (b) después del
último POST. No es regresión; no hay parche. Sugerencia para v22: si
el coordinador quiere el ≥189 limpio, alargar la ventana ~5 s o medir
hasta la última línea Chromium (ver §3.2).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación v18/v19/v20
del coordinador (shas incluidos, §1b).

## 0. Montaje

- **Packed** `sesion-v21/packed/` (318 MB): copia de
  `sesion-v20/packed/` (binario `Dexter` Electron 30.5.1 + asar 3.5.4
  md5 `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B, con la base
  `http://127.0.0.1:18084`). `sesion-v20/` NO se tocó (0 ficheros
  modificados desde las 14:57, ver §6).
- **Clon v20** en 18083, `server.py` md5 `c4560865…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v20`, router 305/305. DBs propias por pasada:
  `clon-sesion-v21.db` (a) y `clon-sesion-v21b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_9af4d8d27116` y `proc_21a082ca2c0a`), sin `nohup … &`;
  parado al final **por PID exacto** (76370 (a), 77810 (b)) — sin
  `pkill -f` en ningún script de v21 (lección v20 aplicada: la línea
  `pkill -f "sesion-v20/packed/Dexter"` se sustituyó por kill exacto
  + `kill -9` por PID si sigue vivo).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V21-passthrough/userdata-prev/` y `logs/V21b-passthrough/userdata-prev/`).
- **`run-sesion-v21.sh` / `run-sesion-v21b.sh` hacen `cd` a `sesion-v21`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v21/`. `NOMBRE="V21-passthrough"` /
  `"V21b-passthrough"`, directorios de logs `logs/V21-passthrough/` y
  `logs/V21b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18083/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v21-backup` limpio, ver §6).
- **Pasada (b), lanzador**: `arranca-clon-v21b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20 (ver §0.1), imprime solo
  su longitud (14) y su sha256[:8] (`933ad702`, solo prefijo) y la pone
  en `os.environ["DEXTER_CLON_API_KEY"]` antes de ejecutar `server.py`
  en el mismo proceso. La clave no aparece en ningún fichero, informe
  ni log (verificado por escaneo solo-en-memoria, ver §6; el único
  fichero que la contiene en `sesion-v21/` es `packed/resources/app.asar`,
  copia literal del código del propio cliente — ver §6).

### 0.1 La variable de la clave en 3.5.4 es `Y1` — re-localizada y verificada por sha

Como en v20 (§0.1): `get_api_key()` del sondeo es específico de 3.5.3.
En v21 la extracción se hizo con el regex `\bY1\s*=\s*"([^"]{8,64})"`
sobre el segmento de 2.000 caracteres junto a
`-----BEGIN PUBLIC KEY-----` del `main.js` 3.5.4, en
`arranca-clon-v21b.py` y en `probes-v21b.py`: sha256[:8] `933ad702`,
longitud 14, **byte-idéntico** al valor de la 3.5.3. Sin incidencias
esta vez (el regex ya era el de v20; no hizo falta re-localizar de
nuevo, solo re-verificar por sha).

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 14:57:53 UTC

`probes-v21.sh` (copia de v20 por `sed`, sin reteclear el literal de
la cabecera de presencia — lección v20 §0.2). Salida en
`logs/probes-v21.txt`. Una sola ejecución completa (12 sondas).
Una comprobación mía previa (`GET /health` con clave de presencia,
200) queda fuera de las sondas y se contabiliza aparte en el log del
clon.

| Sonda | Status | Bytes | Observación |
|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v20 activa |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | puerta v20 activa |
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

### 1b. Pasada (b), con clave real en entorno — 15:04:09 UTC

`probes-v21b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero; regex `Y1`, §0.1).
Salida en `logs/probes-v21b.txt`. **13/13 byte-idénticas a la
verificación v18/v19/v20 del coordinador** (informe-v20 §1b, shas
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
conteo re-verificado en 0 tras cada borrado. En (a) se borraron 1
chunked + 1 sentry; en (b) 1 + 1.

## 2. Sesiones — cronología (180 s cada una, feed `.../prod`)

Electron vivo en los 12 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 14:59:00–15:02:18 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 14:59:00.778 | 0,000 s | — |
| Electron spawn (pid 76711) | ~14:59:04 | ~+3,2 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **14:59:08.591** | +7,813 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 14:59:08.671 (proxy) | +7,893 s | **+82 ms** tras el 1er manifiesto (proxy req); clon 14:59:08.675; dur 181,5 ms |
| `POST access/status` → 200 | 14:59:09.248 (proxy) | +8,470 s | dur 135,9 ms; OPTIONS 204 previo (3,1 ms) |
| **2ª consulta manifiesto** | **14:59:27.233** | +26,455 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,642 s** |
| Fin de sesión | 15:02:18 | +197,2 s | silencio desde 14:59:09.252 (**188,7 s** desde el último POST por fin.txt, §3.2; 170,8 s desde la última petición) |

### Pasada (b) — 15:05:16–15:08:34 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 15:05:16.401 | 0,000 s | — |
| Electron spawn (pid 78134) | ~15:05:20 | ~+3,6 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **15:05:25.371** | +8,970 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 15:05:25.406 (proxy) | +9,005 s | **+35 ms** tras el 1er manifiesto (proxy req); clon 15:05:25.444; dur 183,9 ms |
| `POST access/status` → 200 | 15:05:25.980 (proxy) | +9,579 s | dur 117,6 ms; OPTIONS 204 previo (3,6 ms) |
| **2ª consulta manifiesto** | **15:05:43.223** | +26,822 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **17,852 s** |
| Fin de sesión | 15:08:34 | +197,6 s | silencio desde 15:05:25.983 (**188,0 s** desde el último POST por fin.txt, §3.2; 170,8 s desde la última petición) |

### Serie completa (21 sesiones con patrón ×2)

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
| V20-passthrough (v19, 3.5.4, sin variable) (a) | 18,887 s |
| V20b-passthrough (v19, 3.5.4, CON clave) (b) | 18,943 s |
| **V21-passthrough (v20, 3.5.4, sin variable) (a)** | **18,642 s** |
| **V21b-passthrough (v20, 3.5.4, CON clave) (b)** | **17,852 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19/V20. La 2ª consulta no re-loguea (dedup por
  `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15, V18, V19 y V20.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos, silencio — SÍ (a y b), con la nota de medida de abajo

- Proxy (a): 1 OPTIONS (204, 3,1 ms) + 1 POST → **200 en 135,9 ms** a
  las 14:59:09.248. Proxy (b): 1 OPTIONS (204, 3,6 ms) + 1 POST →
  **200 en 117,6 ms** a las 15:05:25.980. **Ningún otro POST en el
  resto de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar las filas
  de mis sondas chunked pre-sesión, ver §1/§6): (a) id 2,
  14:59:09.252Z; (b) id 2, 15:05:25.981Z; `device_id 07d4b22b…`,
  mismo id estable que P2b–R5/V4/V10/V12/V15/V18/V19/V20. `data`:
  `{"ok": true, "unlocked": true, "gate_enabled": false}`.
- **Medida del silencio (nota):** por el método de v20 (fin.txt −
  último POST), (a) **188,7 s** y (b) **188,0 s** como límite
  inferior — `fin.txt` tiene precisión de segundo, así que los valores
  reales están en [188,7, 189,7] y [188,0, 189,0]. El literal ≥189 s
  **no queda establecido con certeza**. Causa: jitter del harness, no
  del cliente ni del clon — fin a proxy+197,2 s (a) / +197,6 s (b)
  frente a +198,7/+199,0 s en v20 (las dos pasadas de v20 ya diferían
  0,8 s entre sí), y último POST algo más tardío (+8,47/+9,58 s frente
  a +8,04/+7,57 s en v20). El invariante que importa se cumple al
  completo: **cero peticiones tras el último POST durante toda la
  ventana de observación de 180 s**, Electron vivo en los 12
  muestreos de cada pasada, y la última línea Chromium con timestamp
  está 186,1 s (a, 15:02:15.344) / 184,5 s (b, 15:08:30.496) después
  del último POST, con el proceso vivo. Desde la última petición
  (2º manifiesto): 170,8 s en ambas pasadas. No es regresión; no hay
  parche. Sugerencia para v22: alargar la ventana ~5 s o medir el
  silencio hasta la última línea Chromium para que el ≥189 salga
  limpio.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 181,5 ms**; (b): 1 POST → **200 en
  183,9 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18/V19/V20 salvo `app_version`
  **3.5.4**:

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.4",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T14:59:08.628Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T15:05:25.385Z`; resto byte-idéntico.)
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
  ENTRADA-v21 §1: sin `enabled`, el cliente no intenta B265. El
  valor por defecto de `enabled` en frío queda, por tanto, **apagado
  a efectos observables** (no hay ninguna otra señal en el log que lo
  contradiga; el cliente ni siquiera registra el puente en frío).
- La rama 404 NestJS deliberada del clon **no se ejercita por el
  cliente** en esta sesión, pero se re-verificó por sonda directa
  (§3.9), incluidos B269 y C07, novedad v20.

### 3.5 Gap (a) 18,642 s / (b) 17,852 s: en rango — clasificación v19 CONFIRMADA, no se reabre

- Criterio de reapertura (informe-v20 §1): gap < 17,5 s **con** la 2ª
  consulta fuera de su rango absoluto (25,54–26,68 s). Aquí: gap (a)
  18,642 s y (b) 17,852 s — ambos > 17,5 s — y la 2ª consulta de (a)
  cae en su rango absoluto habitual (+26,455 s). **No se cumple la
  conjunción: la clasificación de v19 (timing de foco del cliente
  bajo Xvfb) queda confirmada.**
- Observación nueva: la **2ª consulta de (b) cae en +26,822 s, 0,142 s
  por encima del máximo previo de la serie (26,68 s)**. Se explica por
  sus dos componentes, cada uno dentro de su propio rango: 1ª consulta
  tardía (+8,970 s; rango 1ª consulta 7,34–9,11 s) + gap corto
  (17,852 s; 2º más corto de la serie tras V19b 17,568 s). La suma
  empuja el absoluto 0,14 s fuera, sin que ningún componente se
  desvíe. Se anota como nuevo máximo de la serie para la 2ª consulta
  (nuevo rango absoluto: 25,54–26,82 s).

### 3.6 `electron.log`: 94 líneas en ambas pasadas — referencia 3.5.4 confirmada

`electron.log`: **94 líneas en V21 (a), 94 en V21b (b), 94 en V20/V20b,
113 en V4/V10/V12/V15/V18/V19.** Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v21/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset (a) vs (b): `diff` de las líneas ordenadas = 0 líneas.**
- **Diff ordenado vs V20/V20b: 8 líneas en cada pasada = 4 líneas de
  ruta** (`sesion-v21` vs `sesion-v20` en la ruta del binario, del
  `app.asar`, del `main.js` y del `.env.local`). Ninguna otra línea
  cambiada.
- `proxy.ndjson`: **7 eventos en V21 (a), 7 en V21b (b), 7 en todas
  las sesiones anteriores**, misma secuencia (`proxy_start`,
  `ui-updates` req/resp 200, OPTIONS req/resp 204, `access/status`
  req/resp 200). Latencias: `ui-updates` 181,5 ms (a) / 183,9 ms (b)
  (serie: V4 403,7 ms; V10 287,5 ms; V12 180,2 ms; V15 224,8 ms; V18
  250,6/302,8 ms; V19 232,7/291,8 ms; V20 283,4/248,1 ms),
  `access/status` 135,9 ms (a) / 117,6 ms (b) (serie 115,7–203,4 ms),
  OPTIONS 3,1 ms (a) / 3,6 ms (b) (serie 1,6–6,1 ms) — latencias de
  loopback, sin significado.

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
`music warmup skipped` presente en ambas (1 línea, como en V20);
cero líneas `sentry` en ambas. Cero POSTs extra, cero
`GET /health` de diagnóstico, cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado, cero 401
en ambas sesiones, cero peticiones al intake Sentry desde el cliente.

### 3.7 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -c "MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log`, `proxy.ndjson` y log del clon de ambas pasadas.
  (Nota de medida: un `grep "401"` simple da 2 falsos positivos en el
  log del clon (a) — las líneas de mis sondas extra de Sentry
  pre-sesión, porque el project id `4512100240130048` contiene la
  subcadena `401`; no son 401 reales.)
- El cliente envía su clave fallback embebida en cada petición `/v1/`
  y la puerta la acepta: en (a) por presencia, en (b) por igualdad
  exacta con `DEXTER_CLON_API_KEY` (clave 3.5.4 byte-idéntica a la
  3.5.3, sha256[:8] `933ad702`, §0.1).

### 3.8 Log del clon 1 línea por petición real — SÍ (a y b)

- Ventana de cada sesión: exactamente 5 líneas para 5 peticiones
  reales (2 manifiestos, ui-updates, OPTIONS, access/status), sin
  duplicados ni líneas `None`.
- Log completo (a): 19 líneas = 1 arranque + 1 comprobación mía
  (`GET /health`) + 12 sondas + 5 de sesión. Log completo (b):
  28 líneas = 2 líneas `[key]` + 1 arranque + 1 comprobación mía
  (`GET /health`) + 13 sondas + 5 de sesión + **6 sondas
  AutoBlur/B269/C07 post-sesión** (§3.9). En ambos casos, 1 línea por
  petición real.

### 3.9 Rama 404 NestJS de AutoBlur + B269 + C07 re-verificada por sonda directa (post-sesión, clon b con clave real)

Contra el clon v20 en 18083, con la clave 3.5.4 en memoria (mismo
método que §0.1; valor nunca impreso). `probes-autoblur-v21b.py`,
salida en `logs/probes-autoblur-v21b.txt`:

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| `GET /v1/auto-blur/status` | 404 NestJS | 91 | `939e19a6` | = v20 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/start` | 404 NestJS | 99 | `49f86dea` | = v20 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/end` | 404 NestJS | 97 | `99284e92` | = v20 §3.9, byte-idéntico |
| `POST /v1/auto-blur/notice` | 404 NestJS | 92 | `49cc7f60` | = v20 §3.9, byte-idéntico |
| `POST /v1/billing/blur-hours` (B269, novedad v20) | 404 NestJS | 94 | `00c4992f` | `{"message":"Route POST:/v1/billing/blur-hours not found",…}`; con `Idempotency-Key` como el llamador real |
| `GET /v1/commerce/products?payerType=subscriber` (C07, novedad v20) | 404 NestJS | 92 | `5f82b1bb` | `{"message":"Route GET:/v1/commerce/products not found",…}` (el mensaje omite la query, como en el router) |

Los 6 son el 404 NestJS exacto del fall-through (rama
`no_backend` / `sin_implementar` para B265–B269; ruta externa Clerk
para C07). Las 6 sondas no persisten nada: BD (b) sigue en
1 `sesion_acceso` + 1 `evento_telemetria` + 0 `eventos_telemetria`
tras ellas.

### 3.10 `latest.yml` 3.5.4 en el feed — sin efecto en el cliente (esperado)

- **Ninguna petición a `latest.yml` llegó al clon durante ninguna de
  las dos sesiones** (logs del clon: solo las 5 líneas de §2 por
  pasada; las únicas `GET /prod/latest.yml` son mis sondas
  pre-sesión; cero `GET /health` en ventana de sesión).
  `electron-updater` en Linux sin AppImage no emite la petición
  (`APPIMAGE env is not defined, current application is not an
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18/v19/V20). El
  `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido por el clon v20)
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
  de sesión** — lo mismo que en v18/v19/V20. En 3.5.4 el log ya no
  muestra el fallo de conexión Sentry (§3.6).

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12, v15, v18, v19 y v20

Ver §3.6: 94 líneas en ambas pasadas (referencia 3.5.4 desde V20);
multiset (a) vs (b) idéntico (diff 0); diff ordenado vs V20/V20b = 8
líneas en cada pasada, las 4 de ruta (`sesion-v21` vs `sesion-v20`).
`proxy.ndjson` 7 eventos en ambas, misma secuencia que siempre.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15/v18/v19/v20)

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
- **Respuestas reales de B265–B269 y C07, y host del relay de
  detección**: el cliente no las intenta en frío (sin `enabled`);
  siguen exigiendo sesión Clerk firmada de javier. El 404 NestJS
  deliberado del clon queda re-verificado en cable (§3.9).
- **Silencio ≥189 s literal**: por el método v20 (fin.txt − último
  POST) los límites inferiores son 188,7 s (a) / 188,0 s (b) con
  fin.txt en precisión de segundo; el valor real está en
  [188,7, 189,7] / [188,0, 189,0] y el ≥189 no queda establecido con
  certeza (ver §3.2). Cero peticiones tras el último POST en toda la
  ventana de 180 s en ambas pasadas.

## 6. Limpieza final (verificada 15:08–15:10 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18083, 18084,
  18085, 18086 libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `c45608653fdc0bf0cb5aa4ed5ed5ef86`
  (igual al inicio, al arrancar cada pasada y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v21-backup` limpio).
- `clon-sesion-v21.db`: 1 `sesion_acceso` (la del cliente (a),
  14:59:09.252Z), 1 `evento_telemetria` (el `ui-updates` real),
  0 `eventos_telemetria`. `clon-sesion-v21b.db`: 1 `sesion_acceso`
  (la del cliente (b), 15:05:25.981Z), 1 `evento_telemetria` (el
  `ui-updates` real), 0 `eventos_telemetria`. Borradas antes de cada
  sesión: las filas de mis sondas chunked pre-sesión en cada DB y las
  filas `sentry` de mis sondas de intake; conteo re-verificado en 0/1
  tras cada borrado. Las 6 sondas AutoBlur/B269/C07 post-sesión no
  persistieron nada (conteo re-verificado tras ellas).
- La clave real no quedó en ningún fichero de autoría propia: solo su
  longitud (14) y su sha256[:8] (`933ad702`) en
  `logs/clon-sesion-v21b.log`, en la salida de `probes-v21b.py` y en
  `logs/probes-autoblur-v21b.txt`; escaneo solo-en-memoria sobre todo
  `sesion-v21/`: **1 fichero** contiene el valor,
  `packed/resources/app.asar` — copia literal del código del propio
  cliente donde Dexter mismo la embebe — y **0** en el informe, los
  scripts, los logs, las salidas de sondas o las BDs. Solo el nombre
  de la variable (`Y1` en 3.5.4) aparece en los scripts.
- v1–v20 intactos: `sesion-v20/` sin ningún fichero modificado desde
  las 14:57 (inicio de v21); no se tocó nada fuera de `sesion-v21/`
  salvo el `app-update.yml` temporal de la copia packed de v21, ya
  restaurado; el `packed/` de v3 no se tocó.
- Método: todo en primer plano de `muse.exec`; servidores con PID
  guardado y parados por PID exacto (76370 (a), 77810 (b)); **ningún
  `pkill -f` en los scripts de v21**; nada extraído ni verificado en
  /tmp (tmpfs 512 MB).

## 7. Propuestas para el clon

**Ninguna.** No hay desviación que parchear en ninguna de las dos
pasadas. La puerta v20 se comporta en integración exactamente como en
el sondeo del coordinador (13/13 byte-idéntico en §1b, shas incluidos),
el feed 3.5.4 no introduce ningún comportamiento nuevo en el cliente
Linux, el intake Sentry responde `200 {}` byte-idéntico al real, el
cliente 3.5.4 pasa en los dos modos (presencia y validación exacta)
sin cambiar un solo observable del clon respecto a V20 — salvo el
`electron.log` de 94 líneas, ya explicado en v20 como cambio del
cliente, y los gaps en rango con la clasificación v19 confirmada.
AutoBlur en frío no se intenta: nada que parchear; B265–B269 y C07
siguen bloqueados a la espera de la sesión Clerk de javier. La única
nota es de medida (§3.2): si el coordinador quiere el silencio ≥189 s
con el literal limpio en v22, alargar la ventana ~5 s o medir hasta la
última línea Chromium.

```diff
# (sin diff: no se propone ningún cambio en server.py)
```

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v21/`)

- `informe-sesion-v21.md` (este archivo).
- `run-sesion-v21.sh`, `run-sesion-v21b.sh`, `start-clon-v21.sh`,
  `start-clon-v21b.sh`, `arranca-clon-v21b.py`, `probes-v21.sh`,
  `probes-v21b.py`, `probes-autoblur-v21b.py`, `normaliza-electron.py`,
  `app-update.yml.v21-backup`.
- `packed/` — runtime Electron 30.5.1 + `app.asar` 3.5.4 (md5
  `a33e5397…`, copia de v20) + `app.asar.unpacked`.
- `clon-sesion-v21.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v21b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v21.log` — log del clon (a): 19 líneas
  (arranque + 1 comprobación + 12 sondas + 5 de sesión).
- `logs/clon-sesion-v21b.log` — log del clon (b): 28 líneas
  (2 líneas `[key]` + arranque + 1 comprobación + 13 sondas + 5 de
  sesión + 6 sondas AutoBlur/B269/C07 post-sesión).
- `logs/probes-v21.txt` — salida completa de las 12 sondas previas (a).
- `logs/probes-v21b.txt` — salida completa de las 13 sondas previas (b),
  shas incluidos.
- `logs/probes-autoblur-v21b.txt` — salida de las 6 sondas
  AutoBlur/B269/C07 post-sesión (b), shas incluidos.
- `logs/tmp-manifest.json`, `logs/tmp-latest.yml` — cuerpos de sonda
  (manifiesto 65.621 B, `latest.yml` 3.5.4 357 B).
- `logs/V21-passthrough/` — `electron.log` (94 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V21b-passthrough/` — idem para la pasada (b).
- `logs/electron-V21-norm.txt`, `logs/electron-V21-sorted.txt`,
  `logs/electron-V21b-norm.txt`, `logs/electron-V21b-sorted.txt`
  (diff ordenado (a) vs (b) = 0 líneas; vs V20/V20b = 8 líneas
  en cada pasada, solo las 4 de ruta).
