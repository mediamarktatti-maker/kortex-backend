# Silencio ≥189 s con DUR=195 en v63

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v62
(`cliente-local/sesion-v63/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigesimanovena vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 06:47:29.561 | 06:50:54 | **[204,439, 205,439] s** |
| (b) con clave | 06:51:43.069 | 06:55:07 | **[203,931, 204,931] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy (última línea Chromium − último POST):
+201,162 s (a) / +201,006 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,925 s, (b) 18,986 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,705 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,365 s del borde inferior;
  precedentes (a): v62a +27,094 s, a 1,754 s del borde inferior; v61a +29,326 s, a 0,674 s del borde SUPERIOR — la (a)
  más cercana al borde superior de la serie; v60a +27,663 s, a 2,323 s del borde inferior; v59a +25,998 s, a 0,658 s del borde; v58a +26,424 s, a 1,084 s del borde; v57a +25,417 s, el valor (a) más ajustado de
  la serie; v56a +26,865 s, v55a +32,644 s por encima de la banda);
  (b) +26,584 s — DENTRO de la banda (a 1,244 s del borde
  inferior; precedentes (b): v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v63 a
  `b95bed3a314ff6ce6688a5f6d1dac4d2` — 5ª/6ª pasada con el nuevo
  valor (antes `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo
  en v63: `/etc/machine-id` sigue con mtime 05:51:43, valor
  `c4cde962…`; la derivación exacta sigue pendiente — G-13 sigue
  abierto (avance en estabilidad, no cierre).
- Sin incidencia de harness en v63: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v63 corre el
  mismo día — los silencios salieron correctos al primer análisis.
