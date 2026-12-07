# Silencio ≥189 s con DUR=195 en v45

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v44
(`cliente-local/sesion-v45/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimoprimera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 01:07:58.318 | 01:11:22 | **[203,682, 204,682] s** |
| (b) con clave | 01:12:51.696 | 01:16:17 | **[205,304, 206,304] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,579 s (a) / +202,678 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,539 s, (b) 18,966 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,350 s, (b) +25,795 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) vuelve
  a acercarse al borde inferior (a 0,455 s; v44b +27,278 s, v43b
  +25,562 s, a 0,222 s del borde) — solo observación, decisión v24,
  se sigue vigilando en v46.
- `device_id` / `install_id` se mantiene en `987207e7…` (13ª/14ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
