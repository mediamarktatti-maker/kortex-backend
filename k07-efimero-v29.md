# K07 /v1/client: solo el cliente anónimo efímero cambia (v29)

**RECONSTRUIDO, no el backend real.** Decimotercera ventana feed + Clerk
(2026-12-06, 17:35:21–17:35:38 UTC), informe en
`feed-clerk-v29/informe-feed-clerk-v29.md` +
`feed-clerk-v29/resultados-v29.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`8bb3f3b2…` en
v28 → `1912c5cf…` en v29) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6q2Eg7I94iA…` (v28) →
  `client_3N6rnlyG9S0nyj…` (v29) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796577655451` →
  `1796578526038` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v28** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v29: tercera generación distinta en tres ventanas

En v29 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 14:31:04 GMT`, PoP ORD,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v27
  16:05:06 GMT DFW ni la antigua de v25/v28 11:48:28 GMT ATL):
  tercera LM distinta en tres ventanas. Cuerpo byte-idéntico.
  Es la oscilación de generaciones documentada en v25: el LM NO
  es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:35:23 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — **nueva generación** (v27/v28:
  17:11:29 GMT, EWR/ORD): la generación servida cambia de ventana
  en ventana. Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v28. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **14ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v28 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v28). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`
(10 líneas), **conteo de líneas preservado en los 11 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v29

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 21994, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio. Incidencia de harness (sin
efecto en el resultado): el primer arranque se hizo con
`| tee log | head -5`; al cerrar `head`, el pipe se rompió y el
servidor dejó de responder (rc=52) tras 5 peticiones aunque el
proceso seguía vivo y en escucha. Se mató el proceso (PID 21892),
se re-arrancó **sin `head -5`** (solo `tee`) y la comparación se
repitió limpia. Lección de espera (v29): los `process.poll` con
timeout largo devuelven con ~190 s de retardo aparente mientras
la sesión avanza solo 15 s por tick — las esperas de sesión se
hicieron con `exec` + `sleep`, no con polls.
