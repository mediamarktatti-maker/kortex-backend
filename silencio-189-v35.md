# Silencio >=189 s con DUR=195 — clon Dexter backend v35

**RECONSTRUIDO, no el backend real.** Bloque 1 de v35: sesión del
cliente packed 3.5.4 contra el clon v34 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v35/informe-sesion-v35.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
undécima vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35): (a) [202,821, 203,821] s y (b) [205,211, 206,211] s
por fin.txt − último POST. Gaps 18,738/19,046 s — en rango, sin
aviso (mínimo de la serie sigue 17,539 s de v24a; clasificación v19
confirmada, NO reabierta). **NOVEDAD: el `device_id` /
`install_id` CAMBIA a `27af5841…`** en ambas pasadas — primer cambio
desde v30, tras 11 pasadas consecutivas con `6ef83b0d…`
(v30a–v34b); el nuevo valor es estable en las dos pasadas de v35
(1ª/2ª con `27af5841…`). Causa del cambio sigue NO VERIFICADA (ver
§ Datos).

## Datos

- Pasada (a) 20:20:26–20:23:59 UTC (clon v34 PID 2115, sin clave):
  1ª consulta manifiesto +9,118 s, 2ª +27,856 s, **gap 18,738 s**;
  último POST (clon) 20:20:36.179, fin 20:23:59 → silencio
  **[202,821, 203,821] s**; última línea Chromium +199,415 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:27:27–20:31:00 UTC (clon v34 PID 3089, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +6,584 s, 2ª
  +25,630 s, **gap 19,046 s**; último POST (clon) 20:27:34.789, fin
  20:31:00 → silencio **[205,211, 206,211] s**; última línea Chromium
  +202,154 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 19 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v34.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v34.
- Latencias sin outlier nuevo: ui-updates 216,7/238,2 ms,
  access/status 210,0/160,2 ms, OPTIONS 3,2/2,1 ms (máximo de la
  serie access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34 aplicada sin incidencia: `app-update.yml`
  cambiado a `.../prod` ANTES de la primera pasada y restaurado
  después (diff limpio contra `app-update.yml.v35-backup`); primer
  `ui-updates` con `channel: "prod"` y la línea `[ota]` fue
  `reason: 'main_mismatch'` desde el primer intento. Textos
  "clon v34" corregidos en los scripts ANTES de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v35 **y en v34** (grep 0 en ambos); las 2 consultas
  al manifiesto van directas al clon, no por el proxy 18084; los
  tiempos se toman del log del clon, como en v34.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v36.

## El `device_id` cambia a `27af5841…` (novedad de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a) (`Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`).
- Es el **primer cambio desde v30**: 11 pasadas consecutivas con
  `6ef83b0d…` (v30a, v30b, intento v31-updater, v31a, v31b, v32a,
  v32b, v33a, v33b, v34a, v34b) y ahora `27af5841…` estable en las
  dos pasadas de v35. **No es regresión del clon**: el clon v34 es
  el mismo que en v34 (md5 `90399aca…` verificado al arrancar cada
  pasada) y el cliente no recibió ningún cambio.
- Descartado en v35: `/etc/machine-id` es `0a595979…` (no coincide
  con ninguno de los dos ids); `grep -rl 6ef83b0d` en `~/.config/`
  y `~/.cache` no encuentra el id viejo fuera del workspace (solo
  queda en los logs/DBs de `dexter-clon/`); el túnel Tailscale cayó
  ~20:18 UTC y volvió ~20:25 UTC, pero el id **no revierte** en la
  pasada (b) (túnel ya de vuelta) — la caída del túnel no lo
  explica; `ip link` no muestra interfaz Tailscale en esta VM (el
  túnel es CONNECT vía proxy, no una interfaz local). La nota de
  v30 decía que el id vive en Local Storage, clave
  `dexter.access.unlocked`. **Causa del cambio sigue NO
  VERIFICADA.** Vigilar en v36 si se mantiene `27af5841…` o cambia
  de nuevo.
