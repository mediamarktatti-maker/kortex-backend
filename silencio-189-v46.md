# Silencio ≥189 s con DUR=195 en v46

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v45
(`cliente-local/sesion-v46/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimosegunda vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 01:27:30.135 | 01:30:55 | **[204,865, 205,865] s** |
| (b) con clave | 01:31:49.707 | 01:35:14 | **[204,293, 205,293] s** |

Ambos por encima de 189 s con más de 15 s de margen. Ancla proxy
(última línea Chromium − último POST): +202,246 s (a) / +201,623 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,426 s, (b) 18,615 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,333 s, (b) +26,037 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  aleja un poco del borde inferior (a 0,697 s; v45b +25,795 s, a
  0,455 s del borde; v43b +25,562 s, a 0,222 s) — solo observación,
  decisión v24, se sigue vigilando en v47.
- `device_id` / `install_id` se mantiene en `987207e7…` (15ª/16ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
