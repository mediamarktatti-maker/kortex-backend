# K07 efímero + feed — vigesimotercera ventana (v39)

**RECONSTRUIDO, no el backend real.** Bloque 4 de v39: feed R2 +
Clerk, vigesimotercera ventana, 2026-12-06 22:33:25–22:33:42 UTC.
Informe en `feed-clerk-v39/informe-feed-clerk-v39.md`.

## Veredicto

**SIN CAMBIOS reales de cuerpo. 11/11 sondas sin cambios de cuerpo.**
El feed R2 sigue en **3.5.4** (no hay 3.5.5): `latest.yml` 357 B sha
`dcee3111…`, `latest-mac.yml` 864 B sha `a7fb4f23…`, manifiesto OTA
65.621 B sha `8015aa08…`, `latest-linux.yml` 404 27.150 B sha
`62c1c0b2…`, HEAD instalador 3.5.4 `Content-Length: 115048880`,
mismo ETag/LM. Clerk públicos byte-idénticos a v38: K01 JWKS 450 B
sha `5d8dd15b…` (**24ª ventana sin rotación**), K02 environment
9.510 B crudo sha `17a4a508…`, K03 bundle 5.125.12 320.433 B sha
`905c8681…`, K08 `/sign-in` 404 19 B sha `b16e1576…`, K09
`/oauth/authorize` 302 74 B sha `15591e66…`. **K07 `/v1/client`
solo cambia el id de cliente anónimo efímero + timestamps** (300 B,
sha `6527cebf…`, normalizado byte-idéntico a v38 — ver §1). El clon
v38 sirve el feed byte-idéntico al real y las 16 rutas de
comparación son byte-idénticas a v38.

## 1. K07: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`a12b4481e17a…` en v38 →
`6527cebf3c76…` en v39) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7NQxQGeeBDGgnFD1pCbErUMIm` (v38) →
  `client_3N7S4AVKLK2LE55hkLpFEB6H5kU` (v39) — id de cliente anónimo
  nuevo por petición (sin cookie de sesión, Clerk crea un cliente
  efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796594133490` →
  `1796596418370` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v38** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36/v37/v38 ya
documentaban ("normalizado, byte-idéntico"). **No es un cambio del
backend.**

## 2. LM de K01/K02 (nuevas generaciones, mismo cuerpo) + `X-Clerk-Cell` sigue ausente

- K01: LM `Sun, 06 Dec 2026 16:25:11 GMT`, PoP DEN,
  `CF-Cache-Status: HIT` — **LM distinta** (v38: 18:39:38 GMT, LAX).
  La LM retrocede a una generación anterior servida por otro PoP;
  cuerpo byte-idéntico.
- K02: LM `Sun, 06 Dec 2026 22:33:35 GMT`, PoP MIA,
  `CF-Cache-Status: HIT` — **nueva generación** (v38: 21:55:30 GMT,
  SJC, EXPIRED). Cuerpo byte-idéntico.

**`X-Clerk-Cell` sigue AUSENTE en v39: 0 ocurrencias en las 6
respuestas Clerk** (v38: 0; v37: presente en K01/K02/K07/K08/K09;
K03 nunca la tuvo). Segunda ventana consecutiva sin la cabecera:
se confirma la tendencia a retirada por parte de Clerk. Los cuerpos
no cambian y el clon nunca sirvió esa cabecera, así que **sin
parche**. Vigilar en v40 si vuelve.

Redacción: NEL + set-cookie redactados en 6/6 ficheros Clerk;
líneas preservadas 34/34/23/35/26/25 (K01/K02/K03/K07/K08/K09 —
idénticas a v38; sin pérdida de líneas esta ventana porque
`X-Clerk-Cell` ya no estaba en v38). Verificado por `grep -c` por
fichero (lección v36): solo K07 tiene una `Authorization:` redactada
real (1 línea, el JWT efímero del cliente anónimo); **0
`Authorization:` con valor en ningún fichero** (`grep Bearer`/`eyJ`:
0). `pk_live` en K03 = 1 (el prefijo literal, sin valor).

Comparación con el clon v38 (puerto 18097): **16/16 rutas
byte-idénticas a la comparación v38** (0 rutas distintas vs
`clon-comparacion-v38.json`). `/prod/latest-linux.yml`: clon 404
NestJS 93 B vs R2 404 propia 27.150 B (situación conocida, sin
parche). C02/C04 siguen bloqueados (aprobación expirada desde
v17/v18), no reintentados.
