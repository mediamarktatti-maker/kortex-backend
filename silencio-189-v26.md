# Silencio >=189 s con DUR=195 — clon Dexter backend v26

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v25 (DUR=195), informe en
`cliente-local/sesion-v26/informe-sesion-v26.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (segunda vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[202,979, 203,979] s — ESTABLECIDO.**
- (b) **[204,684, 205,684] s — ESTABLECIDO.**
- Ancla proxy: [202,800, 203,800] / [204,521, 205,521] s; mismo
  veredicto. Última línea Chromium: +200,102 s (a) / +202,070 s (b)
  tras el último POST.

Segunda versión consecutiva (v25, v26) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,16 s (a) / 212,15 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v27.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,617 s** (1ª +8,722 s / 2ª +27,339 s).
- Gap (b) **18,909 s** (1ª +6,983 s / 2ª +25,892 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (31 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v26 quedan 1,1–1,4 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v27.

## `device_id` / `install_id`: estable en `81763e0a…`

Quinta y sexta pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
