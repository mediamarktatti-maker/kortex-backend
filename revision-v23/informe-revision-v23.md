# Informe revisión v23 — BLOQUE 3: cierre del barrido, segunda parte (las demás colas de v21 §2.3)

**RECONSTRUIDO, no el backend real.** Trabajo del BLOQUE 3 de la v23 del
clon Dexter (`~/workspace/dexter-clon/`), 2026-12-06 ~16:41–17:05 CET.
Nada entregado a javier. **Ningún fichero de producción del clon tocado**
(no se editaron `server.py`, `endpoints.json`, `spec/endpoints.json` ni
`endpoints-estado.json`): todo el trabajo está bajo `revision-v23/`.

## 0. Veredicto

**Cero endpoints nuevos. Las colas de v21 §2.3 quedan verificadas una por
una con código literal: 131 ocurrencias únicas de literales + 3 de `XLe`
+ 1 de Sentry `/api` (135 contextos extraídos), y ninguna es una llamada
fetch real sin cubrir.**

- **Tarea 1 — internos Clerk: 12/12 CONFIRMADOS.** 22 ocurrencias en
  total; 16 son internas del SDK Clerk bajo **C06**, 1 es **C07**
  (`/commerce/products`), y las 5 restantes son colas que resultaron
  ser llamadas Dexter ya cubiertas (B232/B233, B153, B250) o UI de
  React Router. Precisión a v21: `/sessions"` y `/settings`` NO son
  solo Clerk (ver §5).
- **Tarea 2 — colas de literales cubiertos: 20/20 CONFIRMADAS.** 35
  ocurrencias; cada una
  es la cola de una llamada `nn()`/`Rt()`/`Qj()`/`zo()`/`ma()`/`Ba()`/
  `Dt()`/`au()` ya en el router, con su ID verificado en
  `endpoints.json`. Dos precisiones: `/state"` en AppShell es **B114**
  (no B121) y `/usage"` en L730 es **B98** (no B110).
- **Tarea 3 — allowlist `XLe`: SIN CAMBIOS.** Exactamente
  `["/orchestrator/","/realtime/","/execute/","/designer/"]` (index
  L730), idéntica a v21; 2 ocurrencias reales (definición + uso en
  `onPlanLimit`); la 3ª coincidencia de texto es un falso positivo
  dentro de un blob base64 en L5914.
- **Tarea 4 — artefactos RegExp: 4/4 clasificados, 0 rutas reales.**
  Tres son RegExp literales (`/chat/i`, `/discord/`, `/discord/i`);
  el cuarto (`/streams"{}.startsWith`) **no tiene forma cruda**: es un
  artefacto del propio escáner v21 (ternario de `RRt` + `:` como
  PATH_CHAR + normalización `:t` → `{}`), no un RegExp ni una ruta.
- **Tarea 5 — 14 webp: CONFIRMADO assets, 0 fetch al backend.** Los 14
  están en el mapa de imports Vite de `ShootDexterPage` L1
  (`../assets/game/shoot-dexter/*.webp`) y en el mapa de sheets
  (`file:"dex-*.webp"`); 108 webp en `dist/assets`. Precisión: SÍ
  pasan por `fetch()`, pero del asset local empaquetado (URL del mapa
  de imports → `createImageBitmap`), no del backend.
- **Tarea 6 — Sentry `/api` L756: CONFIRMADO SDK Sentry.** `Y6e()`/
  `Q6e()` construyen `${host}/api/${projectId}/envelope/` → **T01/T02**.
  `/api"` (con comilla de cierre) tiene **0** ocurrencias en todo el
  index.
- **Tarea 7 — bare de navegación: 59 ocurrencias, todas UI** salvo 2
  colas de API ya cubiertas (`/rewards/chat` → **B193**,
  `/integrations/settings` → **B08**).
- **IDs libres re-verificados en los TRES ficheros: B270 libre, C08
  libre** (máximos B=269, C=7 en los tres). **No se propone ningún ID
  nuevo.**

## 1. Base verificada

| Fichero | Verificación |
|---|---|
| `cliente-354/exe-asar/dist/assets/index-qiTnUceY.js` | 5.506.544 B, 6.581 líneas, md5 `c0ced4cc2d9bf4731e6eb22828714ff0` (= v21; sin cambios) |
| `cliente-354/exe-asar/dist/assets/AppShell-M_Jx7ZqE.js` | md5 `32dc9ed500bb8ac07f6b1279942b86d5` |
| `cliente-354/exe-asar/dist/assets/ShootDexterPage-CV5mSe2H.js` | md5 `97ec428712233a7e0f5e2ccd6d8a6e50`, L1 de 71.917 chars |
| `endpoints.json` / `endpoints-estado.json` | 305 endpoints; B269 + N10 + C7 + W7 + U5 + T4 + R3; **B270 y C08 libres** |
| `spec/endpoints.json` | 295 endpoints (B269 + C7 + W7 + U5 + T4 + R3; **sin familia N** — ver §6); **B270 y C08 libres** |
| `revision-v21/evidencia-barrido-v21.json` | lista de 101 no cubiertos reproducida como punto de partida (§2) |

**Método:** `extraer-contexto-colas-v23.py` busca cada literal con
`str.find` en **todos** los 76 chunks JS de `dist/assets` (no solo en
las posiciones de la evidencia v21), extrae ±450 caracteres alrededor
de cada ocurrencia y redacta igual que v22: todo literal
entrecomillado de exactamente 14 caracteres se sustituye por su
sha256[:8] (11 redacciones en el fichero de contexto; **ninguna
coincide con `933ad702`**, sha de la clave fallback; 0 valores
`pk_live_`/`sk_live_` en los contextos). Cada ID citado se verificó
que existe en `endpoints.json` (y en los otros dos ficheros, salvo
N01 — ver §6). Los helpers de fetch se verificaron por su definición:
`nn()`/`Rt()`/`Qj()`/`Dt()`/`de()`/`au()` (v21/v22), `zo()`/`Ly()`/
`ma()`/`Ba()` (este bloque: los 4 piden token y ponen
`Authorization: Bearer`, i.e. wrappers de fetch al backend).
Contexto completo en `revision-v23/contexto-colas-v23.txt` (135
contextos, 150.493 B); recuentos en
`revision-v23/recuentos-colas-v23.json`.

Abreviaturas: `Ke._fetch` = cliente FAPI del SDK Clerk embebido
(`path` + `pathPrefix:"v1"`); `nn()` = constructor URL base backend;
`Rt()`/`Qj()`/`Dt()`/`ma()`/`Ba()`/`Ly()`/`zo()` = wrappers fetch con
Bearer + `...Pn()`; `au()` = wrapper workflows.

## 2. Tarea 1 — internos del SDK Clerk (región clerk-js L6573–6581)

Todas las ocurrencias caen en el index L6577–L6580 (dentro de la
región citada). 22 ocurrencias: 16 C06 + 1 C07 + 2 B232/B233 + 1 B153
+ 1 B250 + 1 UI.

| # | Literal | Occ. | Contexto / función | Cubre | Veredicto |
|---|---|---|---|---|---|
| 1 | `/checkouts"` | 2 (L6577, L6578) | `pathRoot "/me/commerce/checkouts"` (clase Checkout) y `Ke._fetch({path:"/me/commerce/checkouts",method:"POST"})` (`startCheckout`) — todo vía FAPI Clerk, nunca `nn()` | **C06** | CONFIRMADO |
| 2 | `/external_accounts"` | 3 (L6578 ×3) | `this.path()+"/external_accounts"` (mapeo `fromJSON` del usuario) y `Ke._fetch({path:"/me/external_accounts",method:"POST"})` (`createExternalAccount`) | **C06** | CONFIRMADO |
| 3 | `/payment_sources"` | 2 (L6578 ×2) | `Ke._fetch({path:"/me/commerce/payment_sources/initialize",POST})` y `"/me/commerce/payment_sources"` POST (`addPaymentSource`) / GET (`getPaymentSources`) | **C06** | CONFIRMADO |
| 4 | `/sessions"` | 5 (L741 ×2, L6577, L6578 ×2) | L741: `zo(e,"GET","/designer/sessions")` (`listSessions`) y `zo(e,"POST","/designer/sessions")` (`createSession`) — **llamadas Dexter, no Clerk**. L6577: `removeSessions()` → `_baseDelete({path:this.path()+"/sessions"})`. L6578: `pathRoot "/client/sessions"` y `"/me/sessions"` + `"/me/sessions/active"` (`hE.retrieve`) | **B232/B233** (L741) + **C06** (las 3 Clerk) | CONFIRMADO (precisión a v21: 2/5 no son Clerk, §5a) |
| 5 | `/sign_ins"` | 1 (L6578) | `pathRoot "/client/sign_ins"` (clase SignIn del SDK) | **C06** | CONFIRMADO |
| 6 | `/sign_ups"` | 1 (L6578) | `pathRoot "/client/sign_ups"` (clase SignUp del SDK) | **C06** | CONFIRMADO |
| 7 | `/totp"` | 2 (L6578 ×2) | `Ke._fetch({path:"/me/totp",POST})` (`createTOTP`), `"/me/totp/attempt_verification"` POST (`verifyTOTP`), `"/me/totp"` DELETE (`disableTOTP`) | **C06** | CONFIRMADO |
| 8 | `/products"` | 1 (L6578) | `Ke._fetch({path:"/commerce/products",method:"GET",search:{payerType…}})` (`getPlans` del billing Clerk; el prefijo `/v1/` lo añade el cliente FAPI) | **C07** | CONFIRMADO |
| 9 | `/create"` | 2 (L1870, L6580) | L6580: `hashPath: … I==="signUpUrl"?"/create":""` — construcción de URL de sign-up del SDK Clerk. L1870: `fetch(nn("/timers/create"), POST)` — cola Dexter | **C06** (L6580) + **B153** (L1870) | CONFIRMADO (precisión a v21: solo 1/2 es Clerk, §5e) |
| 10 | `/settings'` | 1 (L6580) | `'https://dashboard.clerk.com/last-active?path=commerce/settings'` — URL del dashboard Clerk dentro de un mensaje de error (`cannotRenderAnyCommerceComponent`), 0 fetch | **C06** | CONFIRMADO |
| 11 | `/settings`` | 1 (L741) | `` zo(e,"PATCH",`/designer/elements/${t}/settings`,{values:n}) `` (`saveSettings`) — **llamada Dexter, no Clerk** | **B250** | CONFIRMADO (precisión a v21: no es Clerk, §5b) |
| 12 | `/settings":` | 1 (L5914) | Mapa lazy `zs`: `"/settings":()=>oo(()=>import("./SettingsPage…"))` — clave de React Router | UI (sin ID; ruta UI) | CONFIRMADO |

## 3. Tarea 2 — colas de literales cubiertos (20 literales, 35 ocurrencias)

Cada ocurrencia es el último segmento de una llamada mayor ya en el
router. La columna "ID" se verificó en `endpoints.json` (método +
ruta exactos).

| Literal | Occ. | Llamada completa (método, helper) | ID cubierto |
|---|---|---|---|
| `/create"` | 2 | `nn("/timers/create")` POST (L1870); `"/create"` hashPath Clerk (L6580, ver T1#9) | **B153** + C06 |
| `/all"` | 1 | `fetch(nn("/timers/all"), GET)` (L1870) | **B152** |
| `/draft"` | 1 | `fetch(nn("/workflows/draft"), POST)` (L1872) | **B168** |
| `/did"` | 1 | `fetch(nn("/stream-manager/did"), POST)` (L1400) | **B120** |
| `/claimable"` | 1 | `fetch(nn("/scheduled-actions/claimable"), GET)` (L1338) | **B159** |
| `/prep"` | 1 | `fetch(nn("/stream-manager/prep"), GET)` (L730) | **B112** |
| `/state"` | 5 | `Dt(e,"/stream-manager/state", GET)` (AppShell L27); `fetch(nn("/polls/state"), GET)` (index L674 ×2); `r("/giveaways/state", GET)` y `r("/polls/state", GET)` (`pollsApi` L1 ×2) | **B114** (stream-manager/state) + **B139** (polls/state ×3) + **B135** (giveaways/state) |
| `/preferences"` | 1 | `fetch(nn("/notifications/preferences"), GET)` (L1868; en la misma línea el PUT → B151) | **B150** (+ B151) |
| `/samples"` | 1 | `fetch(nn("/wakeword/samples"), POST)` (L809) | **B177** |
| `/runs"` | 2 | `fetch(nn("/game/shoot-dexter/runs"), POST)` (L1400); `au(e,"/workflows/runs", POST)` (L1872) | **B180** + **B170** |
| `/scores"` | 1 | `fetch(nn("/game/shoot-dexter/scores"), POST)` (L1400) | **B181** |
| `/account"` | 1 | `Qj("/access/account", …)` (L1400) | **N01** (POST; en router y estado, no en spec — §6) |
| `/report"` | 2 | `fetch(nn("/execute/report"), POST)` (L749); `fetch(nn("/diagnostics/report"), POST)` (L769) | **B94** + **B175** |
| `/tool-log"` | 1 | `fetch(nn("/execute/tool-log"), POST)` (L749) | **B95** |
| `/transcribe"` | 1 | `fetch(nn("/dexter-chat/transcribe"), POST, FormData audio)` (L730) | **B108** |
| `/usage"` | 2 | `Ba(e,"POST","/dexter-chat/voice-turn/usage", …)` (L730); `fetch(nn("/realtime/usage"), POST)` (L1400) | **B98** + **B110** |
| `/summarize"` | 1 | `fetch(nn("/assistant-chat/summarize"), POST)` (L1338) | **B174** |
| `/obs-summary"` | 1 | `fetch(nn("/desktop/obs-summary"), POST)` (L674) | **B76** |
| `/stream-stats"` | 1 | `ma(e,"/stream-panel/stream-stats")` (GET por defecto de `ma`, L674) | **B133** |
| `/settings"` | 8 | `Rt("/integrations/settings", GET)` (L674); resto UI: `o("/settings")` y set `qf` (AppShell L27 ×2), `pathname.startsWith("/settings")` (SettingsPage L1), tabla de rutas `wp` (L730), mapa lazy `zs` + `zs["/settings"]` + `<Fo path="/settings">` (L5914 ×3) | **B08** (1 occ.) + UI (7 occ.) |

Precisiones respecto a v21 §2.3 (que citaba las colas sin ID
individual para `/state"`, `/usage"` y `/settings"`): el
`/stream-manager/state` de AppShell es **B114** (GET; B121 es el
catch-all POST `/stream-manager/{path}`, no este GET); el
`/dexter-chat/voice-turn/usage` de L730 es **B98**; y de las 8
ocurrencias de `/settings"`, solo 1 es API (**B08**).

**Cero llamadas fetch reales sin cubrir entre las 35.**

## 4. Tarea 3 — allowlist `XLe`: sin cambios

```js
// index-qiTnUceY.js L730
const ZLe=new Set(["interactions_exhausted","ai_analytics_exhausted","feature_not_in_plan"]),
      XLe=["/orchestrator/","/realtime/","/execute/","/designer/"]
```

- **Contenido idéntico a v21** (mismos 4 prefijos, mismo orden).
- **2 ocurrencias reales** en el index, ambas L730: la definición y
  el uso en `onPlanLimit`: `ZLe.has(i.reason)&&(XLe.some(r=>a.includes(r))||t().openUpgrade(…))`
  — es decir, si la URL que devolvió 402 contiene uno de esos
  prefijos, se abre el diálogo de upgrade. **No es una llamada**: es
  una comprobación de prefijo sobre la URL del fallo.
- La 3ª coincidencia de la cadena `XLe` (L5914) es un **falso
  positivo**: cae dentro de un blob base64 embebido (asset), no es
  código.
- El 4.º prefijo, `/realtime/`, sigue casando con el router (R01/R02);
  los otros tres (`/designer`, `/execute`, `/orchestrator`) son
  prefijos de familias del router, no rutas sueltas.

## 5. Tarea 4 — artefactos RegExp (4, 0 rutas reales)

| Literal | Occ. | Forma cruda | Clasificación |
|---|---|---|---|
| `/chat/i.test` | 1 (L730) | `/chat/i.test(`${t} ${e.source_name}`)` en `EVe()` — RegExp literal `/chat/i` + `.test()` sobre URL+nombre de fuente OBS | Artefacto RegExp (detección de fuentes de chat) |
| `/discord/.test` | 1 (L774) | `/discord/.test(t)` en `aGe()` — RegExp literal `/discord/` + `.test()` sobre texto normalizado | Artefacto RegExp (clasificación de intención) |
| `/discord/i.test` | 1 (NotchPage L754) | `/discord/i.test(e)` en `Do()` — RegExp literal `/discord/i` + `.test()` para elegir icono de app | Artefacto RegExp (icono por nombre de app) |
| `/streams"{}.startsWith` | **0 en crudo** (v21 lo listaba en L5914) | No existe el texto `/streams"${…}.startsWith` en ningún chunk. El escáner v21 lo fabricó a partir de `"/analytics/streams":t.startsWith("/music/")` (función `RRt`, L5914): `:` es un PATH_CHAR del escáner, así que tras `/streams"` continuó con `:t.startsWith`, y `norm_path` convierte `:t` en `{}` por su regla `:\w+` → `{}`. Es un artefacto **del escáner** (ternario de `RRt`), no un RegExp ni una ruta | Artefacto del escáner v21, 0 fetch |

## 6. Tarea 5 — los 14 webp de `/game/shoot-dexter/*`: assets, 0 fetch al backend

Los 14 están en `ShootDexterPage-CV5mSe2H.js` L1 (línea única de
71.917 chars), cada uno 1 ocurrencia, en dos mapas:

- **Mapa de imports Vite `Mo`** (14 claves):
  `"../assets/game/shoot-dexter/<nombre>.webp":<módulo>` — dex-angry,
  dex-ceiling-portal-bottom-exit-portal-closes, dex-confused,
  dex-fall-11-opposite-tilt, dex-fall-11-smooth,
  dex-portal-enter-first-second-face-axis-fixed, dex-sad-ears,
  dex-sitting-fall-straight-11, dex-siu, dex-six-seven, dex-thumbs-up,
  dex-waiting, dex-walking-2, dex-walking.
- **Mapa de sheets `vo`** (14 entradas): `{file:"dex-<nombre>.webp",
  frames:[…]}` — fotogramas del sprite por animación.

Verificaciones adicionales:

- **108 ficheros `.webp` en `dist/assets/`** (nombres con hash Vite,
  p. ej. `anime-CqXtZ2lQ.webp`): los assets existen en disco.
- El chunk tiene **3 `fetch(`** (no 1: el `grep -c` de una línea
  cuenta líneas, no ocurrencias): (1) `fetch(i)` donde `i` es la URL
  del módulo importado del mapa `Mo` → `createImageBitmap(await
  (await fetch(i)).blob())` — carga del sprite empaquetado,
  same-origin, asset estático; (2–3) `fetch(r)` / `fetch(i)` sobre
  assets de audio (`siu.mp3`, `sixseven.mp3`, mapa `Go`). **0 fetch
  al backend Dexter y 0 fetch a `/game/shoot-dexter/*` como ruta API.**
- Las llamadas de juego reales (`/game/shoot-dexter/board|runs|scores`)
  ya están en el router (**B179/B180/B181**) y no usan estos webp.

## 7. Tarea 6 — el `/api` de Sentry (index L756): SDK Sentry, no backend Dexter

```js
// index-qiTnUceY.js L756 (única ocurrencia de '/api' en esa línea; línea de 26.112 chars)
function Y6e(e){const t=e.protocol?`${e.protocol}:`:"",n=e.port?`:${e.port}`:"";
  return`${t}//${e.host}${n}${e.path?`/${e.path}`:""}/api/`}
function Q6e(e){return`${Y6e(e)}${e.projectId}/envelope/`}
function Z6e(e,t,n){return t||`${Q6e(e)}?${J6e(e,n)}`}
```

- Es el constructor de URL del **SDK Sentry embebido**: compone
  `${host}/api/${projectId}/envelope/` (con `sentry_key` y
  `sentry_client` en query) → el endpoint de ingest Sentry.
- Corresponde a **T01/T02** (`POST
  https://o4512096377634816.ingest.us.sentry.io/api/4512100240130048/envelope/`).
- Control: `/api"` (con comilla de cierre) tiene **0 ocurrencias en
  todo el index** — no hay ningún otro literal `/api` bare que
  clasificar.

## 8. Tarea 7 — bare de navegación (59 ocurrencias nuevas + 9 compartidas con T1/T2, todas UI salvo 2 colas)

Todos en React Router / navegación / tablas de rutas. Resumen por
literal (detalle por ocurrencia en `contexto-colas-v23.txt`; las filas
`/settings":` y `/settings"` se comparten con T1/T2, por eso la tabla
suma 68 filas para 59 ocurrencias nuevas de esta tarea):

| Literal | Occ. | Clasificación |
|---|---|---|
| `/analytics"` | 10 | UI: enlaces `to:"/analytics"` (AppShell ×2), set `qf` (AppShell), `route:"/analytics"` (NotchPage `dx_analytics`), `n("/analytics")` (botón atrás, StreamAnalyticsPage), tabla `wp` (L730), mapa lazy `zs` + `zs["/analytics"]` + `<Fo path="/analytics">` (L5914 ×3) + `g9` |
| `/chat"` | 9 | UI ×8 (nav AppShell ×2, `pathname==="/chat"` y `s("/chat?tab=dex")` en ChatPage, `d("/chat")` en TemplatesPage, tabla `wp`, mapa `zs` + `zs["/chat"]` + ruta `<Fo path="/chat">`) + **1 cola API**: `Ly(e,"/rewards/chat",t)` (L744) → **B193** POST |
| `/music"` | 11 | UI: nav AppShell ×2, `pathname==="/music"` (MusicPage), `route:"/music"` (NotchPage), `d("/music")` ×3 (PlaylistPage), tabla `wp`, mapa `zs` + `zs["/music"]` + ruta `<Fo path="/music">` |
| `/notifications":` | 1 | Mapa lazy `zs`: `"/notifications":()=>oo(()=>import("./NotificationsPage…"))` (L5914) |
| `/polls"` | 2 | UI: `"/activities/polls"` en set `qf` (AppShell) y en tabla de redirects `r2t` (L5914) |
| `/streams"` | 4 | UI: clave `"/analytics/streams"` en mapa `zs`, en `RRt` (×2) y `zs["/analytics/streams"]` (L5914 ×4) |
| `/streams":` | 2 | Misma clave `zs` `"/analytics/streams":()=>oo(...)` (L5914 ×2; es la misma entrada que `/streams"`, con `:` del objeto) |
| `/moderation"` | 1 | Redirect UI `r2t`: `["/chat/moderation","/chat?tab=moderation"]` (L5914) |
| `/analytics":` | 1 | Clave `zs` `"/analytics":()=>oo(...)` (L5914) |
| `/chat":` | 1 | Clave `zs` `"/chat":()=>oo(...)` (L5914) |
| `/music":` | 1 | Clave `zs` `"/music":()=>oo(...)` (L5914) |
| `/settings":` | 1 | Clave `zs` `"/settings":()=>oo(...)` (L5914; ver T1#12) |
| `/settings"` | 8 | Ver T2: **B08** (1 occ., `/integrations/settings`) + UI ×7 |
| `/stream-panel"` | 12 | UI: nav AppShell ×2, `Md=new Set(["/jarvis","/stream-panel"])`, set `qf`, `Cr("/stream-panel")` (navegación tras fallo de go-live), `I_=new Set(["/stream-panel"])` (AppShell L29), `route:"/stream-panel"` (NotchPage), tabla `wp`, mapa `zs` + `zs["/stream-panel"]` + ruta `<Fo path="/stream-panel">`, `const m="/stream-panel"` (`useStreamPanelActive`, comparación de `pathname`) |
| `/stream-panel":` | 1 | Clave `zs` `"/stream-panel":()=>oo(...)` (L5914) |
| `/timers"` | 2 | Redirects UI `r2t`: `["/activities/timers","/chat?tab=dex&q=timers"]` y `["/chat/timers","/chat?tab=dex&q=timers"]` (L5914) |
| `/create":` | 1 | Mismo punto de código que T1#9 (`"/create":""` en el ternario de `signUpUrl`, L6580) — **C06** |

Nota: la ruta API real `/timers/*` (B152–B155) se llama por
`nn("/timers/all|create|update|delete")`, no por estos bare; y la
llamada API real de `/stream-panel/*` (B122–B134) se sirve por los
helpers `ma()`/`nn()`, no por las rutas bare.

## 9. Propuestas de parche — NINGUNA con ID nuevo

**B270 libre y C08 libre en los tres ficheros; no se asigna ninguno.**
Motivo: las 131 ocurrencias únicas están todas clasificadas y las
llamadas reales que hay detrás ya están en el router; `XLe` no
cambia; los webp son assets locales; Sentry es T01/T02; los bare son
UI salvo B193/B08 (ya en el router).

Precisiones de documentación (sin cambio de IDs) que el coordinador
puede aplicar si lo ve útil:

- (a) v21 §2.3, fila `/sessions"`: 2 de sus 5 ocurrencias son
  llamadas Dexter a `/designer/sessions` (**B232** GET /
  **B233** POST), no internas Clerk; solo las 3 de L6577–L6578 son
  C06.
- (b) v21 §2.3, fila `/settings``: no es interno Clerk — es el PATCH
  a `/designer/elements/{id}/settings` (**B250**, index L741).
- (c) v21 §2.3, fila `/settings"`: conflaba tres literales distintos
  — `/settings'` (L6580, URL del dashboard Clerk en un mensaje de
  error, C06), `/settings`` (L741, B250) y `/settings"` (8 occ.: B08
  + 7 UI).
- (d) v21 §2.3, fila `/streams"{}.startsWith`: no es un artefacto
  RegExp — es un artefacto del propio escáner v21 (ternario de `RRt`
  en L5914: `:` es PATH_CHAR y `:t` se normaliza a `{}`).
- (e) v21 §2.3, fila `/create"`: solo 1 de sus 2 ocurrencias es
  Clerk (L6580, hashPath de sign-up, C06); la otra es
  `nn("/timers/create")` (**B153**).
- (f) v21 §2.3, fila `/state"`: el `/stream-manager/state` de
  AppShell es **B114** (GET), no B121; los `/polls/state` son
  **B139** y `/giveaways/state` es **B135**.
- (g) v21 §2.3, fila `/usage"`: el `/dexter-chat/voice-turn/usage`
  de L730 es **B98**; solo el de L1400 es **B110**.
- (h) v21 §2.3, T5: precisión — los webp SÍ se cargan con `fetch()`,
  pero de la URL local del mapa de imports Vite
  (`createImageBitmap`), no del backend; 0 fetch a rutas API.

## 10. NO VERIFICADO (acumulado de este bloque)

- Respuesta real 200 de ningún endpoint nuevo (no hay endpoints
  nuevos que verificar).
- Las respuestas reales de B265–B269, B98/B110 y del resto de
  familias citadas siguen sin observarse (exigen sesión Clerk
  firmada de javier; sin respuesta real observada).
- Contenido de un `settings.json` persistido real (fuera de este
  bloque).
- La clave pública Ed25519 OTA no se re-verificó en este bloque
  (sigue v19: sha `603e72dc…`).
- Nota estructural (no hallazgo): `spec/endpoints.json` (295) no
  lleva la familia N (N01–N10 solo están en `endpoints.json` y
  `endpoints-estado.json`, 305 cada uno); por eso **N01** (`POST
  /access/account`, citado en §3) no aparece en el spec. No es una
  discrepancia introducida por este bloque.

## 11. Ficheros entregados (todo bajo `~/workspace/dexter-clon/revision-v23/`)

| Fichero | Contenido |
|---|---|
| `informe-revision-v23.md` | Este informe |
| `extraer-contexto-colas-v23.py` | Script de extracción de contexto de las colas (búsqueda en los 76 chunks, redacción por sha256 + `pk_live_`/`sk_live_`) |
| `contexto-colas-v23.txt` | Contexto literal de las 135 ocurrencias (150.493 B; 11 redacciones `<14ch sha256:…>`; 0 valores de clave; 0 ocurrencias de `933ad702`) |
| `recuentos-colas-v23.json` | Recuentos por literal: grupo, nº de ocurrencias, posiciones (chunk, línea) |

Ficheros de producción del clon: **intactos, sin editar**. Procesos
propios: **0 en ejecución**. Nada en /tmp. Ningún secreto impreso en
ningún fichero de este bloque (la clave fallback solo se cita por su
sha256 ya publicado en v19, `933ad702b448b9f9…`, y ningún literal de
14 caracteres del contexto tiene ese sha).
