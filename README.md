# URL Shortener (ESOF401)

Small URL shortener in Python with Docker packaging, GitHub Actions CI, Prometheus and Grafana monitoring,
and Grafana Loki for log collection.

- **Author:** Ilias Evloev
- **Student ID:** 20222022786
- **Course:** ESOF401 Software Deployment and Maintenance, 2026-27

## Architecture and tools

- **Application** - Python 3.12, standard library only, JSON logs, `/metrics` endpoint
- **Docker and Docker Compose** - packages the app and runs it together with the other tools
- **GitHub Actions** - pipeline with three stages: build, test, package
- **Prometheus + Grafana** - scrapes `/metrics` every 5 seconds, dashboard with four panels
- **Grafana Loki with Alloy** - collects the JSON logs and allows filtering by level

## Run

Requirements: Docker Desktop with Compose, 8 GB RAM.

    docker compose up -d --build
    docker compose ps

| Service | Address |
|---|---|
| Application | http://localhost:8000/health |
| Prometheus | http://localhost:9090/targets |
| Grafana | http://localhost:3000 (admin / admin, local demo only) |

## API

| Method | Path | Description |
|---|---|---|
| GET | /health | health status |
| POST | /shorten | creates a short link, body: {"url": "https://example.com"} |
| GET | /r/{code} | redirects to the original address |
| GET | /slow | slow request, one second |
| GET | /fail | deliberately returns status 500 |
| GET | /metrics | Prometheus metrics |

## Test

Python 3.10 or newer; the application must already be running.

    python -m unittest discover -s tests -v

## Logs in Grafana (Explore, Loki)

    {service="shortener"}
    {service="shortener", level="error"}

## Stop

    docker compose down
