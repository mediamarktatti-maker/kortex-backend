# Silencio ≥189 s con DUR=195 en v44

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v43
(`cliente-local/sesion-v44/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigésima vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 00:50:09.496 | 00:53:34 | **[204,504, 205,504] s** |
| (b) con clave | 00:55:33.025 | 00:58:56 | **[202,975, 203,975] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy
(última línea Chromium − último POST): +201,021 s (a) / +200,754 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,800 s, (b) 18,532 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,795 s, (b) +27,278 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  recupera del borde inferior (v43b +25,562 s, a 0,222 s del borde)
  y queda ahora a 1,938 s del borde (solo observación, decisión v24).
- `device_id` / `install_id` se mantiene en `987207e7…` (11ª/12ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
