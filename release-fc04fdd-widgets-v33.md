# Release fc04fdd + puerta en /widgets/health — clon Dexter backend v33

**RECONSTRUIDO, no el backend real.** Bloque 1b de v33: datos
rescatados por navegación directa (20:13 CET, 2026-12-06) y
**verificados en vivo por el coordinador v33 con curl**
(2026-12-06 19:16:32 UTC). Evidencia en `captura-navegador-v33/`
(headers + bodies reales) y `captura-navegador-v33.md`.

## 1. El backend real cambió desde la captura total: release `fc04fdd`

`GET https://dexter-backend-prod.up.railway.app/health` (sin clave,
exento de la puerta):

- 2026-12-06 19:16:32 UTC → **200, 71 B**,
  `{"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}`.
- En la captura total (2026-12-06) era 200, 72 B, uptime 226945,
  release `8effdc3`. El release cambió y el uptime se reinició: el
  backend se redesplegó ~13:55 UTC (uptime 19049 s a las 19:13 UTC,
  19249 s a las 19:16:32 UTC — coherente).
- El cuerpo real mide ahora **71 B** (uptime de 5 dígitos) frente a
  los 72 B de la captura total (uptime de 6 dígitos). El clon sigue
  generando uptime de 6 dígitos desde su propio arranque (72 B):
  el uptime exacto del real no es reproducible (documentado desde
  v4) y volverá a 6 dígitos en ~22 h; la forma es la misma.
- **Parche v33:** release del clon `8effdc3` → **`fc04fdd`** (el
  literal de 7 caracteres no cambia la longitud del cuerpo del
  clon: sigue 72 B). Tests actualizados (`test_01`, `test_41`).

## 2. `/widgets/health` en el host backend: puerta + 404 NestJS

El clon eximía `/widgets/health` de la puerta global y servía 200,
81 B (cuerpo H05/H06 observado en la captura total en el servicio
widgets, otro host). Verificación en vivo 2026-12-06 19:16:32 UTC:

- `GET /widgets/health` en el host backend **SIN clave → 401,
  38 B**, `{"ok":false,"error":"MISSING_API_KEY"}` — la puerta
  global cubre esta ruta en el host backend.
- `GET /widgets/health` en el host backend **CON clave fallback
  (sonda de solo lectura, clave solo en memoria) → 404 NestJS,
  86 B**, `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`,
  sha256[:8] `f7f72b21` — la ruta NO existe en el host backend.
- Host widgets `dexter-widgets.up.railway.app/widgets/health` →
  **404 `{"status":"error","code":404,"message":"Application not found"}`**
  (`x-railway-fallback: true`): el servicio widgets separado parece
  dado de baja; su cuerpo 81 B ya no es observable en vivo.

**Parche v33:** el clon modela el host backend, así que
`/widgets/health` deja de estar exenta de la puerta y deja de servir
el cuerpo 81 B: sin clave → 401 `MISSING_API_KEY` 38 B; con clave →
404 NestJS 86 B (sha `f7f72b21`). El cuerpo 81 B queda documentado
como observado en la captura total H05/H06 (servicio hoy
inalcanzable) en `salud-exacta-v4.md` y en este documento; la
función `widgets_health_body()` se elimina del clon.

**Efecto en el replay:** H05/H06 pasan de CLASE a DIVERGENTE en
strict (el sondeo de referencia es del host widgets, hoy muerto;
el clon ahora coincide con el host backend en vivo). El conteo
strict pasa de 272/3/3/18 a 272/1/5/18 — cambio deliberado con
evidencia, no regresión. H01 sigue CLASE (uptime no reproducible).

## 3. Captura autenticada por navegador: ruta AGOTADA

- Navegador cloud **FRACASÓ 20:13 CET**: no puede ejecutar
  JavaScript en la página (sin DevTools, sin consola); token Clerk
  inalcanzable; ninguna llamada autenticada pudo hacerse.
- Chrome (device) **TAMPOCO puede (20:16 CET)**: mismo bloqueo (sin
  DevTools, sin consola, sin barra de direcciones). El login de
  javier sí quedó activo en su Chrome (verificado por redirección
  del sign-in). La consola manual tampoco serviría: el backend exige
  X-API-Key global además del token Clerk y esa clave no se puede
  poner en un snippet.
- **Única ruta que queda para las respuestas autenticadas Pro
  (AutoBlur, billing, entitlements, templates, /v1/me, C07,
  screen-watch): Tailscale+SSH en su PC con la app de escritorio
  logueada** (plan dado 19:52, sin confirmar). No es parte de v33
  salvo que javier lo pida. B265–B269 + C07 + B178 siguen
  `sin_implementar` con evidencia.
- Perfil Clerk de javier (dato del navegador, 20:13 CET): solo
  Google conectada, sin teléfono, sin contraseña.
