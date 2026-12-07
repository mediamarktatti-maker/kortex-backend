# Silencio ≥189 s con DUR=195 en v66

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v65
(`cliente-local/sesion-v66/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — cuadragésima segunda vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 08:10:42.000 | 08:14:07 | **[205,000, 206,000] s** |
| (b) con clave | 08:15:23.890 | 08:18:49 | **[205,110, 206,110] s** |

Ambos por encima de 189 s con más de 16 s de margen. Ancla proxy (última línea Chromium − último POST):
+201,075 s (a) / +202,355 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,142 s, (b) 19,067 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,592 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,252 s del borde inferior;
  **vuelve a banda tras caer por debajo por 0,049 s en v65a**);
  (b) +25,659 s — DENTRO de la banda (a 0,319 s del borde
  inferior; precedentes (b): v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` SE MANTIENE en v66 en
  `5154008ed663fa6fa7867e6e273e9687` — 2ª pasada en (a), 3ª en (b)
  (1ª pasada en v65b; antes `b95bed3a…` en v61–v65a, 9 pasadas; antes
  `5ed50dbd…` en v55–v60, 12 pasadas). Sin reinicio nuevo de la VM
  en v66 (uptime 25 min al arrancar v66, mismo reinicio 07:42:14 UTC
  de v65); la derivación exacta sigue pendiente — G-13 sigue
  abierto (causa verificada 3 veces, estabilidad en curso, no cierre).
- Incidencia de harness en v66: las sondas (b) se ejecutaron dos
  veces (la primera con `> logs/probes-v66b.txt`, que duplicó la
  cabecera porque el script ya escribe él mismo ese fichero —
  lección v61: invocar con `python3` sin redirigir); la segunda
  ejecución, sin redirección, es la válida (13/13, shas idénticos a
  v65b; solo difieren los contadores RL por la re-ejecución). El log
  del clon (b) suma 41 líneas (13 sondas ×2 + 6 AutoBlur
  post-sesión). Sin efecto en el veredicto. Detalle en
  `cliente-local/sesion-v66/informe-sesion-v66.md` §3.13.
- Sin incidencia de fecha en v66: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v66 corre el
  mismo día — los silencios salieron correctos al primer análisis.
