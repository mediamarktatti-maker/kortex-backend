# B178 — registro en `reprobe_curl.json` + corrección etiqueta replay (v12 bloque 1)

Fecha: 2026-12-06. Trabajador v12 bloque 1. Estado: **COMPLETADO**.
Alcance: solo (1) registrar B178 y (2) corregir `replay-v11/replay.py:351`.
Sin re-sondeo (los datos ya existían). `server.py` NO tocado (md5
`2ec63a5a22aa5c226c09bfe913fa22b0`, idéntico al de v11). Sin replay
re-ejecutado.

## 1. Veredicto

- `reprobe_curl.json`: **57 → 58 entradas**. B178 insertado en su
  posición lexicográfica (entre B176 y B18). Las 57 originales
  verificadas intactas (igualdad de dict por id, assert en el
  proceso de escritura).
- `respuestas/backend/B178-post-screen-watch-query-test.curl-meta`
  creado (535 B), contenido **idéntico** a la entrada del JSON
  (comparación por igualdad de dict tras la escritura).
- `replay-v11/replay.py`: `server_md5` → `server_sha256` en las 3
  ocurrencias (líneas 351, 426, 433). `py_compile` OK. Cero
  ocurrencias restantes de `server_md5` en el fichero.

## 2. El rec reconstruido (B178)

```json
{
 "id": "B178",
 "metodo": "POST",
 "url": "https://dexter-backend-prod.up.railway.app/v1/screen-watch?query=test",
 "status_curl": 200,
 "bytes_curl": 99,
 "content_length": 99,
 "completo": true,
 "ms": null,
 "stderr": null,
 "resumen": "{\"message\":\"Route POST:/v1/screen-watch?query=test not found\",\"error\":\"Not Found\",\"statusCode\":404}",
 "body_sha256": "c6a45cb7f870b11bea7a147c0d3b717a890822c0aec8e1d47187784fb2173575",
 "status_curl_real": 404,
 "status_lines": ["200", "404"],
 "status_curl_enganoso": true
}
```

Mismo orden de claves y mismo formato (`json.dump` indent=1,
`ensure_ascii=False`) que las 57 entradas existentes.

## 3. Evidencia y verificación (todo derivado de los ficheros, nada inventado)

**Ficheros fuente** (`sondeo-backend/respuestas/backend/`):
- `B178-post-screen-watch-query-test.curl-headers` (473 B)
- `B178-post-screen-watch-query-test.curl-body` (99 B)

**Cabeceras — 2 líneas HTTP** (patrón proxy CONNECT, igual que las
otras 52 entradas engañosas):
- Línea 1: `HTTP/1.1 200 Connection Established` → `status_curl` 200
- Línea 2: `HTTP/1.1 404 Not Found` → `status_curl_real` 404
- `status_lines` = `["200", "404"]`, `status_curl_enganoso` = true
  (primera ≠ última).
- `Content-Length: 99` en el bloque real → `content_length` 99;
  `bytes_curl` 99 → `completo` true.

**Cuerpo — sha verificado por dos vías independientes:**
- `sha256sum` del `.curl-body`:
  `c6a45cb7f870b11bea7a147c0d3b717a890822c0aec8e1d47187784fb2173575`
- `hashlib.sha256` en el proceso de reconstrucción: idéntico.
- Cuerpo exacto (99 B, sin newline final):
  `{"message":"Route POST:/v1/screen-watch?query=test not found","error":"Not Found","statusCode":404}`
- `resumen` = cuerpo completo (99 < 300, sin truncado).

**URL** — confirmada por dos fuentes del propio material:
- Mensaje del cuerpo: `Route POST:/v1/screen-watch?query=test not found`.
- `informe-sondeo.md:80`: "404 también con la URL corregida
  `?query=test` (la plantilla del contrato pierde el `?`)".
- Coherente con el contrato (`url_template` `/screen-watch{query}`).

**Semántica validada contra las 57 entradas existentes** (antes de
escribir): en las 57, `status_curl` = primera línea,
`status_curl_real` = última, `enganoso` = primera ≠ última,
`completo` = `bytes_curl == content_length`. Cero inconsistencias.
B178 sigue esa misma semántica.

**`ms: null` — con nota (no inventado).** No existe ningún registro
de timing del curl de B178 en el material: no hay `.curl-meta`
previo, ni línea de log del reprobe, ni entrada previa en
`reprobe_curl.json`. El único `.meta` de B178 que existe es el del
sondeo urllib (`B178-post-...-screen-watchtest.meta`, `ms: 443`),
pero pertenece a **otra petición distinta** (urllib, URL
`/v1/screen-watchtest` sin `?query=test`, 92 B, cuerpo con sha
`5c81d915…`, distinto del cuerpo curl `c6a45cb7…`); reutilizar su
`ms` sería atribuir a la sonda curl el tiempo de otra sonda. Por
eso `ms` queda en `null` — B178 es la primera entrada del JSON con
`ms` null (las 57 existentes lo tienen numérico). `stderr: null`
igual que las 57 (no consta registro de stderr del curl de B178).

**No confundir con el sondeo urllib de B178** (ya registrado en
`resultados.json` / `resultados_backend.json`): POST
`/v1/screen-watchtest`, 404, 92 B, `ms` 443, sha
`5c81d91501025974c55a78d341242f85824e4da7a3eb2f7de9f1a439cd724d57`.
Son dos sondas distintas del mismo endpoint lógico; el rec nuevo
registra solo la sonda curl (`?query=test`, 99 B). `resultados.json`
no se toca.

## 4. Diff de `replay-v11/replay.py`

Renombrado del campo (se conserva el valor sha256; no se calcula un
md5 de verdad porque la identidad del fichero ya está fijada por el
md5 real `2ec63a5a…` de v11 y el valor impreso es el sha256):

```diff
-    server_md5 = hashlib.sha256(SERVER.read_bytes()).hexdigest()
+    server_sha256 = hashlib.sha256(SERVER.read_bytes()).hexdigest()
 ...
-    out = {"server_md5": server_md5, "fecha_utc": ...
+    out = {"server_sha256": server_sha256, "fecha_utc": ...
 ...
-    print("server.py md5:", server_md5, flush=True)
+    print("server.py sha256:", server_sha256, flush=True)
```

- md5 de `replay.py`: `10c746849f3734b1287f29d5763206a5` → `a146ea12ff678ccd78daebca22a750ad`.
- `py_compile` OK. Replay NO re-ejecutado (los datos ya existen).
- `replay-v11/resultados-replay.json` NO tocado: conserva la clave
  histórica `server_md5` con el valor sha256
  `15dffaa7…` (verificado: `sha256sum server.py` =
  `15dffaa7535a333936d2791c55195653b0c5fdb4c48e5b0105a903c26f846ab0`,
  idéntico al campo). Es evidencia de la pasada v11; el renombrado
  aplica a futuras ejecuciones. El mismo criterio aplica a
  `resultados-replay-pre-parche.json`.

## 5. Hallazgos para el coordinador (fuera de alcance, no aplicados)

1. **`reprobe_curl.py` contradice sus propios datos.** El script en
   disco hace `status = status_real` (última línea) y lo guarda
   como `status_curl`, con `status_curl_real` igual — pero las 57
   entradas almacenadas tienen `status_curl` = primera línea y
   `status_curl_real` = última (verificado en las 57). Si el script
   se re-ejecutara tal cual, produciría `status_curl` distintos a
   los almacenados para las 52 entradas engañosas. El rec de B178
   se construyó siguiendo los datos almacenados y la instrucción
   de ENTRADA-v12 (primera/última), no el script. Recomendado:
   corregir `reprobe_curl.py` (`status_curl = int(status_lines[0])`)
   en v12/v13 para que script y datos vuelvan a coincidir.
2. **Huella stale en `INDICE.md`.** `INDICE.md:37` y
   `tools/package-v11.py:47` registran `replay.py` con md5
   `10c74684…` y la nota del defecto cosmético; tras la corrección
   el md5 es `a146ea12…`. Actualizar al empaquetar v12 (no editado
   aquí: `INDICE.md` lo mantiene el coordinador).
3. `reprobe_curl.json` pasa a 58 entradas; cualquier conteo que
   cite "57 entradas curl" (p. ej. en informes v10/v11) queda
   desactualizado en ese número.

## 6. Archivos tocados

| Archivo | Cambio | md5 después |
|---|---|---|
| `~/workspace/dexter-forense/captura-total/sondeo-backend/reprobe_curl.json` | + entrada B178 (57 → 58) | `3e698c7cd6cf5c3234ec374a15329a13` |
| `~/workspace/dexter-forense/captura-total/sondeo-backend/respuestas/backend/B178-post-screen-watch-query-test.curl-meta` | creado (535 B) | — |
| `~/workspace/dexter-clon/replay-v11/replay.py` | `server_md5` → `server_sha256` (3 líneas) | `a146ea12ff678ccd78daebca22a750ad` |
| `~/workspace/dexter-clon/server.py` | sin tocar | `2ec63a5a22aa5c226c09bfe913fa22b0` (igual que v11) |

Nada más modificado. `/tmp` no usado. Ningún secreto impreso ni
tocado.
