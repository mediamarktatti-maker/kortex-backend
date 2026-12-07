# K07 /v1/client: solo el cliente anónimo efímero cambia (v28)

**RECONSTRUIDO, no el backend real.** Duodécima ventana feed + Clerk
(2026-12-06, 17:20:44–17:20:58 UTC), informe en
`feed-clerk-v28/informe-feed-clerk-v28.md` +
`feed-clerk-v28/resultados-v28.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`dd9c40f2…` en
v27 → `8bb3f3b2…` en v28) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6otUaU8Rg9D…` (v27) →
  `client_3N6q2Eg7I94iA…` (v28) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796577092261` →
  `1796577655451` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v27** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v28: K01 vuelve a la generación antigua, K02 misma LM desde otro PoP

En v28 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 11:48:28 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — generación ANTERIOR a la de v27
  (16:05:06 GMT, DFW) y **la misma LM que la generación antigua
  de v25** (11:48:28): otra copia en caché del edge. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:11:29 GMT`, PoP ORD,
  `CF-Cache-Status: HIT` — **misma LM que en v27** (17:11:29 GMT),
  pero servida desde otro PoP (EWR → ORD) y con otro estado de caché
  (EXPIRED → HIT): la misma generación vista desde otro PoP.

Cuerpos byte-idénticos a v27. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM antiguo no es señal de nada mientras el
cuerpo sea byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **13ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v27 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v27). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`
(10 líneas), **conteo de líneas preservado en los 11 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v28

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 18991, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio.
