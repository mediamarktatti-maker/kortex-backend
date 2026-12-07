# Silencio ≥189 s con DUR=195 en v83

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v82
(`cliente-local/sesion-v83/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — quincuagésima novena vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76, v77, v78, v79, v80, v81, v82, v83). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 16:26:10.531 | 16:29:34 | **[203,469, 204,469] s** |
| (b) con clave | 16:30:20.840 | 16:33:46 | **[205,160, 206,160] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy (última línea Chromium − último POST):
+200,289 s (a) / +201,943 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 17,964 s; (b) 19,056 s —
  ambos POR ENCIMA de 17,5 s, sin trigger de v19 §3.6 en ninguna
  pasada: la clasificación v19 NO se reabre en v83 (el mínimo de
  la serie sigue 17,302 s, v82b). La 1ª consulta (b), +6,764 s,
  cae por debajo del rango habitual de la serie (7,339–9,110 s) —
  nuevo mínimo de 1ª consulta; jitter puro de arranque, sin
  efecto (la 2ª es la observación). El gap sigue siendo el único
  criterio (decisión v24).
- 2ª consulta absoluta: (a) +26,351 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,011 s del borde inferior);
  (b) +25,820 s — DENTRO de la banda (a 0,480 s del borde inferior —
  SE MANTIENE EN BANDA tras volver en v79b);
  precedentes (b): v82b +25,400 s, v81b +26,526 s, v80b +25,770 s, v79b +26,354 s, v78b +24,926 s, v77b +26,143 s, v76b +26,310 s, v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v83 en
  `f51f922c983a8d0dd08333cde6802dcd` — 11ª pasada en (a), 12ª en (b)
  (9ª/10ª pasada en v82a/v82b; antes `e4c16dfd…` en v70–v77, 16 pasadas; antes `5154008e…` en v65b–v69b, 9 pasadas; antes
  `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo de la VM
  en v83 (`/etc/machine-id` con mtime 14:13:14, valor
  `b31d1327…` — el mismo reinicio de v78; uptime 141 min a las
  16:33:58 UTC); la derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 5 veces,
  estabilidad en curso, no cierre).
- Latencias por el proxy: (a) ui-updates 235,0 ms, access/status
  140,1 ms; (b) ui-updates 239,4 ms, access/status 138,3 ms —
  en rango, sin outlier (el máximo de la serie sigue 753,8 ms de
  v82b). Sin efecto en el veredicto (ver `informe-sesion-v83.md` §3.6).
- Sin incidencia de harness en v83: las sondas (b) se ejecutaron una
  sola vez, con `python3 probes-v83b.py` sin redirigir (lección v66
  aplicada — el script escribe él mismo `logs/probes-v83b.txt` vía
  `OUT`); 13/13, shas idénticos a v82b; solo difieren las etiquetas
  v82b→v83b (los contadores RL coinciden: `remaining` 599,
  `reset` 60 — bucket fresco por ejecución única, como en v82). El
  log del clon (b) suma 28 líneas
  (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa (16:30:07.232, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — igual que en v82b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v83/informe-sesion-v83.md` §3.13.
- Sin incidencia de fecha en v83: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v83 corre el
  mismo día — los silencios salieron correctos al primer análisis.
