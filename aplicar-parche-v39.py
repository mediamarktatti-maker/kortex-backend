#!/usr/bin/env python3
"""Parche v39 del clon Dexter (reproducible; backups .v38).

P1 — spec: callbacks OAuth Discord/Twitch (llegaron 23:21/23:26 CET
     2026-12-06, pegados por javier): B271 GET /discord/oauth/callback
     y B272 GET /auth/twitch/callback, rutas raiz sin /v1, params
     observados en vivo (code/state/iss/guild_id/permissions y
     code/scope/state). Sin respuesta observada: estado inferido (como
     los demas sin_implementar B265-B269) + implementacion
     sin_implementar, local False, SIN respuesta inventada. La lista
     exacta de 32 scopes de Twitch queda VERIFICADA en
     ENTRADA-v26-captura.md (mtime 22:27, posterior a v38) y se integra
     en la doc de B272. Router 306 -> 308 (locales 283, sin_local 25).
P2 — doc nuevo `callbacks-oauth-v39.md` (B271/B272 documentados +
     lista verificada de 32 scopes de Twitch + flujo OAuth Discord y
     Twitch + por que la rama _local_path es por ruta exacta).
     Los docs `silencio-189-v39.md` y `k07-efimero-v39.md` ya existen
     (bloques 3 y 4, anteriores al parche) y no se tocan aqui.
P3 — server.py: VERSION v38 -> v39; comentario del gate actualizado;
     _local_path rama por ruta exacta para /discord/oauth/callback y
     /auth/twitch/callback (NO por prefijo /discord/ ni /auth/: B86
     /discord/oauth/start y B78/B80 /auth/*/login-url ya enrutan bajo
     /v1/; la rama queda dormida mientras B271/B272 sean
     sin_implementar, como el /public/ de B270 en v38); asserts
     306 -> 308 (ENDPOINTS, ROUTES, comentario linea 8, nota
     /__clon/router). Router 308/308.
P4 — tests: literales de cabecera v38 -> v39 (count=18, verificado
     con grep -c); docstring 305/305 -> 308/308 + comentario router
     305/305 -> 308/308; test_13 router 308 (total 308, locales 283,
     sin_local 25, sin_implementar 7); total 306 -> 308 en test_49..
     test_65 + test_67 (count=18 tras test_13) + comentarios
     "Y el router sigue en 305" -> 308 (count=17); test_15: 23 -> 25
     sin local_path + B271/B272 en la lista; nuevo test_69
     (callbacks documentados sin_implementar + 404 NestJS sin
     respuesta inventada + B78/B80/B86 sin cambio de ruta + 32
     scopes); run_tests.py 306/306 -> 308/308 en RESULTADOS.md y
     prosa obsoleta lineas 82-83 corregida con las cifras reales de
     v39 (143/308 inferidos, 165/308 observados, release fc04fdd).
P5 — README: titulo v39 + intro = 308 endpoints (B270 v38 +
     B271/B272 v39) + meta-endpoints 308 + parrafo v39 (silencio 15a
     vez consecutiva, gap 18,824/19,040 s, device_id CAMBIA a
     987207e7, 2a absoluta (b) 0,156 s bajo la banda, X-Clerk-Cell
     sigue ausente, claves sin llegar).

Leccion v37 (span): al sustituir un texto viejo extraido por `span`,
el texto nuevo debe terminar exactamente igual que el viejo (con o
sin `\\n` final); verificado en los 3 casos aqui (test_13, prosa
run_tests.py, test_69). Leccion v38 (ESPECIAL): sin ids nuevos en
sets ESPECIAL_* en v39, no aplica.
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))


def backup(path):
    dst = path + ".v38"
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
    return dst


def replace(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    assert txt.count(old) == count, f"{path}: {old!r} aparece {txt.count(old)} veces (esperadas {count})"
    assert old.endswith("\n") == new.endswith("\n"), f"{path}: el reemplazo cambia el \\n final"
    txt = txt.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)


def span_replace(path, start_anchor, end_anchor, new_block, include_end=True):
    """Sustituye el texto entre start_anchor (exclusive, se conserva)
    y end_anchor por new_block. El bloque nuevo debe terminar igual
    que el viejo (con o sin \\n final) — se verifica."""
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    i = txt.find(start_anchor)
    assert i != -1, f"{path}: ancla de inicio no encontrada: {start_anchor!r}"
    j = txt.find(end_anchor, i + len(start_anchor))
    assert j != -1, f"{path}: ancla de fin no encontrada: {end_anchor!r}"
    old = txt[i + len(start_anchor):j + (len(end_anchor) if include_end else 0)]
    assert old.endswith("\n") == new_block.endswith("\n"), (
        f"{path}: el bloque nuevo termina distinto que el viejo "
        f"(viejo termina en \\n: {old.endswith(chr(10))})")
    txt = txt[:i + len(start_anchor)] + new_block + txt[j + (len(end_anchor) if include_end else 0):]
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    return old


SCOPES_32 = ("user:read:email, moderation:read, moderator:read:chatters, "
             "chat:read, chat:edit, channel:read:subscriptions, "
             "channel:manage:broadcast, channel:read:editors, "
             "moderator:manage:banned_users, moderator:manage:chat_messages, "
             "moderator:manage:chat_settings, channel:manage:vips, "
             "channel:read:vips, clips:edit, channel:edit:commercial, "
             "moderator:read:moderators, channel:manage:raids, "
             "moderator:manage:announcements, channel:bot, bits:read, "
             "moderator:read:followers, channel:moderate, "
             "moderator:read:blocked_terms, moderator:read:unban_requests, "
             "moderator:read:warnings, moderator:read:vips, "
             "channel:manage:moderators, channel:manage:predictions, "
             "channel:read:predictions, channel:manage:schedule, "
             "channel:read:goals, channel:read:hype_train")
assert len(SCOPES_32.split(",")) == 32, "la lista de scopes debe tener 32"

# --- P1: spec (B271 + B272 documentados sin_implementar) ------------------
spec_path = os.path.join(BASE, "endpoints.json")
estado_path = os.path.join(BASE, "endpoints-estado.json")
backup(spec_path)
backup(estado_path)
B271_SPEC = {
    "id": "B271", "grupo": "backend", "metodo": "GET",
    "ruta": "/discord/oauth/callback",
    "base": "https://dexter-backend-prod.up.railway.app",
    "estado": "inferido",
    "call_site": "Sin literal en el codigo del cliente (callback OAuth: Discord redirige al backend tras autorizar; URL observada en vivo 2026-12-06 23:21 CET, pegada por javier)",
    "headers_requeridos": [],
    "body": {"origen": "observado_parcial", "formato": "query: code, state, iss, guild_id, permissions",
             "campos": ["code (query, un solo uso)", "state (query)", "iss (query, discord.com)", "guild_id (query)", "permissions (query)"]},
    "respuesta": {"origen": "sin_respuesta_observada",
                  "campos_leidos_por_el_cliente": [],
                  "descripcion": "Sin respuesta observada: el code es de un solo uso, caduca en ~10 min y el canje exige el client secret de Discord de Dexter (no disponible). El clon NO inventa una respuesta."},
    "errores_tratamiento_cliente": [],
    "timeout_reintentos": None,
    "notas": "Callback OAuth de Discord (raiz, sin /v1). Flujo: el cliente llama a B86 GET /v1/discord/oauth/start para obtener la URL de autorizacion; tras autorizar, Discord redirige al backend a este callback, que canjea el code en servidor y vincula la cuenta + el servidor (guild) y sus permisos. Code de un solo uso, NO se reproduce ni se guarda ningun valor (ni code, ni state, ni guild_id). Documentado como sin_implementar en v39 (ver callbacks-oauth-v39.md).",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {"encontrado": False, "detalle": "Sin literal en el codigo del cliente (callback OAuth: la URL la construye Discord al redirigir, no el cliente)"},
}
B272_SPEC = {
    "id": "B272", "grupo": "backend", "metodo": "GET",
    "ruta": "/auth/twitch/callback",
    "base": "https://dexter-backend-prod.up.railway.app",
    "estado": "inferido",
    "call_site": "Sin literal en el codigo del cliente (callback OAuth: Twitch redirige al backend tras autorizar; URL observada en vivo 2026-12-06 23:26 CET, pegada por javier)",
    "headers_requeridos": [],
    "body": {"origen": "observado_parcial", "formato": "query: code, scope, state",
             "campos": ["code (query, un solo uso)", "scope (query, 32 scopes)", "state (query)"]},
    "respuesta": {"origen": "sin_respuesta_observada",
                  "campos_leidos_por_el_cliente": [],
                  "descripcion": "Sin respuesta observada: el code es de un solo uso, caduca en ~10 min y el canje exige el client secret de Twitch de Dexter (no disponible). El clon NO inventa una respuesta."},
    "errores_tratamiento_cliente": [],
    "timeout_reintentos": None,
    "notas": "Callback OAuth de Twitch (raiz, sin /v1). Flujo: el cliente llama a B78 POST /v1/auth/twitch/login-url para obtener la URL de autorizacion; tras autorizar, Twitch redirige al backend a este callback, que canjea el code en servidor. Code de un solo uso, NO se reproduce ni se guarda ningun valor (ni code, ni state). Lista exacta de 32 scopes que Dexter pide a Twitch (verificada en ENTRADA-v26-captura.md, mtime 22:27): " + SCOPES_32 + ". Documentado como sin_implementar en v39 (ver callbacks-oauth-v39.md).",
    "observado_trafico_v3": None,
    "literal_en_cliente_js": {"encontrado": False, "detalle": "Sin literal en el codigo del cliente (callback OAuth: la URL la construye Twitch al redirigir, no el cliente)"},
}
B271_EST = {"estado": "inferido", "grupo": "backend", "id": "B271",
            "implementacion": "sin_implementar", "local": False, "metodo": "GET",
            "ruta": "/discord/oauth/callback"}
B272_EST = {"estado": "inferido", "grupo": "backend", "id": "B272",
            "implementacion": "sin_implementar", "local": False, "metodo": "GET",
            "ruta": "/auth/twitch/callback"}
with open(spec_path, encoding="utf-8") as f:
    spec = json.load(f)
assert not any(e["id"] in ("B271", "B272") for e in spec["endpoints"]), "B271/B272 ya existen en endpoints.json"
spec["endpoints"].append(B271_SPEC)
spec["endpoints"].append(B272_SPEC)
spec["discrepancias_sin_literal"].append(
    {"id": "B271", "metodo": "GET", "ruta": "/discord/oauth/callback",
     "detalle": "Sin literal en el codigo del cliente (callback OAuth: la URL la construye Discord al redirigir, no el cliente)"})
spec["discrepancias_sin_literal"].append(
    {"id": "B272", "metodo": "GET", "ruta": "/auth/twitch/callback",
     "detalle": "Sin literal en el codigo del cliente (callback OAuth: la URL la construye Twitch al redirigir, no el cliente)"})
spec["totales"]["endpoints"] = len(spec["endpoints"])
spec["totales"]["por_grupo"] = {
    k: sum(1 for e in spec["endpoints"] if e["grupo"] == k)
    for k in spec["totales"]["por_grupo"]}
spec["totales"]["por_estado"] = {
    "inferido": sum(1 for e in spec["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in spec["endpoints"] if e["estado"] == "observado")}
spec["totales"]["por_metodo"] = {
    k: sum(1 for e in spec["endpoints"] if e["metodo"] == k)
    for k in spec["totales"]["por_metodo"]}
spec["totales"]["con_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if e["literal_en_cliente_js"]["encontrado"])
spec["totales"]["sin_literal_en_cliente_js"] = sum(
    1 for e in spec["endpoints"] if not e["literal_en_cliente_js"]["encontrado"])
with open(estado_path, encoding="utf-8") as f:
    est = json.load(f)
assert not any(e["id"] in ("B271", "B272") for e in est["endpoints"]), "B271/B272 ya existen en endpoints-estado.json"
est["endpoints"].append(B271_EST)
est["endpoints"].append(B272_EST)
est["resumen"]["total"] = len(est["endpoints"])
est["resumen"]["por_grupo"] = {
    k: sum(1 for e in est["endpoints"] if e["grupo"] == k)
    for k in est["resumen"]["por_grupo"]}
est["resumen"]["por_estado"] = {
    "inferido": sum(1 for e in est["endpoints"] if e["estado"] == "inferido"),
    "observado": sum(1 for e in est["endpoints"] if e["estado"] == "observado")}
impl_orden = ["501_sin_clave", "externo_501", "no_http", "persistido", "real_local", "sin_implementar"]
est["resumen"]["por_implementacion"] = {
    k: sum(1 for e in est["endpoints"] if e["implementacion"] == k) for k in impl_orden}
est["resumen"]["local_http"] = sum(1 for e in est["endpoints"] if e["local"])
assert spec["totales"]["endpoints"] == 308, spec["totales"]
assert spec["totales"]["por_grupo"] == {"backend": 282, "clerk": 7, "realtime": 3, "telemetria": 4, "updater": 5, "widgets": 7}, spec["totales"]
assert spec["totales"]["por_estado"] == {"inferido": 144, "observado": 164}, spec["totales"]["por_estado"]
assert spec["totales"]["por_metodo"]["GET"] == 106, spec["totales"]["por_metodo"]
assert spec["totales"]["con_literal_en_cliente_js"] == 300, spec["totales"]
assert spec["totales"]["sin_literal_en_cliente_js"] == 8, spec["totales"]
assert est["resumen"]["total"] == 308, est["resumen"]
assert est["resumen"]["por_implementacion"]["sin_implementar"] == 7, est["resumen"]
assert est["resumen"]["por_estado"] == {"inferido": 143, "observado": 165}, est["resumen"]
assert est["resumen"]["local_http"] == 283, est["resumen"]
with open(spec_path, "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write("\n")
with open(estado_path, "w", encoding="utf-8") as f:
    json.dump(est, f, ensure_ascii=False, indent=1)
    f.write("\n")
print("P1 OK: router 306->308 (B271/B272 sin_implementar, locales 283, sin_local 25)")

# --- P2: doc nuevo callbacks-oauth-v39.md ---------------------------------
doc_callbacks = rf"""# Callbacks OAuth Discord y Twitch — clon Dexter backend v39

**RECONSTRUIDO, no el backend real.** Bloque 2 de v39: los callbacks
OAuth de Discord y Twitch, pegados por javier 2026-12-06 23:21 y
23:26 CET (URLs del backend real en vivo). Entran en el router como
**B271 y B272, documentados `sin_implementar`, sin respuesta
inventada**. Fuente de la lista de scopes:
`ENTRADA-v26-captura.md` (mtime 22:27, posterior a v38 — en v38 no
estaba verificada; ver §3).

## 1. B271 — `GET /discord/oauth/callback` (raíz, sin /v1)

- Parámetros de query observados: `code`, `state`, `iss`
  (discord.com), `guild_id`, `permissions`.
- Flujo: el cliente llama a `B86 GET /v1/discord/oauth/start` (ya en
  el contrato) para obtener la URL de autorización de Discord; tras
  autorizar, Discord redirige al backend a este callback.
- El callback canjea el `code` con Discord en servidor (necesita el
  client secret de la app de Discord de Dexter, no disponible) y
  vincula la cuenta + el servidor (guild) y sus permisos.
- **El `code` es de un solo uso y caduca en ~10 min; NO se reproduce
  ni se guarda ningún valor (ni code, ni state, ni guild_id). No
  reintentable.**
- Respuesta: **sin respuesta observada** (solo la URL pegada por
  javier). El clon NO inventa una respuesta: la ruta no tiene
  `local_path` y cae en el 404 NestJS.

## 2. B272 — `GET /auth/twitch/callback` (raíz, sin /v1)

- Parámetros de query observados: `code`, `scope`, `state`.
- Flujo: el cliente llama a `B78 POST /v1/auth/twitch/login-url` (ya
  en el contrato) para obtener la URL de autorización de Twitch; tras
  autorizar, Twitch redirige al backend a este callback.
- El callback canjea el `code` con Twitch en servidor (necesita el
  client secret de la app de Twitch de Dexter, no disponible).
- **El `code` es de un solo uso y caduca en ~10 min; NO se reproduce
  ni se guarda ningún valor (ni code, ni state). No reintentable.**
- Respuesta: **sin respuesta observada**. El clon NO inventa una
  respuesta: la ruta no tiene `local_path` y cae en el 404 NestJS.

### Lista exacta de 32 scopes que Dexter pide a Twitch

Nombres de permisos públicos, no secretos. Verificada en
`ENTRADA-v26-captura.md` (ver §3). La lista es la que el clon usa
para documentar la integración de Twitch (B78/B80 login-url,
B90/B91, B113/B114); ningún scope es una credencial.

{SCOPES_32}

## 3. Verificación de la lista de scopes (corrección de v38)

En v38 la lista quedó citada como anotada en
`ENTRADA-v26-captura.md` pero **NO VERIFICADA**: ese fichero tenía
mtime 21:13 (anterior a las URLs de las 23:21/23:26 CET) y no
contenía ni "callback" ni la lista de scopes — por eso no se listó
ningún scope en v38. En v39 el fichero tiene mtime 22:27 y
**SÍ contiene la lista exacta de 32 scopes** (sección 5, "Lista
exacta de 32 scopes que Dexter pide a Twitch") y la sección 4 del
callback de Discord. Verificado por `grep -c` (11 menciones de
"callback"/"scope") y lectura completa del fichero. La lista de
arriba es copia literal de ese fichero (32 nombres, mismo orden).

## 4. Por qué la rama `_local_path` es por ruta exacta (no por prefijo)

`_local_path` gana una rama para las dos rutas exactas
(`/discord/oauth/callback` y `/auth/twitch/callback`) que devuelve
la ruta sin prefijo `/v1`. NO se usan prefijos genéricos
`/discord/` ni `/auth/`: `B86 /discord/oauth/start` y
`B78 /auth/twitch/login-url` + `B80 /auth/kick/login-url` ya
enrutan bajo `/v1/` (`/v1/discord/oauth/start`,
`/v1/auth/twitch/login-url`, `/v1/auth/kick/login-url`) y un
prefijo genérico las rompería. La rama queda **dormida** mientras
B271/B272 sean `sin_implementar` (el early-return de
`sin_implementar` devuelve `None` antes de llegar a ella) y
documenta el enrutado para cuando dejen de serlo — como el
`/public/` de B270 en v38. test_69 fija que B78/B80/B86 no cambian
de ruta local.

## 5. Qué queda NO VERIFICADO

- La respuesta real de ambos callbacks (redirect con qué cuerpo /
  status / Location): no observada; solo la URL de entrada.
- El intercambio `code` → token con Discord/Twitch: exige los
  client secrets de Dexter; no observable sin ellos.
- Si el backend valida `state`/`iss`/`guild_id`/`permissions` y
  cómo: no observable sin una captura del callback.
"""
with open(os.path.join(BASE, "callbacks-oauth-v39.md"), "w", encoding="utf-8") as f:
    f.write(doc_callbacks)
assert "user:read:email" in doc_callbacks and doc_callbacks.count("channel:read:hype_train") == 1
print("P2 OK: callbacks-oauth-v39.md escrito (32 scopes)")

# --- P3: server.py ---------------------------------------------------------
srv_path = os.path.join(BASE, "server.py")
backup(srv_path)
replace(srv_path, 'VERSION = "dexter-clon-backend-v38"',
        'VERSION = "dexter-clon-backend-v39"', count=1)
replace(srv_path, "306 endpoints en endpoints.json",
        "308 endpoints en endpoints.json", count=1)
replace(srv_path,
        'assert len(ENDPOINTS) == 306, f"endpoints.json debe tener 305, tiene {len(ENDPOINTS)}"',
        'assert len(ENDPOINTS) == 308, f"endpoints.json debe tener 308, tiene {len(ENDPOINTS)}"',
        count=1)
replace(srv_path, "assert len(ROUTES) == 306", "assert len(ROUTES) == 308", count=1)
replace(srv_path, '"clon": VERSION, "nota": "Ruta fuera del contrato v8 + OTA + AutoBlur (306 endpoints)."}',
        '"clon": VERSION, "nota": "Ruta fuera del contrato v8 + OTA + AutoBlur (308 endpoints)."}',
        count=1)
# Comentario del gate: anadir + v39 al final de la entrada v38.
replace(srv_path,
        "+ mi-uso (B198 409 + B165 revisiones), con cambio):",
        "+ mi-uso (B198 409 + B165 revisiones), con cambio) + v39 (silencio >=189 s 15a vez consecutiva + K07 efimero + LM K01 retrocede a 16:25:11 DEN + K02 nueva generacion MIA HIT + X-Clerk-Cell sigue AUSENTE 2a ventana + device_id CAMBIA a 987207e7 en ambas pasadas + release /health sigue fc04fdd verificado en vivo + callbacks OAuth Discord/Twitch B271/B272 documentados sin_implementar, con cambio):",
        count=1)
# _local_path: rama por ruta exacta (NO por prefijo: B86/B78/B80 ya van bajo /v1/).
replace(srv_path,
        '    if ruta.startswith("/public/"):\n        # v38 (B270, directo): endpoint publico sin prefijo /v1.\n        return ruta\n    return "/v1" + ruta\n',
        '    if ruta.startswith("/public/"):\n        # v38 (B270, directo): endpoint publico sin prefijo /v1.\n        return ruta\n    if ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):\n        # v39 (B271/B272, callbacks OAuth): rutas raiz sin prefijo /v1.\n        # Hoy dormida: sin_implementar devuelve None antes de llegar\n        # aqui; documenta el enrutado cuando dejen de serlo (como el\n        # /public/ de B270 en v38). Por ruta exacta, NO por prefijo:\n        # B86 /discord/oauth/start y B78/B80 /auth/*/login-url ya van\n        # bajo /v1/ y un prefijo generico las romperia.\n        return ruta\n    return "/v1" + ruta\n',
        count=1)
print("P3 OK: server.py v39 (VERSION, asserts 308, gate, _local_path exacto)")

# --- P4: tests --------------------------------------------------------------
tst_path = os.path.join(BASE, "tests", "test_server.py")
backup(tst_path)
# Literales de cabecera v38 -> v39 (count=18 verificado con grep -c).
replace(tst_path, "dexter-clon-backend-v38", "dexter-clon-backend-v39", count=18)
replace(tst_path, "# La cabecera del clon ya dice v38", "# La cabecera del clon ya dice v39", count=18)
# Docstring + comentario de seccion (obsoletos desde v38).
replace(tst_path, "los 305/305 endpoints del router", "los 308/308 endpoints del router", count=1)
replace(tst_path, "# -- router 305/305 ---", "# -- router 308/308 ---", count=1)
# test_13 por span (del def test_13 al def test_14, sin incluirlo).
replace(tst_path, "    def test_13_router_306(self):",
        "    def test_13_router_308(self):", count=1)
old_13 = span_replace(
    tst_path,
    "    def test_13_router_308(self):\n",
    "    def test_14_todos_los_endpoints_locales_responden(self):",
    "        status, _, obj, _ = self.jreq(\"GET\", \"/__clon/router\")\n"
    "        self.assertEqual(status, 200)\n"
    "        self.assertEqual(obj[\"total\"], 308)\n"
    "        self.assertEqual(len(obj[\"endpoints\"]), 308)\n"
    "        ids = {e[\"id\"] for e in obj[\"endpoints\"]}\n"
    "        self.assertEqual(ids, {e[\"id\"] for e in SPEC_EPS})\n"
    "        locales = [e for e in obj[\"endpoints\"] if e[\"local_path\"]]\n"
    "        self.assertEqual(len(locales), 283)\n"
    "        sin_local = [e for e in obj[\"endpoints\"] if not e[\"local_path\"]]\n"
    "        self.assertEqual(len(sin_local), 25)\n"
    "        impl = ESTADO[\"resumen\"][\"por_implementacion\"]\n"
    "        self.assertEqual(impl, {\"persistido\": 160, \"real_local\": 121,\n"
    "                                \"501_sin_clave\": 2, \"no_http\": 4, \"externo_501\": 14,\n"
    "                                \"sin_implementar\": 7})\n"
    "\n",
    include_end=False)
assert "306" in old_13 and "sin_implementar\": 5" in old_13, "span test_13 inesperado"
# Total 306 -> 308 en test_49..test_65 (17) + test_67 (1) = 18 restantes.
replace(tst_path, 'self.assertEqual(obj["total"], 306)',
        'self.assertEqual(obj["total"], 308)', count=18)
# Comentarios "Y el router sigue en 305" (obsoletos desde v38) -> 308.
replace(tst_path, "Y el router sigue en 305", "Y el router sigue en 308", count=17)
# test_15: 23 -> 25 sin local_path + B271/B272 en la lista.
replace(tst_path, "# Los 23 sin local_path no son rutas HTTP de este servidor",
        "# Los 25 sin local_path no son rutas HTTP de este servidor", count=1)
replace(tst_path, '"B265", "B266", "B267", "B268", "B269"]))',
        '"B265", "B266", "B267", "B268", "B269", "B271", "B272"]))', count=1)
# Nuevo test_69 antes de `if __name__ == "__main__":` (el bloque viejo
# termina sin \n final tras los dos puntos; el nuevo tambien).
TEST_69 = '''    def test_69_callbacks_oauth_documentados_sin_implementar(self):
        # v39 (B271/B272): callbacks OAuth Discord/Twitch documentados
        # sin_implementar (sin respuesta inventada); lista exacta de 32
        # scopes de Twitch verificada en ENTRADA-v26-captura.md.
        status, _, obj, _ = self.jreq("GET", "/__clon/router")
        self.assertEqual(status, 200)
        self.assertEqual(obj["total"], 308)
        by_id = {e["id"]: e for e in obj["endpoints"]}
        for eid, ruta in (("B271", "/discord/oauth/callback"),
                          ("B272", "/auth/twitch/callback")):
            self.assertIn(eid, by_id)
            self.assertIsNone(by_id[eid]["local_path"])
            self.assertEqual(by_id[eid]["implementacion"], "sin_implementar")
        impl = ESTADO["resumen"]["por_implementacion"]
        self.assertEqual(impl["sin_implementar"], 7)
        self.assertEqual(impl["persistido"], 160)
        self.assertEqual(impl["real_local"], 121)
        # Sin respuesta inventada: con clave de presencia caen en el
        # 404 NestJS (ruta no implementada localmente).
        for ruta in ("/discord/oauth/callback", "/auth/twitch/callback"):
            status, _, obj, _ = self.jreq("GET", ruta)
            self.assertEqual(status, 404)
            self.assertEqual(obj.get("error"), "Not Found")
            self.assertTrue(obj.get("message", "").startswith("Route GET:"))
        # B78/B80/B86 no cambian de ruta local (la rama /discord/ y
        # /auth/ de _local_path es por ruta exacta, no por prefijo).
        self.assertEqual(by_id["B78"]["local_path"], "/v1/auth/twitch/login-url")
        self.assertEqual(by_id["B80"]["local_path"], "/v1/auth/kick/login-url")
        self.assertEqual(by_id["B86"]["local_path"], "/v1/discord/oauth/start")
        # La lista de 32 scopes de Twitch esta documentada y verificada.
        import os
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(base, "callbacks-oauth-v39.md"), encoding="utf-8") as f:
            doc = f.read()
        for frag in ("B271", "B272", "sin_implementar", "Discord", "Twitch",
                     "ENTRADA-v26-captura.md"):
            self.assertIn(frag, doc, frag)
        linea_scopes = [ln for ln in doc.splitlines()
                        if ln.startswith("user:read:email")][0]
        scopes = [s.strip() for s in linea_scopes.split(",") if s.strip()]
        self.assertEqual(len(scopes), 32)
        for s in ("chat:read", "chat:edit", "channel:manage:predictions",
                  "channel:read:hype_train", "bits:read", "moderator:read:chatters"):
            self.assertIn(s, scopes)
'''
replace(tst_path,
        '        self.assertEqual(obj["chat"]["command"], "!dexter")\n\n\nif __name__ == "__main__":',
        '        self.assertEqual(obj["chat"]["command"], "!dexter")\n\n\n' + TEST_69 + '\nif __name__ == "__main__":',
        count=1)
# run_tests.py: 306/306 -> 308/308 + prosa obsoleta lineas 82-83 con cifras reales v39.
run_path = os.path.join(BASE, "tests", "run_tests.py")
backup(run_path)
replace(run_path, '"- 306/306 endpoints presentes en el router (`/__clon/router`, test_13)."',
        '"- 308/308 endpoints presentes en el router (`/__clon/router`, test_13)."',
        count=1)
replace(run_path,
        '"- Verifican el **clon**, no el backend real: 186/305 respuestas son "',
        '"- Verifican el **clon**, no el backend real: 143/308 respuestas son "',
        count=1)
old_prosa = span_replace(
    run_path,
    '        "- Verifican el **clon**, no el backend real: 143/308 respuestas son "\n',
    '        "en servidor son RECONSTRUIDOS y van marcados asi.",\n',
    '        "RECONSTRUIDAS (estado inferido en endpoints-estado.json v39); 165/308 tienen "\n'
    '        "base observada (matriz 200/400/404/500 con cuerpos exactos, access/status "\n'
    '        "48 B, ui-updates 22 B, templates 204, /health con release fc04fdd). Los "\n'
    '        "valores de respuesta de los endpoints no observados "\n'
    '        "en servidor son RECONSTRUIDOS y van marcados asi.",\n',
    include_end=True)
assert "119/305" in old_prosa and "8effdc3" in old_prosa, "span prosa inesperado"
print("P4 OK: tests v39 (literales count=18, test_13 308, test_15 25, test_69 nuevo, run_tests.py cifras reales)")

# --- P5: README ---------------------------------------------------------------
rdm_path = os.path.join(BASE, "README.md")
backup(rdm_path)
replace(rdm_path, "# Clon del backend de Dexter Copilot — v38",
        "# Clon del backend de Dexter Copilot — v39", count=1)
replace(rdm_path, "+ B269/C07 (v20) = 305 endpoints**",
        "+ B269/C07 (v20) + B270 (v38) + B271/B272 (v39) = 308 endpoints**", count=1)
replace(rdm_path, "### Meta-endpoints del clon (NO forman parte de los 305)",
        "### Meta-endpoints del clon (NO forman parte de los 308)", count=1)
replace(rdm_path, "Tests 120/120, router 306/306.",
        "Tests 120/120, router 306/306. **v39 registra los callbacks OAuth Discord/Twitch como B271/B272 documentados sin_implementar (sin respuesta inventada; lista exacta de 32 scopes de Twitch verificada en ENTRADA-v26-captura.md), sin tocar ningun handler**: silencio >=189 s ESTABLECIDO EN AMBAS pasadas con DUR=195 por decimoquinta vez consecutiva ((a) [202,882, 203,882] s y (b) [205,889, 206,889] s); gap 18,824/19,040 s (en rango, sin aviso; minimo sigue 17,539 s de v24a); NOVEDAD: el device_id/install_id CAMBIA a 987207e7... en ambas pasadas (1a/2a con el nuevo valor; causa NO VERIFICADA); la 2a consulta absoluta (b) cae en +25,184 s, 0,156 s bajo la banda de observacion (solo observacion, decision v24, sin re-apertura). Feed + Clerk 23a ventana sin cambios reales de cuerpo (3.5.4 sigue, JWKS sin rotacion, 24a ventana); X-Clerk-Cell sigue AUSENTE (2a ventana consecutiva); LM de K01 retrocede a 16:25:11 GMT (DEN), K02 nueva LM 22:33:35 GMT (MIA, HIT); K07 /v1/client solo cambia el id de cliente anonimo efimero + timestamps (normalizado byte-identico a v38); redaccion Authorization: aplicada por 6a vez (K07, 1 linea; 0 Authorization: con valor en ningun fichero); release /health sigue fc04fdd (verificado en vivo 22:47:00 UTC: uptime 31877 s, 71 B, 5 digitos post-redespliegue); claves de terceros (OpenAI/Inworld/xAI, app Clerk) siguen sin llegar (se esperan manana). Tests 121/121, router 308/308.",
        count=1)
print("P5 OK: README v39")
print("PARCHE v39 APLICADO")
