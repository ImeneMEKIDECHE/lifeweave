FROM python:3.14-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ATLAS_HOST=0.0.0.0 PORT=8504 ATLAS_DATA=/data ATLAS_SECURE=1
COPY requirements-atlas.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements-atlas.txt && python -m pip check
COPY atlas.py atlas.html demo_nora.py impact_engine.py relate_graph.py ./
COPY fixtures/nora-atlas.rl fixtures/
RUN mkdir -p /data && chown 10001:10001 /data && chmod 444 fixtures/nora-atlas.rl
USER 10001:10001
RUN python -c "import atlas; atlas.session('health', '')"
EXPOSE 8504
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=4)"
CMD ["python", "atlas.py"]
