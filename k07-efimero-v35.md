# K07 efímero + LM K01/K02 + redacción `Authorization:` — clon Dexter backend v35

**RECONSTRUIDO, no el backend real.** Bloque 2 de v35: decimonovena
ventana feed + Clerk (2026-12-06 20:32:08–20:32:25 UTC). Informe en
`feed-clerk-v35/informe-feed-clerk-v35.md`.

## 1. K07 `/v1/client`: solo id efímero + timestamps

El cuerpo crudo de K07 cambia de sha (`029054c2…` en v34 →
`db3425bf…` en v35) con el mismo tamaño (300 B). El diff muestra
solo dos campos:

- `response.id`: `client_3N78eZUy…` (v34) → `client_3N7DJ…`
  (v35) — id de cliente anónimo nuevo por petición (sin cookie de
  sesión, Clerk crea un cliente efímero en cada `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796586840377` →
  `1796589141790` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v34** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que
v25/v26/v27/v28/v29/v30/v31/v32/v33/v34 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## 2. LM de K01/K02

- K01 JWKS 450 B sha `5d8dd15b…` — **20ª ventana sin rotación**.
  LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX, `CF-Cache-Status:
  HIT` — **misma generación que v31/v34** (mismo instante y mismo
  PoP): la generación cacheada en LAX vuelve a servirse; no es un
  cambio. Cuerpo byte-idéntico.
- K02 environment 9.510 B crudo sha `17a4a508…`: LM `Sun, 06 Dec
  2026 20:32:18 GMT`, PoP EWR, `CF-Cache-Status: EXPIRED` —
  **nueva generación** (v34: 19:53:57 GMT, ATL, HIT). Cuerpo
  byte-idéntico.

La lección de v25 sigue vigente: el LM NO es un observable estable
(varias generaciones en caché a la vez, una por PoP); un LM nuevo,
antiguo o que retrocede no es señal de nada mientras el cuerpo sea
byte-idéntico. En ventanas futuras basta anotar LM + PoP.

## 3. Redacción `Authorization:` — lección v33 aplicada (2ª vez)

El script `redact-headers-v35.py` sigue incluyendo la regla
`^Authorization:\s*\S+` → `Authorization: <redacted>` y se aplicó
automáticamente: K07 quedó con `Authorization: <redacted>` (1
línea); **0 `Authorization:` con valor en ningún fichero**
(verificado por `grep -c` + grep de `Bearer`/`eyJ`: 0). En
K01/K02/K03/K08/K09 la única aparición es el nombre en
`access-control-expose-headers`, que no es un valor. Conteo de
líneas preservado en los 6 ficheros (34/34/23/35/26/25). El JWT era
del cliente anónimo efímero creado por la propia sonda (no de
javier) y no se reproduce en ningún informe.

## 4. Comparación con el clon v34: 16/16 byte-idénticas

Las 16 rutas de `compara-clon-v35.py` (clon v34, puerto 18097) son
byte-idénticas a la comparación v34 (mismos status, bytes y sha256).
El feed sigue en 3.5.4 (no hay 3.5.5). `/prod/latest-linux.yml`:
clon 404 NestJS 93 B vs R2 404 propia 27.150 B, misma situación
conocida, sin parche. C02/C04 siguen bloqueados (aprobación expirada
desde v17/v18), no reintentados.
