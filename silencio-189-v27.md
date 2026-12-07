# Silencio >=189 s con DUR=195 — clon Dexter backend v27

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v26 (DUR=195), informe en
`cliente-local/sesion-v27/informe-sesion-v27.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (tercera vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[202,983, 203,983] s — ESTABLECIDO.**
- (b) **[203,420, 204,420] s — ESTABLECIDO.**
- Ancla proxy: [202,842, 203,842] / [203,299, 204,299] s; mismo
  veredicto. Última línea Chromium: +200,001 s (a) / +201,243 s (b)
  tras el último POST.

Tercera versión consecutiva (v25, v26, v27) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
212,92 s (a) / 212,15 s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v28.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,265 s** (1ª +9,221 s / 2ª +27,486 s).
- Gap (b) **18,870 s** (1ª +8,109 s / 2ª +26,979 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (33 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v27 quedan 0,8–1,4 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v28.

## `device_id` / `install_id`: estable en `81763e0a…`

Séptima y octava pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b, v27a, v27b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
