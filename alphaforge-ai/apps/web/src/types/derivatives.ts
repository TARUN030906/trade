export interface OptionContract {
    strike: number;
    option_type: "CALL" | "PUT";
    bid: number;
    ask: number;
    last_price: number;
    volume: number;
    open_interest: number;
    oi_change: number;
    implied_volatility: number;

    // Core Greeks
    delta: number;
    gamma: number;
    theta: number;
    vega: number;
    rho: number;

    // Advanced Greeks
    charm: number;
    vanna: number;
    vomma: number;
    color: number;
    speed: number;
}

export interface OptionChainItem {
    strike: number;
    call: OptionContract | null;
    put: OptionContract | null;
}

export type OIBuildUpType =
    | "LONG_BUILDUP"
    | "SHORT_BUILDUP"
    | "LONG_UNWINDING"
    | "SHORT_COVERING"
    | "NEUTRAL";

export interface OISummary {
    total_call_oi: number;
    total_put_oi: number;
    oi_build_up_map: Record<string, OIBuildUpType>;
    oi_change: number;
}

export interface FlowSummary {
    large_trade_volume: number;
    volume_concentration: number;
    strike_concentration: number;
    expiry_concentration: number;
    unusual_activity_count: number;
}

export interface DerivativesSnapshot {
    instrument: string;
    spot_price: number;
    expiry: string;
    atm_strike: number;
    option_chain: OptionChainItem[];
    pcr_ratio: number;
    max_pain_strike: number;
    oi_summary: OISummary;
    flow_summary: FlowSummary;
    confidence_score: number;
    data_quality: number;
    calculation_quality: number;
    coverage: number;
    missing_data_indicators: string[];
    timestamp: string;
}
