# Silencio >=189 s con DUR=195 — clon Dexter backend v37

**RECONSTRUIDO, no el backend real.** Bloque 1 de v37: sesión del
cliente packed 3.5.4 contra el clon v36 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v37/informe-sesion-v37.md`.

## Veredicto

**Silencio ≥189 s ESTABLECIDO EN AMBAS PASADAS con DUR=195,
decimotercera vez consecutiva** (v25, v26, v27, v28, v29, v30, v31, v32,
v33, v34, v35, v36, v37): (a) [204,201, 205,201] s y (b)
[202,864, 203,864] s por fin.txt − último POST. Gaps 18,623/18,334 s
— en rango, sin aviso (mínimo de la serie sigue 17,539 s de v24a;
clasificación v19 confirmada, NO reabierta). **El `device_id` /
`install_id` se MANTIENE en `27af5841…`** (5ª/6ª pasada consecutiva
con el nuevo valor, establecido en v35; verificado también en el
leveldb del userData final de (a) y de (b): contienen `27af5841`,
NO `6ef83b0d`). Causa del cambio de v35 sigue NO VERIFICADA (ver §
Datos).

## Datos

- Pasada (a) 21:08:42–21:12:16 UTC (clon v36 PID 11282, sin clave):
  1ª consulta manifiesto +8,397 s, 2ª +27,020 s, **gap 18,623 s**;
  último POST (clon) 21:08:51.799, fin 21:12:16 → silencio
  **[204,201, 205,201] s**; última línea Chromium +200,679 s tras el
  último POST. Electron vivo en los 14 muestreos.
- Pasada (b) 21:14:24–21:17:57 UTC (clon v36 PID 12260, CON clave
  real, sha `933ad702`): 1ª consulta manifiesto +8,735 s, 2ª
  +27,069 s, **gap 18,334 s**; último POST (clon) 21:14:34.136, fin
  21:17:57 → silencio **[202,864, 203,864] s**; última línea Chromium
  +199,740 s tras el último POST. Electron vivo en los 14 muestreos.
- Ambas: manifiesto OTA ×2 (65.621 B, md5 `236079a2…`), `ui-updates`
  200 con `app_version` 3.5.4 y `reason: 'main_mismatch'`,
  `access/status` 200, 48 B exactos, `electron.log` 94 líneas,
  `proxy.ndjson` 7 eventos, log del clon 1 línea por petición real
  ((a) 18 líneas, (b) 27 líneas), 0 401s en sesión, AutoBlur en frío
  0 intentos. Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v18–v36.
  AutoBlur/B269/C07 post-sesión 6/6 con los shas de v20–v36.
- Latencias sin outlier nuevo: ui-updates 176,1/222,4 ms,
  access/status 124,3/193,8 ms, OPTIONS 4,6/2,0 ms (el máximo de la
  serie para OPTIONS sigue 27,0 ms de v36b — no se repite en v37;
  solo latencia de preflight, sin efecto; el máximo de la serie
  access/status sigue 318,9 ms de v32b).
- Lección v31/v32/v33/v34/v35/v36 aplicada sin incidencia:
  `app-update.yml` cambiado a `.../prod` ANTES de la primera pasada
  y restaurado después (diff limpio contra
  `app-update.yml.v37-backup`); primer `ui-updates` con `channel:
  "prod"` y la línea `[ota]` fue `reason: 'main_mismatch'` desde el
  primer intento. Textos "clon v36" corregidos en los scripts ANTES
  de las sesiones.
- Manifiesto fuera del proxy (comportamiento establecido, no un
  cambio): `proxy.ndjson` tiene 7 eventos sin ninguna línea de
  manifiesto en v37 **y en v36/v35/v34** (grep 0 en ambos); las 2
  consultas al manifiesto van directas al clon, no por el proxy
  18084; los tiempos se toman del log del clon, como en v36.
- Matiz de harness (sin efecto en los resultados): el `cp -a` de
  `packed/` devolvió errores de preservación de ownership (sandbox),
  pero la copia quedó completa (asar md5 `a33e5397…` idéntico).
  Matiz de comparación (sin efecto): el diff directo de los
  `electron-*-sorted.txt` de v37 contra los de v36 daba 142 líneas
  porque los ficheros de v36 se ordenaron con otra locale; con
  `LC_ALL=C sort` en ambos lados el multiset difiere solo en las 4
  líneas de ruta. **Lección v37: ordenar siempre con `LC_ALL=C` al
  comparar multisets entre versiones.**
- Sin parche propuesto desde este bloque. DUR=195 se mantiene como
  valor de trabajo para v38.

## El `device_id` se mantiene en `27af5841…` (seguimiento de v35)

- `sesion_acceso` de cada pasada: `device_id` **`27af5841…`**
  (truncado en este informe); `install_id` del `ui-updates` de la
  misma sesión es el mismo valor. Verificado también en el leveldb
  del userData final de (a)
  (`logs/V37b-passthrough/userdata-prev/Partitions/moderai/Local
  Storage/leveldb/000003.log` contiene `27af5841`, NO `6ef83b0d`) y
  en el leveldb final de (b) (`~/.config/Dexter`, mismo resultado).
- Es la **5ª/6ª pasada consecutiva con el nuevo valor**: v35a, v35b,
  v36a, v36b, v37a, v37b. El cambio de v35 (primer cambio desde v30,
  tras 11 pasadas consecutivas con `6ef83b0d…`) no revierte. **No es
  regresión del clon**: el clon v36 es el mismo que en v36 (md5
  `4dfd4058…` verificado al arrancar cada pasada) y el cliente no
  recibió ningún cambio. **Causa del cambio de v35 sigue NO
  VERIFICADA.** Vigilar en v38 si se mantiene `27af5841…` o cambia
  de nuevo.
- **La captura Pro autenticada (22:14 CET) NO verifica el
  `device_id`**: `access/status` tuvo 0 llamadas en esa sesión (la
  app ya estaba desbloqueada antes de arrancar la captura) y ningún
  cuerpo de petición contenía el campo. La captura del DIRECTO (en
  curso desde 22:27 CET) sí podría traerlo si la app vuelve a
  desbloquear la puerta en vivo.
