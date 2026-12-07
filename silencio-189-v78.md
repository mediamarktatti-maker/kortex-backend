# Silencio ≥189 s con DUR=195 en v78

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v77
(`cliente-local/sesion-v78/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — quincuagésima cuarta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76, v77, v78). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 14:17:00.135 | 14:20:23 | **[202,865, 203,865] s** |
| (b) con clave | 14:21:10.425 | 14:24:37 | **[206,575, 207,575] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy (última línea Chromium − último POST):
+199,477 s (a) / +202,752 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,494 s, (b) 19,034 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,606 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 2,266 s del borde inferior);
  (b) +24,926 s — POR DEBAJO de la banda por 0,414 s — 5ª vez en la
  serie tras v39b, v52b, v72b y v75b;
  precedentes (b): v77b +26,143 s, v76b +26,310 s, v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` CAMBIA en v78 a
  `f51f922c983a8d0dd08333cde6802dcd` — 1ª pasada en (a), 2ª en (b)
  (antes `e4c16dfd…` en v70–v77, 16 pasadas; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Reinicio NUEVO de la VM
  en v78 (`/etc/machine-id` con mtime 14:13:14, nuevo valor
  `b31d1327…` — reinicio ~14:12:58 UTC; uptime 11 min a las
  14:24:49 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 5 veces,
  estabilidad en curso con el nuevo valor, no cierre).
- Sin incidencia de harness en v78: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v78b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v78b.txt` vía
  `OUT`); 13/13, shas idénticos a v77b; solo difieren los contadores
  RL (`remaining` 599, `reset` 60 — bucket fresco por ejecución
  única, como en v77). El log del clon (b) suma 28 líneas
  (2 arranque/clave + 1 sonda manual `GET /health` previa (14:20:59.995, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — igual que en v77b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v78/informe-sesion-v78.md` §3.13.
- Sin incidencia de fecha en v78: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v78 corre el
  mismo día — los silencios salieron correctos al primer análisis.
