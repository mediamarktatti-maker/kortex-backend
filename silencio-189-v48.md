# Silencio ≥189 s con DUR=195 en v48

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v47
(`cliente-local/sesion-v48/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimocuarta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 02:01:33.618 | 02:04:58 | **[204,382, 205,382] s** |
| (b) con clave | 02:06:45.729 | 02:10:11 | **[205,271, 206,271] s** |

Ambos por encima de 189 s con más de 15 s de margen. Ancla proxy
(última línea Chromium − último POST): +201,894 s (a) / +202,259 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,764 s, (b) 18,912 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,139 s, (b) +25,390 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  acerca al borde inferior (a 0,050 s; v47b +25,499 s, a 0,159 s
  del borde; v46b +26,037 s, a 0,697 s; v45b +25,795 s, a 0,455 s;
  v43b +25,562 s, a 0,222 s) — la más cercana al borde DENTRO de la
  banda, solo observación, decisión v24, se sigue vigilando en v49.
- `device_id` / `install_id` se mantiene en `987207e7…` (19ª/20ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
