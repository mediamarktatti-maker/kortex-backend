# Silencio ≥189 s con DUR=195 en v51

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v50
(`cliente-local/sesion-v51/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimoséptima vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 02:58:18.820 | 03:01:42 | **[203,180, 204,180] s** |
| (b) con clave | 03:02:31.739 | 03:05:57 | **[205,261, 206,261] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,358 s (a) / +201,689 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,860 s, (b) 18,881 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,867 s, (b) +26,037 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) vuelve
  a acercarse al borde inferior (a 0,697 s; v50b +27,543 s, a 2,203 s
  del borde; v49b +25,469 s, a 0,129 s; v48b +25,390 s, a 0,050 s;
  v47b +25,499 s, a 0,159 s; v46b +26,037 s, a 0,697 s; v45b
  +25,795 s, a 0,455 s; v43b +25,562 s, a 0,222 s) — solo observación,
  decisión v24, se sigue vigilando en v52.
- `device_id` / `install_id` se mantiene en `987207e7…` (25ª/26ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
