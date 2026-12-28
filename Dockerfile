FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLCONFIGDIR=/tmp/mpl OPENBLAS_NUM_THREADS=2
WORKDIR /workspace
RUN apt-get update && apt-get install -y --no-install-recommends fonts-wqy-zenhei libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 team
COPY . .
RUN mkdir -p .team dist && chown team:team .team dist && test -f app/e5/model_int8.onnx && test -f writing/usage_model.npz
USER team
EXPOSE 8080
CMD ["python","-X","utf8","team_server.py"]
