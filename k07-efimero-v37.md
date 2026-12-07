# K07 efímero + LM K01/K02 + redacción `Authorization:` + `X-Clerk-Cell` se mantiene — clon Dexter backend v37

**RECONSTRUIDO, no el backend real.** Bloque 2 de v37: vigesimoprimera
ventana feed + Clerk (2026-12-06 21:19:53–21:20:08 UTC). Informe en
`feed-clerk-v37/informe-feed-clerk-v37.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`c71c397a…` en v36 →
`cf71b1a6beb1…` en v37) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7FwvxLInL0n…` (v36) → `client_3N7J7ZQ…`
  (v37) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796590440342` →
  `1796592005181` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v36** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35/v36 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **22ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 14:31:04 GMT`, PoP ORD, `CF-Cache-Status:
  HIT` — **nueva generación** (v36: 11:48:28 GMT, ATL, HIT).
  Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:53:57 GMT`, PoP LAX, `CF-Cache-Status: HIT` —
  **MISMA LM que v36** (v36: 20:53:57 GMT, DFW, EXPIRED; cambia el
  PoP y el estado de caché, no la generación). Cuerpo
  byte-idéntico. La cabecera `Age:` aparece ahora (HIT); en v36 no
  estaba (EXPIRED) — por eso el fichero de cabeceras de K02 pasa de
  35 a 36 líneas.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. `X-Clerk-Cell: cell_01` se mantiene en las 5 respuestas Clerk

En v37, las cabeceras de K01, K02, K07, K08 y K09 llevan
`X-Clerk-Cell: cell_01` (mismo valor en las 5, como en v36).
K03 (bundle clerk-js) sigue sin ella (23 líneas en v36 y en v37).
Los cuerpos no cambian; es solo una cabecera de respuesta de Clerk
(probable marcador de celda/región). **Sin parche**: el clon no
reproduce las cabeceras reales de Clerk en esas rutas (las sirve
como 401 sin clave / 404 NestJS con clave, divergencia de host
documentada desde v17); añadir una cabecera de Clerk a una respuesta
NestJS del clon no acercaría al original. Queda documentada como
observación para v38 (¿se mantiene el valor `cell_01`?).

## 4. Redacción `Authorization:` — lección v33 aplicada (4ª vez)

El script `redact-headers-v37.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` por fichero — lección v36: el contador
del script no distingue "cabecera redactada" de "nombre mencionado":
K02 tiene 1 mención del nombre en `access-control-expose-headers`;
K01/K03/K08/K09 tienen 0 menciones; K07 tiene 2: la redactada + el
nombre en `access-control-expose-headers`). Conteo de líneas preservado en los 6 ficheros (35/36/23/36/27/26 —
la +1 de K02 respecto a v36 es la cabecera `Age:`, ver §2).
El JWT era del cliente anónimo efímero creado por la propia sonda
(no de javier) y no se reproduce en ningún informe.

## 5. Comparación con el clon v36: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v37.py` (clon v36, puerto 18097) son
byte-idénticas a la comparación v36 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
