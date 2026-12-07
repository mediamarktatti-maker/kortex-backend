# Silencio >=189 s con DUR=195 — clon Dexter backend v33

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v32 (DUR=195), informe en
`cliente-local/sesion-v33/informe-sesion-v33.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (novena vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,595, 204,595] s — ESTABLECIDO.**
- (b) **[203,646, 204,646] s — ESTABLECIDO.**
- Ancla proxy: [203,443, 204,443] / [203,520, 204,520] s; mismo
  veredicto. Última línea Chromium: +200,173 s (a) / +200,345 s (b)
  tras el último POST.

Novena versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32, v33) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s;
v31 midió [205,445, 206,445] / [204,565, 205,565] s;
v32 midió [203,034, 204,034] / [202,843, 203,843] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17,7 − t_últimoPOST; fin − proxy_start
[212,772, 213,772] s (a) / [212,673, 213,673] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v34.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre; margen recuperado

- Gap (a) **18,891 s** (1ª +8,550 s / 2ª +27,441 s).
- Gap (b) **18,860 s** (1ª +8,464 s / 2ª +27,324 s).
- Ambos > 17,5 s. Tras el aviso de v32 (gap (b) 17,627 s, segundo
  más bajo de la serie de 43 sesiones a 0,127 s del umbral), los gaps
  de v33 vuelven al centro de la serie (18,86–18,89 s). El mínimo
  sigue siendo 17,539 s de v24a, a 0,039 s. Las dos absolutas caen
  dentro de la banda observada 25,34–30,00 s. Ninguna es el criterio
  de reapertura (solo el gap lo es).

El mínimo de la serie (45 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v34.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (8ª y 9ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v33 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — octava y novena
pasada consecutiva con ese id (v30a, v30b, intento v31-updater, v31a,
v31b, v32a, v32b, v33a, v33b), verificado también en el leveldb del userData
final de (b). Causa del cambio de v30 sigue NO VERIFICADA
(la pista del reinicio del servicio de v30 no tiene confirmación
nueva: en v33 no hubo reinicio y el id se mantuvo). `install_id` ==
`device_id` en cada sesión. No es regresión del clon (no asigna ni
valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Sin incidencia de harness en v33 (lección v31/v32 aplicada)

Como en v32, en v33 el cambio de `app-update.yml` a
`.../prod` se hizo **inmediatamente después de copiar `packed/`**,
antes de arrancar el clon y antes de la primera sonda: la pasada (a)
fue válida al primer intento (canal `prod`, `reason: 'main_mismatch'`).
No hubo intento con `/updater` que preservar ni repetición.
Matiz cosmético: los scripts copiados de v32 por `sed` conservaban
el texto `clon v31` en las líneas `say` de los `run-sesion-v33*.sh` y
`Clon v30 propio` en `start-clon-v33*.sh` / `arranca-clon-v33b.py` /
`probes-v33*.sh`; corregido a `clon v32` / `Clon v32 propio` ANTES de
las sesiones para que la copia a v34 herede el texto correcto (en
v32 la corrección se hizo tras las sesiones).

## Latencia: sin outlier nuevo en v33

`access/status` 155,8 ms (a) / 129,3 ms (b) y `ui-updates` 171,5 ms
(a) / 191,9 ms (b) — todos en rango de la serie (el máximo de
`access/status` sigue siendo 318,9 ms de v32b; el de `ui-updates`
sigue siendo 659,2 ms de v25a). OPTIONS 2,2/3,5 ms, en rango
(1,6–7,3 ms). Sin outlier nuevo.
