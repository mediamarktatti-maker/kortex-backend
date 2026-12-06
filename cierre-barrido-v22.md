# Cierre del barrido de cobertura — 16 literales + lazy chunks 3.5.3 (v22)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v21 §8:
los 16 literales del barrido v21 que se resolvían quitando la comilla
final, sin re-verificarlos uno por uno.

## Los 16 literales (renderer 3.5.4, verificados uno por uno)

49 ocurrencias extraídas, 32 posiciones línea/chunk. Ninguno es una
llamada fetch real sin cubrir (detalle en
`revision-v22/informe-revision-v22.md`):

- `/assistant-settings"` → B172/B173 (GET+PATCH vía `nn()`); la occ.
  AppShell es cola de `/orchestrator/realtime-context/assistant-settings`
  → B65.
- `/chat-assist"` → B47 (`zZ(e)=Rt("/chat-assist")`, GET por defecto).
- `/client"` → C06 (SDK Clerk).
- `/event"` → T03 (cola de `/v1/event`, telemetría).
- `/events"` → B49/B50 (`/chat-assist/events`) + B91 (SSE
  `/events?ticket=`) + B205 (`/billing/events`) — v21 citaba solo B91;
  mapeo completado y fijado en la nota de B91.
- `/me"` → B01 (+ B196 `/billing/me`, B182 `/founding/me`, C06 Clerk).
- `/notifications"` → B145 (3 ocurrencias UI, 0 fetch).
- `/reminders"` → B142/B143/B144. `/scheduled-actions"` → B156/B157/B158
  (+ B159 claimable).
- `/sign-in"` / `/sign-up"` → C06. `/stream-manager"` → B117/B118/B119
  (+ B73).
- `/user"` → C03 (enlace externo, no fetch). `/verify"` → C04 + C06.
- `/widgets"` → B222/B223/B224 (+ B225, B256/B257).
- `/workflows"` → B162–B166 (+ B167, B169).

**Cero endpoints nuevos.** B270 y C08 verificados libres en los tres
ficheros, no asignados.

## Lazy chunks 3.5.3, chunk por chunk

Los lazy chunks 3.5.3 SÍ existen en local
(`~/workspace/dexter-forense/extraido/exe-asar/dist/assets/`, 73 chunks
JS, index `index-DPvWmDWj.js` 5.434.668 B). Barrido completo con la misma
lógica de v21: 73 chunks (3.5.3) vs 76 (3.5.4); stems solo en 3.5.4:
`AutoBlurNotice`, `image`, `scan` — **0 rutas API en los 3**. `/v1/`:
6/6 idénticos. API: 317 vs 319. No cubiertos: 101 = 101, conjuntos
idénticos (diff vacío). Solo 3.5.4: `/auto-blur/status` (B267) y
`/billing/blur-hours` (B269) — nuevas en 3.5.4, ya en el router.
`main.js`: solo 3.5.3 = 0.

## Corrección a v21 §3.4.1 (hosts del renderer)

El host `obsproject.com` **pre-existe en 3.5.3** (2×
`https://obsproject.com/download` en el index 3.5.3); lo nuevo en 3.5.4
es solo la URL `composite-blur.1780` (enlace "get plugin" de AutoBlur).
v21 decía que el enlace era nuevo "también en el renderer" sin matizar
que el host ya existía.

## Silencio ≥189 s: matiz de v21 CERRADO

Sesión packed 3.5.4 vs clon v21, ventana alargada a 185 s (DUR=185):
método fin.txt − último POST da **(a) [189,26, 190,26] s** y
**(b) [190,55, 191,55] s** — límite inferior >189 s en ambas pasadas.
La última línea Chromium (185,962 s (a) / 186,840 s (b) tras el último
POST) es cota inferior de actividad del cliente y no puede llegar a 189
por construcción (el harness mata el proceso ~3–4 s después). Detalle en
`cliente-local/sesion-v22/informe-sesion-v22.md` §3.2.
