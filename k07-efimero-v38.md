# K07 efímero + feed — vigesimosegunda ventana (v38)

**RECONSTRUIDO, no el backend real.** Bloque 2 de v38: feed R2 +
Clerk, vigesimosegunda ventana, 2026-12-06 21:55:29–21:55:36 UTC.
Informe en `feed-clerk-v38/informe-feed-clerk-v38.md`.

## Veredicto

**SIN CAMBIOS reales de cuerpo. 11/11 sondas sin cambios de cuerpo.**
El feed R2 sigue en **3.5.4** (no hay 3.5.5): `latest.yml` 357 B sha
`dcee3111…`, `latest-mac.yml` 864 B sha `a7fb4f23…`, manifiesto OTA
65.621 B sha `8015aa08…`, `latest-linux.yml` 404 27.150 B sha
`62c1c0b2…`, HEAD instalador 3.5.4 `Content-Length: 115048880`,
mismo ETag/LM. Clerk públicos byte-idénticos a v37: K01 JWKS 450 B
sha `5d8dd15b…` (**23ª ventana sin rotación**), K02 environment
9.510 B crudo sha `17a4a508…`, K03 bundle 5.125.12 320.433 B sha
`905c8681…`, K08 `/sign-in` 404 19 B sha `b16e1576…`, K09
`/oauth/authorize` 302 74 B sha `15591e66…`. **K07 `/v1/client`
solo cambia el id de cliente anónimo efímero + timestamps** (300 B,
sha `a12b4481…`, normalizado byte-idéntico a v37 — ver §1). El clon
v37 sirve el feed byte-idéntico al real y las 16 rutas de
comparación son byte-idénticas a v37.

## 1. K07: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`cf71b1a6beb1…` en v37 →
`a12b4481e17a…` en v38) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7J7ZQ3DbmfrO7PY3SkRnhuhnC` (v37) →
  `client_3N7NQxQGeeBDGgnFD1pCbErUMIm` (v38) — id de cliente anónimo
  nuevo por petición (sin cookie de sesión, Clerk crea un cliente
  efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796592005181` →
  `1796594133490` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v37** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36/v37 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02 (nuevas generaciones, mismo cuerpo) + `X-Clerk-Cell` DESAPARECE

- K01: LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX,
  `CF-Cache-Status: HIT` — **nueva generación** (v37: 14:31:04 GMT,
  ORD). Cuerpo byte-idéntico.
- K02: LM `Sun, 06 Dec 2026 21:55:30 GMT`, PoP SJC,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v37: 20:53:57
  GMT, LAX, HIT). Cuerpo byte-idéntico.

**`X-Clerk-Cell: cell_01` DESAPARECE en v38: 0 ocurrencias en las 6
respuestas Clerk** (v37: presente en K01/K02/K07/K08/K09; K03 nunca
la tuvo). Es un cambio de cabecera aguas arriba (Clerk/Cloudflare):
los cuerpos no cambian y el clon nunca sirvió esa cabecera, así que
**sin parche**. Vigilar en v39 si vuelve o se confirma la retirada.

Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk;
líneas preservadas 34/34/23/35/26/25 (K01/K02/K07/K08/K09 pierden
1 línea cada uno por la desaparición de `X-Clerk-Cell`; K02 pierde
además la cabecera `Age:` al pasar a EXPIRED). Verificado
por `grep -c` por fichero (lección v36): solo K07 tiene una
`Authorization:` redactada real (1 línea, el JWT efímero del
cliente anónimo); K02 tiene 1 mención del nombre en
`access-control-expose-headers`; K01/K03/K08/K09 tienen 0
menciones; **0 `Authorization:` con valor en ningún fichero**
(`grep Bearer`/`eyJ`: 0). `pk_live` en K03 = 1 (el prefijo literal,
sin valor). La bajada de líneas respecto a v37 (35/36/23/36/27/26)
es justo la cabecera `X-Clerk-Cell` perdida (1 línea en K01/K02/
K07/K08/K09) más, en K02, la cabecera `Age:` (EXPIRED en v38, HIT
en v37).

Comparación con el clon v37 (puerto 18097): **16/16 rutas
byte-idénticas a la comparación v37**. `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B (situación conocida,
sin parche). C02/C04 siguen bloqueados (aprobación expirada desde
v17/v18), no reintentados.
