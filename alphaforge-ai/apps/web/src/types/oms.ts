export type OrderSide = 'BUY' | 'SELL';
export type OrderType = 'MARKET' | 'LIMIT' | 'STOP' | 'STOP_LIMIT' | 'TRAILING_STOP' | 'BRACKET' | 'OCO';
export type OrderStatus =
    | 'CREATED'
    | 'PENDING_VALIDATION'
    | 'VALIDATED'
    | 'REJECTED'
    | 'QUEUED'
    | 'SUBMITTED'
    | 'PARTIALLY_FILLED'
    | 'FILLED'
    | 'CANCELLED'
    | 'EXPIRED'
    | 'FAILED';
export type TimeInForce = 'DAY' | 'GTC' | 'IOC' | 'FOK';
export type AssetType = 'EQUITY' | 'ETF' | 'FUTURE' | 'OPTION' | 'COMMODITY' | 'FOREX';

export interface OrderRequest {
    portfolio_id: string;
    symbol: string;
    asset_type: AssetType;
    side: OrderSide;
    type: OrderType;
    quantity: number;
    price?: number;
    stop_price?: number;
    time_in_force: TimeInForce;
    trailing_amount?: number;
    trailing_percent?: number;
    take_profit_price?: number;
    stop_loss_price?: number;
    parent_order_id?: string;
    other_order_id?: string;
    broker_id: string;
}

export interface OMSOrder {
    id: string;
    portfolio_id: string;
    symbol: string;
    asset_type: AssetType;
    side: OrderSide;
    type: OrderType;
    quantity: number;
    filled_quantity: number;
    remaining_quantity: number;
    price?: number;
    stop_price?: number;
    time_in_force: TimeInForce;
    trailing_amount?: number;
    trailing_percent?: number;
    high_water_mark?: number;
    take_profit_price?: number;
    stop_loss_price?: number;
    parent_order_id?: string;
    other_order_id?: string;
    broker_id: string;
    status: OrderStatus;
    reject_reason?: string;
    created_at: string;
    updated_at: string;
}

export interface ExecutionReport {
    execution_id: string;
    order_id: string;
    portfolio_id: string;
    broker_id: string;
    instrument: string;
    order_type: OrderType;
    side: OrderSide;
    requested_quantity: number;
    filled_quantity: number;
    remaining_quantity: number;
    average_fill_price: number;
    last_fill_price: number;
    slippage: number;
    commission: number;
    fees: number;
    status: OrderStatus;
    timestamp: string;
    execution_latency_ms: number;
}

export interface SimulationSettings {
    enabled: boolean;
    latency_min_ms: number;
    latency_max_ms: number;
    slippage_rate_pct: number;
    fee_rate_pct: number;
    match_partial: boolean;
    random_rejections: boolean;
}
