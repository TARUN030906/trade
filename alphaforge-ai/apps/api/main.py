from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import redis.asyncio as aioredis
from config import settings
from database import get_db_session, engine
import time
import logging

# Configure system logs formatters
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "service": "api", "message": "%(message)s"}'
)
logger = logging.getLogger("alphaforge-api")

app = FastAPI(title="AlphaForge AI Gate Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from core.routers.identity import router as identity_router
from core.routers.auth import router as auth_router
from core.routers.profile import router as profile_router
from core.routers.sessions import router as sessions_router
from core.routers.workspaces import router as workspaces_router
from core.routers.organizations import router as organizations_router
from core.routers.roles import router as roles_router
from core.routers.permissions_router import router as permissions_router
from core.routers.market_data import router as market_data_router
from core.routers.chart_workspace import router as chart_workspace_router
from core.routers.ta import router as ta_router
from core.routers.patterns import router as patterns_router
from core.routers.decision import router as decision_router
from core.routers.news import router as news_router
from core.routers.regime import router as regime_router
from core.routers.derivatives import router as derivatives_router
from core.routers.portfolio import router as portfolio_router
from core.routers.oms import router as oms_router
from core.routers.strategy import router as strategy_router
from core.routers.alerts import router as alerts_router
from core.routers.assistant import router as assistant_router
from core.routers.analytics import router as analytics_router
from core.routers.personalization import router as personalization_router
from core.routers.collaboration import router as collaboration_router
from core.routers.collaboration_sync import router as collaboration_sync_router
from core.routers.replay import router as replay_router
from core.routers.replay_sync import router as replay_sync_router
from core.routers.risk import router as risk_router
from core.routers.risk_sync import router as risk_sync_router
from core.routers.optimization import router as optimization_router
from core.routers.ml_router import router as ml_router
from core.routers.mlops_router import router as mlops_router
from core.routers.fundamental_router import router as fundamental_router
from core.routers.macro_router import router as macro_router
from core.routers.corporate_router import router as corporate_router
from core.routers.workflow_router import router as workflow_router
from core.routers.plugin_router import router as plugin_router
from core.routers.admin_gateway import router as admin_gateway_router
from core.routers.billing_router import router as billing_router
from core.routers.gateway_router import router as gateway_router
from core.routers.security_router import router as security_router
from core.routers.observability_router import router as observability_router
from core.routers.disaster_router import router as disaster_router
from core.routers.agent_router import router as agent_router
from core.routers.analytics_router import router as analytics_router
from core.routers.global_intelligence_router import router as global_intelligence_router
from core.routers.marketplace import router as marketplace_router
from core.routers.quant_research import router as quant_research_router
from core.routers.research import router as research_router
from core.routers.knowledge_platform import router as knowledge_router
from core.routers.workflow_studio import router as workflow_studio_router
from core.routers.digital_twin import router as digital_twin_router
from core.routers.aiops import router as aiops_router
from core.routers.dashboard_router import router as dashboard_router
from core.routers.coach import router as coach_router
from core.routers.devops import router as devops_router
from core.routers.performance import router as performance_router

app.include_router(dashboard_router)
from core.middleware.gateway_middleware import APIGatewayMiddleware
import core.routers.market_data as md_router_module
from core.services.market_data.feed_manager import FeedManager

# Rate limiting slowapi setup
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from core.middleware.rate_limit import limiter

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CSRF middleware
from core.middleware.csrf import CSRFMiddleware
app.add_middleware(CSRFMiddleware)
app.add_middleware(APIGatewayMiddleware)

app.include_router(identity_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(sessions_router)
app.include_router(workspaces_router)
app.include_router(organizations_router)
app.include_router(roles_router)
app.include_router(permissions_router)
app.include_router(market_data_router)
app.include_router(chart_workspace_router)
app.include_router(ta_router)
app.include_router(patterns_router)
app.include_router(decision_router)
app.include_router(news_router)
app.include_router(regime_router)
app.include_router(derivatives_router)
app.include_router(portfolio_router)
app.include_router(oms_router)
app.include_router(strategy_router)
app.include_router(alerts_router)
app.include_router(assistant_router)
app.include_router(analytics_router)
app.include_router(personalization_router)
app.include_router(collaboration_router)
app.include_router(collaboration_sync_router)
app.include_router(replay_router)
app.include_router(replay_sync_router)
app.include_router(risk_router)
app.include_router(risk_sync_router)
app.include_router(optimization_router)
app.include_router(ml_router)
app.include_router(mlops_router)
app.include_router(fundamental_router)
app.include_router(macro_router)
app.include_router(corporate_router)
app.include_router(workflow_router)
app.include_router(plugin_router)
app.include_router(admin_gateway_router)
app.include_router(billing_router)
app.include_router(gateway_router)
app.include_router(security_router)
app.include_router(observability_router)
app.include_router(disaster_router)
app.include_router(agent_router)
app.include_router(analytics_router)
app.include_router(global_intelligence_router)
app.include_router(marketplace_router)
app.include_router(quant_research_router)
app.include_router(research_router)
app.include_router(knowledge_router)
app.include_router(workflow_studio_router)
app.include_router(digital_twin_router)
app.include_router(aiops_router)
app.include_router(coach_router)
app.include_router(devops_router)
app.include_router(performance_router)


@app.on_event("startup")

async def startup_event():

    import os
    if os.getenv("TESTING") == "true":
        logger.info("Skipping background pipelines setup in test environment.")
        # Auto-create database tables under SQLite for unit tests
        from database import get_db_engine, Base
        import os
        import importlib
        
        # Load all models to populate SQLAlchemy metadata registry
        models_dir = os.path.join(os.path.dirname(__file__), "core", "models")
        if os.path.exists(models_dir):
            for filename in os.listdir(models_dir):
                if filename.endswith(".py") and not filename.startswith("__"):
                    module_name = f"core.models.{filename[:-3]}"
                    try:
                        importlib.import_module(module_name)
                    except Exception as e:
                        logger.warning(f"Failed to dynamic import {module_name}: {e}")

        async with get_db_engine().begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Dynamic test database tables created successfully.")
        return

    # Instantiate global feed manager and start pipelines
    feed_mgr = FeedManager()
    await feed_mgr.start()
    md_router_module.feed_manager_instance = feed_mgr
    logger.info("Market data pipeline auto-started on app startup.")
    
    from core.services.ta.event_bus import start_ta_event_bus, stop_ta_event_bus
    await start_ta_event_bus()
    logger.info("TA event bus pipeline auto-started on app startup.")
    
    from core.services.coach.event_bus import start_coach_event_bus
    await start_coach_event_bus()
    logger.info("Personal AI Coach event bus pipeline auto-started on app startup.")
    
    from core.services.news.pipeline import news_pipeline
    news_pipeline.start()
    logger.info("News intelligence pipeline auto-started on app startup.")

@app.on_event("shutdown")
async def shutdown_event():
    import os
    if os.getenv("TESTING") == "true":
        return

    fm = md_router_module.feed_manager_instance
    if fm:
        await fm.stop()
        logger.info("Market data pipeline stopped on app shutdown.")
        
    from core.services.ta.event_bus import stop_ta_event_bus
    await stop_ta_event_bus()
    logger.info("TA event bus pipeline stopped on app shutdown.")
    
    from core.services.coach.event_bus import stop_coach_event_bus
    await stop_coach_event_bus()
    logger.info("Personal AI Coach event bus stopped on app shutdown.")
    
    from core.services.news.pipeline import news_pipeline
    news_pipeline.stop()
    logger.info("News intelligence pipeline stopped on app shutdown.")

start_time = time.time()

from redis_client import get_redis_client

@app.get("/")
def read_root():
    return {
        "message": "Welcome to AlphaForge AI Platform Core API Gateway",
        "env": settings.ENV,
        "timestamp": int(time.time())
    }

@app.get("/health")
async def health_check(
    db: AsyncSession = Depends(get_db_session),
    redis_client = Depends(get_redis_client)
):
    """
    Centralized health diagnostic endpoint testing database and cache systems.
    """
    db_status = "healthy"
    redis_status = "healthy"

    # Validate database connectivity
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Health Check Database Failure: {str(e)}")
        db_status = "unhealthy"

    # Validate redis connectivity
    try:
        await redis_client.ping()
    except Exception as e:
        logger.error(f"Health Check Redis Failure: {str(e)}")
        redis_status = "unhealthy"

    is_overall_healthy = db_status == "healthy" and redis_status == "healthy"

    return {
        "status": "healthy" if is_overall_healthy else "degraded",
        "service": "api-gateway",
        "uptime_seconds": int(time.time() - start_time),
        "checks": {
            "postgres_database": db_status,
            "redis_cache": redis_status
        },
        "timestamp": int(time.time())
    }
