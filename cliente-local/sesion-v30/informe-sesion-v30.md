# Sesión v30 del clon Dexter — cliente packed 3.5.4 contra el clon v29 (feed `.../prod`, AutoBlur en frío, DUR=195)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v30/`.
Base: `informe-sesion-v29.md` entero, `informe-v29.md` §1,
`ENTRADA-v30.md` §1 (bloque 1), `criterios-sesion-v24.md`.

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py`.** El cliente packed **3.5.4** (el mismo
construido en v20: `packed/` copiado de `sesion-v29`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B) contra el clon v29 (feed
`.../prod`, **195 s**, passthrough) reproduce el patrón conocido al completo
en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20/v21/v22/
  v23/v24/v25/v26/v27/v28/v29 — variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
  `933ad702`, §0.1; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio en toda la
  ventana.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4); log del clon
exactamente 1 línea por petición real; cero peticiones nuevas,
cero `GET /latest.yml`, cero `GET /health` en ventana de sesión.
**No se propone ningún parche a `server.py`.** `server.py` intacto, md5
`8cab002e4d83613495d06ec2a63dbd7b` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27/v28/v29.
B269 y C07 re-verificados igual (404 NestJS, 94 B sha `00c4992f` /
92 B sha `5f82b1bb`).

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a)
17,980 s, gap (b) 18,740 s — ambos > 17,5 s, y el mínimo de la serie
sigue siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +28,417 s
(a) / +25,271 s (b) (ver §3.5: la (b) queda 0,069 s por debajo del
extremo inferior de la banda 25,34–30,00 s; el criterio de reapertura
es solo el gap). Criterio aplicado: el gap es el criterio principal y único
(decisión v24, `criterios-sesion-v24.md`).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [201,436, 202,436] s** y
**(b) [205,137, 206,137] s** — ambos por encima de 189 s con más de
12 s de margen. Sexta versión consecutiva (v25, v26, v27, v28, v29, v30) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14 muestreos) se
mantiene. Novedad de harness: ninguna (DUR=195 mantenido, propuesta de
v29 §1 aplicada por sexta vez).

**Observación de seguimiento (§3.12): el `device_id` / `install_id`
CAMBIA en v30 a `6ef83b0d…`** en ambas pasadas — primer cambio desde
v24 (el `81763e0a…` se mantuvo 12 pasadas consecutivas, v24a–v29b).
El cambio coincide con el reinicio del servicio que interrumpió el
primer intento de la pasada (a) (§0.2): el userData del intento
interrumpido (creado antes del reinicio) aún llevaba `81763e0a…`, y
los dos userData frescos creados después del reinicio llevan
`6ef83b0d…` en (a) y en (b). Causa sigue NO VERIFICADA (ver §3.12).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación
v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 del coordinador (shas incluidos, §1b).
Sondas (a): 12/12 con los valores de v29.

## 0. Montaje

- **Packed** `sesion-v30/packed/` (318 MB): copia de
  `sesion-v29/packed/` (binario `Dexter` Electron 30.5.1 + asar 3.5.4
  md5 `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B). `sesion-v29/`
  NO se tocó (0 ficheros modificados desde el inicio de v30; ver §6).
- **Clon v29** en **18087**, `server.py` md5 `8cab002e…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v29`, router 305/305. DBs propias por pasada:
  `clon-sesion-v30.db` (a) y `clon-sesion-v30b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar) y el **proxy queda en 18084** porque el asar
  3.5.4 lleva esa base fijada en código; el proxy apunta al clon en
  18087 (`--upstream-port 18087`). Xvfb :99 reutilizado (libre).
  Ningún choque en ninguna pasada.
- **Ventana 195 s (mantenido de v25/v26/v27/v28/v29):** `DUR=195` en ambos
  `run-sesion-v30*.sh` (propuesta de v29 §1, aplicada por ENTRADA-v30
  §1). Con DUR=195 el bucle de muestreo llega a t+205 (14 muestreos);
  fin − proxy_start medido [212,318, 213,318] s (a) / [212,438, 213,438] s (b).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_8d94db889e7c` y `proc_27e1e97be203`), sin `nohup … &`;
  parado al final **por PID exacto** (1837 (a), 2774 (b)) — sin
  `pkill -f` en ningún script de v30.
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V30-passthrough/userdata-prev/` y `logs/V30b-passthrough/userdata-prev/`).
- **`run-sesion-v30.sh` / `run-sesion-v30b.sh` hacen `cd` a `sesion-v30`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v30/`. `NOMBRE="V30-passthrough"` /
  `"V30b-passthrough"`, directorios de logs `logs/V30-passthrough/` y
  `logs/V30b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v30-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6).
- **Pasada (b), lanzador**: `arranca-clon-v30b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 (ver §0.1),
  imprime solo su longitud (14) y su sha256[:8] (`933ad702`, solo
  prefijo) y la pone en `os.environ["DEXTER_CLON_API_KEY"]` antes de
  ejecutar `server.py` en el mismo proceso. La clave no aparece en
  ningún fichero, informe ni log (verificado por escaneo solo-en-memoria,
  ver §6; el único fichero que la contiene en `sesion-v30/` es
  `packed/resources/app.asar`, copia literal del código del propio
  cliente — ver §6).
- **Lección de espera (harness, v29):** `process.poll` con timeout
  largo devuelve con ~190 s de retardo aparente mientras la sesión
  avanza solo 15 s por tick — los `exec` cortos son inmediatos
  (8–17 ms). Las esperas de sesión se hicieron con `exec` + `sleep`
  (100 s + 60 s), no con polls.

### 0.1 La variable de la clave en 3.5.4 es `Y1` — re-localizada y verificada por sha

`get_api_key()` del sondeo (`sondeo-backend/sondeo.py`) es específico
de 3.5.3 (variable `e1`). En 3.5.4 la extracción se hizo con el regex
`\bY1\s*=\s*"([^"]{8,64})"` sobre el segmento de 2.000 caracteres junto
a `-----BEGIN PUBLIC KEY-----` del `main.js` 3.5.4 (en
`cliente-354/exe-asar/dist-electron/main.js`), en
`arranca-clon-v30b.py`, en `probes-v30b.py`, en
`probes-autoblur-v30b.py` y en una comprobación previa independiente:
**1 única ocurrencia** de `Y1=` en el segmento, sha256[:8] `933ad702`,
longitud 14, **byte-idéntico** al valor de la 3.5.3; **0** ocurrencias
de `e1=` en el segmento (la variable 3.5.3 ya no existe ahí).
`grep -c Y1` sobre el `main.js` entero = 4 (solo conteo, sin volcar
contenido — lección v22; un conteo por regex de ocurrencias da 5
porque una línea contiene `Y1` dos veces — el valor de referencia es
el `grep -c` = 4, igual que en v28/v29). Sin incidencias.

### 0.2 Incidencia de harness: reinicio del servicio e intento interrumpido de la pasada (a)

El primer intento de la pasada (a) se interrumpió a las ~18:01 UTC
por un **reinicio del servicio de ejecución**: el proceso del clon
(PID 25750) recibió SIGTERM y el script de sesión murió en t+145 s
(última línea de run.log `t+145s: electron vivo`, 18:01:01), sin
llegar al fin de la ventana ni escribir `fin.txt`. Todos los
procesos propios murieron; puertos 18084/18087 libres al comprobar.
El intento quedó preservado como evidencia en
`logs/V30-passthrough-int1/` + `logs/clon-sesion-v30-int1.log` y la
pasada (a) se **repitió entera desde cero** (nuevo clon PID 1837,
sondas repetidas, DB limpiada de las filas del intento).

Datos parciales del intento interrumpido (en rango, sin anomalía):
proxy 7 eventos; 1ª manifiesto +8,494 s, 2ª +27,223 s, **gap
18,729 s**; `ui-updates` 192,3 ms; OPTIONS 3,2 ms; `access/status`
155,6 ms; 0 `auto-blur` en `electron.log`; `device_id` aún
`81763e0a…` (ver §3.12). `electron.log` del intento: 95 líneas (una
más que las 94 de una pasada completa — artefacto del corte, sin
análisis adicional). El intento NO se cuenta como pasada válida: no
tiene `fin.txt` ni ventana completa.

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 18:02:13 UTC (repetidas tras la interrupción)

`probes-v30.sh` (copia de v29 por `sed`, puertos 18087). Salida en
`logs/probes-v30.txt`. Dos ejecuciones completas (intento + repetición);
la segunda sobrescribe el fichero. `Content-Length` en orden: 38, 38,
72, 65621, 31, 357, 1167, 25, 92, 48, 2, 38; status en orden: 401,
401, 404, 200, 400, 200, 400, 400, 404, 200, 200, 401 — los 12 valores
de v29.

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

### 1b. Pasada (b), con clave real en entorno — 18:08:03 UTC

`probes-v30b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero; regex `Y1`, §0.1).
Salida en `logs/probes-v30b.txt`. **13/13 byte-idénticas a la
verificación v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 del coordinador**
(informe-v29 §1b, shas incluidos):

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
chunked + 1 sentry por ejecución de sondas (dos ejecuciones por la
repetición; la DB se limpió también de las filas del intento
interrumpido: 1 `sesion_acceso` + 1 `evento_telemetria`); en (b) 1 + 1.

## 2. Sesiones — cronología (195 s cada una, feed `.../prod`)

Electron vivo en los 14 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 18:03:20–18:06:53 UTC (repetición tras la interrupción)

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 18:03:20.682 | 0,000 s | — |
| Electron spawn (pid 2117) | ~18:03:24 | ~+3,8 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **18:03:31.119** | +10,437 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 18:03:31.162 (clon) | +10,480 s | clon 18:03:31.162; dur 283,6 ms (ver §3.6) |
| `POST access/status` → 200 | 18:03:31.564 (clon) | +10,882 s | dur 175,7 ms; OPTIONS 204 previo (3,4 ms) |
| **2ª consulta manifiesto** | **18:03:49.099** | +28,417 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **17,980 s** |
| Fin de sesión | 18:06:53 | +212,318 s | silencio desde 18:03:31.564 (**[201,436, 202,436] s** desde el último POST por fin.txt, §3.2; 183,9–184,9 s desde la última petición) |

### Pasada (b) — 18:09:10–18:12:43 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 18:09:10.562 | 0,000 s | — |
| Electron spawn (pid 3032) | ~18:09:14 | ~+3,6 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **18:09:17.093** | +6,531 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 18:09:17.192 (clon) | +6,630 s | clon 18:09:17.192; dur 381,9 ms |
| `POST access/status` → 200 | 18:09:17.863 (clon) | +7,301 s | dur 133,3 ms; OPTIONS 204 previo (2,3 ms) |
| **2ª consulta manifiesto** | **18:09:35.833** | +25,271 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,740 s** |
| Fin de sesión | 18:12:43 | +212,438 s | silencio desde 18:09:17.863 (**[205,137, 206,137] s** desde el último POST por fin.txt, §3.2; 187,2–188,2 s desde la última petición) |

### Serie completa (39 sesiones con patrón ×2)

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
| V21-passthrough (v20, 3.5.4, sin variable) (a) | 18,642 s |
| V21b-passthrough (v20, 3.5.4, CON clave) (b) | 17,852 s |
| V22-passthrough (v21, 3.5.4, sin variable) (a) | 18,669 s |
| V22b-passthrough (v21, 3.5.4, CON clave) (b) | 18,730 s |
| V23-passthrough (v22, 3.5.4, sin variable) (a) | 18,560 s |
| V23b-passthrough (v22, 3.5.4, CON clave) (b) | 18,582 s |
| V24-passthrough (v23, 3.5.4, sin variable) (a) | 17,539 s |
| V24b-passthrough (v23, 3.5.4, CON clave) (b) | 18,218 s |
| V25-passthrough (v24, 3.5.4, sin variable) (a) | 18,635 s |
| V25b-passthrough (v24, 3.5.4, CON clave) (b) | 17,850 s |
| V26-passthrough (v25, 3.5.4, sin variable) (a) | 18,617 s |
| V26b-passthrough (v25, 3.5.4, CON clave) (b) | 18,909 s |
| V27-passthrough (v26, 3.5.4, sin variable) (a) | 18,265 s |
| V27b-passthrough (v26, 3.5.4, CON clave) (b) | 18,870 s |
| V28-passthrough (v27, 3.5.4, sin variable) (a) | 18,346 s |
| V28b-passthrough (v27, 3.5.4, CON clave) (b) | 18,460 s |
| V29-passthrough (v28, 3.5.4, sin variable) (a) | 18,893 s |
| V29b-passthrough (v28, 3.5.4, CON clave) (b) | 18,576 s |
| **V30-passthrough (v29, 3.5.4, sin variable) (a)** | **17,980 s** |
| **V30b-passthrough (v29, 3.5.4, CON clave) (b)** | **18,740 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29. La 2ª consulta no
  re-loguea (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15, V18, V19, V20, V21, V22, V23, V24, V25, V26, V27, V28 y V29.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos — SÍ (a y b); silencio ≥189 s — ESTABLECIDO EN AMBAS con DUR=195

- Proxy (a): 1 OPTIONS (204, 3,4 ms) + 1 POST → **200 en 175,7 ms** a
  las 18:03:31.560. Proxy (b): 1 OPTIONS (204, 2,3 ms) + 1 POST →
  **200 en 133,3 ms** a las 18:09:17.860. **Ningún otro POST en el
  resto de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar las filas
  de mis sondas chunked pre-sesión y, en (a), las del intento
  interrumpido, ver §1/§6): (a) id 4,
  18:03:31.562Z; (b) id 2, 18:09:17.861Z; `device_id 6ef83b0d…`
  (nuevo en v30, ver §3.12). `data`:
  `{"ok": true, "unlocked": true, "gate_enabled": false}`.
- **Medida del silencio (DUR=195):** ventana **195 s**. El silencio se mide de dos formas independientes:
  1. **Método principal (fin.txt − último POST, como v20/v21/v22/v23/v24/v25/v26/v27/v28/v29):**
     `fin.txt` tiene precisión de segundo, así que el valor real es
     un intervalo de 1 s: (a) último POST (clon) 18:03:31.564,
     fin 18:06:53 → **[201,436, 202,436] s**; (b) último POST
     18:09:17.863, fin 18:12:43 → **[205,137, 206,137] s**. En
     **ambas pasadas el límite inferior queda por encima de 189 s:
     el literal ≥189 s queda ESTABLECIDO en (a) y en (b)**, con más
     de 12 s de margen. Con el ancla proxy — última respuesta
     18:03:31.736 / 18:09:17.993 — los intervalos son [201,264,
     202,264] / [205,007, 206,007] s; mismo veredicto. Desde la
     última petición (2º manifiesto): (a) [183,901, 184,901] s;
     (b) [187,167, 188,167] s.
  2. **Método secundario (última línea Chromium con timestamp):**
     se extrae el máximo timestamp `MMDD/HHMMSS.micro` del prefijo
     Chromium de `electron.log` (regex
     `^\[\d+:(\d{2})(\d{2})/(\d{2})(\d{2})(\d{2})\.(\d{3})`).
     Última línea: (a) 18:06:50.056, **198,492 s** después del último
     POST; (b) 18:12:39.815, **201,952 s** después del último POST.
     Es una **cota inferior de actividad del cliente** (el proceso
     seguía emitiendo líneas de log), no del silencio.
  3. **Invariante que SÍ se mantiene:** cero peticiones tras el último
     POST durante toda la ventana de observación de 195 s en ambas
     pasadas (proxy.ndjson 7 eventos y log del clon 5 líneas por
     sesión, sin nada después), Electron vivo en los 14 muestreos de
     cada pasada. **El comportamiento es idéntico a v29; lo que
     cambió es solo la versión del clon (v29, sin cambio de
     comportamiento).** El último POST cayó en +10,882 s (a) /
     +7,301 s (b) desde proxy_start, en el centro de la serie
     (v29: +9,163/+7,898 s; v28: +9,259/+8,862 s; v27: +9,930/+8,727 s; v26: +9,175/+7,457 s; v25: +8,855/+9,072 s; v24: +13,032/+7,770 s).
  4. **Aritmética del margen:** fin − proxy_start medido: [212,318,
     213,318] s (a) / [212,438, 213,438] s (b) con DUR=195, es decir fin ≈ proxy_start +
     DUR + ~17 s. El silencio por fin.txt es ≈ DUR + 17 −
     t_últimoPOST; con t_últimoPOST = 13,03 s (máximo observado en
     v24) DUR=195 seguiría cubriendo ≥189 s con ~10 s de margen.
     **DUR=195 queda como el valor de trabajo para v31.**
  5. Conclusión: DUR=195 cierra el literal en las dos pasadas por
     sexta versión consecutiva (v25, v26, v27, v28, v29, v30). No hay nada que parchear
     en `server.py`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 283,6 ms**; (b): 1 POST → **200 en
  381,9 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29 salvo
  `app_version` **3.5.4**; los payloads de (a) y (b) son **idénticos
  salvo el campo `at`** (verificado por comparación JSON):

```json
{"install_id": "6ef83b0d14c824014cd131b6396702e3", "app_version": "3.5.4",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T18:03:31.142Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T18:09:17.126Z`; resto byte-idéntico.)
`install_id` == `device_id` del `access/status` de la misma sesión
(ver §3.12). `bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 AutoBlur en frío: el cliente NO intenta nada — SÍ (a y b)

- **Cero intentos de B265–B268 en ambas pasadas**: `grep -ci
  "auto.blur|autoblur"` en `electron.log` = **0** en (a) y (b)
  (también 0 en el intento interrumpido);
  **0** líneas `/v1/auto-blur/*` en los logs del clon de ambas
  pasadas (ventana de sesión y log completo, salvo mis 6 sondas
  post-sesión en (b) — las 4 de `/v1/auto-blur/*` a las 18:13:21,
  tras el fin 18:12:43); 0 filas nuevas en BD atribuibles a AutoBlur.
  No hay línea `autoBlur` en el preload ni evento
  `status/alert/need-token` en frío.
- El comportamiento observado es exactamente el esperado por
  ENTRADA-v30 §1: sin `enabled`, el cliente no intenta B265. El
  valor por defecto de `enabled` en frío queda, por tanto, **apagado
  a efectos observables** (y en v21 §3.2 quedó cerrado por código:
  `t4.enabled: !1`).
- La rama 404 NestJS deliberada del clon **no se ejercita por el
  cliente** en esta sesión, pero se re-verificó por sonda directa
  (§3.9), incluidos B269 y C07, novedad v20.

### 3.5 Gap (a) 17,980 s / (b) 18,740 s: en rango — clasificación v19 CONFIRMADA, no se reabre

- Criterio de reapertura (decisión v24, `criterios-sesion-v24.md`):
  gap < 17,5 s. Aquí: gap (a) 17,980 s y (b) 18,740 s — ambos >
  17,5 s. **No se cumple el criterio de reapertura: la clasificación de v19 (timing de foco
  del cliente bajo Xvfb) queda confirmada.**
- El mínimo de la serie sigue siendo 17,539 s (v24a); el gap (a) de
  v30 (17,980 s) es el segundo más cercano al umbral de toda la
  serie (0,480 s por encima); el gap (b) queda 1,240 s por encima.
  Serie de 39 sesiones: 17,539–19,147 s. La vigilancia continúa en v31.
- La 1ª absoluta: +10,437 s (a) / **+6,531 s (b) — nuevo mínimo de la
  serie** (antes 6,83 s); la 2ª absoluta: +28,417 s (a) / +25,271 s
  (b) — la (b) queda 0,069 s por debajo del extremo inferior de la
  banda observada 25,34–30,00 s. Ninguno de los dos es el criterio
  de reapertura (solo el gap lo es); se anotan como observaciones de
  jitter de arranque, no como regresión.

### 3.6 `electron.log`: 94 líneas en ambas pasadas — referencia 3.5.4 confirmada

`electron.log`: **94 líneas en V30 (a), 94 en V30b (b), 94 en
V20/V20b/V21/V21b/V22/V22b/V23/V23b/V24/V24b/V25/V25b/V26/V26b/V27/V27b/V28/V28b/V29/V29b, 113 en V4/V10/V12/V15/V18/V19.**
(El `grep -c .` da 92 en ambas porque hay 2 líneas en blanco; en
V29 ocurre exactamente lo mismo: `wc -l` 94, `grep -c .` 92.)
Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v30/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset (a) vs (b): `diff` de las líneas ordenadas = 0 líneas.**
- **Diff ordenado vs V29/V29b: 8 líneas en cada pasada = 4 líneas de
  ruta** (`sesion-v30` vs `sesion-v29` en la ruta del binario, del
  `app.asar`, del `main.js` y del `.env.local`). Ninguna otra línea
  cambiada. (En v29 el diff vs V28 era el mismo: 4 líneas de ruta;
  el conteo `grep -c '^[<>]'` da 8 porque cada línea cambiada cuenta
  dos veces.)
- `proxy.ndjson`: **7 eventos en V30 (a), 7 en V30b (b), 7 en todas
  las sesiones anteriores**, misma secuencia (`proxy_start`,
  `ui-updates` req/resp 200, OPTIONS req/resp 204, `access/status`
  req/resp 200). Latencias: `ui-updates` **283,6 ms (a)** / 381,9 ms (b)
  (serie: V4 403,7 ms; V10 287,5 ms; V12 180,2 ms; V15 224,8 ms; V18
  250,6/302,8 ms; V19 232,7/291,8 ms; V20 283,4/248,1 ms; V21
  181,5/183,9 ms; V22 324,1/150,9 ms; V23 191,4/374,4 ms; V24
  298,3/302,5 ms; V25 659,2/202,2 ms; V26 180,1/193,3 ms; V27 252,3/200,5 ms; V28 185,1/277,8 ms; V29 325,0/336,0 ms — en rango, sin outlier nuevo),
  `access/status` 175,7 ms (a) / 133,3 ms (b) (serie 115,5–238,8 ms,
  en rango), OPTIONS 3,4 ms (a) / 2,3 ms (b) (serie 1,6–7,3 ms, en rango).

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
`music warmup skipped` presente en ambas (1 línea, como en V20/V21/V22/V23/V24/V25/V26/V27/V28/V29);
cero líneas `sentry` en ambas; 26 líneas `ERROR` en ambas (las mismas
de siempre: `ssl_client_socket_impl` handshake contra hosts reales
inalcanzables; multiset idéntico entre (a) y (b)). Cero POSTs extra,
cero `GET /health` de diagnóstico, cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado, cero 401
en ambas sesiones, cero peticiones al intake Sentry desde el cliente.

### 3.7 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -c "MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log`, `proxy.ndjson` y las líneas de sesión del log del
  clon de ambas pasadas (las 401 del log completo del clon son solo
  mis sondas previas: 3 en (a), 5 en (b)).
- El cliente envía su clave fallback embebida en cada petición `/v1/`
  y la puerta la acepta: en (a) por presencia, en (b) por igualdad
  exacta con `DEXTER_CLON_API_KEY` (clave 3.5.4 byte-idéntica a la
  3.5.3, sha256[:8] `933ad702`, §0.1).

### 3.8 Log del clon 1 línea por petición real — SÍ (a y b)

- Ventana de cada sesión: exactamente 5 líneas para 5 peticiones
  reales (2 manifiestos, ui-updates, OPTIONS, access/status), sin
  duplicados ni líneas `None`.
- Log completo (a): 18 líneas = 1 arranque + 12 sondas + 5 de sesión.
  Log completo (b):
  27 líneas = 2 líneas `[key]` + 1 arranque + 13 sondas + 5 de
  sesión + **6 sondas AutoBlur/B269/C07 post-sesión** (§3.9). En ambos casos, 1 línea por
  petición real.

### 3.9 Rama 404 NestJS de AutoBlur + B269 + C07 re-verificada por sonda directa (post-sesión, clon b con clave real)

Contra el clon v29 en 18087, con la clave 3.5.4 en memoria (mismo
método que §0.1; valor nunca impreso). `probes-autoblur-v30b.py`,
salida en `logs/probes-autoblur-v30b.txt`:

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| `GET /v1/auto-blur/status` | 404 NestJS | 91 | `939e19a6` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/start` | 404 NestJS | 99 | `49f86dea` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/end` | 404 NestJS | 97 | `99284e92` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 §3.9, byte-idéntico |
| `POST /v1/auto-blur/notice` | 404 NestJS | 92 | `49cc7f60` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29 §3.9, byte-idéntico |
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
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18/v19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29).
  El `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido por el clon
  v29) queda verificado en cable (§1) pero **no ejercitado por el
  cliente en Linux** — idéntico al real. Sin discrepancia.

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
  de sesión** — lo mismo que en v18/v19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29. En 3.5.4 el log ya no
  muestra el fallo de conexión Sentry (§3.6).

### 3.12 Seguimiento: el `device_id` / `install_id` CAMBIA a `6ef83b0d…` (primer cambio desde v24)

- En v30 el cliente usa `device_id` / `install_id` **`6ef83b0d…`**
  en ambas pasadas (completo `6ef83b0d14c824014cd131b6396702e3`),
  igual en (a) y en (b). Es el **primer cambio desde v24**: el
  `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a, v24b, v25a,
  v25b, v26a, v26b, v27a, v27b, v28a, v28b, v29a, v29b).
- **Evidencia de la correlación temporal:** el userData del intento
  interrumpido —creado a las 17:58:31, ANTES del reinicio del
  servicio— aún llevaba `81763e0a…` (verificado en
  `logs/V30-passthrough/userdata-prev/`, el userData previo guardado
  por la repetición). Los dos userData frescos creados DESPUÉS del
  reinicio (18:03:24 y 18:09:14) llevan `6ef83b0d…` en (a) y en (b).
  El cambio cae exactamente a uno y otro lado del reinicio de las
  ~18:01 UTC.
- **Dónde vive el id (nuevo en v30):** el valor se persiste en el
  Local Storage del renderer, clave `dexter.access.unlocked`,
  origen `http://127.0.0.1:17872`
  (`Partitions/moderai/Local Storage/leveldb/000003.log`). Cada
  userData fresco genera uno; el valor es determinista respecto al
  estado de la máquina (12 pasadas estables con userData borrado
  antes de cada una), no aleatorio por ejecución.
- **No es regresión del clon:** el clon no asigna ni valida ese id —
  el body de `access/status` es fijo (48 B, sin campo de id) y el
  clon acepta cualquier `device_id`; dentro de cada sesión
  `install_id` == `device_id`, y los payloads (a)/(b) son idénticos
  salvo `at` (§3.3). Es un observable del cliente, no del servidor.
- **Causa del cambio (v24): sigue NO VERIFICADA.** Pista nueva en
  v30: el cambio coincide con el reinicio del servicio/VM (nuevo
  `boot_id` / estado de máquina). No se atribuye a ningún cambio
  concreto: el `packed/` es byte-idéntico (asar md5 `a33e5397…`),
  el `app-update.yml` se trató igual que en v29, y el nombre del
  directorio de sesión cambió igual que entre v28 y v29 sin cambiar
  el id. Se deja registrado para el coordinador; con el nuevo id
  estable en las dos pasadas de v30, la vigilancia continúa en v31
  (¿se mantiene `6ef83b0d…` o vuelve a cambiar?).

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12, v15, v18, v19, v20, v21, v22, v23, v24, v25, v26, v27, v28 y v29

Ver §3.6: 94 líneas en ambas pasadas (referencia 3.5.4 desde V20);
multiset (a) vs (b) idéntico (diff 0); diff ordenado vs V29/V29b = 8
líneas en cada pasada, las 4 de ruta (`sesion-v30` vs `sesion-v29`).
`proxy.ndjson` 7 eventos en ambas, misma secuencia que siempre.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15/v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29, salvo lo indicado)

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
- **Silencio ≥189 s literal**: en v22 quedó cerrado con [189,26,
  190,26] s (a) / [190,55, 191,55] s (b); en v23 NO se confirmó
  ([188,14, 189,14] / [187,51, 188,51] s); en v24 solo en (b)
  ([189,919, 190,919] s); en v25 quedó ESTABLECIDO EN AMBAS
  ([204,192, 205,192] s (a) / [203,307, 204,307] s (b)) por fin.txt
  (§3.2); en v26 quedó ESTABLECIDO EN AMBAS por segunda vez
  consecutiva ([202,979, 203,979] s (a) / [204,684, 205,684] s (b));
  en v27 quedó ESTABLECIDO EN AMBAS por tercera vez
  consecutiva ([202,983, 203,983] s (a) / [203,420, 204,420] s (b));
  en v28 quedó ESTABLECIDO EN AMBAS por cuarta vez
  consecutiva ([203,728, 204,728] s (a) / [203,665, 204,665] s (b));
  en v29 quedó ESTABLECIDO EN AMBAS por quinta vez
  consecutiva ([203,587, 204,587] s (a) / [204,717, 205,717] s (b));
  **en v30 queda ESTABLECIDO EN AMBAS por sexta vez
  consecutiva** ([201,436, 202,436] s (a) / [205,137, 206,137] s (b)).
  El silencio total en ventana (cero peticiones, proceso vivo) se
  mantiene en ambas pasadas; DUR=195 queda como valor de trabajo
  para v31.
- **Causa del cambio de `device_id`/`install_id` en v24 y en v30**
  (§3.12): NO VERIFICADA (el nuevo id `6ef83b0d…` queda confirmado
  como estable en las dos pasadas de v30; la pista nueva es la
  coincidencia con el reinicio del servicio de las ~18:01 UTC).

## 6. Limpieza final (verificada 18:13–18:15 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18084, 18087
  libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `8cab002e4d83613495d06ec2a63dbd7b`
  (igual al inicio, al arrancar cada pasada y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v30-backup` limpio).
- `clon-sesion-v30.db`: 1 `sesion_acceso` (la del cliente (a),
  id 4, 18:03:31.562Z), 1 `evento_telemetria` (el `ui-updates` real),
  0 `eventos_telemetria`. `clon-sesion-v30b.db`: 1 `sesion_acceso`
  (la del cliente (b), id 2, 18:09:17.861Z), 1 `evento_telemetria`
  (el `ui-updates` real), 0 `eventos_telemetria`. Borradas antes de cada
  sesión: las filas de mis sondas chunked pre-sesión en cada DB y las
  filas `sentry` de mis sondas de intake; en (a) además las filas del
  intento interrumpido (1 + 1); conteo re-verificado en 0/1
  tras cada borrado. Las 6 sondas AutoBlur/B269/C07 post-sesión no
  persistieron nada (conteo re-verificado tras ellas).
- La clave real no quedó en ningún fichero de autoría propia: solo su
  longitud (14) y su sha256[:8] (`933ad702`) en
  `logs/clon-sesion-v30b.log`, en la salida de `probes-v30b.py` y en
  `logs/probes-autoblur-v30b.txt`; escaneo solo-en-memoria sobre
  `sesion-v30/` (ficheros fuera de `packed/`): **0 ficheros**
  contienen el valor; el único fichero que lo contiene es
  `packed/resources/app.asar` — copia literal del código del propio
  cliente donde Dexter mismo la embebe — y **0** en el informe, los
  scripts, los logs, las salidas de sondas o las BDs. Solo el nombre
  de la variable (`Y1` en 3.5.4) aparece en los scripts. No se usó
  ninguna herramienta que vuelque el asar en bruto (lección v22
  aplicada: solo `grep -c` y regex en memoria con salida de conteo/sha).
  Matiz de conteo (v30): `grep -c Y1` = 4 líneas (igual que v28/v29); un
  conteo por regex de ocurrencias da 5 porque una línea contiene
  `Y1` dos veces — el valor de referencia sigue siendo el `grep -c`.
- v1–v29 intactos: `sesion-v29/` sin ningún fichero modificado desde
  el inicio de v30 (comprobado con `find -newer ENTRADA-v30.md`, 0
  ficheros); no se tocó nada fuera de `sesion-v30/` salvo el
  `app-update.yml` temporal de la copia packed de v30, ya restaurado;
  el `packed/` de v3 no se tocó.
- Método: todo en primer plano de `muse.exec`; servidores con PID
  guardado y parados por PID exacto (1837 (a), 2774 (b)); **ningún
  `pkill -f` en los scripts de v30**; nada extraído ni verificado en
  /tmp (tmpfs 512 MB). Lección de espera (v29): los `process.poll`
  con timeout largo devuelven con ~190 s de retardo aparente; las
  esperas de sesión se hicieron con `exec` + `sleep`.

## 7. Propuestas para el clon

**Ningún parche a `server.py`.** No hay desviación de comportamiento
que parchear en ninguna de las dos pasadas. La puerta v29 se comporta
en integración exactamente como en el sondeo del coordinador (13/13
byte-idéntico en §1b, shas incluidos), el feed 3.5.4 no introduce
ningún comportamiento nuevo en el cliente Linux, el intake Sentry
responde `200 {}` byte-idéntico al real, el cliente 3.5.4 pasa en los
dos modos (presencia y validación exacta) sin cambiar un solo
observable del clon respecto a V29 — salvo el `electron.log` de 94
líneas, ya explicado en v20 como cambio del cliente, y los gaps en
rango con la clasificación v19 confirmada. AutoBlur en frío no se
intenta: nada que parchear; B265–B269 y C07 siguen bloqueados a la
espera de la sesión Clerk de javier.

Dos propuestas de **harness / criterio** (no de `server.py`), para que
las decida el coordinador — **NO aplicadas**:

1. **Mantener DUR=195 en las sesiones v31.** Motivo (§3.2): con
   DUR=195 el silencio por fin.txt es ≈ DUR + 17 − t_últimoPOST y el
   literal ≥189 s se estableció en ambas pasadas con >12 s de margen;
   incluso con el peor jitter observado (último POST en +13,03 s,
   v24a) seguiría cubierto con ~10 s de margen. No hace falta subir
   a 196.
2. **Vigilar el gap en v31** (aviso, no acción): el mínimo de la serie
   sigue siendo 17,539 s (v24a), a 0,039 s del umbral, y el gap (a)
   de v30 (17,980 s) es el segundo más cercano al umbral (0,480 s).
   Si un gap vuelve a caer por debajo de 17,5 s, revisar el umbral o
   el temporizador antes de declarar regresión. **Vigilar también el
   `device_id`**: ¿se mantiene `6ef83b0d…` (3ª/4ª pasada) o cambia
   de nuevo?

```diff
# (sin diff: no se propone ningún cambio en server.py)
```

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v30/`)

- `informe-sesion-v30.md` (este archivo).
- `run-sesion-v30.sh`, `run-sesion-v30b.sh`, `start-clon-v30.sh`,
  `start-clon-v30b.sh`, `arranca-clon-v30b.py`, `probes-v30.sh`,
  `probes-v30b.py`, `probes-autoblur-v30b.py`, `normaliza-electron.py`,
  `app-update.yml.v30-backup`.
- `packed/` — runtime Electron 30.5.1 + `app.asar` 3.5.4 (md5
  `a33e5397…`, copia de v29) + `app.asar.unpacked`.
- `clon-sesion-v30.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v30b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v30.log` — log del clon (a): 18 líneas
  (arranque + 12 sondas + 5 de sesión).
- `logs/clon-sesion-v30b.log` — log del clon (b): 27 líneas
  (2 líneas `[key]` + arranque + 13 sondas + 5 de sesión + 6 sondas AutoBlur/B269/C07 post-sesión).
- `logs/clon-sesion-v30-int1.log` — log del clon del intento
  interrumpido (arranque + 12 sondas + 5 de sesión parcial).
- `logs/probes-v30.txt` — salida completa de las 12 sondas previas (a)
  (segunda ejecución; la primera quedó sobrescrita con los mismos valores).
- `logs/probes-v30b.txt` — salida completa de las 13 sondas previas (b),
  shas incluidos.
- `logs/probes-autoblur-v30b.txt` — salida de las 6 sondas
  AutoBlur/B269/C07 post-sesión (b), shas incluidos.
- `logs/tmp-manifest.json`, `logs/tmp-latest.yml` — cuerpos de sonda
  (manifiesto 65.621 B, `latest.yml` 3.5.4 357 B).
- `logs/V30-passthrough/` — `electron.log` (94 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V30b-passthrough/` — idem para la pasada (b).
- `logs/V30-passthrough-int1/` — intento interrumpido por el reinicio
  del servicio: `electron.log` (95 líneas), `proxy.ndjson` (7
  eventos), `run.log` (hasta t+145 s), `userdata-prev/` (aún con
  `81763e0a…`), sin `fin.txt`.
- `logs/electron-V30-norm.txt`, `logs/electron-V30-sorted.txt`,
  `logs/electron-V30b-norm.txt`, `logs/electron-V30b-sorted.txt`
  (diff ordenado (a) vs (b) = 0 líneas; vs V29/V29b = 8 líneas
  en cada pasada, solo las 4 de ruta).
