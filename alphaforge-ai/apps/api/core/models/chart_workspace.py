import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from database import Base

class WorkspaceLayout(Base):
    """
    Persists Chart Workspace workspace-level configurations, grids layout (single/dual/quad),
    active timeframe, selected tab indicators, and themes.
    """
    __tablename__ = "workspace_layouts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False, default="Default Layout")
    
    # Layout mode: 'single', 'dual-split', 'grid-quad', 'grid-hex', etc.
    layout_type = Column(String(30), nullable=False, default="single")
    
    # JSON structure storing layout views per grid pane (symbols, timeframes, chartTypes)
    panes_config = Column(JSONB, nullable=False, default=list)
    
    # Workspace specific configurations
    preferences = Column(JSONB, nullable=False, default=dict)
    
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "workspace_id": str(self.workspace_id),
            "name": self.name,
            "layout_type": self.layout_type,
            "panes_config": self.panes_config,
            "preferences": self.preferences,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class ChartDrawing(Base):
    """
    Persists geometric drawings coordinates drawn by the user on the chart panes.
    Saves Trendlines, Rays, Rectangles, Fibonacci Retracements, etc.
    """
    __tablename__ = "chart_drawings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_layout_id = Column(UUID(as_uuid=True), ForeignKey("workspace_layouts.id", ondelete="CASCADE"), nullable=False)
    symbol = Column(String(50), nullable=False, index=True)
    exchange = Column(String(20), nullable=False)
    
    # Drawing type: 'trendline', 'ray', 'rectangle', 'fibonacci', 'arrow', etc.
    drawing_type = Column(String(30), nullable=False)
    
    # JSON containing drawing vectors: start {time, price}, end {time, price}, coordinates, color
    element_data = Column(JSONB, nullable=False)
    
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "workspace_layout_id": str(self.workspace_layout_id),
            "symbol": self.symbol,
            "exchange": self.exchange,
            "drawing_type": self.drawing_type,
            "element_data": self.element_data,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

class ChartAnnotation(Base):
    """
    Persists text remarks, notes, bookmarks, and stickers attached to chart timestamps/prices.
    """
    __tablename__ = "chart_annotations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_layout_id = Column(UUID(as_uuid=True), ForeignKey("workspace_layouts.id", ondelete="CASCADE"), nullable=False)
    symbol = Column(String(50), nullable=False, index=True)
    exchange = Column(String(20), nullable=False)
    
    text = Column(Text, nullable=False)
    # Position: {time, price, offset}
    position = Column(JSONB, nullable=False)
    
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "workspace_layout_id": str(self.workspace_layout_id),
            "symbol": self.symbol,
            "exchange": self.exchange,
            "text": self.text,
            "position": self.position,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
