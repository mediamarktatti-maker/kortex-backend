# Sesión v41 del clon Dexter — cliente packed 3.5.4 contra el clon v40 (feed `.../prod`, AutoBlur en frío, DUR=195)

Fecha: 2026-12-06. Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v41/`.
Base: `informe-sesion-v40.md` entero, `informe-v40.md` §1,
`ENTRADA-v41.md` §2 (bloque 2), `criterios-sesion-v24.md`.

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v40` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v40
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v40,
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
`5c901a1a8f2a89683ea1c9b4a82f9577` (igual al inicio, al arrancar cada
pasada y al final).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 →
404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v40
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 19,092 s,
gap (b) **18,634 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +27,695 s
(a) / **+26,766 s (b)** — ambas dentro de la banda de observación
25,34–30,00 s (ver §3.4).

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [203,951, 204,951] s** y
**(b) [204,286, 205,286] s** — ambos por encima de 189 s con más
de 14 s de margen. Decimoséptima versión consecutiva (v25, v26, v27,
v28, v29, v30, v31, v32, v33, v34, v35, v36, v37, v38, v39, v40, v41) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14 muestreos) se
mantiene. Sin incidencia de harness en v41 (lección v38 aplicada
desde el montaje, ver §0.2).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`987207e7…`** (5ª/6ª pasada consecutiva con el nuevo valor de v39;
antes `27af5841…` en v35–v38, 8 pasadas). Causa del cambio de v39
sigue NO VERIFICADA.

**Sondas previas: (b) 13/13 idénticas** a la verificación
v18–v40 del coordinador (shas incluidos, §1b; diff solo las 2 líneas
de etiqueta v40b→v41b). Sondas (a): 12/12 con los valores de v40
(salvo la cabecera de versión v39→v40 y el timestamp de la línea de etiqueta).

## 0. Montaje

- **Packed** `sesion-v41/packed/` (318 MB): copia de
  `sesion-v40/packed/` con `rsync -a --no-owner --no-group` (binario
  `Dexter` Electron 30.5.1 + asar 3.5.4 md5
  `a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
  `272f33ab818d012fe1ca0bfafb8f1a8a`, igual que en v40).
  `sesion-v40/` NO se tocó (solo se regeneraron sus
  `logs/tmp/norm-v40a.txt` y `norm-v40b.txt` para la comparación de
  multisets de §3.7; ningún otro fichero modificado desde las 23:19 UTC).
- **Clon v40** en **18087**, `server.py` md5 `5c901a1a…` (verificado al
  arrancar cada pasada y al final, **sin editar**), `VERSION
  dexter-clon-backend-v40`, router 308/308. DBs propias por pasada:
  `clon-sesion-v41.db` (a) y `clon-sesion-v41b.db` (b); no se tocó
  ninguna DB anterior. Logs con timestamps de ms.
- **Puertos:** el clon va en **18087** (libre, verificado con `ss`
  antes de arrancar) y el **proxy queda en 18084** porque el asar
  3.5.4 lleva esa base fijada en código; el proxy apunta al clon en
  18087 (`--upstream-port 18087`). Xvfb :99 reutilizado (libre).
  Ningún choque en ninguna pasada.
- **Ventana 195 s (mantenido de v25–v40):** `DUR=195` en ambos
  `run-sesion-v41*.sh`. Con DUR=195 el bucle de muestreo llega a t+205
  (14 muestreos); fin − proxy_start medido [213,100, 214,100] s (a) /
  [213,122, 214,122] s (b) (fin.txt con precisión de segundo).
- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_efa82aa6e1f4` y `proc_072d05bf4af4`), sin `nohup … &`;
  parado al final **por PID exacto** (10376 (a), 11267 (b)) — sin
  `pkill -f` en ningún script de v41. El PID real del python se
  verificó con `ss -ltnp` (10376 / 11267, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V41-passthrough/userdata-prev/` y `logs/V41b-passthrough/userdata-prev/`).
- **`run-sesion-v41.sh` / `run-sesion-v41b.sh` hacen `cd` a `sesion-v41`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v41/`. `NOMBRE="V41-passthrough"` /
  `"V41b-passthrough"`, directorios de logs `logs/V41-passthrough/` y
  `logs/V41b-passthrough/`.
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v41-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v40 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v40`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v41.
- **Pasada (b), lanzador**: `arranca-clon-v41b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v40 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v41b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v40; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

La copia de `packed/` se hizo con `rsync -a --no-owner --no-group`
desde el principio (no `cp -a`): `diff` de `find` idéntico a v40
(excluidos `logs/`, recreados vacíos), 318 MB, asar md5 `a33e5397…`,
binario Dexter md5 `272f33ab…`. Los scripts de sesión se renombraron y adaptaron con
`sed -i` (sin `sed > mismo-fichero`): `run-sesion-v41.sh`,
`run-sesion-v41b.sh`, `start-clon-v41.sh`, `start-clon-v41b.sh`,
`arranca-clon-v41b.py`, `probes-v41.sh`, `probes-v41b.py`,
`probes-autoblur-v41b.py` — `analiza-sesion.py` y
`normaliza-electron.py` intactos. La pasada (a) salió limpia al
primer intento (23:19:24–23:22:58 UTC); la (b) también
(23:24:19–23:27:53 UTC). Sin intento fallido en v41.

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 idénticas a v40 (salvo timestamp)

`probes-v41.sh` contra el clon v40 (puerto 18087, PID 10376),
salida en `logs/probes-v41.txt`. Diff normalizado contra
`logs/probes-v40.txt` (sin `Date:`, sin `x-request-id`, sin
timestamps, versión normalizada): **idéntico salvo el timestamp de
la línea de etiqueta `== fin sondas … ==`** (la normalización no lo
cubría). Manifiesto 65.621 B md5 `236079a2…`,
`latest.yml` 357 B md5 `be883356…`.

### 1b. Sondas (b) — 13/13 idénticas a v40b (salvo etiquetas)

`probes-v41b.py` contra el clon v40 CON clave (PID 11267), salida
en `logs/probes-v41b.txt`. Diff contra
`logs/probes-v40b.txt`: **solo las 2 líneas de etiqueta**
(`sondas v40b`→`v41b`, `fin sondas v40b`→`v41b`). Clave sha `933ad702` ✓.
Valores: 0a/0b 401 38 B `MISSING_API_KEY` (sha `d0161c4b`); 0c 401
38 B `INVALID_API_KEY` (sha `cdf0999b`); 0d 404 72 B (sha `91d4e3c2`);
0e 200 24 B `{"ok":false,"user":null}` (sha `eb034864`); manifiesto
65.621 B sha `8015aa08`; access/status cuerpo inválido 400 31 B
`bad_body` (sha `f60254ae`); latest.yml 357 B sha `dcee3111`;
ui-updates 400 1.167 B (sha `ce6c11c5`); OPTIONS 400 25 B
`Invalid Preflight Request` (sha `1fb253bc`); screen-watchtest 404
92 B (sha `5c81d915`); Sentry envelope 200 2 B `{}` (sha `44136fa3`);
access válido CHUNKED 200 48 B `{"ok":true,"unlocked":true,
"gate_enabled":false}` (sha `a57ba66f`).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 23:19:24–23:22:58 UTC (clon v40, PID 10376)

| Hora (UTC) | Evento |
|---|---|
| 23:19:22.795 | Sonda: `GET /` (probes (a)) |
| 23:19:22.823 | Sonda: `GET /prod/renderer/manifest.json` → 200, 65.621 B |
| 23:19:22.854 | Sonda: `POST /v1/access/status` (cuerpo inválido) |
| 23:19:22.878 | Sonda: `POST /v1/desktop/ui-updates` |
| 23:19:22.887 | Sonda: `OPTIONS /v1/access/status` |
| 23:19:22.938 | Sonda: `POST /v1/access/status` (CHUNKED válido) |
| 23:19:23.065/23.177 | Sondas: `POST /api/4512100240130048/envelope/` ×2 |
| **23:19:33.503** | **1ª consulta manifiesto** (+8,603 s desde proxy_start 23:19:24.900) |
| 23:19:33.537 | `POST /v1/desktop/ui-updates` → 200 |
| 23:19:34.042 | `OPTIONS /v1/access/status` → 204 |
| 23:19:34.049 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **23:19:52.595** | **2ª consulta manifiesto** (+27,695 s; gap 19,092 s) |
| 23:22:54.817 | Última línea Chromium (+200,768 s tras el último POST) |
| 23:22:58 | fin.txt → silencio [203,951, 204,951] s |

### 2b. Pasada (b) — 23:24:19–23:27:53 UTC (clon v40 CON clave, PID 11267)

| Hora (UTC) | Evento |
|---|---|
| 23:24:17.358–17.558 | Sondas (b) 13/13 (ver §1b) |
| **23:24:28.010** | **1ª consulta manifiesto** (+8,132 s desde proxy_start 23:24:19.878) |
| 23:24:28.064 | `POST /v1/desktop/ui-updates` → 200 |
| 23:24:28.709 | `OPTIONS /v1/access/status` → 204 |
| 23:24:28.714 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **23:24:46.644** | **2ª consulta manifiesto** (+26,766 s; gap 18,634 s) |
| 23:27:49.914 | Última línea Chromium (+201,200 s tras el último POST) |
| 23:27:53 | fin.txt → silencio [204,286, 205,286] s |
| 23:28:30.558–566 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v41 **y en v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v40; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) | 23:19:34.049 | 23:22:58 | **[203,951, 204,951] s** |
| (b) | 23:24:28.714 | 23:27:53 | **[204,286, 205,286] s** |

Ambos por encima de 189 s con más de 14 s de margen.
**Decimoséptima vez consecutiva** con DUR=195. Ancla proxy:
última línea Chromium − último POST: +200,768 s (a) / +201,200 s
(b); mismo veredicto. Invariante: cero peticiones tras el último
POST en toda la ventana, Electron vivo en los 14 muestreos.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

| Sesión | 1ª consulta | 2ª consulta | Gap 1ª → 2ª |
|---|---|---|---|
| (a) | +8,603 s | +27,695 s | **19,092 s** |
| (b) | +8,132 s | +26,766 s | **18,634 s** |

Gaps ambos > 17,5 s; el mínimo de la serie sigue siendo 17,539 s
(v24a). **Clasificación v19 CONFIRMADA, no se reabre** (criterio
v24: reapertura solo si gap < 17,5 s).

### 3.4 Segundas consultas absolutas — ambas en banda

- (a) +27,695 s; (b) +26,766 s. Banda de observación 25,34–30,00 s.
- **Ambas dentro de la banda** (v40b ya volvió a la banda con
  +26,179 s; v41b se mantiene). Las absolutas son **solo
  observaciones** (decisión v24, sin valor de pasa/falla): la 2ª es
  1ª + gap y la 1ª es jitter puro de arranque. **No reabre la
  clasificación.**

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

- 1 POST por pasada → 200. Body registrado en BD: `app_version`
  3.5.4, `channel: "prod"`, `events[0].reason: "main_mismatch"`,
  364 ficheros, 52.408.703 B. `install_id`/`device_id` `987207e7…`
  en ambas (ver §3.12).

### 3.6 Latencias — sin outlier con efecto

Proxy (`proxy.ndjson`, `dur_ms` de la respuesta):

| Ruta | (a) | (b) |
|---|---|---|
| `POST /v1/desktop/ui-updates` | 216,7 ms | 271,9 ms |
| `POST /v1/access/status` | 96,6 ms | 199,2 ms |
| `OPTIONS /v1/access/status` | 2,8 ms | 5,4 ms |

En rango; el máximo de la serie para ui-updates sigue 551,8 ms
(v38b); el máximo access/status sigue 318,9 ms (v32b). Solo
latencia, sin efecto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico

94 líneas (92 no vacías) en ambas pasadas; 26 líneas ERROR, 0
sentry, `music warmup skipped` 1. Multiset (a) vs (b): **0 líneas**
de diferencia (`normaliza-electron.py` + `LC_ALL=C sort`). Vs
v40a/v40b: idéntico salvo las 4 líneas de ruta
(`sesion-v40` → `sesion-v41`: ruta del binario Dexter, imagen
`electron-vite.svg`, `REGISTERING STT IPC FROM: …/main.js`,
`.env.local not found`). Eventos proxy idénticos en (a) y
(b) (7 eventos: proxy_start + ui-updates req/resp + OPTIONS
req/resp + access/status req/resp).

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas (1 arranque + 1 health + 12 sondas + 5 sesión);
(b) 27 líneas (2 clave + 1 arranque + 13 sondas + 5 sesión + 6
sondas AutoBlur post-sesión; igual que v40b). Cero peticiones
nuevas, cero `GET /latest.yml`, cero `GET /health` en ventana de
sesión. 0 401s en sesión.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas
pasadas). Probes post-sesión (b) 6/6 con los shas de v20–v40:
B265 `49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` — todos 404 NestJS exactos con la
clave 3.5.4.

### 3.10 BD del clon — sin filas nuevas

`sesion_acceso` 2 filas (1 sonda + 1 sesión), `evento_telemetria`
1, `eventos_telemetria` 1 en cada DB. `dispositivo` vacía. Sin filas
nuevas de AutoBlur ni de ningún otro endpoint.

### 3.11 Comparación con v40

Mismo patrón al completo: manifiesto ×2, ui-updates 200
(`main_mismatch`, 364 ficheros, 52.408.703 B), access/status 200
48 B, silencio ≥189 s, electron.log 94 líneas, proxy 7 eventos,
state.json idéntico, sondas (a)/(b) idénticas normalizadas
(salvo versión/timestamp/etiquetas). **Únicas diferencias: los gaps
(a) 19,092 s / (b) 18,634 s (en rango) y las 4 líneas de ruta del multiset.**

### 3.12 `device_id` / `install_id` SE MANTIENE en `987207e7…` — causa del cambio de v39 sigue NO VERIFICADA

- v35–v38 (8 pasadas): `27af584120f66de61e72ccb647f43466`.
- **v39–v41 (6 pasadas): `987207e7f69fd061bd1a01e929f990ea`** — idéntico
  en (a) y (b), tanto en `sesion_acceso` (access/status) como en
  el payload de `ui-updates` (`install_id`), y guardado en el
  Local Storage del cliente (leveldb del userData post-(b)).
- El `userdata-prev` de la pasada (a) contiene `987207e7…` (resto
  del userData de v40 (b)); el valor se mantiene al regenerar el
  userData en v41.
- Causa del cambio de v39 NO VERIFICADA (precedente v35; el cliente
  es idéntico — mismo `packed/`, mismo asar md5 `a33e5397…`, mismo
  binario Dexter md5 `272f33ab…` — y el clon no genera el id, solo lo
  almacena; el cambio es ambiental, no del clon). Se sigue vigilando
  en v42.

## 4. Integridad

- `sesion-v40/` intacto: solo `logs/tmp/norm-v40a.txt` y
  `norm-v40b.txt` regenerados para la comparación de §3.7; 0
  ficheros modificados desde las 23:19 UTC aparte de esos dos.
- `server.py` md5 `5c901a1a8f2a89683ea1c9b4a82f9577` al inicio, al
  arrancar cada pasada y al final — sin editar.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v41-backup`).
- Puertos 18084/18087 libres al final; clon (a) PID 10376 y clon (b)
  PID 11267 parados por PID exacto.
- `sesion-v41/clon-sesion-v41.db` y `clon-sesion-v41b.db` propias de
  v41 (las `clon-sesion-v40*.db` copiadas por el `rsync` no se
  tocaron — el `rsync` excluyó `clon-sesion-*.db`).

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v41/`)

- `run-sesion-v41.sh`, `run-sesion-v41b.sh`, `start-clon-v41.sh`,
  `start-clon-v41b.sh`, `arranca-clon-v41b.py`, `probes-v41.sh`,
  `probes-v41b.py`, `probes-autoblur-v41b.py`, `analiza-sesion.py`,
  `normaliza-electron.py`
- `logs/V41-passthrough/`, `logs/V41b-passthrough/` (electron.log,
  proxy.ndjson, run.log, inicio/fin.txt, userdata-prev/)
- `logs/probes-v41.txt`, `logs/probes-v41b.txt`,
  `logs/probes-autoblur-v41b.txt`, `logs/clon-sesion-v41.log`,
  `logs/clon-sesion-v41b.log`, `logs/tmp/norm-*.txt`
- `clon-sesion-v41.db`, `clon-sesion-v41b.db`
- `informe-sesion-v41.md` (este informe)
