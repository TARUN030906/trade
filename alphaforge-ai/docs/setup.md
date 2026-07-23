# Developer Setup Guide

This guide explains how to install dependencies and run the AlphaForge AI platform.

## System Prerequisites

Before starting, ensure you have the following installed:
- **Node.js**: `v20.x` or higher
- **Python**: `v3.12.x`
- **Docker**: `v24.x` or higher with Docker Compose

## Initial Repository Installation

1. Clone the repository and navigate into the folder:
   ```bash
   cd alphaforge-ai
   ```

2. Run the environment helper setup script:
   ```bash
   chmod +x infrastructure/scripts/setup.sh
   ./infrastructure/scripts/setup.sh
   ```

## Local Development Execution

### Launch dependencies with Docker Compose:
```bash
docker compose -f docker-compose.dev.yml up -d
```
This starts database targets (Postgres) and cache targets (Redis).

### Running Frontend:
```bash
cd apps/web
npm run dev
```

### Running Backend:
```bash
cd apps/api
python -m venv venv
# Activate virtual environment
source venv/bin/activate # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
Visit http://127.0.0.1:8000/docs for Swagger testing documentation.
