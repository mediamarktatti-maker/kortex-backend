# K07 /v1/client: solo el cliente anónimo efímero cambia (v32)

**RECONSTRUIDO, no el backend real.** Decimosexta ventana feed + Clerk
(2026-12-06, 19:01:59–19:02:15 UTC), informe en
`feed-clerk-v32/informe-feed-clerk-v32.md` +
`feed-clerk-v32/resultados-v32.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`868c3f39…` en
v31 → `d1fada21…` en v32) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6zcHEqhWZlT…` (v31) →
  `client_3N72Lq8RZf7Ni…` (v32) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796582382718` →
  `1796583731528` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v31** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30/v31 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v32: K01 retrocede a una sexta generación distinta

En v32 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:25:11 GMT`, PoP DEN,
  `CF-Cache-Status: HIT` — **nueva generación, la sexta LM distinta
  en seis ventanas, y RETROCEDE respecto a v31** (18:39:38 GMT LAX →
  16:25:11 GMT DEN): ni la de v31 ni la de v30 (13:47:07 GMT SJC) ni
  la de v29 (14:31:04 GMT ORD) ni la de v27 (16:05:06 GMT DFW) ni la
  antigua de v25/v28 (11:48:28 GMT ATL). Cuerpo byte-idéntico. Es la
  oscilación de generaciones documentada en v25: el LM NO es un
  observable estable — un LM que retrocede no es señal de nada.
- K02: LM `Sun, 06 Dec 2026 19:02:08 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — **nueva generación** (v31: 18:15:33 GMT,
  MIA, HIT). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v31. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo, antiguo o que retrocede no es señal
de nada mientras el cuerpo sea byte-idéntico. En ventanas futuras
basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **17ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v31 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v31). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados: 34/34/23/35/26/25 líneas).

## Comparación con el clon: sin incidencia en v32

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 12340, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). La comparación dio los valores correctos a la
primera (16/16 byte-idénticos a v31); sin la incidencia transitoria
0/0 B de v31.
