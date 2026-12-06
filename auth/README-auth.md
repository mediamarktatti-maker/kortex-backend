# STRICT_AUTH — autenticacion JWT Clerk en el clon Dexter (v3)

## Que es

Puerta opcional que reproduce los **159 endpoints con 401** del sondeo
contra el backend real, sin tocar el modo desarrollo v2:

| Modo | Comportamiento |
|---|---|
| Sin flag (defecto) | Modo dev v2: ningun endpoint exige JWT; todo como en v2. |
| `STRICT_AUTH=1` | Los 158 endpoints de `401-observados.json` exigen `Authorization: Bearer <JWT Clerk>` valido. Sin token valido → **401 con el cuerpo exacto observado** en el sondeo. Con token valido → curso normal v2 (datos mock/persistidos del clon). |

El endpoint 159 es **B91 (SSE)**: ya lo gestiona `server.py` con 401 y
cuerpo vacio; por eso no esta en la tabla. T02 (telemetria) tampoco: su
401 es de envelope, no de Clerk.

## Archivos

| Archivo | Contenido |
|---|---|
| `auth_strict.py` | Verificacion RS256 con **solo stdlib** (`pow(sig, e, n)` + PKCS#1 v1.5 + SHA-256). Sin red, sin secretos. |
| `401-observados.json` | 158 ids → variante de cuerpo 401 observado. Generado de `resultados.json` del sondeo. |
| `jwks-observado.json` | JWKS publico observado (1 clave RSA 2048, kid `ins_3F40...`). Solo la clave PUBLICA; su valor nunca se imprime. |
| `test_auth_strict.py` | Tests 24/24 (ver abajo). |
| `INTEGRACION.md` | Parche exacto para engancharlo en `server.py` (3+1 cambios). |

## Reparto de cuerpos 401 observados (158)

| Variante | Nº | Cuerpo |
|---|---|---|
| `not_authenticated` | 109 | `{"ok":false,"error":"Not authenticated"}` |
| `not_auth_caps_msg` | 40 | `{"ok":false,"error":"NOT_AUTHENTICATED","message":"NOT_AUTHENTICATED"}` |
| `unauthorized` | 8 | `{"ok":false,"error":"UNAUTHORIZED"}` |
| `not_auth_caps` | 1 | `{"ok":false,"error":"NOT_AUTHENTICATED"}` (B259) |

## Reglas de verificacion JWT

- `alg` debe ser `RS256`; `kid` debe existir en el JWKS observado.
- Firma RSASSA-PKCS#1 v1.5 / SHA-256 verificada con aritmetica entera.
- `exp` obligatorio y posterior a ahora (sin tolerancia).
- `nbf`/`iat` (si existen) no posteriores a ahora + 60 s.
- `iss` debe ser exactamente `https://clerk.dexterai.org` (host
  `frontendApi` observado; sobreescribible con `DEXTER_CLERK_ISSUER`).
- No se verifica `aud` (los session tokens de Clerk no llevan `aud`
  estable) ni `sub`/`sid` (el clon no tiene usuarios Clerk).

## Como probarlo

```bash
# 1. Tests unitarios (claves RSA de prueba generadas en el test):
cd ~/workspace/dexter-clon
python3 -m unittest discover -s auth -v
# -> Ran 24 tests ... OK

# 2. End-to-end con el parche de INTEGRACION.md aplicado (copia en /tmp):
#    barrido sin token: 158/158 con 401 y cuerpo byte a byte observado;
#    con token de prueba valido (JWKS de test): 201, curso normal v2;
#    suite v2 sin STRICT_AUTH: 31/31 PASS.
#    Ver INTEGRACION.md §3 para el procedimiento exacto.
```

## Que quedo NO VERIFICADO

- **Token Clerk REAL nunca verificado de extremo a extremo**: no hay
  ninguna sesion ni token real en el material. La verificacion RS256 se
  probo con claves generadas localmente (24/24) y contra el JWKS
  observado solo se probo el rechazo (firma falsa → `bad_signature`).
- **Procedencia del JWKS observado**: el archivo lo dejo el trabajador
  anterior sin registro de fetch (URL/hora) en `backend-hunt`. El `kid`
  coincide con el `instance_id` del environment observado
  (`ins_3F40...`), pero la descarga NO esta documentada. Si Clerk rota
  las claves, hay que re-observar el JWKS.
- Con token valido, los endpoints devuelven los datos MOCK/persistidos
  del clon, no los datos reales del usuario.
- La suite v2 con `STRICT_AUTH=1` NO se espera en verde (los tests
  llaman sin Bearer y reciben 401): es el comportamiento correcto, no
  una regresion.
