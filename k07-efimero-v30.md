# K07 /v1/client: solo el cliente anónimo efímero cambia (v30)

**RECONSTRUIDO, no el backend real.** Decimocuarta ventana feed + Clerk
(2026-12-06, 18:15:31–18:15:50 UTC), informe en
`feed-clerk-v30/informe-feed-clerk-v30.md` +
`feed-clerk-v30/resultados-v30.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`1912c5cf…` en
v29 → `0cfd826f…` en v30) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6rnlyG9S0ny…` (v29) →
  `client_3N6wgglRsuBtj…` (v30) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796578526038` →
  `1796580937188` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v29** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v30: cuarta generación distinta en cuatro ventanas

En v30 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 13:47:07 GMT`, PoP SJC,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v29
  14:31:04 GMT ORD ni la de v27 16:05:06 GMT DFW ni la antigua de
  v25/v28 11:48:28 GMT ATL): cuarta LM distinta en cuatro ventanas.
  Cuerpo byte-idéntico. Es la oscilación de generaciones
  documentada en v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 18:15:33 GMT`, PoP MIA,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v29: 17:35:23
  GMT, ATL): la generación servida cambia de ventana en ventana.
  Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v29. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **15ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v29 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v29). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v30

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 3859, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). Comparación limpia a la primera: 16/16 rutas
byte-idénticas a v29. Lección de espera (v29): las esperas de sesión
se hacen con `exec` + `sleep`, no con `process.poll`.
