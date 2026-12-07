# Integración Kortex AI — v41

Fecha: 2026-12-07. Base: `docs-servicios/INFORME-servicios.md`
(analizador, 5/6 servicios verificados en vivo, solo lectura) +
`docs-servicios/verificacion-clerk-v41.md` (Clerk verificado en vivo).
**Ningún valor secreto aparece en este documento: solo nombres de
variables de entorno, IDs públicos por diseño y huellas sha256.**

## 1. Estado por servicio

| Servicio | Verificación | Identidad pública | Estado en v41 |
|---|---|---|---|
| Telegram | APTO — `getMe` 200 | Bot @kortex_copilot_bot ("Kortex Copilot") | Cableado (presencia en `/__clon/info`) |
| Discord | APTO — grant 200 + `/oauth2/@me` 200 | App Kortex AI | Cableado: B271 canje real tras clave |
| Twitch | APTO — grant 200 + `validate` 200 | Client ID confirmado (nombre de app por confirmar) | Cableado: B272 canje real tras clave; scopes unión 35 |
| Kick | APTO — grant 200 + `categories` 200 | App KortexAI (creada 6 dic 2026) | Cableado (presencia en `/__clon/info`) |
| Inworld | APTO — `GET /tts/v1/voices` 200, 447 voces | — | Cableado desde v17 (`INWORLD_API_KEY` → TTS real) |
| Clerk | **APTO — Backend API 200** | App `app_3N719bM3IxLlBwCaod23BVg2qfc`, instancia `ins_3N719aulnRvgItgvm0SCtAG6WaR`, `development`, 100 usuarios máx. | **Completo en v41** (ver §2) |
| OpenAI | — | — | Pendiente (mock local) |
| xAI | — | — | Pendiente (mock local) |

## 2. Clerk — completo en v41

- Publishable key (`pk_test_`, desarrollo, 60 caracteres): confirmada
  por javier en el chat 2026-12-07 00:25 CET — es la MISMA que ya
  estaba en `clerk.txt`. Es pública por diseño.
- Secret key (`sk_test_`, desarrollo, 50 caracteres): llegó
  2026-12-07 00:29 CET (chat) y 00:30 CET (`clerk.txt` actualizado,
  283 líneas, md5 `fcf3fe6b…`). Huella sha256 `32a99b633cce3e3d…`:
  **la misma clave en `.env.clerk` y en `clerk.txt`, no una rotación**.
- Verificación solo-lectura (ver `verificacion-clerk-v41.md`):
  `GET https://api.clerk.com/v1/instance` → **200**,
  `object: instance`, instancia `ins_3N719aulnRvgItgvm0SCtAG6WaR`,
  `environment_type: development`, `max_allowed_users: 100`.
- Con ella ya son posibles de verdad: verificar JWTs y llamar a la
  Backend API. El clon sigue en modo desarrollo hasta que el operador
  exporte `CLERK_SECRET_KEY` (nunca en código ni ZIPs).
- **Recomendación pendiente (javier): rotar esta secret key en el
  Dashboard de Clerk, porque pasó por el chat; enviar la nueva como
  archivo, nunca por chat.**

## 3. Qué cablea v41 (código)

- **`/__clon/info` → `claves_configuradas`**: 15 variables (solo
  booleanos, nunca valores): las 4 de v17–v40 (`OPENAI_API_KEY`,
  `INWORLD_API_KEY`, `XAI_API_KEY`, `CLERK_SECRET_KEY`) + 11 nuevas
  (`CLERK_PUBLISHABLE_KEY`, `CLERK_APP_ID`, `TELEGRAM_BOT_TOKEN`,
  `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`, `DISCORD_PUBLIC_KEY`,
  `DISCORD_BOT_TOKEN`, `TWITCH_CLIENT_ID`, `TWITCH_CLIENT_SECRET`,
  `KICK_CLIENT_ID`, `KICK_CLIENT_SECRET`). Sin claves en el entorno,
  las 15 son `false` (test_25/test_70).
- **B271/B272 implementados (`501_sin_clave`)**: `GET
  /discord/oauth/callback` y `GET /auth/twitch/callback` ya no son
  `sin_implementar`. Sin `?code=` → 400 `bad_body` (reconstruido; la
  respuesta real no se observó). Sin client secret/id configurados →
  501 `sin_clave_configurada` (patrón `_voz_con_clave`). Con
  `DISCORD_CLIENT_SECRET`+`DISCORD_CLIENT_ID` (o `TWITCH_*`) → POST
  real al token endpoint del proveedor (`discord.com/api/oauth2/token`,
  `id.twitch.tv/oauth2/token`); en éxito 200 con resumen SIN tokens
  (los tokens nunca se devuelven ni se registran); en fallo del
  upstream → 502 `upstream_error`. Los tokens **no se persisten en
  v41** (TODO: guardarlos cifrados en BD al verificar el flujo
  completo con redirect URI propia registrada).
- **Puerta X-API-Key**: los dos callbacks quedan exentos (como
  `/health`): Discord/Twitch redirigen un navegador, sin cabeceras
  de API. Verificado en test_70 (sin clave → 400, no 401).
- **`TWITCH_SCOPES_UNION` (35 scopes)**: constante en `server.py`
  y en `/__clon/info` (`twitch_scopes_union` + `twitch_scopes_polls`
  opcionales). Unión recomendada por el analizador (§3.5): 30 comunes
  Dexter/Kortex + `channel:bot` + `moderator:read:moderators` (solo
  Dexter) + `user:write:chat` + `user:bot` + `channel:read:moderators`
  (solo Kortex). Opcionales de encuestas Kortex: `channel:manage:polls`,
  `channel:read:polls` (37 con polls).
- **Ya cableado antes de v41 (sin cambio)**: TTS Inworld real tras
  `INWORLD_API_KEY` (v17, modelo `inworld-tts-1.5-mini`, voz Mark);
  STT OpenAI real tras `OPENAI_API_KEY` (B108); realtime xAI real
  tras `XAI_API_KEY` (B109); todos con 501 `sin_clave_configurada`
  sin la clave.
- **No cableado en v41 (falta la clave o la configuración)**:
  Telegram `getMe` al arrancar (solo presencia; la llamada real se
  hace cuando el operador exporte `TELEGRAM_BOT_TOKEN` — el endpoint
  `/telegram/status` sigue el mismo patrón 501); Kick OAuth completo
  (falta redirect URI propia); Discord bot token (no está en el zip).

## 4. Cómo operar (para javier)

```bash
# En el host del clon, NUNCA en el codigo ni en ningun ZIP:
export CLERK_PUBLISHABLE_KEY=pk_test_...
export CLERK_SECRET_KEY=sk_test_...
export CLERK_APP_ID=app_...
export DISCORD_CLIENT_ID=... DISCORD_CLIENT_SECRET=... DISCORD_PUBLIC_KEY=...
export TWITCH_CLIENT_ID=... TWITCH_CLIENT_SECRET=...
export KICK_CLIENT_ID=... KICK_CLIENT_SECRET=...
export TELEGRAM_BOT_TOKEN=...
export INWORLD_API_KEY=...   # valor = la linea base64 de inword.txt, sin decodificar
# Cuando lleguen: export OPENAI_API_KEY=... XAI_API_KEY=...
# Opcional: DISCORD_REDIRECT_URI / TWITCH_REDIRECT_URI / KICK_REDIRECT_URI
#   = https://<host-del-clon>/discord/oauth/callback etc. (registrarlas
#   antes en cada portal; NO usar las de Dexter).
```

Verificar sin exponer valores: `GET /__clon/info` → `claves_configuradas`
(solo booleanos). La verificación completa de Clerk está en
`verificacion-clerk-v41.md` (Backend API 200).

## 5. Pendiente de javier

1. **Rotar la `CLERK_SECRET_KEY`** (pasó por el chat) y enviar la
   nueva como archivo.
2. **Registrar las redirect URIs del clon** en Discord, Twitch y Kick
   (apuntando al host del clon, NO a Dexter).
3. **Confirmar en el Twitch Developer Console que el Client ID es el
   de la app de Kortex** (el archivo no trae el nombre; la página
   pegada es de Dexter Forge).
4. Definir los **scopes OAuth de Discord** (el archivo no lista
   ninguno; Dexter usa al menos `identify` + `guilds`) y el **bot
   token** si el clon debe actuar como bot.
5. **OpenAI + xAI**: siguen sin llegar (STT `gpt-4o-transcribe`,
   realtime xAI). Cuando lleguen: llamada mínima de identidad
   (`GET /v1/models` en ambos) y cableado como en v17.
6. Confirmar que la key Inworld tiene acceso al modelo
   `inworld-tts-1.5-mini` y a la voz Mark (la lista de 447 voces lo
   confirmará al cablear).
