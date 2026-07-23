import logging
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession, AsyncEngine
from config import settings

logger = logging.getLogger("alphaforge-db")

class DatabaseManager:
    """Manages raw async database engine creation and connection pools."""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self._engine: AsyncEngine | None = None
        self._sessionmaker: async_sessionmaker | None = None

    def get_engine(self) -> AsyncEngine:
        if self._engine is None:
            self._engine = create_async_engine(
                self.database_url,
                pool_size=20,
                max_overflow=10,
                pool_timeout=30,
                pool_recycle=1800,
                pool_pre_ping=True,
                echo=False
            )
            logger.info("Created async connection pool (TimescaleDB/PostgreSQL)")
        return self._engine

    def get_sessionmaker(self) -> async_sessionmaker:
        if self._sessionmaker is None:
            engine = self.get_engine()
            self._sessionmaker = async_sessionmaker(
                bind=engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autocommit=False,
                autoflush=False
            )
        return self._sessionmaker

db_manager = DatabaseManager(settings.DATABASE_URL)

async def get_db_session() -> AsyncSession:
    """
    Dependency injection helper providing scopes of async session context.
    """
    async_session_local = db_manager.get_sessionmaker()
    async with async_session_local() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session operation failed: {str(e)}")
            await session.rollback()
            raise
        finally:
            await session.close()


get_db = get_db_session
