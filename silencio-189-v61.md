# Silencio ≥189 s con DUR=195 en v61

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v60
(`cliente-local/sesion-v61/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigesimaséptima vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 06:02:45.066 | 06:06:07 | **[201,934, 202,934] s** |
| (b) con clave | 06:07:53.103 | 06:11:18 | **[204,897, 205,897] s** |

Ambos por encima de 189 s con más de 12 s de margen. Ancla proxy (última línea Chromium − último POST):
+198,028 s (a) / +201,849 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,665 s, (b) 18,847 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +29,326 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 0,674 s del borde SUPERIOR — la (a)
  más cercana al borde superior de la serie;
  precedentes (a): v60a +27,663 s, a 2,323 s del borde inferior; v59a +25,998 s, a 0,658 s del borde; v58a +26,424 s, a 1,084 s del borde; v57a +25,417 s, el valor (a) más ajustado de
  la serie; v56a +26,865 s, v55a +32,644 s por encima de la banda);
  (b) +25,800 s — DENTRO de la banda (a 0,460 s del borde
  inferior; precedentes (b): v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` CAMBIA en v61 a
  `b95bed3a314ff6ce6688a5f6d1dac4d2` — 1ª/2ª pasada con el nuevo
  valor (antes `5ed50dbd…` en v55–v60, 12 pasadas). Causa VERIFICADA,
  misma que en v55: la VM reinició a las 05:51 UTC entre v60b y
  v61a y `/etc/machine-id` se regeneró (mtime 05:51:43, nuevo valor
  `c4cde962…`); la derivación exacta sigue pendiente — G-13 sigue
  abierto, contador de estabilidad reiniciado.
- Sin incidencia de harness en v61: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v61 corre el
  mismo día — los silencios salieron correctos al primer análisis.
