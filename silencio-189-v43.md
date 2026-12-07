# Silencio ≥189 s con DUR=195 en v43

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v42
(`cliente-local/sesion-v43/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — decimonovena vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 00:20:34.300 | 00:23:58 | **[203,700, 204,700] s** |
| (b) con clave | 00:25:18.613 | 00:28:44 | **[205,387, 206,387] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,627 s (a) / +202,065 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,577 s, (b) 18,978 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,657 s, (b) +25,562 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  mantiene en banda por cuarta versión consecutiva (v40b +26,179 s,
  v41b +26,766 s, v42b +27,020 s); queda a 0,222 s del borde
  inferior de la banda (solo observación, decisión v24).
- `device_id` / `install_id` se mantiene en `987207e7…` (9ª/10ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
