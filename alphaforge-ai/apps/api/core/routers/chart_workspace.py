import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from database import get_db_session
from core.models.chart_workspace import WorkspaceLayout, ChartDrawing, ChartAnnotation
from core.dependencies.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/workspace", tags=["Chart Workspace"])

class PaneConfigSchema(BaseModel):
    symbol: str
    exchange: str
    timeframe: str
    chart_type: str = "candlestick"
    overlays: List[str] = Field(default_factory=list)

class WorkspaceLayoutSaveSchema(BaseModel):
    id: Optional[UUID] = None
    workspace_id: UUID
    name: str = "Default Layout"
    layout_type: str = "single"
    panes_config: List[Dict[str, Any]] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True

class DrawingSaveSchema(BaseModel):
    workspace_layout_id: UUID
    symbol: str
    exchange: str
    drawing_type: str  # trendline, rectangle, fibonacci, arrow, etc.
    element_data: Dict[str, Any]

class AnnotationSaveSchema(BaseModel):
    workspace_layout_id: UUID
    symbol: str
    exchange: str
    text: str
    position: Dict[str, Any]


@router.get("/layouts")
async def list_layouts(
    workspace_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    List all saved chart workspace layouts for the current user and active workspace.
    """
    stmt = (
        select(WorkspaceLayout)
        .where(
            WorkspaceLayout.user_id == current_user.id,
            WorkspaceLayout.workspace_id == workspace_id
        )
        .order_by(WorkspaceLayout.updated_at.desc())
    )
    result = await db.execute(stmt)
    layouts = result.scalars().all()
    return [l.to_dict() for l in layouts]


@router.post("/layouts")
async def save_layout(
    payload: WorkspaceLayoutSaveSchema,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Upsert workspace configuration layout.
    """
    layout = None
    if payload.id:
        # Check if exists
        stmt = select(WorkspaceLayout).where(WorkspaceLayout.id == payload.id, WorkspaceLayout.user_id == current_user.id)
        res = await db.execute(stmt)
        layout = res.scalar_one_or_none()

    if layout:
        # Update existing
        layout.name = payload.name
        layout.layout_type = payload.layout_type
        layout.panes_config = payload.panes_config
        layout.preferences = payload.preferences
        layout.is_active = payload.is_active
        layout.updated_at = datetime.utcnow()
    else:
        # Create new
        layout = WorkspaceLayout(
            id=payload.id or None,
            user_id=current_user.id,
            workspace_id=payload.workspace_id,
            name=payload.name,
            layout_type=payload.layout_type,
            panes_config=payload.panes_config,
            preferences=payload.preferences,
            is_active=payload.is_active
        )
        db.add(layout)
        
    await db.commit()
    await db.refresh(layout)
    return layout.to_dict()


@router.get("/drawings")
async def get_drawings(
    layout_id: UUID = Query(...),
    symbol: str = Query(...),
    exchange: str = Query("NSE"),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Retrieve drawings list for a specific chart panel layout & ticker.
    """
    stmt = (
        select(ChartDrawing)
        .where(
            ChartDrawing.workspace_layout_id == layout_id,
            ChartDrawing.symbol == symbol.upper(),
            ChartDrawing.exchange == exchange.upper()
        )
    )
    result = await db.execute(stmt)
    drawings = result.scalars().all()
    return [d.to_dict() for d in drawings]


@router.post("/drawings")
async def save_drawing(
    payload: DrawingSaveSchema,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Create a new geometric chart drawing.
    """
    # Verify layout permissions
    stmt = select(WorkspaceLayout).where(WorkspaceLayout.id == payload.workspace_layout_id, WorkspaceLayout.user_id == current_user.id)
    res = await db.execute(stmt)
    if not res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace layout not found.")

    drawing = ChartDrawing(
        workspace_layout_id=payload.workspace_layout_id,
        symbol=payload.symbol.upper(),
        exchange=payload.exchange.upper(),
        drawing_type=payload.drawing_type,
        element_data=payload.element_data
    )
    db.add(drawing)
    await db.commit()
    await db.refresh(drawing)
    return drawing.to_dict()


@router.delete("/drawings/{drawing_id}")
async def delete_drawing(
    drawing_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Remove drawing entry.
    """
    stmt = select(ChartDrawing).where(ChartDrawing.id == drawing_id)
    res = await db.execute(stmt)
    drawing = res.scalar_one_or_none()
    if not drawing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Drawing not found.")
        
    # Verify layout ownership
    layout_stmt = select(WorkspaceLayout).where(WorkspaceLayout.id == drawing.workspace_layout_id, WorkspaceLayout.user_id == current_user.id)
    layout_res = await db.execute(layout_stmt)
    if not layout_res.scalar_one_or_none():
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    await db.delete(drawing)
    await db.commit()
    return {"status": "deleted", "id": str(drawing_id)}


@router.get("/annotations")
async def get_annotations(
    layout_id: UUID = Query(...),
    symbol: str = Query(...),
    exchange: str = Query("NSE"),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Retrieve text annotation markers.
    """
    stmt = (
        select(ChartAnnotation)
        .where(
            ChartAnnotation.workspace_layout_id == layout_id,
            ChartAnnotation.symbol == symbol.upper(),
            ChartAnnotation.exchange == exchange.upper()
        )
    )
    result = await db.execute(stmt)
    annotations = result.scalars().all()
    return [a.to_dict() for a in annotations]


@router.post("/annotations")
async def save_annotation(
    payload: AnnotationSaveSchema,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Create a new chart text note/annotation.
    """
    stmt = select(WorkspaceLayout).where(WorkspaceLayout.id == payload.workspace_layout_id, WorkspaceLayout.user_id == current_user.id)
    res = await db.execute(stmt)
    if not res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace layout not found.")

    annotation = ChartAnnotation(
        workspace_layout_id=payload.workspace_layout_id,
        symbol=payload.symbol.upper(),
        exchange=payload.exchange.upper(),
        text=payload.text,
        position=payload.position
    )
    db.add(annotation)
    await db.commit()
    await db.refresh(annotation)
    return annotation.to_dict()
