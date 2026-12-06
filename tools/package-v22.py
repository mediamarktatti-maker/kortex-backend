#!/usr/bin/env python3
"""Empaqueta el clon Dexter v22 en ~/workspace/your_files/dexter-clon-backend-v22-20261206.zip.

Genera INDICE.md (inventario exacto con md5 y clasificacion
EXTRAIDO vs RECONSTRUIDO) y MD5SUMS.txt dentro del ZIP.
Verifica el ZIP con zipfile en memoria (sin extraer en /tmp).
No incluye los 364 archivos OTA (52 MB), los modelos ONNX, la copia
parcheada del cliente (62 MB) ni la BD: se referencian por ruta (ver README.md).
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "workspace/dexter-clon"
OUT = Path.home() / "workspace/your_files/dexter-clon-backend-v22-20261206.zip"

# (ruta en el ZIP, clasificacion, nota)
FILES = [
    ("server.py", "RECONSTRUIDO", "Servidor stdlib: router 305/305, SQLite, SSE, updater (sobre OTA firmado en /prod/ y /updater/), STRICT_AUTH, B97 real, B109 xAI real, ui-updates stored=N, cabeceras x-api-version/x-request-id + x-ratelimit-* por clase (v8), latest.yml/latest-mac.yml reales 3.5.4 (v18), gate sin_implementar en _local_path (v19, ampliado a B269 en v20; comentario v22). VERSION v22 (sin cambio de comportamiento: notas B91/B72 + doc cierre-barrido; feed 3.5.4 + intake Sentry 200 {})."),
    ("schema.sql", "RECONSTRUIDO", "39 tablas de entidades + 6 del clon, generado por tools/build.py (sin cambios en v3/v4/v5/v6/v7/v12/v13)."),
    ("endpoints.json", "EXTRAIDO", "Contrato v13 + 10 OTA + 4 AutoBlur (cliente 3.5.4) + B269/C07 (barrido v20): 305 endpoints."),
    ("entidades.json", "RECONSTRUIDO", "39 entidades, 350 campos, TODAS RECONSTRUIDO."),
    ("ota-manifest.json", "EXTRAIDO", "Manifiesto OTA decodificado prod-20261121T053940Z-ef84e45, 3.3.7, 364 archivos."),
    ("endpoints-estado.json", "RECONSTRUIDO", "Estado de implementacion de los 305 (B97 real_local en v3; B109 real_local en v6; U01 inferido->observado en v8; B265-B268 sin_implementar en v19; B269 sin_implementar + C07 externo_501 en v20)."),
    ("README.md", "RECONSTRUIDO", "Arquitectura, arranque, claves, limites honestos (v21: titulo v21, parrafo v21, tests 101; VERSION del servidor v21)."),
    ("INDICE.md", "RECONSTRUIDO", "Este inventario (generado por package-v21.py)."),
    ("MD5SUMS.txt", "RECONSTRUIDO", "md5 de cada archivo del ZIP (generado por package-v21.py)."),
    ("informe-v19.md", "RECONSTRUIDO", "Cambios v19 vs v18: AutoBlur del cliente 3.5.4 registrado B265-B268 sin_implementar (P1+P2 aplicados, P3 sin cambio deliberado) + correccion C-TOTALES (totales del router desactualizados desde v2) + correccion de IDs B100-B103 en colision; sesion packed vs v18 sin regresion (Sentry intake 200 {}); feed + Clerk tercera ventana sin cambios; replay strict 272/3/3/18; tests 99/99."),
    ("informe-v20.md", "RECONSTRUIDO", "Cambios v20 vs v19: B269 POST /billing/blur-hours (nuevo en 3.5.4) + C07 GET /v1/commerce/products (hueco heredado de 3.5.3) registrados sin handler (sin respuesta real observada); sesion packed 3.5.4 vs v19 sin regresion (AutoBlur en frio 0 intentos; electron.log 94 lineas); variantes Mac 3.5.4 sha512 4/4 con main.js identico; feed + Clerk cuarta ventana sin cambios; Docker sigue bloqueado; replay strict 272/3/3/18; tests 100/100."),
    ("informe-v22.md", "RECONSTRUIDO", "Cambios v22 vs v21: SIN cambio de comportamiento (router 305/305); notas v22 en B91 (mapeo /events\" completo: B49/B50 + B91 + B205) y B72 (variante 3.5.3 = misma ruta); 16 literales con comilla final verificados uno por uno + lazy chunks 3.5.3 chunk por chunk (73 vs 76, 0 rutas nuevas); correccion obsproject (pre-existe en 3.5.3, solo composite-blur.1780 es nuevo); silencio >=189 s CERRADO con ventana de 185 s ([189,26, 190,26] s (a) / [190,55, 191,55] s (b)); sesion packed 3.5.4 vs v21 sin regresion; feed + Clerk sexta ventana sin cambios (JWKS 7a ventana sin rotacion); replay strict 272/3/3/18; tests 102/102."),
    ("aplicar-parche-v22.py", "RECONSTRUIDO", "Script reproducible del parche de documentacion v22 (notas B91/B72 en spec, doc cierre-barrido, VERSION v22, test_50; backups .v21)."),
    ("cierre-barrido-v22.md", "RECONSTRUIDO", "Cierre del barrido: 16 literales con comilla final (tabla 16/16), lazy chunks 3.5.3 (73 vs 76), correccion obsproject a v21, silencio >=189 s cerrado."),
    ("ENTRADA-v23.md", "RECONSTRUIDO", "Siguiente bloque recomendado para la v23 (orden de impacto: sesion cliente 3.5.4 contra el clon v22, septima ventana feed + Clerk, cierre del barrido segunda parte: demas colas de v21 §2.3, AutoBlur/B269/C07/screen-watch reales solo con cuenta de javier, Docker, voz real; linea 429 cerrada)."),
    ("cliente-local/sesion-v22/informe-sesion-v22.md", "RECONSTRUIDO", "Bloque 1 v22: sesion cliente packed 3.5.4 contra clon v21 en DOS pasadas (sin DEXTER_CLON_API_KEY y con la clave real solo en memoria/entorno): manifiesto OTA x2 con main_mismatch byte-identico, 1 access/status 48 B, 1 ui-updates 200 (app_version 3.5.4), silencio [189,26, 190,26] s (a) / [190,55, 191,55] s (b) con ventana de 185 s (literal >=189 s CERRADO); AutoBlur en frio 0 intentos; electron.log 94 lineas; gaps 18,669/18,730 s; SIN regresion, sin parche."),
    ("feed-clerk-v22/informe-feed-clerk-v22.md", "RECONSTRUIDO", "Bloque 2 v22: feed R2 + Clerk sexta ventana (15:18 UTC): 11/11 sondas sin cambios (3.5.4, manifiesto 3.3.7, JWKS sin rotacion 7a ventana, K03/K07/K08/K09 estables; LM de K02 retrocede a 14:31:06 = otra copia en cache del edge); clon sirve feed byte-identico; C02/C04 bloqueados; sin parche."),
    ("revision-v22/informe-revision-v22.md", "RECONSTRUIDO", "Bloque 3 v22: cierre del barrido (16 literales con comilla final verificados uno por uno, 49 ocurrencias; lazy chunks 3.5.3 chunk por chunk, 73 vs 76, no cubiertos 101=101 identicos; control tn/Dt/Tj/Da 93 args; correccion obsproject; 0 endpoints nuevos)."),
    ("replay-v11/resultados-replay-v22.json", "RECONSTRUIDO", "Copia del replay v22 (strict 272/3/3/18, dev 114/3/161/18; server.py sha256 d2bff23b...)."),
    ("informe-v21.md", "RECONSTRUIDO", "Cambios v21 vs v20: SIN cambio de comportamiento (router 305/305); nota B178 con los 7 sub-paths /screen-watch/* (renderer L743); builder Pn() ({X-API-Key, X-Client-Timezone}, L674, 40 sitios) y AutoBlur enabled=false en frio (t4, main.js L53528) documentados; Retry-After/x-ratelimit no los emite el cliente (correccion v20); sesion packed 3.5.4 vs v20 sin regresion (silencio 188,0-189,7 s, literal >=189 s no establecido con certeza); feed + Clerk quinta ventana sin cambios (JWKS 6a ventana sin rotacion); barrido completo de los 76 chunks del renderer: 0 endpoints nuevos; replay strict 272/3/3/18; tests 101/101."),
    ("aplicar-parche-v21.py", "RECONSTRUIDO", "Script reproducible del parche de documentacion v21 (nota B178 en spec, docs builder-pn/autoblur-enabled, VERSION v21, test_49; backups .v20)."),
    ("builder-pn-v21.md", "RECONSTRUIDO", "Builder de cabeceras Pn() del cliente 3.5.4 (literales Pn()/mTe()/IZ()/MV(), renderer L674; 40 sitios; fallback por sha256, valor no reproducido)."),
    ("autoblur-enabled-v21.md", "RECONSTRUIDO", "AutoBlur enabled=false en frio (literales t4, main.js L53528; settings.json persistido manda; toggle por IPC autoblur:set-enabled)."),
    ("aplicar-parche-v20.py", "RECONSTRUIDO", "Script reproducible del parche de datos v20 (B269 + C07 en spec/router/estado, totales recomputados desde la lista, backups .v19)."),
    ("informe-v18.md", "RECONSTRUIDO", "Cambios v18 vs v17: feed R2 a 3.5.4 (P-U01, publicado 2026-12-06 12:29 UTC) + intake Sentry 200 {} (P-T02); sesion packed vs v17 sin regresion en dos pasadas; auditoria sin sondeo (T02 sondado, R01/R02 sin clave, U04 cubierto, U05 sin URL); replay strict 272/3/3/18 (U01a por referencia 3.5.3 desactualizada); tests 98/98."),
    ("informe-v17.md", "RECONSTRUIDO", "Cambios v17 vs v16: puerta global X-API-Key (401 MISSING/INVALID_API_KEY 38 B) + catch-all raiz 404 NestJS + exencion SSE; replay strict 273/3/2/18 sin regresion; Clerk publicos segunda ventana (JWKS sin rotacion); tests 98/98."),
    ("informe-v16.md", "RECONSTRUIDO", "Cambios v16 vs v15: SIN cambios de codigo; widgets W03/W04/W07 segunda ventana ESTABLE + S200 cuarta ventana ESTABLE (27/27) + 429 segundo intento NO OBSERVADA (0/40, acumulado 0/346); tests 97/97."),
    ("informe-v15.md", "RECONSTRUIDO", "Cambios v15 vs v14: SIN cambios de codigo; sesion del cliente packed contra el clon v14 VERIFICADA sin regresion (manifiesto x2 gap 18,780 s, access/status 48 B, electron.log 113 lineas); tests 97/97."),
    ("ENTRADA-v18.md", "RECONSTRUIDO", "Bloque ejecutado en v18 (orden de impacto: sesion cliente vs v17 con puerta de clave, auditoria endpoints sin sondeo R01/R02/T02, Clerk, Docker, voz real; linea 429 cerrada)."),
    ("ENTRADA-v19.md", "RECONSTRUIDO", "Bloque ejecutado en v19 (orden de impacto: sesion cliente vs v18, cliente 3.5.4, segunda ventana feed + Clerk, Clerk login, Docker, voz real; linea 429 cerrada)."),
    ("ENTRADA-v20.md", "RECONSTRUIDO", "Bloque ejecutado en v20 (orden de impacto: sesion cliente 3.5.4 contra el clon v19, variantes Mac 3.5.4 zip/arm64, cuarta ventana feed + Clerk, AutoBlur real solo con cuenta de javier, Docker, voz real; linea 429 cerrada)."),
    ("ENTRADA-v21.md", "RECONSTRUIDO", "Bloque ejecutado en v21 (orden de impacto: sesion cliente 3.5.4 contra el clon v20, quinta ventana feed + Clerk, segundo barrido del renderer 3.5.4, AutoBlur/B269/C07 reales solo con cuenta de javier, Docker, voz real; linea 429 cerrada)."),
    ("ENTRADA-v22.md", "RECONSTRUIDO", "Siguiente bloque recomendado para la v22 (orden de impacto: sesion cliente 3.5.4 contra el clon v21 con ventana alargada ~5 s para el literal >=189 s, sexta ventana feed + Clerk, cierre del barrido: 16 literales con comilla final + lazy chunks 3.5.3, AutoBlur/B269/C07/screen-watch reales solo con cuenta de javier, Docker, voz real; linea 429 cerrada)."),
    ("cliente-local/sesion-v20/informe-sesion-v20.md", "RECONSTRUIDO", "Bloque 1 v20: sesion cliente packed 3.5.4 contra clon v19 en DOS pasadas (sin DEXTER_CLON_API_KEY y con la clave real solo en memoria/entorno): manifiesto OTA x2 con main_mismatch byte-identico, 1 access/status 48 B, 1 ui-updates 200 (app_version 3.5.4), silencio 190,5/191,3 s; AutoBlur en frio 0 intentos; electron.log 94 lineas (cambio del cliente, no del clon); gaps 18,887/18,943 s; SIN regresion, sin parche."),
    ("cliente-local/sesion-v21/informe-sesion-v21.md", "RECONSTRUIDO", "Bloque 1 v21: sesion cliente packed 3.5.4 contra clon v20 en DOS pasadas (sin DEXTER_CLON_API_KEY y con la clave real solo en memoria/entorno): manifiesto OTA x2 con main_mismatch byte-identico, 1 access/status 48 B, 1 ui-updates 200 (app_version 3.5.4), silencio 188,7/188,0 s como limite inferior (literal >=189 s no establecido con certeza por precision de segundo del harness); AutoBlur en frio 0 intentos; electron.log 94 lineas; gaps 18,642/17,852 s; SIN regresion, sin parche."),
    ("feed-clerk-v20/informe-feed-clerk-v20.md", "RECONSTRUIDO", "Bloque 3 v20: feed R2 + Clerk cuarta ventana (14:31 UTC): 11/11 sondas sin cambios (3.5.4, manifiesto 3.3.7, JWKS sin rotacion 5a ventana, K03/K07/K08/K09 estables); clon sirve feed byte-identico; C02/C04 bloqueados; sin parche."),
    ("feed-clerk-v21/informe-feed-clerk-v21.md", "RECONSTRUIDO", "Bloque 2 v21: feed R2 + Clerk quinta ventana (14:56 UTC): 11/11 sondas sin cambios (3.5.4, manifiesto 3.3.7, JWKS sin rotacion 6a ventana, K03/K07/K08/K09 estables; LM de JWKS retrocede a 11:48:28 = hora de generacion del edge); clon sirve feed byte-identico; C02/C04 bloqueados; sin parche."),
    ("cliente-354/variantes-mac-v20/informe-variantes-mac-v20.md", "RECONSTRUIDO", "Bloque 2 v20: variantes Mac 3.5.4 (zip x64/arm64 + DMG arm64): sha512 4/4 MATCH; main.js md5 d1f5f4c9... identico en las 4; solo 10 ficheros .node difieren entre arquitecturas; firma macOS NO VERIFICADA (sin codesign en la VM); sin parche."),
    ("revision-v20/informe-revision-v20.md", "RECONSTRUIDO", "Bloque 6 v20: barrido de cobertura del cliente 3.5.4 (main.js 3/3, renderer 6/6 en /v1/; 2 huecos reales B269/C07 propuestos con IDs libres verificados; hosts nuevos 0; comportamientos nuevos 0; Docker re-probado: sigue bloqueado por setns)."),
    ("revision-v21/informe-revision-v21.md", "RECONSTRUIDO", "Bloque 3 v21: segundo barrido de cobertura del cliente 3.5.4 (los 76 chunks de dist/assets + 4 de dist-electron; renderer /v1/ 6/6, API fuera de /v1/ 218/319; 14 rutas nn() no escaneadas en v20 ya estaban en el router; pistas Pn()/t4/ratelimit cerradas; 0 endpoints nuevos; correccion OBS en renderer)."),
    ("sin-sondeo-v18.md", "RECONSTRUIDO", "Bloque 2 v18: auditoria de endpoints sin sondeo (T02 sondado 401 byte-identico a T01; R01/R02 handshake sin respuesta + controles GET 405/401; feed 3.5.4 publicado hoy; U04 cubierto; U05 sin URL; C02/C04 bloqueados)."),
    ("feed-r2-v18.md", "RECONSTRUIDO", "Re-fetch independiente del coordinador del feed R2 (13:54 UTC): 3.5.4 byte-identico al bloque 2; manifiesto sin cambios; instalador 3.5.4 existe (HEAD 200, 115.048.880 B)."),
    ("events-ticket-v7.md", "RECONSTRUIDO", "Bloque 1 v7: B90 sin sesion ya era 401 en strict; solo faltaba el orden de claves (ok-first); parche de datos propuesto."),
    ("s200-no-auth-v7.md", "RECONSTRUIDO", "Bloque 2 v7: S200_NO_AUTH re-verificado 27/27; 43/43 200 del sondeo clasificados, resto 0; sin parche."),
    ("429-real-v9.md", "RECONSTRUIDO", "Bloque 1 v9: 429 NO OBSERVADA (10 peticiones a B113, 8x401 + 2x sin respuesta; reparto multi-instancia); sin parche."),
    ("s200-resondeo-v9.md", "RECONSTRUIDO", "Bloque 2 v9: S200 27/27 ESTABLE en segunda ventana (2026-12-06 11:30 UTC); bug del parser proxy CONNECT documentado."),
    ("feed-r2-v9.md", "RECONSTRUIDO", "Bloque 3 v9: feed R2 SIN CAMBIOS en 3.5.3 (latest.yml/latest-mac.yml/manifiesto byte-identicos)."),
    ("reprobe-auditoria-v10.md", "RECONSTRUIDO", "Bloque 1 v10: auditoria de reprobe_curl.json (57 entradas): status_curl enganoso 52/57, status_curl_real y status_lines correctos 57/57, SIN discrepancia real; correcciones propuestas."),
    ("cliente-local/sesion-v10/informe-sesion-v10.md", "RECONSTRUIDO", "Bloque 2 v10: sesion cliente packed 3.5.3 contra clon v8 (180 s, feed .../prod): manifiesto OTA x2 (gap 18,603 s), 1 access/status 48 B, 1 ui-updates 200, silencio >=179 s; x-ratelimit-* sin efecto; SIN regresion, sin parche."),
    ("b178-registro-v12.md", "RECONSTRUIDO", "Bloque 1 v12: B178 registrado en reprobe_curl.json (57 -> 58 entradas, ms null con nota) + etiqueta server_sha256 del replay corregida."),
    ("cliente-local/sesion-v12/informe-sesion-v12.md", "RECONSTRUIDO", "Bloque 2 v12: sesion cliente packed 3.5.3 contra clon v11 (180 s, feed .../prod): manifiesto OTA x2 (gap 18,470 s), 1 access/status 48 B, 1 ui-updates 200, silencio >=189 s; diferencia cosmetica .env.local cerrada; SIN regresion, sin parche."),
    ("cliente-local/sesion-v19/informe-sesion-v19.md", "RECONSTRUIDO", "Bloque 1 v19: sesion cliente packed 3.5.3 contra clon v18 en DOS pasadas (sin DEXTER_CLON_API_KEY y con la clave real solo en memoria/entorno): manifiesto OTA x2 con main_mismatch byte-identico, 1 access/status 48 B, 1 ui-updates 200, silencio 189,7/189,3 s; Sentry intake 200 {} como el real; gap (b) 17,568 s clasificado timing Xvfb; SIN regresion, sin parche."),
    ("feed-clerk-v19/informe-feed-clerk-v19.md", "RECONSTRUIDO", "Bloque 3 v19: feed R2 + Clerk tercera ventana (14:07 UTC): 11/11 sondas sin cambios (3.5.4, manifiesto 3.3.7, JWKS sin rotacion 4a ventana, K03/K07/K08/K09 estables); clon sirve feed byte-identico; C02/C04 bloqueados; sin parche."),
    ("cliente-354/informe-cliente-354.md", "RECONSTRUIDO", "Bloque 2 v19: cliente Dexter 3.5.4 (main.js 2.115.671 B, md5 d1f5f4c9...; instaladores Win 115.048.880 B y DMG x64 139.469.394 B sha512 verificados): hallazgo AutoBlur (4 endpoints + relay + IPC + DoH); resto semantico identico a 3.5.3."),
    ("cliente-354/parches-propuestos.md", "RECONSTRUIDO", "Bloque 2 v19: parches P1/P2/P3 propuestos para AutoBlur (IDs B100-B103 corregidos a B265-B268 por el coordinador; P1+P2 aplicados, P3 sin cambio)."),
    ("cliente-local/sesion-v18/informe-sesion-v18.md", "RECONSTRUIDO", "Bloque 1 v18: sesion cliente packed 3.5.3 contra clon v17 en DOS pasadas (sin DEXTER_CLON_API_KEY y con la clave real solo en memoria/entorno): manifiesto OTA x2 con main_mismatch byte-identico, 1 access/status 48 B, 1 ui-updates 200, silencio 190,2/190,9 s; 0 401 de puerta en ambas; electron.log 113 lineas / proxy 7 eventos; SIN regresion, sin parche."),
    ("feed-r2-v13.md", "RECONSTRUIDO", "Bloque 1 v13: feed R2 SIN CAMBIOS (latest.yml/latest-mac.yml/manifiesto byte-identicos; 3.5.4 y latest-linux.yml en 404)."),
    ("log-message-v13.md", "RECONSTRUIDO", "Bloque 2 v13: ruido log_message REAL (3 lineas por peticion con cuerpo no leido) + desync keep-alive en cable (501 espurio); parche de log + drenaje propuestos y verificados."),
    ("s200-tercera-ventana-v14.md", "RECONSTRUIDO", "Bloque 1 v14: S200 tercera ventana ESTABLE (27/27, controles 4/4 identicos); sin parche."),
    ("chunked-desync-v14.md", "RECONSTRUIDO", "Bloque 2 v14: cuerpos chunked REPRODUCIDO (desync + bad_body); parche _es_chunked/_leer_chunked propuesto y verificado (suite 96/96, sonda 9/9)."),
    ("cliente-local/sesion-v15/informe-sesion-v15.md", "RECONSTRUIDO", "Bloque 1 v15: sesion del cliente packed contra el clon v14 VERIFICADA sin regresion (manifiesto x2, access/status 48 B, silencio >=189 s, electron.log 113 lineas multiset identico a V4/V12)."),
    ("widgets-w03-w07-v16.md", "RECONSTRUIDO", "Bloque 1 v16: widgets W03/W04/W07 segunda ventana ESTABLE (W07a-d y W03b byte-identicos); /widgets/health y W01 exactos en el clon; / y /test divergen fuera de alcance; sin parche."),
    ("s200-cuarta-ventana-v16.md", "RECONSTRUIDO", "Bloque 2 v16: S200 cuarta ventana ESTABLE (27/27, controles 4/4 identicos, 0 diferencias vs v14); sin parche."),
    ("429-real-v16.md", "RECONSTRUIDO", "Bloque 3 v16: 429 segundo intento NO OBSERVADA (0/40, acumulado 0/346; un bucket toco remaining 0 sin 429); decision v8 mantenida; recomendacion de cerrar la linea."),
    ("raiz-backend-v17.md", "RECONSTRUIDO", "Bloque 1 v17: puerta global X-API-Key observada en vivo (401 MISSING/INVALID_API_KEY 38 B; /health exento; 404 NestJS con clave); parche P1+P2 propuesto y verificado 12/12 en copia."),
    ("clerk-publico-v17.md", "RECONSTRUIDO", "Bloque 2 v17: endpoints Clerk publicos segunda ventana (JWKS byte-identico sin rotacion; environment byte-identico; bundle 5.125.12; K07/K08/K09 nuevos; K04/K05/K06 no ejecutados por aprobacion expirada); sin parche."),
    ("replay-clon-vs-sondeo-v11.md", "RECONSTRUIDO", "Bloque 1 v11: replay completo clon vs sondeo (296 entradas x dev+strict): strict 256/3/19/18 antes del parche; 5 parches propuestos P1-P5 con diffs."),
    ("jwks-reobservacion-v11.md", "RECONSTRUIDO", "Bloque 2 v11: JWKS de Clerk re-observado 2026-12-06 11:48 UTC, byte-identico, SIN ROTACION desde 2026-11-06."),
    ("jwks-fetched-v11.json", "EXTRAIDO", "JWKS de Clerk fetch 2026-12-06 11:48 UTC (450 B, sha256 5d8dd15b...; claves PUBLICAS)."),
    ("jwks-headers-v11.txt", "EXTRAIDO", "Cabeceras del fetch JWKS v11 (sin set-cookie)."),
    ("replay-v11/replay.py", "RECONSTRUIDO", "Script del replay clon vs sondeo (2 pasadas dev+strict; etiqueta server_sha256 corregida en v12)."),
    ("replay-v11/resultados-replay.json", "RECONSTRUIDO", "592 filas del replay post-parche (strict 272 EXACTO / 3 DIVERGENTE en v19; U01a por referencia 3.5.3 desactualizada)."),
    ("replay-v11/resultados-replay-v18.json", "RECONSTRUIDO", "Copia del replay v18 (strict 272/3/3/18, dev 114/3/161/18)."),
    ("replay-v11/resultados-replay-v19.json", "RECONSTRUIDO", "Copia del replay v19 (strict 272/3/3/18, dev 114/3/161/18; server.py sha256 46a2a309...)."),
    ("replay-v11/resultados-replay-v20.json", "RECONSTRUIDO", "Copia del replay v20 (strict 272/3/3/18, dev 114/3/161/18; server.py sha256 fdfe706f...)."),
    ("replay-v11/resultados-replay-v21.json", "RECONSTRUIDO", "Copia del replay v21 (strict 272/3/3/18, dev 114/3/161/18; server.py sha256 faa9a033...)."),
    ("replay-v11/resultados-replay-pre-parche.json", "RECONSTRUIDO", "592 filas del replay pre-parche (strict 256 EXACTO / 19 DIVERGENTE)."),
    ("replay-v11/sim-parche-p1.py", "RECONSTRUIDO", "Simulacion del parche P1 amplio (60/60); el parche aplicado es el refinado por pares observados (ver informe-v11)."),
    ("datos/r2-404.html", "EXTRAIDO", "Pagina 404 HTML generica de Cloudflare R2 (U01b, 27.150 B, sha256 62c1c0b2...)."),
    ("x-ratelimit-v8.md", "RECONSTRUIDO", "Bloque 1 v8: matriz RL 266/266, limites por ruta, ventana fija 60 s, modelo de capas; parche propuesto."),
    ("latest-yml-v8.md", "RECONSTRUIDO", "Bloque 2 v8: latest.yml electron-updater, feed R2 en vivo 3.5.3, cliente Linux nunca lo pide; parche P1+P2+P3."),
    ("datos/latest.yml.real", "EXTRAIDO", "latest.yml real del feed R2: 357 B, 3.5.4, sha256 dcee3111... (fetch 2026-12-06 13:54 UTC, v18)."),
    ("datos/latest-mac.yml.real", "EXTRAIDO", "latest-mac.yml real del feed R2: 864 B, 3.5.4, sha256 a7fb4f23... (fetch 2026-12-06 13:54 UTC, v18)."),
    ("cabeceras-v6.md", "RECONSTRUIDO", "Bloque 1 v6: cabeceras reales por familia + parche propuesto."),
    ("xai-efimera-v6.md", "RECONSTRUIDO", "Bloque 2 v6: endpoint publico xAI client_secrets + parche propuesto."),
    ("jwks-reobservado-v5.md", "RECONSTRUIDO", "Bloque 1 v5: JWKS re-observado en vivo, sin rotacion."),
    ("jwks-reobservado-20261206.body.json", "EXTRAIDO", "JWKS crudo re-observado (450 B, claves PUBLICAS)."),
    ("jwks-reobservado-20261206.headers.txt", "EXTRAIDO", "Cabeceras de la respuesta JWKS (redactadas)."),
    ("docker-compose.yml", "RECONSTRUIDO", "NO VERIFICADO: Docker no puede arrancar contenedores en esta VM (setns bloqueado); ver docker/README-docker.md."),
    ("datos/templates-reales.json", "EXTRAIDO", "Catalogo real: 277.253 B, 204 plantillas, sha256 0780982e... (sondeo B244)."),
    ("datos/validacion-observada.json", "EXTRAIDO", "81 issues de validacion exactos del sondeo (60 endpoints)."),
    ("datos/manifest-envelope.json", "EXTRAIDO", "Sobre OTA firmado real: 65.621 B, sha256 8015aa08..., prod-20261121T053940Z-ef84e45."),
    ("tools/build.py", "RECONSTRUIDO", "Generador de schema.sql y endpoints-estado.json. ATENCION: regenera el estado v1; no ejecutar sin revisar."),
    ("tools/actualizar-v2.py", "RECONSTRUIDO", "Aplicador de los hallazgos de captura total a la v2."),
    ("tools/extraer-validacion.py", "RECONSTRUIDO", "Extractor de issues de validacion desde el sondeo."),
    ("tools/package-v2.py", "RECONSTRUIDO", "Empaquetador v2."),
    ("tools/package-v3.py", "RECONSTRUIDO", "Empaquetador v3."),
    ("tools/package-v4.py", "RECONSTRUIDO", "Empaquetador v4."),
    ("tools/package-v5.py", "RECONSTRUIDO", "Empaquetador v5."),
    ("tools/package-v6.py", "RECONSTRUIDO", "Empaquetador v6."),
    ("tools/package-v7.py", "RECONSTRUIDO", "Empaquetador v7."),
    ("tools/package-v8.py", "RECONSTRUIDO", "Empaquetador v8."),
    ("tools/package-v12.py", "RECONSTRUIDO", "Empaquetador v12."),
    ("tools/package-v19.py", "RECONSTRUIDO", "Empaquetador v19."),
    ("tools/package-v21.py", "RECONSTRUIDO", "Este empaquetador (v20)."),
    ("tools/package-v22.py", "RECONSTRUIDO", "Este empaquetador (v22)."),
    ("spec/build_spec.py", "RECONSTRUIDO", "Generador de la spec."),
    ("spec/cliente.json", "EXTRAIDO", "Base URL, headers, 20 hosts, puntos de redireccion."),
    ("spec/endpoints.json", "EXTRAIDO", "Copia de la spec v12 (289)."),
    ("spec/entidades.json", "RECONSTRUIDO", "Copia de la spec."),
    ("spec/ota.json", "EXTRAIDO", "Manifiesto OTA + verificacion 364/364 sha256."),
    ("spec/resumen-inventario.md", "EXTRAIDO", "Resumen de inventario con discrepancias."),
    ("tests/test_server.py", "RECONSTRUIDO", "Suite unittest: 50 tests contra el servidor real (49 v21 + test_50 cierre barrido v22; test_20 intake {} y test_41 feed 3.5.4 en v18)."),
    ("tests/run_tests.py", "RECONSTRUIDO", "Runner que escribe tests/RESULTADOS.md (102 tests: servidor + realtime + auth)."),
    ("tests/RESULTADOS.md", "RECONSTRUIDO", "Salida real de la suite: 102/102 PASS."),
    ("realtime/realtime.py", "RECONSTRUIDO", "Puente STT/xAI/TTS stdlib: builders exactos, WS minimo RFC 6455, mocks locales."),
    ("realtime/test_realtime.py", "RECONSTRUIDO", "28 tests realtime (26 v5 + 2 mint xAI v6; sin claves, sin red externa)."),
    ("realtime/README-realtime.md", "RECONSTRUIDO", "Uso del puente realtime y de los mocks."),
    ("realtime/INTEGRACION.md", "RECONSTRUIDO", "Parche exacto aplicado a server.py para el puente realtime."),
    ("auth/auth_strict.py", "RECONSTRUIDO", "Verificacion JWT Clerk RS256 stdlib (STRICT_AUTH=1)."),
    ("auth/401-observados.json", "EXTRAIDO", "158 ids con el cuerpo 401 exacto del sondeo (B91 SSE aparte). En v12 las 4 variantes pasan a ok-first (orden exacto del real)."),
    ("auth/jwks-observado.json", "EXTRAIDO", "JWKS de Clerk observado (claves PUBLICAS; procedencia sin registro, ver ENTRADA-v5)."),
    ("auth/test_auth_strict.py", "RECONSTRUIDO", "24 tests STRICT_AUTH."),
    ("auth/INTEGRACION.md", "RECONSTRUIDO", "Parche exacto aplicado a server.py para STRICT_AUTH."),
    ("auth/README-auth.md", "RECONSTRUIDO", "Uso del modo STRICT_AUTH."),
    ("docker/README-docker.md", "RECONSTRUIDO", "Evidencia del bloqueo setns + procedimiento para verificar en otra maquina."),
    ("docker/fetch_image.py", "RECONSTRUIDO", "Obtiene python:3.12-slim por API de registro + docker load."),
    ("cliente-local/parche-cliente.py", "RECONSTRUIDO", "Parche reproducible: redirige la copia del cliente al clon local."),
    ("cliente-local/informe-integracion-cliente.md", "RECONSTRUIDO", "Sesion v1: cliente arranca, 1 sondeo + silencio."),
    ("cliente-local/sesion-v2/informe-sesion-v2.md", "RECONSTRUIDO", "Sesion v2 estable: 1 sondeo + silencio, replays 5/5."),
    ("cliente-local/sesion-v3/informe-sesion-v3.md", "RECONSTRUIDO", "Sesiones v3 packed: P1/P2/P2b/R1-R4, updater + reintentos al milisegundo."),
    ("cliente-local/sesion-v3/informe-sesion-v3-adenda.md", "RECONSTRUIDO", "Adenda v3: P1-repeat, R3b, R3c, R5 (ciclo externo [5,10,20,30] s)."),
    ("cliente-local/sesion-v3/informe-trigger-manifiesto-v4.md", "RECONSTRUIDO", "Bloque 1 v4: disparador 2a consulta OTA (foco + startup 20 s), sesion V4-trigger."),
    ("cliente-local/ui-updates/informe-otros-eventos-v5.md", "RECONSTRUIDO", "Bloque 2 v5: inventario 6 eventos/12 call sites + 5 sesiones en vivo + veredicto Ed25519."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-dropped-unreadable.json", "EXTRAIDO", "Body real ui-updates: dropped/unreadable (install_id redactado)."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-dropped-main-mismatch.json", "EXTRAIDO", "Body real ui-updates: dropped/main_mismatch (install_id redactado)."),
    ("cliente-local/ui-updates/otros-eventos-v5/body-failed-never-started.json", "EXTRAIDO", "Body real ui-updates: failed/never_started (install_id redactado)."),
    ("cliente-local/ui-updates/informe-ui-updates.md", "RECONSTRUIDO", "Body real de ui-updates: trigger OTA, cadena de llamadas, sha256 3664e9f9..."),
    ("cliente-local/ui-updates/body-real.json", "EXTRAIDO", "Body real de ui-updates (install_id redactado)."),
]


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    for rel, _, _ in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            continue
        assert (ROOT / rel).exists(), f"falta {rel}"
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    estado = json.loads((ROOT / "endpoints-estado.json").read_text())
    res = estado["resumen"]

    rows = []
    for rel, clas, nota in FILES:
        if rel in ("INDICE.md", "MD5SUMS.txt"):
            rows.append((rel, "-", "-", clas, nota))
            continue
        p = ROOT / rel
        rows.append((rel, str(p.stat().st_size), md5(p), clas, nota))

    indice = [
        "# INDICE.md — clon Dexter v22",
        "",
        f"Fecha de empaquetado: {fecha}",
        f"Router: 305/305 endpoints ({res['local_http']} con ruta HTTP local, "
        f"{res['total'] - res['local_http']} sin equivalente local).",
        f"Por implementacion: {json.dumps(res['por_implementacion'], ensure_ascii=False)}.",
        "Tests: 102/102 PASS (`python3 tests/run_tests.py`, ver tests/RESULTADOS.md).",
        "Integracion cliente: VERIFICADA contra v3 (packed, 180 s): manifiesto OTA x2 desde el clon, "
        "`main_mismatch` identico al real, ui-updates real, 1 sondeo access/status + silencio. "
        "v4: sesion V4-trigger (gap 2a consulta 19,147 s = 20 s - foco) y /health byte a byte. "
        "v5: JWKS re-observado sin rotacion; 3 bodies nuevos ui-updates (dropped/failed) contra el clon. "
        "v6: B109 xAI desbloqueado (endpoint publico verificado en docs.x.ai); cabeceras x-* alineadas. "
        "v7: B90 strict 401 byte-exacto (4 variantes 401 a ok-first, 158 endpoints strict byte-exactos); S200_NO_AUTH re-verificado 27/27 sin parche. "
        "v8: x-ratelimit-* aplicado (regla por clase 266/266, limites por ruta, ventana fija 60 s); latest.yml/latest-mac.yml reales 3.5.3 en las 4 rutas. "
        "v12: sin cambios de codigo; 429 NO OBSERVADA (B113, 10 peticiones), S200 27/27 ESTABLE en 2a ventana, feed R2 SIN CAMBIOS en 3.5.3. "
        "v18: feed actualizado a 3.5.4 (publicado 2026-12-06 12:29 UTC, verificado en vivo dos veces) + intake Sentry 200 {} como el real; "
        "T02 sondado (401 byte-identico a T01); sesion packed vs v17 sin regresion en dos pasadas; replay strict 272/3/3/18 (U01a diverge solo "
        "porque la referencia del sondeo es la 3.5.3 desactualizada). " 
        "v19: AutoBlur del cliente 3.5.4 registrado como B265-B268 sin_implementar (404 NestJS deliberado, gate _local_path); " 
        "sesion packed vs v18 sin regresion en dos pasadas (Sentry intake 200 {}); feed + Clerk tercera ventana sin cambios; " 
        "replay strict 272/3/3/18 sin regresion. "
        "v20: B269 (POST /billing/blur-hours, nuevo en 3.5.4) + C07 (GET /v1/commerce/products, hueco heredado de 3.5.3) " 
        "registrados sin handler (sin respuesta real observada); sesion packed 3.5.4 vs v19 sin regresion en dos pasadas " 
        "(AutoBlur en frio 0 intentos; electron.log 94 lineas); variantes Mac 3.5.4 sha512 4/4 con main.js identico; " 
        "feed + Clerk cuarta ventana sin cambios (JWKS sin rotacion, 5a ventana); Docker sigue bloqueado; " 
        "replay strict 272/3/3/18 sin regresion. "
        "v21: SIN cambio de comportamiento (router 305/305); nota B178 con los 7 sub-paths /screen-watch/*; "
        "builder Pn() y AutoBlur enabled=false en frio documentados con literales; Retry-After/x-ratelimit "
        "no los emite el cliente (correccion v20); sesion packed 3.5.4 vs v20 sin regresion (silencio "
        "188,0-189,7 s); feed + Clerk quinta ventana sin cambios (JWKS 6a ventana sin rotacion); barrido "
        "completo de los 76 chunks del renderer: 0 endpoints nuevos; replay strict 272/3/3/18 sin regresion. "
        "v22: SIN cambio de comportamiento (router 305/305); notas B91/B72; 16 literales con comilla final verificados uno por uno + lazy chunks 3.5.3 chunk por chunk (73 vs 76, 0 rutas nuevas); correccion obsproject (pre-existe en 3.5.3); silencio >=189 s CERRADO con ventana de 185 s; sesion packed 3.5.4 vs v21 sin regresion; feed + Clerk sexta ventana sin cambios (JWKS 7a ventana sin rotacion); replay strict 272/3/3/18 sin regresion.",
        "",
        "## Archivos",
        "",
        "| Archivo | Bytes | md5 | Origen | Nota |",
        "|---|---:|---|---|---|",
    ]
    for rel, size, h, clas, nota in rows:
        indice.append(f"| `{rel}` | {size} | `{h}` | {clas} | {nota} |")
    indice += [
        "",
        "## NO incluido en este ZIP (referenciado por ruta)",
        "",
        "- Los 364 archivos OTA del renderer (52.408.703 B, manifiesto "
        "`prod-20261121T053940Z-ef84e45`, app 3.3.7): ya estan en "
        "`dexter-backend-hallazgos-20261205.zip` y en disco en "
        "`~/workspace/dexter-forense/backend-hunt/ota-renderer/`. El clon los sirve "
        "desde `DEXTER_CLON_OTA_DIR` con verificacion sha256. El SOBRE firmado "
        "(65.621 B) SI esta en este ZIP (`datos/manifest-envelope.json`).",
        "- Los modelos ONNX (`dexter_wakeword.onnx`, `silero_vad.onnx`): ya estan en "
        "`dexter-onnx-ejecucion` y en el directorio OTA (`wakeword/`, `vad/`).",
        "- La copia parcheada del cliente (`cliente-local/app/`, 62 MB) y el cliente "
        "packed de pruebas (`cliente-local/sesion-v3/packed/`): el cliente "
        "extraido ya esta en los ZIPs forenses (v2 parte1, fuente-100, "
        "source-desempaquetado); aqui solo van el parche reproducible y los "
        "informes de sesion.",
        "- La base de datos `dexter-clon.db`: se crea al arrancar (`schema.sql`).",
        "- Los logs brutos de sesion (`cliente-local/sesion-v3/logs/`, "
        "`cliente-local/ui-updates/logs/`): en disco, no en el ZIP.",
        "",
        "## Verificacion",
        "",
        "- `python3 -m zipfile -t <zip>` limpio (sin extraer).",
        "- `MD5SUMS.txt` dentro del ZIP: `md5sum -c MD5SUMS.txt` tras extraer.",
        "",
    ]
    (ROOT / "INDICE.md").write_text("\n".join(indice), encoding="utf-8")

    sums = []
    for rel, _, _ in FILES:
        if rel == "MD5SUMS.txt":
            continue
        sums.append(f"{md5(ROOT / rel)}  {rel}")
    (ROOT / "MD5SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, _, _ in FILES:
            z.write(ROOT / rel, rel)
    # Verificacion en memoria (sin extraer).
    with zipfile.ZipFile(OUT) as z:
        bad = z.testzip()
        names = z.namelist()
        assert bad is None, f"ZIP corrupto en {bad}"
        assert sorted(names) == sorted(r for r, _, _ in FILES), "inventario del ZIP incompleto"
    print(f"ZIP: {OUT}  {OUT.stat().st_size} B  md5={md5(OUT)}  archivos={len(names)}")
    print("testzip: OK")


if __name__ == "__main__":
    main()
