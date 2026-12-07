# TTS real Inworld contra el clon — verificación v42

Fecha: 2026-12-06 23:54–23:55 UTC. Clave `INWORLD_API_KEY` leída
solo a memoria desde `docs-servicios/zip/inword.txt` (76 caracteres,
verificada en vivo por el analizador: `GET /tts/v1/voices` 200,
447 voces). **Su valor NUNCA se reproduce en ningún informe, log,
código ni ZIP** — solo longitud y resultado apto/no apto. La clave
viajó solo en el entorno del proceso hijo del clon
(`prueba-tts-inworld-v42.py`, NO va en el ZIP).

## Veredicto

**TTS REAL FUNCIONA contra el clon.** `POST /v1/local/tts`
`{"text": "Hello, this is a test."}` con la clave en el entorno →
**200, `audio/mpeg`, 38.934 B** (1ª llamada, 0,8 s) y **47.231 B**
(2ª llamada, con el cuerpo guardado para análisis). El esquema de
auth del clon (Bearer + `POST
https://api.inworld.ai/tts/v1/voice:stream`, `voiceId: "Mark"`,
`modelId: "inworld-tts-1.5-mini"`) **queda VERIFICADO en vivo** —
ya no es "no verificado" como decía el comentario de `_local_tts`.

## Hallazgo: el upstream devuelve JSON-lines con base64, no MP3 crudo

El cuerpo que devuelve Inworld NO es audio MP3 crudo, aunque el
clon lo servía con `Content-Type: audio/mpeg`. Es un stream de
**6 líneas JSON** (2ª llamada, 47.231 B):

```json
{"result":{"audioContent":"<base64 MP3>","usage":{...}}}
```

- 6 líneas, cada una `{"result": {"audioContent": "...",
  "usage": {...}}}`; `audioContent` base64 de 3.712 / 10.580 /
  10.144 / 10.928 / 9.224 / 2.012 caracteres.
- Concatenando el base64 decodificado de las 6 líneas: **34.944 B
  de MP3 real** (primeros bytes `ff fb 94 …`, frame sync MP3
  válido).
- La última línea trae `usage: {"processedCharactersCount": 0,
  "modelId": "inworld-tts-1.5-mini"}` (el contador a 0 es del
  upstream; no se interpreta).
- El tamaño total varía entre llamadas (38.934 B vs 47.231 B en
  crudo; el MP3 decodificado es estable en forma, no byte a byte):
  el audio es no determinista, como corresponde a TTS.

## Parche v42 (consecuencia directa)

`_local_tts` en `server.py` ahora decodifica el stream con el
helper `_inworld_stream_a_mp3()`: concatena el `audioContent`
base64 de cada línea JSON y sirve **MP3 real** con
`audio/mpeg` (antes servía el JSON-lines crudo con esa etiqueta).
Si el cuerpo no es un stream JSON-lines (p. ej. MP3 crudo directo
del upstream), se sirve tal cual — sin regresión. Cubierto por
`test_71` (unitario, sin red ni claves). El artefacto de análisis
`prueba-tts-v42-respuesta.bin` (47.231 B, crudo) y
`prueba-tts-v42.mp3` (34.944 B, decodificado) quedan en la raíz del
clon como evidencia; **NO van en el ZIP** (audio generado en la
prueba, no parte del clon).

## Pendiente

- OpenAI (`OPENAI_API_KEY`, STT gpt-4o-transcribe + realtime) y
  xAI (`XAI_API_KEY`, realtime) siguen sin llegar: sin ellas no hay
  prueba real de STT/realtime contra el clon. Quedan para v43.
- Canje real B271/B272 (Discord/Twitch) sin ejercitar: faltan los
  client secrets en el entorno del clon + redirect URIs propias
  registradas + un `code` real de un flujo OAuth (un solo uso).
