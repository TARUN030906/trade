from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from config import settings
import logging

logger = logging.getLogger("alphaforge-database")

_engine = None
_AsyncSessionLocal = None

def get_db_engine():
    global _engine
    if _engine is None:
        _engine = create_async_engine(
            settings.DATABASE_URL,
            echo=False,
            pool_size=20,
            max_overflow=10,
            pool_recycle=1800,
            pool_pre_ping=True
        )
    return _engine

def get_sessionmaker():
    global _AsyncSessionLocal
    if _AsyncSessionLocal is None:
        _AsyncSessionLocal = async_sessionmaker(
            bind=get_db_engine(),
            class_=AsyncSession,
            expire_on_commit=False
        )
    return _AsyncSessionLocal

from core.models.base import Base

async def get_db_session():
    """
    Dependency injection helper providing scopes of async session context.
    """
    async_session_local = get_sessionmaker()
    async with async_session_local() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session operation failed: {str(e)}")
            await session.rollback()
            raise
        finally:
            await session.close()

engine = get_db_engine()

