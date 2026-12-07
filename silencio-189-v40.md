# Silencio ≥189 s con DUR=195 en v40

Fecha: 2026-12-06. Sesión packed 3.5.4 contra el clon v39
(`cliente-local/sesion-v40/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — decimosexta vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 23:01:29.429 | 23:04:52 | **[202,571, 203,571] s** |
| (b) con clave | 23:06:23.093 | 23:09:48 | **[204,907, 205,907] s** |

Ambos por encima de 189 s con más de 13 s de margen. Ancla proxy
(última línea Chromium − último POST): +199,919 s (a) / +201,579 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 18,038 s, (b) 18,782 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,687 s, (b) +26,179 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) vuelve
  a la banda tras caer 0,156 s bajo ella en v39b (+25,184 s, mayor
  excursión bajo la banda desde v24).
- `device_id`/`install_id` se MANTIENE en `987207e7…` (3ª/4ª pasada
  consecutiva con el nuevo valor de v39; causa del cambio sigue NO
  VERIFICADA).
- Detalle completo en `informe-sesion-v40.md` (§3.2, §3.3, §3.4).

## Propuesta

Mantener DUR=195 en v41. Sin cambio de criterio.
