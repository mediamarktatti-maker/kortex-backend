# Silencio ≥189 s con DUR=195 en v56

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v55
(`cliente-local/sesion-v56/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigesimosegunda vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55, v56). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 04:30:11.234 | 04:33:35 | **[203,766, 204,766] s** |
| (b) con clave | 04:34:59.417 | 04:38:24 | **[204,583, 205,583] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy (última línea Chromium − último POST):
+201,174 s (a) / +201,240 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,025 s, (b) 18,967 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +26,865 s — DENTRO de la banda de
  observación 25,34–30,00 s (a 1,525 s del borde inferior;
  **vuelve a la banda** tras salir por encima en v55, +32,644 s);
  (b) +26,266 s — dentro de la banda, a 0,926 s del borde
  inferior (v55b +25,360 s, a 0,020 s del borde — el valor más
  ajustado de la serie; v54b +25,908 s, a 0,568 s; v53b +25,740 s,
  a 0,400 s; v52b +24,903 s cayó POR DEBAJO por 0,437 s — 2ª vez
  por debajo en la serie tras v39b +25,184 s; v51b +26,037 s, a
  0,697 s del borde; v50b +27,543 s, a 2,203 s; v49b +25,469 s, a
  0,129 s; v48b +25,390 s, a 0,050 s; v47b +25,499 s, a 0,159 s;
  v46b +26,037 s, a 0,697 s; v45b +25,795 s, a 0,455 s; v43b
  +25,562 s, a 0,222 s) — solo observación, decisión v24 (el gap
  es el único criterio), se sigue vigilando en v57.
- `device_id` / `install_id` SE MANTIENE en v56:
  **`5ed50dbd036fef0b03a9568c2b93cb87`** (3ª/4ª pasada con el
  nuevo valor; antes `987207e7…` en v39–v54, 32 pasadas). Causa
  del cambio VERIFICADA en v55: la VM reinició a las 04:10:11 UTC
  entre v54b y v55a y `/etc/machine-id` se regeneró en el arranque
  (mtime 04:10:11); el `userdata-prev` de (a) — estado dejado por
  v55b — ya contiene `5ed50dbd…`, así que el cliente re-deriva el
  id en cada arranque desde la identidad de la máquina, no lo lee
  del userData preservado. La función exacta de derivación (qué
  hash de qué) sigue NO VERIFICADA (sha256/md5/sha1 del
  machine-id y uuid5 no coinciden). G-13: causa identificada;
  derivación exacta pendiente.
