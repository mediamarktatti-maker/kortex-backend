#!/usr/bin/env python3
"""Parche v29 del clon Dexter (reproducible; backups .v28).

P1 — spec: sin cambios (0 endpoints nuevos; B270/C08 siguen libres).
P2 — docs nuevos `silencio-189-v29.md` (silencio >=189 s establecido
     en ambas pasadas con DUR=195, quinta vez consecutiva; gap
     18,893/18,576 s; device_id estable en 81763e0a..., 11a/12a pasada)
     y `k07-efimero-v29.md` (K07 /v1/client solo cambia el id de
     cliente anonimo efimero + timestamps; normalizado byte-identico
     a v28; JWKS 14a ventana sin rotacion; LM K01 14:31:04 GMT (ORD)
     — nueva generacion —, K02 nueva LM 17:35:23 GMT (ATL);
     comparacion clon en primer plano, leccion v27 aplicada;
     leccion de espera v29: polls con retardo, usar exec + sleep).
P3 — server.py: VERSION v28 -> v29; comentario del gate actualizado.
     Sin cambio de comportamiento: router 305/305.
P4 — tests: literales de cabecera v28 -> v29 en test_49/50/51/52/53/54/55/56
     (misma pauta que test_13 en v20 y test_49 en v22); nuevo
     test_57 (silencio DUR=195 v29 + K07 efimero + JWKS 14a).
P5 — README: titulo v29 + parrafo v29.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v28"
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
doc_silencio = """# Silencio >=189 s con DUR=195 — clon Dexter backend v29

**RECONSTRUIDO, no el backend real.** Sesión del cliente real 3.5.4
packed contra el clon v28 (DUR=195), informe en
`cliente-local/sesion-v29/informe-sesion-v29.md`.

## Silencio >=189 s — ESTABLECIDO EN AMBAS PASADAS (quinta vez consecutiva)

Método fin.txt − último POST (intervalo de 1 s por precisión de
segundo):

- (a) **[203,587, 204,587] s — ESTABLECIDO.**
- (b) **[204,717, 205,717] s — ESTABLECIDO.**
- Ancla proxy: [203,445, 204,445] / [204,540, 205,540] s; mismo
  veredicto. Última línea Chromium: +200,484 s (a) / +201,376 s (b)
  tras el último POST.

Quinta versión consecutiva (v25, v26, v27, v28, v29) en que el literal se establece
en las dos pasadas: v25 midió [204,192, 205,192] / [203,307, 204,307] s;
v26 midió [202,979, 203,979] / [204,684, 205,684] s;
v27 midió [202,983, 203,983] / [203,420, 204,420] s;
v28 midió [203,728, 204,728] / [203,665, 204,665] s.
DUR=195 cubre el peor jitter de arranque observado con ~10 s de
margen (silencio ≈ DUR + 17 − t_últimoPOST; fin − proxy_start
[212,750, 213,750] s (a) / [212,615, 213,615] s (b)). Con DUR=195 el bucle llega a t+205
(14 muestreos, no 13).

Invariante que SÍ se mantiene en ambas pasadas: **cero peticiones
tras el último POST en toda la ventana de 195 s**, Electron vivo en
los 14 muestreos. **Propuesta (harness, no `server.py`): mantener
DUR=195 en v30.**

## Gap 1ª→2ª manifiesto: clasificación v19 CONFIRMADA, no se reabre

- Gap (a) **18,893 s** (1ª +8,264 s / 2ª +27,157 s).
- Gap (b) **18,576 s** (1ª +7,433 s / 2ª +26,009 s).
- Ambos > 17,5 s; 2ª absolutas dentro de la banda observada
  25,34–30,00 s.

El mínimo de la serie (37 sesiones) sigue siendo 17,539 s (v24a);
los gaps de v29 quedan 1,4/1,1 s por encima del umbral. Criterio
(fijado en `criterios-sesion-v24.md`): reapertura solo si gap <
17,5 s. Vigilar en v30.

## `device_id` / `install_id`: estable en `81763e0a…`

Undécima y duodécima pasada consecutiva con el mismo id (v24a, v24b,
v25a, v25b, v26a, v26b, v27a, v27b, v28a, v28b, v29a, v29b); el anterior `07d4b22b…` no vuelve. El nuevo
queda confirmado como estable. Causa del cambio (v24) sigue NO
VERIFICADA. `install_id` == `device_id` en cada sesión. No es
regresión del clon (no asigna ni valida el id).
"""
with open(os.path.join(BASE, "silencio-189-v29.md"), "w", encoding="utf-8") as f:
    f.write(doc_silencio)

doc_k07 = """# K07 /v1/client: solo el cliente anónimo efímero cambia (v29)

**RECONSTRUIDO, no el backend real.** Decimotercera ventana feed + Clerk
(2026-12-06, 17:35:21–17:35:38 UTC), informe en
`feed-clerk-v29/informe-feed-clerk-v29.md` +
`feed-clerk-v29/resultados-v29.json`.

## Hallazgo: el cambio aparente de K07 no es un cambio del backend

El cuerpo crudo de `GET /v1/client` cambia de sha (`8bb3f3b2…` en
v28 → `1912c5cf…` en v29) con el mismo tamaño (300 B). El diff
muestra solo dos campos:

- `response.id`: `client_3N6q2Eg7I94iA…` (v28) →
  `client_3N6rnlyG9S0nyj…` (v29) — id de cliente anónimo nuevo por petición
  (sin cookie de sesión, Clerk crea un cliente efímero en cada
  `GET /v1/client`).
- `response.created_at` / `updated_at`: `1796577655451` →
  `1796578526038` — timestamps del cliente efímero.

Normalizando id (`client_<ID>`) y timestamps (a 0), **el cuerpo es
byte-idéntico al de v28** (verificado por comparación JSON
normalizada). Es el mismo comportamiento que v25/v26/v27/v28 ya documentaban
("normalizado, byte-idéntico"). **No es un cambio del backend.**

## LM de K01/K02 en v29: tercera generación distinta en tres ventanas

En v29 se hizo una sola pasada de sondeo:

- K01: LM `Sun, 06 Dec 2026 14:31:04 GMT`, PoP ORD,
  `CF-Cache-Status: HIT` — **nueva generación** (ni la de v27
  16:05:06 GMT DFW ni la antigua de v25/v28 11:48:28 GMT ATL):
  tercera LM distinta en tres ventanas. Cuerpo byte-idéntico.
  Es la oscilación de generaciones documentada en v25: el LM NO
  es un observable estable.
- K02: LM `Sun, 06 Dec 2026 17:35:23 GMT`, PoP ATL,
  `CF-Cache-Status: HIT` — **nueva generación** (v27/v28:
  17:11:29 GMT, EWR/ORD): la generación servida cambia de ventana
  en ventana. Cuerpo byte-idéntico.

Cuerpos byte-idénticos a v28. La lección de v25 sigue vigente: el
LM NO es un observable estable (varias generaciones en caché a la
vez, una por PoP); un LM nuevo o antiguo no es señal de nada
mientras el cuerpo sea byte-idéntico. En ventanas futuras basta
anotar LM + PoP.

## Resto de la ventana: sin cambios

11/11 sondas sin cambios reales (feed 3.5.4 byte-idéntico,
manifiesto 3.3.7, JWKS sin rotación **14ª ventana**, K03/K08/K09
estables; HEAD instalador 3.5.4 con mismo ETag/LM/
`Content-Length: 115048880`). El clon v28 sirve el feed
byte-idéntico al real de hoy (16/16 rutas de comparación
byte-idénticas a v28). C02/C04 bloqueados, no reintentados.

## Redacción (lección v25 aplicada)

Cabeceras redactadas **solo con regex anclada a `report/v4?s=`**:
6/6 ficheros Clerk con `s=<REDACTED>`, `set-cookie` a `<redacted>`
(10 líneas), **conteo de líneas preservado en los 11 ficheros**
(assert por fichero; 0 truncados, a diferencia de la primera pasada de v25).

## Lección de harness (comparación con el clon) — APLICADA en v29

El arranque del clon de comparación (18097) se hizo en primer plano
de `muse.exec` (python PID 21994, parado por PID exacto; puerto
18097 libre al terminar), como pedía la lección de v27 — sin `&`,
sin `clon.pid` de shell envoltorio. Incidencia de harness (sin
efecto en el resultado): el primer arranque se hizo con
`| tee log | head -5`; al cerrar `head`, el pipe se rompió y el
servidor dejó de responder (rc=52) tras 5 peticiones aunque el
proceso seguía vivo y en escucha. Se mató el proceso (PID 21892),
se re-arrancó **sin `head -5`** (solo `tee`) y la comparación se
repitió limpia. Lección de espera (v29): los `process.poll` con
timeout largo devuelven con ~190 s de retardo aparente mientras
la sesión avanza solo 15 s por tick — las esperas de sesión se
hicieron con `exec` + `sleep`, no con polls.
"""
with open(os.path.join(BASE, "k07-efimero-v29.md"), "w", encoding="utf-8") as f:
    f.write(doc_k07)

# --- P3: server.py ------------------------------------------------------
srv = os.path.join(BASE, "server.py")
backup(srv)
replace(srv, 'VERSION = "dexter-clon-backend-v28"',
        'VERSION = "dexter-clon-backend-v29"')
replace(srv,
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio):",
        "# + v24 (criterios de sesión, sin cambio) + v25 (silencio >=189 s con DUR=195 + LM K01/K02, sin cambio) + v26 (silencio >=189 s 2a vez consecutiva + K07 efimero, sin cambio) + v27 (silencio >=189 s 3a vez consecutiva + K07 efimero + LM K01 retrocede, sin cambio) + v28 (silencio >=189 s 4a vez consecutiva + K07 efimero + LM K01 11:48:28 ATL, sin cambio) + v29 (silencio >=189 s 5a vez consecutiva + K07 efimero + LM K01/K02 nuevas generaciones, sin cambio):")

# --- P4: tests ----------------------------------------------------------
tst = os.path.join(BASE, "tests", "test_server.py")
backup(tst)
replace(tst, 'self.assertIn("dexter-clon-backend-v28", hdrs["X-Dexter-Clon"])',
        'self.assertIn("dexter-clon-backend-v29", hdrs["X-Dexter-Clon"])', count=8)
replace(tst, "# La cabecera del clon ya dice v28.",
        "# La cabecera del clon ya dice v29.", count=8)

test_57 = '''
    def test_57_silencio_189_dur195_v29_y_k07_efimero(self):
        # v29 establece el silencio >=189 s en ambas pasadas con
        # DUR=195 por quinta vez consecutiva (v25, v26, v27, v28, v29): (a)
        # [203,587, 204,587] s y (b) [204,717, 205,717] s por
        # fin.txt - ultimo POST; gap 18,893/18,576 s (minimo de la
        # serie de 37 sesiones sigue 17,539 s de v24a); device_id
        # estable en 81763e0a... (11a/12a pasada consecutiva). Y K07
        # /v1/client solo cambia el id de cliente anonimo efimero
        # + timestamps (normalizado byte-identico a v28); JWKS sin
        # rotacion 14a ventana; LM de K01 14:31:04 GMT (ORD, nueva
        # generacion), K02 nueva LM 17:35:23 GMT (ATL).
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "silencio-189-v29.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("DUR=195", "203,587", "204,717", "18,893", "18,576", "81763e0a"):
            self.assertIn(frag, doc, frag)
        with open(os.path.join(base, "k07-efimero-v29.md"), encoding="utf-8") as f:
            doc_k07 = f.read()
        for frag in ("1912c5cf", "byte-id", "14", "14:31:04", "17:35:23"):
            self.assertIn(frag, doc_k07, frag)
        # Y el router sigue en 305: B269 sin_implementar, C07 externo_501.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(obj["total"], 305)
        rb = {e["id"]: e for e in obj["endpoints"]}
        self.assertEqual(rb["B269"]["implementacion"], "sin_implementar")
        self.assertEqual(rb["C07"]["implementacion"], "externo_501")
        # La cabecera del clon ya dice v29.
        status, hdrs, _, _ = self.jreq("GET", "/health")
        self.assertIn("dexter-clon-backend-v29", hdrs["X-Dexter-Clon"])


if __name__ == "__main__":
'''
replace(tst, '\n\nif __name__ == "__main__":', test_57, count=1)

# --- P5: README ---------------------------------------------------------
rdm = os.path.join(BASE, "README.md")
backup(rdm)
replace(rdm, "# Clon del backend de Dexter Copilot — v28",
        "# Clon del backend de Dexter Copilot — v29")
replace(rdm, "Tests 108/108, router 305/305.",
        "Tests 108/108, router 305/305. **v29 establece el silencio ≥189 s en ambas pasadas con DUR=195 por quinta vez consecutiva, sin tocar ningún handler**: (a) [203,587, 204,587] s y (b) [204,717, 205,717] s desde el último POST; gap 18,893/18,576 s (mínimo de la serie de 37 sesiones sigue 17,539 s de v24a); `device_id` estable en `81763e0a…` (11ª/12ª pasada consecutiva); propuesta: mantener DUR=195 en v30. Feed + Clerk 13ª ventana sin cambios reales (3.5.4 sigue, JWKS sin rotación, 14ª ventana); hallazgo: K07 `/v1/client` solo cambia el id de cliente anónimo efímero + timestamps (normalizado byte-idéntico a v28); LM de K01 14:31:04 GMT (ORD, nueva generación), K02 nueva LM 17:35:23 GMT (ATL). Tests 109/109, router 305/305.")

print("Parche v29 aplicado: P2 docs nuevos, P3 server.py, P4 tests (test_57 nuevo), P5 README.")
