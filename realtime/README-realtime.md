# Realtime / STT / TTS — clon Dexter v3 (TRABAJADOR 3)

Puente realtime en `realtime.py` (Python 3 stdlib únicamente). Con claves por
entorno reenvía al proveedor real; sin claves sirve **mocks locales** que
reproducen el protocolo exacto. Todo lo mock va marcado `"mock": true` /
`"[MOCK]"` y nunca se hace pasar por real.

> **Corrección al contrato v8 encontrada en este trabajo:** Inworld TTS usa
> `Authorization: Basic <INWORLD_API_KEY>` (`src-main/main.js:38212`), **no**
> `Bearer` como decía v8/R03. El puente envía `Basic` (test
> `test_mock_tts_auth_es_basic_no_bearer`). La key se pasa tal cual en el
> campo `apiKeyBase64` (`main.js:38362`); el nombre engaña, no va en base64.

## Fuentes (todas verificadas contra el JS del cliente 3.5.3)

- `~/workspace/dexter-forense/fuente/src-main/main.js` (R01, R03)
- `~/workspace/dexter-forense/fuente/src-renderer/assets/index-DPvWmDWj.js`
  (R02, B97)
- `~/workspace/dexter-forense/fuente/src-main/realtime-transport-worker.js`
  (transporte xAI)
- Contrato v8: `~/workspace/dexter-forense/v8-work/spec/realtime.yaml`
  (R01/R02/R03), `endpoints.json` (B97/B98/B108/B109/B110)

## 1. R01 — OpenAI STT (transcripción en tiempo real, proceso main)

- **URL:** `wss://api.openai.com/v1/realtime?intent=transcription`
  (`main.js:31491`).
- **Auth:** cabecera `Authorization: Bearer <OPENAI_API_KEY>` del entorno del
  proceso main (`main.js:31491-31495`). Sin key, `stt:start` devuelve
  `{ok:false, error:"Missing OPENAI_API_KEY"}` sin conectar (`main.js:31546-31548`).
- **Transporte:** `setNoDelay(true)` al abrir; ping WS cada 15 s
  (`main.js:31496-31510`); estado en `Xt` (se limpia en close/error).
- **Handshake al conectar** (`main.js:31559-31590`): primero
  `{"type":"input_audio_buffer.clear"}` y luego `session.update` exacto:
  ```json
  {"type":"session.update","session":{
    "type":"transcription",
    "include":["item.input_audio_transcription.logprobs"],
    "audio":{"input":{
      "format":{"type":"audio/pcm","rate":24000},
      "noise_reduction":{"type":"near_field"},
      "transcription":{"model":"gpt-4o-transcribe","language":"en"},
      "turn_detection":{"type":"server_vad","threshold":0.7,
        "prefix_padding_ms":350,"silence_duration_ms":600}}}}}
  ```
- **Audio:** el renderer envía PCM16 por IPC `stt:chunk`
  (`main.js:31775-31808`); el main acumula los chunks y los vacía cada
  **40 ms** en un único `{"type":"input_audio_buffer.append","audio":<base64>}`
  (`send(..., {binary:false, compress:false})`). `stt:commit`
  (`main.js:31816`) solo confirma que hay sesión (`{ok:true}`); el commit
  real del buffer lo gestiona el VAD del servidor. `stt:stop`
  (`main.js:31819`) cierra el socket y resetea el estado.
- **Eventos que lee el cliente** (`main.js:31624-31773`):
  `session.created`, `session.updated` (lee
  `session.audio.input.transcription{model, language, prompt?}` y
  `turn_detection`), `transcription_session.*` (solo log),
  `input_audio_buffer.committed` (ignorado),
  `conversation.item.input_audio_transcription.delta` → IPC `stt:delta`,
  `.completed` → IPC `stt:final` (`transcript`), `error` → IPC `stt:error`.
  Cierre/error del socket → fin de sesión en el renderer.

## 2. R02 — xAI realtime (voz conversacional principal, renderer)

- **URL:** `wss://api.x.ai/v1/realtime?model=<model>[&conversation_id=<id>]`
  (`index:114989-114993`). Modelo por defecto `grok-voice-latest`, voz por
  defecto `perseus` (fallback `rex`) (`index:110913-110914`).
- **Auth:** **subprotocolo** `xai-client-secret.<clave efímera>`, **sin**
  cabecera `Authorization` (`index:114997`). La clave efímera sale de
  `POST /realtime/client-secret` (B109), con `?purpose=read_aloud` para
  lectura en voz alta (`index:114943`): el cliente lee `client_secret` (o
  `value`); si falta lanza `missing client_secret from backend`; si el
  backend responde **402** → `plan_limit`, bloquea la conexión y, si era
  `read_aloud`, veto de 10 min (`index:114963-114982`).
- **Transporte preferido:** worker aislado `realtime-transport-worker.js`
  vía IPC `window.realtimeTransport` (MessagePort); si falla,
  `TRANSPORT_FALLBACK` a WebSocket directo del renderer (`index:114999-115030`).
  Límites del worker (`realtime-transport-worker.js`): marco de texto 2 MB,
  binario 1 MB, cola 2 MB, `maxPayload` 16 MB, handshake 15 s, heartbeat
  ping 15 s; errores `socket_backpressure` / `queue_overflow` /
  `send_failed` / `connect_failed` / `heartbeat_timeout` /
  `invalid_text_frame` / `invalid_binary_frame`. Los deltas de audio
  binarios llegan al renderer como `ArrayBuffer` (`binaryAudio`).
- **`session.update`** (`index:115580-115601`; dedup por firma JSON de
  `session` en `lastSentSessionSignature`, `index:11603`):
  ```json
  {"type":"session.update","session":{
    "instructions":"<...>",
    "reasoning":{"effort":"high"},
    "voice":"perseus",
    "turn_detection":null,
    "audio":{
      "input":{"format":{"type":"audio/pcm","rate":48000},
               "transcription":{"model":"grok-transcribe","language_hint":"en"}},
      "output":{"format":{"type":"audio/pcm","rate":24000},"speed":1.1}}}}
  ```
  `reasoning` solo si effort ≠ `"off"` (por defecto `"high"`);
  `resumption:{enabled:true}` solo si está activado (por defecto off);
  `tools[]` solo si hay herramientas; `language_hint` = idioma UI de 2
  letras o `"en"` (`index:115233-115236`). Tasas: entrada `vr = 48000`,
  salida `rc = 24000` (`index:110775-110776`); captura de micrófono a
  48 kHz (`inputSampleRate` en el constructor de la clase realtime).
- **Mensajes que envía el cliente:** `session.update`,
  `input_audio_buffer.append` (base64), `.commit`, `.clear`,
  `conversation.item.create`, `response.create` (`{response:{instructions}}`
  opcional), `response.cancel`.
- **Eventos que maneja** (`index:116480+`, `handleServerEvent`):
  `session.created`, `session.updated`, `response.created`, `response.done`,
  `response.cancelled`, `response.output_audio.delta` (alias
  `response.audio.delta`), `response.output_audio_transcript.delta/done`,
  `response.output_text.delta/done`, `response.output_audio.done`,
  `conversation.item.input_audio_transcription.delta/completed/failed`
  (también `.updated`), `input_audio_buffer.speech_started/speech_stopped`,
  `conversation.created`, `response.function_call_arguments.delta/done`
  (dispara las herramientas: orquestador, stream-manager, visión, desktop),
  `error`. Cierre no intencional → autoreconexión con backoff
  (`scheduleAutoReconnect`), salvo `blockedByPlan`.
- **Uso:** `POST /realtime/usage` (B110) drena la cola de informes uno a uno
  (`index:121456`): `{model, request_id, input_audio_seconds,
  tap_input_audio_seconds, output_audio_seconds, text_input_events,
  screen_watch_output_audio_seconds, screen_watch_text_input_events,
  web_search_calls, x_search_calls, code_execution_calls,
  collections_search_calls, attachment_search_calls}`.

## 3. R03 — Inworld TTS (proceso main)

- **URL:** `POST https://api.inworld.ai/tts/v1/voice:stream`
  (`main.js:38130`).
- **Auth: `Authorization: Basic <INWORLD_API_KEY>`** (`main.js:38212`) — ver
  corrección arriba. Agente HTTP keep-alive (`maxSockets: 10`,
  `keepAliveMsecs: 60000`, `main.js:38131-38136`).
- **Cuerpo** (`main.js:38186-38200` + `38330-38340`):
  ```json
  {"text":"...","voiceId":"Mark","modelId":"inworld-tts-1.5-mini",
   "audioConfig":{"audioEncoding":"LINEAR16","sampleRateHertz":48000,
                  "temperature":0.7,"speakingRate":1.0}}
  ```
  Defaults: `voiceId` = `INWORLD_VOICE_ID` o `"Mark"`; `modelId` =
  `INWORLD_MODEL_ID` o `"inworld-tts-1.5-mini"`; `temperature` 0.7;
  `speakingRate` clamp **0.5–1.5**, defecto 1; `sampleRateHertz` siempre
  48000. Sin key: `tts:prewarm`/`tts:speak` → `{success:false,
  error:"Missing INWORLD_API_KEY"}` sin llamar (`main.js:38284-38287`,
  `38318-38319`); sin `utteranceId` → `Missing utteranceId`; sin texto →
  `Missing text`.
- **Respuesta:** streaming **NDJSON**, una línea JSON por chunk:
  `{"result":{"audioContent":"<base64 de un WAV>"}}` (`main.js:38228-38260`).
  Cada línea se parsea con `ooe()` (solo `result.audioContent`) y el WAV con
  `soe()` (`main.js:38147-38175`): exige `RIFF`/`WAVE`, ≥ 44 B, recorre los
  chunks (`fmt ` → `sampleRateHz`, `data` → `pcmOffset`/`pcmBytes`;
  `sampleRateHz` por defecto 48000). El PCM se emite por `onChunkPcm`
  (`{pcm, sampleRateHz}`); el primer chunk dispara `tts:start`
  (`{utteranceId, sampleRateHz, playbackRate:1}`), cada chunk `tts:chunk`
  (`{utteranceId, sampleRateHz, pcmBase64}`), al final `tts:end`
  (`{utteranceId}`); error → `tts:error` + `tts:end {error:true}`.
  Status no 2xx → `Error("Inworld TTS stream failed: <status> <cuerpo>")`
  (`main.js:38219-38226`). Sin timeout propio: se aborta con `tts:stop`
  (AbortController; `mode:"interrupt"` aborta la síntesis en curso,
  `mode:"enqueue"` la encola).

## 4. B97 — free-voice (turno de voz OpenAI, renderer; hallazgo de este trabajo)

Segundo camino de STT distinto de R01, para la voz gratuita:

- `POST /dexter-chat/voice-turn {}` (`Ti.voiceTurn`, `index:84047`) →
  `{ok, live, key, turnId}`. Sin `ok`/`live`/`key` el turno falla.
- **WS a la misma URL que R01** (`dGe =
  "wss://api.openai.com/v1/realtime?intent=transcription"`, `index:106488`)
  pero con subprotocolos **`["realtime", "openai-insecure-api-key.<key>"]`**
  (`index:106613`), sin cabecera Authorization.
- **Audio:** captura con `AudioContext({sampleRate: 24000})` y
  `ScriptProcessor(2048)` (`index:106540+`); conversión Float32 → PCM16 LE
  base64 con `w3()` (`index:106446-106462`: negativos ×32768, positivos
  ×32767); se acumula hasta **2400 muestras** (`cGe`, 100 ms a 24 kHz) y
  entonces `input_audio_buffer.append`; si el socket aún no está abierto,
  los appends quedan en cola y se vacían en `onopen` (`index:106605-106625`).
- **Fin:** al terminar se envía `input_audio_buffer.commit` y se espera el
  `completed` con timeout `x3 = 1500 ms` (+3500 ms si aún está conectando)
  (`index:106690-106715`). Eventos: `...transcription.delta` acumula
  `words`, `.completed` fija `final` (`transcript`), `error` o
  `...transcription.failed` marcan el turno como fallido.
- **Uso:** al cerrar, `POST /dexter-chat/voice-turn/usage {turnId, seconds}`
  (`index:106719`), con `seconds = sentSamples / 24000` redondeado a 2
  decimales (`v3 = 24000`, `index:106485`).

## 5. Cómo poner las claves

```bash
export OPENAI_API_KEY="..."    # R01 STT + B97 free-voice
export INWORLD_API_KEY="..."    # R03 TTS (auth Basic, no Bearer)
export XAI_API_KEY="..."        # R02 xAI (clave de cuenta; el cliente real
                                # usa la efímera de B109, ver § NO VERIFICADO)
```

Solo presencia; los valores **nunca** se imprimen ni se registran
(`key_status()` devuelve solo booleanos). Sin una clave, el canal
correspondiente responde `MissingKeyError` con el mensaje exacto del
cliente (`Missing OPENAI_API_KEY` / `Missing INWORLD_API_KEY`).

## 6. Cómo probar los mocks (sin claves, sin red externa)

```bash
cd ~/workspace/dexter-clon/realtime
python3 test_realtime.py        # 28 tests, ~2 s
python3 realtime.py --selftest  # ronda mock STT + xAI + TTS + free-voice
python3 realtime.py --check-keys
python3 realtime.py --serve-mock all   # mocks en 127.0.0.1 (Ctrl-C para parar)
```

Mocks (todos en `127.0.0.1`, puertos efímeros, hilos daemon, se paran al
final; verificado: ningún proceso ni listener residual tras los tests):

| Canal | Mock | Respuesta |
|---|---|---|
| STT R01 | `MockWSServer(mock_stt_handler)` | `session.created` al conectar; `session.updated` eco de la config; en `commit` (o ≥ 4800 B acumulados): `input_audio_buffer.committed`, `delta` y `completed` con `"[MOCK] hola, esto es una transcripción de prueba"` |
| xAI R02 | `MockWSServer(mock_xai_handler)` | `session.created/updated` tras `session.update`; en `response.create`: `response.created`, `output_audio.delta` (seno 440 Hz, 0.2 s, PCM 24 kHz, 9600 B), `output_audio_transcript.delta/done` (`"[MOCK] Hola, soy Dexter (mock local)."`), `response.done`; en `commit`: transcripción de entrada mock |
| TTS R03 | `MockTTSHandler` (HTTP) | `POST /tts/v1/voice:stream` → NDJSON con 2 líneas `{result:{audioContent:<WAV 48 kHz, seno 0.1 s>}, "mock":true}`; sin `Authorization` → 401; sin texto → 400 |
| free-voice B97 | mismo mock STT | mismos eventos; `usage_seconds = muestras/24000` |

Uso desde Python:

```python
from realtime import RealtimeBridge, start_mock_server, sine_pcm16
stt_srv, stt_url = start_mock_server("stt")
xai_srv, xai_url = start_mock_server("xai")
tts_srv, tts_url = start_mock_server("tts")
b = RealtimeBridge(mock_stt_url=stt_url, mock_xai_url=xai_url, mock_tts_url=tts_url)
b.stt_transcribe(sine_pcm16(440, 0.5, 24000))["transcript"]
b.xai_response_create("di hola")          # {"transcript","audio_pcm","events",...}
b.tts_speak_collect("hola")               # {"pcm","sample_rate_hz","chunks",...}
b.free_voice_transcribe(sine_pcm16(440, 0.5, 24000), key="mock-key", mock_url=stt_url)
# ... al final: stt_srv.stop(); xai_srv.stop(); tts_srv.shutdown()
```

El cliente WS mínimo (`WSClient`, RFC 6455 sobre `socket`+`ssl`) existe
porque **no hay** `websockets` ni `websocket-client` en esta VM
(comprobado 2026-12-06: ambos `ModuleNotFoundError`). Si en el futuro
aparece `websockets`, `WSClient` puede sustituirse sin tocar los
constructores ni los mocks: la interfaz es `connect/send_text/send_json/
send_binary/recv/ping/close`.

## 7. Qué quedó NO VERIFICADO

- **Voz real sin claves, sin cuenta.** No hay `OPENAI_API_KEY`,
  `INWORLD_API_KEY` ni `XAI_API_KEY` en esta VM y no se llamó a ninguna API
  de pago. El camino "real" del puente (`WSClient` contra
  `wss://api.openai.com` / `wss://api.x.ai`, `POST` a Inworld) está
  implementado a partir del JS del cliente pero **no probado contra los
  proveedores**. En particular: el `Basic` de Inworld está verificado en
  código (`main.js:38212`) pero no con una llamada real; el handshake WSS
  real y el `session.updated` real no se han observado.
- **Clave efímera xAI (B109).** El cliente real nunca usa `XAI_API_KEY`
  directamente en el WS: usa la efímera que emite el backend
  (`POST /realtime/client-secret`). **v6: el endpoint público SÍ existe**
  — `POST https://api.x.ai/v1/realtime/client_secrets`
  (`{"expires_after": {"seconds": 300}}`, docs.x.ai, ephemeral-tokens,
  2026-11-23; ver `../xai-efimera-v6.md`). El puente acuña la efímera con
  `mint_xai_ephemeral_key()` y `xai_connect` la prefiere; la clave de
  cuenta NUNCA se usa como valor del subprotocolo. La forma de la
  respuesta (`{value, expires_at}`) sigue **NO VERIFICADA en vivo**
  (sin `XAI_API_KEY` en esta VM).
- **Audio real del usuario.** Los mocks usan un seno 440 Hz determinista;
  la transcripción mock es fija. No se ha probado micrófono real, VAD
  real, ni latencia.
- **`stt:transcribe` (Whisper local, `main.js:38514+`).** Existe un tercer
  camino STT por IPC que escribe el audio a disco y lo pasa por ffmpeg +
  Whisper local (`hoe()`); no entra en este puente (es local, no realtime).
- **B110 `/realtime/usage` real.** El formato del informe está extraído
  del cliente (`index:121456` + `endpoints.json` B110); el drenado contra el
  backend real no se ha observado.
