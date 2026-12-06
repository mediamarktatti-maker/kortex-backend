# Captura navegador cloud — estado para v33 (20:16 CET, 2026-12-06)

- **Captura autenticada por navegador FRACASADA (20:13 CET):** el navegador
  cloud no puede ejecutar JavaScript en la página (sin DevTools, sin
  consola); token Clerk inalcanzable; ninguna llamada autenticada pudo
  hacerse.
- **Chrome (device) TAMPOCO puede (20:16 CET):** mismo bloqueo (sin
  DevTools, sin consola, sin barra de direcciones). Ruta de captura por
  navegador AGOTADA en los 3 navegadores. El login de javier sí quedó
  activo en su Chrome (verificado por redirección del sign-in). La consola
  manual tampoco serviría: el backend exige X-API-Key global además del
  token Clerk y esa clave no se puede poner en un snippet.
- **Única ruta que queda para las respuestas autenticadas Pro:**
  Tailscale+SSH en su PC con la app de escritorio logueada (plan dado
  19:52, sin confirmar). No es parte de v33 salvo que javier lo pida.
- **Datos rescatados por navegación directa (20:13 CET) y VERIFICADOS EN
  VIVO por el coordinador v33 (19:16:32 UTC):**
  - `GET /health` backend real → 200, 71 B,
    `{"status":"ok","api_version":"v1","uptime_s":19249,"release":"fc04fdd"}`
    (release NUEVO; uptime 5 dígitos porque el backend se redesplegó
    ~13:55 UTC; en la captura total era 226945/72 B con release 8effdc3).
  - `GET /widgets/health` backend real SIN clave → 401, 38 B,
    `{"ok":false,"error":"MISSING_API_KEY"}` (la puerta global cubre
    esta ruta en el host backend).
  - `GET /widgets/health` backend real CON clave fallback (sonda de solo
    lectura, clave solo en memoria) → 404 NestJS, 86 B,
    `{"message":"Route GET:/widgets/health not found","error":"Not Found","statusCode":404}`,
    sha `f7f72b21`.
  - Host widgets `dexter-widgets.up.railway.app/widgets/health` → 404
    `{"status":"error","code":404,"message":"Application not found"}`
    (el servicio widgets separado parece dado de baja).
  Evidencia en `captura-navegador-v33/` (headers + bodies reales).
  Parche v33: release `/health` 8effdc3 → fc04fdd; `/widgets/health`
  deja de estar exenta de la puerta y pasa a 404 NestJS con clave
  (el cuerpo 81 B del servicio widgets queda documentado como
  observado en la captura total H05/H06, servicio hoy inalcanzable).
- Perfil Clerk de javier: solo Google conectada, sin teléfono, sin
  contraseña (dato del navegador, 20:13 CET).
