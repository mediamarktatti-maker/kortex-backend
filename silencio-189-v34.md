# Silencio >=189 s con DUR=195 — clon Dexter backend v34

**RECONSTRUIDO, no el backend real.** Bloque 1 de v34: sesión del
cliente packed 3.5.4 contra el clon v33 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v34/informe-sesion-v34.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195, décima
vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32, v33, v34):
(a) [204,055, 205,055] s y (b) [204,222, 205,222] s por fin.txt −
último POST. Gaps 18,691/18,716 s — en rango, sin aviso (mínimo de
la serie sigue 17,539 s de v24a; clasificación v19 confirmada, NO
reabierta). **`device_id` SE MANTIENE en `6ef83b0d…`** (10ª/11ª
pasada consecutiva: v30a, v30b, intento v31-updater, v31a, v31b,
v32a, v32b, v33a, v33b, v34a, v34b); causa del cambio de v30 sigue
NO VERIFICADA.

## Datos

- Pasada (a) 19:57:18–20:00:51 UTC (clon v33 PID 20161, sin clave):
  1ª consulta manifiesto +7,702 s, 2ª +26,393 s, **gap 18,691 s**;
  último POST (clon) 19:57:26.945, fin 20:00:51 → silencio
  **[204,055, 205,055] s**; última línea Chromium +201,250 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 20:03:35–20:07:09 UTC (clon v33 PID 21096, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +8,218 s, 2ª
  +26,934 s, **gap 18,716 s**; último POST (clon) 20:03:44.778, fin
  20:07:09 → silencio **[204,222, 205,222] s**; última línea Chromium
  +200,946 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 19 líneas, (b) 28 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v33;
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v33.
- Latencias sin outlier nuevo: ui-updates 247,7/215,6 ms,
  access/status 229,6/116,8 ms, OPTIONS 10,5/6,1 ms (máximo de la
  serie access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33 aplicada sin incidencia: `app-update.yml`
  cambiado a `.../prod` ANTES de la primera pasada y restaurado
  después (diff limpio contra `app-update.yml.v34-backup`); primer
  `ui-updates` con `channel: "prod"` y `reason: 'main_mismatch'`.
  Textos "clon v33" corregidos en los scripts ANTES de las sesiones.
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v35.
