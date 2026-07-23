# AlphaForge AI — Monorepo Setup

Production-grade Identity, Research, and Workspace Platform for the TradeMind platform.

## Folder Hierarchy

- `/backend`: FastAPI service (Port `8000`)
- `/frontend`: Next.js web application (Port `3000`)
- `/database`: TimescaleDB / Postgres schemas configurations
- `/api-platform`: Reverse proxy, SDKs interfaces, and schemas specification contracts
- `/security-platform`: Zero Trust guards and encryption endpoints

## Local Setup

### Requirements
- Docker & Docker Compose (v2 or later)
- Python 3.12 (optional, for local development)
- Node.js 20+ (optional, for local development)

### Launching Services
To spin up all services including Postgres, Redis, the backend web service, and the Next.js frontend, execute:
```bash
docker compose up --build
```

Verify backend health checks:
```bash
curl http://localhost:8000/health
```

Verify frontend view:
```bash
curl http://localhost:3000/
```
