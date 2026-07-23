export type OrderSide = "BUY" | "SELL";
export type OrderType = "MARKET" | "LIMIT" | "STOP" | "STOP_LIMIT";
export type OrderStatus = "PENDING" | "PARTIALLY_FILLED" | "FILLED" | "CANCELLED" | "REJECTED";
export type AssetType = "EQUITY" | "ETF" | "FUTURE" | "OPTION" | "COMMODITY" | "CASH";
export type PositionSide = "LONG" | "SHORT";

export interface PositionState {
    symbol: string;
    asset_type: AssetType;
    side: PositionSide;
    quantity: number;
    average_price: number;
    market_price: number;
    market_value: number;
    unrealized_pnl: number;
    realized_pnl: number;
    daily_pnl: number;
    exposure: number;
    leverage: number;
    margin: number;
}

export interface ClosedHolding {
    symbol: string;
    asset_type: AssetType;
    realized_pnl: number;
    total_trades: number;
}

export interface ExposureSummary {
    long_exposure: number;
    short_exposure: number;
    net_exposure: number;
    gross_exposure: number;
    leverage: number;
}

export interface RiskSummary {
    var_95: number;
    volatility_30d: number;
    beta: number;
    concentration_risk: Record<string, number>;
    sector_concentrations: Record<string, number>;
}

export interface PerformanceSummary {
    daily_return: number;
    monthly_return: number;
    annual_return: number;
    cagr: number;
    win_rate: number;
    loss_rate: number;
    profit_factor: number;
    average_win: number;
    average_loss: number;
    expectancy: number;
    sharpe_ratio: number;
    sortino_ratio: number;
    max_drawdown: number;
    recovery_factor: number;
}

export interface PortfolioSnapshot {
    portfolio_id: string;
    workspace_id: string;
    timestamp: string;
    cash_balance: number;
    buying_power: number;
    open_positions: Record<string, PositionState>;
    closed_positions: Record<string, ClosedHolding>;
    total_market_value: number;
    unrealized_pnl: number;
    realized_pnl: number;
    daily_pnl: number;
    total_return: number;
    exposure_summary: ExposureSummary;
    risk_summary: RiskSummary;
    performance_summary: PerformanceSummary;
}
