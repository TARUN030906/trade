from typing import Generic, TypeVar, List, Optional, Any, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm.exc import StaleDataError
from core.models.base import Base

T = TypeVar("T", bound=Base)

class ReadRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        self.session = session
        self.model_class = model_class

    async def get_by_id(self, id: Any) -> Optional[T]:
        return await self.session.get(self.model_class, id)

    async def list(self, filters: Optional[list] = None, order_by: Optional[list] = None) -> Sequence[T]:
        query = select(self.model_class)
        if filters:
            query = query.where(*filters)
        if order_by:
            query = query.order_by(*order_by)
        result = await self.session.execute(query)
        return result.scalars().all()

class WriteRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        self.session = session
        self.model_class = model_class

    async def create(self, entity: T) -> T:
        self.session.add(entity)
        return entity

    async def update(self, entity: T) -> T:
        # Check optimistic version concurrency if it has VersionMixin / version attribute
        # In a real app we can query the target version first or catch StaleDataError
        self.session.add(entity)
        return entity

    async def delete(self, entity: T) -> None:
        if hasattr(entity, "is_deleted"):
            entity.is_deleted = True
            from datetime import datetime
            entity.deleted_at = datetime.utcnow()
            self.session.add(entity)
        else:
            await self.session.delete(entity)

class CrudRepository(ReadRepository[T], WriteRepository[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        super().__init__(session, model_class)

class BulkRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        self.session = session
        self.model_class = model_class

    async def bulk_create(self, entities: List[T]) -> None:
        self.session.add_all(entities)

    async def bulk_update(self, mappings: List[dict]) -> None:
        await self.session.execute(update(self.model_class), mappings)

class SearchRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        self.session = session
        self.model_class = model_class

    async def search(self, column: Any, term: str) -> Sequence[T]:
        query = select(self.model_class).where(column.ilike(f"%{term}%"))
        result = await self.session.execute(query)
        return result.scalars().all()

class GenericRepository(CrudRepository[T], BulkRepository[T], SearchRepository[T]):
    def __init__(self, session: AsyncSession, model_class: type[T]):
        self.session = session
        self.model_class = model_class
