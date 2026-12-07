# Silencio ≥189 s con DUR=195 en v87

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v86
(`cliente-local/sesion-v87/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — sexagésima tercera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76, v77, v78, v79, v80, v81, v82, v83, v84, v85, v86, v87). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 18:54:58.641 | 18:58:21 | **[202,359, 203,359] s** |
| (b) con clave | 18:59:27.643 | 19:02:53 | **[205,357, 206,357] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy (última línea Chromium − último POST):
+199,088 s (a) / +202,419 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,945 s — por encima de
  17,5 s; (b) 19,027 s — por encima de 17,5 s. La clasificación
  v19 NO se reabre en v87: el trigger de v19 §3.6 (gap < 17,5 s
  con la 2ª absoluta fuera de 25,5–26,7 s) no se cumple en ninguna
  pasada. La 1ª consulta es jitter puro de arranque: la (a),
  +9,192 s, queda en el rango habitual de la serie (6,203–14,843 s);
  la (b), +6,203 s, es el **NUEVO MÍNIMO de 1ª consulta de la
  serie (antes +6,764 s, v83b)** — sin efecto (la 2ª es la
  observación). El gap sigue siendo el único criterio (decisión v24).
- 2ª consulta absoluta: (a) +28,137 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 2,797 s del borde inferior);
  (b) +25,230 s — **POR DEBAJO de la banda por 0,110 s (6ª vez en
  la serie tras v39b, v52b, v72b, v75b y v78b)**;
  precedentes (b): v86b +30,516 s (POR ENCIMA de la banda por 0,516 s — 1ª vez que una (b) salió por arriba), v85b +28,638 s, v84b +26,559 s, v83b +25,820 s, v82b +25,400 s, v81b +26,526 s, v80b +25,770 s, v79b +26,354 s, v78b +24,926 s, v77b +26,143 s, v76b +26,310 s, v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` **SE MANTIENE en v87**: `ceb68954…`
  2ª/3ª pasada. Sin reinicio nuevo de la VM en v87 (uptime 48 min
  a las 19:05:25 UTC; `/etc/machine-id` sigue `5082a588…`, mtime
  18:17:28) — la causa G-13 no se re-verifica en v87 (verificada
  6 veces: v55, v61, v65, v70, v78, v86). La derivación exacta
  sigue pendiente — G-13 sigue abierto (causa verificada 6 veces,
  estabilidad en curso con el valor actual, no cierre).
- Latencias por el proxy: (a) ui-updates 467,1 ms, access/status
  116,0 ms; (b) ui-updates 171,0 ms, access/status 97,6 ms —
  en rango, sin outlier nuevo (el máximo de la serie sigue 753,8 ms de
  v82b). Sin efecto en el veredicto (ver `informe-sesion-v87.md` §3.6).
- Sin incidencia de harness en v87: las sondas (b) se ejecutaron
  una sola vez, con `python3 probes-v87b.py` sin redirigir
  (lección v66 aplicada — el script escribe él mismo
  `logs/probes-v87b.txt` vía `OUT`); 13/13, shas idénticos a v86b;
  solo difieren las etiquetas v86b→v87b (los contadores RL
  coinciden: `remaining` 599, `reset` 60 — bucket fresco por
  ejecución única, como en v86). El log del clon (a) suma 19 líneas
  (1 arranque + 1 sonda manual `GET /health` previa (18:54:44.694,
  mía) + 12 sondas + 5 sesión); el del clon (b) suma 28 líneas
  (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa
  (18:59:15.472, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — igual que en v86b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v87/informe-sesion-v87.md` §3.13.
- Sin incidencia de fecha en v87: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v87 corre el
  mismo día — los silencios salieron correctos al primer análisis.
