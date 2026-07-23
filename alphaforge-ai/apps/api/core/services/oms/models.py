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
    TRAILING_STOP = "TRAILING_STOP"
    BRACKET = "BRACKET"
    OCO = "OCO"

class OrderStatus(str, Enum):
    CREATED = "CREATED"
    PENDING_VALIDATION = "PENDING_VALIDATION"
    VALIDATED = "VALIDATED"
    REJECTED = "REJECTED"
    QUEUED = "QUEUED"
    SUBMITTED = "SUBMITTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    FAILED = "FAILED"

class TimeInForce(str, Enum):
    DAY = "DAY"
    GTC = "GTC"  # Good Till Cancelled
    IOC = "IOC"  # Immediate Or Cancel
    FOK = "FOK"  # Fill Or Kill

class AssetType(str, Enum):
    EQUITY = "EQUITY"
    ETF = "ETF"
    FUTURE = "FUTURE"
    OPTION = "OPTION"
    COMMODITY = "COMMODITY"
    FOREX = "FOREX"

class OrderRequest(BaseModel):
    portfolio_id: str
    symbol: str
    asset_type: AssetType
    side: OrderSide
    type: OrderType
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: TimeInForce = TimeInForce.DAY
    
    # Trailing Stop configuration
    trailing_amount: Optional[float] = None
    trailing_percent: Optional[float] = None
    
    # Bracket & OCO (future-ready validations)
    take_profit_price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    parent_order_id: Optional[str] = None
    other_order_id: Optional[str] = None
    
    # Broker target
    broker_id: str = "mock_broker"

class OMSOrder(BaseModel):
    id: str
    portfolio_id: str
    symbol: str
    asset_type: AssetType
    side: OrderSide
    type: OrderType
    quantity: float
    filled_quantity: float = 0.0
    remaining_quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: TimeInForce
    
    # Trailing stop high-water-mark tracking
    trailing_amount: Optional[float] = None
    trailing_percent: Optional[float] = None
    high_water_mark: Optional[float] = None
    
    take_profit_price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    parent_order_id: Optional[str] = None
    other_order_id: Optional[str] = None
    
    broker_id: str
    status: OrderStatus = OrderStatus.CREATED
    reject_reason: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ExecutionReport(BaseModel):
    execution_id: str
    order_id: str
    portfolio_id: str
    broker_id: str
    instrument: str
    order_type: OrderType
    side: OrderSide
    requested_quantity: float
    filled_quantity: float
    remaining_quantity: float
    average_fill_price: float
    last_fill_price: float
    slippage: float = 0.0
    commission: float = 0.0
    fees: float = 0.0
    status: OrderStatus
    validation_results: Optional[Dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    execution_latency_ms: float = 0.0

class FillEvent(BaseModel):
    trade_id: str
    order_id: str
    portfolio_id: str
    symbol: str
    side: OrderSide
    quantity: float
    price: float
    commission: float = 0.0
    slippage: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SimulationSettings(BaseModel):
    enabled: bool = True
    latency_min_ms: int = 50
    latency_max_ms: int = 200
    slippage_rate_pct: float = 0.05  # 5 bps
    fee_rate_pct: float = 0.02       # 2 bps
    match_partial: bool = True
    random_rejections: bool = False
