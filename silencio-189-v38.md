# Silencio >=189 s con DUR=195 — clon Dexter backend v38

**RECONSTRUIDO, no el backend real.** Bloque 1 de v38: sesión del
cliente packed 3.5.4 contra el clon v37 (feed `.../prod`, dos
pasadas, DUR=195). Informe en
`cliente-local/sesion-v38/informe-sesion-v38.md`.

**VERIFICADO — sin regresión de comportamiento en ninguna de las dos
pasadas, sin parche a `server.py` desde este bloque.** El cliente
packed **3.5.4** (asar md5 `a33e5397…`, 56.256.975 B) contra el clon
v37 reproduce el patrón conocido al completo en ambas pasadas:
manifiesto OTA ×2, 1 POST `/v1/desktop/ui-updates` → 200 con el body
real (`app_version` **3.5.4**, `channel: "prod"`, `reason:
'main_mismatch'`), 1 POST `/v1/access/status` → 200, 48 B exactos,
silencio en toda la ventana de observación.

- Pasada (a) SIN clave, 21:53:06–21:56:39 UTC: 1ª consulta manifiesto
  +8,253 s, 2ª +26,994 s, **gap 18,741 s**; último POST (clon)
  21:53:15.078, fin 21:56:39 → silencio **[203,922, 204,922] s**;
  última línea Chromium +200,346 s tras el último POST. Electron
  vivo en los 14 muestreos.
- Pasada (b) CON clave real (sha `933ad702`), 21:57:44–22:01:17 UTC:
  1ª consulta manifiesto +7,879 s, 2ª +25,933 s, **gap 18,054 s**;
  último POST (clon) 21:57:52.690, fin 22:01:17 → silencio
  **[204,310, 205,310] s**; última línea Chromium +201,067 s tras el
  último POST. Electron vivo en los 14 muestreos.

**Decimocuarta vez consecutiva** (v25, v26, v27, v28, v29, v30, v31,
v32, v33, v34, v35, v36, v37, v38) en que el silencio >=189 s se
establece en las dos pasadas con DUR=195.

**Gap: clasificación v19 CONFIRMADA, no se reabre.** Gaps 18,741 /
18,054 s — ambos > 17,5 s; el mínimo de la serie sigue siendo
17,539 s (v24a). Las 2ª consultas absolutas caen en +26,994 s (a) /
+25,933 s (b) (banda 25,34–30,00 s).

**El `device_id` / `install_id` se MANTIENE en `27af5841…`** en ambas
pasadas — 7ª/8ª pasada consecutiva con el nuevo valor establecido en
v35 (primer cambio desde v30). Causa del cambio de v35 sigue NO
VERIFICADA.

Sondas (a) 12/12 y (b) 13/13 byte-idénticas a v37/v37b (salvo la
cabecera de versión v36→v37). `electron.log` **94 líneas** y
`proxy.ndjson` **7 eventos** en ambas (referencia 3.5.4). Log del
clon 1 línea por petición real ((a) 19 líneas, (b) 27 líneas
incluidas las 6 sondas AutoBlur post-sesión), 0 401s en sesión,
AutoBlur en frío 0 intentos. `state.json` final ambas pasadas:
`{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`.
Multiset electron.log (a) vs (b) 0 líneas; vs V37/V37b idéntico salvo
las 4 líneas de ruta (con `LC_ALL=C sort`).

Latencias: ui-updates 154,0/551,8 ms, access/status 167,7/105,7 ms,
OPTIONS 2,5/1,8 ms. El máximo de la serie para ui-updates pasa a
551,8 ms (b) (antes 222,4 ms de v37a) — solo latencia, sin efecto;
el máximo de la serie access/status sigue 318,9 ms de v32b. 26 ERROR
lines ambas, `music warmup skipped` 1 línea ambas, 0 sentry lines.

**Incidencia de harness (lección v38):** el primer intento de la
pasada (a) falló porque `cp -a sesion-v37 sesion-v38` copió solo
`packed/resources/` (56 MB de 318 MB) y se detuvo sin error visible
— faltaban el binario `Dexter` y el resto de `packed/` (y
`packed/resources/app-update.yml`). Electron murió antes de 10 s
(`packed/Dexter: No such file or directory`). Los logs del intento
fallido se preservan en `logs/V38-passthrough-FALLIDO-cp-incompleto/`.
Se completó `packed/` con `rsync -a --no-owner --no-group` (diff de
`find` idéntico, 318 MB, asar md5 `a33e5397…`, binario Dexter md5
`272f33ab…` igual que en v37) y se re-lanzó la pasada (a) limpia.
**Lección v38: tras copiar `packed/`, verificar la lista de
ficheros con `diff` de `find` (o usar `rsync -a`) antes de lanzar
la sesión; un `cp -a` puede detenerse a mitad sin avisar.**
