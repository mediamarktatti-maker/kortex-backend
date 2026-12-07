# Silencio ≥189 s con DUR=195 en v42

Fecha: 2026-12-06. Sesión packed 3.5.4 contra el clon v41
(`cliente-local/sesion-v42/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — decimoctava vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 23:44:50.861 | 23:48:14 | **[203,139, 204,139] s** |
| (b) con clave | 23:49:16.315 | 23:52:39 | **[202,685, 203,685] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,060 s (a) / +200,110 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,282 s, (b) 18,219 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,299 s, (b) +27,020 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  mantiene en banda por tercera versión consecutiva (v40b +26,179 s,
  v41b +26,766 s).
- `device_id` / `install_id` se mantiene en `987207e7…` (7ª/8ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
