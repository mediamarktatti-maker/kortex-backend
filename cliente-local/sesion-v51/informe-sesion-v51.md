# Sesión v51 del clon Dexter — cliente packed 3.5.4 contra el clon v50 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v50` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v50
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v50,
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
`00f772ee051e075cef48670ac14f800a` (v50, igual al inicio, al arrancar cada
pasada y al final — el parche v51 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v50
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,860 s,
gap (b) **18,881 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,867 s
(a) / **+26,037 s (b)** — ambas dentro de la banda de observación
25,34–30,00 s (ver §3.4); la (b) vuelve a acercarse al borde inferior
(a 0,697 s del borde; v50b +27,543 s, a 2,203 s; v49b +25,469 s, a
0,129 s; v48b +25,390 s, a 0,050 s) — sigue dentro de la banda, solo
observación, decisión v24, se vigila en v52.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [203,180, 204,180] s** y
**(b) [205,261, 206,261] s** — ambos por encima de 189 s con más
de 14 s de margen. Vigesimoséptima versión consecutiva (v25–v51) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v51 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`987207e7…`** (25ª/26ª pasada consecutiva con el nuevo valor de v39;
antes `27af5841…` en v35–v38, 8 pasadas). Causa del cambio de v39
sigue NO VERIFICADA.

**Sondas previas: (b) 13/13** — 13/13 idénticas a v50b (shas incluidos,
§1b; diff normalizado 0). Sondas (a): 12/12 con los valores de v50
(diff normalizado 0 salvo la cabecera de versión v49→v50).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_5c1f31e7a9d9` y `proc_02ffd7c40ef9`), sin `nohup … &`;
  parado al final **por PID exacto** (59564 (a), 60270 (b)) — sin
  `pkill -f` en ningún script de v51. El PID real del python se
  verificó con `ss -ltnp` (59564 / 60270, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V51-passthrough/userdata-prev/` y `logs/V51b-passthrough/userdata-prev/`).
- **`run-sesion-v51.sh` / `run-sesion-v51b.sh` hacen `cd` a `sesion-v51`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v51/`. `NOMBRE="V51-passthrough"` /
  `"V51b-passthrough"`, directorios de logs `logs/V51-passthrough/` y
  `logs/V51b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V50→V51` y `v50→v51`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v51-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v50`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v51.
- **Pasada (b), lanzador**: `arranca-clon-v51b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v50 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v51b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v50; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v51/` copiado de `sesion-v50/` con
`rsync -a --no-owner --no-group` (excluidos `logs/`, `*.db` e
`informe-sesion-v*.md`); ficheros renombrados v50→v51 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula). Verificación del montaje: `diff` de `find` idéntico
salvo los informes y los backups de `app-update.yml`; asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v50).
`sesion-v50/` intacto (solo `logs/tmp/norm-v50a.txt` y
`norm-v50b.txt` regenerados para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v51).

### 0.3 Sin incidencia de harness en v51

Ninguna. La fecha hardcodeada de `analiza-sesion.py` ya es
2026-12-07 (corregida en v44) y la sesión v51 corre el mismo día;
los silencios salieron correctos al primer análisis.

### 0.4 Textos heredados CORREGIDOS en v51 (lección v50)

La cabecera de `run-sesion-v51.sh` / `run-sesion-v51b.sh` y de
`probes-autoblur-v51b.py` ya dice **"(clon v50, …)"** — el texto
heredado "(clon v49, …)" de v50 se corrigió al derivar los scripts
(`sed s/clon v49/clon v50/g` sobre los 8 scripts de sesión;
el clon real de v51 es v50: `server.py` md5
`00f772ee051e075cef48670ac14f800a` verificado al arrancar cada
pasada y al final). También se corrigió el comentario
"Clon v49 propio" de `start-clon-v51.sh` / `start-clon-v51b.sh`
a "Clon v50 propio".

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v50 (diff normalizado 0 salvo la cabecera de versión)

`probes-v51.sh` contra el clon v50 (PID 59564), 02:58:04 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
Envelope ×2: `POST /api/4512100240130048/envelope/ {}` con clave test
→ **401 99 B Sentry exacto** y sin clave → **401 99 B** (cambio
deliberado v43, G-12, igual que en v50).
Diff normalizado (request-ids, `Date`, etiqueta de versión v50→v51,
timestamp de cierre) contra `probes-v50.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v49` → v50,
esperada por el bump).

### 1b. Sondas (b) — 13/13 idénticas a v50b

`probes-v51b.py` contra el clon v50 CON clave (PID 60270),
03:02:22 UTC. `GET /` sin clave 401 38 B sha `d0161c4b`;
`GET /v1/me` sin clave 401; `GET /` con clave test 401
`INVALID_API_KEY` sha `cdf0999b`; `GET /` con clave real 404 72 B
sha `91d4e3c2`; `GET /v1/me` con clave real 200 24 B sha
`eb034864` (`{"ok":false,"user":null}`); manifiesto 200 65.621 B
sha `8015aa08`; `access/status` inválido 400 31 B sha `f60254ae`;
latest.yml 200 357 B sha `dcee3111`; `ui-updates {}` 400 1.167 B
sha `ce6c11c5`; OPTIONS 400 25 B sha `1fb253bc`;
`screen-watchtest` 404 92 B sha `5c81d915`;
`access/status` CHUNKED 200 48 B sha `a57ba66f`.
**Envelope: 401 99 B sha `e4ac73bd`** (cambio deliberado v43).
Diff normalizado contra `probes-v50b.txt`: **0 diferencias**.

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 02:58:09–03:01:42 UTC (clon v50, PID 59564)

| Hora (UTC) | Evento |
|---|---|
| 02:58:00.136 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 02:58:04.145–04.583 | Sondas (a) 12/12 (ver §1a) |
| **02:58:17.919** | **1ª consulta manifiesto** (+8,007 s desde proxy_start 02:58:09.912) |
| 02:58:17.960 | `POST /v1/desktop/ui-updates` → 200 |
| 02:58:18.813 | `OPTIONS /v1/access/status` → 204 |
| 02:58:18.820 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **02:58:36.779** | **2ª consulta manifiesto** (+26,867 s; gap 18,860 s) |
| 03:01:39.178 | Última línea Chromium (+200,358 s tras el último POST) |
| 03:01:42 | fin.txt → silencio [203,180, 204,180] s |

### 2b. Pasada (b) — 03:02:23–03:05:57 UTC (clon v50 CON clave, PID 60270)

| Hora (UTC) | Evento |
|---|---|
| 03:02:20.174 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 03:02:22.421–22.451 | Sondas (b) 13/13 (ver §1b) |
| **03:02:31.114** | **1ª consulta manifiesto** (+7,156 s desde proxy_start 03:02:23.958) |
| 03:02:31.149 | `POST /v1/desktop/ui-updates` → 200 |
| 03:02:31.729 | `OPTIONS /v1/access/status` → 204 |
| 03:02:31.739 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **03:02:49.995** | **2ª consulta manifiesto** (+26,037 s; gap 18,881 s) |
| 03:05:53.428 | Última línea Chromium (+201,689 s tras el último POST) |
| 03:05:57 | fin.txt → silencio [205,261, 206,261] s |
| 03:06:05.184–05.193 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v51 **y en v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v50; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [203,180, 204,180] s, (b) [205,261, 206,261] s.
Ambos por encima de 189 s con más de 14 s de margen.
**Vigesimoséptima vez consecutiva** (v25–v51). Ancla proxy (última
línea Chromium − último POST): +200,358 s (a) / +201,689 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v51.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,860 s, (b) 18,881 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a); los gaps de v51 no lo amenazan (margen > 1,3 s).
Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (8,007 / 7,156 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — ambas en banda

2ª consulta absoluta: (a) +26,867 s, (b) +26,037 s — **ambas
dentro de la banda** de observación 25,34–30,00 s (solo
observación, decisión v24, sin re-apertura). Precedente: v50b
+27,543 s (a 2,203 s del borde), v49b +25,469 s (a 0,129 s),
v48b +25,390 s (a 0,050 s), v47b +25,499 s (a 0,159 s),
v46b +26,037 s (a 0,697 s), v45b +25,795 s (a 0,455 s),
v44b +27,278 s, v43b +25,562 s (a 0,222 s del borde),
v42b +27,020 s, v41b +26,766 s, v40b +26,179 s, v39b +25,184 s
(por debajo de la banda).
La (b) vuelve a acercarse al borde inferior (a 0,697 s del borde —
mismo valor que v46b) tras alejarse en v50. Se sigue vigilando en v52.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`987207e7…` en ambas. `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 334,5 ms, access/status 177,7 ms.
(b): ui-updates 224,7 ms, access/status 171,2 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v50a/v50b:
idéntico salvo las 4 líneas de ruta (sesion-v50→sesion-v51).
Eventos proxy idénticos (7 en ambas).
Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v50.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 clave + 1 arranque + 1 `GET /health`
manual + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v50a** (una sola sonda manual
`GET /health` previa, 02:58:00.136). La (b) tiene 28, igual que
v50b, por la sonda manual `GET /health` previa (03:02:20.174)
más las 6 sondas AutoBlur post-sesión. Las líneas extra son esas
sondas, no tráfico del cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v50: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `987207e7…`
(sesión). Sin filas nuevas tras la ventana.
**Igual que v50**: es el cambio deliberado de v43 (G-12) — el clon
v50 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v50

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,860/18,881 s vs 18,750/18,724 s en
v50 — ambos en rango), la 2ª absoluta (26,867/26,037 s vs
27,719/27,543 s — ambas en banda) y el silencio
([203,180, 204,180]/[205,261, 206,261] s vs [203,575, 204,575]/
[202,669, 203,669] s). Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en `987207e7…` — causa del cambio de v39 sigue NO VERIFICADA

El `device_id` / `install_id` **se mantiene en
`987207e7f69fd061bd1a01e929f990ea`** — 25ª/26ª pasada consecutiva
con el nuevo valor de v39 (antes `27af5841…` en v35–v38,
8 pasadas). El `userdata-prev` de ambas pasadas ya contiene
`987207e7…` (leveldb `000003.log`). Causa del cambio de v39 sigue NO
VERIFICADA (precedente v35; el cliente es idéntico — mismo `packed/`,
mismo asar md5 — y el clon no genera el id, solo lo almacena; el
cambio es ambiental, no del clon). Se vigila en v52.

## 4. Integridad

- `sesion-v50/` intacto (md5 asar y binario re-verificados
  idénticos a los de v51).
- Clones parados por PID exacto (59564, 60270); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v51-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v51-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v51/`)

- `informe-sesion-v51.md` (este informe), `logs/V51-passthrough/`,
  `logs/V51b-passthrough/`, `logs/probes-v51.txt`,
  `logs/probes-v51b.txt`, `logs/probes-autoblur-v51b.txt`,
  `logs/clon-sesion-v51.log`, `logs/clon-sesion-v51b.log`,
  `clon-sesion-v51.db`, `clon-sesion-v51b.db`,
  `logs/tmp/norm-v51a.txt`, `logs/tmp/norm-v51b.txt`.
- Scripts: `run-sesion-v51.sh`, `run-sesion-v51b.sh`,
  `start-clon-v51.sh`, `start-clon-v51b.sh`, `arranca-clon-v51b.py`,
  `probes-v51.sh`, `probes-v51b.py`, `probes-autoblur-v51b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
