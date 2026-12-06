#!/usr/bin/env python3
"""Parche v31 del clon Dexter (reproducible; backups .v30).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v31.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, septima vez consecutiva; gap
     18,853/18,786 s; device_id SE MANTIENE en 6ef83b0d... 5a pasada
     consecutiva; primer intento de la pasada (a) con feed .../updater
     repetido entero con .../prod, leccion v31)
     y `k07-efimero-v31.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v30; JWKS 16a ventana sin rotacion; LM K01 18:39:38 GMT (LAX)
     — quinta generacion distinta en cinco ventanas —, K02 misma LM
     18:15:33 GMT (MIA, HIT); comparacion clon con incidencia
     transitoria 0/0 B en la primera ejecucion, repetida OK).
P3 — server.py: VERSION v30 -> v31; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v30 -> v31 en test_49/50/51/52/53/54/55/56/57/58
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_59 (silencio DUR=195 v31 + device_id se mantiene + K07 efimero + JWKS 16a).
P5 — README: titulo v31 + parrafo v31.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v30"
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
    return dst


def replace(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    assert txt.count(old) == count, f"{path}: {old!r} aparece {txt.count(old)} veces (esperadas {count})"
    txt = txt.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)


# --- P2: docs nuevos ----------------------------------------------------
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v31

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v30 (DUR=195), informe en
`cliente-local/sesion-v31/informe-sesion-v31.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (séptima vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[205,445, 206,445] s — ESTABLECIDO.**
- (b) **[204,565, 205,565] s — ESTABLECIDO.**
- Ancla proxy: [205,325, 206,325] / [204,508, 205,508] s; mismo
  veredicto. Última línea Chromium: +202,043 s (a) / +201,177 s (b)
  tras el último POST.

Séptima versión consecutiva (v25, v26, v27, v28, v29, v30, v31) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
[212,848, 213,848] s (a) / [213,069, 214,069] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v32.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,853 s** (1ª +6,791 s / 2ª +25,644 s).
- Gap (b) **18,786 s** (1ª +7,820 s / 2ª +26,606 s).
- Ambos > 17,5 s, con el margen más cómodo desde v29 (1,353 s /
  1,286 s por encima del umbral). Las dos absolutas caen dentro de la
  banda observada 25,34–30,00 s. Ninguna es el criterio de reapertura
  (solo el gap lo es).

El mínimo de la serie (41 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v32.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (5ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v31 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — quinta pasada
consecutiva con ese id (v30a, v30b, intento v31-updater, v31a, v31b),
verificado también en el leveldb del userData previo de cada pasada.
Causa del cambio de v30 sigue NO VERIFICADA (la pista del reinicio
del servicio de v30 no tiene confirmación nueva: en v31 no hubo
reinicio y el id se mantuvo). `install_id` == `device_id` en cada
sesión. No es regresión del clon (no asigna ni valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Incidencia de harness: primera pasada (a) con feed `.../updater` (v31)

Al copiar `packed/` de `sesion-v30` (donde `app-update.yml` ya estaba
restaurado a `.../updater`) no se aplicó el cambio a `.../prod` antes
de la primera pasada (a): el cliente consultó
`GET /updater/renderer/manifest.json` ×2, el payload `ui-updates`
llevó `channel: "updater"` y la línea `[ota]` fue `reason:
'other_channel'`. El resto del patrón fue idéntico (94 líneas,
7 eventos, 0 auto-blur, `device_id 6ef83b0d…`, gap 18,960 s, silencio
[204,548, 205,548] s). La pasada se repitió entera desde cero con
`/prod` y es la pasada (a) válida. El intento quedó preservado como
evidencia en `logs/V31-passthrough-updater/` +
`logs/clon-sesion-v31-updater.log` + `clon-sesion-v31-updater.db`.
**Lección v31**: al copiar `packed/` de la versión anterior, cambiar
`app-update.yml` a `.../prod` ANTES de arrancar la primera pasada y
verificar el canal en el primer `ui-updates`.
"""
with open(os.path.join(BASE, "silencio-189-v31.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v31)

**RECONSTRUIDO, no el backend real.** Decimoquinta ventana feed + Clerk
(2026-12-06, 18:39:31–18:39:46 UTC), informe en
`feed-clerk-v31/informe-feed-clerk-v31.md` +
`feed-clerk-v31/resultados-v31.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`0cfd826f…` en
v30 → `868c3f39…` en v31) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6wgglRsuBtj…` (v30) →
  `client_3N6zcHEqhWZlT…` (v31) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796580937188` →
  `1796582382718` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v30** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v31: quinta generación distinta en cinco ventanas (K01)

En v31 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 18:39:38 GMT`, PoP LAX,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v30
  13:47:07 GMT SJC ni la de v29 14:31:04 GMT ORD ni la de v27
  16:05:06 GMT DFW ni la antigua de v25/v28 11:48:28 GMT ATL):
  quinta LM distinta en cinco ventanas. Cuerpo byte-idéntico. Es la
  oscilación de generaciones documentada en v25: el LM NO es un
  observable estable.
- K02: LM `Sun, 06 Dec 2026 18:15:33 GMT`, PoP MIA,
  `CF-Cache-Status: HIT` — **misma generación que en v30**
  (18:15:33 GMT, MIA); solo cambia `CF-Cache-Status` (EXPIRED en
  v30 → HIT en v31). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v30. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **16ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v30 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v30). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — transitoria en v31

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 8309, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). **Incidencia transitoria:** la primera ejecución de
`compara-clon-v31.py` dio 0/0 B en las 16 rutas (curl sin conexión en
ese instante); el clon estaba escuchando y la repetición inmediata
dio los valores correctos, 16/16 byte-idénticos a v30. Lección de
espera (v29): las esperas de sesión se hacen con `exec` + `sleep`,
no con `process.poll`.
"""
with open(os.path.join(BASE, "k07-efimero-v31.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v30"',
        'VERSION = "dexter-clon-backend-v31"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v30", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v31", hdrs["X-Dexter-Clon"])', count=10)
replace(tst, "# La cabecera del clon ya dice v30.",
        "# La cabecera del clon ya dice v31.", count=10)

test_58 = '''
    def test_59_silencio_189_dur195_v31_y_device_id_se_mantiene(self):
        # v31 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por septima vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31): (a) [205,445, 206,445] s y (b) [204,565,
        # 205,565] s por fin.txt - ultimo POST; gap 18,853/18,786 s
        # (minimo de la serie de 41 sesiones sigue 17,539 s de
        # v24a; margen mas comodo desde v29); device_id SE MANTIENE
        # en 6ef83b0d... (5a pasada consecutiva: v30a, v30b, intento
        # v31-updater, v31a, v31b; causa del cambio de v30 sigue NO
        # VERIFICADA). Y K07 /v1/client solo cambia el id de cliente
        # anonimo efimero + timestamps (normalizado byte-identico a
        # v30); JWKS sin rotacion 16a ventana; LM de K01 18:39:38
        # GMT (LAX, quinta generacion distinta en cinco ventanas),
        # K02 misma LM 18:15:33 GMT (MIA, HIT).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v31.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "205,445", "204,565", "18,853", "18,786", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v31.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("868c3f39", "byte-id", "16", "18:39:38", "18:15:33"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v31.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v31", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_58, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v30",
        "# Clon del backend de Dexter Copilot — v31")
replace(rdm, "Tests 110/110, router 305/305.",
        "Tests 110/110, router 305/305. **v31 establece el silencio ≥189 s en ambas pasadas con DUR=195 por séptima vez consecutiva, sin tocar ningún handler**: (a) [205,445, 206,445] s y (b) [204,565, 205,565] s desde el último POST; gap 18,853/18,786 s (margen más cómodo desde v29; mínimo de la serie de 41 sesiones sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (5ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); incidencia de harness: el primer intento de la pasada (a) corrió con feed `.../updater` y se repitió entero con `.../prod` (lección v31); propuesta: mantener DUR=195 en v32. Feed + Clerk 15ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 16ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v30); LM de K01 18:39:38 GMT (LAX, quinta generación distinta en cinco ventanas), K02 misma LM 18:15:33 GMT (MIA, HIT). Tests 111/111, router 305/305.")

print("Parche v31 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_59 nuevo), P5 README.")
