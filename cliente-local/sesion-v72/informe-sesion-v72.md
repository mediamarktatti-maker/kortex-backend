# Sesión v72 del clon Dexter — cliente packed 3.5.4 contra el clon v71 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v71` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v71
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v71,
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
`64014cb18ebede195ff57abf89feaa4a` (v71, igual al inicio, al arrancar cada
pasada y al final — el parche v72 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v71
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 19,119 s,
gap (b) **18,933 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,611 s
(a) / **+25,108 s (b)** — la (a) DENTRO de la banda de observación
25,34–30,00 s (a 1,271 s del borde inferior); la (b) POR DEBAJO de
la banda por 0,232 s (3ª vez en la serie tras v39b y v52b) — solo
observación, decisión v24, se vigila en v73.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [204,883, 205,883] s** y
**(b) [205,546, 206,546] s** — ambos por encima de 189 s con más
de 15 s de margen. Cuadragésima octava versión consecutiva (v25–v72) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v71 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`e4c16dfdd9af4ba6d296e2f1a4e7c672`** — 5ª pasada en (a), 6ª en (b)
(3ª/4ª pasada en v71a/v71b; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes
`5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54,
32 pasadas). Sin reinicio nuevo de la VM en v72 (`/etc/machine-id`
con mtime 09:35:59, valor `6d09508d…` — el mismo reinicio de v70;
`uptime` 1 h 19 min a las 10:55:29 UTC). La función exacta de
derivación sigue NO VERIFICADA. G-13 sigue abierto (causa
verificada 4 veces, estabilidad en curso, no cierre).

**Sondas previas: (b) 13/13** — 13/13 idénticas a v71b (shas incluidos,
§1b; diff normalizado 0 salvo los contadores RL — `remaining` 599,
`reset` 60, bucket fresco por ejecución única — ver §3.13). Sondas (a):
12/12 con los valores de v71
(diff normalizado 0 salvo la cabecera de versión v70→v71 y los
`x-request-id` efímeros, más los timestamps).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_bf621ed0cd6c` (a) y `proc_04c139200d0a` (b), sin `nohup … &`;
  parado al final **por PID exacto** (13492 (a), 14152 (b)) — sin
  `pkill -f` en ningún script de v72. El PID real del python se
  verificó con `ss -ltnp` (13492 / 14152, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V72-passthrough/userdata-prev/` y `logs/V72b-passthrough/userdata-prev/`).
- **`run-sesion-v72.sh` / `run-sesion-v72b.sh` hacen `cd` a `sesion-v72`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v72/`. `NOMBRE="V72-passthrough"` /
  `"V72b-passthrough"`, directorios de logs `logs/V72-passthrough/` y
  `logs/V72b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V71→V72` y `v71→v72`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v72-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v71`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v72.
- **Pasada (b), lanzador**: `arranca-clon-v72b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v71 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v72b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v71; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v72/` copiado de `sesion-v71/` con
`rsync -a --no-owner --no-group` (excluidos `logs/` y `*.db`;
el informe de sesión se reescribe fresco
en v72); ficheros renombrados v71→v72 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula, más el `sed` adicional `s/clon v70/clon v71/g` y
`Clon v70 propio` → `Clon v71 propio`, lección v62). Verificación
del montaje: `diff` de `find` idéntico
salvo los renombres v71→v72 (y `deriva-informe-v72.py`, propio de v72);
asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v71).
`sesion-v71/` intacto (sus ficheros `logs/tmp/norm-v71a.txt` y
`norm-v71b.txt` solo se leyeron para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v72).

### 0.3 Textos heredados CORREGIDOS en v72 (lección v62)

La cabecera de `run-sesion-v72.sh` / `run-sesion-v72b.sh` y de
`probes-autoblur-v72b.py` ya dice **"(clon v71, …)"** — el texto
heredado "(clon v70, …)" de v71 se corrigió al derivar los scripts
(`sed s/clon v70/clon v71/g` sobre los 8 scripts de sesión;
también "Clon v70 propio" → "Clon v71 propio" en
`start-clon-v72.sh` / `start-clon-v72b.sh`; el clon real de v72
es v71: `server.py` md5
`64014cb18ebede195ff57abf89feaa4a` verificado al arrancar cada
pasada y al final).

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v71 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v72.sh` contra el clon v71 (PID 13492), 10:47:15 UTC.
Manifiesto 65.621 B md5 `236079a2…`; latest.yml 357 B md5
`be883356…`; `GET /` sin clave 401 38 B `MISSING_API_KEY`;
`GET /v1/me` sin clave 401; `GET /` con clave test 404 (puerta por
presencia); `access/status` cuerpo inválido 400 `bad_body`;
`ui-updates {}` 400 `VALIDATION_FAILED` 1.167 B; OPTIONS sin Origin
400 `Invalid Preflight Request` 25 B; `screen-watchtest` 404;
`access/status` CHUNKED válido 200 48 B exactos.
Envelope ×2: `POST /api/4512100240130048/envelope/ {}` con clave test
→ **401 99 B Sentry exacto** y sin clave → **401 99 B** (cambio
deliberado v43, G-12, igual que en v59).
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v71→v72,
timestamp de cierre) contra `probes-v71.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v70` → v71,
esperada por el bump, y los UUID de `x-request-id`).

### 1b. Sondas (b) — 13/13 idénticas a v71b

`probes-v72b.py` contra el clon v71 CON clave (PID 14152),
10:51:27 UTC (una sola ejecución — lección v66 aplicada, ver §3.13). `GET /` sin clave 401 38 B sha `d0161c4b`;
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
Diff normalizado contra `probes-v71b.txt`: **0 diferencias**
(salvo los contadores RL — `remaining` 599, `reset` 60, bucket fresco
por ejecución única, como en v71 —
ver §3.13).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 10:18:55–10:22:28 UTC (clon v71, PID 8628)

| Hora (UTC) | Evento |
|---|---|
| 10:47:12.223 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 10:47:15.241–15.504 | Sondas (a) 12/12 (ver §1a) |
| **10:47:32.512** | **1ª consulta manifiesto** (+7,492 s desde proxy_start 10:47:25.020) |
| 10:47:32.552 | `POST /v1/desktop/ui-updates` → 200 |
| 10:47:33.104 | `OPTIONS /v1/access/status` → 204 |
| 10:47:33.117 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **10:47:51.631** | **2ª consulta manifiesto** (+26,611 s; gap 19,119 s) |
| 10:50:54.362 | Última línea Chromium (+201,245 s tras el último POST) |
| 10:50:58 | fin.txt → silencio [204,883, 205,883] s |

### 2b. Pasada (b) — 10:24:16–10:27:49 UTC (clon v71 CON clave, PID 9440)

| Hora (UTC) | Evento |
|---|---|
| 10:51:27.306–27.348 | Sondas (b) 13/13 (ver §1b; la sonda de manifiesto es 10:51:27.318) |
| **10:51:35.775** | **1ª consulta manifiesto** (+6,175 s desde proxy_start 10:51:29.600) |
| 10:51:35.804 | `POST /v1/desktop/ui-updates` → 200 |
| 10:51:36.451 | `OPTIONS /v1/access/status` → 204 |
| 10:51:36.454 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **10:51:54.708** | **2ª consulta manifiesto** (+25,108 s; gap 18,933 s) |
| 10:54:58.770 | Última línea Chromium (+202,316 s tras el último POST) |
| 10:55:02 | fin.txt → silencio [205,546, 206,546] s |
| 10:55:05.833–05.845 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v72 **y en v71/v70/v66/v65/v64/v63/v62/v61/v60/v59/v58/v57/v56/v55/v54/v53/v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v71; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [204,883, 205,883] s, (b) [205,546, 206,546] s.
Ambos por encima de 189 s con más de 15 s de margen.
**Cuadragésima octava vez consecutiva** (v25–v72). Ancla proxy (última
línea Chromium − último POST): +201,245 s (a) / +202,316 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v72.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 19,119 s, (b) 18,933 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a). Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (7,492 / 6,175 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — (a) y (b) EN BANDA

2ª consulta absoluta: (a) +26,611 s — **dentro de la banda** de
observación 25,34–30,00 s (a 1,271 s del borde inferior).
Precedentes (a): v71a +26,886 s (a 1,546 s del borde inferior),
v70a +28,915 s (a 1,085 s del borde SUPERIOR),
v69a +25,767 s (a 0,427 s del borde inferior),
v68a +27,213 s (a 1,873 s del borde inferior),
v67a +28,323 s (a 1,677 s del borde SUPERIOR —
segunda (a) más cercana al borde superior tras v61a +29,326 s),
v66a +26,592 s (a 1,252 s del borde inferior —
vuelve a banda tras caer por debajo por 0,049 s en v65a),
v65a +25,291 s (POR DEBAJO de la banda por 0,049 s
— 1ª (a) por debajo), v64a +27,295 s (a 1,955 s del borde inferior),
v63a +26,705 s (a 1,365 s del borde inferior),
v62a +27,094 s (a 1,754 s del borde inferior),
v61a +29,326 s (a 0,674 s del borde SUPERIOR — la (a) más cercana
al borde superior de la serie), v60a +27,663 s (a 2,323 s del
borde inferior), v59a +25,998 s (a 0,658 s del borde), v58a
+26,424 s (a 1,084 s del borde), v57a +25,417 s (a 0,077 s del
borde — el valor (a) más ajustado de la serie hasta v71), v56a +26,865 s
(a 1,525 s del borde), v55a +32,644 s (por encima de la banda por
2,644 s — 1ª vez que la (a) salía por arriba));
(b) +25,108 s — **POR DEBAJO de la banda por 0,232 s** (3ª vez en la
serie tras v39b +25,184 s y v52b +24,903 s — solo observación,
decisión v24, sin re-apertura).
Precedentes (b): v71b +25,813 s (a 0,473 s del borde inferior),
v70b +25,799 s (a 0,459 s del borde inferior),
v69b +25,410 s (a 0,070 s del borde inferior —
segundo valor (b) más ajustado de la serie tras v55b +25,360 s),
v68b +26,318 s (a 0,978 s del borde inferior),
v67b +25,895 s (a 0,555 s del borde inferior),
v66b +25,659 s (a 0,319 s del borde inferior),
v65b +27,421 s (a 2,081 s del borde inferior),
v64b +25,968 s (a 0,628 s del borde inferior),
v63b +26,584 s (a 1,244 s del borde inferior),
v62b +26,426 s (a 1,086 s del borde inferior),
v61b +25,800 s (a 0,460 s del borde inferior),
v60b +26,133 s (a 0,793 s del borde inferior),
v58b +25,646 s (a 0,306 s del borde inferior),
v57b +25,896 s (a 0,556 s del borde inferior),
v56b +26,266 s (a 0,926 s del borde inferior),
v55b +25,360 s (a 0,020 s del borde — el valor más
ajustado de la serie), v54b +25,908 s (a 0,568 s del borde), v53b
+25,740 s (a 0,400 s del borde),
v52b +24,903 s (por debajo de la banda por 0,437 s — 2ª vez);
v51b +26,037 s (a 0,697 s del borde), v50b +27,543 s (a 2,203 s),
v49b +25,469 s (a 0,129 s), v48b +25,390 s (a 0,050 s),
v47b +25,499 s (a 0,159 s), v46b +26,037 s (a 0,697 s),
v45b +25,795 s (a 0,455 s), v44b +27,278 s, v43b +25,562 s
(a 0,222 s del borde), v42b +27,020 s, v41b +26,766 s,
v40b +26,179 s, v39b +25,184 s (por debajo de la banda — 1ª vez).
El gap (18,933 s en (b); 19,119 s en (a)) sigue en rango y es el único criterio. Se sigue
vigilando en v73.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`e4c16dfd…` en ambas (5ª pasada en (a), 6ª en (b), §3.12). `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 147,1 ms, access/status 102,0 ms.
(b): ui-updates 377,6 ms, access/status 175,2 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v71a/v71b:
idéntico salvo las 4 líneas de ruta (sesion-v71→sesion-v72).
Eventos proxy idénticos (7 en ambas, normalizados sin
timestamps/duraciones). Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v71.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 27 líneas (2 arranque/clave + 13 sondas + 5 sesión
+ 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v71a** (una sola sonda manual
`GET /health` previa, 10:47:12.223). La (b) tiene 27, igual que
v71b (ejecución única de sondas — lección v66 aplicada, ver §3.13),
sin sonda manual `GET /health` previa y con las 6 sondas AutoBlur
post-sesión. Las líneas extra son esas sondas, no tráfico del
cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v71: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas en ambas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `e4c16dfd…`
(sesión, 5ª/6ª pasada con el nuevo valor, §3.12). Sin 3ª fila en
la (b): las sondas (b) se ejecutaron una sola vez en v72 (lección v66 aplicada, ver §3.13). Sin filas nuevas tras la ventana.
**Igual que v71**: es el cambio deliberado de v43 (G-12) — el clon
v71 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v71

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (19,119/18,933 s vs 18,802/19,013 s en
v71 — ambos en rango), la 2ª absoluta (26,611/25,108 s vs
26,886/25,813 s — la (a) baja a 1,271 s del borde
inferior tras los 1,546 s de v71a; la (b) cae POR DEBAJO de la banda
por 0,232 s tras los 0,473 s del borde inferior de v71b), el silencio
([204,883, 205,883]/[205,546, 206,546] s vs [204,159, 205,159]/
[205,427, 206,427] s) y el `device_id` (**SE MANTIENE** en `e4c16dfd…`
5ª/6ª pasada, §3.12).
Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en v72 — 5ª/6ª pasada con `e4c16dfd…`

El `device_id` / `install_id` **SE MANTIENE en
`e4c16dfdd9af4ba6d296e2f1a4e7c672`** — 5ª pasada en (a), 6ª en (b)
(3ª/4ª pasada en v71a/v71b; antes `5154008ed663fa6fa7867e6e273e9687` en
v65b–v69b, 9 pasadas; antes `b95bed3a314ff6ce6688a5f6d1dac4d2` en
v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas;
antes `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas).
Sin reinicio nuevo en v72: la VM no se reinició desde las 09:35:59 UTC
(`/etc/machine-id` con mtime 09:35:59, mismo valor
`6d09508dff164e47ae61e8b7aebc5adc`; `uptime` 1 h 19 min a las
10:55:29 UTC) y el `userdata-prev` de la pasada (b) ya
contiene `e4c16dfd…`, coherente con la re-derivación en cada
arranque desde la identidad de la máquina (causa verificada en
v55, v61, v65 y v70).
**Pendiente:** la función exacta de derivación (sha256/md5/sha1 del
machine-id en texto o bytes crudos y uuid5 con los 4 namespaces
estándar NO reproducen el valor — verificado en v61 con el par
anterior y en v70 con el par nuevo; el `main.js` 3.5.4 no contiene
la generación — probablemente vive en el renderer). G-13: causa
identificada y verificada (cuarta vez); derivación exacta
pendiente; estabilidad en curso (5ª/6ª pasada), no cierre. Se
vigila en v73 (¿se mantiene `e4c16dfd…` 7ª/8ª pasada?).

### 3.13 Sin incidencia de harness en v72

Sin incidencia en v72: las sondas (b) se ejecutaron **una sola
vez**, con `python3 probes-v72b.py` sin redirigir (lección v66
aplicada — el script escribe él mismo `logs/probes-v72b.txt`
vía `OUT`; redirigir duplicaría la cabecera, como en v66).
13/13, shas idénticos a v71b; diff normalizado 0 salvo los
contadores RL (`remaining` 599, `reset` 60 — bucket fresco por
ejecución única, como en v71).
El log del clon (b) suma 27 líneas (2 arranque/clave + 13 sondas +
5 sesión + 6 AutoBlur post-sesión — sin sonda manual `GET /health`
previa, como en v71b) y la DB `clon-sesion-v72b.db` tiene
2 filas `sesion_acceso` (1 CHUNKED `07d4b22b…` de las sondas + 1 de
la sesión). Sin reinicio de la VM en v72 (ver §3.12); sin incidencia de harness durante las sesiones.

## 4. Integridad

- `sesion-v71/` intacto (md5 asar y binario re-verificados
  idénticos a los de v72).
- Clones parados por PID exacto (13492, 14152); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v72-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v72-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v72/`)

- `informe-sesion-v72.md` (este informe), `logs/V72-passthrough/`,
  `logs/V72b-passthrough/`, `logs/probes-v72.txt`,
  `logs/probes-v72b.txt`, `logs/probes-autoblur-v72b.txt`,
  `clon-sesion-v72.log`, `logs/clon-sesion-v72b.log`,
  `clon-sesion-v72.db`, `clon-sesion-v72b.db`,
  `logs/tmp/norm-v72a.txt`, `logs/tmp/norm-v72b.txt`.
- Scripts: `run-sesion-v72.sh`, `run-sesion-v72b.sh`,
  `start-clon-v72.sh`, `start-clon-v72b.sh`, `arranca-clon-v72b.py`,
  `probes-v72.sh`, `probes-v72b.py`, `probes-autoblur-v72b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
