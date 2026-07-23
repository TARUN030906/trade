"use client";

import React, { useEffect, useState } from "react";
import { authClient } from "../../lib/auth-client";
import {
    Activity,
    Compass,
    TrendingUp,
    TrendingDown,
    ShieldAlert,
    Clock,
    Layers,
    Shuffle,
    Gauge,
    CheckCircle,
    XCircle
} from "lucide-react";

interface Snapshot {
    instrument: string;
    timeframe: string;
    current_regime: string;
    confidence: number;
    supporting_evidence: string[];
    conflicting_evidence: string[];
    transition_state: string;
    regime_start_time: string;
    last_update_time: string;
    feature_summary: Record<string, number>;
}

interface Transition {
    prev_regime: string;
    new_regime: string;
    transition_state: string;
    timestamp: string;
}

interface MarketRegimeViewProps {
    symbol: string;
}

export function MarketRegimeView({ symbol }: MarketRegimeViewProps) {
    const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
    const [timeframesSnaps, setTimeframesSnaps] = useState<Record<string, Snapshot>>({});
    const [transitions, setTransitions] = useState<Transition[]>([]);
    const [selectedTimeframe, setSelectedTimeframe] = useState<string>("1D");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const timeframes = ["5m", "15m", "30m", "1h", "4h", "1D"];

    async function loadData() {
        try {
            setError(null);
            // 1. Get latest snapshot for selected timeframe
            const snapRes = await authClient.get(`/regime/snapshot?instrument=${symbol}&timeframe=${selectedTimeframe}`);
            setSnapshot(snapRes.data);

            // 2. Get transitions list
            const transRes = await authClient.get(`/regime/transitions?instrument=${symbol}&timeframe=${selectedTimeframe}&limit=10`);
            setTransitions(transRes.data);

            // 3. Populate matrix of all timeframes
            const matrix: Record<string, Snapshot> = {};
            for (const tf of timeframes) {
                try {
                    const res = await authClient.get(`/regime/snapshot?instrument=${symbol}&timeframe=${tf}`);
                    matrix[tf] = res.data;
                } catch {
                    // Ignore missing snapshots for some timeframes, falls back gracefully
                }
            }
            setTimeframesSnaps(matrix);
        } catch (e: any) {
            console.error("Failed to load market regime metrics", e);
            setError("No regime data available for this resource. Start simulations to trigger evaluates.");
        } finally {
            setLoading(false);
        }
    }

    // Connect WebSocket stream for real-time updates
    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 10000); // Poll backup

        // WS client stream configuration
        let ws: WebSocket | null = null;
        try {
            const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
            const host = window.location.host;
            ws = new WebSocket(`${proto}//localhost:8000/regime/stream`);

            ws.onmessage = (event) => {
                try {
                    const snap: Snapshot = JSON.parse(event.data);
                    if (snap.instrument === symbol) {
                        if (snap.timeframe === selectedTimeframe) {
                            setSnapshot(snap);
                        }
                        setTimeframesSnaps(prev => ({
                            ...prev,
                            [snap.timeframe]: snap
                        }));
                    }
                } catch (err) {
                    console.error("Failed parsing incoming socket stream regime snap", err);
                }
            };
        } catch (wsErr) {
            console.error("Regime WebSocket stream subscription failed", wsErr);
        }

        return () => {
            clearInterval(interval);
            if (ws) ws.close();
        };
    }, [symbol, selectedTimeframe]);

    const getRegimeColor = (regime: string) => {
        if (!regime) return "text-zinc-400 bg-zinc-500/10 border-zinc-700/50";
        const val = regime.toUpperCase();
        if (val.includes("STRONG_UPTREND") || val.includes("BREAKOUT") || val.includes("RISK_ON")) {
            return "text-emerald-400 bg-emerald-500/10 border-emerald-500/30";
        }
        if (val.includes("DOWNTREND") || val.includes("BREAKDOWN") || val.includes("CORRECTION") || val.includes("RISK_OFF")) {
            return "text-rose-400 bg-rose-500/10 border-rose-500/30";
        }
        if (val.includes("VOLATILITY")) {
            return "text-amber-400 bg-amber-500/10 border-amber-500/30";
        }
        return "text-indigo-400 bg-indigo-500/10 border-indigo-500/30";
    };

    const getTransitionColor = (state: string) => {
        if (!state) return "text-zinc-500";
        const val = state.toUpperCase();
        if (val.includes("ACCELERATION") || val.includes("EXPANSION")) return "text-emerald-400";
        if (val.includes("WEAKENING") || val.includes("COMPRESSION")) return "text-amber-400";
        if (val.includes("SHIFT") || val.includes("CHANGE")) return "text-indigo-400";
        return "text-zinc-400";
    };

    if (loading && !snapshot) {
        return (
            <div className="flex h-64 items-center justify-center text-xs text-zinc-400 bg-[#09090b]">
                <Activity className="h-5 w-5 animate-pulse text-indigo-400 mr-2" />
                Aggregating multi-timeframe market evidence...
            </div>
        );
    }

    return (
        <div className="flex flex-col gap-6 p-6 bg-[#09090b] text-zinc-200 min-h-screen font-sans border-t border-zinc-800/80">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <Compass className="h-6 w-6 text-indigo-400" />
                    <div>
                        <h2 className="text-lg font-semibold tracking-tight text-white">Market Regime Intelligence Mode</h2>
                        <p className="text-xs text-zinc-400">Classifies structures across different timelines using evidence networks</p>
                    </div>
                </div>

                <div className="flex items-center gap-2">
                    {timeframes.map((tf) => (
                        <button
                            key={tf}
                            onClick={() => setSelectedTimeframe(tf)}
                            className={`px-3 py-1 text-xs font-mono font-bold rounded-lg border transition ${selectedTimeframe === tf
                                    ? "bg-indigo-600 border-indigo-500 text-white shadow-lg"
                                    : "bg-zinc-900 border-zinc-800 text-zinc-400 hover:border-zinc-700"
                                }`}
                        >
                            {tf}
                        </button>
                    ))}
                </div>
            </div>

            {error && !snapshot ? (
                <div className="p-4 rounded-xl border border-zinc-800/80 bg-zinc-900/30 text-center">
                    <ShieldAlert className="h-8 w-8 text-amber-500 mx-auto mb-2 animate-bounce" />
                    <p className="text-sm font-semibold text-zinc-300">{error}</p>
                    <p className="text-xs text-zinc-500 mt-1">Please start mock-provider tickers to generate events</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Column 1: Snapshot and Gauge */}
                    <div className="flex flex-col gap-6 lg:col-span-2">
                        {snapshot && (
                            <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-6 backdrop-blur-md">
                                <div className="flex items-start justify-between">
                                    <div className="space-y-1">
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs text-zinc-400 font-mono tracking-wider uppercase font-bold">{snapshot.instrument} • {snapshot.timeframe}</span>
                                            <span className={`text-[10px] px-2 py-0.5 rounded-full border uppercase font-semibold ${getRegimeColor(snapshot.current_regime)}`}>
                                                {snapshot.current_regime.replace("_", " ")}
                                            </span>
                                        </div>
                                        <div className="text-xs text-zinc-500">
                                            Last evaluation: {new Date(snapshot.last_update_time).toLocaleTimeString()}
                                        </div>
                                    </div>
                                    <div className="flex flex-col items-end">
                                        <span className="text-xs text-zinc-400 font-medium">Confidence Coefficient</span>
                                        <span className="text-2xl font-bold tracking-tight text-white">{(snapshot.confidence * 100).toFixed(0)}%</span>
                                    </div>
                                </div>

                                {/* Radial representation */}
                                <div className="my-6 h-2 w-full bg-zinc-800 rounded-full overflow-hidden">
                                    <div
                                        className="h-full bg-indigo-500 transition-all duration-500"
                                        style={{ width: `${snapshot.confidence * 100}%` }}
                                    />
                                </div>

                                {/* Transition status */}
                                <div className="flex items-center gap-2 border-t border-zinc-805 border-zinc-800/50 pt-4 text-xs">
                                    <Shuffle className="h-4 w-4 text-indigo-400" />
                                    <span className="text-zinc-400 font-medium">Dynamic Shift Status:</span>
                                    <span className={`font-bold uppercase ${getTransitionColor(snapshot.transition_state)}`}>
                                        {snapshot.transition_state.replace("_", " ")}
                                    </span>
                                </div>
                            </div>
                        )}

                        {/* Alignment Matrix Grid */}
                        <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-6">
                            <div className="mb-4 flex items-center gap-2">
                                <Layers className="h-4 w-4 text-indigo-400" />
                                <h3 className="text-sm font-semibold text-white">Multi-Timeframe Alignment Matrix</h3>
                            </div>
                            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                                {timeframes.map((tf) => {
                                    const snap = timeframesSnaps[tf];
                                    return (
                                        <div
                                            key={tf}
                                            className={`rounded-lg border bg-zinc-950/40 p-3 flex flex-col justify-between transition ${selectedTimeframe === tf ? "border-indigo-500/50 bg-indigo-950/10" : "border-zinc-800 hover:border-zinc-700"
                                                }`}
                                        >
                                            <div className="flex justify-between items-center mb-2">
                                                <span className="text-xs font-mono font-bold text-zinc-400">{tf}</span>
                                                {snap ? (
                                                    <span className={`text-[9px] px-1.5 py-0.5 rounded border uppercase font-medium ${getRegimeColor(snap.current_regime)}`}>
                                                        {snap.current_regime.replace("_", " ").split(" ")[0]}
                                                    </span>
                                                ) : (
                                                    <span className="text-[9px] px-1.5 py-0.5 rounded border border-zinc-800 text-zinc-600 bg-zinc-900/30">PENDING</span>
                                                )}
                                            </div>
                                            {snap && (
                                                <div className="space-y-1">
                                                    <div className="flex items-center justify-between text-[10px] text-zinc-400">
                                                        <span>Confidence</span>
                                                        <span className="text-zinc-200">{(snap.confidence * 100).toFixed(0)}%</span>
                                                    </div>
                                                    <div className="flex items-center justify-between text-[10px] text-zinc-400">
                                                        <span>Trend ratio</span>
                                                        <span className="text-zinc-200">{(snap.feature_summary.trend_direction || 0).toFixed(2)}</span>
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    </div>

                    {/* Column 2: Evidence List */}
                    <div className="flex flex-col gap-6">
                        {snapshot && (
                            <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-6 flex flex-col gap-4">
                                <div className="flex items-center gap-2">
                                    <Gauge className="h-4 w-4 text-indigo-400" />
                                    <h3 className="text-sm font-semibold text-white">Ingestion Evidence Network</h3>
                                </div>

                                {/* Supporting evidence */}
                                <div className="space-y-2">
                                    <span className="text-[11px] text-zinc-500 font-semibold uppercase tracking-wider">Supporting Cues</span>
                                    {snapshot.supporting_evidence.length === 0 ? (
                                        <p className="text-xs text-zinc-500">None detected</p>
                                    ) : (
                                        <div className="flex flex-col gap-1.5">
                                            {snapshot.supporting_evidence.map((txt, index) => (
                                                <div key={index} className="flex items-start gap-2 text-xs text-emerald-400 bg-emerald-950/20 px-2 py-1 rounded border border-emerald-900/20 font-medium">
                                                    <CheckCircle className="h-3 w-3 mt-0.5 shrink-0" />
                                                    <span>{txt}</span>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>

                                {/* Conflicting evidence */}
                                <div className="space-y-2">
                                    <span className="text-[11px] text-zinc-500 font-semibold uppercase tracking-wider">Conflicting Signals</span>
                                    {snapshot.conflicting_evidence.length === 0 ? (
                                        <p className="text-xs text-zinc-400">No conflicting pressures detected in this state</p>
                                    ) : (
                                        <div className="flex flex-col gap-1.5">
                                            {snapshot.conflicting_evidence.map((txt, index) => (
                                                <div key={index} className="flex items-start gap-2 text-xs text-rose-400 bg-rose-950/20 px-2 py-1 rounded border border-rose-900/20 font-medium">
                                                    <XCircle className="h-3 w-3 mt-0.5 shrink-0" />
                                                    <span>{txt}</span>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            </div>
                        )}

                        {/* Transition History timelines */}
                        <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-6 flex flex-col gap-4">
                            <div className="flex items-center gap-2">
                                <Clock className="h-4 w-4 text-indigo-400" />
                                <h3 className="text-sm font-semibold text-white">Transition logs</h3>
                            </div>
                            <div className="flex flex-col gap-3 max-h-60 overflow-y-auto pr-1">
                                {transitions.length === 0 ? (
                                    <p className="text-xs text-zinc-500 text-center py-4">No recent transitions captured.</p>
                                ) : (
                                    transitions.map((item, index) => (
                                        <div key={index} className="flex flex-col gap-1 border-b border-zinc-805 border-zinc-800/50 pb-2 text-xs">
                                            <div className="flex justify-between items-center">
                                                <span className={`font-bold ${getTransitionColor(item.transition_state)}`}>
                                                    {item.transition_state.replace("_", " ")}
                                                </span>
                                                <span className="text-[10px] text-zinc-500 font-mono">
                                                    {new Date(item.timestamp).toLocaleTimeString()}
                                                </span>
                                            </div>
                                            <p className="text-[11px] text-zinc-400 font-medium">
                                                Shifted: <span className="text-zinc-300 font-bold">{item.prev_regime.toLowerCase()}</span> &rarr; <span className="text-white font-bold">{item.new_regime.toLowerCase()}</span>
                                            </p>
                                        </div>
                                    ))
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
