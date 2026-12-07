# Kortex backend — despliegue GitHub → Railway

Backend del clon Dexter **v89** (308 endpoints, tests 133/133 PASS),
preparado para Railway. Repositorio:
**https://github.com/mediamarktatti-maker/kortex-backend** (rama `main`).

> **RECONSTRUIDO, no el backend real de Dexter.** Reimplementación
> (Python 3 stdlib + SQLite) del comportamiento observado del backend
> real. El código fuente original, el backend real y su base de datos
> no existen en público. Ver `README.md` (el README de la v89).

## Qué hay en este repo

- `server.py` + `auth/`, `realtime/`, `spec/`, `tests/`, `tools/`, `datos/`,
  `cliente-local/`, `captura-pro/`, `captura-navegador-v33/`, `docker/`,
  `schema.sql`, `endpoints.json`, `ota-manifest.json` y los informes
  `informe-vN.md` / `ENTRADA-vN.md` de cada versión (hasta v89).
- `docs-servicios/` solo con 3 documentos de verificación
  (`verificacion-clerk-v41.md`, `verificacion-tts-inworld-v42.md`,
  `integracion-kortex-v41.md`): los necesitan `test_70`/`test_71`.
  **Sin secretos** — solo presencia/longitud/prefijo/huellas sha256 e
  IDs públicos por diseño. El resto de `docs-servicios/` queda fuera
  (contiene `.env*` y `zip/` con ficheros de servicio).
- `railway.json` (builder Dockerfile, healthcheck `/health`),
  `Dockerfile` (python:3.12-slim, sin dependencias),
  `Procfile` (alternativa Nixpacks), `.env.example`, `.gitignore`.

## Exclusiones (a propósito, no es un descuido)

- `replay-v11/` (14,5 MB): resultados de replay por versión (v20–v89).
  Historial de verificación, no código. El replay de la v89 queda
  documentado en `informe-v89.md`.
- `feed-clerk-v*/` (21 carpetas): informes de sondeo feed/Clerk por
  versión. También historial, no código.
- Sin estas dos, el árbol pesa **~11,4 MB** (563 archivos) y cabe de
  sobra en el límite de 16 MiB por push del conector GitHub.

## Cambio Railway en `server.py` (el único cambio de código vs v89)

La v39 escuchaba solo en `127.0.0.1:18080` con `DEXTER_CLON_HOST` /
`DEXTER_CLON_PORT`. Ahora acepta además las variables estándar de
Railway, sin tocar el comportamiento local:

```python
HOST = os.environ.get("DEXTER_CLON_HOST", os.environ.get("HOST", "127.0.0.1"))
PORT = int(os.environ.get("DEXTER_CLON_PORT", os.environ.get("PORT", "18080")))
```

- En local, sin variables: sigue en `127.0.0.1:18080`.
- En Railway: la plataforma inyecta `PORT` y el `Dockerfile`/`Procfile`
  fija `HOST=0.0.0.0`. El `print` de arranque ya no dice "solo localhost".

## Arranque en local

```bash
python3 server.py
# o con bind explícito:
HOST=0.0.0.0 PORT=18081 python3 server.py
curl http://127.0.0.1:18081/health
# {"status":"ok","api_version":"v1","uptime_s":...,"release":"fc04fdd"}  (72 B)
```

Tests: `python3 tests/run_tests.py` (133/133 en v89, verificado en
este árbol antes del push).

## Despliegue en Railway (GitHub → Railway)

### Opción A — servicio conectado al repo (recomendada)

1. Railway → **New Project** → **Deploy from GitHub repo** →
   `mediamarktatti-maker/kortex-backend` (rama `main`).
2. Railway detecta `railway.json` + `Dockerfile` y construye.
   Cada push a `main` redespliega solo.
3. **Settings → Networking → Generate Domain**: da la URL pública
   `https://<servicio>.up.railway.app`.
4. Comprueba: `curl https://<servicio>.up.railway.app/health` → 200,
   72 B, `{"status":"ok",...,"release":"fc04fdd"}`.

### Opción B — despliegue directo con la CLI

```bash
railway login --token "$RAILWAY_TOKEN"   # el token nunca va en el repo
railway link                              # vincula el proyecto/servicio
railway up                                # sube este directorio y despliega
```

## Variables de entorno en Railway (¡imprescindible ponerlas tú!)

**Service → Variables.** Solo la publishable key de Clerk es pública
por diseño; TODO lo demás son secretos y van solo en el dashboard de
Railway, **nunca en el repo ni en el chat**:

| Variable | Obligatoria | Nota |
|---|---|---|
| `CLERK_PUBLISHABLE_KEY` | Sí (login) | Pública por diseño (`pk_test_…` dev). |
| `CLERK_SECRET_KEY` | Sí (login/JWT) | Secreta. Sin ella no se verifican JWT ni la Backend API de Clerk. |
| `TELEGRAM_BOT_TOKEN` | Para Telegram | Bot @kortex_copilot_bot. |
| `DISCORD_CLIENT_ID` / `DISCORD_CLIENT_SECRET` | Para Discord | App Kortex AI. |
| `TWITCH_CLIENT_ID` / `TWITCH_CLIENT_SECRET` | Para Twitch | App Kortex. |
| `KICK_CLIENT_ID` / `KICK_CLIENT_SECRET` | Para Kick | App KortexAI. |
| `INWORLD_API_KEY` | Para TTS | Voces Inworld. |
| `OPENAI_API_KEY` | Para STT | gpt-4o-transcribe. |
| `XAI_API_KEY` | Para realtime | grok-voice-latest. |

Sin estas claves el servicio arranca igual en modo local: los
endpoints de voz responden 501 "sin clave configurada" y Clerk no
verifica JWT (modo desarrollo).

## Límites conocidos en Railway

- **SQLite efímera**: `dexter-clon.db` se crea al arrancar dentro del
  contenedor y se pierde en cada redespliegue. Para persistencia real
  haría falta un volumen de Railway o Postgres (no incluido en v39).
- **Sin directorio OTA**: el feed OTA extraído (52 MB, 364 archivos)
  no está en el repo; `/updater/files/*` responde 404 y el manifiesto
  se sirve desde `ota-manifest.json` (65.621 B, sobre firmado).
- **Sin claves de voz**: ver tabla de variables.
