#!/usr/bin/env python3
"""Parche v30 del clon Dexter (reproducible; backups .v29).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v30.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, sexta vez consecutiva; gap
     17,980/18,740 s; device_id CAMBIA a 6ef83b0d... tras el reinicio
     del servicio que interrumpio el primer intento de la pasada (a);
     1a absoluta (b) nuevo minimo de la serie +6,531 s)
     y `k07-efimero-v30.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v29; JWKS 15a ventana sin rotacion; LM K01 13:47:07 GMT (SJC)
     — cuarta generacion distinta en cuatro ventanas —, K02 nueva LM
     18:15:33 GMT (MIA, EXPIRED); comparacion clon en primer plano,
     leccion v27 aplicada; sin incidencia head -5).
P3 — server.py: VERSION v29 -> v30; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v29 -> v30 en test_49/50/51/52/53/54/55/56/57
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_58 (silencio DUR=195 v30 + device_id nuevo + K07 efimero + JWKS 15a).
P5 — README: titulo v30 + parrafo v30.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v29"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v30

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v29 (DUR=195), informe en
`cliente-local/sesion-v30/informe-sesion-v30.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (sexta vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[201,436, 202,436] s — ESTABLECIDO.**
- (b) **[205,137, 206,137] s — ESTABLECIDO.**
- Ancla proxy: [201,264, 202,264] / [205,007, 206,007] s; mismo
  veredicto. Última línea Chromium: +198,492 s (a) / +201,952 s (b)
  tras el último POST.

Sexta versión consecutiva (v25, v26, v27, v28, v29, v30) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s;
v29 midió [203,587, 204,587] / [204,717, 205,717] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
[212,318, 213,318] s (a) / [212,438, 213,438] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v31.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **17,980 s** (1ª +10,437 s / 2ª +28,417 s).
- Gap (b) **18,740 s** (1ª +6,531 s / 2ª +25,271 s).
- Ambos > 17,5 s. La 1ª absoluta de (b) (+6,531 s) es el nuevo mínimo
  de la serie (antes 6,83 s); la 2ª absoluta de (b) (+25,271 s) queda
  0,069 s por debajo del extremo inferior de la banda observada
  25,34–30,00 s. Ninguno de los dos es el criterio de reapertura
  (solo el gap lo es): se anotan como jitter de arranque.

El mínimo de la serie (39 sesiones) sigue siendo 17,539 s (v24a);
el gap (a) de v30 (17,980 s) es el segundo más cercano al umbral de
toda la serie (0,480 s por encima). Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v31.

## `device_id` / `install_id`: CAMBIA a `6ef83b0d…` (primer cambio desde v24)

Primer cambio desde v24: el `81763e0a…` se mantuvo 12 pasadas
consecutivas (v24a–v29b). En v30 el cliente usa `6ef83b0d…` en ambas
pasadas (completo `6ef83b0d14c824014cd131b6396702e3`). El cambio
coincide con el **reinicio del servicio de las ~18:01 UTC** que
interrumpió el primer intento de la pasada (a): el userData del
intento interrumpido (creado antes del reinicio) aún llevaba
`81763e0a…`, y los dos userData frescos creados después del reinicio
llevan `6ef83b0d…` en (a) y en (b). Causa sigue NO VERIFICADA.
`install_id` == `device_id` en cada sesión. No es regresión del
clon (no asigna ni valida el id).

Dónde vive el id (nuevo en v30): Local Storage del renderer, clave
`dexter.access.unlocked`, origen `http://127.0.0.1:17872`.

## Incidencia de harness: reinicio del servicio (v30)

El primer intento de la pasada (a) murió a las ~18:01 UTC por un
reinicio del servicio de ejecución (SIGTERM al clon y al script de
sesión en t+145 s, sin `fin.txt`). Preservado como evidencia en
`logs/V30-passthrough-int1/` + `logs/clon-sesion-v30-int1.log`; la
pasada se repitió entera desde cero. Sus datos parciales estaban en
rango (gap 18,729 s; `ui-updates` 192,3 ms; `access/status` 155,6 ms).
"""
with open(os.path.join(BASE, "silencio-189-v30.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v30)

**RECONSTRUIDO, no el backend real.** Decimocuarta ventana feed + Clerk
(2026-12-06, 18:15:31–18:15:50 UTC), informe en
`feed-clerk-v30/informe-feed-clerk-v30.md` +
`feed-clerk-v30/resultados-v30.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`1912c5cf…` en
v29 → `0cfd826f…` en v30) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6rnlyG9S0ny…` (v29) →
  `client_3N6wgglRsuBtj…` (v30) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796578526038` →
  `1796580937188` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v29** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28/v29 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v30: cuarta generación distinta en cuatro ventanas

En v30 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 13:47:07 GMT`, PoP SJC,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v29
  14:31:04 GMT ORD ni la de v27 16:05:06 GMT DFW ni la antigua de
  v25/v28 11:48:28 GMT ATL): cuarta LM distinta en cuatro ventanas.
  Cuerpo byte-idéntico. Es la oscilación de generaciones
  documentada en v25: el LM NO es un observable estable.
- K02: LM `Sun, 06 Dec 2026 18:15:33 GMT`, PoP MIA,
  `CF-Cache-Status: EXPIRED` — **nueva generación** (v29: 17:35:23
  GMT, ATL): la generación servida cambia de ventana en ventana.
  Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v29. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **15ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v29 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v29). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`,
**conteo de líneas preservado en los 6 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v30

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 3859, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio, y sin `head` en el pipe
(lección v29). Comparación limpia a la primera: 16/16 rutas
byte-idénticas a v29. Lección de espera (v29): las esperas de sesión
se hacen con `exec` + `sleep`, no con `process.poll`.
"""
with open(os.path.join(BASE, "k07-efimero-v30.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v29"',
        'VERSION = "dexter-clon-backend-v30"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio) + v30 (silencio >=189 s 6a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones + device_id cambia a 6ef83b0d tras reinicio del servicio, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v29", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v30", hdrs["X-Dexter-Clon"])', count=9)
replace(tst, "# La cabecera del clon ya dice v29.",
        "# La cabecera del clon ya dice v30.", count=9)

test_58 = '''
    def test_58_silencio_189_dur195_v30_y_device_id_nuevo(self):
        # v30 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por sexta vez consecutiva (v25, v26, v27, v28, v29,
        # v30): (a) [201,436, 202,436] s y (b) [205,137, 206,137] s
        # por fin.txt - ultimo POST; gap 17,980/18,740 s (minimo de
        # la serie de 39 sesiones sigue 17,539 s de v24a; el gap (a)
        # es el segundo mas cercano al umbral, 0,480 s por encima);
        # device_id CAMBIA a 6ef83b0d... (primer cambio desde v24,
        # coincide con el reinicio del servicio que interrumpio el
        # primer intento de la pasada (a)). Y K07 /v1/client solo
        # cambia el id de cliente anonimo efimero + timestamps
        # (normalizado byte-identico a v29); JWKS sin rotacion 15a
        # ventana; LM de K01 13:47:07 GMT (SJC, cuarta generacion
        # distinta en cuatro ventanas), K02 nueva LM 18:15:33 GMT
        # (MIA, EXPIRED).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v30.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "201,436", "205,137", "17,980", "18,740", "6ef83b0d"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v30.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("0cfd826f", "byte-id", "15", "13:47:07", "18:15:33"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v30.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v30", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_58, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v29",
        "# Clon del backend de Dexter Copilot — v30")
replace(rdm, "Tests 109/109, router 305/305.",
        "Tests 109/109, router 305/305. **v30 establece el silencio ≥189 s en ambas pasadas con DUR=195 por sexta vez consecutiva, sin tocar ningún handler**: (a) [201,436, 202,436] s y (b) [205,137, 206,137] s desde el último POST; gap 17,980/18,740 s (el (a) es el segundo más cercano al umbral de la serie de 39 sesiones, 0,480 s por encima; mínimo sigue 17,539 s de v24a); novedad: el `device_id`/`install_id` CAMBIA a `6ef83b0d…` (primer cambio desde v24; coincide con el reinicio del servicio que interrumpió el primer intento de la pasada (a); causa NO VERIFICADA; el id vive en Local Storage, clave `dexter.access.unlocked`); propuesta: mantener DUR=195 en v31. Feed + Clerk 14ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 15ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v29); LM de K01 13:47:07 GMT (SJC, cuarta generación distinta en cuatro ventanas), K02 nueva LM 18:15:33 GMT (MIA, EXPIRED). Tests 110/110, router 305/305.")

print("Parche v30 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_58 nuevo), P5 README.")
