# Silencio ≥189 s con DUR=195 en v70

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v69
(`cliente-local/sesion-v70/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — cuadragésima sexta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 09:49:38.630 | 09:53:00 | **[201,370, 202,370] s** |
| (b) con clave | 09:54:47.713 | 09:58:13 | **[205,287, 206,287] s** |

Ambos por encima de 189 s con más de 12 s de margen. Ancla proxy (última línea Chromium − último POST):
+197,961 s (a) / +202,529 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,266 s, (b) 18,995 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +28,915 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,085 s del borde SUPERIOR);
  (b) +25,799 s — DENTRO de la banda (a 0,459 s del borde
  inferior; precedentes (b): v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` CAMBIA en v70 a
  `e4c16dfdd9af4ba6d296e2f1a4e7c672` — 1ª pasada en (a), 2ª en (b)
  (1ª pasada en v70a; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Reinicio nuevo de la VM
  en v70 (09:35:59 UTC, `/etc/machine-id` regenerado a `6d09508d…`,
  uptime 23 min a las 09:58:55 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 4 veces,
  estabilidad en curso, no cierre).
- Sin incidencia de harness en v70: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v70b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v70b.txt` vía
  `OUT`); 13/13, shas idénticos a v69b; solo difieren los contadores
  RL (`remaining` 599, `reset` 60 — bucket fresco por ejecución
  única, como en v69). El log del clon (b) suma 27 líneas
  (2 arranque/clave + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — sin sonda manual `GET /health` previa, a diferencia de v69b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v70/informe-sesion-v70.md` §3.13.
- Sin incidencia de fecha en v70: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v70 corre el
  mismo día — los silencios salieron correctos al primer análisis.
