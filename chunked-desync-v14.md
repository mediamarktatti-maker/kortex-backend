# Chunked desync v14 — bloque 2, ENTRADA-v14

**Veredicto: REPRODUCIDO. Los cuerpos con `Transfer-Encoding: chunked` desyncan en v13.**
El drenaje de v13 solo cubre `Content-Length`; con chunked el cuerpo entero queda
en `rfile` y la siguiente petición de la misma conexión keep-alive **nunca recibe su
respuesta correcta**: el servidor emite un 400 HTML pelado (sin status line ni
cabeceras) y **cierra la conexión**. Peor que el caso Content-Length de v13 (que
daba un 501 espurio pero mantenía la conexión): aquí la 2ª petición se pierde del
todo. Se propone el parche (informe + diff, **SIN aplicar**: `server.py` del clon
intacto, md5 `36180b744ed12df897bba11938d57d2a` antes y después de este trabajo).
Verificado en árbol copiado: suite **96/96** y sonda en cable 9/9 antes/después.

Trabajo en `chunked-desync-v14/` (sondas, evidencias JSON, volcado crudo, árbol
`patched/` con el parche aplicado, `diff-propuesto-v14.patch`). Todo con socket
crudo en primer plano; todos los servidores locales parados al final, puertos
libres confirmados. Fecha de la sonda: 2026-12-06 ~12:37–12:40 CET.

## 1. Evidencia en v13 (sin parche)

Sonda: `sonda_chunked.py` — una conexión keep-alive por caso, 1ª petición cruda +
`GET /health`. Servidor v13 en puerto libre, DB temporal, `server.py` sin tocar.

| Caso | 1ª petición | resp1 | resp2 (`GET /health`) |
|---|---|---|---|
| A1 | POST chunked 1 chunk (`2\r\n{}\r\n0\r\n\r\n`) a `/v1/screen-watchtest` (sin ruta) | 404, 92 B | **conexión cerrada; 400 HTML pelado** `Bad request syntax ('2')` |
| A2 | POST chunked multi-chunk + trailer a sin ruta | 404, 92 B | **cerrada; 400** `Bad request syntax ('5')` |
| A3 | POST chunked vacío (`0\r\n\r\n`) a sin ruta | 404, 92 B | **cerrada; 400** `Bad request syntax ('0')` |
| A4 | POST chunked con extensión (`5;ext=x`) a sin ruta | 404, 92 B | **cerrada; 400** `Bad request syntax ('5;ext=x')` |
| B1 | POST chunked `{}` a ruta enrutada `/v1/access/status` | 400, 31 B `bad_body` | **cerrada; 400** `Bad request syntax ('2')` |
| C (control) | POST `Content-Length: 2` `{}` a sin ruta | 404, 92 B | **200, 72 B** (v13 lo cierra bien) |
| D | OPTIONS chunked sin `Origin` | 400, 25 B `Invalid Preflight Request` | **cerrada; 400** `Bad request syntax ('2')` |
| E | POST chunked a `/health` (ruta existe, método no) | 405, 62 B | **cerrada; 400** `Bad request syntax ('2')` |
| F | POST `TE: chunked` + `Content-Length: 2` a sin ruta | 404, 92 B | **cerrada, 0 bytes** (cierre silencioso, ver §2) |

Detalle en `sonda-chunked-v13.json` (9 casos) y `sonda-chunked-v13-precision.json`
(A1 y F con lector de buffer persistente). Log del servidor en
`servidor-stderr.log`: 1 línea `[clon]` por petición real (10 líneas: 1 `/health`
de arranque + 9 peticiones de sonda); las respuestas 400 espurias **no loguean**
nada (son `send_error` con `log_message` no-op, como ya documentó v13).

### La respuesta espuria, byte a byte (volcado crudo A1)

`volcado-crudo-a1.bin` (1.134 B, leídos hasta EOF sin parsear): tras el 404
completo (cabeceras + 92 B) llega **solo el cuerpo HTML del error, sin status
line ni cabeceras**:

```
{"message":"Route POST:/v1/screen-watchtest not found",...}<!DOCTYPE HTML>
<html lang="en"> ... <p>Error code: 400</p>
<p>Message: Bad request syntax ('2').</p> ... </html>
```

Un solo `\r\n\r\n` y un solo `HTTP/1.1` en los 1.134 B: el 400 no tiene
cabeceras. No es un artefacto del lector (el volcado es `recv()` directo).

## 2. Causa raíz (mecanismo exacto, verificado)

1. `_drenar_cuerpo()` (v13) solo lee `Content-Length` bytes; con chunked
   `Content-Length` es 0/absente → no consume nada. `_read_body()` igual:
   con chunked devuelve `b""` sin leer. El cuerpo chunked entero queda en `rfile`.
2. `handle_one_request` lee la siguiente "línea de petición": la línea de
   tamaño de chunk (`2`, `5`, `0`, `5;ext=x`, `30` en B2). `parse_request`
   la parte en palabras: **una sola palabra** → `send_error(400, "Bad request
   syntax ('2')")`.
3. El detalle que explica el 400 pelado: `parse_request` fija
   `self.request_version = "HTTP/0.9"` al inicio y solo lo actualiza al
   parsear una línea de 2–3 palabras. Con una sola palabra nunca sale de
   `HTTP/0.9`, y en `HTTP/0.9` `send_response_only`, `send_header` y
   `end_headers` **no escriben nada** (stdlib, `http/server.py`, CPython
   3.12.3); solo se escribe el cuerpo HTML de `send_error`. Luego
   `close_connection = True` y la conexión se cierra.
4. El `GET /health` que el cliente ya había enviado (o envía después) no se
   lee jamás: se descarta con el cierre del socket.

Diferencia con el desync Content-Length de v13: allí el sobrante era
`{}GET /health HTTP/1.1` (3 palabras) → método `'{}GET'` → **501 con
cabeceras HTTP/1.1** y conexión viva. Con chunked el sobrante es la línea de
tamaño (1 palabra) → **400 sin cabeceras + cierre**. Caso F (TE + CL): el
drenaje lee 2 bytes (`2\r`) y el sobrante empieza por `\n` → línea vacía →
`parse_request` devuelve `False` **sin** `send_error` → cierre silencioso,
0 bytes. Los tres sabores están cubiertos por la misma causa.

Alcance: **cualquier** petición chunked cuyo cuerpo no se consuma — rutas sin
ruta (404), método no permitido (405), OPTIONS, y rutas enrutadas (B1/B2):
en estas últimas el daño es doble, porque el handler tampoco ve el cuerpo
(ver §3). Un backend NestJS/Node decodifica chunked y no puede desyncar así
(inferencia por diseño de ambas pilas, NO VERIFICADO contra el backend real).

## 3. Hallazgo adicional: el cuerpo chunked tampoco llega al handler

B2 (`sonda_b2.py`, cuerpo chunked **válido** `{"device_id": "a"*32}`, 48 B JSON,
mismo cuerpo del test_02):

| | resp1 `POST /v1/access/status` chunked | resp2 `GET /health` | control mismo cuerpo con `Content-Length` |
|---|---|---|---|
| v13 | 400, 31 B `bad_body` | cerrada; 400 `Bad request syntax ('30')` | 200, 48 B `{"ok":true,"unlocked":true,"gate_enabled":false}` |
| parcheado | **200, 48 B, byte-idéntico al control** | **200, 72 B** | 200, 48 B (idéntico) |

En v13 el 400 `bad_body` no es un error de validación del cuerpo enviado: es
que `_read_body()` devolvió `b""` (nunca leyó los chunks) y la validación vio
cuerpo vacío. Con el parche propuesto, el cuerpo chunked decodificado se
valida exactamente igual que el mismo cuerpo con `Content-Length` (B1 post-
parche sigue dando 400 `bad_body` con `{}`, igual que test_04 con CL: la
validación ahora ve el `{}` real, no el vacío).

## 4. Parche propuesto (SIN aplicar — lo aplica el coordinador)

Solo `server.py`, solo las funciones de cuerpo. Dos helpers nuevos
(`_es_chunked`, `_leer_chunked`) + dos ramas nuevas en `_drenar_cuerpo` y
`_read_body`. El diff completo está en `chunked-desync-v14/diff-propuesto-v14.patch`
(92 líneas) y aplicado en `chunked-desync-v14/patched/server.py`
(md5 `ca0fbd714d56a3d3abc2fd19bc6cd3f4`).

```diff
+    def _es_chunked(self):
+        # Transfer-Encoding: chunked (token, case-insensitive; puede
+        # venir como "chunked" o al final de "gzip, chunked").
+        te = self.headers.get("Transfer-Encoding") or ""
+        return "chunked" in [t.strip().lower() for t in te.split(",")]
+
+    def _leer_chunked(self):
+        # Lee un cuerpo chunked (RFC 9112 §7.1) de rfile y devuelve
+        # (bytes_reensamblados, framing_valido). Tamano en hex por
+        # linea (extension tras ';' ignorada), CRLF tras cada chunk,
+        # trailers hasta linea vacia. En framing invalido o EOF
+        # prematuro devuelve (b"", False) y marca close_connection:
+        # el resto del stream no es fiable; la conexion se cierra
+        # tras esta respuesta en vez de desyncar la siguiente
+        # peticion. Sin limite total propio: igual que la rama
+        # Content-Length (lee lo que el cliente anuncia).
+        partes = []
+        while True:
+            linea = self.rfile.readline(65537)
+            if not linea:
+                self.close_connection = True
+                return b"", False
+            try:
+                n = int(linea.split(b";", 1)[0].strip(), 16)
+            except ValueError:
+                self.close_connection = True
+                return b"", False
+            if n < 0:
+                self.close_connection = True
+                return b"", False
+            if n == 0:
+                while True:
+                    t = self.rfile.readline(65537)
+                    if not t or t in (b"\r\n", b"\n"):
+                        break
+                return b"".join(partes), True
+            resto = n
+            while resto > 0:
+                trozo = self.rfile.read(min(resto, 65536))
+                if not trozo:
+                    self.close_connection = True
+                    return b"", False
+                partes.append(trozo)
+                resto -= len(trozo)
+            fin = self.rfile.readline(65537)
+            if fin not in (b"\r\n", b"\n"):
+                self.close_connection = True
+                return b"", False
+
     def _drenar_cuerpo(self):
         # ... (comentario v13 intacto) ...
+        # v14 (chunked-desync-v14.md): con Transfer-Encoding: chunked
+        # no hay Content-Length que leer; se descarta el cuerpo
+        # chunk a chunk. Con TE chunked + CL a la vez manda TE
+        # (RFC 9112 §6.3) y se ignora CL.
         if getattr(self, "_cached_raw", None) is not None:
             return
+        if self._es_chunked():
+            self._leer_chunked()
+            self._cached_raw = b""
+            return
         try:
             n = int(self.headers.get("Content-Length") or 0)
         except ValueError:
@@
     def _read_body(self) -> bytes:
         # El cuerpo se lee UNA vez por request y se cachea: el gancho de
         # validacion de _dispatch lo lee antes que el handler.
+        # v14: con Transfer-Encoding: chunked se decodifican los chunks
+        # y se devuelve el cuerpo reensamblado (como lo ve NestJS en
+        # el backend real); antes se devolvia b"" y las rutas enrutadas
+        # respondian 400 bad_body con cuerpo chunked.
         if getattr(self, "_cached_raw", None) is not None:
             return self._cached_raw
+        if self._es_chunked():
+            raw, _ok = self._leer_chunked()
+            self._cached_raw = raw
+            return raw
         try:
             n = int(self.headers.get("Content-Length") or 0)
         except ValueError:
```

### Por qué este diseño (decisiones, no solo código)

- **Decodificar en `_read_body`, no solo drenar.** Drenar solo cerraría el
  desync; las rutas enrutadas seguirían respondiendo 400 `bad_body` a cuerpos
  chunked válidos (B2), divergiendo del backend real, que los parsea. Con la
  decodificación, chunked y `Content-Length` con el mismo cuerpo dan la misma
  respuesta byte a byte (verificado en B2).
- **Un solo lector (`_leer_chunked`) para drenar y leer.** Todos los caminos
  de cuerpo pasan por `_read_body`/`_drenar_cuerpo` (verificado por grep:
  el único `rfile.read` directo de `server.py` es el del drenaje; todos los
  handlers usan `_read_json`/`_read_body`). `do_OPTIONS` queda cubierto
  porque ya llama a `_drenar_cuerpo()`.
- **Sin cambio de ningún byte en cable de ninguna respuesta.** Drenar y
  decodificar solo consumen bytes que el cliente ya envió; las cabeceras y
  cuerpos de respuesta no se tocan. Lo único que cambia es que la 2ª petición
  recibe su respuesta correcta en vez del 400 pelado/cierre (exactamente la
  mejora de fidelidad de v13, lección P2).
- **TE manda sobre CL (RFC 9112 §6.3).** Con ambos (caso F), se ignora CL y
  se decodifica chunked. Sin esta regla, F seguiría desyncando.
- **Framing inválido → `close_connection`, no excepción ni 500.** Si el
  tamaño de chunk no es hex, hay EOF a mitad de chunk, o falta el CRLF, no se
  puede confiar en el resto del stream: se marca cierre limpio tras esta
  respuesta (la respuesta en curso sale intacta y correcta) en vez de dejar
  basura que envenene la siguiente petición. No se inventa una respuesta de
  error nueva.
- **Sin límite total propio.** Igual que la rama `Content-Length` (lee lo que
  el cliente anuncia). La única cota es `readline(65537)`, la misma que usa
  la stdlib para la línea de petición. No se introduce una clase nueva de
  riesgo respecto a CL.
- **Extensiones (`5;ext=x`) y trailers** se gestionan (A2/A4 los ejercitan);
  `Transfer-Encoding: Chunked` (mayúsculas) y `gzip, chunked` también, por
  comparación de tokens en minúsculas.

## 5. Verificación del parche propuesto (árbol copiado, no el clon)

Árbol: `chunked-desync-v14/patched/` (copia de `server.py`, `tests/`,
`datos/`, `realtime/`, `auth/`, `spec/`, `schema.sql`, `endpoints*.json`,
`entidades.json`, `ota-manifest.json`; excluidos `cliente-local/` —936 MB— y
`docker/`; `cliente-local` enlazado por symlink solo para test_37, que lo
referencia por ruta relativa). `server.py` real intacto
(md5 `36180b744ed12df897bba11938d57d2a`).

- **Suite completa: 96/96 PASS, 0 FAIL** (`python3 tests/run_tests.py` en el
  árbol parcheado; `tests/RESULTADOS.md` dentro de `patched/`). Nota: la
  primera pasada dio 95/96 por `ERROR test_37` (`FileNotFoundError:
  cliente-local/ui-updates/...`) — artefacto de la copia sin `cliente-local`,
  no del parche; con el symlink, 96/96. El test_44 de v13 (keep-alive CL)
  sigue pasando.
- **Sonda en cable, 9/9 casos: resp2 = 200, 72 B** (`sonda-chunked-patched.json`):
  A1, A2, A3, A4, B1, C, D, E, F — todas las 1ª respuestas byte-idénticas a
  v13 (mismos status y longitudes: 404/92, 400/31, 400/25, 405/62), y la 2ª
  petición pasa de 400 pelado/cierre a **200/72 B**. Log del servidor
  parcheado (`servidor-stderr-patched.log`): 1 línea por petición real
  (19 líneas: 1 arranque + 9×2).
- **B2 válido:** chunked `{"device_id": "a"*32}` → **200, 48 B byte-idéntico
  al control CL** (`sonda-b2-patched.json` vs `sonda-b2-v13.json`).
- **Bordes** (`sonda_bordes.py`, solo parcheado):
  - G1 chunk-size inválido (`ZZ`): resp1 404/92 correcta; la conexión se
    cierra limpiamente (EOF, 0 bytes de basura) — sin desync, sin cuelgue,
    sin 500.
  - G2 chunked en 3 segmentos TCP con pausas de 0,2 s: resp1 404/92,
    resp2 200/72 — el lector no asume llegada en un solo segmento.

## 6. Cómo verificarlo el coordinador al aplicarlo

1. Aplicar `diff-propuesto-v14.patch` sobre `server.py` (o copiar
   `patched/server.py`); comprobar md5 resultante
   `ca0fbd714d56a3d3abc2fd19bc6cd3f4` y `VERSION` sin tocar.
2. `python3 tests/run_tests.py` → esperar **96/96** (incluido test_44).
3. Sonda en cable antes/después con `chunked-desync-v14/sonda_chunked.py`
   (apunta a `server.py` de su propio directorio): antes, resp2 cerrada con
   400 `Bad request syntax`; después, resp2 200/72 en los 9 casos. Y
   `sonda_b2.py <dir>` para el cuerpo válido: 200/48 B idéntico al control CL.
4. Opcional: añadir un `test_45` (chunked) análogo a test_44 — no se propone
   aquí porque los tests los mantiene el coordinador; la sonda cruda ya
   cubre los 9 casos y B2.

## 7. NO VERIFICADO (lista honesta)

- **Si algún cliente usa chunked contra el backend real**: sin dato real.
  El cliente Dexter packed (Electron) usa `fetch`/axios contra NestJS; no se
  ha observado su tráfico con `Transfer-Encoding: chunked`, y el sondeo
  contra el backend real nunca envió chunked. El fix cierra una divergencia
  de fidelidad del clon, no un bug observado en producción.
- Comportamiento del backend real ante chunked malformado (¿400? ¿cierre?) y
  ante TE + CL a la vez: nunca sondado; el parche elige el comportamiento
  RFC/Node más estándar, no una respuesta observada.
- `Transfer-Encoding` con codificaciones distintas de chunked (p. ej. solo
  `gzip`): fuera de alcance; `_es_chunked` solo detecta el token chunked y
  el resto del flujo queda como en v13.
- Chunked en `POST /v1/stream-panel/*` (SSE) y en el feed OTA: no ejercitado;
  el parche es genérico (todas las rutas pasan por `_read_body`/`_drenar`),
  pero no hay sonda específica.
- Rendimiento del drenaje con cuerpos chunked muy grandes: sin límite total
  (deliberado, igual que CL); no medido.

## 8. Archivos de evidencia

- `chunked-desync-v14/sonda_chunked.py` — sonda 9 casos (v13).
- `chunked-desync-v14/sonda-chunked-v13.json` — resultados v13.
- `chunked-desync-v14/sonda_precision.py` + `sonda-chunked-v13-precision.json` — A1/F con lector persistente.
- `chunked-desync-v14/volcado_crudo.py` + `volcado-crudo-a1.bin` — 1.134 B crudos (400 sin cabeceras).
- `chunked-desync-v14/sonda_b2.py` + `sonda-b2-v13.json` / `sonda-b2-patched.json` — cuerpo válido.
- `chunked-desync-v14/sonda_bordes.py` — G1/G2 (parcheado).
- `chunked-desync-v14/servidor-stderr.log` / `servidor-stderr-patched.log` — logs de ambas sondas.
- `chunked-desync-v14/patched/` — árbol con el parche aplicado (suite 96/96, `tests/RESULTADOS.md` dentro).
- `chunked-desync-v14/diff-propuesto-v14.patch` — diff unificado v13 → propuesto.
- `server.py` del clon **NO modificado** (md5 `36180b744ed12df897bba11938d57d2a` verificado al final).
