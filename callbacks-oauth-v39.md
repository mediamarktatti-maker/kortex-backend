# Callbacks OAuth Discord y Twitch — clon Dexter backend v39

**RECONSTRUIDO, no el backend real.** Bloque 2 de v39: los callbacks
OAuth de Discord y Twitch, pegados por javier 2026-12-06 23:21 y
23:26 CET (URLs del backend real en vivo). Entran en el router como
**B271 y B272, documentados `sin_implementar`, sin respuesta
inventada**. Fuente de la lista de scopes:
`ENTRADA-v26-captura.md` (mtime 22:27, posterior a v38 — en v38 no
estaba verificada; ver §3).

## 1. B271 — `GET /discord/oauth/callback` (raíz, sin /v1)

- Parámetros de query observados: `code`, `state`, `iss`
  (discord.com), `guild_id`, `permissions`.
- Flujo: el cliente llama a `B86 GET /v1/discord/oauth/start` (ya en
  el contrato) para obtener la URL de autorización de Discord; tras
  autorizar, Discord redirige al backend a este callback.
- El callback canjea el `code` con Discord en servidor (necesita el
  client secret de la app de Discord de Dexter, no disponible) y
  vincula la cuenta + el servidor (guild) y sus permisos.
- **El `code` es de un solo uso y caduca en ~10 min; NO se reproduce
  ni se guarda ningún valor (ni code, ni state, ni guild_id). No
  reintentable.**
- Respuesta: **sin respuesta observada** (solo la URL pegada por
  javier). El clon NO inventa una respuesta: la ruta no tiene
  `local_path` y cae en el 404 NestJS.

## 2. B272 — `GET /auth/twitch/callback` (raíz, sin /v1)

- Parámetros de query observados: `code`, `scope`, `state`.
- Flujo: el cliente llama a `B78 POST /v1/auth/twitch/login-url` (ya
  en el contrato) para obtener la URL de autorización de Twitch; tras
  autorizar, Twitch redirige al backend a este callback.
- El callback canjea el `code` con Twitch en servidor (necesita el
  client secret de la app de Twitch de Dexter, no disponible).
- **El `code` es de un solo uso y caduca en ~10 min; NO se reproduce
  ni se guarda ningún valor (ni code, ni state). No reintentable.**
- Respuesta: **sin respuesta observada**. El clon NO inventa una
  respuesta: la ruta no tiene `local_path` y cae en el 404 NestJS.

### Lista exacta de 32 scopes que Dexter pide a Twitch

Nombres de permisos públicos, no secretos. Verificada en
`ENTRADA-v26-captura.md` (ver §3). La lista es la que el clon usa
para documentar la integración de Twitch (B78/B80 login-url,
B90/B91, B113/B114); ningún scope es una credencial.

user:read:email, moderation:read, moderator:read:chatters, chat:read, chat:edit, channel:read:subscriptions, channel:manage:broadcast, channel:read:editors, moderator:manage:banned_users, moderator:manage:chat_messages, moderator:manage:chat_settings, channel:manage:vips, channel:read:vips, clips:edit, channel:edit:commercial, moderator:read:moderators, channel:manage:raids, moderator:manage:announcements, channel:bot, bits:read, moderator:read:followers, channel:moderate, moderator:read:blocked_terms, moderator:read:unban_requests, moderator:read:warnings, moderator:read:vips, channel:manage:moderators, channel:manage:predictions, channel:read:predictions, channel:manage:schedule, channel:read:goals, channel:read:hype_train

## 3. Verificación de la lista de scopes (corrección de v38)

En v38 la lista quedó citada como anotada en
`ENTRADA-v26-captura.md` pero **NO VERIFICADA**: ese fichero tenía
mtime 21:13 (anterior a las URLs de las 23:21/23:26 CET) y no
contenía ni "callback" ni la lista de scopes — por eso no se listó
ningún scope en v38. En v39 el fichero tiene mtime 22:27 y
**SÍ contiene la lista exacta de 32 scopes** (sección 5, "Lista
exacta de 32 scopes que Dexter pide a Twitch") y la sección 4 del
callback de Discord. Verificado por `grep -c` (11 menciones de
"callback"/"scope") y lectura completa del fichero. La lista de
arriba es copia literal de ese fichero (32 nombres, mismo orden).

## 4. Por qué la rama `_local_path` es por ruta exacta (no por prefijo)

`_local_path` gana una rama para las dos rutas exactas
(`/discord/oauth/callback` y `/auth/twitch/callback`) que devuelve
la ruta sin prefijo `/v1`. NO se usan prefijos genéricos
`/discord/` ni `/auth/`: `B86 /discord/oauth/start` y
`B78 /auth/twitch/login-url` + `B80 /auth/kick/login-url` ya
enrutan bajo `/v1/` (`/v1/discord/oauth/start`,
`/v1/auth/twitch/login-url`, `/v1/auth/kick/login-url`) y un
prefijo genérico las rompería. La rama queda **dormida** mientras
B271/B272 sean `sin_implementar` (el early-return de
`sin_implementar` devuelve `None` antes de llegar a ella) y
documenta el enrutado para cuando dejen de serlo — como el
`/public/` de B270 en v38. test_69 fija que B78/B80/B86 no cambian
de ruta local.

## 5. Qué queda NO VERIFICADO

- La respuesta real de ambos callbacks (redirect con qué cuerpo /
  status / Location): no observada; solo la URL de entrada.
- El intercambio `code` → token con Discord/Twitch: exige los
  client secrets de Dexter; no observable sin ellos.
- Si el backend valida `state`/`iss`/`guild_id`/`permissions` y
  cómo: no observable sin una captura del callback.
