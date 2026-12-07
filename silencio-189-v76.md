# Silencio ≥189 s con DUR=195 en v76

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v75
(`cliente-local/sesion-v76/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — quincuagésima segunda vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 13:13:06.974 | 13:16:31 | **[204,026, 205,026] s** |
| (b) con clave | 13:17:34.563 | 13:20:59 | **[204,437, 205,437] s** |

Ambos por encima de 189 s con más de 15 s de margen. Ancla proxy (última línea Chromium − último POST):
+201,133 s (a) / +201,701 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,820 s, (b) 18,904 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,594 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,254 s del borde inferior);
  (b) +26,310 s — DENTRO de la banda (a 0,970 s del borde inferior —
  la (b) VUELVE A LA BANDA tras caer por debajo por 0,053 s en v75b;
  precedentes (b): v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v76 en
  `e4c16dfdd9af4ba6d296e2f1a4e7c672` — 13ª pasada en (a), 14ª en (b)
  (11ª/12ª pasada en v75a/v75b; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo de la VM
  en v76 (`/etc/machine-id` con mtime 09:35:59, mismo valor
  `6d09508d…` — el mismo reinicio de v70; uptime 3 h 45 min a las
  13:21:18 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 4 veces,
  estabilidad en curso, no cierre).
- Sin incidencia de harness en v76: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v76b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v76b.txt` vía
  `OUT`); 13/13, shas idénticos a v75b; solo difieren los contadores
  RL (`remaining` 599, `reset` 60 — bucket fresco por ejecución
  única, como en v75). El log del clon (b) suma 28 líneas
  (2 arranque/clave + 1 sonda manual `GET /health` previa (13:17:18.937, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — una más que en v75b por esa sonda manual).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v76/informe-sesion-v76.md` §3.13.
- Sin incidencia de fecha en v76: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v76 corre el
  mismo día — los silencios salieron correctos al primer análisis.
