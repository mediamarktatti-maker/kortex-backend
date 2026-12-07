# Sesión v56 del clon Dexter — cliente packed 3.5.4 contra el clon v55 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v55` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v55
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v55,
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
`725ea567a6c2f3713c5e5186774909a8` (v55, igual al inicio, al arrancar cada
pasada y al final — el parche v56 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v55
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 19,025 s,
gap (b) **18,967 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,865 s
(a) / **+26,266 s (b)** — **ambas DENTRO de la banda de observación
25,34–30,00 s**: la (a) VUELVE A LA BANDA tras salir por encima en
v55 (+32,644 s); la (b) sigue en banda, a 0,926 s del borde inferior
— solo observación, decisión v24, se vigila en v57.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [203,766, 204,766] s** y
**(b) [204,583, 205,583] s** — ambos por encima de 189 s con más
de 14 s de margen. Trigesimosegunda versión consecutiva (v25–v56) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v56 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`5ed50dbd036fef0b03a9568c2b93cb87`** (3ª/4ª pasada consecutiva con el
nuevo valor; antes `987207e7…` en v39–v54, 32 pasadas). El
`userdata-prev` de (a) — estado dejado por v55b — ya contiene
`5ed50dbd…`, coherente con la re-derivación en cada arranque desde
la identidad de la máquina (causa verificada en v55: reinicio VM
04:10:11 UTC → `/etc/machine-id` regenerado). La función exacta de
derivación sigue NO VERIFICADA. G-13 sigue abierto.

**Sondas previas: (b) 13/13** — 13/13 idénticas a v55b (shas incluidos,
§1b; diff normalizado 0 salvo etiquetas v55b→v56b). Sondas (a): 12/12 con los valores de v55
(diff normalizado 0 salvo la cabecera de versión v55→v56 y los
`x-request-id` efímeros).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_7d3219a5393f` y `proc_a349aaf677d3`), sin `nohup … &`;
  parado al final **por PID exacto** (5602 (a), 6400 (b)) — sin
  `pkill -f` en ningún script de v56. El PID real del python se
  verificó con `ss -ltnp` (5602 / 6400, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V56-passthrough/userdata-prev/` y `logs/V56b-passthrough/userdata-prev/`).
- **`run-sesion-v56.sh` / `run-sesion-v56b.sh` hacen `cd` a `sesion-v56`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v56/`. `NOMBRE="V56-passthrough"` /
  `"V56b-passthrough"`, directorios de logs `logs/V56-passthrough/` y
  `logs/V56b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V55→V56` y `v55→v56`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v56-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v55`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v56.
- **Pasada (b), lanzador**: `arranca-clon-v56b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v55 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v56b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v55; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v56/` copiado de `sesion-v55/` con
`rsync -a --no-owner --no-group` (excluidos `logs/` y `*.db`;
el informe de sesión se borró tras la copia y se escribe fresco
en v56); ficheros renombrados v55→v56 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula). Verificación del montaje: `diff` de `find` idéntico
salvo el informe de sesión (se escribe fresco en v56); asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v55).
`sesion-v55/` intacto (sus ficheros `logs/tmp/norm-v55a.txt` y
`norm-v55b.txt` solo se leyeron para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v56).

### 0.3 Sin incidencia de harness en v56

Ninguna. La fecha hardcodeada de `analiza-sesion.py` ya es
2026-12-07 (corregida en v44) y la sesión v56 corre el mismo día;
los silencios salieron correctos al primer análisis.

### 0.4 Textos heredados CORREGIDOS en v56 (lección v55)

La cabecera de `run-sesion-v56.sh` / `run-sesion-v56b.sh` y de
`probes-autoblur-v56b.py` ya dice **"(clon v55, …)"** — el texto
heredado "(clon v54, …)" de v55 se corrigió al derivar los scripts
(`sed s/clon v54/clon v55/g` sobre los 8 scripts de sesión;
también "Clon v54 propio" → "Clon v55 propio" en
`start-clon-v56.sh` / `start-clon-v56b.sh`; el clon real de v56
es v55: `server.py` md5
`725ea567a6c2f3713c5e5186774909a8` verificado al arrancar cada
pasada y al final).

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v55 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v56.sh` contra el clon v55 (PID 5602), 04:29:57 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
Envelope ×2: `POST /api/4512100240130048/envelope/ {}` con clave test
→ **401 99 B Sentry exacto** y sin clave → **401 99 B** (cambio
deliberado v43, G-12, igual que en v55).
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v55→v56,
timestamp de cierre) contra `probes-v55.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v54` → v55,
esperada por el bump, y los UUID de `x-request-id`).

### 1b. Sondas (b) — 13/13 idénticas a v55b

`probes-v56b.py` contra el clon v55 CON clave (PID 6400),
04:34:49 UTC. `GET /` sin clave 401 38 B sha `d0161c4b`;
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
Diff normalizado contra `probes-v55b.txt`: **0 diferencias**
(salvo las etiquetas v55b→v56b).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 04:30:02–04:33:35 UTC (clon v55, PID 5602)

| Hora (UTC) | Evento |
|---|---|
| 04:29:55.810 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 04:29:57.717–57.972 | Sondas (a) 12/12 (ver §1a) |
| **04:30:10.483** | **1ª consulta manifiesto** (+7,840 s desde proxy_start 04:30:02.643) |
| 04:30:10.531 | `POST /v1/desktop/ui-updates` → 200 |
| 04:30:11.229 | `OPTIONS /v1/access/status` → 204 |
| 04:30:11.234 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **04:30:29.508** | **2ª consulta manifiesto** (+26,865 s; gap 19,025 s) |
| 04:33:32.408 | Última línea Chromium (+201,174 s tras el último POST) |
| 04:33:35 | fin.txt → silencio [203,766, 204,766] s |

### 2b. Pasada (b) — 04:34:51–04:38:24 UTC (clon v55 CON clave, PID 6400)

| Hora (UTC) | Evento |
|---|---|
| 04:34:47.454 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 04:34:49.273–49.302 | Sondas (b) 13/13 (ver §1b; la sonda de manifiesto es 04:34:49.281) |
| **04:34:58.508** | **1ª consulta manifiesto** (+7,299 s desde proxy_start 04:34:51.209) |
| 04:34:58.633 | `POST /v1/desktop/ui-updates` → 200 |
| 04:34:59.410 | `OPTIONS /v1/access/status` → 204 |
| 04:34:59.417 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **04:35:17.475** | **2ª consulta manifiesto** (+26,266 s; gap 18,967 s) |
| 04:38:20.657 | Última línea Chromium (+201,240 s tras el último POST) |
| 04:38:24 | fin.txt → silencio [204,583, 205,583] s |
| 04:38:32.067 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v56 **y en v55/v54/v53/v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v55; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [203,766, 204,766] s, (b) [204,583, 205,583] s.
Ambos por encima de 189 s con más de 14 s de margen.
**Trigesimosegunda vez consecutiva** (v25–v56). Ancla proxy (última
línea Chromium − último POST): +201,174 s (a) / +201,240 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v56.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 19,025 s, (b) 18,967 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a). Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (7,840 / 7,299 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — (a) y (b) EN BANDA

2ª consulta absoluta: (a) +26,865 s — **dentro de la banda** de
observación 25,34–30,00 s (a 1,525 s del borde inferior;
**vuelve a la banda** tras salir por encima en v55, +32,644 s);
(b) +26,266 s — **dentro de la banda**, a 0,926 s del borde
inferior (solo observación, decisión v24, sin re-apertura).
Precedente: v55b +25,360 s (a 0,020 s del borde — el valor más
ajustado de la serie), v55a +32,644 s (por encima de la banda por
2,644 s — 1ª vez que la (a) salía por arriba); v54b +25,908 s
(a 0,568 s del borde), v53b +25,740 s (a 0,400 s del borde),
v52b +24,903 s (por debajo de la banda por 0,437 s — 2ª vez);
v51b +26,037 s (a 0,697 s del borde), v50b +27,543 s (a 2,203 s),
v49b +25,469 s (a 0,129 s), v48b +25,390 s (a 0,050 s),
v47b +25,499 s (a 0,159 s), v46b +26,037 s (a 0,697 s),
v45b +25,795 s (a 0,455 s), v44b +27,278 s, v43b +25,562 s
(a 0,222 s del borde), v42b +27,020 s, v41b +26,766 s,
v40b +26,179 s, v39b +25,184 s (por debajo de la banda — 1ª vez).
El gap (18,967 s en (b); 19,025 s en (a)) sigue en rango y es el único criterio. Se sigue
vigilando en v57.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`5ed50dbd…` en ambas (mismo valor que v55, §3.12). `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 340,3 ms, access/status 162,6 ms.
(b): ui-updates 177,9 ms, access/status 118,9 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v55a/v55b:
idéntico salvo las 4 líneas de ruta (sesion-v55→sesion-v56).
Eventos proxy idénticos (7 en ambas).
Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v55.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 clave + 1 arranque + 1 `GET /health`
manual + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v55a** (una sola sonda manual
`GET /health` previa, 04:29:55.810). La (b) tiene 28, igual que
v55b, por la sonda manual `GET /health` previa (04:34:47.454)
más las 6 sondas AutoBlur post-sesión. Las líneas extra son esas
sondas, no tráfico del cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v55: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `5ed50dbd…`
(sesión, mismo valor que v55). Sin filas nuevas tras la ventana.
**Igual que v55**: es el cambio deliberado de v43 (G-12) — el clon
v55 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v55

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (19,025/18,967 s vs 17,598/19,065 s en
v55 — ambos en rango), la 2ª absoluta (26,865/26,266 s vs
32,644/25,360 s — la (a) vuelve a la banda; la (b) sigue en banda,
a 0,926 s del borde), el silencio
([203,766, 204,766]/[204,583, 205,583] s vs [196,649, 197,649]/
[205,355, 206,355] s) y el `device_id` (mismo valor `5ed50dbd…`
3ª/4ª pasada, §3.12). Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en v56 — 3ª/4ª pasada

El `device_id` / `install_id` **se mantiene en
`5ed50dbd036fef0b03a9568c2b93cb87`** — 3ª/4ª pasada consecutiva
con el nuevo valor (antes `987207e7f69fd061bd1a01e929f990ea` en
v39–v54, 32 pasadas; cambio en v55). **Causa del cambio
VERIFICADA en v55**: la VM reinició a las 04:10:11 UTC entre
v54b y v55a y `/etc/machine-id` se regeneró en el arranque
(mtime 04:10:11, nuevo valor `9f661a6c…`). El `userdata-prev` de
la (a) — estado dejado por v55b — ya contiene `5ed50dbd…`, y el
cliente envió `5ed50dbd…` en esta pasada: el id se re-deriva en
cada arranque desde la identidad de la máquina, no se lee del
userData preservado (coherente con v55). **Pendiente:** la
función exacta de derivación (sha256/md5/sha1 del machine-id en
texto o bytes crudos y uuid5 con los 4 namespaces estándar NO
reproducen `5ed50dbd…`; el `main.js` 3.5.4 no contiene la
generación — probablemente vive en el renderer). G-13: causa
identificada y verificada; derivación exacta pendiente. Se vigila
en v57 (¿se mantiene `5ed50dbd…` 5ª/6ª pasada?).

## 4. Integridad

- `sesion-v55/` intacto (md5 asar y binario re-verificados
  idénticos a los de v56).
- Clones parados por PID exacto (5602, 6400); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v56-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v56-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v56/`)

- `informe-sesion-v56.md` (este informe), `logs/V56-passthrough/`,
  `logs/V56b-passthrough/`, `logs/probes-v56.txt`,
  `logs/probes-v56b.txt`, `logs/probes-autoblur-v56b.txt`,
  `logs/clon-sesion-v56.log`, `logs/clon-sesion-v56b.log`,
  `clon-sesion-v56.db`, `clon-sesion-v56b.db`,
  `logs/tmp/norm-v56a.txt`, `logs/tmp/norm-v56b.txt`.
- Scripts: `run-sesion-v56.sh`, `run-sesion-v56b.sh`,
  `start-clon-v56.sh`, `start-clon-v56b.sh`, `arranca-clon-v56b.py`,
  `probes-v56.sh`, `probes-v56b.py`, `probes-autoblur-v56b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
