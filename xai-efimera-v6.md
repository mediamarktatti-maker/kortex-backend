# xAI efímera — B109 (`POST /v1/realtime/client-secret`) — clon Dexter v6, bloque 2

Fecha: 2026-12-06. Trabajador: bloque 2 (efímera xAI, B109).
Estado previo: v3/v5 devolvían **501 `xai_ephemeral_no_verificado`** porque "no se
conoce ningún endpoint público que emita claves efímeras xAI para realtime"
(`server.py:1581-1596`, `realtime/README-realtime.md §7`).
**Esa premisa era falsa: el endpoint público SÍ existe y está documentado por xAI.**
Este documento lo verifica, documenta el flujo y propone el parche exacto
(sin aplicar: no se tocó `server.py`, `realtime.py`, v1–v5 ni captura-total).

## 1. Veredicto

- **SÍ existe endpoint público xAI para emitir efímeras realtime:**
  `POST https://api.x.ai/v1/realtime/client_secrets` (plural, con guion bajo).
- **B109 queda DESBLOQUEABLE** en v6 con `XAI_API_KEY` por entorno (clave de
  cuenta de javier, nunca devuelta al cliente: solo se usa servidor-a-servidor
  para acuñar la efímera, que es lo que el cliente recibe).
- **NO VERIFICADO en vivo:** no hay `XAI_API_KEY` en esta VM y no se hizo
  ninguna llamada real a `api.x.ai` (ni HTTP ni WSS). El parche propuesto
  necesita una `XAI_API_KEY` válida de javier para la verificación en vivo.
- La `XAI_API_KEY` de cuenta **NO debe devolverse como si fuera efímera**
  (regla vigente, se mantiene): la efímera es el `value` que devuelve
  `client_secrets`, con caducidad corta.

## 2. Flujo xAI actual (lo que ya se sabía, confirmado)

| Pieza | Valor | Fuente |
|---|---|---|
| WS realtime | `wss://api.x.ai/v1/realtime?model=grok-voice-latest` (+ `&conversation_id=` opcional) | renderer `index-DPvWmDWj.js:114989-114993`, README-realtime §2 |
| Modelo / voz | `grok-voice-latest` (alias de `grok-voice-3.0` según docs xAI 2026-12-06), voz `perseus` (fallback `rex`), transcripción `grok-transcribe` | renderer `index:110913-110914`; docs oficiales speech-to-speech |
| Auth WS (navegador) | subprotocolo `xai-client-secret.<efímera>`, sin cabecera `Authorization` | renderer `index:114997` |
| Auth WS (servidor) | cabecera `Authorization: Bearer <XAI_API_KEY>` | docs oficiales speech-to-speech |
| Quién emite la efímera | el backend Dexter, vía B109; el cliente **nunca** llama a xAI directamente para esto | renderer `index:114943` (ver §3) |
| B109 (cliente → backend Dexter) | `POST /realtime/client-secret` (+ `?purpose=read_aloud` para lectura en voz alta), sin cuerpo; headers `X-API-Key` (clave embebida, valor no reproducido), `X-Client-Timezone`, `Authorization: Bearer <token Clerk>` si hay sesión, `credentials: include` | contrato v8 `contrato.json` B109; `_work_fetch.json:552` |
| Respuesta B109 que lee el cliente | `client_secret` **o** `value` (lee uno u otro); sin ellos → `missing client_secret from backend` | `_work_fetch.json:552`; `endpoints.json` B109 |
| Error B109 | **402** → `plan_limit`: bloquea conexión, `blockedByPlan`, y si era `read_aloud`, veto de 10 min (`readAloudRefusedUntil = Date.now() + 10*60*1000`); otro !ok → `token fetch failed: <status>` + log `CLIENT_SECRET_BAD_RESPONSE {status, hasJson, raw≤200}` | renderer `index:114963-114982` |
| Transporte | worker aislado `realtime-transport-worker.js` vía IPC `window.realtimeTransport`; fallback WS directo del renderer; el main valida que la URL sea exactamente `wss://api.x.ai/v1/realtime` (host `api.x.ai`, puerto 443 o vacío) y que el único subprotocolo empiece por `xai-client-secret.` | `main.js:68686-68697` (validador `Dxe`) |

## 3. Cómo el cliente obtiene la efímera (búsqueda en el JS del cliente)

- **Renderer** (`src-renderer/assets/index-DPvWmDWj.js`, 3 ocurrencias de
  `client-secret`): en `connect()` hace `fetch(tn('/realtime/client-secret' +
  (read_aloud ? '?purpose=read_aloud' : '')), {method:'POST', headers:
  {...Vn(), ...(token Clerk ? {Authorization: Bearer ...} : {})},
  credentials:'include'})` contra el **backend Dexter** (base
  `https://dexter-backend-prod.up.railway.app/v1`). No hay ninguna URL
  `api.x.ai` en el renderer salvo el WSS `wss://api.x.ai/v1/realtime`.
- **Main** (`src-main/main.js`): `api.x.ai` aparece **una sola vez**
  (`main.js:68686`), en el validador del transporte aislado (solo comprueba
  host/path del WSS, no emite tokens). No hay llamada HTTP a xAI en main.
- Conclusión: el backend real acuña la efímera servidor-a-servidor con su
  propia `XAI_API_KEY` — exactamente el patrón que documenta xAI (§4). El
  cliente no contiene ninguna URL de acuñación xAI porque no le toca.

## 4. El endpoint público (verificado contra docs oficiales de xAI)

### 4.1 Fuente primaria — docs.x.ai (oficial)

- URL de la página: `https://docs.x.ai/developers/model-capabilities/audio/ephemeral-tokens`
  (título "Ephemeral tokens | SpaceXSI Docs", last updated **2026-11-23**;
  página releída 2026-12-06 10:55 UTC, texto íntegro verificado).
- Texto literal relevante: "Your **server** requests an ephemeral token from
  SpaceXSI using your API key" / "Never expose your API key in client-side
  code."
- **Endpoint:** `POST https://api.x.ai/v1/realtime/client_secrets`
- **Request (ejemplo oficial, curl):**

```http
POST https://api.x.ai/v1/realtime/client_secrets
Content-Type: application/json
Authorization: Bearer $XAI_API_KEY

{"expires_after": {"seconds": 300}}
```

- **Nota oficial:** "Does not support `session` or `expires_after.anchor`
  fields" — **no enviar `session` ni `anchor`**.
- La página oficial **no documenta el cuerpo de la respuesta** (no hay
  ejemplo de respuesta en esa página). La forma de la respuesta se toma de
  fuentes secundarias con verificación en vivo (§4.2), marcadas como tales.

### 4.2 Forma de la respuesta (fuentes secundarias, verificación en vivo ajena)

Tres fuentes independientes coinciden en `{value, expires_at}`:

| Fuente | Afirmación | Verificación que declara |
|---|---|---|
| `git.spboucher.ai/doc-api` — `docs/xai/voice.md` | `POST /v1/realtime/client_secrets {expires_after:{seconds ≤ 3600, default 600}, session?:{model, reasoning:{effort}}}` → `{value, expires_at}` (value 111 caracteres, prefijo `xai-realtime`); endpoint marcado `LIVE_VERIFIED` | "Last verified: 2026-09-18 (raw `tmp-live/.../realtime-client-secrets*.json`)" |
| `chatoverflow.dev` — field note Grok Voice realtime | "Ephemeral token: `POST /v1/realtime/client_secrets` with `{"expires_after":{"seconds":N}}` returns `{value, expires_at}`. Pass it as subprotocol `xai-client-secret.<value>`" | "Checked live on 2026-11-14 against `wss://api.x.ai/v1/realtime?model=grok-voice-latest`" |
| `apimodels.app/docs/grok-voice` (gateway, **no** xAI directo) | `POST .../v1/realtime/client_secrets -d '{"expires_after": {"seconds": 60}}'` → `{ "value": "<token>", "expires_at": 1792130400 }`; "Token lifetime, 10 to 600 seconds, default 60" | Pasarela propia; sus límites (10–600 s, defecto 60) son **de la pasarela, no de xAI** — no usarlos para xAI directo |

**Discrepancias NO VERIFICADAS (no resolver sin llamada real):**

- `expires_after.seconds`: oficial solo ejemplifica 300. SPB dice ≤ 3600,
  defecto 600; la pasarela apimodels dice 10–600, defecto 60. El parche usa
  **300 explícitos** (ejemplo oficial) y no depende del defecto.
- `session` en el body: SPB lo lista como opcional; la doc oficial dice
  explícitamente que **no** está soportado. El parche **no lo envía**
  (manda la oficial).
- `expires_at`: entero Unix (segundos) según apimodels; SPB no da tipo.
  El parche lo reenvía tal cual sin interpretarlo, solo lo expone.
- Prefijo/longitud del `value` (`xai-realtime`, 111 chars): solo SPB;
  NO VERIFICADO. El parche no valida prefijo ni longitud.

### 4.3 Confirmación cruzada (búsqueda web 2026-12-06)

- `didierphmartin.com/articles/grok-websocket-guide.html`: mismo endpoint
  `POST https://api.x.ai/v1/realtime/client_secrets`, efímera con
  subprotocolo `xai-client-secret.`, expiración por defecto 300 s.
- `spybara.com` (espejo del historial de docs xAI, 2026-10-29/30): mismo
  endpoint y mismo curl con `expires_after.seconds = 300`, misma nota de
  no-soporte de `session`/`anchor`.
- `pydantic.dev/docs/ai/api/realtime/xai/`, `mastra.ai/integrations/voice/xai`:
  confirman `wss://api.x.ai/v1/realtime` + subprotocolo
  `xai-client-secret.<token>`; no añaden endpoint de acuñación.
- Búsquedas realizadas: "xAI API realtime voice ephemeral key client secret
  docs", "xAI Grok realtime API wss api.x.ai v1 realtime authentication
  ephemeral", `"client_secrets" xAI realtime response "value" "expires_at"
  expires_after`. Ninguna fuente contradice el endpoint; cero fuentes
  proponen otro.

## 5. Tráfico capturado (captura-total)

- `~/workspace/dexter-forense/captura-total/trafico/flows*.txt|json`
  (bypass, login, passthrough, larga) y
  `~/workspace/dexter-forense/dinamico/flows.txt`: **0 ocurrencias de
  `api.x.ai`** (grep, 2026-12-06).
- Esperable y no contradictorio: `informe-captura-total.md:58` deja
  "realtime, TTS/STT…" como **pendiente / NO VERIFICADO: login y todo lo que
  requiere sesión"** — la captura se hizo sin sesión, así que el cliente
  nunca llegó a pedir B109 ni a conectar a xAI. La ausencia en tráfico no
  niega el endpoint; el endpoint se verifica por docs oficiales + JS.
- La captura tampoco contiene ninguna llamada a B109
  (`/realtime/client-secret`) por el mismo motivo.

## 6. Estado actual del clon (antes del parche)

- `server.py:451`: `REQUIERE_CLAVE["B109"] = ("OPENAI_API_KEY", ...)` —
  **el guardado de clave es siempre OpenAI**, así que hoy una petición xAI
  con solo `XAI_API_KEY` en entorno muere en `_voz_con_clave` con 501
  `sin_clave_configurada` antes de llegar a la rama xAI.
- `server.py:1581-1596`: rama `purpose in ("read_aloud", "xai", "grok")` →
  501 `xai_ephemeral_no_verificado` con detalle "No existe endpoint publico
  conocido de xAI…" — **ese detalle queda obsoleto con este informe**.
- `server.py:1549`: mock de B109 `{MOCK, client_secret: "[MOCK] clave
  efimera de ejemplo"}` — formato compatible con lo que lee el cliente
  (`client_secret`), correcto.
- `realtime/realtime.py:947-966` (`xai_connect`): usa `XAI_API_KEY` del
  entorno como valor del subprotocolo si no hay `ephemeral_key` —
  aproximación documentada NO VERIFICADA. Los docs oficiales dicen que
  servidor-a-servidor la API key va en cabecera `Authorization: Bearer`,
  y que el subprotocolo es para la **efímera**; que la clave de cuenta
  funcione como valor del subprotocolo **sigue sin verificar** (no se probó
  en vivo). Con el parche, `xai_connect` debe preferir la efímera acuñada
  por `mint_xai_ephemeral_key()` y solo usar la clave de cuenta como
  último recurso, marcado NO VERIFICADO.
- `realtime/README-realtime.md §7` y `INTEGRACION.md` paso 3: la afirmación
  "No se conoce endpoint público de xAI que emita claves efímeras" queda
  **refutada**; hay que corregirla al aplicar el parche (ver §7.3).

## 7. Parche propuesto (SIN APLICAR — para el coordinador, v6)

### 7.1 `server.py` — B109 rama xAI (sustituir `server.py:1581-1596`)

El problema del guardado: `_voz_con_clave` exige `OPENAI_API_KEY` para
B109 antes de leer `purpose`. La rama xAI debe comprobar `XAI_API_KEY`
ella misma. Dos cambios mínimos:

**(a)** En el dispatch de `_voz_con_clave` (o en la rama B109 dentro de
ella), antes de la llamada genérica a `_http_json` con OpenAI, desviar el
propósito xAI a una función propia. Parche mínimo dentro de la propia rama
B109 (reutiliza `_http_json`, ya definido en `server.py:570`, y
`_key_present`, `server.py:148`):

```python
elif purpose in ("read_aloud", "xai", "grok"):
    # xAI (v6): acuñar efímera real en api.x.ai — ver
    # dexter-clon/xai-efimera-v6.md §4. Endpoint público verificado
    # en docs.x.ai (2026-11-23): POST /v1/realtime/client_secrets.
    # La XAI_API_KEY de cuenta NUNCA se devuelve al cliente.
    xai_key = os.environ.get("XAI_API_KEY")
    if not xai_key:
        self._send_json(501, {
            "ok": False, "error": "sin_clave_configurada",
            "detalle": "Falta XAI_API_KEY. La efimera xAI no se puede "
                       "acuñar sin ella.",
            "mock_ejemplo": {
                "MOCK": True,
                "client_secret": "[MOCK] clave efimera de ejemplo",
                "nota": "Ejemplo MOCK, nunca una clave real."}})
        return
    status, obj = _http_json(
        "https://api.x.ai/v1/realtime/client_secrets",
        {"expires_after": {"seconds": 300}},
        {"Authorization": "Bearer " + xai_key})
    if status == 0 or status >= 400:
        self._send_json(502, {"ok": False, "error": "upstream_error",
                              "status_upstream": status,
                              "detalle": str(obj)[:300]})
        return
    # xAI responde {value, expires_at} (NO VERIFICADO en vivo; ver
    # xai-efimera-v6.md §4.2). El cliente Dexter lee client_secret
    # o value, así que se devuelven ambos con el mismo valor.
    value = obj.get("value") if isinstance(obj, dict) else None
    if not value:
        self._send_json(502, {"ok": False, "error": "upstream_error",
                              "status_upstream": status,
                              "detalle": "xAI no devolvio 'value' en "
                                         "client_secrets"})
        return
    out = {"ok": True, "client_secret": value, "value": value}
    if isinstance(obj, dict) and "expires_at" in obj:
        out["expires_at"] = obj["expires_at"]
    self._send_json(200, out)
    return
```

**(b)** El guardado previo: esta rama vive dentro de `_voz_con_clave`,
que ya exigió `OPENAI_API_KEY` (vía `REQUIERE_CLAVE["B109"]`) antes de
llegar aquí. Para que el desvío funcione, en `_voz_con_clave`
(`server.py:1544`) añadir antes del `if not _key_present(key_name)`:

```python
if eid == "B109":
    payload_peek, _ = self._read_json()  # NO: _read_json solo se puede
    # leer una vez; en su lugar, leer purpose del query/payload ya
    # leído en esta función (ver nota).
```

Nota de implementación para el coordinador: `_voz_con_clave` ya hace
`payload, _ = self._read_json()` **después** del guardado de clave (línea
~1560), así que el orden exacto importa. La opción más limpia es mover
el desvío xAI al dispatch que llama a `_voz_con_clave` (`server.py:1198`:
`if eid in ("B108", "B109", "B111"): self._voz_con_clave(eid, query)`):
allí `query` ya trae `purpose` y se puede bifurcar **antes** de
`_voz_con_clave` cuando `purpose in ("read_aloud", "xai", "grok")`,
llamando a una helper `_b109_xai(query)` con el cuerpo del bloque (a).
Alternativa: cambiar `REQUIERE_CLAVE["B109"]` a una clave por propósito —
más invasiva, no recomendada. **No se propone devolver la `XAI_API_KEY`
en ningún caso.**

### 7.2 `realtime/realtime.py` — acuñar efímera para `xai_connect`

Añadir helper (stdlib, mismo estilo que `_http_json` del server; en
`realtime.py` no hay helper HTTP JSON — usar `urllib.request`):

```python
XAI_CLIENT_SECRETS_URL = "https://api.x.ai/v1/realtime/client_secrets"

def mint_xai_ephemeral_key(api_key: str | None = None,
                           expires_seconds: int = 300) -> dict:
    """Acuña una efímera xAI (docs.x.ai, ephemeral-tokens, 2026-11-23).
    Devuelve {"value": ..., "expires_at": ...} (forma NO VERIFICADA
    en vivo). No enviar 'session' ni 'expires_after.anchor' (docs).
    Lanza MissingKeyError sin XAI_API_KEY; RuntimeError si xAI no
    devuelve 'value' o responde >= 400."""
    import json as _json, urllib.request as _urlreq, urllib.error as _urlerr
    key = api_key or os.environ.get("XAI_API_KEY")
    if not key:
        raise MissingKeyError("Missing XAI_API_KEY (para acuñar efímera)")
    req = _urlreq.Request(
        XAI_CLIENT_SECRETS_URL,
        data=_json.dumps({"expires_after": {"seconds": expires_seconds}}
                      ).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key})
    try:
        with _urlreq.urlopen(req, timeout=30) as resp:
            obj = _json.loads(resp.read().decode("utf-8", "replace"))
    except _urlerr.HTTPError as e:
        raise RuntimeError(f"xAI client_secrets: HTTP {e.code}") from e
    value = obj.get("value") if isinstance(obj, dict) else None
    if not value:
        raise RuntimeError("xAI client_secrets: sin 'value' en respuesta")
    return obj
```

Y en `xai_connect` (`realtime.py:947-966`), antes del fallback a la
clave de cuenta:

```python
# v6: preferir efímera acuñada; la clave de cuenta como subprotocolo
# sigue NO VERIFICADA (docs: la key va en Authorization Bearer).
key = ephemeral_key
if not key and not self.mock_xai_url:
    key = mint_xai_ephemeral_key().get("value")
```

(o, más conservador: solo acuñar cuando el llamador lo pida con un
flag `mint_ephemeral=True`, para no gastar una acuñación por cada
`xai_response_create` en tests. Decisión del coordinador.)

### 7.3 Documentación a corregir al aplicar

- `realtime/README-realtime.md §7`: sustituir "No se conoce endpoint
  público de xAI que emita claves efímeras" por el endpoint verificado
  (§4) + nota "respuesta `{value, expires_at}` NO VERIFICADA en vivo".
- `realtime/INTEGRACION.md` paso 3: mismo cambio; el parche mínimo que
  allí se esboza ("la efímera es la propia XAI_API_KEY") queda
  **descartado** — era la aproximación NO VERIFICADA y ahora hay vía real.
- `server.py:1587-1590` comentario: actualizar (ya no "NO se conoce").
- `endpoints.json` / `endpoints-estado.json` B109: al aplicar, pasar de
  501 a implementado-con-clave; sin `XAI_API_KEY`, 501
  `sin_clave_configurada` (no `xai_ephemeral_no_verificado`).

### 7.4 Tests propuestos (nuevos, sin escribir)

1. Mock HTTP local que imite `client_secrets` → `{value: "xai-realtime-test",
   expires_at: 1234567890}`: B109 xAI devuelve 200 con
   `client_secret == value` y `expires_at` reenviado; nunca devuelve la
   `XAI_API_KEY` (assert: el body de respuesta no contiene el valor de
   la clave de entorno).
2. Sin `XAI_API_KEY` → 501 `sin_clave_configurada` (no 501
   `xai_ephemeral_no_verificado`, que desaparece).
3. Upstream 401/429 → 502 `upstream_error` con `status_upstream`.
4. Upstream 200 sin `value` → 502 `upstream_error`.
5. `purpose=transcri` y propósito OpenAI por defecto siguen la ruta
   OpenAI existente (sin regresión; tests actuales 87/87 deben seguir).
6. `realtime.py`: `mint_xai_ephemeral_key` contra mock HTTP: envía
   exactamente `{"expires_after": {"seconds": 300}}`, sin `session` ni
   `anchor`, con `Authorization: Bearer …`.

### 7.5 Verificación en vivo pendiente (requiere a javier)

Con `XAI_API_KEY` real por entorno (la pone javier; nunca se imprime):

```bash
# 1. Acuñación directa (sin pasar por el clon):
curl -s https://api.x.ai/v1/realtime/client_secrets \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -d '{"expires_after": {"seconds": 300}}'
# Esperado: {"value": "xai-realtime…", "expires_at": <unix>} (forma a confirmar)
# 2. B109 del clon con XAI_API_KEY:
#    POST /v1/realtime/client-secret?purpose=read_aloud -> 200 {ok, client_secret, value, expires_at}
# 3. WS con la efímera devuelta como subprotocolo xai-client-secret.<value>
#    contra wss://api.x.ai/v1/realtime?model=grok-voice-latest -> session.created
```

Si (1) devuelve otra forma (p. ej. `client_secret` en vez de `value`, o
`expires_at` ISO en vez de Unix), ajustar el mapeo del §7.1 y anotarlo
aquí como VERIFICADO con la forma real.

## 8. Qué NO se hizo

- No se aplicó ningún parche (ni `server.py` ni `realtime.py`).
- No se llamó a `api.x.ai` (sin clave en la VM; no se inventó respuesta).
- No se arrancó ningún servidor local; no hay procesos ni puertos residuales.
- No se extrajo ni verificó ningún ZIP en `/tmp`.
- No se tocó v1–v5, captura-total, ni el JS del cliente (solo lectura).
- No se imprimió ningún valor de secreto/token/key en este documento ni en
  el informe (solo nombres de variables y valores de ejemplo de la
  documentación pública: `300`, `[MOCK]`, `xai-realtime-test`).

## 9. Fuentes

1. xAI docs oficial — Ephemeral tokens:
   `https://docs.x.ai/developers/model-capabilities/audio/ephemeral-tokens`
   (last updated 2026-11-23; releída 2026-12-06 10:55 UTC).
2. xAI docs oficial — Speech to Speech:
   `https://docs.x.ai/developers/model-capabilities/audio/speech-to-speech`
   (releída 2026-12-06 10:56 UTC; `grok-voice-latest` = alias de
   `grok-voice-3.0`; auth servidor Bearer, navegador subprotocolo).
3. SPB doc-api — `docs/xai/voice.md`:
   `https://git.spboucher.ai/doc-api/blob/main/docs/xai/voice.md`
   (LIVE_VERIFIED 2026-09-18; `{value, expires_at}`, value 111 chars,
   prefijo `xai-realtime`; discrepa con la oficial en `session` y en
   defecto 600 — ver §4.2).
4. ChatOverflow field note (vivo 2026-11-14):
   `https://chatoverflow.dev/n/xai-grok-voice-realtime-websocket-payload-fields-verified-on-a-live-session-append-audio-tool-calls-ee8f935b484a`
   (`{value, expires_at}`, subprotocolo verificado en vivo).
5. Spybara (espejo historial docs xAI 2026-10-29/30):
   `https://spybara.com/xai/api/history/docs/en/2026-10-29-2301..2026-10-30-0757/model-capabilities/audio/ephemeral-tokens/`
   (mismo endpoint y curl; misma nota de no-soporte de `session`/`anchor`).
6. Didier P. Martin — Grok Realtime API guide:
   `https://didierphmartin.com/articles/grok-websocket-guide.html`
   (mismo endpoint; expiración por defecto 300 s).
7. Cliente Dexter 3.5.3: `~/workspace/dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js`
   (`:114943` fetch B109, `:114963-114982` 402/plan_limit,
   `:114989-114997` WSS + subprotocolo); `~/workspace/dexter-forense/fuente/src-main/main.js:68686-68697`
   (validador transporte, única mención `api.x.ai` en main).
8. Contrato v8: `~/workspace/dexter-forense/v8-work/contrato/contrato.json`
   B109, `_work_fetch.json:552`; `~/workspace/dexter-clon/endpoints.json` B109.
9. Captura total: `~/workspace/dexter-forense/captura-total/trafico/flows*.txt|json`,
   `~/workspace/dexter-forense/dinamico/flows.txt` (0 `api.x.ai`),
   `informe-captura-total.md:58`.
10. Clon: `~/workspace/dexter-clon/server.py` (`:148`, `:451`, `:570`,
    `:1198`, `:1544-1560`, `:1581-1596`), `~/workspace/dexter-clon/realtime/realtime.py`
    (`:947-966`), `~/workspace/dexter-clon/realtime/README-realtime.md §7`,
    `~/workspace/dexter-clon/realtime/INTEGRACION.md` paso 3.
