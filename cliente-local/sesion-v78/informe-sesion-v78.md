# Sesión v78 del clon Dexter — cliente packed 3.5.4 contra el clon v77 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v77` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v77
(feed `.../prod`, **195 s**, passthrough) reproduce el patrón
conocido al completo en ambas pasadas:

- **(a) SIN `DEXTER_CLON_API_KEY`** (solo presencia): la clave fallback
  embebida del cliente pasa la puerta — manifiesto OTA ×2 con
  `main_mismatch` byte-idéntico al real, 1 POST
  `/v1/desktop/ui-updates` → 200 con el body real (`app_version`
  **3.5.4**), 1 POST `/v1/access/status` → 200, 48 B exactos,
  silencio en toda la ventana de observación.
- **(b) CON `DEXTER_CLON_API_KEY` = clave real** (solo en memoria/entorno
  del proceso, extraída del `main.js` 3.5.4 con el método de v20–v75,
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
`814798182372676509ec0bf69c7fb918` (v77, igual al inicio, al arrancar cada
pasada y al final — el parche v78 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v77
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,494 s,
gap (b) **19,034 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +27,606 s
(a) / **+24,926 s (b)** — la (a) DENTRO de la banda de observación
25,34–30,00 s (a 2,266 s del borde inferior); la (b) POR DEBAJO de la banda por 0,414 s — 5ª vez en la serie tras v39b, v52b, v72b y v75b; solo observación, decisión v24, se
vigila en v79.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [202,865, 203,865] s** y
**(b) [206,575, 207,575] s** — ambos por encima de 189 s con más
de 13 s de margen. Quincuagésima cuarta versión consecutiva (v25–v78) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v78 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` CAMBIA en v78 a
`f51f922c983a8d0dd08333cde6802dcd`** — 1ª pasada en (a), 2ª en (b)
(antes `e4c16dfd…` en v70–v77, 16 pasadas; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes
`5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54,
32 pasadas). Reinicio NUEVO de la VM en v78 (`/etc/machine-id`
con mtime 14:13:14, nuevo valor `b31d1327…` — reinicio ~14:12:58 UTC;
`uptime` 11 min a las 14:24:49 UTC). La función exacta de
derivación sigue NO VERIFICADA. G-13 sigue abierto (causa
verificada 5 veces, estabilidad en curso con el nuevo valor, no cierre).

**Sondas previas: (b) 13/13** — 13/13 idénticas a v77b (shas incluidos,
§1b; diff normalizado 0 salvo los contadores RL — `remaining` 599,
`reset` 60, bucket fresco por ejecución única — ver §3.13). Sondas (a):
12/12 con los valores de v77
(diff normalizado 0 salvo la cabecera de versión v76→v77 y los
`x-request-id` efímeros, más los timestamps).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_3768bcdc92b3` (a) y `proc_f770ccdd1aec` (b), sin `nohup … &`;
  parado al final **por PID exacto** (1975 (a), 2648 (b)) — sin
  `pkill -f` en ningún script de v78. El PID real del python se
  verificó con `ss -ltnp` (1975 / 2648, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V78-passthrough/userdata-prev/` y `logs/V78b-passthrough/userdata-prev/`).
- **`run-sesion-v78.sh` / `run-sesion-v78b.sh` hacen `cd` a `sesion-v78`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v78/`. `NOMBRE="V78-passthrough"` /
  `"V78b-passthrough"`, directorios de logs `logs/V78-passthrough/` y
  `logs/V78b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V77→V78` y `v77→v78`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v78-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v77`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v78.
- **Pasada (b), lanzador**: `arranca-clon-v78b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v77 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v78b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v76; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v78/` pre-montado por el primer intento de lanzamiento
(rechazado por el runtime, `restart drain in progress`): copiado de
`sesion-v77/` con `rsync -a --no-owner --no-group` (excluidos `logs/` y
`*.db`); ficheros renombrados v77→v78 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula, más el `sed` adicional `s/clon v76/clon v77/g` y
`Clon v76 propio` → `Clon v77 propio`, lección v64). Ese intento
arrancó el clon (14:13:10) y corrió las sondas (a) 12/12 (14:13:27),
y murió con el reinicio de la VM (~14:12:58–14:13:14 UTC, ver §3.12).
Verificación del montaje: `diff` de `find` idéntico
salvo los renombres v77→v78 (más los ficheros
`app-update.yml.v77-backup`/`v77-prod-used` heredados sin renombrar, y
`deriva-informe-v78.py`, propio de v78);
asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v77).
Los `logs/` y la DB del intento abortado se resetearon
(`logs/intento1-abortado/`) y todo se re-ejecutó desde cero en v78.
`sesion-v77/` intacto (los multisets de v77 se regeneraron frescos
desde sus `electron.log` para la comparación).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v78).

### 0.3 Textos heredados CORREGIDOS en v77 (lección v62)

La cabecera de `run-sesion-v78.sh` / `run-sesion-v78b.sh` y de
`probes-autoblur-v78b.py` ya dice **"(clon v77, …)"** — el texto
heredado "(clon v76, …)" de v77 se corrigió al derivar los scripts
(`sed s/clon v76/clon v77/g` sobre los 8 scripts de sesión;
también "Clon v76 propio" → "Clon v77 propio" en
`start-clon-v78.sh` / `start-clon-v78b.sh`; el clon real de v78
es v77: `server.py` md5
`814798182372676509ec0bf69c7fb918` verificado al arrancar cada
pasada y al final).

**Corrección v78 (lección v78): las cabeceras §2a/§2b del informe de
v77 llevaban las horas y PID reales de v77** (§2a: 13:43:03–13:46:36,
PID 38952; §2b: 13:47:30–13:51:03, PID 39697) — la lección v77 se
aplicó y el defecto de v75 no se repitió. En v78 las cabeceras
llevan las horas y PID reales de la sesión (§2a: 14:16:50–14:20:23,
PID 1975; §2b: 14:21:03–14:24:37, PID 2648).

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v77 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v78.sh` contra el clon v77 (PID 1975), 14:16:47 UTC.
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
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v77→v78,
timestamp de cierre) contra `probes-v77.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v76` → v77,
esperada por el bump, y los UUID de `x-request-id`).

### 1b. Sondas (b) — 13/13 idénticas a v77b

`probes-v78b.py` contra el clon v77 CON clave (PID 2648),
14:21:00 UTC (una sola ejecución — lección v66 aplicada, ver §3.13). `GET /` sin clave 401 38 B sha `d0161c4b`;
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
Diff normalizado contra `probes-v77b.txt`: **0 diferencias**
(salvo los contadores RL — `remaining` 599, `reset` 60, bucket fresco
por ejecución única, como en v77 —
ver §3.13).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 14:16:50–14:20:23 UTC (clon v77, PID 1975)

| Hora (UTC) | Evento |
|---|---|
| 14:16:47.590 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 14:16:47.608–14:16:47.884 | Sondas (a) 12/12 (ver §1a) |
| **14:16:59.466** | **1ª consulta manifiesto** (+9,112 s desde proxy_start 14:16:50.354) |
| 14:16:59.515 | `POST /v1/desktop/ui-updates` → 200 |
| 14:17:00.130 | `OPTIONS /v1/access/status` → 204 |
| 14:17:00.135 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **14:17:17.960** | **2ª consulta manifiesto** (+27,606 s; gap 18,494 s) |
| 14:20:19.612 | Última línea Chromium (+199,477 s tras el último POST) |
| 14:20:23 | fin.txt → silencio [202,865, 203,865] s |

### 2b. Pasada (b) — 14:21:03–14:24:37 UTC (clon v77 CON clave, PID 2648)

| Hora (UTC) | Evento |
|---|---|
| 14:20:59.995 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log (b), mía — ver §3.8) |
| 14:21:00.143–00.167 | Sondas (b) 13/13 (ver §1b; la sonda de manifiesto es 14:21:00.150) |
| **14:21:09.925** | **1ª consulta manifiesto** (+5,892 s desde proxy_start 14:21:04.033) |
| 14:21:09.962 | `POST /v1/desktop/ui-updates` → 200 |
| 14:21:10.414 | `OPTIONS /v1/access/status` → 204 |
| 14:21:10.425 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **14:21:28.959** | **2ª consulta manifiesto** (+24,926 s; gap 19,034 s) |
| 14:24:33.177 | Última línea Chromium (+202,752 s tras el último POST) |
| 14:24:37 | fin.txt → silencio [206,575, 207,575] s |
| 14:24:39.649–39.656 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v78 **y en v77/v76/v75/v74/v73/v66/v65/v64/v63/v62/v61/v60/v59/v58/v57/v56/v55/v54/v53/v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v77; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [202,865, 203,865] s, (b) [206,575, 207,575] s.
Ambos por encima de 189 s con más de 13 s de margen.
**Quincuagésima cuarta vez consecutiva** (v25–v78). Ancla proxy (última
línea Chromium − último POST): +199,477 s (a) / +202,752 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v78.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,494 s, (b) 19,034 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a). Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (9,112 / 5,892 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — (a) EN BANDA, (b) POR DEBAJO

2ª consulta absoluta: (a) +27,606 s — **dentro de la banda** de
observación 25,34–30,00 s (a 2,266 s del borde inferior).
Precedentes (a): v77a +29,642 s (a 4,302 s del borde inferior),
v76a +26,594 s (a 1,254 s del borde inferior),
v75a +27,331 s (a 1,991 s del borde inferior),
v74a +27,538 s (a 2,198 s del borde inferior),
v73a +26,642 s (a 1,302 s del borde inferior),
v72a +26,611 s (a 1,271 s del borde inferior),
v71a +26,886 s (a 1,546 s del borde inferior),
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
borde — el valor (a) más ajustado de la serie hasta v75), v56a +26,865 s
(a 1,525 s del borde), v55a +32,644 s (por encima de la banda por
2,644 s — 1ª vez que la (a) salía por arriba));
(b) +24,926 s — **POR DEBAJO de la banda** (por 0,414 s —
5ª vez en la serie tras v39b, v52b, v72b y v75b).
Precedentes (b): v77b +26,143 s (a 0,803 s del borde inferior —
se mantiene en banda tras volver en v76b),
v76b +26,310 s (a 0,970 s del borde inferior —
vuelve a la banda tras caer por debajo por 0,053 s en v75b),
v75b +25,287 s (POR DEBAJO de la banda por 0,053 s —
4ª vez en la serie tras v39b, v52b y v72b),
v74b +26,074 s (a 0,734 s del borde inferior —
se mantiene en banda tras volver en v73b),
v73b +26,051 s (a 0,711 s del borde inferior —
vuelve a la banda tras caer por debajo por 0,232 s en v72b),
v72b +25,108 s (POR DEBAJO de la banda por 0,232 s —
3ª vez en la serie tras v39b y v52b),
v71b +25,813 s (a 0,473 s del borde inferior),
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
v59b +26,312 s (a 0,972 s del borde inferior),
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
El gap (19,034 s en (b); 18,494 s en (a)) sigue en rango y es el único criterio. Se sigue
vigilando en v79.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`f51f922c…` en ambas (1ª pasada en (a), 2ª en (b), §3.12). `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 323,7 ms, access/status 209,7 ms.
(b): ui-updates 151,1 ms, access/status 138,8 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v77a/v77b:
idéntico salvo las 4 líneas de ruta (sesion-v77→sesion-v78).
Eventos proxy idénticos (7 en ambas, normalizados sin
timestamps/duraciones). Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v77.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 arranque/clave + 1 sonda manual
`GET /health` + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v77a** (una sola sonda manual
`GET /health` previa, 14:16:47.590). La (b) tiene 28, igual que
v77b (28) con la sonda manual `GET /health` previa (14:20:59.995,
mía, antes de las sondas — ver §3.13), y con las 6 sondas AutoBlur
post-sesión. Las líneas extra son esas sondas, no tráfico del
cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v77: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas en ambas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `f51f922c…`
(sesión, 1ª/2ª pasada con el nuevo valor, §3.12). Sin 3ª fila en
la (b): las sondas (b) se ejecutaron una sola vez en v78 (lección v66 aplicada, ver §3.13). Sin filas nuevas tras la ventana.
**Igual que v77**: es el cambio deliberado de v43 (G-12) — el clon
v77 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v77

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,494/19,034 s vs 18,480/18,456 s en
v77 — ambos en rango), la 2ª absoluta (27,606/24,926 s vs
29,642/26,143 s — la (a) baja a 2,266 s del borde
inferior tras los 4,302 s de v77a; la (b) CAE POR DEBAJO por
0,414 s — 5ª vez en la serie tras v39b, v52b, v72b y v75b), el silencio
([202,865, 203,865]/[206,575, 207,575] s vs [200,781, 201,781]/
[204,235, 205,235] s) y el `device_id` (**CAMBIA** a `f51f922c…`
1ª/2ª pasada, §3.12).
Sin regresión.

### 3.12 `device_id` / `install_id` CAMBIA en v78 — 1ª/2ª pasada con `f51f922c…`

El `device_id` / `install_id` **CAMBIA en v78 a
`f51f922c983a8d0dd08333cde6802dcd`** — 1ª pasada en (a), 2ª en (b)
(antes `e4c16dfdd9af4ba6d296e2f1a4e7c672` en v70–v77, 16 pasadas;
antes `5154008ed663fa6fa7867e6e273e9687` en
v65b–v69b, 9 pasadas; antes `b95bed3a314ff6ce6688a5f6d1dac4d2` en
v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas;
antes `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas).
Reinicio NUEVO en v78: la VM se reinició ~14:12:58 UTC
(`/etc/machine-id` con mtime 14:13:14, nuevo valor
`b31d1327d69448aab6fec32179c7757d`; `uptime` 11 min a las
14:24:49 UTC) y el `userdata-prev` de la pasada (b) ya
contiene `f51f922c…`, coherente con la re-derivación en cada
arranque desde la identidad de la máquina (causa verificada en
v55, v61, v65, v70 y v78).
**Pendiente:** la función exacta de derivación (sha256/md5/sha1 del
machine-id en texto o bytes crudos y uuid5 con los 4 namespaces
estándar NO reproducen el valor — verificado en v61 con el par
anterior y en v70 con el par nuevo; el `main.js` 3.5.4 no contiene
la generación — probablemente vive en el renderer). G-13: causa
identificada y verificada (quinta vez); derivación exacta
pendiente; estabilidad en curso (1ª/2ª pasada), no cierre. Se
vigila en v79 (¿se mantiene `f51f922c…` 3ª/4ª pasada?).

### 3.13 Sin incidencia de harness en v78

Sin incidencia en v78: las sondas (b) se ejecutaron **una sola
vez**, con `python3 probes-v78b.py` sin redirigir (lección v66
aplicada — el script escribe él mismo `logs/probes-v78b.txt`
vía `OUT`; redirigir duplicaría la cabecera, como en v66).
13/13, shas idénticos a v77b; diff normalizado 0 salvo los
contadores RL (`remaining` 599, `reset` 60 — bucket fresco por
ejecución única, como en v77).
El log del clon (b) suma 28 líneas (2 arranque/clave + 1 sonda manual
`GET /health` previa (14:20:59.995, mía, antes de las sondas) + 13 sondas +
5 sesión + 6 AutoBlur post-sesión) y la DB `clon-sesion-v78b.db` tiene
2 filas `sesion_acceso` (1 CHUNKED `07d4b22b…` de las sondas + 1 de
la sesión). Reinicio de la VM en v78 (ver §3.12); el primer intento
de lanzamiento murió con ese reinicio (sus logs/DB se resetearon a
`logs/intento1-abortado/` y todo se re-ejecutó desde cero); sin
incidencia de harness durante las sesiones.

## 4. Integridad

- `sesion-v77/` intacto (md5 asar y binario re-verificados
  idénticos a los de v78).
- Clones parados por PID exacto (1975, 2648); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v78-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v78-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v78/`)

- `informe-sesion-v78.md` (este informe), `logs/V78-passthrough/`,
  `logs/V78b-passthrough/`, `logs/probes-v78.txt`,
  `logs/probes-v78b.txt`, `logs/probes-autoblur-v78b.txt`,
  `clon-sesion-v78.log`, `logs/clon-sesion-v78b.log`,
  `clon-sesion-v78.db`, `clon-sesion-v78b.db`,
  `logs/tmp/norm-v78a.txt`, `logs/tmp/norm-v78b.txt`.
- Scripts: `run-sesion-v78.sh`, `run-sesion-v78b.sh`,
  `start-clon-v78.sh`, `start-clon-v78b.sh`, `arranca-clon-v78b.py`,
  `probes-v78.sh`, `probes-v78b.py`, `probes-autoblur-v78b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
