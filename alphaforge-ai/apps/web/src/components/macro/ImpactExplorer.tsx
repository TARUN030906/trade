"use client";

import React, { useState } from "react";
import { Zap, HelpCircle, Activity, Globe, RefreshCw, BarChart2 } from "lucide-react";

interface ImpactExplorerProps {
    initialEvent?: {
        event_type: string;
        importance_level: string;
        surprise_index: number;
    };
}

export function ImpactExplorer({ initialEvent }: ImpactExplorerProps) {
    const [eventType, setEventType] = useState(initialEvent?.event_type || "CPI");
    const [surpriseInput, setSurpriseInput] = useState<number>(initialEvent?.surprise_index || 1.8);
    const [importance, setImportance] = useState<string>(initialEvent?.importance_level || "HIGH");

    const [calculatedReactions, setCalculatedReactions] = useState<{
        volatility_score: number;
        forex_pips: number;
        bond_yield_bps: number;
        equity_shock_pct: number;
    }>({
        volatility_score: 8.4,
        forex_pips: 54.0,
        bond_yield_bps: 9.0,
        equity_shock_pct: 0.90
    });

    const [loading, setLoading] = useState(false);

    const handleSimulate = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/macro/events`, {
                method: "POST",
                headers: { "Content-Type": "application/json", "Authorization": "Bearer mock-auth" },
                body: JSON.stringify({
                    event_id: `sim_evt_${Date.now()}`,
                    event_type: eventType,
                    country: "US",
                    actual_value: 3.0 + surpriseInput,
                    consensus_estimate: 3.0,
                    previous_value: 3.0,
                    importance_level: importance,
                    data_source: "Simulation Scenarios"
                })
            });
            if (res.ok) {
                const result = await res.json();
                if (result.reactions) {
                    setCalculatedReactions(result.reactions);
                }
            } else {
                // Fallback calculations locally
                const base_vola = importance === "LOW" ? 2.0 : importance === "MEDIUM" ? 5.0 : 10.0;
                const vol = Math.min(10.0, base_vola * (1.0 + Math.abs(surpriseInput)));
                const pips = (importance === "HIGH" ? 30.0 : 10.0) * surpriseInput;
                const bps = (importance === "HIGH" ? 5.0 : 1.5) * surpriseInput;
                setCalculatedReactions({
                    volatility_score: Number(vol.toFixed(1)),
                    forex_pips: Number(pips.toFixed(1)),
                    bond_yield_bps: Number(bps.toFixed(2)),
                    equity_shock_pct: Number(((importance === "HIGH" ? 0.5 : 0.1) * surpriseInput).toFixed(3))
                });
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const assetClassesClasses = [
        { title: "Foreign Exchange (Forex)", metric: `${calculatedReactions.forex_pips} pips`, color: "border-teal-500/20 text-teal-400", asset: "US Dollar Index / Majors" },
        { title: "Fixed Income (Bonds)", metric: `${calculatedReactions.bond_yield_bps} bps`, color: "border-purple-500/20 text-purple-400", asset: "US 10-Year Treasury Yield" },
        { title: "Equities / Indices", metric: `${calculatedReactions.equity_shock_pct}%`, color: "border-emerald-500/20 text-emerald-450", asset: "S&P 500 / Nifty 50 Futures" },
        { title: "Options Volatility VIX", metric: `${calculatedReactions.volatility_score} / 10`, color: "border-amber-550/20 text-amber-500", asset: "Implied Volatility Index (IV)" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Title */}
            <div className="flex justify-between items-center pb-4 mb-4 border-b border-zinc-900">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                        <Zap className="h-4 w-4 text-teal-400 animate-pulse" />
                        <span>Market Volatility Impact Simulator</span>
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Simulate surprise outcomes and gauge localized shocks on international assets.
                    </p>
                </div>
            </div>

            {/* Simulator Inputs Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
                {/* Event Type Select */}
                <div>
                    <label className="text-[9px] uppercase font-bold text-zinc-500 mb-1.5 block">Release Indicator</label>
                    <select
                        value={eventType}
                        onChange={(e) => setEventType(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg p-2 text-xs text-zinc-300 outline-none"
                    >
                        {["GDP", "CPI", "INFLATION", "PMI", "UNEMPLOYMENT", "RETAIL_SALES", "TRADE_BALANCE"].map(opt => (
                            <option key={opt} value={opt}>{opt}</option>
                        ))}
                    </select>
                </div>

                {/* Importance Select */}
                <div>
                    <label className="text-[9px] uppercase font-bold text-zinc-500 mb-1.5 block">Risk Level</label>
                    <select
                        value={importance}
                        onChange={(e) => setImportance(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg p-2 text-xs text-zinc-300 outline-none"
                    >
                        {["HIGH", "MEDIUM", "LOW"].map(opt => (
                            <option key={opt} value={opt}>{opt}</option>
                        ))}
                    </select>
                </div>

                {/* Surprise Index Range Slider */}
                <div>
                    <label className="text-[9px] uppercase font-bold text-zinc-500 mb-1.5 block flex justify-between">
                        <span>Surprise Index</span>
                        <span className="font-mono font-bold text-teal-450">{surpriseInput.toFixed(2)}</span>
                    </label>
                    <div className="py-1 flex items-center">
                        <input
                            type="range"
                            min="-4.0"
                            max="4.0"
                            step="0.1"
                            value={surpriseInput}
                            onChange={(e) => setSurpriseInput(parseFloat(e.target.value))}
                            className="w-full accent-teal-500 bg-zinc-900 h-1.5 rounded-lg border-none"
                        />
                    </div>
                </div>
            </div>

            {/* Action Simulation Trigger Button */}
            <button
                onClick={handleSimulate}
                disabled={loading}
                className="w-full bg-teal-500 hover:bg-teal-600 disabled:opacity-50 text-zinc-950 font-bold py-2 rounded-xl text-xs flex items-center justify-center gap-1.5 transition-all mb-6"
            >
                <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
                <span>Gauges Market Volatility Shocks</span>
            </button>

            {/* Results output cards */}
            <div className="grid grid-cols-2 gap-4">
                {assetClassesClasses.map((item, idx) => (
                    <div key={idx} className={`bg-zinc-900/10 border ${item.color} p-4 rounded-xl`}>
                        <span className="block text-[8px] text-zinc-500 font-bold uppercase tracking-wider">
                            {item.title}
                        </span>
                        <span className="block text-base font-black font-mono tracking-wider mt-1">
                            {item.metric}
                        </span>
                        <span className="block text-[8px] text-zinc-650 mt-1 font-mono">
                            {item.asset}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );
}
