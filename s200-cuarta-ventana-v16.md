# S200_NO_AUTH — cuarta ventana de observación v16 (bloque 2 de ENTRADA-v16)

Fecha: 2026-12-06. Trabajador: bloque 2 (cuarta ventana S200).
Base leída antes de tocar nada: `informe-v15.md` entero, `ENTRADA-v16.md`
(bloque 2), `s200-tercera-ventana-v14.md` (método de la tercera ventana).

## Veredicto: ESTABLE — bloque CERRADO, sin parche

- **27/27 S200 siguen en 200 + cuerpo exacto de 40 B**
  `{"ok":false,"error":"Not authenticated"}`,
  sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`,
  byte a byte idénticos al sondeo del 2026-12-05/06, a la segunda
  ventana v9 (2026-12-06 11:30–11:31 UTC) y a la tercera ventana v14
  (2026-12-06 12:36–12:37 UTC).
- **4/4 controles también idénticos**: B01 200/24 B, B89 200/48 B,
  B77 200/22 B, B146 500/37 B `INTERNAL_ERROR`.
- **Cero cambios** de status, bytes o cuerpo en los 31 sondeados
  respecto a v14 (comparación campo a campo status/bytes/sha256:
  0 diferencias; verificación independiente en §4).
- **Parche propuesto: NINGUNO.** No hay discrepancia que corregir en
  `server.py` (no editado; tampoco ningún otro archivo compartido).

La estabilidad temporal gana una cuarta ventana: sondeo original
(2026-12-05/06) → v9 (2026-12-06 11:30 UTC) → v14 (2026-12-06
12:36 UTC) → v16 (2026-12-06 12:59–13:00 UTC), 27/27 en las cuatro.

## 1. Método (reproduce v9/v14 exactamente, sin Bearer)

- Destino: `https://dexter-backend-prod.up.railway.app`, sin Bearer,
  **1 req/s** (31 peticiones, 2026-12-06 12:59:38–13:00:43 UTC, ~65 s
  en total), sin ráfagas, sin `Origin`.
- Cabeceras de cliente Dexter/3.5.3 idénticas a v9/v14 y al sondeo
  original: `X-API-Key` fallback (extraída de `main.js` solo a
  memoria, nunca impresa ni escrita), `X-Client-Timezone:
  Europe/Madrid`, `X-Client-Type: desktop`, `X-Client-Platform:
  linux`, `X-Client-Version: 3.5.3`, `Accept: application/json`,
  `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`.
- Cuerpos/métodos/rutas exactos del contrato v8, reutilizando
  `get_api_key` / `build_body` / `substitute` de
  `../dexter-forense/captura-total/sondeo-backend/sondeo.py`:
  `{id}` → `test-id-0001`; B145 con `?unread=false&limit=1`;
  B13/B38/B153/B154/B219 con `{}`; B93/B94/B176/B77/B89 con cuerpos
  dummy del sondeo (B89 con `device_id` local de 32 hex generado para
  esta pasada, como en el original; B77 con cuerpo real; B146 con `{}`).
- Transporte: **curl para los 31** (`--max-time 15`, `-D` cabeceras,
  `-o` cuerpo), como v9/v14.
- Parser del status: **ÚLTIMA línea HTTP** del fichero `-D`
  (`re.findall`, `lines[-1]`), como v9 corregido y como propone
  `reprobe-auditoria-v10.md` §6.3 — nunca la primera (proxy CONNECT,
  siempre 200). Verificado en §4: 31/31 coinciden con la última
  línea de su `.headers`; los 31 `.headers` traen las dos líneas.
- Reintentos: **0** (orden de la tarea v16; diferencia deliberada
  con v14, cuyo script tenía un reintento condicional si curl
  fallaba o la respuesta se truncaba — aquí eliminado: lo que llega
  en el primer intento es lo que se registra). Ninguno fue
  necesario: 31/31 con `intentos=1`, `curl_rc=0`, completas.
- Todo en primer plano de `muse.exec`; nada en `/tmp` como copia
  única; sin secretos impresos en ningún fichero ni salida.

## 2. Tabla completa: v14 vs ahora (cuarta ventana v16)

Cuerpo "v14" y "ahora" para los 27 S200: en ambos casos
`{"ok":false,"error":"Not authenticated"}`, 40 B,
sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`
(abreviado `6a18b1b8…` en la tabla). Hora UTC de cada observación v16.

| ID | Método | Ruta | v14 (12:36–12:37Z) | Ahora (v16, UTC) | Veredicto |
|---|---|---|---|---|---|
| B07 | GET | `/v1/integrations` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:38Z | IGUAL |
| B08 | GET | `/v1/integrations/settings` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:40Z | IGUAL |
| B12 | GET | `/v1/gmail/drafts/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:42Z | IGUAL |
| B13 | PATCH | `/v1/gmail/drafts/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:43Z | IGUAL |
| B14 | POST | `/v1/gmail/drafts/test-id-0001/send` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:45Z | IGUAL |
| B15 | POST | `/v1/gmail/drafts/test-id-0001/discard` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:46Z | IGUAL |
| B37 | GET | `/v1/moderation/config` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:48Z | IGUAL |
| B38 | PATCH | `/v1/moderation/config` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:50Z | IGUAL |
| B39 | GET | `/v1/moderation/blacklist` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:51Z | IGUAL |
| B42 | DELETE | `/v1/moderation/blacklist/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:53Z | IGUAL |
| B43 | GET | `/v1/moderation/ai-rules` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:54Z | IGUAL |
| B46 | DELETE | `/v1/moderation/ai-rules/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:56Z | IGUAL |
| B93 | POST | `/v1/execute/music/resolve` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:57Z | IGUAL |
| B94 | POST | `/v1/execute/report` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 12:59:59Z | IGUAL |
| B142 | GET | `/v1/reminders` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:01Z | IGUAL |
| B144 | DELETE | `/v1/reminders/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:02Z | IGUAL |
| B145 | GET | `/v1/notifications?unread=false&limit=1` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:04Z | IGUAL |
| B150 | GET | `/v1/notifications/preferences` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:05Z | IGUAL |
| B152 | GET | `/v1/timers/all` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:13Z | IGUAL |
| B153 | POST | `/v1/timers/create` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:25Z | IGUAL |
| B154 | PATCH | `/v1/timers/update/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:27Z | IGUAL |
| B155 | DELETE | `/v1/timers/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:29Z | IGUAL |
| B176 | POST | `/v1/diagnostics/upload` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:31Z | IGUAL |
| B217 | GET | `/v1/commands` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:32Z | IGUAL |
| B219 | PATCH | `/v1/commands/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:34Z | IGUAL |
| B220 | DELETE | `/v1/commands/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:36Z | IGUAL |
| B221 | GET | `/v1/commands/placeholders` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 13:00:37Z | IGUAL |

### Controles

| ID | Método | Ruta | v14 | Ahora (v16, UTC) | Veredicto |
|---|---|---|---|---|---|
| B01 | GET | `/v1/me` | 200 / 24 B / `eb034864…` `{"ok":false,"user":null}` | 200 / 24 B / mismo sha — 13:00:39Z | IGUAL |
| B89 | POST | `/v1/access/status` | 200 / 48 B / `a57ba66f…` `{"ok":true,"unlocked":true,"gate_enabled":false}` | 200 / 48 B / mismo sha — 13:00:40Z | IGUAL |
| B77 | POST | `/v1/desktop/ui-updates` | 200 / 22 B / `9ce05e9f…` `{"ok":true,"stored":0}` | 200 / 22 B / mismo sha — 13:00:42Z | IGUAL |
| B146 | POST | `/v1/notifications/test-id-0001/read` | 500 / 37 B / `8838c910…` `{"ok":false,"error":"INTERNAL_ERROR"}` | 500 / 37 B / mismo sha — 13:00:43Z | IGUAL |

## 3. Evidencia guardada (respuestas crudas)

`~/workspace/dexter-clon/s200-cuarta-ventana-v16/` — 31 endpoints ×
3 ficheros (`.body`, `.headers`, `.meta`) + resumen consolidado
`s200-cuarta-ventana-v16-resultados.json` (31 entradas: id, método,
url, fecha y hora UTC, intentos, status, bytes, `content_length`,
completo, ms, sha256, resumen, cuerpo enviado) + script reproducible
`resondeo-v16.py` (copia de `resondeo-v14.py` con solo el nombre del
JSON de salida cambiado y el reintento condicional eliminado por la
orden de 0 reintentos; la clave fallback no aparece en ningún
fichero). 31/31 completas (`bytes == Content-Length`), 31/31 con un
solo intento, 0 reintentos, 0 errores de transporte. Total: 95 ficheros.

Latencias observadas: mediana 612 ms, mín. 419 ms, máx. 11.513 ms
(B152) y 6.561 ms (B150) — ambas lentas pero dentro del `--max-time
15` y con cuerpo completo; B150/B152 ya eran los lentos del sondeo
original (riesgo de truncado que motivó usar curl).

## 4. Verificación independiente (post-sondeo, sin nuevas peticiones)

- Comparación campo a campo contra
  `s200-tercera-ventana-v14/s200-tercera-ventana-v14-resultados.json`:
  status, bytes y sha256 de los 31 endpoints — **0 diferencias**.
- Re-derivación del status desde los 31 ficheros `.headers`
  guardados (última línea `HTTP/x.y NNN`): **31/31 coinciden** con
  el status registrado en el JSON y en los `.meta`; 0 discrepancias
  de parser. Los 31 `.headers` traen las dos líneas HTTP (proxy
  CONNECT + respuesta real).
- Re-derivación del sha256 desde los 31 ficheros `.body`: **31/31
  coinciden** con el sha registrado. `bytes == len(.body)` en 31/31.
- B146, caso testigo del bug: su `.headers` trae las dos líneas —
  `HTTP/1.1 200 Connection Established` (proxy CONNECT) y
  `HTTP/1.1 500 Internal Server Error` (respuesta real) — y el
  status registrado es **500**, el real. Con el parser de primera
  línea habría salido 200, como en v9 antes de la corrección.
- `server.py` no editado: md5 al cierre
  `f73f9fb49934fa6a0d972e8b5a6b2048` (= v14/v15).
- Dato incidental, no comparado sistemáticamente: las cabeceras v16
  siguen trayendo `x-ratelimit-limit: 600` (p. ej. B146:
  `limit: 600 / remaining: 599 / reset: 60`), coherente con v8/v9/v14.

## 5. Parche propuesto

**Ninguno.** Los 27 S200 y los 4 controles son byte-idénticos a v14
y al sondeo original. No se adjunta diff: no hay nada que cambiar en
`server.py`.

## 6. Límites y NO VERIFICADO (no bloquean el cierre)

1. **Cuatro ventanas de observación, no vigilancia continua.** Este
   re-sondeo añade una cuarta ventana (2026-12-06 12:59–13:00 UTC)
   a la del sondeo (2026-12-05/06), a v9 (2026-12-06 11:30–11:31
   UTC) y a v14 (2026-12-06 12:36–12:37 UTC); B150/B176 tienen
   además su re-sondeo curl del sondeo original. Sigue sin haber
   evidencia de estabilidad a largo plazo (despliegues o flags
   futuros del backend podrían cambiar el status 200); un re-sondeo
   posterior seguiría siendo la única forma de detectarlo.
2. **Comportamiento CON sesión: NO VERIFICADO** (igual que en v7 §6.2,
   v9 §6.2 y v14 §6). Todo lo anterior es sin sesión. La rama
   `S200_NO_AUTH` del clon es incondicional y devolvería 200
   `Not authenticated` incluso con JWT válido en `STRICT_AUTH=1`;
   sin una observación con sesión no se puede verificar ni parchar.
   Sigue pendiente del login Clerk con la cuenta de javier.
3. **Cabeceras no comparadas exhaustivamente.** Solo se comparan
   status/bytes/cuerpo (el alcance del bloque). Ver §4, último punto,
   para el único dato incidental de cabeceras.
4. **B264 duplicado en `resultados.json`** (anotado en v7 §6.3):
   sigue sin afectar a este bloque; no se toca el consolidado.
5. **Latencias B150/B152** (6,5 s y 11,5 s en esta ventana): solo
   latencia, no truncado; con `--max-time 15` el margen es estrecho
   para B152. En una ventana futura, si B152 supera 15 s, el fallo
   sería de transporte (no de contenido) y habría que registrarlo
   tal cual por la regla de 0 reintentos.

## 7. Integridad

- `server.py` no editado (md5 al cierre:
  `f73f9fb49934fa6a0d972e8b5a6b2048`); ningún archivo de v1–v15 ni de
  captura-total modificado. Archivos nuevos de este bloque, solo:
  `s200-cuarta-ventana-v16.md` (este informe) y
  `s200-cuarta-ventana-v16/` (95 ficheros: 93 de respuestas +
  `s200-cuarta-ventana-v16-resultados.json` + `resondeo-v16.py`).
  Sin secretos en ningún fichero nuevo (0 menciones de la clave
  fallback en el JSON de resultados; la clave solo vivió en memoria
  durante la ejecución).
