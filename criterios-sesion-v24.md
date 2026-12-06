# Criterios de sesión v24 — clon Dexter backend

**RECONSTRUIDO, no el backend real.** Decisión metodológica del
harness de sesión (no del servidor): cómo se evalúa la sesión del
cliente real 3.5.4 packed contra el clon. Base: sesión v24 contra
el clon v23 (DUR=190), informe en
`cliente-local/sesion-v24/informe-sesion-v24.md` (727 líneas).

## Decisión: NO re-baselinar la 2ª consulta absoluta; el gap es el criterio principal

La propuesta de v23 §1 (re-baselinar el rango absoluto de la 2ª
consulta del manifiesto OTA a 25,54–28,10 s, con las medidas v23 de
+27,285 s / +28,062 s) queda **falsada por ambos extremos en dos
pasadas de v24**:

- 1ª consulta (desde proxy_start): +12,453 s (a) / +7,119 s (b).
- 2ª consulta: **+29,992 s (a) / +25,337 s (b)** — fuera del rango
  propuesto por arriba y por abajo a la vez.
- Gap 1ª→2ª: **17,539 s (a) / 18,218 s (b)** — ambos > 17,5 s.

La 2ª absoluta es 1ª + gap y la 1ª es jitter puro de arranque
(spawn→1ª: ~3,4 s (b) vs ~8,5 s (a), con 6 min de diferencia entre
pasadas). El gap es estable: serie de 27 sesiones **17,539–19,147 s**
(clasificación v19 confirmada, no se reabre).

**Criterio a partir de v24**: reapertura solo si **gap < 17,5 s**.
Las absolutas quedan como **observaciones** (banda actual
25,34–30,00 s), sin valor de pasa/falla. Aviso: el gap (a) de v24
(17,539 s) es el mínimo de toda la serie, a solo 0,039 s del umbral
— vigilar en v25.

## Silencio ≥189 s con DUR=190: establecido solo en (b)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[184,894, 185,894] s — NO establecido.**
- (b) **[189,919, 190,919] s — ESTABLECIDO.**
- Ancla proxy: [184,718, 185,718] / [189,777, 190,777] s; mismo
  veredicto. Última línea Chromium: +181,121 s (a) / +186,459 s (b)
  tras el último POST.

Causa: el jitter de arranque creció aún más — último POST en
+13,032 s (a), nuevo máximo de la serie (v23: +9,35/+10,09 s; v22:
+8,31/+7,47 s). Fin−proxy_start medido 197,9 s, o sea silencio ≈
DUR + 7,8 − t_últimoPOST. **Para cubrir 13,03 s hace falta
DUR ≥ 194,2 s. Propuesta (harness, no `server.py`): DUR=195 en v25.**

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 190 s**, Electron vivo en
los 13 muestreos.

## Cambio de `device_id` / `install_id` en v24 (causa NO VERIFICADA)

En v24 el cliente usa `device_id` / `install_id` **`81763e0a…`** en
ambas pasadas (con userData borrado entre ellas), frente al
`07d4b22b…` estable desde P2b hasta V23. Mismo id nuevo en ambas
pasadas pese a borrar `~/.config/Dexter` entre ellas; vive solo en
el Local Storage del perfil fresco. **No es regresión del clon**
(no asigna ni valida el id; `install_id` == `device_id` en cada
sesión). Causa NO VERIFICADA.
