# Docker — clon Dexter v3

## Resultado: NO VERIFICADO (el contenedor no puede arrancar en esta VM)

`docker compose up` + health + tests contra el contenedor **no se pudo
verificar**. La cadena de bloqueos, cada uno con evidencia en
`docker/logs/`, es terminal en este sandbox:

| Paso | Resultado | Evidencia |
|---|---|---|
| Instalar Docker | OK | Docker **29.1.3** (Ubuntu apt `docker.io` + `containerd` + `runc` 1.3.4). `docker version` responde. |
| Arrancar el daemon | OK con flags | Arranque por defecto **falla**: `failed to create NAT chain DOCKER: iptables: Failed to initialize nft: Operation not permitted`. Solo arranca con `dockerd --iptables=false --bridge=none` (logs `dockerd-v3*.log`). |
| `docker pull python:3.12-slim` | FALLA | El daemon no usa el proxy de egress para los blobs: `failed to copy: ... production.cloudfront.docker.com ... net/http: TLS handshake timeout` (3 intentos: `python:3.12-slim` x2, `hello-world` x1). El manifiesto si resuelve (`registry-1.docker.io` HEAD 401 en 0,75 s) y `curl` al mismo host responde en 0,9 s: el problema es el cliente del daemon, no la red. |
| Obtener la imagen por otra via | OK | `docker/fetch_image.py`: descarga via registry API con `curl` (proxy) + `docker load`. Imagen `python:3.12-slim` presente (43,3 MB, digest `217cb466a603...`). |
| Desempaquetar la imagen | OK con vfs | El driver `overlayfs` falla: el fs raiz lleva `nouserxattr` (`mount` lo muestra). Con `--storage-driver=vfs` la imagen carga y desempaqueta. |
| Arrancar CUALQUIER contenedor | FALLA (terminal) | `docker run` → `runc create failed: ... join container mntns: setns: operation not permitted` (con `--network host` y con `--network none`). Via rootless (user namespace con mapa 0..65535, `containerd` + snapshotter `native`, imagen importada y desempaquetada OK) el fallo es identico. Prueba directa: `os.setns` a un mount namespace recien creado → `EPERM` pese a tener `CAP_SYS_ADMIN`. **El sandbox bloquea `setns`; ningun runtime OCI puede arrancar contenedores aqui.** |

## Que se hizo en v3 (reutilizando el trabajo parcial previo)

- El trabajador anterior ya habia instalado Docker 29.1.3 y dejado
  `docker/logs/dockerd.log` + `containerd.log` (daemon que arranco y
  murio al intentar el pull). Se reutilizaron: no se reinstalo nada.
- Se probo el arranque con `--iptables=false --bridge=none`, el pull
  (3 intentos), la via `fetch_image.py` + `docker load`, el driver
  `vfs`, `docker run` (host/none), `ctr run --net-host`, el camino
  rootless completo (`docker/run_userns.py` + `containerd` con
  snapshotter `native`), y la prueba directa de `setns`.
- Se corrigio un **error real** de `docker-compose.yml` v1: faltaba el
  montaje de `./datos` (`server.py` lee `datos/templates-reales.json`
  y `datos/validacion-observada.json` al importar; sin el, el
  contenedor moria al arrancar). Anadidos: `./auth` (STRICT_AUTH),
  `STRICT_AUTH: "0"` por defecto, y `healthcheck` con stdlib
  (la imagen slim no trae `curl`/`wget`).
- YAML validado con `pyyaml`: estructura, volumenes (todos los `./`
  existen) y entorno. El plugin `docker compose` **no esta instalado**
  (`docker: unknown command: docker compose`); `docker compose config`
  no se pudo ejecutar.

## Archivos

| Archivo | Contenido |
|---|---|
| `../docker-compose.yml` | Compose v3 (corregido, sin probar en vivo). |
| `fetch_image.py` | Descarga `python:3.12-slim` via registry API + `curl` y monta el tar para `docker load`. |
| `python-3.12-slim.tar` | Imagen lista para `docker load` (43 MB). |
| `run_userns.py` | Lanza un comando en un user namespace con mapa 0..65535 (para el intento rootless). |
| `logs/` | `dockerd.log`, `containerd.log` (trabajador anterior), `dockerd-v3*.log`, `containerd-userns*.log` (v3). |
| `rootless/` | Restos del intento rootless (config de containerd; los snapshots extraidos se borraron). |
| `image-blobs/` | Manifiesto OCI descargado (`index.json`). |

## Como probarlo (en una maquina con Docker funcional)

```bash
cd ~/workspace/dexter-clon
docker compose config        # valida el YAML (aqui: plugin no instalado)
docker compose up -d --build # o: docker compose up -d
docker compose ps            # el contenedor debe estar healthy
curl -s http://127.0.0.1:18080/health            # 200, 72 B
curl -s http://127.0.0.1:18080/__clon/info      # modo_auth: desarrollo
curl -s -X POST http://127.0.0.1:18080/v1/access/status \
  -H 'Content-Type: application/json' -d '{"clientId":"x","appVersion":"3.5.3"}'
# -> 200 {"ok":true,"unlocked":true,"gate_enabled":false} (48 B)
docker compose logs -f
docker compose down -v       # para (borra el volumen de la BD)
```

Con `STRICT_AUTH=1` (editar el compose o `STRICT_AUTH=1 docker compose up`):
sin Bearer, `POST /v1/user/twitch-scope-prompt` debe dar
`401 {"ok":false,"error":"Not authenticated"}` (ver `auth/README-auth.md`).

## Que quedo NO VERIFICADO

- `docker compose up`, healthcheck, persistencia del volumen SQLite y
  tests contra el contenedor: nada de eso se ejecuto en esta VM por el
  bloqueo `setns` descrito arriba.
- El `healthcheck` del compose (python stdlib contra `/health`) no se
  ejecuto nunca dentro de un contenedor.
- Los servidores locales usados durante las pruebas (dockerd,
  containerd, servidores de test en 18081/18082) se pararon al final;
  puertos 18081/18082 libres confirmados. El servidor en 18083
  pertenece a otro trabajo (sesion-v3) y NO se toco.
