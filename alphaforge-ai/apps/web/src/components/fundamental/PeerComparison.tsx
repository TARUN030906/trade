"use client";

import React from "react";
import { Scale, ChevronUp, ChevronDown, Percent } from "lucide-react";

interface PeerComparisonProps {
    comparison: {
        pe_percentile: number;
        sector_average_pe: number;
        outperforming_peers_count: number;
    };
}

export function PeerComparison({ comparison }: PeerComparisonProps) {
    const data = comparison || {
        pe_percentile: 0.42,
        sector_average_pe: 24.5,
        outperforming_peers_count: 2
    };

    const peersMock = [
        { name: "Apex Technologies", ticker: "APEX", pe: 28.4, roe: "18.2%", debtEq: 0.12, status: "up" },
        { name: "Zenith Software", ticker: "ZENITH", pe: 22.1, roe: "14.5%", debtEq: 0.35, status: "down" },
        { name: "Matrix Digit", ticker: "MATRIX", pe: 18.5, roe: "12.8%", debtEq: 0.65, status: "down" },
        { name: "AlphaForge (Selected)", ticker: "ALPHA", pe: 15.0, roe: "20.0%", debtEq: 0.62, status: "up", isOwn: true }
    ];

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-teal-405 text-emerald-450 uppercase tracking-widest flex items-center gap-2">
                <Scale className="h-4 w-4 text-emerald-400" />
                <span>Competitor Relative Analysis</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Evaluates stock multipliers against sector averages and comparable public peers.
            </p>

            {/* Benchmark stats */}
            <div className="grid grid-cols-3 gap-3 mt-4 text-[10px] font-mono">
                <div className="bg-zinc-900/10 border border-zinc-900 p-2.5 rounded-lg">
                    <span className="block text-[8px] text-zinc-600 font-sans uppercase">PE Percentile</span>
                    <span className="text-zinc-300 font-bold block mt-1">{(data.pe_percentile * 100).toFixed(0)}th</span>
                </div>
                <div className="bg-zinc-900/10 border border-zinc-900 p-2.5 rounded-lg">
                    <span className="block text-[8px] text-zinc-600 font-sans uppercase">Sector PE Avg</span>
                    <span className="text-zinc-300 font-bold block mt-1">{data.sector_average_pe}x</span>
                </div>
                <div className="bg-zinc-900/10 border border-zinc-900 p-2.5 rounded-lg">
                    <span className="block text-[8px] text-zinc-600 font-sans uppercase">Beats Peers</span>
                    <span className="text-emerald-400 font-bold block mt-1">{data.outperforming_peers_count} co.</span>
                </div>
            </div>

            {/* Comparisons sheet */}
            <div className="mt-5 space-y-2 max-h-48 overflow-y-auto pr-1">
                {peersMock.map((peer, idx) => (
                    <div
                        key={idx}
                        className={`flex justify-between items-center px-3.5 py-2.5 rounded-xl border transition-all ${peer.isOwn
                                ? "bg-emerald-500/5 border-emerald-500/20"
                                : "bg-zinc-900/10 border-zinc-900/50 hover:border-zinc-800"
                            }`}
                    >
                        <div>
                            <div className="text-xs font-bold text-zinc-300 flex items-center gap-1.5">
                                <span>{peer.name}</span>
                                {peer.isOwn && (
                                    <span className="text-[8px] font-black bg-emerald-500/10 text-emerald-400 px-1 py-0.5 rounded border border-emerald-500/20">
                                        OWN
                                    </span>
                                )}
                            </div>
                            <div className="text-[9px] text-zinc-550 mt-0.5 font-mono">
                                Ticker: {peer.ticker} | Debt/Equity: {peer.debtEq}
                            </div>
                        </div>

                        <div className="text-right">
                            <div className="text-[10px] text-zinc-400 font-mono">P/E: {peer.pe}x</div>
                            <div className="text-[9px] text-zinc-500 font-mono mt-0.5 flex items-center justify-end gap-0.5">
                                <span>ROE: {peer.roe}</span>
                                {peer.status === "up" ? (
                                    <ChevronUp className="h-3 w-3 text-emerald-400" />
                                ) : (
                                    <ChevronDown className="h-3 w-3 text-rose-450 text-rose-500" />
                                )}
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
