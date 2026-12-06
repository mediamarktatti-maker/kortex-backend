# ENTRADA v40 — siguiente bloque del clon Dexter

Base: v39 entregada (router 308/308, tests 121/121 PASS, server.py md5
`9ab30b9b1a30afb44c9f056da3b1d5b6`, sha256 `d81c358e53c1…`; ZIP
`~/workspace/your_files/dexter-clon-backend-v39-20261206.zip`).
Orden permanente de javier (2026-12-06 10:22 CET): "nunca te pares hasta
tener el clon idéntico". El trabajo solo termina con el clon idéntico en
todo lo verificable sin la cuenta de javier.

## Orden de impacto

### 1. Claves de mañana (prioridad máxima CUANDO lleguen)
javier dará mañana las claves (OpenAI/Inworld/xAI y, si quiere login real,
su propia app Clerk). NUNCA por chat: por variables de entorno / Secure
Vault. Nunca su login de Dexter ni contraseñas. No usar credenciales que no
haya dado él. Con ellas: pruebas reales de STT (gpt-4o-transcribe), TTS
(inworld-tts-1.5-mini, voz Mark), realtime xAI y login Clerk real contra el
clon. Si NO han llegado cuando arranques v40, NO bloquear v40 — ejecutar
los bloques 2–7 y, ANTES de empaquetar, volver a comprobar si llegaron
(una llegada tardía aún entra en v40); si siguen sin llegar, documentar el
estado y dejar las pruebas reales para v41. Sin ellas, el clon sigue en
modo local con mocks documentados. Comprobado en v39 al arrancar y antes de
empaquetar: ninguna variable OPENAI/INWORLD/XAI/CLERK en el entorno (solo el
falso positivo `JARVIS_TRACE_CONTEXT`).

### 2. Sesión cliente 3.5.4 contra el clon v39 (DUR=195)
Vigilar: gap mínimo de la serie (17,539 s de v24a; v39: 18,824/19,040 s) y
**device_id: ¿se mantiene `987207e7…` 3ª/4ª pasada?** (cambió en v39 tras
8 pasadas con `27af5841…`; causa NO VERIFICADA). Vigilar también si la 2ª
consulta absoluta (b) vuelve a caer bajo la banda de observación
25,34–30,00 s (v39b: +25,184 s, 0,156 s bajo la banda — solo observación,
decisión v24, sin re-apertura). Silencio ≥189 s: 16ª vez consecutiva si se
establece en ambas pasadas. Montaje: `rsync -a --no-owner --no-group`
(lección v38), `sed -i` para renombrar scripts, `app-update.yml` a
`.../prod` ANTES de la primera pasada y restaurado a `.../updater`
después de la (b). Parar clones por PID exacto; puertos libres al final.

### 3. Feed R2 + Clerk, vigesimocuarta ventana
¿Sigue 3.5.4? ¿Hay 3.5.5? JWKS **25ª ventana sin rotación**; K01/K02 LM +
PoP; K07 normalizar id efímero + timestamps; **vigilar si `X-Clerk-Cell`
vuelve** (ausente 2ª ventana consecutiva en v39; v37 la tenía en 5).
Comparación clon 16/16.

### 4. `/health` en vivo
Release (¿sigue `fc04fdd`?) + uptime + tamaño, antes de parchear nada.
El real mide 71 B con uptime de 5 dígitos; el clon sirve 72 B por diseño
(uptime de 6 dígitos) — documentado en `health_body()`.

### 5. Leftovers del directo (sin evidencia nueva, documentar)
- B73 contenido real no reproducible; B91 demo vs vacío (divergencia
  confirmada; mantener demo, no romper test_17); B48 `expected_revision`
  distinto (¿409?); B146 ambigüedad id-vs-auth; B57 umbrales; B104 no
  acumula el thread; B196 cuerpo de Pro de pago sigue inferido (todo lo
  observado es TRIAL).
- AutoBlur sigue 0 en 3 capturas (vía cuenta/backend, no el directo;
  siguiente prueba sería Pro de pago + horas compradas — decisión y gasto
  de javier).
- device_id sigue sin verificar su origen; voz audio/WSS no capturable
  vía proxy WinINET (con las claves del bloque 1, probar STT/TTS/realtime
  reales contra el clon).
- Callbacks OAuth B271/B272: respuesta real no observada; canje del `code`
  no observable sin los client secrets de Dexter.

### 6. Limpieza pendiente
Deriva U01 preexistente (`inferido` en endpoints.json, `observado` en
endpoints-estado.json): documentar, no tocar sin evidencia.

### 7. Docker
Bloqueado en esta VM (dockerd arranca, `docker run` falla setns).
Documentado; no reintentarlo sin cambio de entorno.

## Lecciones de harness (v30–v39, no repetir)
- `rsync -a --no-owner --no-group` para copiar `packed/` (el `cp -a` puede
  detenerse en silencio a mitad de copia); verificar la lista de ficheros.
  Nunca `sed > mismo-fichero` (usar `.tmp` o `sed -i`).
- `server.py` no acepta el puerto como argumento posicional — usar
  `--port N`. Tarda >6 s en arrancar (esperar ~10 s). Parar servidores por
  PID exacto (vía `ss -ltnp`), nunca `pkill -f` ni `ps aux | grep` con el
  patrón en la misma línea. Todo en PRIMER PLANO de `muse.exec` (nunca
  `setsid nohup … &`); NUNCA `| tee log | head -5` en el pipe del clon
  (lo rompe, rc=52 — v29); long waits con `exec` + `sleep`, no
  `process.poll` largo.
- `normaliza-electron.py` vuelca a stdout (siempre con redirección `>`).
  La DB de sonda va bajo el workspace, nunca en `/tmp`. `compara-clon-vNN.py`
  NO arranca el clon: verificar el puerto 18097 en escucha antes. Ordenar
  multisets con `LC_ALL=C`.
- Generador: al sustituir texto viejo extraído por `span`, el texto nuevo
  debe terminar exactamente igual que el viejo (con o sin `\n` final); el
  ancla de fin debe ser un comentario único posterior, no una línea
  `assertEqual` repetida. Verificar conteos de literales con `grep -c`
  antes de fijar `count=`. Al añadir un id a un set `ESPECIAL_*`,
  verificar que también esté en `ESPECIAL`. El contador de docs no
  distingue "cabecera redactada" de "nombre mencionado": verificar con
  `grep -c`. Al hacer `replace` sobre un gate-comment acumulado, el
  argumento viejo es la línea NUEVA del parche anterior. Nunca emitir
  rutas Windows con barras invertidas en un script generado.
- **Lección v39: `span_replace` conserva el ancla de inicio — el bloque
  nuevo NO debe re-incluirla; si el bloque nuevo necesita cambiar la
  primera línea, sustituirla antes con un `replace()` aparte.**
- Si un reinicio del servicio mata una pasada a mitad de ventana,
  preservar el intento y repetir la pasada entera desde cero.
- Criterios de sesión (decisión v24): el gap 1ª→2ª consulta de manifiesto
  es el criterio principal y único; reapertura solo si gap < 17,5 s. Las
  absolutas son solo observaciones (banda 25,34–30,00 s). Mínimo de la
  serie: 17,539 s (v24a). DUR=195, silencio ≥189 s.
- El `informe-vNN.md` debe estar **COMPLETO (sin placeholders) ANTES de
  empaquetar** (lección v37). El tamaño/md5 del propio ZIP **no van en el
  informe** (autorrefencia: el informe va dentro del ZIP) — constan en el
  informe de entrega del coordinador.
- `/tmp` es un tmpfs de 512 MB: **NUNCA extraer ni verificar ahí**. Todo
  bajo `~/workspace/dexter-clon/`. Verificar ZIPs con `zipfile` en memoria.
- `aplicar-parche-v39.py` se escribió directamente (no derivado del
  generador de 1271 líneas `tools/gen-parche-v38.py`): el alcance era
  pequeño y el script es reproducible y autónomo. Si el parche de v40 es
  pequeño, el mismo enfoque vale; si es grande, derivar del generador.
- LEGIONS + heartbeat pausados desde 2026-12-06 00:22 CET por orden de
  javier (100% Dexter); no es cancelación, reactivar solo cuando él lo
  diga.
