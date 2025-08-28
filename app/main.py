import logging
import random
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.metrics import record_metrics

# ---- Logging: structured + request ids in traces ----
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("vibe-app")

# ---- OpenTelemetry (traces) ----
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

resource = Resource.create({"service.name": "vibe-fastapi", "service.version": "1.0.0"})
provider = TracerProvider(resource=resource)
processor = BatchSpanProcessor(OTLPSpanExporter(endpoint="http://tempo:4318/v1/traces"))
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)

app = FastAPI(title="Vibe Monitor Assignment")

# Auto-instrument FastAPI routes for tracing
FastAPIInstrumentor.instrument_app(app)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.time() - start
        record_metrics(request.method, request.url.path, status_code, duration)
        log.info(
            "request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": status_code,
                "duration_ms": round(duration * 1000, 2),
            },
        )

@app.get("/hello")
async def hello():
    # Simulate work + random latency & occasional error to show in graphs
    with tracer.start_as_current_span("hello_work"):
        delay = random.uniform(0.1, 0.6)
        time.sleep(delay)
        if random.random() < 0.05:
            # 5% chance of failure (for logs/metrics visibility)
            log.error("simulated error in /hello")
            return JSONResponse({"error": "simulated failure"}, status_code=500)
        return {"message": "Hello, Vibe Monitor!", "delay": round(delay, 3)}

@app.get("/metrics")
async def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
