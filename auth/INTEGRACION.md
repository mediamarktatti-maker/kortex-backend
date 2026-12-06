# INTEGRACION.md — enganche de STRICT_AUTH en `server.py`

> NO editar `server.py` a mano sin aplicar este parche exacto y sin
> verificarlo con el procedimiento de §4. Este archivo es la unica
> fuente del parche; `auth/auth_strict.py` NO se toca.

## 1. Que hace STRICT_AUTH

- Sin `STRICT_AUTH=1`: **nada cambia** (modo desarrollo v2).
- Con `STRICT_AUTH=1`: los 158 endpoints de `auth/401-observados.json`
  (los 159 del sondeo menos B91 SSE, que `server.py` ya gestiona con
  401 y cuerpo vacio) exigen `Authorization: Bearer <JWT Clerk>` valido
  (RS256, `kid` del JWKS observado, firma, `exp`, `iss`).
  Sin token valido → **401 con el cuerpo exacto observado** para ese
  endpoint. Con token valido → curso normal.
- Endpoints fuera de la tabla (27 con 200 `Not authenticated`, B01,
  B89/B77/B244 publicos, 404/500 observados) NO se tocan.

## 2. Parche exacto (3 cambios, todos en `server.py`)

### 2.1. Singleton perezoso — despues de la definicion de `VERSION`/`ROOT` (linea ~85)

```python
# ---- STRICT_AUTH (v3, auth/auth_strict.py) ---------------------------
# Sin STRICT_AUTH=1 no se carga nada (modo dev v2 intacto). Con
# STRICT_AUTH=1 se cargan el JWKS observado y la tabla 401; si faltan
# los archivos, el arranque FALLA en voz alta (mejor que un 401 silencioso).
_STRICT_AUTH = None


def _strict_auth():
    global _STRICT_AUTH
    if _STRICT_AUTH is None:
        if os.environ.get("STRICT_AUTH") != "1":
            _STRICT_AUTH = False
        else:
            from auth.auth_strict import StrictAuth
            _STRICT_AUTH = StrictAuth.from_files()
    return _STRICT_AUTH or None
```

### 2.2. Gancho en `_dispatch` — justo despues de `eid = ep["id"]`, ANTES de los bloques S500 / NO_EXISTEN_404 / S200_NO_AUTH / validacion

```python
        eid = ep["id"]
        # -- STRICT_AUTH (v3): JWT Clerk antes que nada (solo STRICT_AUTH=1).
        # La autenticacion precede a validacion y a handlers: en el real,
        # sin Bearer valido estos 158 endpoints devuelven 401 sea cual sea
        # el body. Los ids fuera de la tabla devuelven None y no se tocan.
        strict = _strict_auth()
        if strict is not None:
            r = strict.check(eid, self.headers.get("Authorization"))
            if r is not None:
                self._send_json(r[0], r[1])
                return
```

Orden justificado: el gancho va antes de S500/404/validacion porque
ninguno de esos ids esta en la tabla 401 (verificado al generar
`401-observados.json`: 0 solapes), asi que su comportamiento no cambia;
y va antes de la validacion porque en el backend real el 401 precede
al 400 `VALIDATION_FAILED`.

### 2.3. (Opcional pero recomendado) `/_clon/info` — reflejar el modo

En `_clon_meta`, sustituir:

```python
                "modo_auth": "desarrollo (sin verificacion JWT Clerk real; ver README)"})
```

por:

```python
                "modo_auth": ("strict (STRICT_AUTH=1, JWT Clerk RS256 verificado; ver auth/README-auth.md)"
                              if _strict_auth() is not None else
                              "desarrollo (sin verificacion JWT Clerk real; ver README)")})
```

### 2.4. Fail-fast en `main()` — despues de `DB = db_connect()` y antes de `srv = ThreadingHTTPServer(...)`

```python
    if os.environ.get("STRICT_AUTH") == "1":
        # Falla en voz alta al arrancar si faltan JWKS/tabla 401.
        _strict_auth()
```

## 3. Verificacion del parche (procedimiento ejecutado en v3, copia en /tmp)

1. Copiar el arbol (sin `cliente-local/`, `docker/`, `.db`) a
   `/tmp/dexter-clon-strict-test/`, aplicar el parche, y arrancar:
   `STRICT_AUTH=1 python3 server.py --port 18081 --db /tmp/.../t.db`.
2. Sin token: barrido de los 158 ids de `401-observados.json` contra
   sus rutas reales (`endpoints.json` + `__clon/router`): 158/158 con
   status 401 y cuerpo byte a byte igual al observado.
3. Con token de prueba valido (firmado con clave de test — NO valida
   contra el JWKS observado; para el e2e usar `auth_strict` con un JWKS
   de test o aceptar que el token real solo lo tiene un usuario Clerk):
   el endpoint pasa el gancho (ya no 401) y sigue su curso v2.
4. Sin `STRICT_AUTH`: `python3 tests/run_tests.py` sigue en verde
   (31/31 v2) — el parche no cambia el modo dev.
5. Con `STRICT_AUTH=1`: la suite v2 NO se espera en verde (los tests
   llaman sin Bearer a endpoints de la tabla y reciben 401): es el
   comportamiento correcto, no una regresion. No "arreglar" los tests
   para que pasen con STRICT_AUTH=1.

## 4. Limites conocidos (NO VERIFICADO)

- Token Clerk REAL nunca verificado de extremo a extremo: no existe
  ninguna sesion Clerk ni token real en el material; la verificacion
  RS256 se probo con claves generadas localmente (ver
  `auth/test_auth_strict.py`, 24/24) y contra el JWKS observado solo
  se probo el rechazo (firma falsa → `bad_signature`).
- Procedencia del JWKS observado: el archivo `jwks-observado.json`
  lo dejo el trabajador anterior sin registro de fetch (URL/hora) en
  `backend-hunt`; el `kid` coincide con el `instance_id` del
  environment observado (`ins_3F40...`), pero la descarga NO esta
  documentada. Si el JWKS rotara en Clerk, habria que re-observarlo.
- `iss` esperado: `https://clerk.dexterai.org` (derivado del
  `frontendApi` observado); sobreescribible con `DEXTER_CLERK_ISSUER`.
- Con token valido, los endpoints de la tabla devuelven los datos
  MOCK/persistidos del clon (v2), no los datos reales del usuario:
  el clon no tiene usuarios Clerk.
