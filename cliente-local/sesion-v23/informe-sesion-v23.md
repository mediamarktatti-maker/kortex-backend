# Sesión v23 del clon Dexter — cliente packed 3.5.4 contra el clon v22 (feed `.../prod`, AutoBlur en frío)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v23/`.
Base: `informe-sesion-v22.md` entero, `informe-v22.md` §1,
`ENTRADA-v23.md` §1 (bloque 1).

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, con UNA desviación de medida que se documenta y NO es del
clon.** El cliente packed **3.5.4** (el mismo construido en v20:
`packed/` copiado de `sesion-v22`, `app.asar` md5 `a33e5397…`
idéntico) contra el clon v22 (feed `.../prod`, **185 s**,
passthrough) reproduce el patrón conocido al completo en ambas
pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20/v21/v22
  — variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
  `933ad702`, §0.1; valor nunca impreso ni escrito): el cliente pasa
  la validación exacta y reproduce el patrón idéntico — manifiesto ×2,
  1 `ui-updates` 200, 1 `access/status` 200/48 B, silencio en toda la
  ventana.

En ninguna de las dos sesiones aparece ningún 401
`MISSING_API_KEY`/`INVALID_API_KEY`; `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4, no 113); log
del clon exactamente 1 línea por petición real; cero peticiones nuevas,
cero `GET /latest.yml`, cero `GET /health` en ventana de sesión.
**No se propone ningún parche a `server.py`.** `server.py` intacto, md5
`702690c5086d70ab1b58c30d699b57ac` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon, cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20/v21/v22.
B269 y C07 re-verificados igual (404 NestJS, 94 B sha `00c4992f` /
92 B sha `5f82b1bb`).

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a)
18,560 s, gap (b) 18,582 s — ambos > 17,5 s. La conjunción de
reapertura exige además la 2ª consulta fuera de su rango absoluto:
la 2ª absoluta cae fuera por arriba en ambas pasadas (+27,285 s /
+28,062 s frente a la serie 25,54–26,82 s), pero el gap está en rango,
así que **no se cumple la conjunción** (ver §3.5). Las absolutas son
nuevos máximos de la serie por jitter de arranque del cliente, no del
clon.

**DESVIACIÓN DE MEDIDA — el silencio ≥189 s NO queda confirmado en
v23 (ver §3.2).** Con la ventana de 185 s, el método fin.txt −
último POST da **(a) [188,14, 189,14] s** y **(b) [187,51, 188,51] s**:
el límite inferior queda por debajo de 189 s en ambas pasadas. NO es
un cambio de comportamiento del cliente ni del clon: en ambas pasadas
hubo **cero peticiones tras el último POST durante toda la ventana de
185 s** con Electron vivo en los 13 muestreos; lo que cambió es el
jitter de arranque — el último POST cayó 1,03 s (a) / 2,62 s (b) más
tarde que en v22, y eso recorta el margen del método fin.txt. La
segunda medida (última línea Chromium con timestamp) da 185,086 s (a)
/ 184,468 s (b) tras el último POST como cota inferior de actividad
del cliente. Propuesta (§7): subir DUR a 190 s en v24 para
restablecer el margen; **no se aplica aquí** (lo decide el
coordinador).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación
v18/v19/v20/v21/v22 del coordinador (shas incluidos, §1b). Sondas (a):
12/12 con los valores de v22.

## 0. Montaje

- **Packed** `sesion-v23/packed/` (318 MB): copia de
  `sesion-v22/packed/` (binario `Dexter` Electron 30.5.1 + asar 3.5.4
  md5 `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B). `sesion-v22/`
  NO se tocó (0 ficheros modificados; ver §6).
- **Clon v22** en **18087**, `server.py` md5 `702690c5…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v22`, router 305/305. DBs propias por pasada:
  `clon-sesion-v23.db` (a) y `clon-sesion-v23b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar; nada en escucha en 18083–18099) y el **proxy
  queda en 18084** porque el asar 3.5.4 lleva esa base fijada en
  código (7 ocurrencias de `127.0.0.1:18084` en `app.asar`,
  `main.js` + renderer); cambiarlo exigiría re-empaquetar el asar y
  cambiaría el md5 de referencia del `main.js` (`d1f5f4c9…`).
  18084 estaba libre (0 procesos de v22 al arrancar) y el proxy
  apunta al clon en 18087 (`--upstream-port 18087`). Xvfb :99
  reutilizado (libre). Ningún choque en ninguna pasada.
- **Ventana 185 s:** `DUR=185` en ambos `run-sesion-v23*.sh` (como
  v22). El resto del harness es idéntico a v22: 13 muestreos de vida
  (t+10 s + t+25…t+190 cada 15 s).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_b3483303a67e` y `proc_99dc4c6f6704`), sin `nohup … &`;
  parado al final **por PID exacto** (86405 (a), 87412 (b)) — sin
  `pkill -f` en ningún script de v23.
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V23-passthrough/userdata-prev/` y `logs/V23b-passthrough/userdata-prev/`).
- **`run-sesion-v23.sh` / `run-sesion-v23b.sh` hacen `cd` a `sesion-v23`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v23/`. `NOMBRE="V23-passthrough"` /
  `"V23b-passthrough"`, directorios de logs `logs/V23-passthrough/` y
  `logs/V23b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v23-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6).
- **Pasada (b), lanzador**: `arranca-clon-v23b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20/v21/v22 (ver §0.1),
  imprime solo su longitud (14) y su sha256[:8] (`933ad702`, solo
  prefijo) y la pone en `os.environ["DEXTER_CLON_API_KEY"]` antes de
  ejecutar `server.py` en el mismo proceso. La clave no aparece en
  ningún fichero, informe ni log (verificado por escaneo solo-en-memoria,
  ver §6; el único fichero que la contiene en `sesion-v23/` es
  `packed/resources/app.asar`, copia literal del código del propio
  cliente — ver §6).

### 0.1 La variable de la clave en 3.5.4 es `Y1` — re-localizada y verificada por sha

`get_api_key()` del sondeo (`sondeo-backend/sondeo.py`) es específico
de 3.5.3 (variable `e1`). En 3.5.4 la extracción se hizo con el regex
`\bY1\s*=\s*"([^"]{8,64})"` sobre el segmento de 2.000 caracteres junto
a `-----BEGIN PUBLIC KEY-----` del `main.js` 3.5.4, en
`arranca-clon-v23b.py`, en `probes-v23b.py`, en
`probes-autoblur-v23b.py` y en una comprobación previa independiente:
**1 única ocurrencia** de `Y1=` en el segmento, sha256[:8] `933ad702`,
longitud 14, **byte-idéntico** al valor de la 3.5.3; **0** ocurrencias
de `e1=` en el segmento (la variable 3.5.3 ya no existe ahí).
`grep -c Y1` sobre el `main.js` entero = 4 (solo conteo, sin volcar
contenido — lección v22). Sin incidencias.

## 1. Sondas previas a las sesiones

### 1a. Pasada (a), sin variable en entorno — 15:42:50 UTC

`probes-v23.sh` (copia de v22 por `sed`, puertos 18087). Salida en
`logs/probes-v23.txt`. Una sola ejecución completa (12 sondas). Una
comprobación mía previa (`GET /health`, 200, sin clave) queda fuera de
las sondas y se contabiliza aparte en el log del clon.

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

### 1b. Pasada (b), con clave real en entorno — 15:48:22 UTC

`probes-v23b.py` (Python/urllib + socket crudo para el chunked; clave
solo en memoria, nunca en argv ni en fichero; regex `Y1`, §0.1).
Salida en `logs/probes-v23b.txt`. **13/13 byte-idénticas a la
verificación v18/v19/v20/v21/v22 del coordinador** (informe-v22 §1b,
shas incluidos):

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

## 2. Sesiones — cronología (185 s cada una, feed `.../prod`)

Electron vivo en los 13 muestreos de cada pasada; fin limpio (exit 0).
Proxy: 7 eventos en ambas. Clon: 5 líneas en la ventana de cada sesión.

### Pasada (a) — 15:43:57–15:47:15 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 15:43:57.513 | 0,000 s | — |
| Electron spawn (pid 86827) | ~15:44:01 | ~+3,5 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **15:44:06.238** | +8,725 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 15:44:06.310 (proxy) | +8,797 s | **+72 ms** tras el 1er manifiesto (proxy req); clon 15:44:06.315; dur 191,4 ms |
| `POST access/status` → 200 | 15:44:06.860 (proxy) | +9,347 s | dur 161,6 ms; OPTIONS 204 previo (1,9 ms) |
| **2ª consulta manifiesto** | **15:44:24.798** | +27,285 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,560 s** |
| Fin de sesión | 15:47:15 | +197,5 s | silencio desde 15:44:06.863 (**[188,14, 189,14] s** desde el último POST por fin.txt, §3.2; 170,2–171,2 s desde la última petición) |

### Pasada (b) — 15:49:27–15:52:45 UTC

| Evento | Hora UTC (ms) | Desde proxy_start | Observación |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 15:49:27.404 | 0,000 s | — |
| Electron spawn (pid 87673) | ~15:49:31 | ~+3,6 s | precisión de segundo en `run.log` |
| **1ª consulta manifiesto** | **15:49:36.884** | +9,480 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| `POST ui-updates` → 200 | 15:49:36.912 (proxy) | +9,509 s | **+28 ms** tras el 1er manifiesto (proxy req); clon 15:49:36.917; dur 374,4 ms |
| `POST access/status` → 200 | 15:49:37.491 (proxy) | +10,087 s | dur 238,8 ms; OPTIONS 204 previo (2,1 ms) |
| **2ª consulta manifiesto** | **15:49:55.466** | +28,062 s | `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| **Gap 1ª → 2ª** | | | **18,582 s** |
| Fin de sesión | 15:52:45 | +197,6 s | silencio desde 15:49:37.493 (**[187,51, 188,51] s** desde el último POST por fin.txt, §3.2; 169,5–170,5 s desde la última petición) |

### Serie completa (25 sesiones con patrón ×2)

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
| **V23-passthrough (v22, 3.5.4, sin variable) (a)** | **18,560 s** |
| **V23b-passthrough (v22, 3.5.4, CON clave) (b)** | **18,582 s** |

## 3. Verificaciones pedidas (una por una, ambas pasadas)

### 3.1 Manifiesto OTA ×2 + `main_mismatch` idéntico al real — SÍ (a y b)

- 2 consultas por pasada, ambas `GET /prod/renderer/manifest.json` →
  200, 65.621 B (md5 `236079a2…` = sobre real; sha `8015aa08…`).
- `electron.log`, única línea `[ota]` en cada pasada:
  `[ota] UI update doesn't fit this app { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a
  P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22. La 2ª consulta no re-loguea
  (dedup por `release.id:event`, v4 §2).
- `renderer-ota/state.json` final (tras cada pasada):
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — idéntico a V4, V10, V12, V15, V18, V19, V20, V21 y V22.

### 3.2 `POST /v1/access/status` → 200, 48 B exactos — SÍ (a y b); silencio ≥189 s — NO CONFIRMADO en v23 (desviación de medida)

- Proxy (a): 1 OPTIONS (204, 1,9 ms) + 1 POST → **200 en 161,6 ms** a
  las 15:44:06.860. Proxy (b): 1 OPTIONS (204, 2,1 ms) + 1 POST →
  **200 en 238,8 ms** a las 15:49:37.491. **Ningún otro POST en el
  resto de cada pasada.**
- Cuerpo en cable verificado por sonda directa con el mismo
  `device_id` de la sesión y la misma ruta (sonda chunked pre-sesión,
  §1): `{"ok":true,"unlocked":true,"gate_enabled":false}` (48 B exactos)
  en ambas pasadas; en (b) además con la clave real en la cabecera
  (sha `a57ba66f`).
- Fila `sesion_acceso` del cliente en cada DB (tras borrar las filas
  de mis sondas chunked pre-sesión, ver §1/§6): (a) id 2,
  15:44:06.862Z; (b) id 2, 15:49:37.492Z; `device_id 07d4b22b…`,
  mismo id estable que P2b–R5/V4/V10/V12/V15/V18/V19/V20/V21/V22.
  `data`: `{"ok": true, "unlocked": true, "gate_enabled": false}`.
- **Medida del silencio (desviación respecto a v22):** ventana
  **185 s** (`DUR=185`, como v22). El silencio se mide de dos formas
  independientes:
  1. **Método principal (fin.txt − último POST, como v20/v21/v22):**
     `fin.txt` tiene precisión de segundo, así que el valor real es
     un intervalo de 1 s: (a) último POST (clon) 15:44:06.863,
     fin 15:47:15 → **[188,137, 189,137] s**; (b) último POST
     15:49:37.493, fin 15:52:45 → **[187,507, 188,507] s**. En ambas
     pasadas **el límite inferior queda por debajo de 189 s: el
     literal ≥189 s NO queda establecido en v23** (en v22 era
     [189,26, 190,26] (a) / [190,55, 191,55] (b)). Con el ancla proxy
     — última respuesta 15:44:07.022 / 15:49:37.729 — los intervalos
     son [187,978, 188,978] / [187,271, 188,271] s; mismo veredicto.
     Desde la última petición (2º manifiesto): (a) [170,202, 171,202] s;
     (b) [169,534, 170,534] s.
  2. **Método secundario (última línea Chromium con timestamp):**
     se extrae el máximo timestamp `MMDD/HHMMSS.micro` del prefijo
     Chromium de `electron.log` (regex
     `^\[\d+:(\d{2})(\d{2})/(\d{2})(\d{2})(\d{2})\.(\d{3})`).
     Última línea: (a) 15:47:11.949, **185,086 s** después del último
     POST; (b) 15:52:41.961, **184,468 s** después del último POST.
     Es una **cota inferior de actividad del cliente** (el proceso
     seguía emitiendo líneas de log), no del silencio.
  3. **Invariante que SÍ se mantiene:** cero peticiones tras el último
     POST durante toda la ventana de observación de 185 s en ambas
     pasadas (proxy.ndjson 7 eventos y log del clon 5 líneas por
     sesión, sin nada después), Electron vivo en los 13 muestreos de
     cada pasada. **El comportamiento es idéntico a v22; lo que
     cambió es el jitter de arranque del cliente:** el último POST
     cayó en +9,347 s (a) / +10,089 s (b) desde proxy_start, frente
     a +8,313 s / +7,470 s en v22 (spawn→1ª consulta ~5,2 s (a) /
     ~5,9 s (b), frente a 3,8 s en V22b). Con DUR=185 el margen del
     método fin.txt es de apenas ~1 s sobre 189, así que un arranque
     lento lo rompe. **Propuesta (§7): DUR=190 en v24** para
     restablecer el margen (~5 s); no se aplica aquí.
  4. Conclusión honesta: el cierre "≥189 s" de v22 era correcto para
     v22, pero **depende del jitter de arranque y no es un invariante
     del clon**; en v23 el valor medido es 187,5–189,1 s por fin.txt
     con silencio total en ventana. No hay nada que parchear en
     `server.py`.

### 3.3 `POST /v1/desktop/ui-updates` con el body real → 200 — SÍ (a y b)

- Proxy (a): 1 POST → **200 en 191,4 ms**; (b): 1 POST → **200 en
  374,4 ms**. Solo uno por pasada (el 2º manifiesto no genera otro:
  dedup por `release.id:event`).
- Fila `evento_telemetria` id 1 en cada DB, body real completo
  (6 campos + evento `seen`/`main_mismatch`), idéntico en estructura
  al de P2/P2b/V4/V10/V12/V15/V18/V19/V20/V21/V22 salvo `app_version`
  **3.5.4**; los payloads de (a) y (b) son **idénticos salvo el
  campo `at`** (verificado por comparación JSON):

```json
{"install_id": "07d4b22b76fb544e624ae7960ccdea9d", "app_version": "3.5.4",
 "platform": "linux", "arch": "x64", "channel": "prod",
 "events": [{"event": "seen", "at": "2026-12-06T15:44:06.249Z",
   "release": {"id": "prod-20261121T053940Z-ef84e45", "channel": "prod",
     "app_version": "3.3.7", "built_at": "2026-11-21T05:39:40.963Z",
     "commit": "ef84e457599aa24f314e94df9d90b418eab45f75",
     "files": 364, "bytes": 52408703},
   "reason": "main_mismatch", "data": {"fits": false}}]}
```

(`at` en (b): `2026-12-06T15:49:36.892Z`; resto byte-idéntico.)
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
  ENTRADA-v23 §1: sin `enabled`, el cliente no intenta B265. El
  valor por defecto de `enabled` en frío queda, por tanto, **apagado
  a efectos observables** (y en v21 §3.2 quedó cerrado por código:
  `t4.enabled: !1`).
- La rama 404 NestJS deliberada del clon **no se ejercita por el
  cliente** en esta sesión, pero se re-verificó por sonda directa
  (§3.9), incluidos B269 y C07, novedad v20.

### 3.5 Gap (a) 18,560 s / (b) 18,582 s: en rango — clasificación v19 CONFIRMADA, no se reabre; absolutas en nuevo máximo

- Criterio de reapertura (informe-v20 §1): gap < 17,5 s **con** la 2ª
  consulta fuera de su rango absoluto (25,54–26,82 s, citado en
  informe-v22 §3.5). Aquí: gap (a) 18,560 s y (b) 18,582 s — ambos >
  17,5 s — y la 2ª consulta de (a) cae en +27,285 s y la de (b) en
  +28,062 s, **ambas fuera por arriba** de su rango absoluto habitual.
  **No se cumple la conjunción: la clasificación de v19 (timing de
  foco del cliente bajo Xvfb) queda confirmada.**
- Observación nueva (no regresión): las absolutas son **nuevos
  máximos de la serie** — 1ª consulta (b) +9,480 s (rango previo
  6,83–9,11 s), 2ª consulta (a) +27,285 s y (b) +28,062 s (máximo
  previo 26,82 s). Es jitter de arranque del cliente, no del clon:
  spawn→1ª consulta ~5,2 s en (a) y ~5,9 s en (b) frente a 3,8 s en
  V22b; el gap (18,560 / 18,582 s) y todas las latencias del clon
  están en su serie salvo el `access/status` de (b) (ver §3.6). La
  2ª absoluta es 1ª + gap, así que deriva con la 1ª. Se propone
  (§7) re-baselinar el rango absoluto o ponderar el gap como
  criterio principal en v24.

### 3.6 `electron.log`: 94 líneas en ambas pasadas — referencia 3.5.4 confirmada

`electron.log`: **94 líneas en V23 (a), 94 en V23b (b), 94 en
V20/V20b/V21/V21b/V22/V22b, 113 en V4/V10/V12/V15/V18/V19.**
Normalización aplicada: prefijo Chromium
`[pid:MMDD/HHMMSS.micro:LEVEL:fuente(line)]` eliminado
(`normaliza-electron.py` en `sesion-v23/`); los ficheros
`electron-*-sorted.txt` quedan en `logs/`.

- **Multiset (a) vs (b): `diff` de las líneas ordenadas = 0 líneas.**
- **Diff ordenado vs V22/V22b: 8 líneas en cada pasada = 4 líneas de
  ruta** (`sesion-v23` vs `sesion-v22` en la ruta del binario, del
  `app.asar`, del `main.js` y del `.env.local`). Ninguna otra línea
  cambiada.
- `proxy.ndjson`: **7 eventos en V23 (a), 7 en V23b (b), 7 en todas
  las sesiones anteriores**, misma secuencia (`proxy_start`,
  `ui-updates` req/resp 200, OPTIONS req/resp 204, `access/status`
  req/resp 200). Latencias: `ui-updates` 191,4 ms (a) / 374,4 ms (b)
  (serie: V4 403,7 ms; V10 287,5 ms; V12 180,2 ms; V15 224,8 ms; V18
  250,6/302,8 ms; V19 232,7/291,8 ms; V20 283,4/248,1 ms; V21
  181,5/183,9 ms; V22 324,1/150,9 ms — 374,4 ms en rango, por debajo
  del máximo V4), `access/status` 161,6 ms (a) / **238,8 ms (b)**
  (serie 115,7–203,4 ms — **238,8 ms es nuevo máximo de la serie**,
  +35,4 ms sobre el anterior; latencia de loopback sin significado,
  mismo orden de magnitud, sin reintentos ni errores asociados),
  OPTIONS 1,9 ms (a) / 2,1 ms (b) (serie 1,6–6,1 ms).

**Líneas nuevas, errores nuevos o reintentos nuevos: ninguno.**
`music warmup skipped` presente en ambas (1 línea, como en V20/V21/V22);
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
  mis sondas previas: 3 en (a), 3 en (b)).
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

Contra el clon v22 en 18087, con la clave 3.5.4 en memoria (mismo
método que §0.1; valor nunca impreso). `probes-autoblur-v23b.py`,
salida en `logs/probes-autoblur-v23b.txt`:

| Sonda | Status | Bytes | sha256[:8] | Observación |
|---|---|---|---|---|
| `GET /v1/auto-blur/status` | 404 NestJS | 91 | `939e19a6` | = v20/v21/v22 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/start` | 404 NestJS | 99 | `49f86dea` | = v20/v21/v22 §3.9, byte-idéntico |
| `POST /v1/auto-blur/session/end` | 404 NestJS | 97 | `99284e92` | = v20/v21/v22 §3.9, byte-idéntico |
| `POST /v1/auto-blur/notice` | 404 NestJS | 92 | `49cc7f60` | = v20/v21/v22 §3.9, byte-idéntico |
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
  AppImage` en el log, igual que en v3/v4/v10/v12/v15/v18/v19/V20/V21/V22).
  El `latest.yml` 3.5.4 (357 B, sha `dcee3111…`, servido por el clon
  v22) queda verificado en cable (§1) pero **no ejercitado por el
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
  de sesión** — lo mismo que en v18/v19/V20/V21/V22. En 3.5.4 el log ya no
  muestra el fallo de conexión Sentry (§3.6).

## 4. Comparación línea por línea del log del cliente vs v3/v4, v10, v12, v15, v18, v19, v20, v21 y v22

Ver §3.6: 94 líneas en ambas pasadas (referencia 3.5.4 desde V20);
multiset (a) vs (b) idéntico (diff 0); diff ordenado vs V22/V22b = 8
líneas en cada pasada, las 4 de ruta (`sesion-v23` vs `sesion-v22`).
`proxy.ndjson` 7 eventos en ambas, misma secuencia que siempre.

## 5. Qué quedó NO VERIFICADO (sin cambios respecto a v3/v4/v10/v12/v15/v18/v19/v20/v21/v22)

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
  190,26] s (a) / [190,55, 191,55] s (b); **en v23 NO se confirma**
  — (a) [188,14, 189,14] s, (b) [187,51, 188,51] s por fin.txt
  (§3.2). El silencio total en ventana (cero peticiones, proceso
  vivo) sí se mantiene en ambas pasadas; el literal depende del
  jitter de arranque y necesita DUR=190 para tener margen (propuesta
  §7).

## 6. Limpieza final (verificada 15:53–15:56 UTC)

- 0 procesos Electron/Xvfb/proxy/clon propios; puertos 18084, 18087
  libres (`ss` limpio; `ps` sin procesos propios).
- `server.py` intacto, md5 `702690c5086d70ab1b58c30d699b57ac`
  (igual al inicio, al arrancar cada pasada y al final; **no editado**).
- `app-update.yml` restaurado a `.../updater` (`diff` contra
  `app-update.yml.v23-backup` limpio).
- `clon-sesion-v23.db`: 1 `sesion_acceso` (la del cliente (a),
  15:44:06.862Z), 1 `evento_telemetria` (el `ui-updates` real),
  0 `eventos_telemetria`. `clon-sesion-v23b.db`: 1 `sesion_acceso`
  (la del cliente (b), 15:49:37.492Z), 1 `evento_telemetria` (el
  `ui-updates` real), 0 `eventos_telemetria`. Borradas antes de cada
  sesión: las filas de mis sondas chunked pre-sesión en cada DB y las
  filas `sentry` de mis sondas de intake; conteo re-verificado en 0/1
  tras cada borrado. Las 6 sondas AutoBlur/B269/C07 post-sesión no
  persistieron nada (conteo re-verificado tras ellas).
- La clave real no quedó en ningún fichero de autoría propia: solo su
  longitud (14) y su sha256[:8] (`933ad702`) en
  `logs/clon-sesion-v23b.log`, en la salida de `probes-v23b.py` y en
  `logs/probes-autoblur-v23b.txt`; escaneo solo-en-memoria sobre
  `sesion-v23/` (197 ficheros fuera de `packed/`): **0 ficheros**
  contienen el valor; el único fichero que lo contiene es
  `packed/resources/app.asar` — copia literal del código del propio
  cliente donde Dexter mismo la embebe — y **0** en el informe, los
  scripts, los logs, las salidas de sondas o las BDs. Solo el nombre
  de la variable (`Y1` en 3.5.4) aparece en los scripts. No se usó
  ninguna herramienta que vuelque el asar en bruto (lección v22
  aplicada: solo `grep -c` y regex en memoria con salida de conteo/sha).
- v1–v22 intactos: `sesion-v22/` sin ningún fichero modificado desde
  el inicio de v23 (`find -newer` vacío); no se tocó nada fuera de
  `sesion-v23/` salvo el `app-update.yml` temporal de la copia packed
  de v23, ya restaurado; el `packed/` de v3 no se tocó.
- Método: todo en primer plano de `muse.exec`; servidores con PID
  guardado y parados por PID exacto (86405 (a), 87412 (b)); **ningún
  `pkill -f` en los scripts de v23**; nada extraído ni verificado en
  /tmp (tmpfs 512 MB).

## 7. Propuestas para el clon

**Ningún parche a `server.py`.** No hay desviación de comportamiento
que parchear en ninguna de las dos pasadas. La puerta v22 se comporta
en integración exactamente como en el sondeo del coordinador (13/13
byte-idéntico en §1b, shas incluidos), el feed 3.5.4 no introduce
ningún comportamiento nuevo en el cliente Linux, el intake Sentry
responde `200 {}` byte-idéntico al real, el cliente 3.5.4 pasa en los
dos modos (presencia y validación exacta) sin cambiar un solo
observable del clon respecto a V22 — salvo el `electron.log` de 94
líneas, ya explicado en v20 como cambio del cliente, y los gaps en
rango con la clasificación v19 confirmada. AutoBlur en frío no se
intenta: nada que parchear; B265–B269 y C07 siguen bloqueados a la
espera de la sesión Clerk de javier.

Dos propuestas de **harness / criterio** (no de `server.py`), para que
las decida el coordinador — **NO aplicadas**:

1. **DUR 185 → 190 s en las sesiones v24.** Motivo (§3.2): con
   DUR=185 el método fin.txt − último POST tiene ~1 s de margen
   sobre 189 s, y el jitter de arranque del cliente lo rompió en
   v23 ((a) [188,14, 189,14] s, (b) [187,51, 188,51] s). Con DUR=190
   el margen pasa a ~6 s y el literal ≥189 s vuelve a ser
   establecible incluso con arranques lentos. El comportamiento
   observado (cero peticiones en ventana) no cambia.
2. **Re-baselinar el rango absoluto de la 2ª consulta del manifiesto
   (o ponderar el gap como criterio principal).** Motivo (§3.5): la
   2ª absoluta cayó fuera por arriba en ambas pasadas (+27,285 s /
   +28,062 s; serie citada 25,54–26,82 s) y la 1ª absoluta de (b)
   también (+9,480 s; rango 6,83–9,11 s), por puro jitter de
   arranque; la 2ª absoluta es 1ª + gap, así que deriva con la 1ª.
   El gap (18,560 / 18,582 s) sigue siendo la cantidad estable. Si
   el criterio de reapertura se mantiene como conjunción, el rango
   absoluto documentado debería ampliarse (p. ej. 25,54–28,10 s) o
   definirse relativo a la 1ª consulta.

```diff
# (sin diff: no se propone ningún cambio en server.py)
```

## 8. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v23/`)

- `informe-sesion-v23.md` (este archivo).
- `run-sesion-v23.sh`, `run-sesion-v23b.sh`, `start-clon-v23.sh`,
  `start-clon-v23b.sh`, `arranca-clon-v23b.py`, `probes-v23.sh`,
  `probes-v23b.py`, `probes-autoblur-v23b.py`, `normaliza-electron.py`,
  `app-update.yml.v23-backup`.
- `packed/` — runtime Electron 30.5.1 + `app.asar` 3.5.4 (md5
  `a33e5397…`, copia de v22) + `app.asar.unpacked`.
- `clon-sesion-v23.db` — BD pasada (a): 1 `sesion_acceso`, 1
  `evento_telemetria`. `clon-sesion-v23b.db` — BD pasada (b): 1
  `sesion_acceso`, 1 `evento_telemetria`.
- `logs/clon-sesion-v23.log` — log del clon (a): 19 líneas
  (arranque + 1 comprobación + 12 sondas + 5 de sesión).
- `logs/clon-sesion-v23b.log` — log del clon (b): 28 líneas
  (2 líneas `[key]` + arranque + 1 comprobación + 13 sondas + 5 de
  sesión + 6 sondas AutoBlur/B269/C07 post-sesión).
- `logs/probes-v23.txt` — salida completa de las 12 sondas previas (a).
- `logs/probes-v23b.txt` — salida completa de las 13 sondas previas (b),
  shas incluidos.
- `logs/probes-autoblur-v23b.txt` — salida de las 6 sondas
  AutoBlur/B269/C07 post-sesión (b), shas incluidos.
- `logs/tmp-manifest.json`, `logs/tmp-latest.yml` — cuerpos de sonda
  (manifiesto 65.621 B, `latest.yml` 3.5.4 357 B).
- `logs/V23-passthrough/` — `electron.log` (94 líneas),
  `proxy.ndjson` (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`, `proxy.log`.
- `logs/V23b-passthrough/` — idem para la pasada (b).
- `logs/electron-V23-norm.txt`, `logs/electron-V23-sorted.txt`,
  `logs/electron-V23b-norm.txt`, `logs/electron-V23b-sorted.txt`
  (diff ordenado (a) vs (b) = 0 líneas; vs V22/V22b = 8 líneas
  en cada pasada, solo las 4 de ruta).
