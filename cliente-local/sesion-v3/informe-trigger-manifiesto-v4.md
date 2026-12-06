# Disparador de la 2ª consulta del manifiesto OTA — informe v4 (bloque 1)

Fecha: 2026-12-06, 10:34–10:37 UTC (11:34–11:37 CET).
Sesión: **V4-trigger**, cliente real Dexter 3.5.3 empaquetado contra el clon
**v3** en 18083, feed `.../prod`, 180 s, passthrough, sin shim.
Trabajo en `~/workspace/dexter-clon/cliente-local/sesion-v3/`.

## Veredicto

**Disparador IDENTIFICADO en código y confirmado en vivo. No es un
temporizador de 19 s: es la suma de dos disparadores distintos.**

- **1ª consulta** → `Ob("window-focus")`: el `browser-window-focus` de
  Electron al ganar foco la ventana en el arranque (~+3,1–3,6 s tras el
  spawn de Electron; ~0,9 s después de que `INe()` registre el listener).
- **2ª consulta** → `Ob("startup", 0)`: el `setTimeout` de **20 s**
  (`lNe = 2e4`) que `INe()` arma al arrancar. Dispara a `INe + 20,000 s`
  (~+22,2–22,7 s tras el spawn).
- **La separación ~19 s es `20 s − (foco − INe)`**: el foco llega
  ~0,85–1,73 s después de `INe()`, así que el gap observado varía
  18,27–19,15 s entre arranques. No hay ningún temporizador de 19 s en
  el código. El intervalo de 30 min y el reintento quedan descartados
  (ver §2).
- **El clon ya reproduce el timing**: es 100 % lado cliente (los
  temporizadores viven en `main.js`). Contra el clon v3 con feed
  `.../prod` la sesión V4-trigger reprodujo el patrón ×2 y el
  `main_mismatch` byte a byte idéntico al backend real. **No hay que
  tocar nada en `server.py`** (no se propone ningún cambio).

## 1. Mecanismo en código (con file:line y citas exactas)

Fuente de referencia: `~/workspace/dexter-forense/fuente/src-main/main.js`.
El cliente que realmente corrió es el packed; su `main.js`
(`packed-build/app-src/dist-electron/main.js`) tiene el mismo código en
líneas 47116 (constantes), 47340 (fetch del manifiesto en `Ob`) y 47421
(los tres disparadores). Las citas de abajo son de la fuente forense;
los números del packed van entre paréntesis.

### 1.1 Constantes — main.js:69203-69208 (packed:47116)

```js
uNe = 6e4,
lNe = 2e4,          // 20 s  -> temporizador "startup"
dNe = 30 * 60 * 1e3, // 30 min -> intervalo "interval"
fNe = 5 * 60 * 1e3,  // 5 min -> gap mínimo por defecto de Ob()
pNe = 4,
hNe = 3e4;           // 30 s  -> intervalo JI("quiet")
```

### 1.2 `Ob()` — el único fetcher del manifiesto — main.js:69544-69546

```js
async function Ob(e, t = fNe) {
  var n, r, i, s;
  if (!(!AA() || Ab || Date.now() - t1 < t) && !(me.booting || Fj())) {
    ((Ab = !0), (t1 = Date.now()));
    try {
      const o = (
        await eH(`${hc}/renderer/manifest.json?t=${Date.now()}`)
      ).toString("utf8");
```

Guarda de cadencia: `Date.now() - t1 < t` bloquea un chequeo si han
pasado menos de `t` ms desde el anterior (`t1` se fija al empezar cada
chequeo). Por defecto `t = fNe = 300.000` (5 min). `eH` solo la llaman
`Ob` (manifiesto) y `SNe` (descarga de ficheros, que exige un manifiesto
que encaje). `Fj()` (main.js:68598) es falso en arranque: solo es verdad
durante un `move-to-prod` (`Pl`) o un update de `electron-updater` en
curso (`app:update:available` / `download-progress`).

### 1.3 `INe()` — los tres únicos disparadores — main.js:69652, 69674-69679 (packed:47421)

```js
function INe() {
  ...
    ((t = (e = setTimeout(() => void Ob("startup", 0), lNe)).unref) == null ||
      t.call(e),
      (r = (n = setInterval(() => void Ob("interval"), dNe)).unref) == null ||
        r.call(n),
      V.on("browser-window-focus", () => void Ob("window-focus")),
      (s = (i = setInterval(() => JI("quiet"), hNe)).unref) == null ||
        s.call(i));
```

Los **únicos tres call sites de `Ob()` en todo `main.js`** (grep
exhaustivo de `Ob(`): estos tres. No hay ningún handler IPC que dispare
`Ob`: `INe` solo registra `W.handle("app:ota:confirm", ...)` (→ `yNe()`,
confirmación de arranque, no chequeo) y `W.on("app:ota:busy", ...)`
(flag de ocupación). El renderer no referencia `app:ota` (grep en
`packed-build/app-src/dist/` vacío).

### 1.4 Dónde corre `INe()` — main.js:77107-77108

```js
      vxe(),
      INe(),
      X1e());
```

Dentro del handler de app-ready, justo después de crear la ventana
(`jz("/jarvis")` / `Id()`, con `Q.focus()` inmediatamente antes) y de
`vxe()` (el `electron-updater`, que es otro chequeo distinto:
`VI("startup")` → `checkForUpdates()` → `latest.yml`, nunca el
manifiesto; en Linux no emite petición).

### 1.5 Por qué el orden es foco-primero y startup-segundo (prueba por la guarda)

- La 1ª consulta llega a **+3,1–3,6 s** del spawn de Electron. El
  temporizador `startup` es `INe + 20 s` con `INe` a ≥+2 s del spawn,
  así que **no puede ser la 1ª** (llegaría a ≥+22 s).
- Si `startup` disparara primero, la siguiente `window-focus` quedaría
  **bloqueada por la guarda de 5 min** (`Date.now() - t1 < 300000`,
  `t = fNe` por defecto) y solo habría **1** consulta en 180 s.
  Observamos 2 → el foco va primero y `startup` después.
- La llamada `startup` pasa `t = 0`, así que **bypassa la guarda**
  (`Date.now() - t1 < 0` es falso siempre) y dispara aunque el foco
  acabe de fijar `t1` hace ~19 s. Sin ese `0`, la 2ª consulta no
  existiría: es el detalle que hace posible el patrón ×2.
- `Ob("interval")` (30 min) no puede aparecer en una sesión de 180 s.
  `JI("quiet")` (cada 30 s) nunca pide el manifiesto: solo conmuta a un
  `pending` ya descargado (`JI` → `Yj`/`Jj`, sin `eH` ni `Ob`).

## 2. Medición en vivo — sesión V4-trigger

Montaje: clon v3 (`server.py` md5 `0bec5e9b440c9291b7d88b87f4df1e68`, sin
tocar) en 18083 con `clon-sesion-v3.db`; `app-update.yml` del packed
cambiado a `http://127.0.0.1:18083/prod` para la sesión y **restaurado
después a `.../updater`** (diff contra `app-update.yml.orig` limpio).
Proxy 18084 con `passthrough.json`, Xvfb :99, userData fresco.
Electron vivo en los 12 muestreos; fin limpio (exit 0).

**Corrección de método respecto a la tarea**: `logs/V4-trigger/proxy.ndjson`
contiene **0 menciones del manifiesto** (grep verificado). El manifiesto
no pasa por el proxy: `Ob` lo pide directo a `hc` (la URL de
`app-update.yml`, puerto 18083). Los tiempos del manifiesto se midieron
en el log del clon con timestamps de ms (`logs/clon-V4-trigger.log`,
creado para esta sesión porque el log v3 no llevaba timestamps); el
proxy solo ancla el arranque (su `t_mono = 0` es ms-preciso) y el
`access/status`.

| Evento | Hora UTC (ms) | Desde proxy_start | Desde spawn Electron* |
|---|---|---|---|
| proxy_start (`t_mono` 0) | 10:34:24.107 | 0,000 s | −4,0–4,5 s |
| Electron spawn (pid 13909) | ~10:34:28.1–28.5 | ~+4,0–4,5 s | 0 |
| **1ª consulta manifiesto** | **10:34:31.680** | **+7,573 s** | **+3,1–3,6 s** |
| `POST ui-updates` → 200 | 10:34:31.742 (proxy) | +7,635 s | +3,2–3,7 s |
| `POST access/status` → 200 (48 B) | 10:34:32.925 (proxy, `t_mono` 8.818) | +8,818 s | +4,4–4,8 s |
| **2ª consulta manifiesto** | **10:34:50.827** | **+26,720 s** | **+22,2–22,7 s** |
| **Gap 1ª → 2ª** | | | **19,147 s** |

\* El spawn de Electron solo está registrado con precisión de segundo en
`run.log` (`[10:34:28]`), de ahí el rango ±0,5 s en esa columna. Las
columnas con ms son exactas.

Deducciones (aritmética exacta sobre los ms):

- `INe` inferido = 2ª consulta − 20,000 s = **10:34:30.827**
  (`t_mono` +6,720 s; +2,2–2,7 s tras el spawn — coherente con
  app-ready + creación de ventana + registro IPC).
- Foco − `INe` = 31,680 − 30,827 = **0,853 s**. El foco llega 0,85 s
  después de registrarse el listener.
- Gap predicho por el modelo: 20 − 0,853 = **19,147 s = gap medido
  exacto**.

Efectos colaterales que confirman el mecanismo:

- `electron.log` línea 47: `[ota] UI update doesn't fit this app
  { id: 'prod-20261121T053940Z-ef84e45', reason: 'main_mismatch' }` —
  **byte a byte idéntico al run contra el backend real** y a P2/P2b.
  Solo UNA línea `[ota]`: la 2ª consulta no re-loguea (`n1 !== a.id`
  en `Ob`, main.js:69580-69583) y `ni("seen")` deduplica por
  `release.id:event`.
- `renderer-ota/state.json` final:
  `{"bad":[],"outbox":[],"reported":["prod-20261121T053940Z-ef84e45:seen"]}`
  — outbox vacío (el `ui-updates` ya se envió), `seen` reportado una
  sola vez.
- `POST /v1/desktop/ui-updates` → 200, 38–40 ms después de la respuesta
  del 1er manifiesto (el log del clon lo marca a 10:34:32.142 porque
  registra al completar el handler, 403,7 ms de `dur_ms` en el proxy;
  la petición salió a las 10:34:31.742). 1 solo `access/status` → 200
  (48 B) y silencio los ~175 s restantes.
- DB: `sesion_acceso` 17 filas (16 + nº 17 de V4-trigger,
  `2026-12-06T10:34:32.927Z`).

### Serie completa (10 sesiones con patrón ×2)

| Sesión | Gap 1ª → 2ª |
|---|---|
| Run real (captura total) | 19,5 s |
| P1 / R1 / R3 (v3, feed `.../updater`) | 19,15 s / 18,27 s |
| P2 / P2b (shim, feed `.../prod`) | 18,76 s / 18,79 s |
| P1-repeat / R3b / R3c / R5 (v3) | 18,84 s / 18,93 s / 18,73 s / 19,04 s |
| **V4-trigger (v3, feed `.../prod`)** | **19,147 s** |

Rango 18,27–19,15 s en 9 sesiones contra clon/shim + 19,5 s en real.
El modelo lo explica entero: gap = 20 s − (foco − `INe`), con
(foco − `INe`) ∈ [0,85 s, 1,73 s] según lo rápido que la ventana gane
foco tras registrarse el listener. La varianza es comportamiento de
ventana/SO, no del clon ni del backend.

## 3. ¿El clon reproduce el timing? ¿Hay que tocar algo?

**Sí, ya lo reproduce; no hay que tocar nada.**

El timing es 100 % lado cliente: los dos disparadores son un evento de
Electron (`browser-window-focus`) y un `setTimeout` de 20 s en `main.js`.
El clon no controla ni puede controlar cuándo el cliente pregunta; solo
responde. En V4-trigger el clon v3 sirvió
`GET /prod/renderer/manifest.json` → **200, 65.621 B** (sobre firmado)
en las dos consultas, y el cliente se comportó exactamente como contra
el backend real (mismo `main_mismatch`, mismo `ui-updates`, mismo
silencio posterior). El ítem 7 de NO VERIFICADO de `informe-v3.md`
("disparador exacto de la 2ª consulta") queda **cerrado por este
informe**.

**Propuesta de cambio: ninguna.** No se edita `server.py` (ni se ha
editado: md5 `0bec5e9b…` al inicio y al final). La única variabilidad
residual (18,27–19,15 s) es el instante de foco de la ventana en cada
arranque, fuera del alcance del clon.

## 4. Artefactos y limpieza

- `logs/V4-trigger/` — `electron.log` (113 líneas), `proxy.ndjson`
  (7 eventos), `run.log`, `xvfb.log`, `inicio/fin.txt`,
  `userdata-prev/`, `userdata-files.txt`.
- `logs/clon-V4-trigger.log` — log del clon con timestamps de ms
  (incluye la sonda curl previa a la sesión, 10:34:21.039, excluida de
  la medición).
- `logs/clon-sesion-v3-pre-V4.log` — respaldo del log compartido
  anterior (no truncado por esta instancia).
- `informe-trigger-manifiesto-v4.md` (este archivo).
- `clon-sesion-v3.db`: 17 `sesion_acceso` (estado al final de V4-trigger).
- Limpieza verificada: 0 procesos (Electron/Xvfb/proxy/clon parados),
  puertos 18080–18089 y 17872 libres, `server.py` intacto
  (md5 `0bec5e9b440c9291b7d88b87f4df1e68`), `app-update.yml` restaurado
  a `.../updater` (idéntico a `.orig`).
