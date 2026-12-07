# K07 efímero + LM K01/K02 + redacción `Authorization:` + cabecera nueva `X-Clerk-Cell` — clon Dexter backend v36

**RECONSTRUIDO, no el backend real.** Bloque 2 de v36: vigésima
ventana feed + Clerk (2026-12-06 20:53:47–20:54:03 UTC). Informe en
`feed-clerk-v36/informe-feed-clerk-v36.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`db3425bf…` en v35 →
`c71c397a…` en v36) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N7DJ…` (v35) → `client_3N7FwvxLInL0n…`
  (v36) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796589141790` →
  `1796590440342` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v35** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34/v35 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **21ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 11:48:28 GMT`, PoP ATL, `CF-Cache-Status:
  HIT` — **nueva generación** (v35: 18:39:38 GMT, LAX, HIT).
  Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:53:57 GMT`, PoP DFW, `CF-Cache-Status: EXPIRED` —
  **nueva generación** (v35: 20:32:18 GMT, EWR, EXPIRED). Cuerpo
  byte-idéntico.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. NOVEDAD: cabecera nueva `X-Clerk-Cell: cell_01` en 5 respuestas Clerk

En v36, las cabeceras de K01, K02, K07, K08 y K09 llevan una línea
nueva que en v35 no existía:

- `X-Clerk-Cell: cell_01` (mismo valor en las 5 respuestas).

K03 (bundle clerk-js) no la lleva (23 líneas en v35 y en v36).
Los cuerpos no cambian; es solo una cabecera de respuesta nueva de
Clerk (probable marcador de celda/región del backend de Clerk).
**Sin parche**: el clon no reproduce las cabeceras reales de Clerk
en esas rutas (las sirve como 401 sin clave / 404 NestJS con clave,
divergencia de host documentada desde v17); añadir una cabecera de
Clerk a una respuesta NestJS del clon no acercaría al original.
Queda documentada como observación para v37 (¿se mantiene el valor
`cell_01`?).

## 4. Redacción `Authorization:` — lección v33 aplicada (3ª vez)

El script `redact-headers-v36.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` + grep de `Bearer`/`eyJ`: 0). En
K01/K02/K03/K08/K09 la única aparición es el nombre en
`access-control-expose-headers`, que no es un valor. Conteo de líneas preservado
en los 6 ficheros (35/35/23/36/27/26 — la +1 respecto a v35
(34/34/23/35/26/25) es la cabecera nueva `X-Clerk-Cell` del §3).
El JWT era del cliente anónimo efímero creado por la propia sonda
(no de javier) y no se reproduce en ningún informe.

## 5. Comparación con el clon v35: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v36.py` (clon v35, puerto 18097) son
byte-idénticas a la comparación v35 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
