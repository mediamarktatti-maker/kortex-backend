# log_message v13 — bloque 2: ruido 3 líneas por petición

Fecha: 2026-12-06. Trabajador: bloque 2 de v13.
Estado del clon: v12 entregada; `server.py` md5 `2ec63a5a22aa5c226c09bfe913fa22b0`
(VERSION `dexter-clon-backend-v11`), **NO editado** (md5 verificado intacto al final).
Python del sistema: 3.12.3. Trabajo en `~/workspace/dexter-clon/log-message-v13/`.

## Veredicto

**RUIDO REAL, no artefacto de la sonda.** Reproducido exactamente (1 petición →
3 líneas: 1 con el método real + 2 con método `None`), con el origen localizado
línea a línea en `server.py` y en la stdlib. La premisa de v12 ("solo ruido en
stderr, no afecta al cliente") es cierta para clientes de una sola petición y
para la sesión v12 (proxy con conexión nueva por petición), **pero hay un
hallazgo adicional: en una conexión keep-alive reutilizada, la 2ª petición
recibe una respuesta espuria (501, o un 400 sin línea de estado)** — ver §3.
Ese desync NO se parchea aquí (tocaría el cable; regla del bloque: si el fix
toca el cable, no se propone). Se propone solo el fix mínimo de log (§4),
verificado con suite completa y sonda en cable antes/después.

## 1. Reproducción (servidor real, puerto 18099, primer plano, stderr a fichero)

Arranque: `python3 -u server.py --port 18099 --db log-message-v13/test.db`
(stderr → `server-stderr.log`). 1 `curl` por petición, conteo de líneas nuevas
en stderr antes/después de cada una. Cable verificado en cada caso (cuerpo
exacto; A2: 404 de **92 B** con el cuerpo NestJS exacto, igual que P2 en v12).

| Sonda | Petición | Líneas nuevas en stderr | Contenido |
|---|---|---|---|
| A1 | `POST /v1/screen-watchtest` sin cuerpo | **1** | `POST /v1/screen-watchtest` |
| **A2** | `POST /v1/screen-watchtest` con cuerpo `{}` | **3** | `POST …` + `None …` + `None …` |
| B | `GET /health` | **1** | `GET /health` |
| C | `GET /ruta-inexistente` | **1** | `GET /ruta-inexistente` |
| D | `POST /v1/access/status` cuerpo inválido | **1** | `POST /v1/access/status` |
| E | `OPTIONS /v1/access/status` sin `Origin` | **1** | `OPTIONS /v1/access/status` |
| F | `POST /v1/screen-watchtest` + `Connection: close` | **1** | `POST …` |
| G | `POST /v1/screen-watchtest` con `--http1.0` | **1** | `POST …` |
| H | 2 URLs en un `curl` (misma conexión, GETs sin cuerpo) | **2** | `GET /v1/screen-watchtest`, `GET /health` |

**A2 reproduce exactamente la observación v12** (P2: `POST` a las .420 y dos
`None` a las .421/.423; aquí 1 POST + 2 `None`). Condición necesaria y
suficiente del triple-log: **petición con cuerpo que el handler NO lee +
keep-alive (HTTP/1.1 sin `Connection: close`)**. Sin cuerpo (A1), con
`Connection: close` (F) o con HTTP/1.0 (G), solo 1 línea. Los logs v12 lo
confirman a posteriori: las 5 primeras sondas (sin cuerpo no leído) dejaron
1 línea cada una; solo P2 (con cuerpo) dejó 3.

## 2. Origen exacto (cadena completa, con citas)

1. `server.py:784-786` — el override:
   `log_message` escribe `[clon] <self.command> <path sin query>` en stderr
   **por cada llamada, ignorando `fmt`/`args`**.
2. stdlib `/usr/lib/python3.12/http/server.py`:
   - `send_response` (l. 493) → `log_request` (l. 545) → `log_message`:
     **1 línea por cada `send_response`**.
   - `send_error` (l. 440): `log_error` (l. 556) → `log_message` **+**
     `send_response` → `log_message`: **2 líneas por cada `send_error`**.
   - `parse_request` (l. 267): `self.command = None` al inicio; si la línea
     tiene 1 sola palabra, `if not 2 <= len(words) <= 3: send_error(400,
     "Bad request syntax …")` (l. 326-330).
   - `handle_one_request` (l. 395): tras responder, `handle()` itera mientras
     `close_connection` sea falso (keep-alive) y hace `readline()` de la
     "siguiente" petición **sin tener en cuenta `Content-Length`**.
3. Causa raíz en el clon: las ramas de `_dispatch` sin ruta (404 NestJS
   `path.startswith("/v1/")`, `_not_found()`, 405, `/health`, GETs enrutados)
   **nunca llaman a `_read_body()`**, así que el cuerpo de la petición queda
   sin leer en `rfile`. El gancho de validación solo lee el cuerpo para
   endpoints enrutados con cuerpo (T4 lo confirma: POST enrutado → 1 línea).
4. Secuencia A2: `POST` con cuerpo `{}` → `_dispatch` responde el 404
   (1 `send_response` → 1 línea `POST …`) sin leer los 2 bytes → el bucle
   keep-alive hace `readline()` → al cerrarse el socket devuelve `{}` como
   "línea de petición" → `parse_request` (1 palabra) → `send_error(400)` →
   2 líneas `None /v1/screen-watchtest` (método `None`, `path` obsoleto de
   la petición anterior). El 400 espurio se escribe en un socket ya cerrado
   por el cliente: en cable no llega nada más (el `curl` recibió solo su 404
   de 92 B).
5. Detalle verificado con socket crudo: el 400 espurio llega **sin línea de
   estado ni cabeceras, solo el cuerpo HTML (356 B)** pegado tras el 404
   (`…404}<!DOCTYPE HTML>`). Razón: en la rama de parse fallido,
   `request_version` sigue siendo `default_request_version = "HTTP/0.9"`,
   y `send_response_only`/`send_header`/`end_headers` no escriben nada con
   versión 0.9, pero `wfile.write(body)` no tiene ese guarda. Por eso
   `http.client` responde `BadStatusLine: <!DOCTYPE HTML>` en ese caso.

## 3. Hallazgo adicional: desync en cable con keep-alive reutilizada

Con `http.client` (una conexión, 2 peticiones seguidas), la 2ª petición
recibe la respuesta espuria en vez de la suya:

| Test | 1ª petición (resp. correcta) | 2ª petición en la misma conexión | Log del clon |
|---|---|---|---|
| T1 | `POST /v1/screen-watchtest {}` → 404, 92 B | `GET /health` → **501** `Unsupported method ('{}GET')`, 358 B, HTML stdlib | `{}GET /health` ×2 |
| T2 | igual, cuerpo multilínea `{\n"a": 1\n}` → 404, 92 B | `GET /health` → **ilegible** (`BadStatusLine: <!DOCTYPE HTML>`; el 400 pelado de §2.5 llega fuera de sync) | `None …` ×2 |
| T3 | `GET /v1/me` **con cuerpo** `{}` → 200, 24 B | `GET /health` → **501**, 358 B | `{}GET /health` ×2 |
| T4 (control) | `POST /v1/access/status` cuerpo válido → 400, 31 B | `GET /health` → **200, 72 B correcto** | 1 línea por petición |
| T5 | `PUT /v1/no-existe` con cuerpo → 404, 84 B | `GET /health` → **501**, 363 B | `{"a":1}GET /health` ×2 |
| T6 | `GET /v1/access/status` con cuerpo → 405, 63 B | `GET /health` → **501**, 358 B | `{}GET /health` ×2 |

Alcance: desynca **cualquier petición cuyo cuerpo no se consuma** — 404s,
405s, `/health`, GETs enrutados con cuerpo. No desynca cuando el cuerpo se
lee (T4: POST enrutado). El mecanismo es específico de `http.server` de
CPython (`readline` sin `Content-Length`); un backend Node/NestJS no
comparte ese mecanismo (INFERENCIA por diseño de ambas pilas, NO VERIFICADO
contra el backend real — nunca se sondó keep-alive reutilizada contra él).

**Por qué no afectó a la sesión v12:** `cliente-local/sesion-v3/proxy.py`
`forward()` (l. 65-75) crea una `http.client.HTTPConnection` **nueva por
petición** y la cierra tras leer la respuesta; el cliente Electron nunca
reutiliza una conexión upstream contra el clon. La premisa v12 ("no afecta
al cliente") sigue siendo cierta para esa sesión y para clientes de una
sola petición; es falsa para un cliente directo que reutilice la conexión
tras un 404/405 o un GET con cuerpo.

## 4. Parche propuesto (informe + diff, SIN aplicar)

`server.py` real NO tocado. El parche se aplicó solo a una copia en
`log-message-v13/patched/server.py` (md5 `3e269b4fd9eed7f1b0fa397480dbe424`)
para verificarlo. Diff exacto (3 hunks, nada más):

```diff
--- server.py
+++ server.py (propuesto v13)
@@ -782,8 +782,14 @@
     def log_message(self, fmt, *args):
-        # Sin secretos: solo metodo, ruta (sin query) y estado.
-        sys.stderr.write("[clon] %s %s\n" % (self.command, self.path.split("?")[0]))
+        # v13 (PROPUESTO, no aplicado al server.py real): sin log aqui.
+        # BaseHTTPRequestHandler llama a log_message por CADA
+        # send_response (via log_request) y por cada send_error (via
+        # log_error + send_response): 1 peticion con cuerpo no leido +
+        # keep-alive dejaba 3 lineas (2 con metodo None). El log de
+        # peticion se emite una sola vez en _dispatch y do_OPTIONS.
+        # Sin secretos: solo metodo y ruta (sin query).
+        pass
 
@@ -895,6 +901,8 @@
     def do_OPTIONS(self):
+        # v13 (PROPUESTO): 1 linea de log por peticion (ver log_message).
+        sys.stderr.write("[clon] %s %s\n" % (self.command, self.path.split("?")[0]))
         if not self.headers.get("Origin"):
 
@@ -922,6 +930,8 @@
     def _dispatch(self):
+        # v13 (PROPUESTO): 1 linea de log por peticion (ver log_message).
+        sys.stderr.write("[clon] %s %s\n" % (self.command, self.path.split("?")[0]))
         self._cached_raw = None
```

Idea: `log_message` pasa a no-op (corta la fuente: 1 línea por
`send_response`/`send_error`) y el log se emite **una sola vez por
petición real**, al inicio de `_dispatch` (GET/POST/PUT/PATCH/DELETE) y de
`do_OPTIONS` (OPTIONS no pasa por `_dispatch`). Mismo formato que hoy
(`[clon] METODO /ruta`, sin query, sin secretos). Sin tocar ningún byte
en cable: ni status, ni cabeceras, ni cuerpos, ni orden de envío.

Caveats del parche (a valorar por el coordinador):
- Las respuestas espurias del §3 (501/400) pasan a ser **silenciosas en el
  log** (no pasan por `_dispatch`/`do_OPTIONS`): el desync persiste pero
  deja de verse en stderr. Si se quiere mantener visible, haría falta el
  fix del desync (§5), no este parche.
- Métodos sin `do_*` (HEAD, TRACE, …) → 501 de `handle_one_request` sin
  línea de log; líneas de petición malformadas → 0 líneas. Pérdida menor
  de observabilidad, fuera del contrato (299 endpoints).
- Los `log_error` por timeout (`handle_one_request`) también quedan
  silenciados (no se observó ninguno en esta sesión ni en v12).

## 5. Verificación del parche (antes/después, en entorno de pruebas)

- **Suite completa, línea base** (server.py real, sin cambios):
  `python3 tests/run_tests.py` → **95/95 PASS, 0 FAIL**
  (`log-message-v13/RESULTADOS-baseline-v13.md`; copia del RESULTADOS.md
  de v12 guardada en `log-message-v13/RESULTADOS-v12.md` antes de re-ejecutar).
- **Suite completa, árbol parcheado** (`log-message-v13/patched/`, copia
  con el diff de §4 + mismos `tests/`, `auth/`, `realtime/`, `datos/`,
  `spec/`, `endpoints*.json`, `ota-manifest.json`, `schema.sql`,
  `entidades.json`, `cliente-local/ui-updates/otros-eventos-v5/`):
  → **95/95 PASS, 0 FAIL** (`patched/tests/RESULTADOS.md`,
  `log-message-v13/suite-patched-stdout2.txt`).
  Nota honesta: la primera pasada del árbol parcheado dio 93/95 con 2 ERROR
  (test_24, test_37) por **ficheros de datos que faltaban en mi copia**
  (`entidades.json`, `cliente-local/ui-updates/otros-eventos-v5/`),
  no por el parche; tras añadir solo esos datos, 95/95 sin tocar el
  `server.py` parcheado (`log-message-v13/suite-patched-stdout.txt`).
- **Sonda en cable antes/después** (mismos 8 casos A1–G contra el servidor
  parcheado en puerto 18098, `run-probes-patched.sh`): **1 línea de log
  por petición en los 8 casos** (A2: de 3 líneas a 1); bytes de respuesta
  idénticos a la línea base en los 8 casos; cuerpos byte a byte idénticos
  salvo `/health` (solo cambia `uptime_s`: 100021 → 100010, esperado).
- **Desync antes/después**: en el servidor parcheado, resp1 404/92 B y
  resp2 **501/358 B idénticos** a la línea base (T1) — el parche NO cambia
  el cable; la única diferencia es que el 501 espurio ya no deja líneas
  en el log (9 líneas = 9 peticiones reales, 0 por el 501 espurio).

## 6. Lo que NO se propone

El fix del desync (§3) — p. ej. drenar el cuerpo (`_read_body()`) en las
ramas sin ruta de `_dispatch`, o cerrar la conexión en esas respuestas —
**cambiaría el comportamiento en cable** (la 2ª petición en keep-alive
pasaría de 501 espurio a su respuesta correcta), así que por la regla del
bloque **no se propone como parche aquí**. Queda como decisión del
coordinador: es una desviación de fidelidad real contra un backend
Node/NestJS (que no puede desyncar así), pero invisible para el cliente
Electron actual (proxy con conexión nueva por petición) y fuera del
alcance "fix mínimo de log" de este bloque.

## 7. Limpieza y estado final

- Servidores locales parados (18099 línea base, 18098 parcheado);
  puertos 18098/18099 libres confirmados; ningún proceso `server.py` vivo.
- `server.py` real intacto: md5 `2ec63a5a22aa5c226c09bfe913fa22b0` (igual
  antes y después). `tests/RESULTADOS.md` del árbol real quedó re-escrito
  por la pasada de línea base (95/95, nueva fecha); el de v12 está copiado
  en `log-message-v13/RESULTADOS-v12.md`.
- Artefactos en `~/workspace/dexter-clon/log-message-v13/`:
  `run-probes.sh`, `run-probes-patched.sh`, `server-stderr.log`
  (línea base, 38 líneas), `patched-stderr.log` (9 líneas),
  `body-*.txt` / `body-p-*.txt` (cuerpos antes/después),
  `suite-baseline-stdout.txt`, `suite-patched-stdout*.txt`,
  `RESULTADOS-baseline-v13.md`, `patched/` (árbol de verificación con el
  diff aplicado; NO es el clon real).
- Nada enviado a javier. Sin secretos impresos en este informe.
