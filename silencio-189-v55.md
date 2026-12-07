# Silencio ≥189 s con DUR=195 en v55

Fecha: 2026-12-07. Sesión packed 3.5.4 contra el clon v54
(`cliente-local/sesion-v55/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — trigesimoprimera vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41, v42, v43, v44, v45, v46, v47, v48, v49, v50, v51, v52, v53, v54, v55). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 04:12:02.351 | 04:15:19 | **[196,649, 197,649] s** |
| (b) con clave | 04:17:25.645 | 04:20:51 | **[205,355, 206,355] s** |

Ambos por encima de 189 s con más de 7 s de margen (la (a) es la más
ajustada de la serie reciente por el 1er manifiesto tardío, ver
Contexto). Ancla proxy (última línea Chromium − último POST):
+193,672 s (a) / +202,359 s (b); mismo veredicto. Invariante de
ventana: cero peticiones tras el último POST en toda la ventana,
Electron vivo en los 14 muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 17,598 s, (b) 19,065 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a) — el
  gap (a) queda a solo 0,059 s del mínimo histórico, el más ajustado
  desde v24a. Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +32,644 s — POR ENCIMA de la banda de
  observación 25,34–30,00 s (por 2,644 s; 1ª vez que la (a) sale por
  arriba — el 1er manifiesto llegó tarde, +15,046 s, primer arranque
  tras el reinicio de la VM); (b) +25,360 s — dentro de la banda,
  a 0,020 s del borde inferior (el valor más ajustado de la serie;
  v54b +25,908 s, a 0,568 s del borde; v53b +25,740 s, a 0,400 s;
  v52b +24,903 s cayó POR DEBAJO por 0,437 s — 2ª vez por debajo en la serie tras v39b +25,184 s;
  v51b +26,037 s, a 0,697 s del borde; v50b +27,543 s, a 2,203 s;
  v49b +25,469 s, a 0,129 s; v48b +25,390 s, a 0,050 s; v47b
  +25,499 s, a 0,159 s; v46b +26,037 s, a 0,697 s; v45b +25,795 s,
  a 0,455 s; v43b +25,562 s, a 0,222 s) — solo observación,
  decisión v24 (el gap es el único criterio), se sigue vigilando
  en v56.
- `device_id` / `install_id` CAMBIA en v55: `987207e7…` (estable
  v39–v54, 32 pasadas) → **`5ed50dbd036fef0b03a9568c2b93cb87`**
  (1ª/2ª pasada con el nuevo valor). Causa del cambio VERIFICADA:
  la VM reinició a las 04:10:11 UTC entre v54b y v55a y
  `/etc/machine-id` se regeneró en el arranque (mtime 04:10:11);
  el `userdata-prev` de (a) aún contiene `987207e7…`, así que el
  cliente re-deriva el id en cada arranque desde la identidad de
  la máquina, no lo lee del userData preservado. La función exacta
  de derivación (qué hash de qué) sigue NO VERIFICADA (sha256/md5/
  sha1 del machine-id y uuid5 no coinciden). G-13: causa
  identificada; derivación exacta pendiente.
