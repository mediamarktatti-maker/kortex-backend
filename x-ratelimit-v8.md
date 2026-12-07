# `x-ratelimit-*` — investigación v8 (bloque 1, ENTRADA-v8)

**Fecha:** 2026-12-06. **Base:** v7 (299 endpoints, tests 92/92).
**`server.py` NO editado por este trabajador** (solo lectura). AVISO DE
CONCURRENCIA: durante este bloque el archivo cambió por otra mano
— a las 11:21 UTC el coordinador/otro trabajador aplicó el parche
del bloque 2 (`latest.yml`): `VERSION` pasó a
`"dexter-clon-backend-v8"`, md5 actual
`336457ab0c8a578e2831f108d15bb852` (91.577 B; antes de este bloque
era v7, md5 `9f0ec785732cdb3fec68e891cc60f7ab`, 88.173 B). El parche
del §5 está anclado en el **contenido** de v7; verificado tras el
cambio que todos sus anclajes siguen intactos pero desplazados
+23 líneas (`_validar` 278→301, `_send_json` 677→700,
`_send_bytes` 682→705, `_dispatch` ~790→808, `_sse` 1450→1452,
`_ruta_no_existe` 858–883→904–927, validación `"exacto"`
~908→951). **El coordinador debe rebasar los números de línea
antes de aplicar.** No se aplicó ningún código de rate-limit
(`grep ratelimit server.py` = 0).

## 0. Veredicto en una línea

**REGLA REPRODUCIBLE (parcial): la presencia/ausencia de
`x-ratelimit-*` sigue una regla determinista por clase de respuesta
(ver §2, 266/266 ids con datos clasificados, 0 excepciones) y los
límites por ruta son valores observados (600 por defecto + 10 rutas
con límite propio, §3); el mecanismo de ventana (fija 60 s, anclada
en el primer hit) queda probado por un bicondicional exacto en
205/205 ficheros (§4.1). Lo que NO es reproducible byte a byte son
los valores `remaining`/`reset` en hits repetidos: dependen de
tráfico real de clientes que el clon no puede ver (§4.2). Se propone
el parche exacto del §5 (presencia + límites + contadores de ventana
fija), con sus límites de fidelidad declarados; no se propone ningún
429 (0 observados, §6).**

## 1. Método y fuentes exactas

- Real: `~/workspace/dexter-forense/captura-total/sondeo-backend/` —
  `resultados.json` (296 filas), `informe-sondeo.md` y
  `respuestas/<grupo>/<slug>.{headers,curl-headers,body,curl-body}`.
  Sondeo 2026-12-06 ~00:24–00:45 CET (relojes del servidor: sáb 05 dic
  2026 23:24–23:43 GMT), 1 req/s, sin token Clerk, cabeceras de
  cliente Dexter/3.5.3, sin cabecera `Origin`. **0 respuestas 429 en
  todo el sondeo.**
- Real (complemento): `~/workspace/dexter-forense/captura-total/schemas/schemas-reales.json`
  (B87, §6) y el JS del cliente
  `~/workspace/dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js`
  (función `ATe`, líneas 23677–23698) + `fuente/src-main/main.js`
  (77.870 líneas).
- Clon: lectura de `~/workspace/dexter-clon/server.py` v7 (líneas
  citadas). No se arrancó el clon en este bloque (no hizo falta: el
  parche es una propuesta y `server.py` no se toca); la verificación
  propuesta tras aplicar está en §7.
- Scripts de tabulación (efímeros, en `/tmp`, borrables; no forman
  parte del clon): `/tmp/ratelimit-tabulate{,2,3,4}.py`. Todos los
  conteos de este informe se recalcularon desde los ficheros
  `.headers`/`.curl-headers` con esos scripts, no copiados de v6.

Definiciones de conteo (importante, corrige un matiz de v6):

- La unidad es el **id de endpoint** (1 fila por id, fichero de
  cabeceras efectivo: `.headers` no vacío, si no `.curl-headers` no
  vacío, si no el vacío). v6 contaba **ficheros** (289 no vacíos, con
  duplicados B244 ×3, B178 ×2); aquí los duplicados se usan solo para
  el chequeo de acuerdo (§4.3). Las cifras por status cambian
  ligeramente respecto a v6 por esto y por clasificar aparte los
  ficheros vacíos.
- **Ausencia verificada** = fichero de cabeceras no vacío (size > 0)
  sin `x-ratelimit-limit`. **Sin datos** = fichero vacío (0 B,
  artefacto urllib — informe-sondeo §10) o sin respuesta TCP: NO es
  una ausencia, es desconocido. Hay 5 ids sin datos en el host
  backend: B91, B91a, B91b (SSE) y B187 (400, `.headers` 0 B), más
  B264 (TCP rechazado, sin respuesta).
- **Host backend** = `dexter-backend-prod.up.railway.app` (ids B*,
  H01, H02, H07, H08, W01): **271 ids**, 266 con datos. El resto
  (H03–H06, U01–U03, W02–W07, C03, R03, T01–T04) son otros
  servicios/hosts y solo se usan como control negativo (§2.4).

## 2. Matriz completa por familia (host backend, 1 fila por id)

### 2.1 Status × presencia

| Status | Con `x-ratelimit-*` | Sin (verificado) | Sin datos | Total |
|---|---|---|---|---|
| 200 | **32** | **1** (H01) | 0 | 33 |
| 400 | **2** | **58** | 2 (B187, B91b) | 62 |
| 401 | **147** | **11** | 2 (B91, B91a) | 160 |
| 404 | **3** | **8** | 0 | 11 |
| 500 | **4** | 0 | 0 | 4 |
| sin respuesta (B264 TCP) | — | — | 1 | 1 |
| **Total** | **188** | **78** | **5** | **271** |

266/266 ids con datos quedan clasificados; resto 0.

### 2.2 Status × clase de cuerpo × presencia (la matriz que explica todo)

| Status | Clase de cuerpo | Con RL | Sin RL | Ids sin RL (verificado) |
|---|---|---|---|---|
| 200 | `Not authenticated` (S200) | 27 | 0 | — |
| 200 | `ok:true` | 4 | 0 | — (B77, B89, B244, H08) |
| 200 | `ok:false, user:null` | 1 | 0 | — (B01) |
| 200 | `/health` raíz 72 B | 0 | 1 | H01 |
| 400 | `VALIDATION_FAILED` + `issues[]` (esquema del body) | 0 | **57** | B05, B10, B11, B131, B134, B136, B140, B143, B151, B157, B164–B168, B17, B170, B171, B174, B175, B177, B179–B181, B189, B191, B192, B197, B199, B200, B202, B203, B205–B208, B21, B218, B229, B25, B26, B28, B30, B32, B40, B41, B44, B45, B50, B51, B58, B59, B74, B75, B87, B92, B95 (+ B187 y B91b, misma clase pero sin datos de cabeceras) |
| 400 | `VALIDATION_FAILED`, `message: ": Invalid UUID"` (parámetro de ruta) | **2** | 0 | — (B255, B257) |
| 400 | `Invalid Preflight Request` (OPTIONS) | 0 | 1 | H07 |
| 401 | `Not authenticated` | 98 | **11** | B122–B130, B132, B133 (todas `stream-panel`) |
| 401 | `NOT_AUTHENTICATED` (+message) | 41 | 0 | — |
| 401 | `UNAUTHORIZED` | 8 | 0 | — |
| 401 | SSE ticket inventado, 0 B | — | — | B91, B91a: sin datos |
| 404 | `Route M:<ruta> not found` (router) | 0 | **8** | B09, B61, B121, B178, B186, B209, B263, H02 |
| 404 | `NOT_AVAILABLE` (handler) | **2** | 0 | — (B215, B216) |
| 404 | 404, 0 B (overlay, ruta existente) | **1** | 0 | — (W01) |
| 500 | `INTERNAL_ERROR` | **4** | 0 | — (B146–B149) |

Lectura: **la presencia no depende del status ni del grupo de ruta,
sino de qué capa genera la respuesta** (ver §4.4). Los 78 sin RL se
descomponen exactamente en 4 clases, sin solapes ni restos:

1. **Validación de esquema del body** (`issues[]`): 57/57 sin RL.
   (B131, `stream-panel/chat/send`, está dentro de estos 57; no se
   cuenta dos veces.)
2. **404 de router** (`Route … not found`): 8/8 sin RL.
3. **`stream-panel` 401**: 11/11 sin RL (B122–B130, B132, B133).
4. **Excepciones unitarias**: H01 (`/health` raíz, 200) y H07
   (OPTIONS preflight, 400): 1/1 cada una sin RL.

Y a la inversa, **todas** las respuestas generadas por el pipeline
de la app llevan RL: 200 (32/32), 401 no-stream-panel (147/147),
500 (4/4), 404 de handler (3/3: B215, B216, W01), 400 de
parámetro-de-ruta (2/2: B255, B257).

### 2.3 Por grupo de ruta (primer segmento bajo `/v1/`, backend)

El grupo **no** predice la presencia: dentro del mismo grupo hay
rutas con y sin RL según su status/clase. Ejemplos (conteo completo
verificado con el script v2; se listan solo los grupos mixtos):

| Grupo | 200 con RL | 400 sin RL | 401 con RL | 404 |
|---|---|---|---|---|
| billing | — | 9 | 4 | — |
| designer | 1 | 0 (+2 con RL: B255, B257) | 28 | — |
| workflows | — | 7 | 3 | — |
| music | — | 6 | 7 | — |
| stream-panel | — | 1 (B131, validación) | 0 (**11 sin RL**) | — |
| beta-migration | — | — | — | 2 con RL |
| resto (analytics, chat-assist, commands, desktop, discord, execute, feedback, gmail, greeting, integrations, moderation, notifications, orchestrator, realtime, reminders, rewards, scheduled-actions, stream-manager, tasks, telegram, templates, timers, user, vision, wakeword, widgets…) | mismo patrón: 400-`issues` sin RL; 401/200/500 con RL | | | |

Única excepción de grupo: **`stream-panel` es el único grupo
entero sin RL** (12/12 respuestas: 11×401 + 1×400 de validación).
Todos los demás grupos siguen la regla por clase (§2.2).

### 2.4 Controles negativos (otros hosts/servicios)

Ninguno lleva `x-ratelimit-*` (0/28 ids fuera del host backend con
datos): widgets `/health` H05/H06 (200), R2 U01a/U03 (200) y U01b
(404), YouTube W02/W03a/W03b, Spotify W05, Apple W06, Deezer W04a/b
(403), Clerk C03 (403), Cloudflare T04 (200), Sentry T01 (401),
fallback Railway H03 (404). Además H04/R03/T03 sin respuesta y B264
TCP rechazado. **Conclusión: `x-ratelimit-*` es una cabecera de la
app del backend Railway, no de la plataforma ni de los servicios
vecinos.** El clon ya distingue esas superficies con
`api_headers=False` (v6); el parche del §5 se acopla a ese mismo
flag.

## 3. Límites por ruta (valores observados, no inferidos)

| Límite | Rutas (n) | Ids |
|---|---|---|
| 600 (por defecto) | 178 | todas las demás con RL |
| 20 | 6 | B109 `POST /v1/realtime/client-secret`, B198 `POST /v1/billing/portal`, B201 `POST /v1/billing/start-now`, B204 `POST /v1/billing/resume`, B238 `POST /v1/designer/sessions/{id}/messages`, B239 `POST /v1/designer/sessions/{id}/answers` |
| 30 | 1 | B111 `POST /v1/vision/screen` |
| 6 | 1 | B113 `POST /v1/stream-manager/scan` |
| 60 | 1 | B196 `GET /v1/billing/me` |
| 10 | 1 | B210 `POST /v1/greeting/compose` |

Total: 178 + 10 = **188 rutas con límite observado**. Las 10
especiales son todas rutas "caras" (IA/visión, realtime, billing,
greeting, designer-sessions). Estabilidad: B111 es la única ruta
especial con 2 observaciones independientes (barrido 23:28:09 y
re-sondeo curl 23:44:25) y repite `limit: 30 / remaining: 29 /
reset: 60` en ambas — el límite es una propiedad estable de la
ruta, no ruido. Las otras 9 tienen una sola observación cada una.

**Hueco conocido:** las rutas que nunca mostraron RL (59 de
validación, 12 de stream-panel, 8 de router-404, `/health`, H07)
tienen el límite **desconocido** — el sondeo no puede observarlo.
El parche (§5) les aplica la regla de presencia (sin RL) y no
necesita su límite; para cualquier ruta que en otro contexto sí
emita RL, el parche usa el valor por defecto 600, que es el
observado en 178/188 (94,7 %) de las rutas con RL. Esa
generalización va etiquetada como supuesto en el propio parche.

## 4. Análisis de causa

### 4.1 Mecánica de la ventana: el bicondicional exacto

Sobre los **205 ficheros** de cabeceras con RL (incluidos
duplicados):

```
(remaining == limit - 1)  <=>  (reset == 60)     en 205/205
  rem == limit-1 pero reset != 60: 0
  rem <  limit-1 pero reset == 60: 0
```

- `rem = 599, reset = 60`: 97 ficheros (limit 600); `rem = limit-1,
  reset = 60`: 11 ficheros más en las rutas especiales (19/20, 29/30,
  5/6, 59/60, 9/10). Total casos "frescos": 108.
- `rem < limit-1` (90 ids efectivos; k = limit − rem ∈ {2,3,4,5,6}):
  reset siempre 1–59, nunca 60.

Esto es la firma exacta de una **ventana fija de 60 s anclada en el
primer hit del bucket** (ventana perezosa, no alineada al reloj):
el primer hit abre la ventana (`remaining = limit−1`,
`reset = 60`); cada hit posterior dentro de la ventana decrementa
`remaining` y `reset` marca los segundos que quedan de ventana
(`reset = 60 − segundos desde el primer hit`). Si las ventanas
estuvieran alineadas al reloj de pared, un primer hit a mitad de
ventana daría `rem = 599, reset = 30` — 0 casos en 205. Comprobado
también que `reset` no correlaciona con el segundo del minuto de
la cabecera `Date` (p. ej. 23:25:01 → reset 51; 23:25:03 → reset
60; 23:25:27 → reset 27).

Alternativa indistinguible con estos datos: ventana deslizante por
registro (sliding-window log), donde `reset` es el tiempo hasta que
caduca el hit más antiguo. Ambas encajan en 205/205 y solo difieren
en la caducidad de hits múltiples, inobservable aquí. El parche
propone ventana fija (la más común y la que nombra `reset`); la
alternativa queda anotada como NO VERIFICADA.

### 4.2 La clave del bucket y el tráfico que falta

Hipótesis probadas contra la línea temporal (ventana deducida de
`Date` y `reset` de cada observación; hits del sondeo = todos los
ficheros de cabeceras con `Date`). Para cada observación con
k = limit − remaining hits en ventana, se contó cuántos hits del
sondeo caen en su ventana. Una clave correcta **nunca puede
sobrepasar** (los hits del sondeo son un subconjunto de los del
bucket):

| Hipótesis de clave | Exactos | Faltan hits | Sobran hits | Veredicto |
|---|---|---|---|---|
| H1 por ruta (patrón) | 108/205 | 97 | **0** | **Compatible** |
| H1b por (ruta, edge Railway) | 108/205 | 97 | **0** | **Compatible** (indistinguible de H1) |
| H2 por grupo de ruta | 125/205 | 34 | **46** | **Rechazada** (sobra) |
| H3 global (todas las rutas) | 110/205 | — | — | **Rechazada** (los 110 son artefacto: ventana de ancho 0 en los casos frescos) |
| H4 por edge (todas las rutas del edge) | 129/205 | 13 | **63** | **Rechazada** (sobra) |

Los 108 exactos son exactamente los casos frescos (`rem =
limit−1`): el propio hit del sondeo es el único de su ventana.
Los 97 restantes (todos los `rem < limit−1`) tienen **exactamente
1 hit del sondeo en ventana pero necesitan k = 2–6**: faltan 1–5
hits por observación (distribución del déficit: k−1 = 1 en 54
casos, 2 en 23, 3 en 9, 4 en 2, 5 en 2; sobre 90 ids efectivos).

Esos hits que faltan **no pueden ser del sondeo**:

- Solo hay 3 ficheros `.retry-*` (B77, B187, B244) y el smoke test
  tocó solo `access/status` y `/health`; la fase de re-sondeo curl
  (23:43–23:45) ya está contada en los hits (sus `.curl-headers`
  tienen `Date`).
- **27 de los 90 casos con déficit son rutas con parámetros de
  prueba** (`test-id-0001`, `test-track-0001`, `test-guild-0001`)
  que ningún cliente real pediría literalmente — p. ej. B100
  `POST /v1/dexter-chat/runs/test-id-0001/cancel` (23:44:18,
  rem 598, reset 38, déficit 1) en plena fase de re-sondeo, 17
  minutos después de su único hit de barrido. La única explicación
  es que el bucket es **por patrón de ruta** (no por URL literal)
  **y compartido entre clientes**: tráfico real de Dexter golpea
  el mismo patrón (`/v1/dexter-chat/runs/{id}/cancel`, …) en la
  misma ventana.
- Consecuencia: la clave **no incluye identidad por usuario ni IP
  del cliente** (si la incluyera, los déficits no existirían: el
  sondeo es un solo cliente/IP/clave). No se puede distinguir
  entre "por patrón" y "por patrón + X-API-Key compartida" (la
  clave fallback está embebida en `main.js` y es la misma para
  todos los clientes) ni entre "por patrón" y "por (patrón, edge)"
  — ambas son compatibles con los datos.

**Consecuencia directa para el clon: los valores exactos de
`remaining`/`reset` en hits repetidos NO son reproducibles.**
Dependen de tráfico real (otros usuarios) y del reparto entre las
6 instancias/edges Railway observados (`lax1` 56, `ord1` 43,
`jfk1` 34, `mia1` 32, `iad1` 21, `sjc1` 19 ficheros con RL). El
clon solo puede reproducir el mecanismo y los valores de ventana
fresca (`limit−1` / `60`), que son los que un cliente nuevo
observaría. Esto no es un defecto del parche: es el límite de lo
observable con un solo cliente y una sola ventana.

### 4.3 Acuerdo entre observaciones duplicadas

22 ids tienen ≥2 ficheros de cabeceras no vacíos (B244 ×4, resto
×2). **En los 22, la presencia/ausencia de RL coincide en todas
las copias** (acuerdo 22/22) y el `limit` coincide siempre
(p. ej. B111: 30/29/60 en ambas; B244: 600 en las 4; B146: 600 en
las 2). Los valores `remaining`/`reset` varían entre copias como
corresponde a ventanas distintas (p. ej. B244: 595/43 en barrido,
599/60 en los dos curl, 597/34 en re-sondeo). La regla de
presencia es estable en el tiempo (ventana 23:24–23:45 GMT), no un
artefacto de un instante.

### 4.4 Modelo causal (orden de capas) que explica la matriz

Todo lo observado encaja con este orden de pipeline en el backend
real (modelo, no código observado — el backend es cerrado):

```
petición → router → [validación de esquema del body] → [rate-limit]
         → [auth] → [handler] → respuesta
```

- **Validación de esquema antes del rate-limit:** un 400 con
  `issues[]` se genera en la capa de validación y cortocircuita
  antes de que el middleware de rate-limit añada cabeceras
  (57/57 sin RL). Es la única explicación consistente con que el
  400 de parámetro-de-ruta (`Invalid UUID`, B255/B257) SÍ lleve
  RL: esa comprobación de UUID ocurre más tarde (en el handler o
  en una validación posterior al rate-limit), no en la validación
  de esquema.
- **Router 404 antes del rate-limit:** `Route … not found` lo
  genera el router sin pasar por el middleware (8/8 sin RL).
- **Rate-limit antes o junto a auth:** los 401 llevan RL (147/147
  fuera de stream-panel) — el middleware ya ha corrido cuando la
  capa de auth rechaza. Los 200/500 de handler también (36/36).
- **404 de handler después del rate-limit:** `NOT_AVAILABLE`
  (B215/B216) y el 404 0 B de overlay (W01) los genera el handler
  de una ruta existente (feature-flag / recurso inexistente) y
  llevan RL (3/3).
- **`stream-panel` es un sub-sistema aparte:** sus 12 rutas no
  pasan por el middleware de rate-limit en absoluto (12/12 sin
  RL, en 401 y en 400). Hipótesis compatible: montadas en otro
  router/app o con auth propia previa al middleware. No hay datos
  para distinguir; lo observable es la exención por prefijo.
- **`/health` raíz exento:** el health-check no pasa por el
  rate-limit (1/1), patrón habitual. Lleva `x-api-version` y
  `x-request-id` (cabeceras-v6 §1.2), solo le falta el RL.
- **OPTIONS preflight:** el 400 `Invalid Preflight Request` (H07)
  lo genera la capa CORS antes del pipeline (1/1 sin RL).

Este modelo predice exactamente la matriz §2.2 sin excepciones.
No se propone parchear el `vary` inconsistente ni el resto de
cabeceras (fuera de este bloque, v6 §1.1).

### 4.5 ¿Depende del método? No (con los datos disponibles)

Los 400 sin RL cubren GET, POST, PUT, PATCH y DELETE; los 401 con
RL también; los 2 400 con RL son POST (B255) y GET (B257). No hay
ningún método exento por sí mismo. La tabla de límites del §3 sí
distingue por método+ruta (B196 es GET con límite 60), pero eso es
propiedad de la ruta, no del método en general.

## 5. Parche propuesto EXACTO (NO aplicado)

Base: `server.py` v7, md5 `9f0ec785732cdb3fec68e891cc60f7ab`,
`VERSION = "dexter-clon-backend-v7"`. `threading` y `time` ya están
importados (líneas 74–75 de v7); `DB_LOCK` existe (línea 504 de
v7). El parche solo toca `server.py` (datos aparte: ninguno; los
límites van en código como tabla, son valores observados, no datos
de comportamiento). No se añade ningún import. **NOTA: el archivo
ya es v8 por el parche del bloque 2 (ver aviso arriba); los
números de línea de esta sección son los de v7 y hay que sumarle
+23 en la zona de despacho (verificado: anclajes intactos).**

### 5.1 Bloque de rate-limit (insertar tras `def _validar`, antes de `OTA_BY_SHA = ...`)

```python
# ------------------------------------------------------- x-ratelimit-* (v8)
# OBSERVADO (x-ratelimit-v8.md): el backend real emite
# x-ratelimit-limit/remaining/reset en TODA respuesta de la app salvo:
#  - 400 de validacion de esquema (VALIDATION_FAILED con issues[], 57/57);
#  - 404 de router ("Route M:path not found", 8/8 en el host backend);
#  - rutas /v1/stream-panel/* (12/12, 401 y 400);
#  - GET /health raiz (H01, 1/1; el resto de /health si lleva x-*).
# Limite por defecto 600; 10 rutas con limite propio (tabla abajo, valores
# OBSERVADOS, una sola lectura salvo B111 x2). Ventana fija de 60 s anclada
# en el primer hit del bucket (rem==limit-1 <=> reset==60 en 205/205
# ficheros). Bucket por PATRON de ruta, compartido entre clientes (los
# deficits 1-5 hits en 90/188 rutas no los explica el trafico del sondeo:
# hay trafico real en el mismo bucket). Los valores remaining/reset del
# clon son fieles al MECANISMO, no byte-exactos bajo trafico real.
# NO se implementa 429: 0 observados en el sondeo (ver informe §6);
# remaining se fija en 0 si el contador supera el limite.
RATELIMIT_DEFAULT = 600
RATELIMIT_WINDOW_S = 60
RATELIMIT_LIMITS = {
    "POST /v1/realtime/client-secret": 20,   # B109
    "POST /v1/vision/screen": 30,            # B111 (2 lecturas, mismo valor)
    "POST /v1/stream-manager/scan": 6,       # B113
    "GET /v1/billing/me": 60,                # B196
    "POST /v1/billing/portal": 20,           # B198
    "POST /v1/billing/start-now": 20,        # B201
    "POST /v1/billing/resume": 20,           # B204
    "POST /v1/greeting/compose": 10,         # B210
    "POST /v1/designer/sessions/{p}/messages": 20,  # B238
    "POST /v1/designer/sessions/{p}/answers": 20,    # B239
}
_RL_STORE = {}  # clave "METODO /patron" -> [inicio_ventana (epoch), contador]
_RL_LOCK = threading.Lock()


def _rl_key(metodo: str, local_path: str) -> str:
    """Clave del bucket: metodo + patron de ruta con params normalizados
    ({id}, {p0}, ... -> {p}) para no depender del nombre del parametro."""
    return metodo + " " + re.sub(r"\{[^}]+\}", "{p}", local_path)


def _ratelimit_headers(key: str):
    """Tres cabeceras x-ratelimit-* para un hit al bucket `key`.
    Ventana fija de 60 s anclada en el primer hit: primer hit de la
    ventana -> remaining = limit-1, reset = 60 (observado 205/205)."""
    limit = RATELIMIT_LIMITS.get(key, RATELIMIT_DEFAULT)
    now = time.time()
    with _RL_LOCK:
        st = _RL_STORE.get(key)
        if st is None or now - st[0] >= RATELIMIT_WINDOW_S:
            st = [now, 1]
            _RL_STORE[key] = st
        else:
            st[1] += 1
        elapsed = int(now - st[0])
        remaining = max(0, limit - st[1])
        reset = max(1, min(RATELIMIT_WINDOW_S, RATELIMIT_WINDOW_S - elapsed))
    return [("x-ratelimit-limit", str(limit)),
            ("x-ratelimit-remaining", str(remaining)),
            ("x-ratelimit-reset", str(reset))]
```

### 5.2 `_send_json` / `_send_bytes` — emitir RL por regla

```diff
-    def _send_json(self, status: int, obj, extra=(), api_headers=True):
+    def _send_json(self, status: int, obj, extra=(), api_headers=True,
+                   ratelimit=None):
         body = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
         self._send_bytes(status, body, "application/json; charset=utf-8", extra,
-                         api_headers=api_headers)
+                         api_headers=api_headers, ratelimit=ratelimit)
 
     def _send_bytes(self, status: int, body: bytes, ctype: str, extra=(),
-                    api_headers=True):
+                    api_headers=True, ratelimit=None):
         # v6 (cabeceras-v6.md): el backend real lleva en TODA respuesta
         # JSON x-api-version: v1 + x-request-id UUIDv4 único por petición
         # (264/264 ficheros del sondeo). api_headers=False solo en las
         # superficies que en el real son OTRO servicio/host sin x-*:
         # /widgets/health (servicio widgets, H05/H06), el feed OTA R2
         # (/updater/*, /prod/*) y T04 (traza Cloudflare).
         self.send_response(status)
         self.send_header("Content-Type", ctype)
         self.send_header("Content-Length", str(len(body)))
         self.send_header("X-Dexter-Clon", VERSION + " reconstruido")
         if api_headers:
             self.send_header("x-api-version", "v1")
             self.send_header("x-request-id", str(uuid.uuid4()))
+            # v8 (x-ratelimit-v8.md): x-ratelimit-* en toda respuesta de
+            # la app salvo: ratelimit=False explicito en el call site
+            # (400 de validacion de esquema, 404 de router), ruta sin
+            # contrato (_rl_key None), /health raiz y /v1/stream-panel/*.
+            if ratelimit is not False and getattr(self, "_rl_key", None):
+                ruta = urllib.parse.urlsplit(self.path).path
+                if ruta != "/health" and not ruta.startswith("/v1/stream-panel/"):
+                    for k, v in _ratelimit_headers(self._rl_key):
+                        self.send_header(k, v)
         for k, v in list(CORS_HEADERS) + list(extra):
             self.send_header(k, v)
         self.end_headers()
         if body and self.command != "HEAD":
             self.wfile.write(body)
```

Semántica del flag: `ratelimit=None` = decidir por regla (por
defecto, emite); `ratelimit=False` = no emitir nunca (solo los call
sites del §5.4). `api_headers=False` ya implica no emitir (las
superficies no-app tampoco llevan RL en el real, §2.4).

### 5.3 `_dispatch` — fijar la clave del bucket tras el ruteo

```diff
     def _dispatch(self):
         self._cached_raw = None
         route, info, query, path = self._route()
+        # v8 (x-ratelimit-v8.md): clave del bucket de rate-limit (patron
+        # de ruta normalizado) o None si la ruta no existe en el contrato
+        # (404 de router y superficies del clon: sin x-ratelimit-*).
+        self._rl_key = _rl_key(self.command, route.local_path) if route is not None else None
         if route is None:
```

Efecto automático (sin tocar esos call sites): `/v1/health` 404,
`_not_found`, `_method_not_allowed`, `/__clon/*` y `/v1/local/*`
quedan sin RL porque `route is None`. Las rutas con contrato
(incluidas B215/B216 `NOT_AVAILABLE`, B09/B61/B209/B186/B121/B178,
W01, S200, S500, B01, strict-401) llevan `_rl_key` fijado y emiten
RL salvo exención explícita.

### 5.4 Call sites con `ratelimit=False` explícito

(a) 400 de validación de esquema (en `_dispatch`, rama `VALIDACION`;
la rama `"exacto"` — B255/B257 — NO se toca: sigue con RL):

```diff
                 res = _validar(eid, valores, cuerpo_vacio=(not cuerpo))
                 if res is not None:
                     if res[0] == "exacto":
                         self._send_json(400, res[1])
                     else:
                         self._send_json(400, {"ok": False,
                                               "error": "VALIDATION_FAILED",
-                                              "issues": res[1]})
+                                              "issues": res[1]},
+                                      ratelimit=False)
                     return
```

(b) 404 de router en `NO_EXISTEN_404` / B121 / B178 (4 + 1 + 1 call
sites; el de `/v1/health` no se toca: `route is None` ya lo exime).
En cada `self._send_json(404, self._ruta_no_existe(...))` de esos
bloques, añadir `, ratelimit=False`:

```diff
             elif eid == "B09":
                 self._send_json(404, self._ruta_no_existe(
-                    "PATCH", f"/v1/integrations/{params.get('p0', '')}"))
+                    "PATCH", f"/v1/integrations/{params.get('p0', '')}"),
+                    ratelimit=False)
             elif eid == "B61":
                 self._send_json(404, self._ruta_no_existe(
-                    "GET", f"/v1/orchestrator/websearch-job/{params.get('p0', '')}"))
+                    "GET", f"/v1/orchestrator/websearch-job/{params.get('p0', '')}"),
+                    ratelimit=False)
             elif eid == "B209":
                 self._send_json(404, self._ruta_no_existe(
-                    "POST", "/v1/agent/frontend-report"))
+                    "POST", "/v1/agent/frontend-report"),
+                    ratelimit=False)
             elif eid == "B186":
                 self._send_json(404, self._ruta_no_existe(
-                    "GET", "/v1/feedback/checkin"))
+                    "GET", "/v1/feedback/checkin"),
+                    ratelimit=False)
```

```diff
         if eid == "B121":
             if params.get("p0") not in ("intro", "remember", "prep-rule"):
                 self._send_json(404, self._ruta_no_existe(
-                    "POST", f"/v1/stream-manager/{params.get('p0', '')}"))
+                    "POST", f"/v1/stream-manager/{params.get('p0', '')}"),
+                    ratelimit=False)
                 return
         if eid == "B178":
             qs = urllib.parse.urlsplit(self.path).query
             ruta = "/v1/screen-watch" + ("?" + qs if qs else "")
-            self._send_json(404, self._ruta_no_existe("POST", ruta))
+            self._send_json(404, self._ruta_no_existe("POST", ruta),
+                            ratelimit=False)
             return
```

(c) SSE 400 sin ticket (`_sse`, B91b — clase validación; la
presencia real de RL aquí es NO VERIFICADO por cabeceras vacías,
pero la analogía con la validación de esquema es la opción
coherente):

```diff
         if not ticket:
             # OBSERVADO (B91b): 400 VALIDATION_FAILED /ticket (234 B).
             self._send_json(400, {"ok": False, "error": "VALIDATION_FAILED",
                                   "issues": [{
                                       "keyword": "invalid_type",
                                       "instancePath": "/ticket",
                                       "schemaPath": "#/ticket/invalid_type",
                                       "message": "Invalid input: expected string, "
                                                  "received undefined",
-                                      "params": {"expected": "string"}}]})
+                                      "params": {"expected": "string"}}]},
+                              ratelimit=False)
             return
```

(d) SSE 200 (envío manual en `_sse`, tras las líneas v6 de
`x-api-version`/`x-request-id`): añadir las 3 cabeceras RL.
**EXTRAPOLACIÓN** — las cabeceras del stream 200 real son NO
VERIFICADO (v6 §1.3); se propone por coherencia con el resto del
pipeline (la clase 401 de auth, a la que pertenece el ticket,
lleva RL en 147/147). El coordinador puede omitir estas 3 líneas
sin romper el resto del parche:

```diff
         self.send_header("x-api-version", "v1")
         self.send_header("x-request-id", str(uuid.uuid4()))
+        # v8: EXTRAPOLACION (stream 200 real NO VERIFICADO, v6 §1.3).
+        # Coherencia con el pipeline: el ticket es auth y los 401 de
+        # auth llevan RL en 147/147. Omitible sin romper el parche.
+        for k, v in _ratelimit_headers("GET /v1/events"):
+            self.send_header(k, v)
         for k, v in CORS_HEADERS:
             self.send_header(k, v)
         self.end_headers()
```

El SSE 401 (ticket inventado, vía `_send_bytes`, ruta con
contrato) emite RL por defecto — misma analogía de clase auth que
(d); también NO VERIFICADO por cabeceras vacías (B91a). El
`do_OPTIONS` (204) no se toca: ya no emite RL, coherente con H07.

### 5.5 Qué reproduce el parche y qué no (honesto)

| Aspecto | Tras el parche | Base |
|---|---|---|
| Presencia/ausencia por clase | Exacta en las 266 respuestas con datos (188 con / 78 sin) | §2.2, 0 excepciones |
| `limit` por ruta | Exacto en 188 rutas (178×600 + 10 especiales); 600 por defecto en el resto (supuesto, §3) | §3 |
| `remaining`/`reset` en ventana fresca (1er hit) | Exactos: `limit−1` / `60` | §4.1, 108/108 casos frescos |
| `remaining`/`reset` en hits repetidos | Mecanismo fiel (decrementa, ventana 60 s), valores NO byte-exactos: el real refleja tráfico de otros clientes e instancias que el clon no ve | §4.2 |
| 429 / `retry_after_ms` | **No implementado** deliberadamente (0 observados) | §6 |
| Límites de rutas sin RL observado | Desconocidos; irrelevantes mientras no emitan RL | §3 |

## 6. El cliente: qué hace (y qué no hace) con 429 y con `x-ratelimit-*`

- **`x-ratelimit-*` no aparece en ningún JS del cliente.**
  Búsqueda en `fuente/src-main/main.js` (77.870 líneas),
  `preload.mjs`, `realtime-transport-worker.js`,
  `src-renderer/assets/index-DPvWmDWj.js` y todo
  `captura-total/schemas/`: 0 ocurrencias de `x-ratelimit`,
  `ratelimit-limit` o `ratelimit-remaining`. El cliente **nunca lee
  estas cabeceras**. (La única `ratelimit` en `main.js` es del SDK
  de Sentry: `x-sentry-rate-limits` / `retry-after` del propio
  Sentry, líneas ~56054–56080, y `recordDroppedEvent(
  "ratelimit_backoff", …)` — telemetría de Sentry, no del backend
  Dexter. Los `429` de `main.js:40688` (`[429, "Too many
  requests"]`) y `main.js:53233` (`case 429: … "resource_exhausted"`)
  son un mapa genérico de textos de status HTTP y el mapeo
  OpenTelemetry→Sentry, respectivamente; ninguno es manejo del API
  de Dexter.)
- **El único manejo de 429 del API Dexter está en B87** (`GET
  /v1/discord/channels?guild_id=…`, función `ATe`,
  `index-DPvWmDWj.js:23677–23698`):
  ```js
  if (n.status === 429)
    return { ok: false, error: "RATE_LIMITED",
             retry_after_ms: Number(s?.retry_after_ms ?? 0),
             reason: s?.reason ?? "cooldown" };
  ```
  El cliente lee `retry_after_ms` y `reason` **del cuerpo JSON** de
  la 429, no de cabeceras (`retry-after` no se lee en ningún sitio).
  `schemas-reales.json` (B87) lo confirma: "Único endpoint con
  tratamiento explícito de 429 y retry_after_ms".
- **Ninguna 429 fue observada jamás contra el backend real:**
  0/296 respuestas del sondeo (y el propio B87 devolvió 400 de
  validación, sin RL). La forma del cuerpo 429 (`retry_after_ms`,
  `reason`) es por tanto **inferida del cliente, no observada del
  servidor**. No se puede verificar ni el status exacto que la
  acompaña (el cliente solo exige `status === 429`), ni si otras
  rutas comparten esa forma, ni el valor de `retry_after_ms`.
- Consecuencia para el clon: **no se implementa ninguna 429**.
  Inventar el cuerpo 429 o el umbral que lo dispara sería inventar
  comportamiento. Si el coordinador quiere cerrar el hueco, la vía
  es observar una 429 real (requeriría agotar un bucket, p. ej. el
  de B113 con límite 6, contra el backend real — 7+ peticiones
  rápidas a `/v1/stream-manager/scan`; no se hizo en este bloque
  por no estar en la orden y por riesgo de bloqueo; queda como
  trabajo futuro opcional, §8).

## 7. Verificación propuesta tras aplicar el parche (para el coordinador)

Nuevo test (p. ej. `test_41_x_ratelimit_v8`): arrancar el clon con
DB temporal, `STRICT_AUTH` off y on, y comprobar:

1. `GET /health` → 200, 72 B, con `x-api-version`/`x-request-id`
   y **sin** `x-ratelimit-*` (H01).
2. `POST /v1/access/status` (1ª vez) → 200, `x-ratelimit-limit:
   600`, `remaining: 599`, `reset: 60`; 2ª vez inmediata →
   `remaining: 598`, `reset` 59–60. (Ventana fresca exacta.)
3. `POST /v1/desktop/ui-updates` con `{}` → 400
   `VALIDATION_FAILED`+`issues`, **sin** `x-ratelimit-*`.
4. `POST /v1/designer/legacy/test-id-0001/replace` (B255, cuerpo
   válido) → 400 `Invalid UUID`, **con** RL 600/599/60.
5. Ruta inexistente (`/v1/no-existe-xyz`) → 404, **sin** RL.
6. `GET /v1/beta-migration/status` (B215) → 404 `NOT_AVAILABLE`,
   **con** RL 600/599/60.
7. `GET /v1/stream-panel/channel` → 200 (dev) o 401 (strict),
   **sin** RL en ambos modos.
8. `POST /v1/realtime/client-secret?purpose=read_aloud` (B109) →
   **con** RL `limit: 20, remaining: 19, reset: 60`.
9. `GET /v1/events` sin ticket → 400 `VALIDATION_FAILED /ticket`,
   **sin** RL.
10. Repetir la suite completa existente: 0 regresiones (92/92 v7
    + test nuevo).

Criterio de aceptación: presencia/ausencia y límites exactos según
§2–§3; `remaining`/`reset` exactos solo en ventana fresca
(primer hit por ruta tras 60 s sin hits a esa ruta).

## 8. Qué queda abierto / NO VERIFICADO

1. **429 real**: forma del cuerpo (`retry_after_ms`, `reason`),
   umbral y comportamiento al agotar un bucket. 0 observados.
   Cierre posible (opcional, con cautela): 7+ peticiones rápidas
   a B113 (`/v1/stream-manager/scan`, límite 6) contra el backend
   real y registrar la 7ª respuesta. No hecho en este bloque.
2. **Clave exacta del bucket**: por patrón de ruta (H1) vs por
   (patrón, edge) (H1b) — indistinguibles con un solo cliente.
   El parche usa por patrón; el reparto por edge es invisible
   para el clon (un solo proceso).
3. **Ventana fija vs deslizante**: ambas encajan en 205/205; el
   parche usa fija. La diferencia solo se ve con ≥2 hits y
   caducidad parcial — inobservable con el sondeo actual.
4. **Límites de rutas sin RL observado** (validación 59,
   stream-panel 12, router-404 8, `/health`, H07): desconocidos.
   Solo importan si esas rutas emiten RL en otro contexto (p. ej.
   con sesión válida, donde un 400 de validación seguiría sin RL
   por la regla de clase, pero un 200 de la misma ruta llevaría el
   límite de esa ruta — hoy desconocido).
5. **SSE 200/401 real**: cabeceras NO VERIFICADO (B91/B91a con
   `.headers` vacíos; el stream 200 nunca se abrió sin ticket
   válido — requiere sesión Clerk). El parche extrapola (§5.4c–d);
   el coordinador puede omitir esas líneas.
6. **Comportamiento CON sesión**: todo el sondeo es sin Bearer.
   Con JWT válido, los 401 pasarían a ser 200/400 de handler y
   llevarían RL por la regla de clase — pero sus límites concretos
   (salvo las 10 rutas del §3) y cualquier cambio de presencia con
   sesión son NO VERIFICADO (bloque 3 de ENTRADA-v8, login Clerk).
7. **CORS con `Origin`**: el sondeo no envió `Origin`; la
   presencia de RL con `Origin` es la misma por construcción del
   modelo (middleware de app), pero no está observada con
   `Origin` presente.
8. **`x-ratelimit-*` en `OPTIONS` 204 del clon**: el real solo se
   observó como 400 preflight sin RL (H07); el 204 del clon sigue
   sin contraparte verificada actual (v6 §5.4).

## 9. Estado del trabajo

- `server.py` **no modificado por este trabajador** (solo lectura).
  Pero cambió durante el bloque por otra mano (ver aviso al inicio
  del informe): 11:21 UTC, parche del bloque 2 (`latest.yml`),
  `VERSION` v7→v8, md5 `9f0ec785…` → `336457ab0c8a578e2831f108d15bb852`,
  88.173 B → 91.577 B. Anclajes del parche del §5 verificados
  intactos tras el cambio (+23 líneas); **rebasar números de línea
  antes de aplicar**. Ningún código de rate-limit aplicado.
  v1–v7 y `captura-total` intactos (solo lectura). Ningún ZIP
  extraído ni verificado en `/tmp` (no se tocó ningún ZIP). Ningún
  servidor arrancado en este bloque; ningún puerto usado.
  Nada entregado a javier.
- Único archivo escrito: este informe
  (`~/workspace/dexter-clon/x-ratelimit-v8.md`).
- Scripts de análisis efímeros en `/tmp/ratelimit-tabulate*.py`
  y `/tmp/ratelimit-eff2.json`, `/tmp/body-class.json` (no forman
  parte del clon; reproducen todos los conteos).
