# Verificacion CLERK_SECRET_KEY (Kortex) — v41

Fecha: 2026-12-07 ~00:30 CET. Metodo: solo lectura (presencia/formato +
una llamada minima de identidad a la Clerk Backend API). **Ningun valor
de clave aparece en este documento.**

## Formato (`.env.clerk`, modo 0o600, 151 B)

- `CLERK_PUBLISHABLE_KEY`: presente=True, longitud=60, prefijo `pk_test_`=True
- `CLERK_SECRET_KEY`: presente=True, longitud=50, prefijo `sk_test_`=True
- Huella sha256 de la secret key: `32a99b633cce3e3d…` — coincide con la
  de `clerk.txt` actualizado (283 lineas, md5 `fcf3fe6b…`): es la MISMA
  clave en ambos ficheros, no una rotacion.

## Backend API (`GET https://api.clerk.com/v1/instance`)

- Status HTTP: 200
- `object`: instance
- `id` de instancia: ins_3N719aulnRvgItgvm0SCtAG6WaR
- `environment_type`: development
- `max_allowed_users`: 100
- Error: None

## Veredicto

- Secret key **verificada en vivo** contra la Clerk Backend API
  (status 200) — Clerk queda completo para el clon: con ella se
  pueden verificar JWTs y llamar a la Backend API
  (ver `docs-servicios/integracion-kortex-v41.md`).
- **Recomendacion pendiente (javier):** rotar esta secret key en el
  Dashboard de Clerk, porque paso por el chat; enviar la nueva como
  archivo, nunca por chat. La clave NO va en ningun ZIP ni en el
  codigo del clon: solo como variable de entorno `CLERK_SECRET_KEY`.
- Siguen faltando: OpenAI (`OPENAI_API_KEY`) y xAI (`XAI_API_KEY`).
