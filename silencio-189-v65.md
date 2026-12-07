# Silencio ≥189 s con DUR=195 en v65

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v64
(`cliente-local/sesion-v65/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — cuadragésima primera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 07:36:45.256 | 07:40:11 | **[205,744, 206,744] s** |
| (b) con clave | 07:44:07.496 | 07:47:31 | **[203,504, 204,504] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy (última línea Chromium − último POST):
+202,515 s (a) / +200,169 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,897 s, (b) 18,831 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +25,291 s — POR DEBAJO de la banda de
  observación 25,34–30,00 s por 0,049 s — 1ª vez que una (a) cae por
  debajo (antes solo v39b y v52b, ambas (b)); precedentes (a): v64a +27,295 s, a 1,955 s del borde inferior; v63a +26,705 s, a 1,365 s del borde inferior; v62a +27,094 s, a 1,754 s del borde inferior; v61a +29,326 s, a 0,674 s del borde SUPERIOR — la (a)
  más cercana al borde superior de la serie; v60a +27,663 s, a 2,323 s del borde inferior; v59a +25,998 s, a 0,658 s del borde; v58a +26,424 s, a 1,084 s del borde; v57a +25,417 s, el valor (a) más ajustado de
  la serie hasta v64; v56a +26,865 s, v55a +32,644 s por encima de la banda);
  (b) +27,421 s — DENTRO de la banda (a 2,081 s del borde
  inferior; precedentes (b): v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` CAMBIA en v65 a
  `5154008ed663fa6fa7867e6e273e9687` — 1ª pasada con el nuevo valor
  en (b) (antes `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Causa VERIFICADA por 3ª vez:
  la VM reinició a las 07:42:14 UTC entre la (a) y la repetición de
  la (b) (`/etc/machine-id` con mtime 07:42:14, nuevo valor
  `aac9ff14…`); la derivación exacta sigue pendiente — G-13 sigue
  abierto (causa verificada 3ª vez, estabilidad reiniciada, no cierre).
- Incidencia de harness en v65: la primera pasada (b) se interrumpió
  por el reinicio de la VM a las 07:42:14 UTC (clon y Electron
  murieron a t+55s; sin `fin.txt`) y se repitió entera desde cero
  (DB borrada y recreada, sondas repetidas con diff 0, sesión
  completa 07:43:58–07:47:31 UTC). La (a) no se vio afectada
  (terminó 07:40:11, antes del reinicio). Detalle en
  `cliente-local/sesion-v65/informe-sesion-v65.md` §3.13.
- Sin incidencia de fecha en v65: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v65 corre el
  mismo día — los silencios salieron correctos al primer análisis.
