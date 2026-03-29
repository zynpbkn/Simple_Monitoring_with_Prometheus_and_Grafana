import random
import time
from fastapi import FastAPI, Request, Response
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    Info,
    generate_latest,
    CONTENT_TYPE_LATEST,
    REGISTRY,
)

# ─────────────────────────────────────────
# Uygulama
# ─────────────────────────────────────────
app = FastAPI(title="Week8 Monitoring App", version="1.0.0")

# ─────────────────────────────────────────
# Prometheus Metrikleri
# ─────────────────────────────────────────
http_requests_total = Counter(
    "http_requests_total",
    "Toplam HTTP istek sayısı",
    ["method", "endpoint", "status_code"],
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP istek süresi (saniye)",
    ["method", "endpoint"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)

random_number_generated = Gauge(
    "random_number_generated",
    "Son üretilen rastgele sayı",
)

app_info = Info("application", "Uygulama bilgisi")
app_info.info({"version": "1.0.0", "name": "week8-monitoring-app"})


# ─────────────────────────────────────────
# Middleware – her istek için metrik kaydı
# ─────────────────────────────────────────
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    # /metrics endpoint'ini izleme dışında bırak (döngüsel veri kirliliğini önler)
    if request.url.path == "/metrics":
        return await call_next(request)

    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    endpoint = request.url.path
    method = request.method
    status = str(response.status_code)

    http_requests_total.labels(method=method, endpoint=endpoint, status_code=status).inc()
    http_request_duration_seconds.labels(method=method, endpoint=endpoint).observe(duration)

    return response


# ─────────────────────────────────────────
# Endpoint'ler
# ─────────────────────────────────────────
@app.get("/")
async def home():
    return {"message": "Merhaba! Week 8 İzleme Uygulamasına Hoşgeldiniz 🚀", "status": "running"}


@app.get("/status")
async def status():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "app": "week8-monitoring-app",
    }


@app.get("/random")
async def get_random():
    number = random.randint(1, 100)
    random_number_generated.set(number)
    return {"random_number": number}


@app.post("/echo")
async def echo(request: Request):
    body = await request.json()
    return {"echo": body}


@app.get("/metrics")
async def metrics():
    data = generate_latest(REGISTRY)
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)