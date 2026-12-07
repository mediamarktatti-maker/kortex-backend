# JWKS de Clerk — re-observación y procedencia (v5, bloque 1)

**Fecha del trabajo:** 2026-12-06 ~10:41–10:45 UTC.
**Alcance:** solo re-observación y comparación. NO se editó ningún archivo
existente (`auth/jwks-observado.json`, `auth/auth_strict.py`,
`auth/test_auth_strict.py`, `server.py`, v1–v4, captura-total: intactos).
No se arrancó ningún servidor local; no quedan procesos ni puertos en uso.
No se usó `/tmp` para ZIPs (no hubo ZIPs en esta tarea).

## 1. Estado previo (lo que se sabía)

- `auth/jwks-observado.json` (v3): 1 clave RSA 2048, `kid`
  `ins_3F404ppXJ8eLkm7OVzoOnssJjwQ`, `alg RS256`, `use sig`, `e AQAB`.
- Procedencia **sin documentar**: el trabajador anterior dejó el archivo
  sin registro de fetch (URL/hora) en `backend-hunt` (ver
  `auth/README-auth.md` § "Qué quedó NO VERIFICADO" e
  `auth/INTEGRACION.md` §4).
- El `kid` coincide con el `instance_id` de la instancia Clerk
  (`ins_3F40...`, cabecera `x-clerk-instance-id` del GET a
  `/v1/environment` del 2026-12-05 10:05:14 GMT, 200, 9.510 B).
- `iss` esperado por `auth_strict.py`: `https://clerk.dexterai.org`
  (Frontend API derivada de la clave publicable `pk_live_…` del renderer).

## 2. Búsqueda del endpoint correcto en el código cliente

- `~/workspace/dexter-forense/fuente/src-main/main.js`: 9 menciones de
  `clerk` (IPC `clerk-oauth:*`, `clerk-token:*`, persistencia del JWT en
  `clerk-client-jwt.txt`), pero **0 ocurrencias** de `clerk.dexterai.org`,
  `jwks`, `frontendApi`, `pk_live_` o `.well-known`. El `main.js` NO
  contiene la configuración Clerk: vive en el renderer.
- `~/workspace/dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js`
  (bundle `@clerk/clerk-js` 5.125.12): **0 ocurrencias** de los literales
  `jwks` ni `.well-known`. La URL del JWKS la construye el SDK en
  tiempo de ejecución, no es un literal del bundle.
- Endpoint usado: el estándar del SDK de Clerk para la Frontend API,
  `https://<frontendApi>/.well-known/jwks.json`, es decir
  **`https://clerk.dexterai.org/.well-known/jwks.json`**. Es el mismo
  host que sirvió `/v1/environment` en vivo en la caza del backend
  (2026-12-05, HTTP 200). La confirmación de que es el endpoint
  correcto es el propio resultado: 200 con la clave cuyo `kid` es el
  `instance_id` de la instancia Dexter (ver §3).

## 3. Fetch registrado (re-observación)

**Comando exacto** (ejecutado en primer plano con `muse.exec`,
2026-12-06):

```bash
date -u '+FECHA UTC: %Y-%m-%d %H:%M:%S UTC (%s)'
curl -sS -D /home/hatch/workspace/dexter-clon/jwks-reobservado-20261206.headers.txt \
     -o /home/hatch/workspace/dexter-clon/jwks-reobservado-20261206.body.json \
     -w 'HTTP %{http_code} | bytes %{size_download} | tiempo %{time_total}s | content-type %{content_type}\n' \
     'https://clerk.dexterai.org/.well-known/jwks.json'
sha256sum /home/hatch/workspace/dexter-clon/jwks-reobservado-20261206.body.json
```

**Resultado:**

| Campo | Valor |
|---|---|
| Fecha/hora (UTC) | **2026-12-06 10:41:31 UTC** (epoch 1796553691); `Date:` de la respuesta 10:41:33 GMT |
| URL | `https://clerk.dexterai.org/.well-known/jwks.json` |
| Status HTTP | **200 OK** |
| Tamaño | **450 bytes** |
| Tiempo | 0,908 s |
| `Content-Type` | `application/json` |
| sha256 del cuerpo | `5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4` |
| `Server` | `cloudflare` |
| `CF-Cache-Status` | `HIT`, `Age: 2581250` (~29,9 días en caché edge) |
| `Last-Modified` | **Fri, 06 Nov 2026 13:40:42 GMT** |
| `Cache-Control` | `public, max-age=14400` |
| `clerk-api-version` | `2025-11-10` |
| `x-clerk-instance-id` | `ins_3F404ppXJ8eLkm7OVzoOnssJjwQ` (= el `kid`, ver §4) |
| `x-clerk-trace-id` | `5fc1598fb4de46212c1f8d49bec0048b` |
| `CF-Ray` | `a65aadc90dc9ebe4-SJC` |

**Cuerpo completo de la respuesta (450 B, clave PÚBLICA por diseño):**

```json
{"keys":[{"use":"sig","kty":"RSA","kid":"ins_3F404ppXJ8eLkm7OVzoOnssJjwQ","alg":"RS256","n":"007cffkRlisfRgDlZCgWC0bAlASlixTTuPcTupVm8FlBC5g_ndUimfWlFziPuVk3az_yCBzyZDgsDbBSWj7Fs1gO6spKY227Zep_Vg5fQulwtSTlLvWdq8b_h1NCW7TL65MwcfNBfLJ1BfozzpLI1IULvdmoTqrLw95annoeRynx6PX0xH1QbLwuRKQc1oU0fNnD9wxFrmOjMMLWGUdHxEyB3fiTpBANtASika1G3RLbPtbt6UX_ARWef9X24yhVwktUA86s8n7KBIdWefxI0iEThfKZ-5kB0yayZJ_JW5JwiPXOC7InpCtRCSYtDz6RNe3bAC-o4pimk1rMu1ShMw","e":"AQAB"}]}
```

**Evidencia guardada** (archivos nuevos, no modifican nada existente):

- `~/workspace/dexter-clon/jwks-reobservado-20261206.body.json` (450 B,
  sha256 `5d8dd15b…fc8a4`)
- `~/workspace/dexter-clon/jwks-reobservado-20261206.headers.txt`
  (cabeceras tal cual, con `Set-Cookie` y el token de la URL NEL de
  Cloudflare redactados, igual que en
  `backend-hunt/clerk-supabase/clerk-environment-headers.txt`)

## 4. Comparación de kids (y del resto de la clave)

| Campo | `auth/jwks-observado.json` (v3) | Re-observado 2026-12-06 | ¿Igual? |
|---|---|---|---|
| Nº de claves | 1 | 1 | ✅ |
| `kid` | `ins_3F404ppXJ8eLkm7OVzoOnssJjwQ` | `ins_3F404ppXJ8eLkm7OVzoOnssJjwQ` | ✅ |
| `kty` / `alg` / `use` | RSA / RS256 / sig | RSA / RS256 / sig | ✅ |
| `e` | `AQAB` | `AQAB` | ✅ |
| `n` (módulo, 256 B = 2048 bits) | `007cffkR…1ShMw` | `007cffkR…1ShMw` | ✅ |
| sha256 del archivo | `5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4` | `5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4` | ✅ |

Verificación ejecutada:

```bash
sha256sum auth/jwks-observado.json jwks-reobservado-20261206.body.json
# ambos 5d8dd15b38f621635578ae578e68059768723bd22a72f5c6718f6f0d6acfc8a4
diff auth/jwks-observado.json jwks-reobservado-20261206.body.json
# -> IDENTICOS byte a byte (sin diferencias)
```

Comprobación adicional en Python: `n` decodificado = 256 bytes
(2048 bits) en ambos; diccionarios de clave idénticos (`a == b`).

## 5. Veredicto

- **¿Ha rotado Clerk las claves? NO.** El JWKS re-observado en vivo es
  **byte a byte idéntico** al `auth/jwks-observado.json` de v3: mismo
  `kid`, mismo módulo, misma clave. No hay claves nuevas, no falta
  ninguna, no cambió ningún campo.
- **¿Procedencia cerrada? SÍ.** El hueco de v3/v4 queda cerrado con
  registro completo: URL, comando exacto, fecha/hora UTC, status,
  cabeceras y hash del cuerpo (§3). El archivo de v3 contenía
  exactamente la clave pública real de la instancia Clerk de Dexter
  (`clerk.dexterai.org`, instancia `ins_3F40...`).
- **Estabilidad adicional:** `Last-Modified: 2026-11-06 13:40:42 GMT` y
  `Age: 2581250` s indican que esta clave lleva publicada sin cambios
  desde al menos el 6 de noviembre de 2026 (~1 mes). La respuesta vino
  de caché edge de Cloudflare (`CF-Cache-Status: HIT`); el hash
  coincide con el archivo de v3, así que la conclusión no depende de
  si la respuesta fue de caché o de origen.
- **Coherencia cruzada:** el `kid` es el `instance_id` de Clerk, y la
  cabecera `x-clerk-instance-id` de esta misma respuesta lo confirma
  (`ins_3F404ppXJ8eLkm7OVzoOnssJjwQ`).
- **Tests:** `python3 -m unittest discover -s auth` → **24/24 OK**
  (0,292 s), sin tocar código. El test
  `test_jwks_observado_carga` (`auth/test_auth_strict.py:242-243`)
  sigue afirmando `list(jwks.keys()) == [OBSERVED_KID]` y pasa.

## 6. Parche propuesto

**NINGUNO. No procede parche.**

No hay diferencias que parchear: `auth/jwks-observado.json` ya es el
JWKS vigente y `auth/test_auth_strict.py` (`OBSERVED_KID`, línea 32)
ya apunta al `kid` correcto. No se edita nada.

### Plantilla condicional (SOLO si Clerk rota en el futuro — NO aplicable ahora)

Si una re-observación futura devolviera un `kid` distinto o una clave
adicional, el parche sería:

1. `auth/jwks-observado.json`: sustituir su contenido íntegro por el
   cuerpo nuevo de `https://clerk.dexterai.org/.well-known/jwks.json`
   (guardar también el fetch registrado como se hizo aquí).
2. `auth/test_auth_strict.py:32`: actualizar `OBSERVED_KID` al nuevo
   `kid` (o a la lista de kids si hubiera >1 clave; el test de la
   línea 243 compara `list(jwks.keys())` con `[OBSERVED_KID]`, así
   que con 2 claves habría que cambiarlo a la lista completa).
3. Re-ejecutar `python3 -m unittest discover -s auth` (debe seguir
   24/24) y el barrido e2e de `INTEGRACION.md` §3 si el parche de
   STRICT_AUTH está aplicado.
4. Nota: `auth_strict.py` carga el JWKS por nombre de archivo
   (`cargar_jwks`, línea 113; `StrictAuth.from_files`, línea 222), no
   por `kid` fijo, así que NO necesita cambios ante una rotación —
   solo el archivo de datos y el test.

## 7. Qué sigue NO VERIFICADO (sin cambio)

- Token Clerk REAL nunca verificado de extremo a extremo (no hay
  sesión ni token real en el material; la verificación RS256 se probó
  con claves locales y con rechazo de firma falsa contra este JWKS).
- La re-observación deberá repetirse si Clerk rota claves en el
  futuro; con `Last-Modified` 2026-11-06, la cadencia razonable es
  re-observar en cada versión mayor del clon o si un token real con
  `kid` desconocido llegara a rechazarse con `unknown_kid`.
