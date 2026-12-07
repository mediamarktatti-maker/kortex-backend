# Silencio ≥189 s con DUR=195 en v41

Fecha: 2026-12-06. Sesión packed 3.5.4 contra el clon v40
(`cliente-local/sesion-v41/`, DUR=195, feed `.../prod`).

## Veredicto

**ESTABLECIDO EN AMBAS PASADAS — decimoséptima vez consecutiva**
(v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, v36, v37,
v38, v39, v40, v41). Método fin.txt − último POST (intervalo de 1 s por
precisión de segundo):

| Sesión | Último POST (clon) | fin.txt | Silencio |
|---|---|---|---|
| (a) sin clave | 23:19:34.049 | 23:22:58 | **[203,951, 204,951] s** |
| (b) con clave | 23:24:28.714 | 23:27:53 | **[204,286, 205,286] s** |

Ambos por encima de 189 s con más de 14 s de margen. Ancla proxy
(última línea Chromium − último POST): +200,768 s (a) / +201,200 s
(b); mismo veredicto. Invariante de ventana: cero peticiones tras
el último POST en toda la ventana, Electron vivo en los 14
muestreos de cada pasada.

## Contexto

- Gap 1ª→2ª consulta de manifiesto: (a) 19,092 s, (b) 18,634 s —
  ambos > 17,5 s; el mínimo de la serie sigue 17,539 s (v24a).
  Clasificación v19 CONFIRMADA, no se reabre.
- 2ª consulta absoluta: (a) +27,695 s, (b) +26,766 s — **ambas
  dentro de la banda** de observación 25,34–30,00 s. La (b) se
  mantiene en banda tras volver en v40b (+26,179 s).
- `device_id`/`install_id` se MANTIENE en `987207e7…` (5ª/6ª pasada
  consecutiva con el nuevo valor de v39; causa del cambio sigue NO
  VERIFICADA).
- Detalle completo en `informe-sesion-v41.md` (§3.2, §3.3, §3.4).

## Propuesta

Mantener DUR=195 en v42. Sin cambio de criterio.
