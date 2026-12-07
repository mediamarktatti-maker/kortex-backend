# K07 /v1/client: solo el cliente anónimo efímero cambia (v26)

**RECONSTRUIDO, no el backend real.** Décima ventana feed + Clerk
(2026-12-06, 16:53:06–16:53:15 UTC), informe en
`feed-clerk-v26/informe-feed-clerk-v26.md` +
`feed-clerk-v26/resultados-v26.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`0970acc9…` en
v25 → `f54c9b44…` en v26) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6mfBHvuGzacSDC1NGR0CSn9d0` (v25) →
  `client_3N6jPb70dL1bv08F9sWLR1PSKYf` (v26) — id de cliente anónimo
  nuevo por petición (sin cookie de sesión, Clerk crea un cliente
  efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796575991173` →
  `1796574387619` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v25** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25 ya documentaba
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v26: generaciones frescas, sin oscilación intra-ventana

En v26 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:53:06 GMT`, PoP IAD,
  `CF-Cache-Status: HIT` — generación fresca.
- K02: LM `Sun, 06 Dec 2026 16:53:08 GMT`, PoP DFW,
  `CF-Cache-Status: EXPIRED` — generación fresca.

Cuerpos byte-idénticos a v25. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **11ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v25 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v25). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 11 ficheros** (assert por
fichero; 0 truncados, a diferencia de la primera pasada de v25).
