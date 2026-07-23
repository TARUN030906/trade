from typing import List, Dict, Optional, Any
from enum import Enum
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

class TimeInForce(str, Enum):
    DAY = "DAY"
    GTC = "GTC"
    IOC = "IOC"
    FOK = "FOK"

class AssetType(str, Enum):
    EQUITY = "EQUITY"
    ETF = "ETF"
    FUTURE = "FUTURE"
    OPTION = "OPTION"
    COMMODITY = "COMMODITY"
    FOREX = "FOREX"

class PositionSizingType(str, Enum):
    FIXED_QUANTITY = "FIXED_QUANTITY"
    FIXED_CAPITAL = "FIXED_CAPITAL"
    RISK_PERCENT = "RISK_PERCENT"
    VOLATILITY = "VOLATILITY"

class ConditionOperator(str, Enum):
    CROSSOVER = "CROSSOVER"
    CROSSUNDER = "CROSSUNDER"
    GT = "GT"
    GTE = "GTE"
    LT = "LT"
    LTE = "LTE"
    EQ = "EQ"
    NEQ = "NEQ"

class IndicatorConfig(BaseModel):
    name: str  # Unique name used in conditions, e.g. "sma_fast"
    type: str  # e.g. "SMA", "EMA", "RSI", "MACD", "ATR", "ADX", "REGIME", "GREEKS"
    timeframe: str  # e.g. "1m", "5m", "1h", "1d"
    parameters: Dict[str, Any] = Field(default_factory=dict) # e.g. {"period": 14}

class ConditionExpression(BaseModel):
    indicator_a: str  # Left hand, e.g. "sma_fast" or "close" or "regime" or "greeks.delta"
    operator: ConditionOperator
    indicator_b: Optional[str] = None # Right hand variable, e.g. "sma_slow"
    constant_b: Optional[float] = None # Right hand constant, e.g. 70.0 or 0.0

class RuleConfig(BaseModel):
    conditions: List[ConditionExpression]
    logic_gate: str = "AND" # AND, OR

class EntryRule(BaseModel):
    rules: List[RuleConfig]
    multi_timeframe_confirm: Optional[Dict[str, Any]] = None # Extra timeframe filters

class ExitRule(BaseModel):
    target_pct: Optional[float] = None
    stop_loss_pct: Optional[float] = None
    trailing_pct: Optional[float] = None
    indicator_exits: Optional[List[RuleConfig]] = None

class PositionSizing(BaseModel):
    type: PositionSizingType = PositionSizingType.FIXED_QUANTITY
    value: float = 10.0 # Quantity or capital or percentage
    max_exposure_pct: float = 1.0
    max_open_positions: int = 10

class RiskRules(BaseModel):
    max_daily_loss_pct: float = 0.05
    max_drawdown_pct: float = 0.15
    asset_limits: Dict[str, float] = Field(default_factory=dict)
    sector_limits: Dict[str, float] = Field(default_factory=dict)
    time_restrictions: Optional[Dict[str, Any]] = None # Timing bounds

class StrategyDefinition(BaseModel):
    id: str
    name: str
    description: str
    version: str = "1.0.0"
    instruments: List[str]
    timeframes: List[str]
    indicators: List[IndicatorConfig] = Field(default_factory=list)
    entry_rules: EntryRule
    exit_rules: ExitRule
    position_sizing: PositionSizing = Field(default_factory=PositionSizing)
    risk_rules: RiskRules = Field(default_factory=RiskRules)
    parameters: Dict[str, float] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    validation_status: str = "PENDING"
    created_at: float = Field(default_factory=float)
    updated_at: float = Field(default_factory=float)

class BacktestConfig(BaseModel):
    start_date: str # YYYY-MM-DD
    end_date: str # YYYY-MM-DD
    initial_capital: float = 100000.0
    commission_bps: float = 5.0
    slippage_bps: float = 2.0
    latency_ms: float = 10.0
    spread_bps: float = 1.0
    match_partial: bool = True

class TradeLog(BaseModel):
    trade_id: str
    symbol: str
    side: OrderSide
    qty: float
    entry_price: float
    exit_price: float
    entry_time: str
    exit_time: str
    pnl: float
    exit_reason: str

class BacktestResult(BaseModel):
    strategy_id: str
    total_trades: int
    win_rate: float
    net_profit: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    profit_factor: float
    ulcer_index: float
    trades: List[TradeLog]
    equity_curve: List[Dict[str, Any]]
    daily_returns: List[Dict[str, Any]]

class MonteCarloConfig(BaseModel):
    iterations: int = 1000
    sequence_len: int = 100

class MonteCarloResult(BaseModel):
    drawdown_p10: float
    drawdown_p50: float
    drawdown_p90: float
    return_p10: float
    return_p50: float
    return_p90: float
    confidence_bands: List[Dict[str, Any]]

class OptimizationConfig(BaseModel):
    parameter_ranges: Dict[str, List[float]] # e.g. {"sma_period": [10, 15, 20]}
    method: str = "GRID" # GRID, RANDOM

class OptimizationRow(BaseModel):
    parameters: Dict[str, float]
    metrics: Dict[str, float]

class OptimizationResult(BaseModel):
    strategy_id: str
    runs: List[OptimizationRow]
