# Silencio >=189 s con DUR=195 — clon Dexter backend v31

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v30 (DUR=195), informe en
`cliente-local/sesion-v31/informe-sesion-v31.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (séptima vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[205,445, 206,445] s — ESTABLECIDO.**
- (b) **[204,565, 205,565] s — ESTABLECIDO.**
- Ancla proxy: [205,325, 206,325] / [204,508, 205,508] s; mismo
  veredicto. Última línea Chromium: +202,043 s (a) / +201,177 s (b)
  tras el último POST.

Séptima versión consecutiva (v25, v26, v27, v28, v29, v30, v31) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
[212,848, 213,848] s (a) / [213,069, 214,069] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v32.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,853 s** (1ª +6,791 s / 2ª +25,644 s).
- Gap (b) **18,786 s** (1ª +7,820 s / 2ª +26,606 s).
- Ambos > 17,5 s, con el margen más cómodo desde v29 (1,353 s /
  1,286 s por encima del umbral). Las dos absolutas caen dentro de la
  banda observada 25,34–30,00 s. Ninguna es el criterio de reapertura
  (solo el gap lo es).

El mínimo de la serie (41 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v32.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (5ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v31 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — quinta pasada
consecutiva con ese id (v30a, v30b, intento v31-updater, v31a, v31b),
verificado también en el leveldb del userData previo de cada pasada.
Causa del cambio de v30 sigue NO VERIFICADA (la pista del reinicio
del servicio de v30 no tiene confirmación nueva: en v31 no hubo
reinicio y el id se mantuvo). `install_id` == `device_id` en cada
sesión. No es regresión del clon (no asigna ni valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Incidencia de harness: primera pasada (a) con feed `.../updater` (v31)

Al copiar `packed/` de `sesion-v30` (donde `app-update.yml` ya estaba
restaurado a `.../updater`) no se aplicó el cambio a `.../prod` antes
de la primera pasada (a): el cliente consultó
`GET /updater/renderer/manifest.json` ×2, el payload `ui-updates`
llevó `channel: "updater"` y la línea `[ota]` fue `reason:
'other_channel'`. El resto del patrón fue idéntico (94 líneas,
7 eventos, 0 auto-blur, `device_id 6ef83b0d…`, gap 18,960 s, silencio
[204,548, 205,548] s). La pasada se repitió entera desde cero con
`/prod` y es la pasada (a) válida. El intento quedó preservado como
evidencia en `logs/V31-passthrough-updater/` +
`logs/clon-sesion-v31-updater.log` + `clon-sesion-v31-updater.db`.
**Lección v31**: al copiar `packed/` de la versión anterior, cambiar
`app-update.yml` a `.../prod` ANTES de arrancar la primera pasada y
verificar el canal en el primer `ui-updates`.
