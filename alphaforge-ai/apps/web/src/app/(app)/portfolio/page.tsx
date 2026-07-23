"use client";

import React, { useEffect, useState } from "react";
import { PortfolioSnapshot, AssetType, OrderSide, OrderType } from "../../../types/portfolio";
import { PortfolioDashboard } from "../../../components/portfolio/PortfolioDashboard";
import { PositionsTable } from "../../../components/portfolio/PositionsTable";
import { TradeHistory } from "../../../components/portfolio/TradeHistory";
import { PlusCircle, RefreshCw, AlertCircle, PlayCircle } from "lucide-react";

export default function PortfolioPage() {
    const [snapshot, setSnapshot] = useState<PortfolioSnapshot | null>(null);
    const [trades, setTrades] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const [wsStatus, setWsStatus] = useState<"connecting" | "connected" | "disconnected">("connecting");

    // Form State
    const [symbol, setSymbol] = useState("AAPL");
    const [assetType, setAssetType] = useState<AssetType>("EQUITY");
    const [side, setSide] = useState<OrderSide>("BUY");
    const [orderType, setOrderType] = useState<OrderType>("MARKET");
    const [quantity, setQuantity] = useState("10");
    const [price, setPrice] = useState("");
    const [stopPrice, setStopPrice] = useState("");

    const fetchInitialData = async () => {
        try {
            setLoading(true);
            setError(null);
            const snapRes = await fetch("http://localhost:8000/portfolio/snapshot");
            if (!snapRes.ok) throw new Error("Failed to fetch initial portfolio snapshots");
            const snapData = await snapRes.json();
            setSnapshot(snapData);

            const historyRes = await fetch("http://localhost:8000/portfolio/history");
            if (historyRes.ok) {
                const historyData = await historyRes.json();
                // Extract all trades from snapshot history
                const allTrades: any[] = [];
                const seenTradeIds = new Set<string>();

                // Fetch or simulate trades list
                setTrades([]);
            }
        } catch (e: any) {
            setError(e.message || "Failed to load portfolio systems");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchInitialData();

        // Setup WebSockets stream
        const ws = new WebSocket("ws://localhost:8000/portfolio/stream/default_portfolio");

        ws.onopen = () => {
            setWsStatus("connected");
        };

        ws.onmessage = (event) => {
            try {
                const updatedSnap: PortfolioSnapshot = JSON.parse(event.data);
                setSnapshot(updatedSnap);
            } catch (err) {
                // quiet fail
            }
        };

        ws.onclose = () => {
            setWsStatus("disconnected");
        };

        ws.onerror = () => {
            setWsStatus("disconnected");
        };

        return () => {
            ws.close();
        };
    }, []);

    const handlePlaceOrder = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!symbol) return;

        setSubmitting(true);
        setError(null);

        const payload = {
            symbol: symbol.toUpperCase(),
            asset_type: assetType,
            side: side,
            type: orderType,
            quantity: parseFloat(quantity) || 1,
            price: price ? parseFloat(price) : null,
            stop_price: stopPrice ? parseFloat(stopPrice) : null
        };

        try {
            const res = await fetch("http://localhost:8000/portfolio/order", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (!res.ok) {
                throw new Error(data.detail || "Transaction failed");
            }

            // Re-fetch snapshot details
            const snapRes = await fetch("http://localhost:8000/portfolio/snapshot");
            if (snapRes.ok) {
                const snapData = await snapRes.json();
                setSnapshot(snapData);
            }

            // Append standard trade log mock context to reflect state modifications
            const newTrade = {
                id: Math.random().toString(36).substring(7),
                order_id: data.order_id || "mock-order",
                symbol: payload.symbol,
                asset_type: payload.asset_type,
                side: payload.side,
                quantity: payload.quantity,
                price: payload.price || 150.0,
                execution_time: new Date().toISOString(),
                commission: 1.0,
                slippage: 0.05
            };
            setTrades(prev => [newTrade, ...prev]);

            // Reset price fields
            setPrice("");
            setStopPrice("");

        } catch (err: any) {
            setError(err.message || "Failed to submit trading transaction");
        } finally {
            setSubmitting(false);
        }
    };

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[60vh] text-slate-400 space-y-4">
                <RefreshCw className="animate-spin text-indigo-400" size={36} />
                <p className="text-sm font-semibold tracking-wider uppercase">Loading Portfolio Manager Feed...</p>
            </div>
        );
    }

    return (
        <div className="p-8 max-w-7xl mx-auto space-y-8 text-white min-h-[90vh]">
            {/* Header Dashboard section */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-slate-800">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight">Portfolio & Risk Room</h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Simulated paper trading terminal for testing quantitative asset strategies
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${wsStatus === "connected"
                            ? "text-emerald-400 bg-emerald-950/40 border-emerald-900"
                            : "text-rose-450 bg-rose-950/40 border-rose-900"
                        }`}>
                        <span className={`w-2 h-2 rounded-full ${wsStatus === "connected" ? "bg-emerald-400" : "bg-rose-500"}`} />
                        Live Feed: {wsStatus.toUpperCase()}
                    </span>
                    <button
                        onClick={fetchInitialData}
                        className="p-2 border border-slate-800 rounded-lg bg-slate-900 hover:bg-slate-850 text-slate-400 hover:text-white transition-colors"
                    >
                        <RefreshCw size={16} />
                    </button>
                </div>
            </div>

            {error && (
                <div className="bg-rose-950/30 border border-rose-900 text-rose-350 p-4 rounded-xl flex items-start gap-3">
                    <AlertCircle className="shrink-0 mt-0.5" size={18} />
                    <p className="text-sm font-medium">{error}</p>
                </div>
            )}

            {/* Main Grid content */}
            {snapshot && (
                <>
                    {/* Dashboard cards */}
                    <PortfolioDashboard snapshot={snapshot} />

                    {/* Form and positions split */}
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">

                        {/* Paper Trading Ticket Component */}
                        <div className="lg:col-span-1 bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl space-y-6">
                            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-200 border-b border-slate-850 pb-3 flex items-center gap-2">
                                <PlayCircle size={16} className="text-emerald-400" /> Place Paper Trade
                            </h3>

                            <form onSubmit={handlePlaceOrder} className="space-y-4">
                                {/* Symbol field */}
                                <div>
                                    <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Symbol</label>
                                    <input
                                        type="text"
                                        required
                                        value={symbol}
                                        onChange={(e) => setSymbol(e.target.value)}
                                        placeholder="AAPL, NIFTY, TSLA..."
                                        className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500 font-semibold"
                                    />
                                </div>

                                {/* Grid Side & Asset Type */}
                                <div className="grid grid-cols-2 gap-3">
                                    <div>
                                        <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Side</label>
                                        <select
                                            value={side}
                                            onChange={(e) => setSide(e.target.value as OrderSide)}
                                            className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500"
                                        >
                                            <option value="BUY">BUY / LONG</option>
                                            <option value="SELL">SELL / SHORT</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Asset Class</label>
                                        <select
                                            value={assetType}
                                            onChange={(e) => setAssetType(e.target.value as AssetType)}
                                            className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500"
                                        >
                                            <option value="EQUITY">EQUITY</option>
                                            <option value="ETF">ETF</option>
                                            <option value="FUTURE">FUTURE</option>
                                            <option value="OPTION">OPTION</option>
                                            <option value="COMMODITY">COMMODITY</option>
                                        </select>
                                    </div>
                                </div>

                                {/* Grid Type & Quantity */}
                                <div className="grid grid-cols-2 gap-3">
                                    <div>
                                        <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Order Type</label>
                                        <select
                                            value={orderType}
                                            onChange={(e) => setOrderType(e.target.value as OrderType)}
                                            className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500"
                                        >
                                            <option value="MARKET">MARKET</option>
                                            <option value="LIMIT">LIMIT</option>
                                            <option value="STOP">STOP</option>
                                            <option value="STOP_LIMIT">STOP LIMIT</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Quantity</label>
                                        <input
                                            type="number"
                                            required
                                            min="0.0001"
                                            step="any"
                                            value={quantity}
                                            onChange={(e) => setQuantity(e.target.value)}
                                            className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500 font-mono"
                                        />
                                    </div>
                                </div>

                                {/* Conditionally rendered limit / stop price inputs */}
                                {orderType !== "MARKET" && (
                                    <div className="grid grid-cols-2 gap-3">
                                        {["LIMIT", "STOP_LIMIT"].includes(orderType) && (
                                            <div>
                                                <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Limit Price</label>
                                                <input
                                                    type="number"
                                                    step="any"
                                                    required
                                                    value={price}
                                                    onChange={(e) => setPrice(e.target.value)}
                                                    placeholder="0.00"
                                                    className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500 font-mono"
                                                />
                                            </div>
                                        )}
                                        {["STOP", "STOP_LIMIT"].includes(orderType) && (
                                            <div>
                                                <label className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Stop Price</label>
                                                <input
                                                    type="number"
                                                    step="any"
                                                    required
                                                    value={stopPrice}
                                                    onChange={(e) => setStopPrice(e.target.value)}
                                                    placeholder="0.00"
                                                    className="w-full bg-slate-950 border border-slate-800 px-3 py-2.5 rounded-lg text-sm mt-1 focus:outline-none focus:border-indigo-500 font-mono"
                                                />
                                            </div>
                                        )}
                                    </div>
                                )}

                                <button
                                    type="submit"
                                    disabled={submitting}
                                    className="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-semibold py-3 rounded-lg text-sm transition-colors mt-6 disabled:opacity-50 flex items-center justify-center gap-2"
                                >
                                    <PlusCircle size={16} />
                                    {submitting ? "Processing Fill Simulation..." : "Route Paper Order"}
                                </button>
                            </form>
                        </div>

                        {/* Positions Listings */}
                        <div className="lg:col-span-2 space-y-6">
                            <PositionsTable
                                positions={snapshot.open_positions}
                                closedHoldings={snapshot.closed_positions}
                            />
                        </div>
                    </div>

                    {/* Trade Execution history listings */}
                    <TradeHistory trades={trades} />
                </>
            )}
        </div>
    );
}
