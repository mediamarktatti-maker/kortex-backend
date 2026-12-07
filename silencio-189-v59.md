# Silencio ≥189 s con DUR=195 en v59

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v58
(`cliente-local/sesion-v59/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigesimaquinta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 05:25:18.473 | 05:28:43 | **[204,527, 205,527] s** |
| (b) con clave | 05:29:34.615 | 05:32:59 | **[204,385, 205,385] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy (última línea Chromium − último POST):
+201,675 s (a) / +201,161 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,578 s, (b) 18,782 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +25,998 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 0,658 s del borde inferior;
  precedentes (a): v58a +26,424 s, a 1,084 s del borde; v57a +25,417 s, el valor (a) más ajustado de
  la serie; v56a +26,865 s, v55a +32,644 s por encima de la banda);
  (b) +26,312 s — DENTRO de la banda (a 0,972 s del borde
  inferior; precedentes (b): v58b +25,646 s, v57b +25,896 s, v56b +26,266 s).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en
  `5ed50dbd036fef0b03a9568c2b93cb87` — 9ª/10ª pasada consecutiva
  con el nuevo valor (causa del cambio verificada en v55;
  derivación exacta pendiente — G-13 sigue abierto).
- Sin incidencia de harness en v59: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v59 corre el
  mismo día — los silencios salieron correctos al primer análisis.
