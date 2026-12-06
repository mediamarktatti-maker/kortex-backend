# Sesión v39 del clon Dexter — cliente packed 3.5.4 contra el clon v38 (feed `.../prod`, AutoBlur en frío, DUR=195)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v39/`.
Base: `informe-sesion-v38.md` entero, `informe-v38.md` §1,
`ENTRADA-v39.md` §3 (bloque 3), `criterios-sesion-v24.md`.

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v38` con `rsync -a`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B) contra el clon v38
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v38,
  variable `Y1` re-localizada junto a la PUBLIC KEY, sha256[:8]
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
`fcbed55bb9f35732c893bfe3881de201` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v38
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,824 s,
gap (b) **19,040 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +28,267 s
(a) / **+25,184 s (b)** — la (b) queda 0,156 s por debajo de la banda
de observación 25,34–30,00 s; las absolutas son solo observaciones
(decisión v24, sin valor de pasa/falla), no reabre la clasificación
(ver §3.3/§3.4).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [202,882, 203,882] s** y
**(b) [205,889, 206,889] s** — ambos por encima de 189 s con más
de 13 s de margen. Decimoquinta versión consecutiva (v25, v26, v27,
v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38, v39) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14 muestreos) se
mantiene. Sin incidencia de harness en v39 (lección v38 aplicada
desde el montaje, ver §0.2).

**CAMBIO de seguimiento (§3.12): el `device_id` / `install_id`
CAMBIA a `987207e7…`** en ambas pasadas — 1ª/2ª pasada con el nuevo
valor (antes `27af5841…` en v35–v38, 8 pasadas). Causa NO VERIFICADA
(precedente v35; el cliente es idéntico, así que el cambio es
ambiental, no del clon).

**Sondas previas: (b) 13/13 byte-idénticas** a la verificación
v18–v38 del coordinador (shas incluidos, §1b).
Sondas (a): 12/12 con los valores de v38 (salvo la cabecera de
versión v37→v38).

## 0. Montaje

- **Packed** `sesion-v39/packed/` (318 MB): copia de
  `sesion-v38/packed/` con `rsync -a --no-owner --no-group` (binario
  `Dexter` Electron 30.5.1 + asar 3.5.4 md5
  `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
  `272f33ab818d012fe1ca0bfafb8f1a8a`, igual que en v38).
  `sesion-v38/` NO se tocó (0 ficheros modificados desde las 22:30
  UTC; ver §6).
- **Clon v38** en **18087**, `server.py` md5 `fcbed55b…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v38`, router 306/306. DBs propias por pasada:
  `clon-sesion-v39.db` (a) y `clon-sesion-v39b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar) y el **proxy queda en 18084** porque el asar
  3.5.4 lleva esa base fijada en código; el proxy apunta al clon en
  18087 (`--upstream-port 18087`). Xvfb :99 reutilizado (libre).
  Ningún choque en ninguna pasada.
- **Ventana 195 s (mantenido de v25–v38):** `DUR=195` en ambos
  `run-sesion-v39*.sh`. Con DUR=195 el bucle de muestreo llega a t+205
  (14 muestreos); fin − proxy_start medido [212,781, 213,781] s (a) /
  [212,536, 213,536] s (b).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_4d6a3e5e4827` y `proc_6d1ed6bce853`), sin `nohup … &`;
  parado al final **por PID exacto** (2422 (a), 3084 (b)) — sin
  `pkill -f` en ningún script de v39. El PID real del python se
  verificó con `ss -ltnp` (2422 / 3084, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V39-passthrough/userdata-prev/` y `logs/V39b-passthrough/userdata-prev/`).
- **`run-sesion-v39.sh` / `run-sesion-v39b.sh` hacen `cd` a `sesion-v39`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v39/`. `NOMBRE="V39-passthrough"` /
  `"V39b-passthrough"`, directorios de logs `logs/V39-passthrough/` y
  `logs/V39b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v39-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v38 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v38`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v39.
- **Pasada (b), lanzador**: `arranca-clon-v39b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v38 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v39b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v38; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

La copia de `packed/` se hizo con `rsync -a --no-owner --no-group`
desde el principio (no `cp -a`): `diff` de `find` idéntico a v38,
318 MB, asar md5 `a33e5397…`, binario Dexter md5 `272f33ab…`. Los
scripts de sesión se renombraron y adaptaron con `sed -i` (sin
`sed > mismo-fichero`): `run-sesion-v39.sh`, `run-sesion-v39b.sh`,
`start-clon-v39.sh`, `start-clon-v39b.sh`, `arranca-clon-v39b.py`,
`probes-v39.sh`, `probes-v39b.py`, `probes-autoblur-v39b.py` —
`analiza-sesion.py` y `normaliza-electron.py` intactos. La pasada
(a) salió limpia al primer intento (22:35:55–22:39:28 UTC); la (b)
también (22:40:04–22:43:37 UTC). Sin intento fallido en v39.

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 idénticas a v38 (salvo versión)

`probes-v39.sh` contra el clon v38 (puerto 18087, PID 2422),
salida en `logs/probes-v39.txt`. Diff normalizado contra
`logs/probes-v38.txt` (sin `Date:`, sin `x-request-id`, sin
timestamps, versión normalizada): **idéntico salvo las 12 líneas
`X-Dexter-Clon: dexter-clon-backend-v37` → `v38`**. Manifiesto
65.621 B md5 `236079a2…`, `latest.yml` 357 B md5 `be883356…`.

### 1b. Sondas (b) — 13/13 byte-idénticas a v38b

`probes-v39b.py` contra el clon v38 CON clave (PID 3084), salida
en `logs/probes-v39b.txt`. Diff normalizado contra
`logs/probes-v38b.txt`: **idéntico salvo la línea de etiqueta
`== fin sondas v38b ==` → `v39b ==`** (y la versión, normalizada).
Clave sha `933ad702` ✓. Valores: 0a/0b 401 38 B
`MISSING_API_KEY` (sha `d0161c4b`); 0c 401 38 B `INVALID_API_KEY`
(sha `cdf0999b`); 0d 404 72 B (sha `91d4e3c2`); 0e 200 24 B
`{"ok":false,"user":null}` (sha `eb034864`); manifiesto 65.621 B
sha `8015aa08`; access/status cuerpo inválido 400 31 B
`bad_body`; latest.yml 357 B sha `dcee3111`; ui-updates 400
1.167 B; OPTIONS 400 25 B `Invalid Preflight Request`;
screen-watchtest 404 92 B; Sentry envelope 200 2 B `{}`; access
válido CHUNKED 200 48 B `{"ok":true,"unlocked":true,
"gate_enabled":false}`.

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 22:35:55–22:39:28 UTC (clon v38, PID 2422)

| Hora (UTC) | Evento |
|---|---|
| 22:35:50.329 | Sonda: `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| 22:35:50.351 | Sonda: `POST /v1/access/status` (cuerpo inválido) |
| 22:35:50.377 | Sonda: `POST /v1/desktop/ui-updates` |
| 22:35:50.386 | Sonda: `OPTIONS /v1/access/status` |
| 22:35:50.438 | Sonda: `POST /v1/access/status` |
| 22:35:50.568/693 | Sondas: `POST /api/4512100240130048/envelope/` ×2 |
| **22:36:04.662** | **1ª consulta manifiesto** (+9,443 s desde proxy_start) |
| 22:36:04.715 | `POST /v1/desktop/ui-updates` → 200 |
| 22:36:05.115 | `OPTIONS /v1/access/status` → 204 |
| 22:36:05.118 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **22:36:23.486** | **2ª consulta manifiesto** (+28,267 s; gap 18,824 s) |
| 22:39:24.372 | Última línea Chromium (+199,254 s tras el último POST) |
| 22:39:28 | fin.txt → silencio [202,882, 203,882] s |

### 2b. Pasada (b) — 22:40:04–22:43:37 UTC (clon v38 CON clave, PID 3084)

| Hora (UTC) | Evento |
|---|---|
| 22:40:01.929 | Sonda: `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| 22:40:01.937 | Sonda: `POST /v1/access/status` (cuerpo inválido) |
| 22:40:01.940 | Sonda: `POST /v1/desktop/ui-updates` |
| 22:40:01.941 | Sonda: `OPTIONS /v1/access/status` |
| 22:40:02.071 | Sonda: `POST /v1/access/status` |
| **22:40:10.608** | **1ª consulta manifiesto** (+6,144 s desde proxy_start) |
| 22:40:10.646 | `POST /v1/desktop/ui-updates` → 200 |
| 22:40:11.106 | `OPTIONS /v1/access/status` → 204 |
| 22:40:11.111 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **22:40:29.648** | **2ª consulta manifiesto** (+25,184 s; gap 19,040 s) |
| 22:43:33.541 | Última línea Chromium (+202,430 s tras el último POST) |
| 22:43:37 | fin.txt → silencio [205,889, 206,889] s |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v39 **y en v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v38; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) | 22:36:05.118 | 22:39:28 | **[202,882, 203,882] s** |
| (b) | 22:40:11.111 | 22:43:37 | **[205,889, 206,889] s** |

Ambos por encima de 189 s con más de 13 s de margen.
**Decimoquinta vez consecutiva** con DUR=195. Ancla proxy:
última línea Chromium − último POST: +199,254 s (a) / +202,430 s
(b); mismo veredicto. Invariante: cero peticiones tras el último
POST en toda la ventana, Electron vivo en los 14 muestreos.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

| Sesión | 1ª consulta | 2ª consulta | Gap 1ª → 2ª |
|---|---|---|---|
| (a) | +9,443 s | +28,267 s | **18,824 s** |
| (b) | +6,144 s | +25,184 s | **19,040 s** |

Gaps ambos > 17,5 s; el mínimo de la serie sigue siendo 17,539 s
(v24a). **Clasificación v19 CONFIRMADA, no se reabre** (criterio
v24: reapertura solo si gap < 17,5 s).

### 3.4 Segundas consultas absolutas — (b) 0,156 s bajo la banda (solo observación)

- (a) +28,267 s; (b) +25,184 s. Banda de observación 25,34–30,00 s.
- La (b) queda **0,156 s por debajo del borde inferior** de la banda.
  Las absolutas son **solo observaciones** (decisión v24, sin valor
  de pasa/falla): la 2ª es 1ª + gap y la 1ª es jitter puro de arranque
  (spawn→1ª: ~3,4 s (b) vs ~8,5 s (a) en v24; en v39 la 1ª cae en
  +6,144 s (b) / +9,443 s (a)). **No reabre la clasificación.**
  Precedente: v24b cayó en +25,337 s (0,003 s bajo la banda); v39b
  es la mayor excursión bajo la banda desde v24 (0,156 s). Se
  vigila en v40.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

- 1 POST por pasada → 200. Body registrado en BD: `app_version`
  3.5.4, `channel: "prod"`, `events[0].reason: "main_mismatch"`,
  364 ficheros, 52.408.703 B. `install_id`/`device_id` `987207e7…`
  en ambas (ver §3.12).

### 3.6 Latencias — sin outlier con efecto

Proxy (`proxy.ndjson`, `dur_ms` de la respuesta):

| Ruta | (a) | (b) |
|---|---|---|
| `POST /v1/desktop/ui-updates` | 168,0 ms | 210,6 ms |
| `POST /v1/access/status` | 129,3 ms | 128,5 ms |
| `OPTIONS /v1/access/status` | 3,3 ms | 2,5 ms |

En rango; el máximo de la serie para ui-updates sigue 551,8 ms
(v38b); el máximo access/status sigue 318,9 ms (v32b). Solo
latencia, sin efecto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico

94 líneas (92 no vacías) en ambas pasadas; 26 líneas ERROR, 0
sentry, `music warmup skipped` 1. Multiset (a) vs (b): **0 líneas**
de diferencia (`normaliza-electron.py` + `LC_ALL=C sort`). Vs
v38a/v38b: idéntico salvo las 4 líneas de ruta
(`sesion-v38` → `sesion-v39`). Eventos proxy idénticos en (a) y
(b) (7 eventos: proxy_start + ui-updates req/resp + OPTIONS
req/resp + access/status req/resp).

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas; (b) 28 líneas (17 pre-sesión: 2 clave + 1 arranque
+ 1 health + 13 sondas; 5 sesión; 6 sondas AutoBlur post-sesión).
Cero peticiones nuevas, cero `GET /latest.yml`, cero `GET /health`
en ventana de sesión. 0 401s en sesión.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas
pasadas). Probes post-sesión (b) 6/6 con los shas de v20–v38:
B265 `49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` — todos 404 NestJS exactos con la
clave 3.5.4.

### 3.10 BD del clon — sin filas nuevas

`sesion_acceso` 2 filas (1 sonda + 1 sesión), `evento_telemetria`
1, `eventos_telemetria` 1 en cada DB. `dispositivo` vacía. Sin filas
nuevas de AutoBlur ni de ningún otro endpoint.

### 3.11 Comparación con v38

Mismo patrón al completo: manifiesto ×2, ui-updates 200
(`main_mismatch`, 364 ficheros, 52.408.703 B), access/status 200
48 B, silencio ≥189 s, electron.log 94 líneas, proxy 7 eventos,
state.json idéntico, sondas (a)/(b) byte-idénticas normalizadas
(salvo versión). **Únicas diferencias: el `device_id` (§3.12) y la
2ª absoluta (b) 0,156 s bajo la banda (§3.4).**

### 3.12 `device_id` / `install_id` CAMBIA a `987207e7…` — causa NO VERIFICADA

- v35–v38 (8 pasadas): `27af584120f66de61e72ccb647f43466`.
- **v39 (2 pasadas): `987207e7f69fd061bd1a01e929f990ea`** — idéntico
  en (a) y (b), tanto en `sesion_acceso` (access/status) como en
  el payload de `ui-updates` (`install_id`), y guardado en el
  Local Storage del cliente (leveldb del userData post-(b)).
- El `userdata-prev` de la pasada (a) aún contiene `27af5841…`
  (resto del userData de v38 (b)); el cambio se produce al
  regenerar el userData en v39.
- Causa NO VERIFICADA (precedente v35: el cambio 6ef83b0d →
  27af5841 tampoco tuvo causa establecida; el de v30 se asoció a
  un reinicio del servicio). El cliente es idéntico (mismo
  `packed/`, mismo asar md5 `a33e5397…`, mismo binario Dexter md5
  `272f33ab…`) y el clon no genera el id (solo lo almacena), así
  que el cambio es ambiental (huella de máquina/VM), no del clon.
  Se vigila en v40 si se mantiene `987207e7…` o vuelve a cambiar.

## 4. Integridad

- `sesion-v38/` intacto: 0 ficheros modificados desde las 22:30 UTC
  (solo lectura como fuente del `rsync`).
- `server.py` md5 `fcbed55bb9f35732c893bfe3881de201` al inicio, al
  arrancar cada pasada y al final — sin editar.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v39-backup`).
- Puertos 18084/18087 libres al final; clon (a) PID 2422 y clon (b)
  PID 3084 parados por PID exacto.
- `sesion-v39/clon-sesion-v39.db` y `clon-sesion-v39b.db` propias de
  v39 (las `clon-sesion-v38*.db` copiadas por el `rsync` no se
  tocaron).

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v39/`)

- `run-sesion-v39.sh`, `run-sesion-v39b.sh`, `start-clon-v39.sh`,
  `start-clon-v39b.sh`, `arranca-clon-v39b.py`, `probes-v39.sh`,
  `probes-v39b.py`, `probes-autoblur-v39b.py`, `analiza-sesion.py`,
  `normaliza-electron.py`
- `logs/V39-passthrough/`, `logs/V39b-passthrough/` (electron.log,
  proxy.ndjson, run.log, inicio/fin.txt, userdata-prev/)
- `logs/probes-v39.txt`, `logs/probes-v39b.txt`,
  `logs/probes-autoblur-v39b.txt`, `logs/clon-sesion-v39.log`,
  `logs/clon-sesion-v39b.log`, `logs/tmp/norm-*.txt`
- `clon-sesion-v39.db`, `clon-sesion-v39b.db`
- `informe-sesion-v39.md` (este informe)
