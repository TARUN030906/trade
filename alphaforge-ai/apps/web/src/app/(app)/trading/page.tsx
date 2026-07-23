'use client';

import React, { useEffect, useState } from 'react';
import { Shield, Activity, RefreshCw, Layers, CheckCircle, AlertTriangle, Play, Check, Server, TrendingUp, CreditCard } from 'lucide-react';
import { OrderSide, OrderType, AssetType, TimeInForce } from '@/types/oms';

interface BrokerStatus {
    status: string;
    latency_ms: number;
}

interface DBExecutionSnapshot {
    id: string;
    broker_id: string;
    account_id: string;
    order_id: string;
    asset_id: string;
    order_type: string;
    quantity: number;
    price: number;
    risk_validation_result: {
        approved: boolean;
        reason?: string;
        logs?: Record<string, any>;
    };
    routing_decision: Record<string, any>;
    execution_status: string;
    fill_details: Record<string, any>;
    commission_fees: number;
    latency_ms: number;
    portfolio_impact: Record<string, any>;
    timestamp: string;
}

interface PortfolioState {
    available_margin: number;
    used_margin: number;
    unrealized_pnl: number;
    total_portfolio_value: number;
}

export default function TradingCockpitPage() {
    const [selectedBroker, setSelectedBroker] = useState<string>('KITE');
    const [side, setSide] = useState<OrderSide>('BUY');
    const [symbol, setSymbol] = useState<string>('AAPL');
    const [assetType, setAssetType] = useState<AssetType>('EQUITY');
    const [orderType, setOrderType] = useState<OrderType>('LIMIT');
    const [quantity, setQuantity] = useState<number>(10);
    const [price, setPrice] = useState<string>('150.00');
    const [timeInForce, setTimeInForce] = useState<TimeInForce>('DAY');

    // Risk validation settings override
    const [maxPositionSize, setMaxPositionSize] = useState<string>('50000');
    const [maxOrderSize, setMaxOrderSize] = useState<string>('20000');
    const [exposureLimit, setExposureLimit] = useState<string>('150000');
    const [dailyLossLimit, setDailyLossLimit] = useState<string>('5000');
    const [concentrationLimit, setConcentrationLimit] = useState<string>('40');
    const [marketHoursOnly, setMarketHoursOnly] = useState<boolean>(true);

    // Live Metrics
    const [brokers, setBrokers] = useState<Record<string, BrokerStatus>>({});
    const [snapshots, setSnapshots] = useState<DBExecutionSnapshot[]>([]);
    const [portfolio, setPortfolio] = useState<PortfolioState>({
        available_margin: 500000.0,
        used_margin: 120000.0,
        unrealized_pnl: 0.0,
        total_portfolio_value: 500000.0
    });

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isRefreshing, setIsRefreshing] = useState(false);
    const [alertMessage, setAlertMessage] = useState<{ type: 'success' | 'danger' | 'warning'; text: string } | null>(null);

    const fetchLiveMetrics = async () => {
        setIsRefreshing(true);
        try {
            // 1. Fetch brokers status and latencies
            const bRes = await fetch('/api/oms/brokers');
            if (bRes.ok) {
                setBrokers(await bRes.json());
            }

            // 2. Fetch DB execution snapshots
            const sRes = await fetch('/api/oms/snapshots');
            if (sRes.ok) {
                setSnapshots(await sRes.json());
            }

            // 3. Fetch Portfolio Sync metrics
            const pRes = await fetch(`/api/oms/portfolio?broker_id=${selectedBroker}`);
            if (pRes.ok) {
                const data = await pRes.json();
                if (data.metrics) {
                    setPortfolio(data.metrics);
                }
            }
        } catch (err) {
            console.error('Failed to sync live trading data:', err);
        } finally {
            setIsRefreshing(false);
        }
    };

    useEffect(() => {
        fetchLiveMetrics();
        const timer = setInterval(fetchLiveMetrics, 8000);
        return () => clearInterval(timer);
    }, [selectedBroker]);

    const handlePlaceOrder = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setAlertMessage(null);

        const orderRequestPayload = {
            order: {
                asset_id: symbol,
                quantity: quantity,
                price: parseFloat(price) || 0.0,
                side: side,
                order_type: orderType,
                broker_id: selectedBroker,
                account_id: 'ACC-WORKSPACE-LIVE'
            },
            risk_rules: {
                max_position_size: parseFloat(maxPositionSize) || undefined,
                max_order_size: parseFloat(maxOrderSize) || undefined,
                exposure_limit: parseFloat(exposureLimit) || undefined,
                daily_loss_limit: parseFloat(dailyLossLimit) || undefined,
                concentration_pct_limit: parseFloat(concentrationLimit) ? parseFloat(concentrationLimit) / 100 : undefined,
                market_hours_only: marketHoursOnly
            }
        };

        try {
            const res = await fetch('/api/oms/order', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(orderRequestPayload)
            });

            const data = await res.json();
            if (!res.ok) {
                setAlertMessage({
                    type: 'danger',
                    text: data.detail || 'Execution rejected by gateway checks'
                });
            } else {
                setAlertMessage({
                    type: 'success',
                    text: `Order dispatched successfully! Order ID: ${data.order_id}`
                });
                fetchLiveMetrics();
            }
        } catch (error) {
            setAlertMessage({
                type: 'danger',
                text: 'Connection timeout submitting trade intent'
            });
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="space-y-6 text-slate-100 p-6 min-h-screen bg-slate-950">
            {/* Header Control Panel */}
            <div className="flex flex-wrap items-center justify-between bg-slate-900/40 border border-slate-800 p-6 rounded-2xl backdrop-blur-md gap-4 shadow-xl">
                <div>
                    <div className="flex items-center gap-2">
                        <Activity className="h-6 w-6 text-emerald-450 animate-pulse" />
                        <h1 className="text-2xl font-bold tracking-tight">Institutional Trading Cockpit</h1>
                    </div>
                    <p className="text-sm text-slate-400 mt-1">Multi-broker gateway and Smart Order Router (SOR) control room.</p>
                </div>
                <div className="flex items-center gap-4">
                    <button
                        onClick={fetchLiveMetrics}
                        disabled={isRefreshing}
                        className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 border border-slate-700 px-4 py-2 rounded-xl text-xs font-semibold transition-all shadow-md"
                    >
                        <RefreshCw className={`h-3.5 w-3.5 ${isRefreshing ? 'animate-spin' : ''}`} />
                        Sync Data
                    </button>
                    <span className="h-2 w-2 rounded-full bg-emerald-500 animate-ping" />
                    <span className="text-xs uppercase bg-emerald-950 text-emerald-400 border border-emerald-900 px-2.5 py-1 rounded-md font-bold">
                        Live Gateway Connection
                    </span>
                </div>
            </div>

            {/* Quick Metrics Bar: Portfolio Values */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl shadow-md">
                    <span className="text-xs text-slate-400 font-semibold uppercase">Total Portfolio Value</span>
                    <h3 className="text-2xl font-bold text-slate-100 font-mono mt-1">
                        ${portfolio.total_portfolio_value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </h3>
                    <div className="text-[10px] text-slate-500 mt-1">Real-time holdings + margins valuation</div>
                </div>

                <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl shadow-md">
                    <span className="text-xs text-slate-400 font-semibold uppercase">Available Margin</span>
                    <h3 className="text-2xl font-bold text-emerald-400 font-mono mt-1">
                        ${portfolio.available_margin.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </h3>
                    <div className="text-[10px] text-slate-500 mt-1">Available buffer for new trade exposure</div>
                </div>

                <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl shadow-md">
                    <span className="text-xs text-slate-400 font-semibold uppercase">Used Margin</span>
                    <h3 className="text-2xl font-bold text-amber-500 font-mono mt-1">
                        ${portfolio.used_margin.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </h3>
                    <div className="text-[10px] text-slate-500 mt-1">Collateral occupied by open positions</div>
                </div>

                <div className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl shadow-md">
                    <span className="text-xs text-slate-400 font-semibold uppercase">Unrealized PnL</span>
                    <h3 className={`text-2xl font-bold font-mono mt-1 ${portfolio.unrealized_pnl >= 0 ? 'text-emerald-400' : 'text-rose-455'}`}>
                        ${portfolio.unrealized_pnl >= 0 ? '+' : ''}
                        {portfolio.unrealized_pnl.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </h3>
                    <div className="text-[10px] text-slate-500 mt-1">Floating returns of open contracts</div>
                </div>
            </div>

            {/* Main Section */}
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6 items-start">

                {/* Left side: Order Ticket & Risk Rules Panel */}
                <div className="space-y-6">

                    {/* Order Panel */}
                    <div className="bg-slate-900/80 border border-slate-800 p-6 rounded-2xl shadow-lg relative overflow-hidden">
                        <h2 className="text-lg font-bold tracking-wide text-slate-100 border-b border-slate-800 pb-3 flex items-center gap-2">
                            <Layers className="h-4 w-4 text-emerald-450" />
                            Pre-Trade Safety Ticket
                        </h2>

                        <form onSubmit={handlePlaceOrder} className="space-y-4 pt-3">
                            <div className="grid grid-cols-2 gap-2 bg-slate-950 p-1 rounded-xl">
                                <button
                                    type="button"
                                    onClick={() => setSide('BUY')}
                                    className={`py-2 rounded-lg font-semibold transition-all ${side === 'BUY'
                                        ? 'bg-emerald-600 text-white shadow-lg'
                                        : 'text-slate-400 hover:text-slate-200'
                                        }`}
                                >
                                    BUY
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setSide('SELL')}
                                    className={`py-2 rounded-lg font-semibold transition-all ${side === 'SELL'
                                        ? 'bg-rose-600 text-white shadow-lg'
                                        : 'text-slate-400 hover:text-slate-200'
                                        }`}
                                >
                                    SELL
                                </button>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Target Asset</label>
                                    <input
                                        type="text"
                                        value={symbol}
                                        onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white font-mono text-sm uppercase outline-none focus:border-slate-700"
                                        required
                                    />
                                </div>
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Asset Class</label>
                                    <select
                                        value={assetType}
                                        onChange={(e) => setAssetType(e.target.value as AssetType)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white text-xs outline-none focus:border-slate-700"
                                    >
                                        <option value="EQUITY">Equity (Cash)</option>
                                        <option value="ETF">ETF</option>
                                        <option value="FUTURE">Future Contract</option>
                                        <option value="OPTION">Derivatives Option</option>
                                        <option value="COMMODITY">Commodity</option>
                                        <option value="FOREX">Forex Pair</option>
                                    </select>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Execution Type</label>
                                    <select
                                        value={orderType}
                                        onChange={(e) => setOrderType(e.target.value as OrderType)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white text-xs outline-none focus:border-slate-700"
                                    >
                                        <option value="LIMIT">Limit order</option>
                                        <option value="MARKET">Market order</option>
                                        <option value="STOP">Stop trigger</option>
                                        <option value="STOP_LIMIT">Stop Limit</option>
                                        <option value="TRAILING_STOP">Trailing Stop</option>
                                        <option value="BRACKET">Bracket Order</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Preferred Link</label>
                                    <select
                                        value={selectedBroker}
                                        onChange={(e) => setSelectedBroker(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white text-xs outline-none focus:border-slate-700"
                                    >
                                        <option value="KITE">Zerodha Kite Gateway</option>
                                        <option value="ANGELONE">AngelOne SmartAPI</option>
                                        <option value="UPSTOX">Upstox API Connection</option>
                                        <option value="IBKR">Interactive Brokers TWS</option>
                                        <option value="ALPACA">Alpaca US Markets</option>
                                        <option value="BINANCE">Binance Crypto Spot</option>
                                    </select>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Order Quantity</label>
                                    <input
                                        type="number"
                                        value={quantity}
                                        onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white font-mono text-sm outline-none focus:border-slate-700"
                                        required
                                    />
                                </div>
                                <div>
                                    <label className="block text-[10px] font-semibold text-slate-400 uppercase mb-1">Limit Price</label>
                                    <input
                                        type="text"
                                        value={price}
                                        onChange={(e) => setPrice(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-2 rounded-lg text-white font-mono text-sm outline-none focus:border-slate-700"
                                        disabled={orderType === 'MARKET'}
                                        required
                                    />
                                </div>
                            </div>

                            {alertMessage && (
                                <div className={`p-4 rounded-xl text-xs border font-medium ${alertMessage.type === 'success'
                                    ? 'bg-emerald-950/40 border-emerald-900 text-emerald-400'
                                    : 'bg-rose-950/40 border-rose-900 text-rose-400'
                                    }`}>
                                    {alertMessage.text}
                                </div>
                            )}

                            <button
                                type="submit"
                                disabled={isSubmitting}
                                className={`w-full py-3.5 rounded-xl font-bold transition-all text-sm shadow-md mt-2 ${side === 'BUY'
                                    ? 'bg-emerald-650 hover:bg-emerald-555 text-white'
                                    : 'bg-rose-650 hover:bg-rose-555 text-white'
                                    } ${isSubmitting ? 'opacity-50 cursor-not-allowed' : ''}`}
                            >
                                {isSubmitting ? 'Validating Controls...' : `TRANSMIT ${side} INTENT`}
                            </button>
                        </form>
                    </div>

                    {/* Pre-Trade Risk Settings overrides */}
                    <div className="bg-slate-900/80 border border-slate-800 p-6 rounded-2xl shadow-lg">
                        <h2 className="text-lg font-bold tracking-wide text-slate-100 border-b border-slate-800 pb-3 flex items-center gap-2">
                            <Shield className="h-4 w-4 text-emerald-450" />
                            API Pre-Trade Risk Tolerances
                        </h2>
                        <div className="space-y-4 pt-3 text-xs">
                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="text-slate-400 font-semibold uppercase block mb-1">Max Position ($)</label>
                                    <input
                                        type="text"
                                        value={maxPositionSize}
                                        onChange={(e) => setMaxPositionSize(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-1.5 rounded-lg text-white font-mono"
                                    />
                                </div>
                                <div>
                                    <label className="text-slate-400 font-semibold uppercase block mb-1">Max Order ($)</label>
                                    <input
                                        type="text"
                                        value={maxOrderSize}
                                        onChange={(e) => setMaxOrderSize(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-1.5 rounded-lg text-white font-mono"
                                    />
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="text-slate-400 font-semibold uppercase block mb-1">Exposure Limit ($)</label>
                                    <input
                                        type="text"
                                        value={exposureLimit}
                                        onChange={(e) => setExposureLimit(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-1.5 rounded-lg text-white font-mono"
                                    />
                                </div>
                                <div>
                                    <label className="text-slate-400 font-semibold uppercase block mb-1">Daily Loss Stop ($)</label>
                                    <input
                                        type="text"
                                        value={dailyLossLimit}
                                        onChange={(e) => setDailyLossLimit(e.target.value)}
                                        className="w-full bg-slate-950 border border-slate-850 px-3 py-1.5 rounded-lg text-white font-mono"
                                    />
                                </div>
                            </div>

                            <div>
                                <label className="text-slate-400 font-semibold uppercase block mb-1">Concentration Limit ({concentrationLimit}%)</label>
                                <input
                                    type="range"
                                    min="5"
                                    max="100"
                                    value={concentrationLimit}
                                    onChange={(e) => setConcentrationLimit(e.target.value)}
                                    className="w-full accent-emerald-500 cursor-pointer"
                                />
                            </div>

                            <div className="flex items-center justify-between bg-slate-950 p-2.5 rounded-xl border border-slate-850">
                                <div>
                                    <span className="font-semibold">Trading Hours Intercept</span>
                                    <p className="text-[10px] text-slate-500">Block orders placed outside market sessions.</p>
                                </div>
                                <input
                                    type="checkbox"
                                    checked={marketHoursOnly}
                                    onChange={(e) => setMarketHoursOnly(e.target.checked)}
                                    className="h-4 w-4 bg-slate-950 border-slate-800 text-emerald-500 rounded accent-emerald-500"
                                />
                            </div>
                        </div>
                    </div>
                </div>

                {/* Right side: Inter-Connected Adapters Matrix + Immutable execution logs */}
                <div className="xl:col-span-2 space-y-6">

                    {/* Broker Connection Manager */}
                    <div className="bg-slate-900/80 border border-slate-800 p-6 rounded-2xl shadow-lg">
                        <h2 className="text-lg font-bold tracking-wide text-slate-100 border-b border-slate-800 pb-3 flex items-center justify-between">
                            <span className="flex items-center gap-2">
                                <Server className="h-4 w-4 text-emerald-450" />
                                Gateway Broking Connections
                            </span>
                            <span className="text-xs text-slate-400 font-normal">Auto-Failover priorities based on SOR metrics</span>
                        </h2>

                        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 pt-4">
                            {['KITE', 'ANGELONE', 'UPSTOX', 'IBKR', 'ALPACA', 'BINANCE'].map((brokerKey) => {
                                const details = brokers[brokerKey] || { status: 'STANDBY', latency_ms: 0 };
                                const isTarget = selectedBroker === brokerKey;
                                return (
                                    <div
                                        key={brokerKey}
                                        onClick={() => setSelectedBroker(brokerKey)}
                                        className={`p-4 rounded-xl border transition-all cursor-pointer select-none space-y-2 ${isTarget
                                            ? 'bg-emerald-950/20 border-emerald-700 shadow-md shadow-emerald-950/50'
                                            : 'bg-slate-950/60 border-slate-850 hover:border-slate-700'
                                            }`}
                                    >
                                        <div className="flex items-center justify-between">
                                            <span className="font-bold text-xs uppercase text-slate-100">{brokerKey}</span>
                                            {isTarget && <CheckCircle className="h-3.5 w-3.5 text-emerald-450" />}
                                        </div>
                                        <div className="flex items-center justify-between text-[11px]">
                                            <span className="text-slate-400">Latency:</span>
                                            <span className="font-semibold text-slate-200">{details.latency_ms || '--'} ms</span>
                                        </div>
                                        <div className="flex items-center justify-between text-[11px]">
                                            <span className="text-slate-400">Link Health:</span>
                                            <span className={`font-bold ${details.status === 'HEALTHY'
                                                ? 'text-emerald-400'
                                                : 'text-amber-500'
                                                }`}>{details.status}</span>
                                        </div>
                                        {/* Latency benchmark progress indicator */}
                                        <div className="h-1 bg-slate-800 rounded-full overflow-hidden mt-1">
                                            <div
                                                className={`h-full ${details.latency_ms > 100 ? 'bg-amber-500' : 'bg-emerald-500'}`}
                                                style={{ width: `${Math.min(100, Math.max(10, details.latency_ms / 1.5))}%` }}
                                            />
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>

                    {/* Immutable database execution snapshots logs */}
                    <div className="bg-slate-900/80 border border-slate-800 p-6 rounded-2xl shadow-lg">
                        <h2 className="text-lg font-bold tracking-wide text-slate-100 border-b border-slate-800 pb-3 flex items-center justify-between">
                            <span className="flex items-center gap-2">
                                <Shield className="h-4 w-4 text-emerald-450" />
                                Immutable Execution Snapshots (DB Audit Log)
                            </span>
                            <span className="text-xs text-slate-450 font-normal">Audit snapshots for risk compliance</span>
                        </h2>

                        <div className="space-y-4 pt-4 overflow-y-auto max-h-[500px] pr-2">
                            {snapshots.map((snap) => {
                                const approved = snap.risk_validation_result?.approved !== false;
                                return (
                                    <div key={snap.id} className="bg-slate-950 p-4 border border-slate-850 rounded-xl flex flex-col md:flex-row justify-between gap-4">
                                        <div className="space-y-1.5">
                                            <div className="flex flex-wrap items-center gap-2">
                                                <span className={`text-xs font-extrabold uppercase px-1.5 py-0.5 rounded ${snap.execution_status === 'FILLED'
                                                    ? 'bg-emerald-950/70 text-emerald-400 border border-emerald-900'
                                                    : snap.execution_status === 'REJECTED'
                                                        ? 'bg-rose-950/75 text-rose-455 border border-rose-900'
                                                        : 'bg-slate-900 text-slate-400 border border-slate-800'
                                                    }`}>
                                                    {snap.execution_status}
                                                </span>
                                                <span className="font-semibold text-sm text-slate-100">{snap.asset_id}</span>
                                                <span className="text-[10px] text-slate-500 font-mono">ID: {snap.order_id}</span>
                                            </div>

                                            <div className="grid grid-cols-2 md:grid-cols-4 gap-x-4 gap-y-1 text-xs text-slate-400 pt-1">
                                                <div>Broker: <span className="text-slate-200 font-semibold">{snap.broker_id}</span></div>
                                                <div>Type: <span className="text-slate-200 font-mono">{snap.order_type}</span></div>
                                                <div>Qty: <span className="text-slate-200 font-semibold">{snap.quantity}</span></div>
                                                <div>Price: <span className="text-slate-200 font-mono">${snap.price.toFixed(2)}</span></div>
                                            </div>

                                            {/* Pre-Trade Validation Results banner */}
                                            <div className={`mt-2 p-2 rounded-lg text-[11px] flex items-center gap-1.5 ${approved
                                                ? 'bg-emerald-950/20 text-emerald-400 border border-emerald-900/60'
                                                : 'bg-rose-950/20 text-rose-400 border border-rose-900/60'
                                                }`}>
                                                {approved ? <Check className="h-3 w-3" /> : <AlertTriangle className="h-3 w-3" />}
                                                <span>
                                                    Risk Validation: {approved ? 'Approved and Cleared' : `Gate Intercepted - ${snap.risk_validation_result?.reason}`}
                                                </span>
                                            </div>
                                        </div>

                                        <div className="flex md:flex-col justify-between items-end text-right text-xs gap-1 border-t md:border-t-0 border-slate-850 pt-2 md:pt-0">
                                            <div className="text-slate-500 text-[10px] font-mono">
                                                {snap.timestamp ? new Date(snap.timestamp).toLocaleTimeString() : ''}
                                            </div>
                                            <div className="text-slate-400">
                                                Latency: <span className="text-slate-200 font-semibold font-mono">{snap.latency_ms} ms</span>
                                            </div>
                                            <div className="text-slate-400">
                                                Comm: <span className="text-slate-200 font-semibold font-mono">${snap.commission_fees.toFixed(2)}</span>
                                            </div>
                                        </div>
                                    </div>
                                );
                            })}

                            {snapshots.length === 0 && (
                                <div className="text-center py-12 text-slate-500 text-xs">
                                    No database execution snapshots recorded yet. Submit orders to register snapshots.
                                </div>
                            )}
                        </div>
                    </div>

                </div>

            </div>
        </div>
    );
}
