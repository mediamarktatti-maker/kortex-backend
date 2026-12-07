# Silencio ≥189 s con DUR=195 en v86

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v85
(`cliente-local/sesion-v86/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — sexagésima segunda vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56, v57, v58, v59, v60, v61, v62, v63, v64, v65, v66, v67, v68, v69, v70, v71, v72, v73, v74, v75, v76, v77, v78, v79, v80, v81, v82, v83, v84, v85, v86). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 18:11:36.806 | 18:15:01 | **[204,194, 205,194] s** |
| (b) con clave (rehecha) | 18:19:30.137 | 18:22:47 | **[196,863, 197,863] s** |

Ambos por encima de 189 s con más de 7 s de margen. Ancla proxy (última línea Chromium − último POST):
+200,863 s (a) / +193,696 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,631 s — por encima de
  17,5 s; (b) 15,673 s — **POR DEBAJO de 17,5 s por 1,827 s, NUEVO
  MÍNIMO de la serie (antes 17,302 s, v82b), tercera vez por debajo
  tras v82b y v85a**. La clasificación v19 se REABRE en v86b y se
  re-examina en §3.3 de la sesión con el método de v19 §3.6, como en
  v82b y v85a: el gap se estrecha porque la 1ª consulta llegó tarde
  (nuevo máximo de la serie, ver abajo), no porque el clon
  respondiera antes — sin parche. La 1ª consulta (a), +8,101 s,
  queda en el rango habitual de la serie (6,764–10,515 s); la (b),
  +14,843 s, queda MUY por encima del máximo anterior de la serie
  (10,515 s, v85b) — **nuevo máximo de 1ª consulta +14,843 s
  (v86b)**; el mínimo de 1ª consulta sigue +6,764 s de v83b;
  jitter de arranque, sin efecto (la 2ª es la observación). El gap
  sigue siendo el único criterio (decisión v24).
- 2ª consulta absoluta: (a) +26,732 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,392 s del borde inferior);
  (b) +30,516 s — **POR ENCIMA de la banda por 0,516 s (1ª vez que
  una (b) sale por arriba; antes solo la (a) v55a +32,644 s salió
  por arriba)**;
  precedentes (b): v85b +28,638 s, v84b +26,559 s, v83b +25,820 s, v82b +25,400 s, v81b +26,526 s, v80b +25,770 s, v79b +26,354 s, v78b +24,926 s, v77b +26,143 s, v76b +26,310 s, v75b +25,287 s, v74b +26,074 s, v73b +26,051 s, v72b +25,108 s, v71b +25,813 s, v70b +25,799 s, v69b +25,410 s, v68b +26,318 s, v67b +25,895 s, v66b +25,659 s, v65b +27,421 s, v64b +25,968 s, v63b +26,584 s, v62b +26,426 s, v61b +25,800 s, v60b +26,133 s, v59b +26,312 s, v58b +25,646 s, v57b +25,896 s, v56b +26,266 s, v55b +25,360 s — el valor más ajustado de la serie, a 0,020 s del borde).
  Solo observación (decisión v24: el gap es el único criterio).
- `device_id` / `install_id` **CAMBIA en v86**: (a) `f51f922c…`
  17ª pasada; (b) rehecha `ceb68954…` 1ª pasada. Causa: **reinicio
  de la VM ~18:17:28 UTC** (runtime restart; `/etc/machine-id`
  regenerado, nuevo valor `5082a588…`, mtime 18:17:28; uptime 5 min
  a las 18:23:06 UTC) — **6ª verificación de la causa G-13**
  (v55, v61, v65, v70, v78, v86). La pasada (b) inicial (abortada
  por el reinicio) aún llevaba `f51f922c…`; la rehecha, tras el
  reinicio, deriva `ceb68954…`. La derivación exacta sigue
  pendiente — G-13 sigue abierto (causa verificada 6 veces,
  estabilidad en curso con el nuevo valor, no cierre).
- Latencias por el proxy: (a) ui-updates 245,8 ms, access/status
  173,9 ms; (b) ui-updates 268,6 ms, access/status 239,8 ms —
  en rango, sin outlier nuevo (el máximo de la serie sigue 753,8 ms de
  v82b). Sin efecto en el veredicto (ver `informe-sesion-v86.md` §3.6).
- Montaje con incidencia en v86: la pasada (b) inicial se abortó
  por el reinicio del runtime/VM a las ~18:18 UTC (t+130 s, sin
  `fin.txt`; electron 92 líneas, proxy 7 eventos; el intento ya
  tenía ambas consultas de manifiesto — gap 18,678 s, 1ª +7,399 s,
  2ª +26,077 s — con `device_id f51f922c…`, coherente con
  pre-reinicio). La pasada (b) se **rehecha completa** tras el
  reinicio con DB y logs frescos (clon PID 1767, sondas (b) una
  sola ejecución, sesión 18:19:14–18:22:47); los artefactos del
  intento abortado se conservan (`logs/V86b-passthrough-ABORTADO/`,
  `logs/clon-sesion-v86b-ABORTADO.log`,
  `clon-sesion-v86b-ABORTADO.db`). Las cifras de v86 son las de la
  pasada rehecha.
- Sin incidencia de harness en la repetición: las sondas (b) se
  ejecutaron una sola vez, con `python3 probes-v86b.py` sin
  redirigir (lección v66 aplicada — el script escribe él mismo
  `logs/probes-v86b.txt` vía `OUT`); 13/13, shas idénticos a v85b;
  solo difieren las etiquetas v85b→v86b (los contadores RL
  coinciden: `remaining` 599, `reset` 60 — bucket fresco por
  ejecución única, como en v85). El log del clon (b) suma 28 líneas
  (2 [key] + 1 arranque + 1 sonda manual `GET /health` previa
  (18:19:09.449, mía) + 13 sondas + 5 sesión + 6 AutoBlur post-sesión
  — igual que en v85b).
  Sin efecto en el veredicto.
  Detalle en `cliente-local/sesion-v86/informe-sesion-v86.md` §3.13.
- Sin incidencia de fecha en v86: `analiza-sesion.py` ya fija
  `datetime(2026, 12, 7, …)` desde v44 y la sesión v86 corre el
  mismo día — los silencios salieron correctos al primer análisis.
