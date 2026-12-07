# K07 /v1/client: solo el cliente anónimo efímero cambia (v33)

**RECONSTRUIDO, no el backend real.** Decimoseptima ventana feed + Clerk
(2026-12-06, 19:31:56–19:32:12 UTC), informe en
`feed-clerk-v33/informe-feed-clerk-v33.md` +
`feed-clerk-v33/resultados-v33.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`d1fada21…` en
v32 → `afd7cb29…` en v33) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N72Lq8RZf7Ni…` (v32) →
  `client_3N75zgFzNKadK…` (v33) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796583731528` →
  `1796585528284` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v32** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30/v31/v32 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v33: K01 retrocede a una séptima generación distinta

En v33 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 13:47:07 GMT`, PoP SJC,
  `CF-Cache-Status: HIT` — **nueva generación, la séptima LM distinta
  en siete ventanas, y RETROCEDE respecto a v32** (16:25:11 GMT DEN →
  13:47:07 GMT SJC): ni la de v32 ni la de v31 (18:39:38 GMT LAX) ni
  la de v29 (14:31:04 GMT ORD) ni la de v27 (16:05:06 GMT DFW) ni la
  antigua de v25/v28 (11:48:28 GMT ATL). Matiz: el instante y el PoP
  coinciden con los de v30 (13:47:07 GMT SJC) — es la misma
  generación servida por el mismo PoP, no un cambio. Cuerpo
  byte-idéntico. Es la oscilación de generaciones documentada en
  v25: el LM NO es un observable estable — un LM que retrocede no es
  señal de nada.
- K02: LM `Sun, 06 Dec 2026 19:32:05 GMT`, PoP IAD,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v32: 19:02:08 GMT,
  ATL, HIT). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v32. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo, antiguo o que retrocede no es señal
de nada mientras el cuerpo sea byte-idéntico. En ventanas futuras
basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **18ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v32 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v32). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada + hallazgo v33)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados: 34/34/23/35/26/25 líneas).

**Hallazgo v33:** el script de redacción NO cubre la cabecera
`Authorization:` — y en v33 Clerk devolvió en K07 un JWT de cliente
efímero en esa cabecera. El fichero `K07-client.curl-headers` se
redactó a mano tras el script (`Authorization: <redacted>`, 1 línea,
conteo 35 preservado; 0 `Authorization:` con valor en ningún
fichero). **Lección v33:** en v34, añadir al script de redacción la
regla `^Authorization:\s*\S+` → `Authorization: <redacted>` (en v32
el fichero ya venía redactado, así que el hueco no se vio hasta
v33). El JWT era del cliente anónimo efímero creado por la propia
sonda (no de javier) y no se reproduce en ningún informe.

## Comparación con el clon: sin incidencia en v33

El arranque del clon de comparación (18097) se hizo con `&` en
`muse.exec` (python PID 16948, parado por PID exacto; puerto 18097
libre al terminar), como pedía la lección de v27 — sin `clon.pid` de
shell envoltorio, y sin `head` en el pipe (lección v29). La
comparación dio los valores correctos a la primera (16/16
byte-idénticos a v32); el primer curl de comprobación dio 000 porque
el servidor aún arrancaba (200 a los ~5 s).
