# Vibe Monitor Assignment

## Stack
- FastAPI (app) + Prometheus metrics (/metrics)
- Grafana (dashboards)
- Loki + Promtail (logs from containers)
- Tempo (traces via OTLP)
- Docker Compose to run everything

## Run
```bash
docker compose up -d --build
# check containers
docker compose ps
# hit the service
curl http://localhost:8000/hello
# simulate load
python3 traffic_simulation.py
