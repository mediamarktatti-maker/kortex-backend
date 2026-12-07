# Silencio >=189 s con DUR=195 — clon Dexter backend v39

**RECONSTRUIDO, no el backend real.** Bloque 3 de v39: sesión del
cliente packed 3.5.4 contra el clon v38 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v39/informe-sesion-v39.md`.

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (asar md5 `a33e5397…`, 56.256.975 B) contra el clon
v38 reproduce el patrón conocido al completo en ambas pasadas:
manifiesto OTA ×2, 1 POST `/v1/desktop/ui-updates` → 200 con el body
real (`app_version` **3.5.4**, `channel: "prod"`, `reason:
'main_mismatch'`), 1 POST `/v1/access/status` → 200, 48 B exactos,
silencio en toda la ventana de observación.

- Pasada (a) SIN clave, 22:35:55–22:39:28 UTC: 1ª consulta manifiesto
  +9,443 s, 2ª +28,267 s, **gap 18,824 s**; último POST (clon)
  22:36:05.118, fin 22:39:28 → silencio **[202,882, 203,882] s**;
  última línea Chromium +199,254 s tras el último POST. Electron
  vivo en los 14 muestreos.
- Pasada (b) CON clave real (sha `933ad702`), 22:40:04–22:43:37 UTC:
  1ª consulta manifiesto +6,144 s, 2ª +25,184 s, **gap 19,040 s**;
  último POST (clon) 22:40:11.111, fin 22:43:37 → silencio
  **[205,889, 206,889] s**; última línea Chromium +202,430 s tras el
  último POST. Electron vivo en los 14 muestreos.

**Decimoquinta vez consecutiva** (v25, v26, v27, v28, v29, v30, v31,
v32, v33, v34, v35, v36, v37, v38, v39) en que el silencio >=189 s se
establece en las dos pasadas con DUR=195.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gaps 18,824 /
19,040 s — ambos > 17,5 s; el mínimo de la serie sigue siendo
17,539 s (v24a). La 2ª consulta absoluta cae en +28,267 s (a) /
+25,184 s (b): la (b) queda 0,156 s por debajo de la banda de
observación 25,34–30,00 s — las absolutas son solo observaciones
(decisión v24, sin valor de pasa/falla), no reabre la clasificación.

**CAMBIO: el `device_id` / `install_id` CAMBIA a `987207e7…`** en
ambas pasadas — 1ª/2ª pasada con el nuevo valor (antes `27af5841…`
en v35–v38, 8 pasadas). El valor nuevo es idéntico en (a) y (b) y
queda guardado en el Local Storage del cliente; el `userdata-prev`
de la pasada (a) aún contiene `27af5841…` (resto de v38). Causa del
cambio NO VERIFICADA (precedente v35: mismo tipo de cambio sin causa
establecida; el cliente es idéntico — mismo `packed/`, mismo asar
md5 — así que el cambio es ambiental, no del clon).

Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v38/v38b normalizadas
(salvo la cabecera de versión v37→v38). `electron.log` **94 líneas**
y `proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4). Log del
clon 1 línea por petición real ((a) 19 líneas, (b) 28 líneas:
17 pre-sesión — 2 clave + 1 arranque + 1 health + 13 sondas — +
5 sesión + 6 sondas AutoBlur post-sesión), 0 401s en sesión,
AutoBlur en frío 0 intentos. `state.json` final ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset electron.log (a) vs (b) 0 líneas; vs V38/V38b idéntico salvo
las 4 líneas de ruta (con `LC_ALL=C sort`).

Latencias: ui-updates 168,0/210,6 ms, access/status 129,3/128,5 ms,
OPTIONS 3,3/2,5 ms (en rango; el máximo de la serie para ui-updates
sigue 551,8 ms de v38b). 26 ERROR lines ambas, `music warmup
skipped` 1 línea ambas, 0 sentry lines.

**Sin incidencia de harness en v39:** la copia de `packed/` se hizo
con `rsync -a --no-owner --no-group` desde el principio (lección
v38 aplicada) — `diff` de `find` idéntico, 318 MB, asar md5
`a33e5397…`, binario Dexter md5 `272f33ab…` — y los scripts se
renombraron con `sed -i` (sin `sed > mismo-fichero`).
`app-update.yml` cambiado a `.../prod` antes de la pasada (a) y
restaurado a `.../updater` después de la (b) (`diff` limpio contra
`app-update.yml.v39-backup`).
