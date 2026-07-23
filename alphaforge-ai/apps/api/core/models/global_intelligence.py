import uuid
from datetime import datetime, timezone
from typing import Optional, Dict
from sqlalchemy import String, Text, Float, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class UniversalAssetRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Unified asset identification registry matching global exchanges and asset classes.
    """
    __tablename__ = "universal_asset_registry"

    ticker: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Equities, Derivatives, Digital Assets, Commodities, Forex, Bonds, Mutual Funds, Structured Products, Custom Instruments
    asset_class: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # NSE, BSE, NYSE, NASDAQ, CME, ICE, LSE, JPX, SGX, HKEX, Binance, Coinbase, Custom
    primary_exchange: Mapped[str] = mapped_column(String(100), nullable=False)
    
    base_currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False) # e.g. USD, INR
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    metadata_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Options details, bond maturities, custom multipliers
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class GlobalMarketSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable Global Market Intelligence Snapshot capturing full authoritative view of global market conditions.
    """
    __tablename__ = "global_market_snapshots"

    session_status: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"NSE": "OPEN", "NYSE": "CLOSED"}
    asset_coverage_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"Equities": 500, "Forex": 20}
    
    # Cross-market analytics
    cross_asset_correlations: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Correlation matrix
    fx_normalization_rates: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"INR": 0.012, "EUR": 1.09}
    regional_exposures: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"Americas": 0.50, "Asia": 0.30}
    sector_rotation_scores: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"Technology": 0.8, "Utilities": -0.2}
    
    # Alternative Data Summary
    alternative_data_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # ESG metrics, news sentiment, weather indexes
    
    # Market Microstructure Stats
    market_microstructure_metrics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Bid-ask spreads, order flow indicators
    
    # AI insights, portfolios, quality
    ai_insights: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # LLM generated summaries
    portfolio_exposures_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Client portfolios weighted risk
    
    data_quality_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False) # Data feeds reliability ratio
    calculation_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
