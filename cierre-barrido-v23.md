# Cierre del barrido de cobertura, 2ª parte — colas de v21 §2.3 (v23)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v22
§8: las demás colas de v21 §2.3, clasificadas pero no re-verificadas
una por una en v22.

## Las colas, una por una (renderer 3.5.4)

**131 ocurrencias únicas de literales + 3 de `XLe` + 1 de Sentry
`/api` = 135 contextos extraídos** (detalle en
`revision-v23/informe-revision-v23.md`,
`revision-v23/contexto-colas-v23.txt`,
`revision-v23/recuentos-colas-v23.json`). Ninguna es una llamada fetch
real sin cubrir:

- **Internos Clerk (12 literales, 22 occ., index L6577–6580):
  12/12.** 16 occ. son C06 (vía `Ke._fetch` del SDK Clerk, nunca
  `nn()`), 1 es C07 (`/commerce/products`, `getPlans`). Las 5
  restantes son colas Dexter/UI: `/sessions"` L741 → **B232/B233**
  (`/designer/sessions`), `/create"` L1870 → **B153**
  (`/timers/create`), `/settings`` L741 → **B250** (PATCH
  `/designer/elements/{id}/settings`), `/settings":` L5914 → clave
  lazy de React Router.
- **Colas de literales cubiertos (20 literales, 35 occ.): 20/20.**
  Cada una es la cola de una llamada `nn()`/`Rt()`/`Qj()`/`zo()`/
  `ma()`/`Ba()`/`Dt()`/`au()` ya en el router (p. ej. `/state"` →
  B114/B139/B135, `/usage"` → B98/B110, `/runs"` → B180/B170,
  `/account"` → N01, `/report"` → B94/B175, `/settings"` → B08 +
  7 UI).
- **Allowlist `XLe`: SIN CAMBIOS.** Exactamente
  `["/orchestrator/","/realtime/","/execute/","/designer/"]`
  (index L730); 2 ocurrencias reales (definición + uso en
  `onPlanLimit`); la 3ª es un falso positivo dentro de un blob
  base64 en L5914.
- **Artefactos RegExp: 4/4, 0 rutas.** Tres son RegExp literales
  (`/chat/i`, `/discord/`, `/discord/i`). El cuarto
  (`/streams"{}.startsWith`) no tiene forma cruda: es un artefacto
  del propio escáner v21 (ternario de `RRt` en L5914).
- **14 webp `/game/shoot-dexter/*`: assets, 0 fetch al backend.**
  Mapa de imports Vite `Mo` (14 claves) + mapa de sheets (14
  `file:`) en `ShootDexterPage` L1; 108 webp en `dist/assets`.
  Precisión: sí pasan por `fetch()`, pero de la URL local del mapa
  de imports → `createImageBitmap` (asset estático same-origin).
- **Sentry `/api` L756: SDK Sentry.** `Y6e()`/`Q6e()` construyen
  `${host}/api/${projectId}/envelope/` → **T01/T02**. `/api"` con
  comilla de cierre tiene 0 ocurrencias en todo el index.
- **Bare de navegación (59 nuevas + 9 compartidas): todas UI**,
  salvo 2 colas API ya cubiertas (`/rewards/chat` → **B193**,
  `/integrations/settings` → **B08**).

**Cero endpoints nuevos.** B270 y C08 verificados libres en los tres
ficheros, no asignados.

## Precisiones a v21 §2.3 (documentación, sin cambio de IDs)

- (a) `/sessions"`: 2/5 occ. son Dexter (B232/B233), no Clerk.
- (b) `/settings``: no es Clerk, es B250.
- (c) `/settings"` conflaba tres literales distintos (`/settings'`
  L6580 Clerk, `/settings`` L741 B250, `/settings"` 8 occ.: B08 +
  7 UI).
- (d) `/streams"{}.startsWith` no es artefacto RegExp sino del
  escáner.
- (e) `/create"`: solo 1/2 occ. es Clerk; la otra es B153.
- (f) `/state"`: AppShell es B114 (no B121); `/polls/state` B139,
  `/giveaways/state` B135.
- (g) `/usage"` L730 es B98, solo L1400 es B110.
- (h) Los webp sí usan `fetch()` local.

Nota estructural: `spec/endpoints.json` (295) no lleva la familia N;
**N01** (`POST /access/account`) existe solo en `endpoints.json` y
`endpoints-estado.json` (305). No es discrepancia de este bloque.

## Silencio ≥189 s: matiz de medida en v23 (no regresión)

Sesión packed 3.5.4 vs clon v22, ventana de 185 s (DUR=185): método
fin.txt − último POST da **(a) [188,14, 189,14] s** y
**(b) [187,51, 188,51] s** — el límite inferior queda <189 s en ambas
pasadas, así que el literal ≥189 s **no queda establecido en v23**.
No es un cambio del clon ni del cliente: cero peticiones tras el
último POST durante toda la ventana de 185 s en ambas pasadas,
Electron vivo en los 13 muestreos de cada pasada. Causa: el último
POST cayó en +9,347 s (a) / +10,089 s (b) desde proxy_start, frente
a +8,313 s / +7,470 s en v22 (jitter de arranque; spawn→1ª consulta
~5,2 s / ~5,9 s vs 3,8 s en V22b). Con DUR=185 el margen del método
es de ~1 s, así que un arranque lento lo rompe. El cierre "≥189 s"
de v22 era correcto para v22, pero depende del jitter de arranque y
no es un invariante del clon. **Propuesta para v24: DUR=190** para
restablecer ~5 s de margen. Detalle en
`cliente-local/sesion-v23/informe-sesion-v23.md` §3.2.
