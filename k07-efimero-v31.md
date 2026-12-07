# K07 /v1/client: solo el cliente anónimo efímero cambia (v31)

**RECONSTRUIDO, no el backend real.** Decimoquinta ventana feed + Clerk
(2026-12-06, 18:39:31–18:39:46 UTC), informe en
`feed-clerk-v31/informe-feed-clerk-v31.md` +
`feed-clerk-v31/resultados-v31.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`0cfd826f…` en
v30 → `868c3f39…` en v31) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6wgglRsuBtj…` (v30) →
  `client_3N6zcHEqhWZlT…` (v31) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796580937188` →
  `1796582382718` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v30** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v31: quinta generación distinta en cinco ventanas (K01)

En v31 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v30
  13:47:07 GMT SJC ni la de v29 14:31:04 GMT ORD ni la de v27
  16:05:06 GMT DFW ni la antigua de v25/v28 11:48:28 GMT ATL):
  quinta LM distinta en cinco ventanas. Cuerpo byte-idéntico. Es la
  oscilación de generaciones documentada en v25: el LM NO es un
  observable estable.
- K02: LM `Sun, 06 Dec 2026 18:15:33 GMT`, PoP MIA,
  `CF-Cache-Status: HIT` — **misma generación que en v30**
  (18:15:33 GMT, MIA); solo cambia `CF-Cache-Status` (EXPIRED en
  v30 → HIT en v31). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v30. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **16ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v30 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v30). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — transitoria en v31

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 8309, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). **Incidencia transitoria:** la primera ejecución de
`compara-clon-v31.py` dio 0/0 B en las 16 rutas (curl sin conexión en
ese instante); el clon estaba escuchando y la repetición inmediata
dio los valores correctos, 16/16 byte-idénticos a v30. Lección de
espera (v29): las esperas de sesión se hacen con `exec` + `sleep`,
no con `process.poll`.
