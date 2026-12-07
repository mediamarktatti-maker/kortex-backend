# Silencio ≥189 s con DUR=195 en v75

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v74
(`cliente-local/sesion-v75/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — quincuagésima primera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 12:11:18.356 | 12:14:42 | **[203,644, 204,644] s** |
| (b) con clave | 12:15:26.044 | 12:18:51 | **[204,956, 205,956] s** |

Ambos por encima de 189 s con más de 15 s de margen. Ancla proxy (última línea Chromium − último POST):
+200,416 s (a) / +202,061 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,047 s, (b) 18,568 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,331 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,991 s del borde inferior);
  (b) +25,287 s — POR DEBAJO de la banda por 0,053 s (4ª vez en la serie tras v39b, v52b y v72b — la (b) cae por debajo tras mantenerse en banda en v73b y v74b; precedentes (b): v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v75 en
  `e4c16dfdd9af4ba6d296e2f1a4e7c672` — 11ª pasada en (a), 12ª en (b)
  (9ª/10ª pasada en v74a/v74b; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo de la VM
  en v75 (`/etc/machine-id` con mtime 09:35:59, mismo valor
  `6d09508d…` — el mismo reinicio de v70; uptime 2 h 43 min a las
  12:18:56 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 4 veces,
  estabilidad en curso, no cierre).
- Sin incidencia de harness en v75: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v75b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v75b.txt` vía
  `OUT`); 13/13, shas idénticos a v74b; solo difieren los contadores
  RL (`remaining` 599, `reset` 60 — bucket fresco por ejecución
  única, como en v74). El log del clon (b) suma 27 líneas
  (2 arranque/clave + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — sin sonda manual `GET /health` previa, como en v74b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v75/informe-sesion-v75.md` §3.13.
- Sin incidencia de fecha en v75: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v75 corre el
  mismo día — los silencios salieron correctos al primer análisis.
