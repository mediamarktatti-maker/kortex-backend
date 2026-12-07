# Silencio >=189 s con DUR=195 — clon Dexter backend v25

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v24 (DUR=195), informe en
`cliente-local/sesion-v25/informe-sesion-v25.md` (683 líneas).

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (primera vez desde v22)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[204,192, 205,192] s — ESTABLECIDO.**
- (b) **[203,307, 204,307] s — ESTABLECIDO.**
- Ancla proxy: [204,044, 205,044] / [203,197, 204,197] s; mismo
  veredicto. Última línea Chromium: +200,818 s (a) / +200,233 s (b)
  tras el último POST.

Es la primera vez desde v22 que el literal se establece en las dos
pasadas: v23 no lo estableció en ninguna ([188,14, 189,14] /
[187,51, 188,51] s con DUR=185) y v24 solo en (b) ([189,919,
190,919] s con DUR=190). DUR=195 cubre el peor jitter de arranque
observado con ~10 s de margen (silencio ≈ DUR + 18 − t_últimoPOST;
fin − proxy_start 213,05 s (a) / 212,39 s (b)). Con DUR=195 el
bucle llega a t+205 (14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v26.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,635 s** (1ª +7,597 s / 2ª +26,232 s).
- Gap (b) **17,850 s** (1ª +8,467 s / 2ª +26,317 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (29 sesiones) sigue siendo 17,539 s (v24a);
el gap (b) de v25 (17,850 s) es el **segundo valor más bajo** —
vigilar en v26. Criterio (fijado en `criterios-sesion-v24.md`):
reapertura solo si gap < 17,5 s.

## `device_id` / `install_id`: estable en `81763e0a…`

Tercera y cuarta pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b); el anterior `07d4b22b…` no vuelve. El nuevo queda
confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
