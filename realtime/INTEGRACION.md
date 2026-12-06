# INTEGRACION.md — cómo enganchar el puente realtime en server.py (v3)

**NO se editó `server.py`.** Este documento es el parche exacto para que el
coordinador lo integre. Archivos nuevos (no tocar): `realtime/realtime.py`,
`realtime/test_realtime.py`, `realtime/README-realtime.md`.

## Estado actual en v2 (sin tocar)

| Endpoint | Estado v2 (`server.py`) | Qué falta |
|---|---|---|
| B108 `POST /dexter-chat/transcribe` | `_voz_con_clave` (`server.py:1112`, `:1426-1457`): con `OPENAI_API_KEY` llama a `_multipart_transcribe` (REST `gpt-4o-transcribe`); sin clave 501 + mock | Nada (REST, no WS). El puente no lo toca. |
| B109 `POST /realtime/client-secret` | `_voz_con_clave` (`:1463-1476`): con `OPENAI_API_KEY` pide ephemeral a `https://api.openai.com/v1/realtime/{transcription_,}sessions`; sin clave 501 + mock | Con clave xAI no hay ruta: el cliente real pide la efímera **xAI** aquí. Ver paso 3. |
| B97 `POST /dexter-chat/voice-turn` | `_especial` (`:1115-1120`): **501 siempre** `realtime_ws_no_implementado` | Todo: es el camino free-voice B97 (ver README §4). |
| B98 `POST /dexter-chat/voice-turn/usage` | `_especial` (`:1121-1125`): registro local genérico, 200 `{ok:true, registrado:true}` | Validar `{turnId, seconds}`; ya devuelve 200, suficiente. |
| B110 `POST /realtime/usage` | Igual que B98 (registro local) | Suficiente en v3. |
| B111 `POST /vision/screen` | `_voz_con_clave` (`:1477+`): con clave, `gpt-4o` vision | Nada. |
| R01/R02/R03 (WSS/HTTPS externos) | `_local_path` (`:322-323`): grupo `realtime` → `None` (sin ruta local). Correcto: no son HTTP del clon. | El puente vive en `realtime/`, no en el router HTTP. |

## Parche (aplicar en orden, todo en `server.py`)

### Paso 1 — import del puente (tras los imports, ~línea 89)

```python
sys.path.insert(0, str(Path(__file__).resolve().parent / "realtime"))
from realtime import RealtimeBridge, MissingKeyError  # noqa: E402
```

Alternativa sin `sys.path`: `import importlib.util` y carga por ruta
(`realtime/realtime.py`). No añadir dependencias: el puente es stdlib.

### Paso 2 — B97 voice-turn real/mocks (sustituir el bloque `:1115-1120`)

```python
if eid == "B97":  # voice-turn: puente realtime (v3)
    payload, _ = self._read_json()
    payload = payload if isinstance(payload, dict) else {}
    # Modo MOCK (sin OPENAI_API_KEY): el cliente pide {ok, live, key};
    # se devuelve una key mock marcada, y el WS mock se sirve aparte
    # (ver paso 4). Con clave, la key es efimera real de OpenAI
    # (POST /v1/realtime/transcription_sessions, como B109).
    # El turno WS en si (subprotocolos ["realtime",
    # "openai-insecure-api-key.<key>"]) lo atiende RealtimeBridge
    # contra wss://api.openai.com/v1/realtime?intent=transcription.
    # Esta ruta HTTP solo emite la credencial del turno; NO hace WS.
    ...
```

Detalle: B97 en el cliente real es `Ti.voiceTurn` → `POST
/dexter-chat/voice-turn {}` y espera `{ok, live, key, turnId}`. El clon
v2 no puede emitir una key real sin llamar a OpenAI; con
`OPENAI_API_KEY` debe pedir una sesión de transcripción efímera
(`POST https://api.openai.com/v1/realtime/transcription_sessions`,
`{"model":"gpt-4o-transcribe"}`, igual que hace B109 para `purpose`
con `"transcri"` en `:1466-1467`) y devolver su `client_secret` como
`key` + `live:true` + `turnId` nuevo (uuid). Sin clave: 501
`sin_clave_configurada` con `mock_ejemplo` (mismo formato que
`_voz_con_clave`), **no** una key mock válida: una key mock no abriría
el WS real y confundiría al cliente. Los tests de voz mock se hacen
contra `RealtimeBridge.free_voice_transcribe`, no contra este endpoint.

### Paso 3 — B109 con propósito xAI (APLICADO en v6, ver `../xai-efimera-v6.md`)

B109 con `purpose=read_aloud`/`xai`/`grok` se desvía en el dispatch
(`server.py`, antes de `_voz_con_clave`) a `_b109_xai()`, que acuña la
efímera real en `POST https://api.x.ai/v1/realtime/client_secrets`
(`{"expires_after": {"seconds": 300}}`, docs.x.ai, ephemeral-tokens,
2026-11-23; no admite `session` ni `expires_after.anchor`) y devuelve
`{ok, client_secret, value, expires_at}` (el cliente lee `client_secret`
**o** `value`). Sin `XAI_API_KEY` → 501 `sin_clave_configurada`;
upstream ≥400 o sin `value` → 502 `upstream_error`. La `XAI_API_KEY` de
cuenta NUNCA se devuelve al cliente. La forma `{value, expires_at}` está
tomada de fuentes secundarias con verificación en vivo ajena y sigue
**NO VERIFICADA en vivo** (sin clave en esta VM). El esbozo anterior de
este paso ("la efímera es la propia `XAI_API_KEY`") queda **descartado**:
era una aproximación NO VERIFICADA y ahora hay vía real.

### Paso 4 — mocks locales (opcional, solo desarrollo)

Para probar voz sin claves contra el clon en marcha:

```bash
python3 realtime/realtime.py --serve-mock all   # 127.0.0.1, puertos efimeros
```

El `server.py` NO debe arrancar los mocks por defecto. Si el
coordinador quiere exponerlos bajo el clon, añadir un flag
`--realtime-mock` en `main()` (`server.py:1567+`) que arranque
`start_mock_server("stt"|"xai"|"tts")` en hilos daemon y anuncie las
URLs en el log de arranque; por defecto, apagado.

### Paso 5 — TTS Inworld (corrección, afecta a futuros puentes HTTP)

Si en v3/v4 se añade un endpoint HTTP local de TTS (hoy no existe: R03
es externo y `_local_path` lo excluye), la llamada debe usar
**`Authorization: Basic <INWORLD_API_KEY>`** (`main.js:38212`), no
Bearer. El puente `RealtimeBridge.tts_speak` ya lo hace así. El
contrato v8 (`spec/realtime.yaml`, R03) dice Bearer: **corregir allí
también** cuando se toque v8.

### Paso 6 — `REQUIERE_CLAVE` (`server.py:401-405`)

Añadir si B97 deja de ser 501-siempre:

```python
"B97": ("OPENAI_API_KEY", "OpenAI realtime free-voice (voice-turn)"),
```

Y quitar B97 del comentario "no implementado en v1" de `:1115-1120`.
No tocar `ESPECIAL` (`:392-397`): B97 ya está en el conjunto.

## Qué NO cambia

- `endpoints.json` / `endpoints-estado.json`: R01/R02/R03 siguen siendo
  `no_http` / `externo_501`; B97 pasa de `501_sin_clave` a implementado
  solo cuando se aplique el paso 2 (actualizar su `estado` entonces, no
  antes).
- `tests/run_tests.py` (31/31 v2): no se toca; los tests realtime viven
  aparte en `realtime/test_realtime.py` (26/26) y no dependen de
  `server.py`.
- Router, BD, resto de endpoints: intactos.

## Verificación tras integrar

```bash
python3 tests/run_tests.py          # debe seguir 31/31
python3 realtime/test_realtime.py   # debe seguir 26/26
python3 realtime.py --selftest      # 4/4 canales mock
# Con OPENAI_API_KEY (solo si javier la aporta por entorno):
#   POST /v1/dexter-chat/voice-turn -> 200 {ok, live:true, key, turnId}
#   (la key real NO se registra en logs; solo presencia)
```
