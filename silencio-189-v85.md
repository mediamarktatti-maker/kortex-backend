# Silencio ≥189 s con DUR=195 en v85

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v84
(`cliente-local/sesion-v85/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — sexagésima primera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76, v77, v78, v79, v80, v81, v82, v83, v84, v85). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 17:36:26.249 | 17:39:48 | **[201,751, 202,751] s** |
| (b) con clave | 17:41:10.609 | 17:44:32 | **[201,391, 202,391] s** |

Ambos por encima de 189 s con más de 12 s de margen. Ancla proxy (última línea Chromium − último POST):
+199,354 s (a) / +199,396 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 17,374 s — **POR DEBAJO de
  17,5 s por 0,126 s, segunda vez en la serie tras v82b (17,302 s)**;
  (b) 18,123 s — por encima. El mínimo de la serie sigue 17,302 s
  (v82b). La clasificación v19 se REABRE en v85a y se re-examina en
  §3.3 de la sesión con el método de v19 §3.6, como en v82b: el gap
  se estrecha porque la 1ª consulta llegó tarde (nuevo máximo de
  la serie, ver abajo), no porque el clon respondiera antes — sin
  parche. La 1ª consulta (a), +9,798 s, y (b), +10,515 s, quedan
  AMBAS por encima del máximo anterior de la serie (9,110 s) —
  **nuevo máximo de 1ª consulta +10,515 s (v85b)**; el mínimo de
  1ª consulta sigue +6,764 s de v83b; jitter puro de arranque, sin
  efecto (la 2ª es la observación). El gap sigue siendo el único
  criterio (decisión v24).
- 2ª consulta absoluta: (a) +27,172 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,832 s del borde inferior);
  (b) +28,638 s — DENTRO de la banda (a 3,298 s del borde inferior —
  SE MANTIENE EN BANDA tras volver en v79b);
  precedentes (b): v84b +26,559 s, v83b +25,820 s, v82b +25,400 s, v81b +26,526 s, v80b +25,770 s, v79b +26,354 s, v78b +24,926 s, v77b +26,143 s, v76b +26,310 s, v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v85 en
  `f51f922c983a8d0dd08333cde6802dcd` — 15ª pasada en (a), 16ª en (b)
  (13ª/14ª pasada en v84a/v84b; antes `e4c16dfd…` en v70–v77, 16 pasadas; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo de la VM
  en v85 (`/etc/machine-id` con mtime 14:13:14, valor
  `b31d1327…` — el mismo reinicio de v78; uptime 211 min a las
  17:44:56 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 5 veces,
  estabilidad en curso, no cierre).
- Latencias por el proxy: (a) ui-updates 591,4 ms, access/status
  201,0 ms; (b) ui-updates 230,8 ms, access/status 191,9 ms —
  en rango, sin outlier nuevo (el máximo de la serie sigue 753,8 ms de
  v82b). Sin efecto en el veredicto (ver `informe-sesion-v85.md` §3.6).
- Sin incidencia de harness en v85: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v85b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v85b.txt` vía
  `OUT`); 13/13, shas idénticos a v84b; solo difieren las etiquetas
  v84b→v85b (los contadores RL coinciden: `remaining` 599,
  `reset` 60 — bucket fresco por ejecución única, como en v84). El
  log del clon (b) suma 28 líneas
  (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa (17:40:46.918, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — igual que en v84b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v85/informe-sesion-v85.md` §3.13.
- Sin incidencia de fecha en v85: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v85 corre el
  mismo día — los silencios salieron correctos al primer análisis.
