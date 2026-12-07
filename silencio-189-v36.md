# Silencio >=189 s con DUR=195 — clon Dexter backend v36

**RECONSTRUIDO, no el backend real.** Bloque 1 de v36: sesión del
cliente packed 3.5.4 contra el clon v35 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v36/informe-sesion-v36.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
duodécima vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35, v36): (a) [203,288, 204,288] s y (b) [205,711, 206,711] s
por fin.txt − último POST. Gaps 18,953/18,755 s — en rango, sin
aviso (mínimo de la serie sigue 17,539 s de v24a; clasificación v19
confirmada, NO reabierta). **El `device_id` / `install_id` se
MANTIENE en `27af5841…`** (3ª/4ª pasada consecutiva con el nuevo
valor, establecido en v35; verificado también en el leveldb del
userData final de (a): contiene `27af5841`, NO `6ef83b0d`).
Causa del cambio de v35 sigue NO VERIFICADA (ver § Datos).

## Datos

- Pasada (a) 20:47:01–20:50:34 UTC (clon v35 PID 6805, sin clave):
  1ª consulta manifiesto +8,912 s, 2ª +27,865 s, **gap 18,953 s**;
  último POST (clon) 20:47:10.712, fin 20:50:34 → silencio
  **[203,288, 204,288] s**; última línea Chromium +200,039 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:52:46–20:56:20 UTC (clon v35 PID 7812, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +7,014 s, 2ª
  +25,769 s, **gap 18,755 s**; último POST (clon) 20:52:54.289, fin
  20:56:20 → silencio **[205,711, 206,711] s**; última línea Chromium
  +202,932 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 18 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v35.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v35.
- Latencias sin outlier nuevo salvo una observación: ui-updates
  209,5/355,6 ms, access/status 202,5/186,3 ms, OPTIONS 1,8/**27,0 ms**
  (el OPTIONS de (b), 27,0 ms, es el máximo de la serie para OPTIONS
  — v35 la situaba en 1,6–10,5 ms —; es solo latencia de preflight,
  sin efecto en el comportamiento; el máximo de la serie
  access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34/v35 aplicada sin incidencia:
  `app-update.yml` cambiado a `.../prod` ANTES de la primera pasada
  y restaurado después (diff limpio contra
  `app-update.yml.v36-backup`); primer `ui-updates` con `channel:
  "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'` desde el
  primer intento. Textos "clon v35" corregidos en los scripts ANTES
  de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v36 **y en v35/v34** (grep 0 en ambos); las 2
  consultas al manifiesto van directas al clon, no por el proxy
  18084; los tiempos se toman del log del clon, como en v35.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v37.

## El `device_id` se mantiene en `27af5841…` (seguimiento de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a) (`Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`).
- Es la **3ª/4ª pasada consecutiva con el nuevo valor**: v35a, v35b,
  v36a, v36b. El cambio de v35 (primer cambio desde v30, tras 11
  pasadas consecutivas con `6ef83b0d…`) no revierte. **No es
  regresión del clon**: el clon v35 es el mismo que en v35 (md5
  `de1293ee…` verificado al arrancar cada pasada) y el cliente no
  recibió ningún cambio. **Causa del cambio sigue NO VERIFICADA.**
  Vigilar en v37 si se mantiene `27af5841…` o cambia de nuevo.
