# S200_NO_AUTH — re-sondeo v9: estabilidad temporal (bloque 2 de ENTRADA-v9)

Fecha: 2026-12-06. Trabajador: bloque 2 (re-sondeo S200_NO_AUTH).
Base leída antes de tocar nada: `informe-v8.md` entero, `informe-v7.md`
(bloque 2), `s200-no-auth-v7.md` (matriz completa de los 27),
`ENTRADA-v9.md`, `server.py` líneas 211–226 (`S200_NO_AUTH`, 27 ids),
`../dexter-forense/captura-total/sondeo-backend/resultados.json` e
`informe-sondeo.md` (cuerpos/métodos exactos del sondeo original).

## Veredicto: ESTABLE — bloque CERRADO, sin parche

- **27/27 S200 siguen en 200 + cuerpo exacto de 40 B**
  `{"ok":false,"error":"Not authenticated"}`,
  sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`,
  byte a byte idénticos al sondeo del 2026-12-05/06.
- **4/4 controles también idénticos**: B01 200/24 B, B89 200/48 B,
  B77 200/22 B, B146 500/37 B `INTERNAL_ERROR`.
- **Cero cambios** de status, bytes o cuerpo en los 31 sondeados.
- **Parche propuesto: NINGUNO.** No hay discrepancia que corregir en
  `server.py` (no editado; tampoco ningún otro archivo compartido).

## 1. Método (reproduce el sondeo original, sin Bearer)

- Destino: `https://dexter-backend-prod.up.railway.app`, sin Bearer,
  **1 req/s** (31 peticiones, 2026-12-06 11:30:34–11:31:20 UTC, ~47 s
  en total), sin ráfagas, sin `Origin`.
- Cabeceras de cliente Dexter/3.5.3 idénticas al sondeo original:
  `X-API-Key` fallback (extraída de `main.js` solo a memoria, nunca
  impresa ni escrita), `X-Client-Timezone: Europe/Madrid`,
  `X-Client-Type: desktop`, `X-Client-Platform: linux`,
  `X-Client-Version: 3.5.3`, `Accept: application/json`,
  `User-Agent: Dexter/3.5.3 (Electron 30.5.1; Linux x86_64)`.
- Cuerpos/métodos/rutas exactos del contrato v8, reutilizando
  `get_api_key` / `build_body` / `substitute` de
  `../dexter-forense/captura-total/sondeo-backend/sondeo.py`:
  `{id}` → `test-id-0001`; B145 con `?unread=false&limit=1`;
  B13/B38/B153/B154/B219 con `{}` (formato JSON sin campos visibles);
  B93/B94/B176/B77/B89 con cuerpos dummy del sondeo (B89 con
  `device_id` local de 32 hex generado para esta pasada, como en el
  original; B77 con cuerpo real; B146 con `{}`).
- Transporte: **curl para los 31** (`--max-time 15`, `-D` cabeceras,
  `-o` cuerpo), no urllib: en el sondeo original urllib truncó
  B150/B176 (`IncompleteRead`/`RemoteDisconnected`) y hubo que
  corregir con curl; con curl las 31 respuestas salieron completas
  al primer intento (bytes == `Content-Length` en 31/31).
- Reintentos: **0** (ninguno necesario; las 31 con `intentos=1`).
- Todo en primer plano de `muse.exec`; nada en `/tmp` como copia
  única; sin secretos impresos en ningún fichero ni salida.

## 2. Tabla completa: antes (sondeo 2026-12-05/06) vs ahora (re-sondeo v9)

Cuerpo "antes" y "ahora" para los 27 S200: en ambos casos
`{"ok":false,"error":"Not authenticated"}`, 40 B,
sha256 `6a18b1b897759a4df3c5fceb7005bffc8ebdebb8c9cddc0c6d5ce90d60581bfe`
(abreviado `6a18b1b8…` en la tabla). Hora UTC de cada observación v9.

| ID | Método | Ruta | Antes (2026-12-05/06) | Ahora (v9, UTC) | Veredicto |
|---|---|---|---|---|---|
| B07 | GET | `/v1/integrations` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:34Z | IGUAL |
| B08 | GET | `/v1/integrations/settings` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:36Z | IGUAL |
| B12 | GET | `/v1/gmail/drafts/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:37Z | IGUAL |
| B13 | PATCH | `/v1/gmail/drafts/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:39Z | IGUAL |
| B14 | POST | `/v1/gmail/drafts/test-id-0001/send` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:40Z | IGUAL |
| B15 | POST | `/v1/gmail/drafts/test-id-0001/discard` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:42Z | IGUAL |
| B37 | GET | `/v1/moderation/config` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:43Z | IGUAL |
| B38 | PATCH | `/v1/moderation/config` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:45Z | IGUAL |
| B39 | GET | `/v1/moderation/blacklist` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:47Z | IGUAL |
| B42 | DELETE | `/v1/moderation/blacklist/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:48Z | IGUAL |
| B43 | GET | `/v1/moderation/ai-rules` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:50Z | IGUAL |
| B46 | DELETE | `/v1/moderation/ai-rules/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:51Z | IGUAL |
| B93 | POST | `/v1/execute/music/resolve` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:53Z | IGUAL |
| B94 | POST | `/v1/execute/report` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:55Z | IGUAL |
| B142 | GET | `/v1/reminders` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:56Z | IGUAL |
| B144 | DELETE | `/v1/reminders/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:58Z | IGUAL |
| B145 | GET | `/v1/notifications?unread=false&limit=1` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:30:59Z | IGUAL |
| B150 | GET | `/v1/notifications/preferences` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:00Z | IGUAL |
| B152 | GET | `/v1/timers/all` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:02Z | IGUAL |
| B153 | POST | `/v1/timers/create` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:04Z | IGUAL |
| B154 | PATCH | `/v1/timers/update/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:05Z | IGUAL |
| B155 | DELETE | `/v1/timers/delete/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:06Z | IGUAL |
| B176 | POST | `/v1/diagnostics/upload` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:08Z | IGUAL |
| B217 | GET | `/v1/commands` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:09Z | IGUAL |
| B219 | PATCH | `/v1/commands/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:11Z | IGUAL |
| B220 | DELETE | `/v1/commands/test-id-0001` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:12Z | IGUAL |
| B221 | GET | `/v1/commands/placeholders` | 200 / 40 B / `6a18b1b8…` | 200 / 40 B / `6a18b1b8…` — 11:31:14Z | IGUAL |

### Controles

| ID | Método | Ruta | Antes | Ahora (v9, UTC) | Veredicto |
|---|---|---|---|---|---|
| B01 | GET | `/v1/me` | 200 / 24 B / `eb034864648164f4a05d69bed942929a286d53ade212ed08c3ee4f72f9779f14` `{"ok":false,"user":null}` | 200 / 24 B / mismo sha — 11:31:15Z | IGUAL |
| B89 | POST | `/v1/access/status` | 200 / 48 B / `a57ba66fba356b52f5d36fb6fa56ca48c3a74c8d1ade8acdd9b389139661ac44` `{"ok":true,"unlocked":true,"gate_enabled":false}` | 200 / 48 B / mismo sha — 11:31:17Z | IGUAL |
| B77 | POST | `/v1/desktop/ui-updates` | 200 / 22 B / `9ce05e9f5b92b3780e833f37c337bb9f99774dbad16d273d919fff9bf0daccb2` `{"ok":true,"stored":0}` | 200 / 22 B / mismo sha — 11:31:18Z | IGUAL |
| B146 | POST | `/v1/notifications/test-id-0001/read` | 500 / 37 B / `8838c910e5c44700d35510c2302e89b2063972d39e679aac4bca2a1de3e26a49` `{"ok":false,"error":"INTERNAL_ERROR"}` | 500 / 37 B / mismo sha — 11:31:20Z | IGUAL |

## 3. Evidencia guardada (respuestas crudas)

`~/workspace/dexter-clon/s200-resondeo-v9-respuestas/` — 31 endpoints ×
3 ficheros (`.body`, `.headers`, `.meta`) + resumen consolidado
`s200-resondeo-v9-resultados.json` (31 entradas: id, método, url, fecha
y hora UTC, intentos, status, bytes, `content_length`, completo, ms,
sha256, resumen, cuerpo enviado) + script reproducible
`resondeo-v9.py` (reutiliza `sondeo.py`; la clave fallback no aparece
en ningún fichero). 31/31 completas (`bytes == Content-Length`),
31/31 con un solo intento, 0 reintentos, 0 errores de transporte.

## 4. Incidencia metodológica: el status de B146 y el proxy CONNECT (sin efecto en el veredicto)

- La primera versión del script tomaba el status con
  `re.search(r"HTTP/\S+ (\d+)", headers)` (primera línea). El fichero
  `-D` de curl trae **dos** líneas de status: la primera es el proxy
  CONNECT (`HTTP/1.1 200 Connection Established`) y la segunda es la
  respuesta real del backend. Con ese parser B146 salía "200" cuando
  su respuesta real es `HTTP/1.1 500 Internal Server Error` (cuerpo
  37 B, sha `8838c910…`, idéntico al sondeo original).
- Detectado al revisar el `.headers` de B146 antes de redactar:
  corregido el parser a **última línea HTTP** y re-derivados los 31
  status desde los `.headers` ya guardados (sin nuevas peticiones;
  la corrección queda anotada en el `.meta` y en el JSON de B146).
  Tras la corrección: los otros 30 no cambian (su línea real también
  es 200) y B146 queda en 500, igual que en `resultados.json`.
- **Aviso al coordinador**: el mismo bug de "primera línea" existe en
  `../dexter-forense/captura-total/sondeo-backend/reprobe_curl.py`
  (línea del `re.search`): su `reprobe_curl.json` registra B146 con
  `status_curl: 200`, pero su propio `.curl-headers` muestra
  `500 Internal Server Error` y `resultados.json` ya lo tenía bien
  (500, vía status urllib). B150/B176 no están afectados: sus
  `.curl-headers` originales muestran `200 OK` como línea real
  (la línea proxy también es 200). Ningún trabajador futuro debería
  reutilizar ese parser sin la corrección; este informe no modifica
  `reprobe_curl.py` ni `reprobe_curl.json` (fuera de mi alcance: solo
  escribo mi informe y mis respuestas).

## 5. Parche propuesto

**Ninguno.** Los 27 S200 y los 4 controles son byte-idénticos a la
ventana del 2026-12-05/06. No se adjunta diff: no hay nada que cambiar
en `server.py`.

## 6. Límites y NO VERIFICADO (no bloquean el cierre)

1. **Dos ventanas de observación, no vigilancia continua.** Este
   re-sondeo añade una segunda ventana (2026-12-06 11:30–11:31 UTC)
   a la del sondeo (2026-12-05/06); B150/B176 tienen además su
   re-sondeo curl del sondeo original. Sigue sin haber evidencia de
   estabilidad a largo plazo (despliegues o flags futuros del
   backend podrían cambiar el status 200); un re-sondeo posterior
   seguiría siendo la única forma de detectarlo.
2. **Comportamiento CON sesión: NO VERIFICADO** (igual que en v7 §6.2).
   Todo lo anterior es sin sesión. La rama `S200_NO_AUTH` del clon
   es incondicional y devolvería 200 `Not authenticated` incluso con
   JWT válido en `STRICT_AUTH=1`; sin una observación con sesión no
   se puede verificar ni parchar. Sigue pendiente del login Clerk
   con la cuenta de javier (bloque 4 de ENTRADA-v9).
3. **Cabeceras no comparadas exhaustivamente.** Solo se comparan
   status/bytes/cuerpo (el alcance del bloque). Incidentalmente, las
   cabeceras v9 siguen trayendo `x-ratelimit-limit: 600` (p. ej. B146:
   `limit: 600 / remaining: 598 / reset: 32`), coherente con v8, pero
   no se hizo comparación sistemática de cabeceras.
4. **B264 duplicado en `resultados.json`** (anotado en v7 §6.3):
   sigue sin afectar a este bloque; no se toca el consolidado.

## 7. Integridad

- `server.py` no editado (md5 al cierre:
  `1ce6217fb4d6ce2e378ac34857b1316d`); ningún archivo de v1–v8 ni de
  captura-total modificado. Archivos nuevos de este bloque, solo:
  `s200-resondeo-v9.md` (este informe) y
  `s200-resondeo-v9-respuestas/` (95 ficheros: 93 de respuestas +
  `s200-resondeo-v9-resultados.json` + `resondeo-v9.py`).
