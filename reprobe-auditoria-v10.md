# Auditoría de `reprobe_curl.json` — status reales vs `status_curl` (bloque 1, v10)

Fecha: 2026-12-06. Trabajador: bloque 1 (auditoría reprobe).
Base leída antes de tocar nada: `informe-v9.md` entero, `s200-resondeo-v9.md` (§4, bug del parser), `ENTRADA-v10.md`.

**Veredicto: NO HAY DISCREPANCIA REAL — pero `status_curl` es engañoso en 52 de 57 entradas.**
El JSON no está corrupto: en las 52 entradas afectadas `status_curl_real` y `status_lines` ya
reflejan el status real y coinciden exactamente con la última línea HTTP de su `.curl-headers`.
Ninguna entrada carece de fichero de cabeceras para verificar (57/57 verificadas contra fichero).
El consolidado `resultados.json` NO está afectado: su `status` coincide con el status real en las 57/57.

## 1. Método (solo lectura de ficheros guardados, SIN re-sondear nada)

- Fuente: `~/workspace/dexter-forense/captura-total/sondeo-backend/reprobe_curl.json` (57 entradas).
- Verificación: para cada entrada, su `.curl-headers` en `respuestas/backend/` (57/57 presentes,
  uno por entrada; hay un fichero 58º, `B178-…`, que NO pertenece a `reprobe_curl.json` — fuera de alcance, solo se anota).
- Extracción: todas las líneas `HTTP/x.y NNN …` del fichero; la ÚLTIMA es la respuesta real del backend,
  la primera es siempre el proxy CONNECT (`HTTP/1.1 200 Connection Established`, en las 57/57).
  Cada fichero tiene exactamente 2 líneas HTTP (57/57).
- Comparación por entrada: `status_curl` vs última línea vs `status_curl_real` vs `status_lines` (igualdad
  completa de la lista, no solo del último elemento) vs `status` de `resultados.json` (y `status_urllib` donde no es nulo).
- No se editó ningún archivo: ni `reprobe_curl.json`, ni `reprobe_curl.py`, ni `server.py`, ni ningún fichero
  de v1–v9 ni de captura-total. Solo se escribe este informe.

## 2. Resumen de conteos

| Categoría | N |
|---|---:|
| Entradas auditadas | 57 |
| Con fichero `.curl-headers` para verificar | 57 |
| Sin fichero de cabeceras para verificar | 0 |
| `status_curl` correcto (real = 200) | 5 |
| `status_curl` engañoso (200) pero `status_curl_real` correcto | 52 |
| Discrepancia real (ningún campo refleja el status real) | **0** |
| `status_lines` distinto del fichero | 0 |
| `status_curl_real` distinto del status real | 0 |
| Entradas sin `status_curl_real` / sin `status_lines` | 0 / 0 |
| `resultados.json`: `status` distinto del status real | 0 (57/57 iguales) |
| `resultados.json`: `status_urllib` distinto del status real (no nulo) | 0 |

Distribución del status REAL (última línea HTTP) en las 57 entradas:

| Status real | N | IDs |
|---:|---:|---|
| 200 | 5 | B01, B77, B150, B176, B244 |
| 400 | 15 | B11, B44, B45, B51, B87, B95, B136, B143, B164, B174, B197, B205, B206, B207, B257 |
| 401 | 33 | B18, B23, B29, B48, B84, B88, B90, B96, B100, B102, B104, B111, B114, B119, B125, B126, B128, B156, B159, B162, B172, B183, B184, B194, B196, B198, B201, B224, B228, B233, B234, B261, B262 |
| 404 | 2 | B61, B121 |
| 500 | 2 | B146, B149 |

El bug del parser es sistemático, no puntual: `reprobe_curl.py` tomaba la primera línea HTTP
(`re.search`, primera coincidencia) y el proxy CONNECT es siempre 200, así que **toda** entrada con
respuesta real distinta de 200 salió con `status_curl: 200`. Por eso B146 no era un caso aislado:
eran 52. Las 5 entradas con respuesta real 200 son las únicas en las que el bug no se nota.

## 3. Tabla completa de las 57 entradas

`status_curl` es 200 en las 57 entradas (el bug). `real` = última línea HTTP del `.curl-headers`.
`res.json` = `status` en `resultados.json` (consolidado, vía urllib).

| ID | Método | status_curl | Última línea HTTP real | status_curl_real | status_lines | res.json | Veredicto |
|---|---|---:|---|---|---|---|---:|---|
| B01 | GET | 200 | `HTTP/1.1 200 OK` | 200 | [200,200] | 200 | correcta |
| B11 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B18 | PATCH | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B23 | PATCH | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B29 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B44 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B45 | PATCH | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B48 | PATCH | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B51 | PATCH | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B61 | GET | 200 | `HTTP/1.1 404 Not Found` | 404 | [200,404] | 404 | enganoso, _real correcto |
| B77 | POST | 200 | `HTTP/1.1 200 OK` | 200 | [200,200] | 200 | correcta |
| B84 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B87 | GET | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B88 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B90 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B95 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B96 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B100 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B102 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B104 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B111 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B114 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B119 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B121 | POST | 200 | `HTTP/1.1 404 Not Found` | 404 | [200,404] | 404 | enganoso, _real correcto |
| B125 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B126 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B128 | DELETE | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B136 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B143 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B146 | POST | 200 | `HTTP/1.1 500 Internal Server Error` | 500 | [200,500] | 500 | enganoso, _real correcto |
| B149 | POST | 200 | `HTTP/1.1 500 Internal Server Error` | 500 | [200,500] | 500 | enganoso, _real correcto |
| B150 | GET | 200 | `HTTP/1.1 200 OK` | 200 | [200,200] | 200 | correcta |
| B156 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B159 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B162 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B164 | GET | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B172 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B174 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B176 | POST | 200 | `HTTP/1.1 200 OK` | 200 | [200,200] | 200 | correcta |
| B183 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B184 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B194 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B196 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B197 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B198 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B201 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B205 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B206 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B207 | POST | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B224 | PATCH | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B228 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B233 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B234 | GET | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B244 | GET | 200 | `HTTP/1.1 200 OK` | 200 | [200,200] | 200 | correcta |
| B257 | GET | 200 | `HTTP/1.1 400 Bad Request` | 400 | [200,400] | 400 | enganoso, _real correcto |
| B261 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |
| B262 | POST | 200 | `HTTP/1.1 401 Unauthorized` | 401 | [200,401] | 401 | enganoso, _real correcto |

## 4. Cruce con `resultados.json` (consolidado)

- Las 57 entradas existen en `resultados.json` (296 entradas en total); ninguna ausente, ninguna duplicada entre las 57.
- `status` del consolidado = status real (última línea HTTP) en **57/57**. `status_urllib` = status real en todas las entradas donde no es nulo.
- Las 57 llevan la nota «Corregido con curl (urllib truncaba/cerraba la conexion; cuerpo completo verificado vs Content-Length)» (B01: «reanudado | …»).
- **Conclusión: ninguna entrada del consolidado depende del `status_curl` engañoso.** B146 ya estaba en 500 en `resultados.json` (vía urllib), y lo mismo vale para las otras 51: el consolidado usó el status urllib, no el de curl. No hay corrección que aplicar a `resultados.json`.
- Matiz: el duplicado B264 en `resultados.json` (anotado en v7 §6.3) no pertenece al conjunto reprobe y no afecta a este bloque.

## 5. Hallazgos secundarios (fuera de `reprobe_curl.json`, mismo bug)

### 5.1 Los `.curl-meta` por endpoint llevan el mismo valor engañoso, sin campo real

Hay 57 ficheros `.curl-meta` en `respuestas/backend/` (uno por entrada reprobe, mismo contenido que el
registro del JSON). Los 52 correspondientes a respuestas reales ≠ 200 llevan solo `status_curl: 200`,
sin `status_curl_real` ni `status_lines`. Son el mismo registro duplicado, con el mismo bug y sin la
anotación correctora que sí tiene `reprobe_curl.json`. Ver §6.2 para la corrección propuesta.

### 5.2 `reprobe_curl.py` sigue con el parser sin corregir

El script, tal como está guardado, sigue haciendo `m = re.search(r"HTTP/\S+ (\d+)", hdrs)` (primera
línea) y su `rec` no incluye `status_curl_real` ni `status_lines`. Es decir: los campos correctos de
`reprobe_curl.json` NO los generó el script — se añadieron en un paso posterior (no consta cuál en los
ficheros leídos). Si alguien re-ejecutara `reprobe_curl.py` tal cual, **sobrescribiría**
`reprobe_curl.json` con 57 entradas que solo llevarían el `status_curl` engañoso y se perdería la
corrección. El script debe corregirse antes de cualquier re-uso (propuesta en §6.3). Este informe no lo modifica.

### 5.3 Fichero huérfano B178

Existe `respuestas/backend/B178-…curl-headers` (58º fichero) sin entrada en `reprobe_curl.json`.
No se audita aquí (fuera del conjunto de 57); se anota para el coordinador por si B178 pertenece a otro sondeo.

## 6. Correcciones propuestas (EXACTAS, sin aplicar — las aplica el coordinador)

Principio (orden de ENTRADA-v10): la corrección documenta, no borra la historia. El valor original
`status_curl: 200` se CONSERVA en todos los casos; se añade un campo explícito que marca el engaño.
No hay ningún campo que corregir en `status_curl_real` ni en `status_lines`: ya son correctos en las 57/57.
No hay corrección que aplicar a `resultados.json` (ver §4).

### 6.1 `reprobe_curl.json` — añadir `status_curl_enganoso` a las 57 entradas

Para cada una de las 52 entradas con respuesta real ≠ 200, añadir:

```json
"status_curl_enganoso": true,
"nota_status_curl": "status_curl es la primera linea HTTP del fichero -D de curl (proxy CONNECT, siempre 200); el status real es status_curl_real"
```

Para cada una de las 5 entradas con respuesta real 200, añadir `"status_curl_enganoso": false`
(sin nota), para que la auditoría quede registrada por entrada y no solo por ausencia del campo.

Las 52 entradas a las que añadir `true` (valor viejo → valor nuevo: campo ausente → `true`):

B11 (real 400), B18 (401), B23 (401), B29 (401), B44 (400), B45 (400), B48 (401), B51 (400),
B61 (404), B84 (401), B87 (400), B88 (401), B90 (401), B95 (400), B96 (401), B100 (401), B102 (401),
B104 (401), B111 (401), B114 (401), B119 (401), B121 (404), B125 (401), B126 (401), B128 (401),
B136 (400), B143 (400), B146 (500), B149 (500), B156 (401), B159 (401), B162 (401), B164 (400),
B172 (401), B174 (400), B183 (401), B184 (401), B194 (401), B196 (401), B197 (400), B198 (401),
B201 (401), B205 (400), B206 (400), B207 (400), B224 (401), B228 (401), B233 (401), B234 (401),
B257 (400), B261 (401), B262 (401).

Las 5 entradas a las que añadir `false` (campo ausente → `false`): B01, B77, B150, B176, B244 (real 200).

Ninguna entrada requiere cambiar `status_curl`, `status_curl_real` ni `status_lines`.

### 6.2 `.curl-meta` por endpoint — añadir los campos reales que les faltan

En cada uno de los 57 ficheros `respuestas/backend/<slug>.curl-meta`, añadir `status_curl_real` y
`status_lines` con los valores ya verificados de `reprobe_curl.json` (idénticos a los del fichero
`.curl-headers` hermano), y `status_curl_enganoso` (`true` en las 52, `false` en las 5). Ejemplo para B146:

```json
"status_curl": 200,
"status_curl_real": 500,
"status_lines": ["200", "500"],
"status_curl_enganoso": true
```

(`status_curl: 200` se conserva también aquí.)

### 6.3 `reprobe_curl.py` — corregir el parser antes de cualquier re-uso

Cambio mínimo propuesto (una línea + dos campos en `rec`):

```python
# viejo:
m = re.search(r"HTTP/\S+ (\d+)", hdrs)
status = int(m.group(1)) if m else None
# nuevo:
lines = re.findall(r"HTTP/\S+ (\d+)", hdrs)
status = int(lines[-1]) if lines else None
status_real = status  # con el parser corregido, status ya es el real
```

Y en `rec`, añadir `"status_curl_real": status` y `"status_lines": lines` junto a `status_curl`.
Con el parser corregido, `status_curl` pasaría a ser el real y `status_curl_real` sería redundante;
si el coordinador prefiere mantener la semántica histórica de `status_curl` (primera línea), la
alternativa es guardar ambas: `status_curl` = primera línea, `status_curl_real` = última línea.
En cualquier caso, no re-ejecutar el script sin esta corrección.

## 7. Integridad

- No se modificó ningún archivo: solo se escribió este informe (`reprobe-auditoria-v10.md`).
- `reprobe_curl.json`, `reprobe_curl.py`, `resultados.json`, `server.py`, v1–v9 y captura-total intactos.
- Sin re-sondeo: 0 peticiones. Sin secretos impresos en ningún fichero ni salida.
- Scripts de auditoría (efímeros, en /tmp, no entregados): `/tmp/audit_reprobe.py`, `/tmp/audit2.py`, `/tmp/build_report.py`.

