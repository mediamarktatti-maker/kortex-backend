# Silencio >=189 s con DUR=195 — clon Dexter backend v30

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v29 (DUR=195), informe en
`cliente-local/sesion-v30/informe-sesion-v30.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (sexta vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[201,436, 202,436] s — ESTABLECIDO.**
- (b) **[205,137, 206,137] s — ESTABLECIDO.**
- Ancla proxy: [201,264, 202,264] / [205,007, 206,007] s; mismo
  veredicto. Última línea Chromium: +198,492 s (a) / +201,952 s (b)
  tras el último POST.

Sexta versión consecutiva (v25, v26, v27, v28, v29, v30) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
[212,318, 213,318] s (a) / [212,438, 213,438] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v31.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **17,980 s** (1ª +10,437 s / 2ª +28,417 s).
- Gap (b) **18,740 s** (1ª +6,531 s / 2ª +25,271 s).
- Ambos > 17,5 s. La 1ª absoluta de (b) (+6,531 s) es el nuevo mínimo
  de la serie (antes 6,83 s); la 2ª absoluta de (b) (+25,271 s) queda
  0,069 s por debajo del extremo inferior de la banda observada
  25,34–30,00 s. Ninguno de los dos es el criterio de reapertura
  (solo el gap lo es): se anotan como jitter de arranque.

El mínimo de la serie (39 sesiones) sigue siendo 17,539 s (v24a);
el gap (a) de v30 (17,980 s) es el segundo más cercano al umbral de
toda la serie (0,480 s por encima). Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v31.

## `device_id` / `install_id`: CAMBIA a `6ef83b0d…` (primer cambio desde v24)

Primer cambio desde v24: el `81763e0a…` se mantuvo 12 pasadas
consecutivas (v24a–v29b). En v30 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`). El cambio
coincide con el **reinicio del servicio de las ~18:01 UTC** que
interrumpió el primer intento de la pasada (a): el userData del
intento interrumpido (creado antes del reinicio) aún llevaba
`81763e0a…`, y los dos userData frescos creados después del reinicio
llevan `6ef83b0d…` en (a) y en (b). Causa sigue NO VERIFICADA.
`install_id` == `device_id` en cada sesión. No es regresión del
clon (no asigna ni valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Incidencia de harness: reinicio del servicio (v30)

El primer intento de la pasada (a) murió a las ~18:01 UTC por un
reinicio del servicio de ejecución (SIGTERM al clon y al script de
sesión en t+145 s, sin `fin.txt`). Preservado como evidencia en
`logs/V30-passthrough-int1/` + `logs/clon-sesion-v30-int1.log`; la
pasada se repitió entera desde cero. Sus datos parciales estaban en
rango (gap 18,729 s; `ui-updates` 192,3 ms; `access/status` 155,6 ms).
