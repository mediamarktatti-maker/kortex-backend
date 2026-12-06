# Kortex backend (clon Dexter v39) — Python 3 stdlib, sin dependencias.
# Railway usa este Dockerfile (ver railway.json: builder DOCKERFILE).
# El Procfile queda como alternativa para el builder Nixpacks.
FROM python:3.12-slim

WORKDIR /app

# Todo el repo (código + datos + spec + tests). Sin replay-v11/ ni
# feed-clerk-v*/: son historial de verificación, no código (ver DEPLOY-RAILWAY.md).
COPY . /app

ENV PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0
# PORT lo inyecta Railway en cada despliegue; server.py lo lee con
# fallback a DEXTER_CLON_PORT y a 18080 en local.

EXPOSE 18080

HEALTHCHECK --interval=10s --timeout=5s --retries=5 --start-period=5s \
  CMD python3 -c "import os,urllib.request;urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','18080')+'/health',timeout=5)"

CMD ["python3", "server.py"]
