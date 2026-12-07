# Silencio ≥189 s con DUR=195 en v47

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v46
(`cliente-local/sesion-v47/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimotercera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 01:44:43.417 | 01:48:07 | **[203,583, 204,583] s** |
| (b) con clave | 01:48:55.817 | 01:52:21 | **[205,183, 206,183] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,420 s (a) / +201,845 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,841 s, (b) 18,625 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,614 s, (b) +25,499 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  acerca al borde inferior (a 0,159 s; v46b +26,037 s, a 0,697 s
  del borde; v45b +25,795 s, a 0,455 s; v43b +25,562 s, a 0,222 s)
  — la más cercana al borde desde v43b, solo observación,
  decisión v24, se sigue vigilando en v48.
- `device_id` / `install_id` se mantiene en `987207e7…` (17ª/18ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
