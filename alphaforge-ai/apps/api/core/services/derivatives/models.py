from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

class OptionType(str, Enum):
    CALL = "CALL"
    PUT = "PUT"

class InstrumentType(str, Enum):
    INDEX_OPTION = "INDEX_OPTION"
    STOCK_OPTION = "STOCK_OPTION"
    INDEX_FUTURE = "INDEX_FUTURE"
    STOCK_FUTURE = "STOCK_FUTURE"
    COMMODITY_FUTURE = "COMMODITY_FUTURE"
    COMMODITY_OPTION = "COMMODITY_OPTION"

class OptionContract(BaseModel):
    strike: float = Field(..., description="Option strike price")
    option_type: OptionType = Field(..., description="CALL or PUT")
    bid: float = Field(0.0, description="Highest bid price")
    ask: float = Field(0.0, description="Lowest ask price")
    last_price: float = Field(0.0, description="Last traded price")
    volume: int = Field(0, description="Accumulated trading volume")
    open_interest: int = Field(0, description="Current outstanding open interest contracts")
    oi_change: int = Field(0, description="Daily open interest change count")
    implied_volatility: float = Field(0.0, description="Calculated implied volatility (fractional)")
    
    # Core Option Greeks
    delta: float = Field(0.0, description="First-order derivative w.r.t underlying price scale")
    gamma: float = Field(0.0, description="Second-order derivative w.r.t underlying price scale")
    theta: float = Field(0.0, description="Decay rate w.r.t passage of time")
    vega: float = Field(0.0, description="Sensitivity w.r.t updates in implied volatility")
    rho: float = Field(0.0, description="Sensitivity w.r.t updates in risk free interest rate")
    
    # Advanced Greeks
    charm: float = Field(0.0, description="Delta decay w.r.t time (delta-bleed)")
    vanna: float = Field(0.0, description="Delta sensitivity w.r.t changes in volatility")
    vomma: float = Field(0.0, description="Vega sensitivity w.r.t changes in volatility (volga)")
    color: float = Field(0.0, description="Gamma sensitivity w.r.t passage of time")
    speed: float = Field(0.0, description="Gamma sensitivity w.r.t changes in underlying price")

class OptionChainItem(BaseModel):
    strike: float = Field(..., description="Option chain strike level")
    call: Optional[OptionContract] = Field(None, description="Call option contract details")
    put: Optional[OptionContract] = Field(None, description="Put option contract details")

class OIBuildUpType(str, Enum):
    LONG_BUILDUP = "LONG_BUILDUP"
    SHORT_BUILDUP = "SHORT_BUILDUP"
    LONG_UNWINDING = "LONG_UNWINDING"
    SHORT_COVERING = "SHORT_COVERING"
    NEUTRAL = "NEUTRAL"

class OISummary(BaseModel):
    total_call_oi: int = Field(0, description="Total Call options Open Interest")
    total_put_oi: int = Field(0, description="Total Put options Open Interest")
    oi_build_up_map: Dict[float, OIBuildUpType] = Field(default_factory=dict, description="Strike-wise open interest build-up categorization")
    oi_change: int = Field(0, description="Net Open Interest change metric")

class FlowSummary(BaseModel):
    large_trade_volume: int = Field(0, description="Accumulated flow volume of blocks/large size trades")
    volume_concentration: float = Field(0.0, description="Ratio of volume in the top 3 strikes")
    strike_concentration: float = Field(0.0, description="Top strike representation ratio")
    expiry_concentration: float = Field(0.0, description="Current expiry concentration percentage")
    unusual_activity_count: int = Field(0, description="Number of contracts with volume/OI ratios > 2.0")

class DerivativesSnapshot(BaseModel):
    instrument: str = Field(..., description="Underlying token symbol (e.g. NIFTY)")
    spot_price: float = Field(..., description="Spot/current index valuation")
    expiry: str = Field(..., description="Target contract expiry date (YYYY-MM-DD)")
    atm_strike: float = Field(..., description="Calculated at-the-money strike price")
    
    option_chain: List[OptionChainItem] = Field(default_factory=list, description="Array of call-put strike structures")
    
    # Aggregated PCR, Pain and Flow ratios
    pcr_ratio: float = Field(0.0, description="Put/Call Open Interest Ratio")
    max_pain_strike: float = Field(0.0, description="Price Level at which option buyers lose maximum capital")
    
    # Summarized sub-intelligence blocks
    oi_summary: OISummary = Field(default_factory=OISummary, description="Summarized open interest intelligence")
    flow_summary: FlowSummary = Field(default_factory=FlowSummary, description="Parsed large trader activity metrics")
    
    # Confidence metrics
    confidence_score: float = Field(1.0, description="Fused data and check health value (0.0 to 1.0)")
    data_quality: float = Field(1.0, description="Evaluation of completeness of quote fields")
    calculation_quality: float = Field(1.0, description="Solver convergence and error residuals index")
    coverage: float = Field(1.0, description="Ratio of active strikes calculated vs available dataset")
    missing_data_indicators: List[str] = Field(default_factory=list, description="List of missing variables (e.g. DTE, risk_free)")
    
    timestamp: str = Field(..., description="ISO 8601 evaluation timestamp")
