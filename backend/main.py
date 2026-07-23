from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import time

app = FastAPI(title="AlphaForge AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

start_time = time.time()

@app.get("/")
def read_root():
    return {
        "message": "Welcome to TradeMind - AlphaForge AI Engine API Gateway Integration",
        "latency_ms": 0.1
    }

@app.get("/health")
def health_check():
    """
    Standard platform health check endpoint returning system indicators.
    """
    return {
        "status": "healthy",
        "service": "back-end",
        "uptime_seconds": int(time.time() - start_time),
        "timestamp": int(time.time())
    }
