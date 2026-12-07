# Silencio >=189 s con DUR=195 — clon Dexter backend v28

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v27 (DUR=195), informe en
`cliente-local/sesion-v28/informe-sesion-v28.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (cuarta vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,728, 204,728] s — ESTABLECIDO.**
- (b) **[203,665, 204,665] s — ESTABLECIDO.**
- Ancla proxy: [203,579, 204,579] / [203,527, 204,527] s; mismo
  veredicto. Última línea Chromium: +200,368 s (a) / +200,613 s (b)
  tras el último POST.

Cuarta versión consecutiva (v25, v26, v27, v28) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,99 s (a) / 212,53 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v29.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,346 s** (1ª +8,769 s / 2ª +27,115 s).
- Gap (b) **18,460 s** (1ª +8,258 s / 2ª +26,718 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (35 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v28 quedan 0,8–1,0 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v29.

## `device_id` / `install_id`: estable en `81763e0a…`

Novena y décima pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b, v27a, v27b, v28a, v28b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
