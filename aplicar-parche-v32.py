#!/usr/bin/env python3
"""Parche v32 del clon Dexter (reproducible; backups .v31).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v32.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, octava vez consecutiva; gap
     18,665/17,627 s (el (b) segundo mas bajo de la serie de 43
     sesiones, a 0,127 s del umbral); device_id SE MANTIENE en
     6ef83b0d... 6a/7a pasada consecutiva; leccion v31 aplicada: el
     cambio a .../prod se hizo ANTES de la primera pasada, sin
     incidencia; access/status (b) 318,9 ms, nuevo maximo de la serie)
     y `k07-efimero-v32.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v31; JWKS 17a ventana sin rotacion; LM K01 16:25:11 GMT (DEN)
     — sexta generacion distinta en seis ventanas, RETROCEDE respecto
     a v31 —, K02 nueva LM 19:02:08 GMT (ATL, HIT); comparacion clon
     sin incidencia, a la primera).
P3 — server.py: VERSION v31 -> v32; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v31 -> v32 en test_49/50/51/52/53/54/55/56/57/58/59
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_60 (silencio DUR=195 v32 + device_id se mantiene + gap (b)
     17,627 s + K07 efimero + JWKS 17a + LM K01 retrocede).
P5 — README: titulo v32 + parrafo v32.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v31"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v32

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v31 (DUR=195), informe en
`cliente-local/sesion-v32/informe-sesion-v32.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (octava vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,034, 204,034] s — ESTABLECIDO.**
- (b) **[202,843, 203,843] s — ESTABLECIDO.**
- Ancla proxy: [202,879, 203,879] / [202,529, 203,529] s; mismo
  veredicto. Última línea Chromium: +200,330 s (a) / +199,804 s (b)
  tras el último POST.

Octava versión consecutiva (v25, v26, v27, v28, v29, v30, v31, v32) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s;
v30 midió [201,436, 202,436] / [205,137, 206,137] s;
v31 midió [205,445, 206,445] / [204,565, 205,565] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17,4 − t_últimoPOST; fin − proxy_start
[212,400, 213,400] s (a) / [212,381, 213,381] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v33.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre; margen estrecho en (b)

- Gap (a) **18,665 s** (1ª +8,606 s / 2ª +27,271 s).
- Gap (b) **17,627 s** (1ª +9,049 s / 2ª +26,676 s).
- Ambos > 17,5 s. El gap (b) es el segundo más bajo de la serie de
  43 sesiones, a solo 0,127 s del umbral (el mínimo sigue siendo
  17,539 s de v24a, a 0,039 s). Las dos absolutas caen dentro de la
  banda observada 25,34–30,00 s. Ninguna es el criterio de reapertura
  (solo el gap lo es).

El mínimo de la serie (43 sesiones) sigue siendo 17,539 s (v24a).
Criterio (fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v33.

## `device_id` / `install_id`: SE MANTIENE en `6ef83b0d…` (6ª y 7ª pasada consecutiva)

El `81763e0a…` se mantuvo 12 pasadas consecutivas (v24a–v29b) y cambió
en v30 a `6ef83b0d…`. En v32 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`) — sexta y séptima
pasada consecutiva con ese id (v30a, v30b, intento v31-updater, v31a,
v31b, v32a, v32b), verificado también en el leveldb del userData
previo de cada pasada. Causa del cambio de v30 sigue NO VERIFICADA
(la pista del reinicio del servicio de v30 no tiene confirmación
nueva: en v32 no hubo reinicio y el id se mantuvo). `install_id` ==
`device_id` en cada sesión. No es regresión del clon (no asigna ni
valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Sin incidencia de harness en v32 (lección v31 aplicada)

A diferencia de v31, en v32 el cambio de `app-update.yml` a
`.../prod` se hizo **inmediatamente después de copiar `packed/`**,
antes de arrancar el clon y antes de la primera sonda: la pasada (a)
fue válida al primer intento (canal `prod`, `reason: 'main_mismatch'`).
No hubo intento con `/updater` que preservar ni repetición.
Matiz cosmético: los scripts copiados de v31 por `sed` conservaban
el texto `clon v30` en las líneas `say` de los `run-sesion-v32*.sh` y
en la cabecera de `probes-autoblur-v32b.py`; corregido a `clon v31`
tras las sesiones para que la copia a v33 herede el texto correcto.
Los `run.log` ya escritos conservan el texto viejo; sin efecto en
los resultados.

## Latencia: `access/status` (b) 318,9 ms, nuevo máximo de la serie

`access/status` en (b) tardó 318,9 ms (proxy), por encima del máximo
anterior de la serie (238,8 ms). Un solo dato de latencia, sin
desviación de comportamiento: mismo status, mismo cuerpo (48 B),
mismo patrón. Se anota como observación, no como regresión.
"""
with open(os.path.join(BASE, "silencio-189-v32.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v32)

**RECONSTRUIDO, no el backend real.** Decimosexta ventana feed + Clerk
(2026-12-06, 19:01:59–19:02:15 UTC), informe en
`feed-clerk-v32/informe-feed-clerk-v32.md` +
`feed-clerk-v32/resultados-v32.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`868c3f39…` en
v31 → `d1fada21…` en v32) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6zcHEqhWZlT…` (v31) →
  `client_3N72Lq8RZf7Ni…` (v32) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796582382718` →
  `1796583731528` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v31** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29/v30/v31 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v32: K01 retrocede a una sexta generación distinta

En v32 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 16:25:11 GMT`, PoP DEN,
  `CF-Cache-Status: HIT` — **nueva generación, la sexta LM distinta
  en seis ventanas, y RETROCEDE respecto a v31** (18:39:38 GMT LAX →
  16:25:11 GMT DEN): ni la de v31 ni la de v30 (13:47:07 GMT SJC) ni
  la de v29 (14:31:04 GMT ORD) ni la de v27 (16:05:06 GMT DFW) ni la
  antigua de v25/v28 (11:48:28 GMT ATL). Cuerpo byte-idéntico. Es la
  oscilación de generaciones documentada en v25: el LM NO es un
  observable estable — un LM que retrocede no es señal de nada.
- K02: LM `Sun, 06 Dec 2026 19:02:08 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — **nueva generación** (v31: 18:15:33 GMT,
  MIA, HIT). Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v31. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo, antiguo o que retrocede no es señal
de nada mientras el cuerpo sea byte-idéntico. En ventanas futuras
basta anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **17ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v31 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v31). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados: 34/34/23/35/26/25 líneas).

## Comparación con el clon: sin incidencia en v32

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 12340, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). La comparación dio los valores correctos a la
primera (16/16 byte-idénticos a v31); sin la incidencia transitoria
0/0 B de v31.
"""
with open(os.path.join(BASE, "k07-efimero-v32.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v31"',
        'VERSION = "dexter-clon-backend-v32"')
replace(srv,
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio):',
        '# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio) + v31 (silencio >=189 s 7a vez consecutiva + K07 efimero + LM K01 quinta generacion distinta en cinco ventanas + device_id se mantiene en 6ef83b0d 5a pasada consecutiva + primer intento (a) con feed .../updater repetido, sin cambio) + v32 (silencio >=189 s 8a vez consecutiva + K07 efimero + LM K01 retrocede a sexta generacion distinta + K02 nueva generacion + device_id se mantiene en 6ef83b0d 6a/7a pasada consecutiva + leccion v31 aplicada sin incidencia, sin cambio):')

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v31", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v32", hdrs["X-Dexter-Clon"])', count=11)
replace(tst, "# La cabecera del clon ya dice v31.",
        "# La cabecera del clon ya dice v32.", count=11)

test_60 = '''
    def test_60_silencio_189_dur195_v32_y_device_id_se_mantiene(self):
        # v32 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por octava vez consecutiva (v25, v26, v27, v28,
        # v29, v30, v31, v32): (a) [203,034, 204,034] s y (b)
        # [202,843, 203,843] s por fin.txt - ultimo POST; gap
        # 18,665/17,627 s (el (b) es el segundo mas bajo de la serie
        # de 43 sesiones, a solo 0,127 s del umbral de 17,5 s; el
        # minimo sigue 17,539 s de v24a); device_id SE MANTIENE en
        # 6ef83b0d... (6a/7a pasada consecutiva: v30a, v30b, intento
        # v31-updater, v31a, v31b, v32a, v32b; causa del cambio de
        # v30 sigue NO VERIFICADA). Y K07 /v1/client solo cambia el
        # id de cliente anonimo efimero + timestamps (normalizado
        # byte-identico a v31); JWKS sin rotacion 17a ventana; LM de
        # K01 16:25:11 GMT (DEN, sexta generacion distinta en seis
        # ventanas, RETROCEDE respecto a v31), K02 nueva LM
        # 19:02:08 GMT (ATL, HIT).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v32.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,034", "202,843", "18,665", "17,627", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v32.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("d1fada21", "byte-id", "17", "16:25:11", "19:02:08"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v32.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v32", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":

'''
replace(tst, '\n\nif __name__ == "__main__":', test_60, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v31",
        "# Clon del backend de Dexter Copilot — v32")
replace(rdm, "Tests 111/111, router 305/305.",
        "Tests 111/111, router 305/305. **v32 establece el silencio ≥189 s en ambas pasadas con DUR=195 por octava vez consecutiva, sin tocar ningún handler**: (a) [203,034, 204,034] s y (b) [202,843, 203,843] s desde el último POST; gap 18,665/17,627 s (el (b) es el segundo más bajo de la serie de 43 sesiones, a solo 0,127 s del umbral de 17,5 s; mínimo sigue 17,539 s de v24a); el `device_id`/`install_id` SE MANTIENE en `6ef83b0d…` (6ª/7ª pasada consecutiva; causa del cambio de v30 sigue NO VERIFICADA); lección v31 aplicada: el cambio de `app-update.yml` a `.../prod` se hizo ANTES de la primera pasada, sin incidencia ni repetición; `access/status` (b) 318,9 ms, nuevo máximo de la serie (observación, no regresión); propuesta: mantener DUR=195 en v33. Feed + Clerk 16ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 17ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v31); LM de K01 16:25:11 GMT (DEN, sexta generación distinta en seis ventanas, RETROCEDE respecto a v31), K02 nueva LM 19:02:08 GMT (ATL, HIT). Tests 112/112, router 305/305.")

print("Parche v32 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_60 nuevo), P5 README.")
