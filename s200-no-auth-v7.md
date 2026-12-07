# S200_NO_AUTH — re-verificación v7 (bloque 2 de ENTRADA-v7)

Fecha: 2026-12-06. Trabajador: bloque 2 (re-verificación S200_NO_AUTH).
Base: clon v6 (`server.py` md5 `901c0f2b74255380db7f203d33b0f113`, sin editar;
ZIP v6 `~/workspace/your_files/dexter-clon-backend-v6-20261206.zip` md5
`1473e6314a92d25c15b43b18cc498ba5`, re-verificado intacto al final).

## Veredicto: CUADRA TODO — bloque CERRADO, sin parche

- El conjunto `S200_NO_AUTH` de `server.py` es **exactamente** el conjunto
  de endpoints que devuelven 200 `{"ok":false,"error":"Not authenticated"}`
  (40 B) sin sesión en el backend real: **27 de 27, ni uno de más ni uno
  de menos**, mismo status y mismo cuerpo byte a byte en todas las
  observaciones.
- **Ningún otro endpoint del sondeo devuelve 200 sin sesión** fuera de los
  clasificados abajo (los 43 200 del sondeo quedan todos clasificados, con
  resto 0).
- El clon en vivo devuelve 200 + cuerpo exacto de 40 B en los 27/27
  (prueba local, puerto 18099, BD temporal borrada; servidor parado y
  puerto libre al final).
- **Parche propuesto: NINGUNO.** No hay discrepancia que corregir.

## 1. Qué hay en `server.py` (localización)

- Conjunto: `server.py` líneas 211–226, `S200_NO_AUTH` (27 ids):
  `B07, B08, B12, B13, B14, B15, B37, B38, B39, B42, B43, B46, B93, B94,
  B142, B144, B145, B150, B152, B153, B154, B155, B176, B217, B219, B220,
  B221`.
- Rama en `_dispatch`, líneas 889–892 (después de `STRICT_AUTH`, `S500`,
  `NO_EXISTEN_404`, `B121`, `B178`, `B01`; antes de `VALIDACION` y de
  `ESPECIAL`/`_generico`):
  `self._send_json(200, {"ok": False, "error": "Not authenticated"})`.
- Cuerpo exacto: `{"ok":false,"error":"Not authenticated"}` = **40 B**,
  sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`.
- Solapes comprobados (todos vacíos, luego el orden de la rama no oculta
  nada): `S200 ∩ VALIDACION (60)` = ∅; `S200 ∩ S500 {B146–B149}` = ∅;
  `S200 ∩ NO_EXISTEN_404 {B09, B61, B186, B209, B215, B216}` = ∅;
  `S200 ∩ tabla STRICT_AUTH (auth/401-observados.json, 158 ids)` = ∅ —
  el modo `STRICT_AUTH=1` tampoco desvía a estos 27 a 401.

## 2. Matriz completa del sondeo: los 43 200 clasificados

Fuente principal: `../dexter-forense/captura-total/sondeo-backend/resultados.json`
(296 filas, 295 ids únicos — B264 duplicado, ver §4; distribución global:
200:43, 401:161, 400:62, 404:18, 500:4, 403:3, sin respuesta:4,
TCP_RECHAZADO:1). Grupo backend: 266 filas (200:31, 400:60, 401:159,
404:10 — 9 + B178-corr —, 500:4, TCP:1, sin respuesta:1), coherente con
`informe-sondeo.md` §2 (264 base + extras).

### 2a. 200 `Not authenticated` (27) — el conjunto S200_NO_AUTH

| ID | Método | Ruta (contrato, `endpoints.json`) | Status real | Cuerpo real |
|---|---|---|---|---|
| B07 | GET | `/v1/integrations` | 200 | 40 B exacto |
| B08 | GET | `/v1/integrations/settings` | 200 | 40 B exacto |
| B12 | GET | `/v1/gmail/drafts/{id}` | 200 | 40 B exacto |
| B13 | PATCH | `/v1/gmail/drafts/{id}` | 200 | 40 B exacto |
| B14 | POST | `/v1/gmail/drafts/{id}/send` | 200 | 40 B exacto |
| B15 | POST | `/v1/gmail/drafts/{id}/discard` | 200 | 40 B exacto |
| B37 | GET | `/v1/moderation/config` | 200 | 40 B exacto |
| B38 | PATCH | `/v1/moderation/config` | 200 | 40 B exacto |
| B39 | GET | `/v1/moderation/blacklist` | 200 | 40 B exacto |
| B42 | DELETE | `/v1/moderation/blacklist/delete/{id}` | 200 | 40 B exacto |
| B43 | GET | `/v1/moderation/ai-rules` | 200 | 40 B exacto |
| B46 | DELETE | `/v1/moderation/ai-rules/delete/{id}` | 200 | 40 B exacto |
| B93 | POST | `/v1/execute/music/resolve` | 200 | 40 B exacto |
| B94 | POST | `/v1/execute/report` | 200 | 40 B exacto |
| B142 | GET | `/v1/reminders` | 200 | 40 B exacto |
| B144 | DELETE | `/v1/reminders/{id}` | 200 | 40 B exacto |
| B145 | GET | `/v1/notifications?unread={unread}&limit={limit}` | 200 | 40 B exacto |
| B150 | GET | `/v1/notifications/preferences` | 200 | 40 B exacto |
| B152 | GET | `/v1/timers/all` | 200 | 40 B exacto |
| B153 | POST | `/v1/timers/create` | 200 | 40 B exacto |
| B154 | PATCH | `/v1/timers/update/{id}` | 200 | 40 B exacto |
| B155 | DELETE | `/v1/timers/delete/{id}` | 200 | 40 B exacto |
| B176 | POST | `/v1/diagnostics/upload` | 200 | 40 B exacto |
| B217 | GET | `/v1/commands` | 200 | 40 B exacto |
| B219 | PATCH | `/v1/commands/{id}` | 200 | 40 B exacto |
| B220 | DELETE | `/v1/commands/{id}` | 200 | 40 B exacto |
| B221 | GET | `/v1/commands/placeholders` | 200 | 40 B exacto |

Veredicto por endpoint: **los 27 CONFORME**. En `resultados.json` los 27
tienen status 200, bytes 40, resumen `{"ok":false,"error":"Not authenticated"}`
y un único sha256 `6a18b1b8…` (el del cuerpo exacto). `informe-sondeo.md`
§3 lista textualmente los mismos 27 ids.

### 2b. 200 `ok:false` con otro cuerpo (1) — caso aparte, NO S200

| ID | Método | Ruta | Status | Cuerpo |
|---|---|---|---|---|
| B01 | GET | `/v1/me` | 200 | 24 B `{"ok":false,"user":null}` |

El clon lo reproduce en su propia rama (`B01`, antes de `S200_NO_AUTH`).
Verificado en vivo: 200, 24 B exactos.

### 2c. 200 `ok:true` públicos del backend (3)

| ID | Método | Ruta | Status | Cuerpo |
|---|---|---|---|---|
| B77 | POST | `/v1/desktop/ui-updates` | 200 | 22 B `{"ok":true,"stored":0}` |
| B89 | POST | `/v1/access/status` | 200 | 48 B `{"ok":true,"unlocked":true,"gate_enabled":false}` |
| B244 | GET | `/v1/designer/templates` | 200 | 277.253 B, 204 plantillas, sha256 `0780982e…` |

Verificados en vivo contra el clon con cuerpo válido: B89 → 200/48 B
exactos; B77 → 200/22 B exactos. (Con cuerpo `{}` el clon devuelve 400
de validación en ambos, igual que el reintento de B77 sin `install_id`
del sondeo, que dio 400 `VALIDATION_FAILED`; fuera del alcance de este
bloque, pero coherente.)

### 2d. 200 de salud / otros servicios Dexter (4)

| ID | Método | URL | Status | Cuerpo |
|---|---|---|---|---|
| H01 | GET | `dexter-backend-prod.up.railway.app/health` | 200 | 72 B `{"status":"ok","api_version":"v1","uptime_s":226945,"release":"8effdc3"}` |
| H05 | GET | `dexter.up.railway.app/health` | 200 | 81 B `{"status":"ok","service":"dexter-widgets",…}` |
| H06 | GET | `widgets.up.railway.app/health` | 200 | 81 B, mismo cuerpo widgets |
| H08 | POST | `/v1/access/status` | 200 | 48 B, mismo cuerpo que B89 (sonda duplicada de la misma ruta) |

Públicos de verdad (health checks, sin auth). H05/H06 son otro servicio
(widgets), no el backend.

### 2e. 200 de terceros / infraestructura (8) — no son backend Dexter

| ID | Método | URL | Status | Cuerpo |
|---|---|---|---|---|
| W07a | GET | `dexter.up.railway.app/` | 200 | 497 B HTML (landing mínima) |
| W02 | GET | `www.youtube.com/iframe_api` | 200 | 993 B JS |
| W03a | GET | `www.youtube-nocookie.com/embed/dQw4w9WgXcQ` | 200 | 139.234 B HTML |
| W03b | GET | `i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg` | 200 | 21.011 B JPEG |
| W05 | GET | `open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC` | 200 | 301.878 B HTML |
| T04 | GET | `www.cloudflare.com/cdn-cgi/trace` | 200 | 266 B texto |
| U01a | GET | R2 `prod/latest.yml` | 200 | 357 B, `version: 3.5.3` |
| U03 | GET | R2 `prod/renderer/manifest.json` | 200 | 65.621 B |

### 2f. Categoría "200 con sesión implícita": 0

Ningún 200 del sondeo devuelve datos de usuario autenticado sin sesión.
La categoría pedida queda **vacía por evidencia, no por omisión**:
27 + 1 + 3 + 4 + 8 = 43, resto 0.

## 3. Re-verificación cruzada (todas las observaciones)

### (a) Los 27, fuente por fuente

| Fuente | Resultado para los 27 |
|---|---|
| `resultados.json` (consolidado, 296 filas) | 27/27: status 200, 40 B, sha único `6a18b1b8…` |
| `resultados_backend.json` (primera pasada, 264 filas) | 27/27 con status 200. 25 con cuerpo completo 40 B; **B150 y B176 con status 200 pero cuerpo 0 B** (urllib truncó: B150 `IncompleteRead`, B176 `RemoteDisconnected` / `NO_RESPUESTA`) — completados por curl, no es discrepancia |
| `reprobe_curl.json` (57 re-sondeos curl) | Solo cubre 2 de los 27 (B150, B176): ambos `status_curl_real: 200`, 40 B, sha `6a18b1b8…`, `completo: true`. Los otros 55 re-sondeos dan 200 solo en B01, B77 y B244 (ya clasificados); el resto 401/400/404/500 — **ningún 200 Not-authenticated nuevo** |
| `respuestas/backend/*.body` (ficheros) | 25/27 con `.body` exacto de 40 B byte a byte; B150 y B176 con `.body` vacío (truncado) y `.curl-body` exacto de 40 B |
| `respuestas/` barrido global (todos los grupos) | Barrido de todos los `.status == 200` con `.body` igual al cuerpo exacto: **25 aciertos, todos dentro de los 27** (B150/B176 no aparecen solo porque su `.body` urllib está vacío; sus `.curl-body` confirman). Ningún otro id en ningún grupo |
| `informe-sondeo.md` §2–§3 | Confirma 31 200 de backend = 27 + B01 + B77 + B89 + B244, y lista los mismos 27 ids |

### (b) Ningún otro 200 sin sesión

- 200 de backend en `resultados.json`: exactamente 31 = S27 (27) + B01 +
  B77 + B89 + B244. Resto 0.
- 200 fuera del backend: 12 (H01, H05, H06, H08, W07a, W02, W03a, W03b,
  W05, T04, U01a, U03), todos clasificados en §2d–§2e. Resto 0.
- Total 43/43 clasificados.

### (c) Ninguno de los 27 devuelve otra cosa en ninguna observación

- En todas las fuentes anteriores, cada uno de los 27 aparece **solo** como
  200 + cuerpo exacto de 40 B. No hay ninguna observación de ninguno de
  los 27 con otro status ni otro cuerpo (salvo los dos `.body` urllib
  vacíos de B150/B176, que son fallo de lectura del cliente de sondeo,
  no respuesta del servidor: su `.status` urllib ya era 200 en B150 y
  `NO_RESPUESTA` en B176, y curl confirma 200/40 B en ambos).
- Dato de contexto que refuerza que la rareza es **solo el status**:
  109 endpoints devuelven **401 con el cuerpo byte-idéntico de 40 B**
  (mismo sha `6a18b1b8…`); otros 40 devuelven 401 con
  `{"ok":false,"error":"NOT_AUTHENTICATED","message":"NOT_AUTHENTICATED"}`
  (70 B) y 8 con `UNAUTHORIZED`. El cuerpo `Not authenticated` no
  distingue nada: solo el status 200 frente a 401 separa a los 27.

## 4. Prueba en vivo contra el clon (2026-12-06)

Servidor real `server.py` en `127.0.0.1:18099`, BD temporal
`/tmp/dexter-v7-s200-test.db` (borrada al final), PID guardado en
`/tmp/dexter-v7-s200.pid`, parado al final, puerto 18099 confirmado libre
y sin restos en `/tmp`.

- **S200: 27/27** — cada endpoint con su método y ruta reales
  (`{id}` → `test-id-0001`; B145 con `?unread=false&limit=1`) devuelve
  **200 y el cuerpo exacto de 40 B**.
- Controles: B01 → 200/24 B `{"ok":false,"user":null}` ✓; B89 (con
  `device_id`) → 200/48 B exactos ✓; B77 (con cuerpo real) → 200/22 B
  exactos ✓; B146 → 500 `INTERNAL_ERROR` ✓; B02 (tabla 401, modo dev) →
  201 genérico reconstruido ✓ (divergencia deliberada del modo dev,
  fuera de este bloque).
- `server.py` no editado; v1–v6 y captura-total intactos (ZIP v6 md5
  `1473e631…` re-verificado).

## 5. Parche propuesto

**Ninguno.** No hay endpoint de más, de menos, ni con cuerpo distinto.
No se adjunta diff porque no hay nada que cambiar en `server.py`.

## 6. Límites y NO VERIFICADO (para el coordinador, no bloquean el cierre)

1. **Una sola ventana de observación por endpoint.** Cada uno de los 27
   se observó una vez en el sondeo principal (2026-12-05/06); solo B150
   y B176 tienen segunda observación (re-sondeo curl). No hay evidencia
   de estabilidad temporal (p. ej. si el status 200 depende de hora,
   despliegue o flag del backend). Un re-sondeo futuro podría confirmar
   que siguen en 200.
2. **Comportamiento CON sesión: NO VERIFICADO.** El sondeo es sin
   sesión. Con sesión válida estos 27 presumably devuelven datos reales,
   pero no existe ninguna observación con sesión en el material. La rama
   `S200_NO_AUTH` del clon es **incondicional**: devuelve 200
   `Not authenticated` incluso con JWT válido en modo `STRICT_AUTH=1`
   (el chequeo estricto los deja pasar porque no están en la tabla 401,
   y la rama S200 responde igual). Eso es coherente con lo observado
   sin sesión, pero es una divergencia **potencial** con sesión que hoy
   no se puede verificar ni parchar sin inventar: queda anotada para
   cuando exista una observación con sesión (bloque 5 de ENTRADA-v7,
   login Clerk con la cuenta de javier).
3. **B264 duplicado en `resultados.json`.** Dos filas con id B264 (sonda
   TCP local OBS: `TCP_RECHAZADO` y `None`/`ConnectionRefusedError`).
   No es backend ni afecta a este bloque; se anota por limpieza del
   consolidado.
4. **B77 depende del cuerpo.** El 200 `stored:0` se observó con cuerpo
   real; un reintento sin `install_id` dio 400. No afecta a S200 (B77
   no pertenece al conjunto), pero confirma que "200 sin sesión" no
   significa "200 con cualquier cuerpo".
