# Sesión v37 del clon Dexter — cliente packed 3.5.4 contra el clon v36 (feed `.../prod`, AutoBlur en frío, DUR=195)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v37/`.
Base: `informe-sesion-v36.md` entero, `informe-v36.md` §1,
`ENTRADA-v37.md` §1 (bloque 1), `criterios-sesion-v24.md`.

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py`.** El cliente packed **3.5.4** (el mismo
construido en v20: `packed/` copiado de `sesion-v36`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B) contra el clon v36 (feed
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
  v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 — variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
  `933ad702`, §0.1; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio en toda la
  ventana.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4); log del clon
exactamente 1 línea por petición real; cero peticiones nuevas,
cero `GET /latest.yml`, cero `GET /health` en ventana de sesión.
**No se propone ningún parche a `server.py` desde este bloque.**
`server.py` intacto, md5
`4dfd40586e44a0f308c3f4942b121e27` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 (`939e19a6`, `49f86dea`, `99284e92`,
`49cc7f60`). B269 `POST /v1/billing/blur-hours` → 404 NestJS 94 B
sha `00c4992f`; C07 `GET /v1/commerce/products` → 404 NestJS 92 B
sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,623 s, gap (b)
**18,334 s** — ambos > 17,5 s, y el mínimo de la serie sigue siendo 17,539 s (v24a).
La 2ª consulta absoluta cae en +27,020 s
(a) / +27,069 s (b) (ver §3.5: ambas dentro de la banda 25,34–30,00 s).
Criterio aplicado: el gap es el criterio principal y único
(decisión v24, `criterios-sesion-v24.md`).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [204,201, 205,201] s** y
**(b) [202,864, 203,864] s** — ambos por encima de 189 s con más
de 13 s de margen. Decimotercera versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14 muestreos) se
mantiene. Novedad de harness: ninguna (DUR=195 mantenido, propuesta de
v36 §1 aplicada por decimotercera vez).

**Observación de seguimiento (§3.12): el `device_id` / `install_id`
se MANTIENE en `27af5841…`** en ambas pasadas — 5ª/6ª pasada
consecutiva con el nuevo valor establecido en v35 (primer cambio
desde v30). Causa del cambio de v35 sigue NO VERIFICADA (ver §3.12).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación
v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 del coordinador (shas incluidos, §1b).
Sondas (a): 12/12 con los valores de v36.

## 0. Montaje

- **Packed** `sesion-v37/packed/` (318 MB): copia de
  `sesion-v36/packed/` (binario `Dexter` Electron 30.5.1 + asar 3.5.4
  md5 `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B). `sesion-v36/`
  NO se tocó (0 ficheros modificados desde el inicio de v37; ver §6).
- **Clon v36** en **18087**, `server.py` md5 `4dfd4058…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v36`, router 305/305. DBs propias por pasada:
  `clon-sesion-v37.db` (a) y `clon-sesion-v37b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar) y el **proxy queda en 18084** porque el asar
  3.5.4 lleva esa base fijada en código; el proxy apunta al clon en
  18087 (`--upstream-port 18087`). Xvfb :99 reutilizado (libre).
  Ningún choque en ninguna pasada.
- **Ventana 195 s (mantenido de v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36):** `DUR=195` en ambos
  `run-sesion-v37*.sh` (propuesta de v36 §1, aplicada por ENTRADA-v37
  §1). Con DUR=195 el bucle de muestreo llega a t+205 (14 muestreos);
  fin − proxy_start medido [213,154, 214,154] s (a) / [213,138, 214,138] s (b).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_c9b20cd17f84` y `proc_9ba451432458`), sin `nohup … &`;
  parado al final **por PID exacto** (11282 (a), 12260 (b)) — sin
  `pkill -f` en ningún script de v37. Lección v33 (sondas): el PID
  guardado puede ser el del subshell; en (a) y (b) el PID real del
  python se verificó con `ss -ltnp` (11282 / 12260, proceso `python3`
  directo, sin subshell esta vez).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V37-passthrough/userdata-prev/` y `logs/V37b-passthrough/userdata-prev/`).
- **`run-sesion-v37.sh` / `run-sesion-v37b.sh` hacen `cd` a `sesion-v37`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v37/`. `NOMBRE="V37-passthrough"` /
  `"V37b-passthrough"`, directorios de logs `logs/V37-passthrough/` y
  `logs/V37b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v37-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31/v32/v33/v34/v35/v36 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v36`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v37.
- **Pasada (b), lanzador**: `arranca-clon-v37b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 (ver §0.1),
  imprime solo su longitud (14) y su sha256[:8] (`933ad702`, solo
  prefijo) y la pone en `os.environ["DEXTER_CLON_API_KEY"]` antes de
  ejecutar `server.py` en el mismo proceso. La clave no aparece en
  ningún fichero, informe ni log (verificado por escaneo solo-en-memoria,
  ver §6; el único fichero que la contiene en `sesion-v37/` es
  `packed/resources/app.asar`, copia literal del código del propio
  cliente — ver §6).
- **Lección de espera (harness, v29):** `process.poll` con timeout
  largo devuelve con ~190 s de retardo aparente mientras la sesión
  avanza solo 15 s por tick — los `exec` cortos son inmediatos
  (8–17 ms). Las esperas de sesión se hicieron con `exec` + `sleep`
  (120 s + 100 s / 70 s), no con polls.

### 0.1 La variable de la clave en 3.5.4 es `Y1` — re-localizada y verificada por sha

`get_api_key()` del sondeo (`sondeo-backend/sondeo.py`) es específico
de 3.5.3 (variable `e1`). En 3.5.4 la extracción se hizo con el regex
`\bY1\s*=\s*"([^"]{8,64})"` sobre el segmento de 2.000 caracteres junto
a `-----BEGIN PUBLIC KEY-----` del `main.js` 3.5.4 (en
`cliente-354/exe-asar/dist-electron/main.js`), en
`arranca-clon-v37b.py`, en `probes-v37b.py`, en
`probes-autoblur-v37b.py` y en una comprobación previa independiente:
**1 única ocurrencia** de `Y1=` en el segmento, sha256[:8] `933ad702`,
longitud 14, **byte-idéntico** al valor de la 3.5.3; **0** ocurrencias
de `e1=` en el segmento (la variable 3.5.3 ya no existe ahí).
`grep -c Y1` sobre el `main.js` entero = 4 (solo conteo, sin volcar
contenido — lección v22; un conteo por regex de ocurrencias da 5
porque una línea contiene `Y1` dos veces — el valor de referencia es
el `grep -c` = 4, igual que en v28/v29/v30/v31/v32/v33/v34/v35/v36). Sin incidencias.

### 0.2 Sin incidencia de harness en v37 (lección v31/v32/v33/v34/v35/v36 aplicada)

Como en v36, en v37 el cambio de `app-update.yml` a
`.../prod` se hizo **inmediatamente después de copiar `packed/`**,
antes de arrancar el clon y antes de la primera sonda: la pasada (a)
fue válida al primer intento (canal `prod`, `reason: 'main_mismatch'`,
gap 18,623 s). No hubo intento con `/updater` que preservar ni
repetición. Matiz cosmético: los scripts copiados de v36 por `sed`
conservaban el texto `clon v35` en las líneas `say` de los
`run-sesion-v37*.sh` y `Clon v35 propio` en `start-clon-v37*.sh` /
`arranca-clon-v37b.py` / `probes-v37*.sh` (el clon es v36); corregido a
`clon v36` / `Clon v36 propio` ANTES de las sesiones para que la copia
a v38 herede el texto correcto. Los `run.log` ya escritos llevan el
texto correcto. Sin efecto en los resultados. (En v36 la corrección se
hizo antes de las sesiones; en v37 igual.)
Sin incidencia de `normaliza-electron.py` en v37 (redirección `>`
aplicada desde el principio, lección v35).
Matiz de harness (sin efecto): el `cp -a` de `packed/` devolvió
errores de preservación de ownership (`Operation not permitted`) por
el sandbox, pero la copia quedó completa (asar md5 `a33e5397…`
idéntico al de v36); los scripts se copiaron después por separado.
Matiz de comparación (sin efecto en los resultados): el diff directo
de los `electron-*-sorted.txt` de v37 contra los de v36 daba 142
líneas porque los ficheros de v36 se ordenaron con otra locale; con
`LC_ALL=C sort` en ambos lados el multiset difiere solo en las 4
líneas de ruta (§3.6). Lección v37: ordenar siempre con `LC_ALL=C`
al comparar multisets entre versiones.

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 21:07:25 UTC

`probes-v37.sh` (copia de v36 por `sed`, puertos 18087). Salida en
`logs/probes-v37.txt`. `Content-Length` en orden: 38, 38,
72, 65621, 31, 357, 1167, 25, 92, 48, 2, 38; status en orden: 401,
401, 404, 200, 400, 200, 400, 400, 404, 200, 200, 401 — los 12 valores
de v36.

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

### 1b. Pasada (b), con clave real en entorno — 21:13:14 UTC

`probes-v37b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero; regex `Y1`, §0.1).
Salida en `logs/probes-v37b.txt`. **13/13 byte-idénticas a la
verificación v18/v19/v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 del coordinador**
(informe-v36 §1b, shas incluidos):

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| 0a. `GET /` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0b. `GET /v1/me` SIN clave | 401 `MISSING_API_KEY` | 38 | `d0161c4b` | = real |
| 0c. `GET /` CON clave inválida | 401 `INVALID_API_KEY` | 38 | `cdf0999b` | = real; rama INVALID activa |
| 0d. `GET /` CON clave real | 404 NestJS | 72 | `91d4e3c2` | = real (W07c) |
| 0e. `GET /v1/me` CON clave real | 200 | 24 | `eb034864` | `{"ok":false,"user":null}`; RL 600/599/60 |
| 1. `GET /prod/renderer/manifest.json` | 200 | 65.621 | `8015aa08` | md5 `236079a2…` verificado aparte |
| 2. `POST /v1/access/status` cuerpo inválido | 400 | 31 | `f60254ae` | RL 600/599/60 |
| 3. `GET /prod/latest.yml` | 200 | 357 | `dcee3111` | **3.5.4** |
| 4. `POST /v1/desktop/ui-updates` `{}` | 400 `VALIDATION_FAILED` | 1.167 | `ce6c11c5` | sin RL |
| 5. `OPTIONS /v1/access/status` sin `Origin` | 400 | 25 | `1fb253bc` | |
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

## 2. Sesiones — cronología (195 s cada una, feed `.../prod`)

Electron vivo en los 14 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 21:08:42–21:12:16 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 21:08:42.846 | 0,000 s | — |
| Electron spawn (pid 11669) | ~21:08:46 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **21:08:51.243** | +8,397 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| `POST ui-updates` → 200 | 21:08:51.285 (clon) | +8,439 s | clon 21:08:51.285; dur 176,1 ms (ver §3.6) |
| `POST access/status` → 200 | 21:08:51.799 (clon) | +8,953 s | dur 124,3 ms; OPTIONS 204 previo (4,6 ms) |
| **2ª consulta manifiesto** | **21:09:09.866** | +27,020 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| **Gap 1ª → 2ª** | | | **18,623 s** |
| Fin de sesión | 21:12:16 | +213,154 s | silencio desde 21:08:51.799 (**[204,201, 205,201] s** desde el último POST por fin.txt, §3.2; [185,134, 186,134] s desde la última petición) |

### Pasada (b) — 21:14:24–21:17:57 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 21:14:24.862 | 0,000 s | — |
| Electron spawn (pid 12584) | ~21:14:28 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **21:14:33.597** | +8,735 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| `POST ui-updates` → 200 | 21:14:33.645 (clon) | +8,783 s | clon 21:14:33.645; dur 222,4 ms |
| `POST access/status` → 200 | 21:14:34.136 (clon) | +9,274 s | dur 193,8 ms; OPTIONS 204 previo (2,0 ms) |
| **2ª consulta manifiesto** | **21:14:51.931** | +27,069 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B (log del clon) |
| **Gap 1ª → 2ª** | | | **18,334 s** |
| Fin de sesión | 21:17:57 | +213,138 s | silencio desde 21:14:34.136 (**[202,864, 203,864] s** desde el último POST por fin.txt, §3.2; [185,069, 186,069] s desde la última petición) |

### Serie completa (53 sesiones con patrón ×2)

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
| V30-passthrough (v29, 3.5.4, sin variable) (a) | 17,980 s |
| V30b-passthrough (v29, 3.5.4, CON clave) (b) | 18,740 s |
| V31-passthrough (v30, 3.5.4, sin variable) (a) | 18,853 s |
| V31b-passthrough (v30, 3.5.4, CON clave) (b) | 18,786 s |
| V32-passthrough (v31, 3.5.4, sin variable) (a) | 18,665 s |
| V32b-passthrough (v31, 3.5.4, CON clave) (b) | 17,627 s |
| V33-passthrough (v32, 3.5.4, sin variable) (a) | 18,891 s |
| V33b-passthrough (v32, 3.5.4, CON clave) (b) | 18,860 s |
| V34-passthrough (v33, 3.5.4, sin variable) (a) | 18,691 s |
| V34b-passthrough (v33, 3.5.4, CON clave) (b) | 18,716 s |
| V35-passthrough (v34, 3.5.4, sin variable) (a) | 18,738 s |
| V35b-passthrough (v34, 3.5.4, CON clave) (b) | 19,046 s |
| V36-passthrough (v35, 3.5.4, sin variable) (a) | 18,953 s |
| V36b-passthrough (v35, 3.5.4, CON clave) (b) | 18,755 s |
| **V37-passthrough (v36, 3.5.4, sin variable) (a)** | **18,623 s** |
| **V37b-passthrough (v36, 3.5.4, CON clave) (b)** | **18,334 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32/V33/V34/V35/V36. La 2ª consulta no
  re-loguea (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15, V18, V19, V20, V21, V22, V23, V24, V25, V26, V27, V28, V29, V30, V31, V32, V33, V34, V35 y V36.
- Matiz de harness (§0.2): las consultas al manifiesto NO pasan por
  el proxy (0 líneas `manifest` en `proxy.ndjson` en v37 **y en
  v36/v35/v34**); van directas al clon y sus tiempos se toman del log del
  clon, como en v36. Comportamiento establecido, no un cambio.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos — SÍ (a y b); silencio ≥189 s — ESTABLECIDO EN AMBAS con DUR=195

- Proxy (a): 1 OPTIONS (204, 4,6 ms) + 1 POST → **200 en 124,3 ms** a
  las 21:08:51.799. Proxy (b): 1 OPTIONS (204, 2,0 ms) + 1 POST →
  **200 en 193,8 ms** a las 21:14:34.136. **Ningún otro POST en el
  resto de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar las filas
  de mis sondas chunked pre-sesión, ver §1/§6): (a) id 2,
  2026-12-06T21:08:51.798Z; (b) id 2, 2026-12-06T21:14:34.135Z; `device_id 27af5841…`
  (se mantiene, ver §3.12). `data`:
  `{"ok": true, "unlocked": true, "gate_enabled": false}`.
- **Medida del silencio (DUR=195):** ventana **195 s**. El silencio se mide de dos formas independientes:
  1. **Método principal (fin.txt − último POST, como v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36):**
     `fin.txt` tiene precisión de segundo, así que el valor real es
     un intervalo de 1 s: (a) último POST (clon) 21:08:51.799,
     fin 21:12:16 → **[204,201, 205,201] s**; (b) último POST
     21:14:34.136, fin 21:17:57 → **[202,864, 203,864] s**. En
     **ambas pasadas el límite inferior queda por encima de 189 s:
     el literal ≥189 s queda ESTABLECIDO en (a) y en (b)**, con más
     de 13 s de margen. Con el ancla proxy — última respuesta
     21:08:51.919 / 21:14:34.327 — los intervalos coinciden (el proxy
     registra la respuesta en el mismo instante); mismo veredicto.
     Desde la última petición (2º manifiesto): (a) [185,134, 186,134] s;
     (b) [185,069, 186,069] s.
  2. **Método secundario (última línea Chromium con timestamp):**
     se extrae el máximo timestamp `MMDD/HHMMSS.micro` del prefijo
     Chromium de `electron.log` (regex
     `^\[\d+:(\d{2})(\d{2})/(\d{2})(\d{2})(\d{2})\.(\d{3})`).
     Última línea: (a) 21:12:12.478, **200,679 s** después del último
     POST; (b) 21:17:53.876, **199,740 s** después del último POST.
     Es una **cota inferior de actividad del cliente** (el proceso
     seguía emitiendo líneas de log), no del silencio.
  3. **Invariante que SÍ se mantiene:** cero peticiones tras el último
     POST durante toda la ventana de observación de 195 s en ambas
     pasadas (proxy.ndjson 7 eventos y log del clon 5 líneas por
     sesión, sin nada después), Electron vivo en los 14 muestreos de
     cada pasada. **El comportamiento es idéntico a v36; lo que
     cambió es solo la versión del clon (v36, sin cambio de
     comportamiento).** El último POST cayó en +8,953 s (a) /
     +9,274 s (b) desde proxy_start, en el centro de la serie
     (v36: +9,389/+7,995 s; v35: +9,803/+7,173 s; v34: +8,406/+8,853 s; v33: +9,177/+9,027 s; v32: +9,366/+9,538 s; v31: +7,403/+8,504 s; v30: +10,882/+7,301 s; v29: +9,163/+7,898 s; v28: +9,259/+8,862 s; v27: +9,930/+8,727 s; v26: +9,175/+7,457 s; v25: +8,855/+9,072 s; v24: +13,032/+7,770 s).
  4. **Aritmética del margen:** fin − proxy_start medido: [213,154,
     214,154] s (a) / [213,138, 214,138] s (b) con DUR=195, es decir fin ≈ proxy_start +
     DUR + ~18,4 s. El silencio por fin.txt es ≈ DUR + 18,4 −
     t_últimoPOST; con t_últimoPOST = 13,03 s (máximo observado en
     v24) DUR=195 seguiría cubriendo ≥189 s con ~10 s de margen.
     **DUR=195 queda como el valor de trabajo para v38.**
  5. Conclusión: DUR=195 cierra el literal en las dos pasadas por
     decimotercera versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37). No hay nada que parchear
     en `server.py` desde este bloque.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 176,1 ms**; (b): 1 POST → **200 en
  222,4 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32/V33/V34/V35/V36 salvo
  `app_version` **3.5.4**; los payloads de (a) y (b) son **idénticos
  salvo el campo `at`** (verificado por comparación JSON):

```json
{"install_id": "27af5841…", "app_version": "3.5.4",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T21:08:51.247Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T21:14:33.617Z`; resto byte-idéntico.)
`install_id` == `device_id` del `access/status` de la misma sesión
(ver §3.12). `bytes` 52.408.703 coincide con la descarga OTA.

### 3.4 AutoBlur en frío: el cliente NO intenta nada — SÍ (a y b)

- **Cero intentos de B265–B268 en ambas pasadas**: `grep -ci
  "auto.blur|autoblur"` en `electron.log` = **0** en (a) y (b);
  **0** líneas `/v1/auto-blur/*` en los logs del clon de ambas
  pasadas (ventana de sesión y log completo, salvo mis 6 sondas
  post-sesión en (b) — las 4 de `/v1/auto-blur/*` a las 21:18:21,
  tras el fin 21:17:57); 0 filas nuevas en BD atribuibles a AutoBlur.
  No hay línea `autoBlur` en el preload ni evento
  `status/alert/need-token` en frío.
- El comportamiento observado es exactamente el esperado por
  ENTRADA-v37 §1: sin `enabled`, el cliente no intenta B265. El
  valor por defecto de `enabled` en frío queda, por tanto, **apagado
  a efectos observables** (y en v21 §3.2 quedó cerrado por código:
  `t4.enabled: !1`).
- La rama 404 NestJS deliberada del clon **no se ejercita por el
  cliente** en esta sesión, pero se re-verificó por sonda directa
  (§3.9), incluidos B269 y C07, novedad v20.

### 3.5 Gap (a) 18,623 s / (b) 18,334 s: en rango — clasificación v19 CONFIRMADA, no se reabre

- Criterio de reapertura (decisión v24, `criterios-sesion-v24.md`):
  gap < 17,5 s. Aquí: gap (a) 18,623 s y (b) 18,334 s — ambos >
  17,5 s. **No se cumple el criterio de reapertura: la clasificación de v19 (timing de foco
  del cliente bajo Xvfb) queda confirmada.**
- El mínimo sigue siendo 17,539 s (v24a), a 0,039 s. Serie de 53 sesiones: 17,539–19,147 s. La vigilancia
  continúa en v38: si un gap cae por debajo de 17,5 s se reabre la
  clasificación v19.
- La 1ª absoluta: +8,397 s (a) / +8,735 s (b); la 2ª absoluta:
  +27,020 s (a) / +27,069 s (b) — ambas dentro de la banda observada
  25,34–30,00 s. Ninguna es el criterio de reapertura (solo el gap
  lo es); se anotan como observaciones, no como regresión.

### 3.6 `electron.log`: 94 líneas en ambas pasadas — referencia 3.5.4 confirmada

`electron.log`: **94 líneas en V37 (a), 94 en V37b (b), 94 en
V20/V20b/V21/V21b/V22/V22b/V23/V23b/V24/V24b/V25/V25b/V26/V26b/V27/V27b/V28/V28b/V29/V29b/V30/V30b/V31/V31b/V32/V32b/V33/V33b/V34/V34b/V35/V35b/V36/V36b, 113 en V4/V10/V12/V15/V18/V19.**
(El `grep -c .` da 92 en ambas porque hay 2 líneas en blanco; en
V36 ocurre exactamente lo mismo: `wc -l` 94, `grep -c .` 92.)
Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v37`, con redirección `>` desde
el principio — lección v35); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset (a) vs (b): `diff` de las líneas ordenadas = 0 líneas.**
- **Diff ordenado vs V36/V36b (con `LC_ALL=C sort` en ambos lados — lección v37, §0.2): 4 líneas en (a) / 4 líneas en (b)** — solo
  las 4 líneas de ruta (`sesion-v37` vs `sesion-v36` en la ruta del binario, del
  `app.asar`, del `main.js` y del `.env.local`). Ninguna otra línea
  cambiada. (El diff sin ordenar de (a) vs (b) muestra solo
  reordenación de la misma línea `Proxy authentication parameters
  ignored`, dependiente del timing; el multiset es 0.)
- `proxy.ndjson`: **7 eventos en V37 (a), 7 en V37b (b), 7 en todas
  las sesiones anteriores**, misma secuencia (`proxy_start`,
  `ui-updates` req/resp 200, OPTIONS req/resp 204, `access/status`
  req/resp 200). Latencias: `ui-updates` **176,1 ms (a)** / 222,4 ms (b)
  (serie: V4 403,7 ms; V10 287,5 ms; V12 180,2 ms; V15 224,8 ms; V18
  250,6/302,8 ms; V19 232,7/291,8 ms; V20 283,4/248,1 ms; V21
  181,5/183,9 ms; V22 324,1/150,9 ms; V23 191,4/374,4 ms; V24
  298,3/302,5 ms; V25 659,2/202,2 ms; V26 180,1/193,3 ms; V27 252,3/200,5 ms; V28 185,1/277,8 ms; V29 325,0/336,0 ms; V30 283,6/381,9 ms; V31 212,1/174,4 ms; V32 302,4/236,2 ms; V33 171,5/191,9 ms; V34 247,7/215,6 ms; V35 216,7/238,2 ms; V36 209,5/355,6 ms — en rango, sin outlier nuevo),
  `access/status` 124,3 ms (a) / 193,8 ms (b) (serie 115,5–318,8 ms
  hasta v36: el máximo sigue siendo 318,9 ms de v32b; sin outlier
  nuevo), OPTIONS 4,6 ms (a) / 2,0 ms (b) (serie 1,6–27,0 ms
  hasta v36: el 27,0 ms de v36b sigue siendo el máximo de la serie
  para OPTIONS; no se repite en v37 — solo latencia de preflight,
  sin efecto en el comportamiento).

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
`music warmup skipped` presente en ambas (1 línea, como en V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32/V33/V34/V35/V36);
cero líneas `sentry` en ambas; 26 líneas `ERROR` en ambas (las mismas
de siempre: `ssl_client_socket_impl` handshake contra hosts reales
inalcanzables; multiset idéntico entre (a) y (b)). Cero POSTs extra,
cero `GET /health` de diagnóstico, cero errores CORS (passthrough, sin
inyección), cero `[ota]` salvo el `main_mismatch` esperado, cero 401
en ambas sesiones, cero peticiones al intake Sentry desde el cliente.

### 3.7 Cero 401 de puerta en la sesión — SÍ (a y b)

- `grep -c "MISSING_API_KEY|INVALID_API_KEY"`: **0** en
  `electron.log`, `proxy.ndjson` y las líneas de sesión del log del
  clon de ambas pasadas (el log del clon no vuelca cuerpos; las
  peticiones de la ventana de sesión son solo las 5 de §2, ninguna
  401).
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

Contra el clon v36 en 18087, con la clave 3.5.4 en memoria (mismo
método que §0.1; valor nunca impreso). `probes-autoblur-v37b.py`,
salida en `logs/probes-autoblur-v37b.txt`:

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| `GET /v1/auto-blur/status` | 404 NestJS | 91 | `939e19a6` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/start` | 404 NestJS | 99 | `49f86dea` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/end` | 404 NestJS | 97 | `99284e92` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 §3.9, byte-idéntico |
| `POST /v1/auto-blur/notice` | 404 NestJS | 92 | `49cc7f60` | = v20/v21/v22/v23/v24/v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 §3.9, byte-idéntico |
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
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18/v19/V20/V21/V22/V23/V24/V25/V26/V27/V28/V29/V30/V31/V32/V33/V34/V35/V36).
  El `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido por el clon
  v36) queda verificado en cable (§1) pero **no ejercitado por el
  cliente en Linux** — idéntico al real. Sin discrepancia.

### 3.11 Intake Sentry `200 {}` — verificado en cable, no ejercitado por el cliente en sesión

- Sonda directa (§1a extra, §1b sonda 8): `POST
  /api/4512100240130048/envelope/` `{}` → **200, 2 B** (`{}`, sha
  `44136fa3` = sha del T02 real) en ambas pasadas; sin clave → 401
  (puerta cubre el intake). El cliente no emite ningún envelope
  durante la sesión (cero líneas `sentry` en `electron.log`, cero
  POSTs al intake en proxy/clon). Sin discrepancia.

### 3.12 `device_id` / `install_id` se MANTIENE en `27af5841…` — 5ª/6ª pasada consecutiva

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe; el valor completo solo vive en la DB y
  en el leveldb del userData); `install_id` del
  `ui-updates` de la misma sesión es el mismo valor.
  Verificado también en el leveldb del userData final de (a)
  (`logs/V37b-passthrough/userdata-prev/Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`;
  el leveldb final de (b) en `~/.config/Dexter` también contiene
  `27af5841`, NO `6ef83b0d`).
- Es la **5ª/6ª pasada consecutiva con el nuevo valor** (v35a, v35b,
  v36a, v36b, v37a, v37b): el cambio de v35 no revierte. **No es
  regresión del clon**: el clon v36 es byte-idéntico al de v36 (md5
  `4dfd4058…` verificado al arrancar cada pasada) y el cliente no
  recibió ningún cambio (mismo asar, mismo md5). **Causa del cambio
  de v35 sigue NO VERIFICADA** (ver `silencio-189-v37.md`). Vigilar
  en v38 si se mantiene `27af5841…` o cambia de nuevo.

## 4. Tiempos de arranque y limpieza

- Clon (a): arrancado 21:07:11 UTC (PID 11282), parado por PID exacto
  tras la sesión; clon (b): arrancado 21:12:50 UTC (PID 12260, vía
  `arranca-clon-v37b.py`), parado por PID exacto tras las sondas
  AutoBlur. Puertos 18084/18087 libres al terminar; ningún `pkill -f`.
- `app-update.yml` restaurado (diff limpio contra
  `app-update.yml.v37-backup`, que fija `.../updater`).
- `sesion-v36/` intacta (0 ficheros modificados desde el inicio de
  v37). `server.py` md5 intacto antes del parche v37
  (`4dfd40586e44a0f308c3f4942b121e27`).
- Nada en /tmp (salvo un fichero efímero de comparación `uniq -c`
  borrado de inmediato).

## 5. Parche propuesto desde este bloque

**Ninguno.** La sesión no encontró ninguna regresión ni discrepancia
nueva. (El parche v37 — VERSION v37, literales v37, `test_65` —
viene de los bloques 1 y 2 y del seguimiento del `device_id`; no
de este bloque.)

## 6. Verificado por el coordinador

- Informe presente; intervalos de silencio, gaps, shas de los 404 y
  `device_id` truncado presentes en el informe; `server.py` md5
  intacto antes del parche v37.
- Sondas (a) 12/12 y (b) 13/13 con los valores de v36; AutoBlur 6/6
  con los shas de v20–v36.
- `electron.log` 94 líneas en ambas; multiset (a) vs (b) 0 líneas; multiset
  vs V36/V36b idéntico salvo 4 líneas de ruta (con `LC_ALL=C sort`).
- Silencio ≥189 s establecido en ambas pasadas (decimotercera vez
  consecutiva); gaps 18,623/18,334 s (en rango, sin aviso); `device_id` se MANTIENE en `27af5841…` (5ª/6ª pasada con el nuevo valor).
- Ningún valor de secreto/token/key en ningún fichero ni informe de
  esta sesión (verificación con `grep -c` y `cut` parcial; el
  informe no contiene el valor de la clave; el único fichero que la
  contiene en `sesion-v37/` es `packed/resources/app.asar`, copia
  literal del código del propio cliente).
