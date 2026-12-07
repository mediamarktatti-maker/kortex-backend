# K07 /v1/client: solo el cliente anónimo efímero cambia (v27)

**RECONSTRUIDO, no el backend real.** Undécima ventana feed + Clerk
(2026-12-06, 17:11:20–17:11:35 UTC), informe en
`feed-clerk-v27/informe-feed-clerk-v27.md` +
`feed-clerk-v27/resultados-v27.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`f54c9b44…` en
v26 → `dd9c40f2…` en v27) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6jPb70dL1bv08F9sWLR1PSKYf` (v26) →
  `client_3N6ot…` (v27) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796574387619` →
  `1796577092261` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v26** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v27: K01 retrocede por oscilación de caché, K02 fresca

En v27 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:05:06 GMT`, PoP DFW,
  `CF-Cache-Status: HIT` — generación ANTERIOR a la de v26
  (16:53:06 GMT, IAD): otra copia en caché del edge. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:11:29 GMT`, PoP EWR,
  `CF-Cache-Status: EXPIRED` — generación fresca.

Cuerpos byte-idénticos a v26. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **12ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v26 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v26). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 11 ficheros** (assert por
fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon)

El arranque del clon de comparación (18097) con `&` dentro de un
`muse.exec` guardó en `clon.pid` el PID del shell envoltorio
(16596), no el del python (16598); el servidor se paró por el PID
exacto del python. En v28: arrancar el clon de comparación en
primer plano de `muse.exec` (como las sesiones) y parar por el PID
del proceso python.
