export type OrderSide = "BUY" | "SELL";
export type OrderType = "MARKET" | "LIMIT" | "STOP" | "STOP_LIMIT" | "TRAILING_STOP";
export type TimeInForce = "DAY" | "GTC" | "IOC" | "FOK";
export type AssetType = "EQUITY" | "ETF" | "FUTURE" | "OPTION" | "COMMODITY" | "FOREX";
export type PositionSizingType = "FIXED_QUANTITY" | "FIXED_CAPITAL" | "RISK_PERCENT" | "VOLATILITY";
export type ConditionOperator = "CROSSOVER" | "CROSSUNDER" | "GT" | "GTE" | "LT" | "LTE" | "EQ" | "NEQ";

export interface IndicatorConfig {
    name: string;
    type: string;
    timeframe: string;
    parameters: Record<string, any>;
}

export interface ConditionExpression {
    indicator_a: string;
    operator: ConditionOperator;
    indicator_b?: string;
    constant_b?: number;
}

export interface RuleConfig {
    conditions: ConditionExpression[];
    logic_gate: "AND" | "OR";
}

export interface EntryRule {
    rules: RuleConfig[];
    multi_timeframe_confirm?: Record<string, any>;
}

export interface ExitRule {
    target_pct?: number;
    stop_loss_pct?: number;
    trailing_pct?: number;
    indicator_exits?: RuleConfig[];
}

export interface PositionSizing {
    type: PositionSizingType;
    value: number;
    max_exposure_pct: number;
    max_open_positions: number;
}

export interface RiskRules {
    max_daily_loss_pct: number;
    max_drawdown_pct: number;
    asset_limits: Record<string, number>;
    sector_limits: Record<string, number>;
    time_restrictions?: Record<string, any>;
}

export interface StrategyDefinition {
    id: string;
    name: string;
    description: string;
    version: string;
    instruments: string[];
    timeframes: string[];
    indicators: IndicatorConfig[];
    entry_rules: EntryRule;
    exit_rules: ExitRule;
    position_sizing: PositionSizing;
    risk_rules: RiskRules;
    parameters: Record<string, number>;
    metadata: Record<string, any>;
    validation_status: "PENDING" | "SUCCESS" | "FAILED";
    created_at?: number;
    updated_at?: number;
}

export interface BacktestConfig {
    start_date: string;
    end_date: string;
    initial_capital: number;
    commission_bps: number;
    slippage_bps: number;
    latency_ms: number;
    spread_bps: number;
    match_partial: boolean;
}

export interface TradeLog {
    trade_id: string;
    symbol: string;
    side: OrderSide;
    qty: number;
    entry_price: number;
    exit_price: number;
    entry_time: string;
    exit_time: string;
    pnl: number;
    exit_reason: string;
}

export interface BacktestResult {
    strategy_id: string;
    total_trades: number;
    win_rate: number;
    net_profit: number;
    max_drawdown: number;
    sharpe_ratio: number;
    sortino_ratio: number;
    calmar_ratio: number;
    profit_factor: number;
    ulcer_index: number;
    trades: TradeLog[];
    equity_curve: { timestamp: string; equity: number; cash: number }[];
    daily_returns: { idx: number; return: number }[];
}

export interface MonteCarloConfig {
    iterations: number;
    sequence_len: number;
}

export interface MonteCarloResult {
    drawdown_p10: number;
    drawdown_p50: number;
    drawdown_p90: number;
    return_p10: number;
    return_p50: number;
    return_p90: number;
    confidence_bands: { label: string; path: number[] }[];
}

export interface OptimizationConfig {
    parameter_ranges: Record<string, number[]>;
    method: string;
}

export interface OptimizationRow {
    parameters: Record<string, number>;
    metrics: Record<string, number>;
}

export interface OptimizationResult {
    strategy_id: string;
    runs: OptimizationRow[];
}
