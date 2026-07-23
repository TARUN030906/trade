from sqlalchemy.ext.asyncio import AsyncSession
import logging

logger = logging.getLogger("alphaforge-uow")

class TransactionManager:
    """Manages transactional scope using explicit context managers."""
    
    def __init__(self, session: AsyncSession):
        self.session = session

    async def __aenter__(self):
        if not self.session.in_transaction():
            await self.session.begin()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            logger.warning(f"Exception raised in transaction scope; rolling back: {str(exc_val)}")
            await self.session.rollback()
        else:
            try:
                await self.session.commit()
            except Exception as e:
                logger.error(f"Commit failed; executing safety rollback: {str(e)}")
                await self.session.rollback()
                raise

class UnitOfWork:
    """
    Unit of Work pattern ensuring multi-repository commits are executed atomically.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session

    async def begin(self):
        if not self.session.in_transaction():
            await self.session.begin()

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def __aenter__(self):
        await self.begin()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()
        await self.session.close()
