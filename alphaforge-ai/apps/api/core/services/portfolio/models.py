from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"

class AssetType(str, Enum):
    EQUITY = "EQUITY"
    ETF = "ETF"
    FUTURE = "FUTURE"
    OPTION = "OPTION"
    COMMODITY = "COMMODITY"
    CASH = "CASH"

class PositionSide(str, Enum):
    LONG = "LONG"
    SHORT = "SHORT"

class PaperOrder(BaseModel):
    id: str
    portfolio_id: str
    symbol: str
    asset_type: AssetType
    side: OrderSide
    type: OrderType
    quantity: float
    filled_quantity: float = 0.0
    price: Optional[float] = None
    stop_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    time_in_force: str = "DAY"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    strike: Optional[float] = None
    expiry: Optional[str] = None

class TradeRecord(BaseModel):
    id: str
    order_id: str
    portfolio_id: str
    symbol: str
    asset_type: AssetType
    side: OrderSide
    quantity: float
    price: float
    execution_time: datetime = Field(default_factory=datetime.utcnow)
    commission: float = 0.0
    slippage: float = 0.0

class PositionState(BaseModel):
    symbol: str
    asset_type: AssetType
    side: PositionSide
    quantity: float
    average_price: float
    market_price: float
    market_value: float
    unrealized_pnl: float
    realized_pnl: float
    daily_pnl: float
    exposure: float
    leverage: float = 1.0
    margin: float = 0.0

class ClosedHolding(BaseModel):
    symbol: str
    asset_type: AssetType
    realized_pnl: float
    total_trades: int

class ExposureSummary(BaseModel):
    long_exposure: float = 0.0
    short_exposure: float = 0.0
    net_exposure: float = 0.0
    gross_exposure: float = 0.0
    leverage: float = 1.0

class RiskSummary(BaseModel):
    var_95: float = 0.0
    volatility_30d: float = 0.0
    beta: float = 1.0
    concentration_risk: Dict[str, float] = Field(default_factory=dict)
    sector_concentrations: Dict[str, float] = Field(default_factory=dict)

class PerformanceSummary(BaseModel):
    daily_return: float = 0.0
    monthly_return: float = 0.0
    annual_return: float = 0.0
    cagr: float = 0.0
    win_rate: float = 0.0
    loss_rate: float = 0.0
    profit_factor: float = 0.0
    average_win: float = 0.0
    average_loss: float = 0.0
    expectancy: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    recovery_factor: float = 0.0

class PortfolioSnapshot(BaseModel):
    portfolio_id: str
    workspace_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    cash_balance: float
    buying_power: float
    open_positions: Dict[str, PositionState] = Field(default_factory=dict)
    closed_positions: Dict[str, ClosedHolding] = Field(default_factory=dict)
    total_market_value: float = 0.0
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0
    daily_pnl: float = 0.0
    total_return: float = 0.0
    exposure_summary: ExposureSummary = Field(default_factory=BaseModel)
    risk_summary: RiskSummary = Field(default_factory=BaseModel)
    performance_summary: PerformanceSummary = Field(default_factory=BaseModel)
