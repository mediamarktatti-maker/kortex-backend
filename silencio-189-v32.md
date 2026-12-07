# Silencio >=189 s con DUR=195 — clon Dexter backend v32

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v31 (DUR=195), informe en
`cliente-local/sesion-v32/informe-sesion-v32.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (octava vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,034, 204,034] s — ESTABLECIDO.**
- (b) **[202,843, 203,843] s — ESTABLECIDO.**
- Ancla proxy: [202,879, 203,879] / [202,529, 203,529] s; mismo
  veredicto. Última línea Chromium: +200,330 s (a) / +199,804 s (b)
  tras el último POST.

Octava versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s;
v31 midió [205,445, 206,445] / [204,565, 205,565] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17,4 − t_últimoPOST; fin − proxy_start
[212,400, 213,400] s (a) / [212,381, 213,381] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v33.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre; margen estrecho en (b)

- Gap (a) **18,665 s** (1ª +8,606 s / 2ª +27,271 s).
- Gap (b) **17,627 s** (1ª +9,049 s / 2ª +26,676 s).
- Ambos > 17,5 s. El gap (b) es el segundo más bajo de la serie de
  43 sesiones, a solo 0,127 s del umbral (el mínimo sigue siendo
  17,539 s de v24a, a 0,039 s). Las dos absolutas caen dentro de la
  banda observada 25,34–30,00 s. Ninguna es el criterio de reapertura
  (solo el gap lo es).

El mínimo de la serie (43 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v33.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (6ª y 7ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v32 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — sexta y séptima
pasada consecutiva con ese id (v30a, v30b, intento v31-updater, v31a,
v31b, v32a, v32b), verificado también en el leveldb del userData
previo de cada pasada. Causa del cambio de v30 sigue NO VERIFICADA
(la pista del reinicio del servicio de v30 no tiene confirmación
nueva: en v32 no hubo reinicio y el id se mantuvo). `install_id` ==
`device_id` en cada sesión. No es regresión del clon (no asigna ni
valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Sin incidencia de harness en v32 (lección v31 aplicada)

A diferencia de v31, en v32 el cambio de `app-update.yml` a
`.../prod` se hizo **inmediatamente después de copiar `packed/`**,
antes de arrancar el clon y antes de la primera sonda: la pasada (a)
fue válida al primer intento (canal `prod`, `reason: 'main_mismatch'`).
No hubo intento con `/updater` que preservar ni repetición.
Matiz cosmético: los scripts copiados de v31 por `sed` conservaban
el texto `clon v30` en las líneas `say` de los `run-sesion-v32*.sh` y
en la cabecera de `probes-autoblur-v32b.py`; corregido a `clon v31`
tras las sesiones para que la copia a v33 herede el texto correcto.
Los `run.log` ya escritos conservan el texto viejo; sin efecto en
los resultados.

## Latencia: `access/status` (b) 318,9 ms, nuevo máximo de la serie

`access/status` en (b) tardó 318,9 ms (proxy), por encima del máximo
anterior de la serie (238,8 ms). Un solo dato de latencia, sin
desviación de comportamiento: mismo status, mismo cuerpo (48 B),
mismo patrón. Se anota como observación, no como regresión.
