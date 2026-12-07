# Silencio ≥189 s con DUR=195 en v54

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v53
(`cliente-local/sesion-v54/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigésima vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 03:53:07.418 | 03:56:32 | **[204,582, 205,582] s** |
| (b) con clave | 03:57:36.241 | 04:01:01 | **[204,759, 205,759] s** |

Ambos por encima de 189 s con más de 15 s de margen. Ancla proxy
(última línea Chromium − último POST): +201,178 s (a) / +201,706 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,105 s, (b) 18,734 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,847 s — dentro de la banda de
  observación 25,34–30,00 s; (b) +25,908 s — dentro de la banda,
  a 0,568 s del borde inferior (v53b +25,740 s, a 0,400 s del borde;
  v52b +24,903 s cayó POR DEBAJO por 0,437 s — 2ª vez por debajo en la serie tras v39b +25,184 s;
  v51b +26,037 s, a 0,697 s del borde; v50b +27,543 s, a 2,203 s;
  v49b +25,469 s, a 0,129 s; v48b +25,390 s, a 0,050 s; v47b
  +25,499 s, a 0,159 s; v46b +26,037 s, a 0,697 s; v45b +25,795 s,
  a 0,455 s; v43b +25,562 s, a 0,222 s) — solo observación,
  decisión v24 (el gap es el único criterio), se sigue vigilando
  en v55.
- `device_id` / `install_id` se mantiene en `987207e7…` (31ª/32ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
