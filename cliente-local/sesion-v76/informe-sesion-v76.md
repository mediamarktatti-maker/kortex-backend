# Sesión v76 del clon Dexter — cliente packed 3.5.4 contra el clon v75 (feed `.../prod`, AutoBlur en frío, DUR=195)

## Veredicto

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (el mismo construido en v20: `packed/` copiado de
`sesion-v75` con `rsync -a --no-owner --no-group`, `app.asar` md5
`a33e5397c9acb2d3104e779c8694d2d7`, 56.256.975 B; binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a`) contra el clon v75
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
`9549cd0fe62b13ddfdff89cdc3d0cea0` (v75, igual al inicio, al arrancar cada
pasada y al final — el parche v76 se aplicará DESPUÉS de las sesiones).

**AutoBlur en frío: el cliente 3.5.4 NO intenta nada.** Cero
`auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas pasadas),
cero `/v1/auto-blur/*` en los logs del clon de ambas pasadas (ventana de sesión y log completo, salvo mis 6 sondas post-sesión en (b)), cero filas nuevas en BD.
La rama 404 NestJS deliberada del clon **no llega a ejercitarse por el
cliente** — pero se re-verificó por sonda directa (§3.9): B265–B268 → 404 NestJS exacto con la clave 3.5.4, shas idénticos a v20–v75
(`939e19a6`, `49f86dea`, `99284e92`, `49cc7f60`). B269
`POST /v1/billing/blur-hours` → 404 NestJS 94 B sha `00c4992f`;
C07 `GET /v1/commerce/products` → 404 NestJS 92 B sha `5f82b1bb`.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gap (a) 18,820 s,
gap (b) **18,904 s** — ambos > 17,5 s, y el mínimo de la serie sigue
siendo 17,539 s (v24a). La 2ª consulta absoluta cae en +26,594 s
(a) / **+26,310 s (b)** — ambas DENTRO de la banda de observación
25,34–30,00 s (la (a) a 1,254 s del borde inferior; la (b) a 0,970 s
del borde inferior — la (b) VUELVE A LA BANDA tras caer por debajo
por 0,053 s en v75b); solo observación, decisión v24, se
vigila en v77.

**Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS con DUR=195 (ver §3.2).**
El método fin.txt − último POST da **(a) [204,026, 205,026] s** y
**(b) [204,437, 205,437] s** — ambos por encima de 189 s con más
de 15 s de margen. Quincuagésima segunda versión consecutiva (v25–v76) en que el literal
se establece en las dos pasadas. El invariante de ventana (cero
peticiones tras el último POST, Electron vivo en los 14
muestreos) se mantiene. Sin incidencia de harness en v76 (la fecha
hardcodeada de `analiza-sesion.py` ya es 2026-12-07 desde v44).

**Seguimiento (§3.12): el `device_id` / `install_id` SE MANTIENE en
`e4c16dfdd9af4ba6d296e2f1a4e7c672`** — 13ª pasada en (a), 14ª en (b)
(11ª/12ª pasada en v75a/v75b; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
`b95bed3a…` en v61–v65a, 9 pasadas; antes
`5ed50dbd…` en v55–v60, 12 pasadas; antes `987207e7…` en v39–v54,
32 pasadas). Sin reinicio nuevo de la VM en v76 (`/etc/machine-id`
con mtime 09:35:59, valor `6d09508d…` — el mismo reinicio de v70;
`uptime` 3 h 45 min a las 13:21:18 UTC). La función exacta de
derivación sigue NO VERIFICADA. G-13 sigue abierto (causa
verificada 4 veces, estabilidad en curso, no cierre).

**Sondas previas: (b) 13/13** — 13/13 idénticas a v75b (shas incluidos,
§1b; diff normalizado 0 salvo los contadores RL — `remaining` 599,
`reset` 60, bucket fresco por ejecución única — ver §3.13). Sondas (a):
12/12 con los valores de v75
(diff normalizado 0 salvo la cabecera de versión v74→v75 y los
`x-request-id` efímeros, más los timestamps).

## 0. Montaje

- **Clon arrancado en primer plano de `muse.exec`** (sesiones
  `proc_79671b7a552b` (a) y `proc_63771e4a8ee6` (b), sin `nohup … &`;
  parado al final **por PID exacto** (34104 (a), 34838 (b)) — sin
  `pkill -f` en ningún script de v76. El PID real del python se
  verificó con `ss -ltnp` (34104 / 34838, proceso `python3`
  directo, sin subshell).
- **Proxy** `sesion-v3/proxy.py` en 18084, escenario `passthrough.json`
  (`{"access": []}`), sin shim. Xvfb :99. userData fresco
  (`~/.config/Dexter` borrado antes de cada run; copia previa en
  `logs/V76-passthrough/userdata-prev/` y `logs/V76b-passthrough/userdata-prev/`).
- **`run-sesion-v76.sh` / `run-sesion-v76b.sh` hacen `cd` a `sesion-v76`**
  antes de lanzar Electron (lección v10): `main.js` resolvió
  `.env.local` respecto a `sesion-v76/`. `NOMBRE="V76-passthrough"` /
  `"V76b-passthrough"`, directorios de logs `logs/V76-passthrough/` y
  `logs/V76b-passthrough/` — el `sed` se aplicó en dos
  pasadas (`V75→V76` y `v75→v76`), así que la `V` mayúscula quedó
  bien desde el montaje (lección v46 aplicada, sin renombre manual).
- **`app-update.yml`** cambiado a `http://127.0.0.1:18087/prod` para las
  dos sesiones y **restaurado después** (`diff` contra
  `app-update.yml.v76-backup`, que fija `http://127.0.0.1:18087/updater`,
  limpio, ver §6). **Lección v31–v43 APLICADA: el cambio a `.../prod` se
  hizo ANTES de arrancar la primera pasada** (al copiar `packed/` de
  `sesion-v75`); el primer `ui-updates` de la pasada (a) llevó
  `channel: "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'`
  desde el primer intento — sin repetición necesaria en v76.
- **Pasada (b), lanzador**: `arranca-clon-v76b.py` extrae la clave real
  del `main.js` **3.5.4** con el método de v20–v75 (ver §0.1),
  sha256[:8] `933ad702` (verificado en el log de arranque).

### 0.1 La clave real (solo en memoria)

`arranca-clon-v76b.py` extrae la clave fallback del `main.js` 3.5.4
con el método de v20: busca `-----BEGIN PUBLIC KEY-----`, toma el
segmento de 2.000 caracteres y casa `Y1 = "<clave>"`. El log de
arranque registra solo `sha256[:8]=933ad702 == 933ad702 esperado:
True` y `longitud=14`; **el valor NUNCA se imprime ni se escribe en
ningún fichero** (misma regla que en v20–v75; es la clave compartida
embebida en el cliente, no una credencial de javier).

### 0.2 Montaje sin incidencia (lección v38 aplicada)

`sesion-v76/` copiado de `sesion-v75/` con
`rsync -a --no-owner --no-group` (excluidos `logs/` y `*.db`;
el informe de sesión se reescribe fresco
en v76); ficheros renombrados v75→v76 y `sed -i`
sobre los scripts (sin `sed > mismo-fichero`, dos pasadas para la
`V` mayúscula, más el `sed` adicional `s/clon v74/clon v75/g` y
`Clon v74 propio` → `Clon v75 propio`, lección v64). Verificación
del montaje: `diff` de `find` idéntico
salvo los renombres v75→v76 (y `deriva-informe-v76.py`, propio de v76);
asar md5
`a33e5397c9acb2d3104e779c8694d2d7`, binario Dexter md5
`272f33ab818d012fe1ca0bfafb8f1a8a` (idénticos a v75).
`sesion-v75/` intacto (sus ficheros `logs/tmp/norm-v75a.txt` y
`norm-v75b.txt` solo se leyeron para la comparación de multisets).
**Lección v43 aplicada: `logs/` creado en el montaje antes de
arrancar el clon** — el `tee` de la pasada (a) funcionó a la primera.
`analiza-sesion.py` ya fija `datetime(2026, 12, 7, …)` desde v44
(lección v44 aplicada: sin incidencia de fecha en v76).

### 0.3 Textos heredados CORREGIDOS en v76 (lección v62)

La cabecera de `run-sesion-v76.sh` / `run-sesion-v76b.sh` y de
`probes-autoblur-v76b.py` ya dice **"(clon v75, …)"** — el texto
heredado "(clon v74, …)" de v75 se corrigió al derivar los scripts
(`sed s/clon v74/clon v75/g` sobre los 8 scripts de sesión;
también "Clon v74 propio" → "Clon v75 propio" en
`start-clon-v76.sh` / `start-clon-v76b.sh`; el clon real de v76
es v75: `server.py` md5
`9549cd0fe62b13ddfdff89cdc3d0cea0` verificado al arrancar cada
pasada y al final).

**Corrección v76 (lección v76): las cabeceras §2a/§2b del informe de
v75 quedaron con las horas y PID de v74** (11:41:35–11:45:08,
PID 22088; 11:45:39–11:49:12, PID 22767) porque el par SPECIFIC del
deriva no casó tras el desplazamiento genérico (su OLD decía
"clon v73" cuando el texto ya era "clon v74"). En v76 las cabeceras
llevan las horas y PID reales de la sesión (§2a: 13:12:58–13:16:31,
PID 34104; §2b: 13:17:26–13:20:59, PID 34838). El defecto de v75 no
afecta a ninguna cifra medida — solo a esas dos cabeceras.

## 1. Sondas previas a las sesiones

### 1a. Sondas (a) — 12/12 con los valores de v75 (diff normalizado 0 salvo etiquetas y request-ids)

`probes-v76.sh` contra el clon v75 (PID 34104), 13:12:55 UTC.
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
Diff normalizado (request-ids efímeros, `Date`, etiqueta de versión v75→v76,
timestamp de cierre) contra `probes-v75.txt`: **0 diferencias de fondo**
(solo la cabecera `X-Dexter-Clon: dexter-clon-backend-v74` → v75,
esperada por el bump, y los UUID de `x-request-id`).

### 1b. Sondas (b) — 13/13 idénticas a v75b

`probes-v76b.py` contra el clon v75 CON clave (PID 34838),
13:17:22 UTC (una sola ejecución — lección v66 aplicada, ver §3.13). `GET /` sin clave 401 38 B sha `d0161c4b`;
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
Diff normalizado contra `probes-v75b.txt`: **0 diferencias**
(salvo los contadores RL — `remaining` 599, `reset` 60, bucket fresco
por ejecución única, como en v75 —
ver §3.13).

## 2. Cronología de cada pasada (log del clon)

### 2a. Pasada (a) — 13:12:58–13:16:31 UTC (clon v75, PID 34104)

| Hora (UTC) | Evento |
|---|---|
| 13:12:50.158 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log, no tráfico del cliente — ver §3.8) |
| 13:12:55.141–55.487 | Sondas (a) 12/12 (ver §1a) |
| **13:13:06.260** | **1ª consulta manifiesto** (+7,774 s desde proxy_start 13:12:58.486) |
| 13:13:06.346 | `POST /v1/desktop/ui-updates` → 200 |
| 13:13:06.967 | `OPTIONS /v1/access/status` → 204 |
| 13:13:06.974 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **13:13:25.080** | **2ª consulta manifiesto** (+26,594 s; gap 18,820 s) |
| 13:16:28.107 | Última línea Chromium (+201,133 s tras el último POST) |
| 13:16:31 | fin.txt → silencio [204,026, 205,026] s |

### 2b. Pasada (b) — 13:17:26–13:20:59 UTC (clon v75 CON clave, PID 34838)

| Hora (UTC) | Evento |
|---|---|
| 13:17:18.937 | Sonda manual previa: `GET /health` contra el clon (línea extra en el log (b), mía — ver §3.8) |
| 13:17:22.910–22.945 | Sondas (b) 13/13 (ver §1b; la sonda de manifiesto es 13:17:22.920) |
| **13:17:34.055** | **1ª consulta manifiesto** (+7,406 s desde proxy_start 13:17:26.649) |
| 13:17:34.085 | `POST /v1/desktop/ui-updates` → 200 |
| 13:17:34.553 | `OPTIONS /v1/access/status` → 204 |
| 13:17:34.563 | `POST /v1/access/status` → 200, 48 B (último POST) |
| **13:17:52.959** | **2ª consulta manifiesto** (+26,310 s; gap 18,904 s) |
| 13:20:56.264 | Última línea Chromium (+201,701 s tras el último POST) |
| 13:20:59 | fin.txt → silencio [204,437, 205,437] s |
| 13:21:08.598–08.605 | Sondas AutoBlur post-sesión 6/6 (§3.9) |

## 3. Análisis

### 3.1 Manifiesto OTA ×2 — SÍ (a y b)

Manifiesto 65.621 B md5 `236079a2…` en las dos consultas de cada
pasada (log del clon; el manifiesto va fuera del proxy — 0
manifiestos en `proxy.ndjson` en v76 **y en v75/v74/v73/v66/v65/v64/v63/v62/v61/v60/v59/v58/v57/v56/v55/v54/v53/v52/v51/v50/v49/v48/v47/v46/v45/v44/v43/v42/v41/v40/v39/v38/v37/v36/v35/v34**,
comportamiento establecido). `state.json` final en ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
(idéntico a v75; también en los `userdata-prev`).

### 3.2 Silencio ≥189 s — ESTABLECIDO EN AMBAS PASADAS

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo): (a) [204,026, 205,026] s, (b) [204,437, 205,437] s.
Ambos por encima de 189 s con más de 15 s de margen.
**Quincuagésima segunda vez consecutiva** (v25–v76). Ancla proxy (última
línea Chromium − último POST): +201,133 s (a) / +201,701 s (b);
mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada. Detalle en `silencio-189-v76.md`.

### 3.3 Gap 1ª → 2ª consulta manifiesto — en rango, sin aviso

Gap (a) 18,820 s, (b) 18,904 s — ambos > 17,5 s (criterio
principal y único, decisión v24). El mínimo de la serie sigue
17,539 s (v24a). Clasificación v19 CONFIRMADA, no se reabre. La 1ª consulta es
jitter puro de arranque (7,774 / 7,406 s); la 2ª es la observación.

### 3.4 Segundas consultas absolutas — (a) y (b) EN BANDA

2ª consulta absoluta: (a) +26,594 s — **dentro de la banda** de
observación 25,34–30,00 s (a 1,254 s del borde inferior).
Precedentes (a): v75a +27,331 s (a 1,991 s del borde inferior),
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
(b) +26,310 s — **dentro de la banda** (a 0,970 s del borde
inferior — vuelve a la banda tras caer por debajo por 0,053 s en v75b).
Precedentes (b): v75b +25,287 s (POR DEBAJO de la banda por 0,053 s —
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
El gap (18,904 s en (b); 18,820 s en (a)) sigue en rango y es el único criterio. Se sigue
vigilando en v77.

### 3.5 `ui-updates` 200 con body real — SÍ (a y b)

`POST /v1/desktop/ui-updates` → 200 en ambas pasadas con
`app_version` 3.5.4, `channel: "prod"`, `reason: 'main_mismatch'`,
364 ficheros, 52.408.703 bytes; `install_id`/`device_id`
`e4c16dfd…` en ambas (13ª pasada en (a), 14ª en (b), §3.12). `access/status` → 200, 48 B exactos
(`{"ok":true,"unlocked":true,"gate_enabled":false}`).

### 3.6 Latencias — sin outlier con efecto

Medidas por el proxy (`proxy.ndjson`, `dur_ms` de la respuesta):
(a): ui-updates 245,5 ms, access/status 126,0 ms.
(b): ui-updates 215,2 ms, access/status 148,5 ms.
En línea con la serie (máximo ui-updates 551,8 ms de v38b).
Sin outlier con efecto en el veredicto.

### 3.7 `electron.log` — 94 líneas, multiset idéntico (ordenado)

`electron.log` 94 líneas (92 no vacías) en ambas pasadas;
`[ota] UI update doesn't fit this app { id:
'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }`;
26 líneas ERROR, 0 sentry, `music warmup skipped` 1, en ambas.
Multiset Electron (a) vs (b): **0 líneas de diferencia**
(`normaliza-electron.py` + `LC_ALL=C sort`). Vs v75a/v75b:
idéntico salvo las 4 líneas de ruta (sesion-v75→sesion-v76).
Eventos proxy idénticos (7 en ambas, normalizados sin
timestamps/duraciones). Nota: sin ordenar, el diff de los ficheros normalizados muestra
reordenación de líneas (orden asíncrono de Chromium entre
ejecuciones); la comparación canónica es la ordenada, como en v75.

### 3.8 Log del clon — 1 línea por petición real

(a) 19 líneas, (b) 28 líneas (2 arranque/clave + 1 sonda manual
`GET /health` + 13 sondas + 5 sesión + 6 sondas AutoBlur post-sesión).
La (a) tiene **19 líneas, igual que v75a** (una sola sonda manual
`GET /health` previa, 13:12:50.158). La (b) tiene 28, una más que
v75b (27) por la sonda manual `GET /health` previa (13:17:18.937,
mía, antes de las sondas — ver §3.13), y con las 6 sondas AutoBlur
post-sesión. Las líneas extra son esas sondas, no tráfico del
cliente. Sin efecto en el veredicto.
`server.py` md5 intacto al final.

### 3.9 AutoBlur en frío — 0 intentos; sondas post-sesión 6/6

Cero `auto-blur`/`autoblur` en `electron.log` (0 líneas en ambas).
Sondas post-sesión (b) 6/6 con los shas de v20–v75: B265
`49f86dea`, B266 `99284e92`, B267 `939e19a6`, B268 `49cc7f60`,
B269 `00c4992f`, C07 `5f82b1bb` (todos 404 NestJS).

### 3.10 BD del clon — sin filas nuevas; `eventos_telemetria` 0 (cambio deliberado v43)

`sesion_acceso` 2 filas en ambas, `evento_telemetria` 1,
`eventos_telemetria` **0** en cada DB. Fila 1: `device_id`
`07d4b22b…` (sonda CHUNKED); fila 2: `device_id` `e4c16dfd…`
(sesión, 13ª/14ª pasada con el nuevo valor, §3.12). Sin 3ª fila en
la (b): las sondas (b) se ejecutaron una sola vez en v76 (lección v66 aplicada, ver §3.13). Sin filas nuevas tras la ventana.
**Igual que v75**: es el cambio deliberado de v43 (G-12) — el clon
v75 rechaza los envelopes sin DSN con 401 Sentry exacto y NO los
almacena. 0 filas es el comportamiento correcto, no una regresión.

### 3.11 Comparación con v75

Mismo patrón al completo: manifiesto ×2, ui-updates 200,
access/status 200/48 B, silencio ≥189 s, Electron 94 líneas,
proxy 7 eventos, multiset idéntico salvo rutas. **Únicas
diferencias: los gaps** (18,820/18,904 s vs 19,047/18,568 s en
v75 — ambos en rango), la 2ª absoluta (26,594/26,310 s vs
27,331/25,287 s — la (a) baja a 1,254 s del borde
inferior tras los 1,991 s de v75a; la (b) VUELVE A LA BANDA a
0,970 s tras caer por debajo por 0,053 s en v75b), el silencio
([204,026, 205,026]/[204,437, 205,437] s vs [203,644, 204,644]/
[204,956, 205,956] s) y el `device_id` (**SE MANTIENE** en `e4c16dfd…`
13ª/14ª pasada, §3.12).
Sin regresión.

### 3.12 `device_id` / `install_id` SE MANTIENE en v76 — 13ª/14ª pasada con `e4c16dfd…`

El `device_id` / `install_id` **SE MANTIENE en
`e4c16dfdd9af4ba6d296e2f1a4e7c672`** — 13ª pasada en (a), 14ª en (b)
(11ª/12ª pasada en v75a/v75b; antes `5154008ed663fa6fa7867e6e273e9687` en
v65b–v69b, 9 pasadas; antes `b95bed3a314ff6ce6688a5f6d1dac4d2` en
v61–v65a, 9 pasadas; antes `5ed50dbd…` en v55–v60, 12 pasadas;
antes `987207e7f69fd061bd1a01e929f990ea` en v39–v54, 32 pasadas).
Sin reinicio nuevo en v76: la VM no se reinició desde las 09:35:59 UTC
(`/etc/machine-id` con mtime 09:35:59, mismo valor
`6d09508dff164e47ae61e8b7aebc5adc`; `uptime` 3 h 45 min a las
13:21:18 UTC) y el `userdata-prev` de la pasada (b) ya
contiene `e4c16dfd…`, coherente con la re-derivación en cada
arranque desde la identidad de la máquina (causa verificada en
v55, v61, v65 y v70).
**Pendiente:** la función exacta de derivación (sha256/md5/sha1 del
machine-id en texto o bytes crudos y uuid5 con los 4 namespaces
estándar NO reproducen el valor — verificado en v61 con el par
anterior y en v70 con el par nuevo; el `main.js` 3.5.4 no contiene
la generación — probablemente vive en el renderer). G-13: causa
identificada y verificada (cuarta vez); derivación exacta
pendiente; estabilidad en curso (13ª/14ª pasada), no cierre. Se
vigila en v77 (¿se mantiene `e4c16dfd…` 15ª/16ª pasada?).

### 3.13 Sin incidencia de harness en v76

Sin incidencia en v76: las sondas (b) se ejecutaron **una sola
vez**, con `python3 probes-v76b.py` sin redirigir (lección v66
aplicada — el script escribe él mismo `logs/probes-v76b.txt`
vía `OUT`; redirigir duplicaría la cabecera, como en v66).
13/13, shas idénticos a v75b; diff normalizado 0 salvo los
contadores RL (`remaining` 599, `reset` 60 — bucket fresco por
ejecución única, como en v75).
El log del clon (b) suma 28 líneas (2 arranque/clave + 1 sonda manual
`GET /health` previa (13:17:18.937, mía, antes de las sondas) + 13 sondas +
5 sesión + 6 AutoBlur post-sesión) y la DB `clon-sesion-v76b.db` tiene
2 filas `sesion_acceso` (1 CHUNKED `07d4b22b…` de las sondas + 1 de
la sesión). Sin reinicio de la VM en v76 (ver §3.12); sin incidencia de harness durante las sesiones.

## 4. Integridad

- `sesion-v75/` intacto (md5 asar y binario re-verificados
  idénticos a los de v76).
- Clones parados por PID exacto (34104, 34838); puertos
  18084/18087 libres al final.
- `app-update.yml` restaurado a `http://127.0.0.1:18087/updater`
  (`diff` limpio contra `app-update.yml.v76-backup`); copia de la
  versión `/prod` usada guardada en `app-update.yml.v76-prod-used`.

## 5. Artefactos (`~/workspace/dexter-clon/cliente-local/sesion-v76/`)

- `informe-sesion-v76.md` (este informe), `logs/V76-passthrough/`,
  `logs/V76b-passthrough/`, `logs/probes-v76.txt`,
  `logs/probes-v76b.txt`, `logs/probes-autoblur-v76b.txt`,
  `clon-sesion-v76.log`, `logs/clon-sesion-v76b.log`,
  `clon-sesion-v76.db`, `clon-sesion-v76b.db`,
  `logs/tmp/norm-v76a.txt`, `logs/tmp/norm-v76b.txt`.
- Scripts: `run-sesion-v76.sh`, `run-sesion-v76b.sh`,
  `start-clon-v76.sh`, `start-clon-v76b.sh`, `arranca-clon-v76b.py`,
  `probes-v76.sh`, `probes-v76b.py`, `probes-autoblur-v76b.py`,
  `analiza-sesion.py`, `normaliza-electron.py`.
