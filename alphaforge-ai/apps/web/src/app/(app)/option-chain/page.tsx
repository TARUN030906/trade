"use client";

import React, { useState, useEffect } from "react";
import { Search, Calendar, Database, Sparkles } from "lucide-react";
import { DerivativesSnapshot } from "../../../types/derivatives";
import { OptionChainGrid } from "../../../components/derivatives/OptionChainGrid";
import { DerivativesAnalyticsDashboard } from "../../../components/derivatives/DerivativesAnalyticsDashboard";

export default function OptionChainPage() {
    const [symbol, setSymbol] = useState("NIFTY");
    const [expiry, setExpiry] = useState("2026-07-30");
    const [selectedGreek, setSelectedGreek] = useState("delta");

    const [snapshot, setSnapshot] = useState<DerivativesSnapshot | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    // Quick select trackers
    const symbols = ["NIFTY", "RELIANCE", "INFY", "AAPL", "MSFT"];
    const expiries = ["2026-07-30", "2026-08-27", "2026-09-24"];

    useEffect(() => {
        let ws: WebSocket | null = null;
        let isMounted = true;

        async function fetchInitialData() {
            setLoading(true);
            setError(null);
            try {
                const res = await fetch(`http://localhost:8000/api/derivatives/snapshot?instrument=${symbol}&expiry=${expiry}`);
                if (!res.ok) {
                    throw new Error(`HTTP diagnostics: ${res.statusText}`);
                }
                const data = await res.json();
                if (isMounted) {
                    setSnapshot(data);
                    setLoading(false);
                }
            } catch (err: any) {
                console.error("Failed to load option snapshot: ", err);
                if (isMounted) {
                    setError("Underlying gateway server unavailable. Ensure FastAPI is running on port 8000.");
                    setLoading(false);
                }
            }
        }

        fetchInitialData();

        // Connect real-time WebSocket connection ticks
        try {
            const wsUrl = `ws://localhost:8000/api/derivatives/stream/${symbol}/${expiry}`;
            ws = new WebSocket(wsUrl);

            ws.onmessage = (event) => {
                try {
                    const freshData = JSON.parse(event.data);
                    if (isMounted) {
                        setSnapshot(freshData);
                    }
                } catch (e) {
                    // Fail silently for non-json tick frames
                }
            };

            ws.onerror = (err) => {
                console.warn("Derivatives WebSocket connection logged failure: ", err);
            };
        } catch (e) {
            console.error("WebSocket setup exception: ", e);
        }

        return () => {
            isMounted = false;
            if (ws) {
                ws.close();
            }
        };
    }, [symbol, expiry]);

    return (
        <div className="flex flex-col h-full bg-[#09090b] text-zinc-200">
            {/* Top Workspace Header */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center p-6 border-b border-zinc-800 bg-[#0d0d10] gap-4">
                <div>
                    <div className="flex items-center space-x-2">
                        <Database className="h-5 w-5 text-indigo-400" />
                        <h1 className="text-lg font-bold text-zinc-100 font-mono tracking-tight uppercase">
                            Derivatives Intelligence Workspace
                        </h1>
                    </div>
                    <p className="text-xs text-zinc-500 mt-1 font-mono">
                        Real-time Option Greeks pricing solvers, open interest analysis & delta exposures.
                    </p>
                </div>

                {/* Selectors controls */}
                <div className="flex flex-wrap gap-3">
                    <div className="flex items-center bg-zinc-900 border border-zinc-800 rounded-lg px-2 py-1">
                        <Search className="h-3.5 w-3.5 text-zinc-500 mr-2" />
                        <select
                            value={symbol}
                            onChange={(e) => setSymbol(e.target.value)}
                            className="bg-transparent border-none text-xs font-mono font-bold text-zinc-200 focus:outline-none pr-6"
                        >
                            {symbols.map(s => (
                                <option key={s} value={s}>{s}</option>
                            ))}
                        </select>
                    </div>

                    <div className="flex items-center bg-zinc-900 border border-zinc-800 rounded-lg px-2 py-1">
                        <Calendar className="h-3.5 w-3.5 text-zinc-500 mr-2" />
                        <select
                            value={expiry}
                            onChange={(e) => setExpiry(e.target.value)}
                            className="bg-transparent border-none text-xs font-mono font-bold text-zinc-200 focus:outline-none pr-6"
                        >
                            {expiries.map(exp => (
                                <option key={exp} value={exp}>{exp}</option>
                            ))}
                        </select>
                    </div>
                </div>
            </div>

            {/* Main Content Workspace Layout */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
                {loading ? (
                    <div className="flex flex-col items-center justify-center py-20">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-500"></div>
                        <span className="text-xs font-mono text-zinc-500 mt-4">Solving black-scholes matrices...</span>
                    </div>
                ) : error || !snapshot ? (
                    <div className="flex flex-col items-center justify-center py-16 border border-zinc-800 border-dashed rounded-xl bg-zinc-950/20 text-center max-w-lg mx-auto">
                        <Database className="h-10 w-10 text-rose-500/80 mb-3" />
                        <span className="text-sm font-bold text-zinc-300">FastAPI Connection Offline</span>
                        <p className="text-xs text-zinc-500 mt-2 px-6">
                            {error || "Derivatives analytical snapshots could not be fetched. Check backend status."}
                        </p>
                        <button
                            onClick={() => window.location.reload()}
                            className="mt-5 text-xs bg-indigo-600 hover:bg-indigo-700 text-white font-mono px-4 py-2 rounded-lg font-bold transition-all"
                        >
                            Retry Workspace Connection
                        </button>
                    </div>
                ) : (
                    <>
                        {/* Analytics summary dashboard layer */}
                        <DerivativesAnalyticsDashboard snapshot={snapshot} />

                        {/* Side-by-Side Option Chain grid */}
                        <div className="mt-4">
                            <div className="flex items-center space-x-2 mb-3">
                                <Sparkles className="h-4 w-4 text-indigo-400" />
                                <h2 className="text-xs font-bold text-zinc-300 font-mono uppercase tracking-wider">
                                    Interactive Call-Put Strike Matrix
                                </h2>
                            </div>
                            <OptionChainGrid
                                optionChain={snapshot.option_chain}
                                spotPrice={snapshot.spot_price}
                                atmStrike={snapshot.atm_strike}
                                selectedGreek={selectedGreek}
                                onGreekChange={(g) => setSelectedGreek(g)}
                            />
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}
