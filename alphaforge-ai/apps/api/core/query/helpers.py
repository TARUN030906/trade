import base64
from typing import Generic, TypeVar, List, Optional, Any
from pydantic import BaseModel
from sqlalchemy import select, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    items: List[T]
    total: int
    offset: int
    limit: int

class CursorPage(BaseModel, Generic[T]):
    items: List[T]
    next_cursor: Optional[str]
    has_more: bool

async def paginate_offset(
    session: AsyncSession,
    query,
    offset: int = 0,
    limit: int = 100
) -> Page[Any]:  # Using Any to avoid type-check issues with ORM objects
    """
    Standard offset-based pagination.
    """
    # Count total items
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    # Get records
    paginated_query = query.offset(offset).limit(limit)
    result = await session.execute(paginated_query)
    items = result.scalars().all()

    return Page(
        items=list(items),
        total=total,
        offset=offset,
        limit=limit
    )

async def paginate_cursor(
    session: AsyncSession,
    query,
    cursor_column: Any,  # e.g., Model.id or Model.created_at
    cursor: Optional[str] = None,
    limit: int = 20,
    sort_descending: bool = True
) -> CursorPage[Any]:
    """
    Cursor-based pagination (ideal for high-throughput feeds like Ticks/Logs).
    """
    ordering = desc(cursor_column) if sort_descending else asc(cursor_column)
    query = query.order_by(ordering)

    if cursor is not None:
        try:
            # Safely decode base64 cursor
            decoded_val = base64.b64decode(cursor.encode()).decode()
            if sort_descending:
                query = query.filter(cursor_column < decoded_val)
            else:
                query = query.filter(cursor_column > decoded_val)
        except Exception:
            # If invalid cursor, log or ignore filter
            pass

    # Fetch limit + 1 to determine if has_more is true
    paginated_query = query.limit(limit + 1)
    result = await session.execute(paginated_query)
    items = list(result.scalars().all())

    has_more = len(items) > limit
    if has_more:
        items = items[:limit]
        last_item = items[-1]
        raw_val = str(getattr(last_item, cursor_column.key, ""))
        next_cursor = base64.b64encode(raw_val.encode()).decode()
    else:
        next_cursor = None

    return CursorPage(
        items=items,
        next_cursor=next_cursor,
        has_more=has_more
    )
