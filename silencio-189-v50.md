# Silencio ≥189 s con DUR=195 en v50

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v49
(`cliente-local/sesion-v50/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — vigesimosexta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 02:39:28.425 | 02:42:52 | **[203,575, 204,575] s** |
| (b) con clave | 02:43:37.331 | 02:47:00 | **[202,669, 203,669] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,219 s (a) / +200,060 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,750 s, (b) 18,724 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,719 s, (b) +27,543 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  aleja del borde inferior (a 2,203 s; v49b +25,469 s, a 0,129 s
  del borde; v48b +25,390 s, a 0,050 s; v47b +25,499 s, a 0,159 s;
  v46b +26,037 s, a 0,697 s; v45b +25,795 s, a 0,455 s; v43b
  +25,562 s, a 0,222 s) — solo observación, decisión v24, se sigue
  vigilando en v51.
- `device_id` / `install_id` se mantiene en `987207e7…` (23ª/24ª
  pasada consecutiva); causa del cambio de v39 sigue NO VERIFICADA.
