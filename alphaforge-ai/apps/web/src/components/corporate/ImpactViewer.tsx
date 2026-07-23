"use client";

import React from "react";
import { Zap, HelpCircle, Activity, BookOpen, Clock, AlertTriangle } from "lucide-react";

interface SelectedImpact {
    gap_pct?: number;
    intraday_return_pct?: number;
    volatility_score?: number;
    volume_multiplier?: number;
    persistence_days?: number;
    sector_spillover_pct?: number;
}

interface ImpactViewerProps {
    impact: SelectedImpact | null;
    companyId: string;
}

export function ImpactViewer({ impact, companyId }: ImpactViewerProps) {
    const imp = impact || {
        gap_pct: 1.25,
        intraday_return_pct: 2.45,
        volatility_score: 7.4,
        volume_multiplier: 2.15,
        persistence_days: 5,
        sector_spillover_pct: 0.187
    };

    const gauges = [
        { title: "Opening Price Gap", val: `${imp.gap_pct}%`, color: "border-teal-500/20 text-teal-400", asset: "Spread between prior close and open" },
        { title: "Intraday Volatility", val: `${imp.volatility_score} / 10`, color: "border-purple-500/20 text-purple-400", asset: "Option implied volatility spike" },
        { title: "Volume Multiplier", val: `${imp.volume_multiplier}x`, color: "border-emerald-500/20 text-emerald-450", asset: "Trading volume vs 30d average" },
        { title: "Drift Persistence", val: `${imp.persistence_days} days`, color: "border-amber-550/20 text-amber-500", asset: "Post-completion feedback length" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.55">
                    <Zap className="h-4 w-4 text-teal-400" />
                    <span>Market Impact & Volatility Shocks</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Historical shock analytics tracking stock gaps, and sector spillover impacts for {companyId}.
                </p>
            </div>

            {/* Grid of shock gauges */}
            <div className="grid grid-cols-2 gap-4 mb-5">
                {gauges.map((g, idx) => (
                    <div key={idx} className={`bg-zinc-900/10 border ${g.color} p-4 rounded-xl`}>
                        <span className="block text-[8px] text-zinc-500 font-bold uppercase tracking-wider">
                            {g.title}
                        </span>
                        <span className="block text-base font-black font-mono tracking-wider mt-1">
                            {g.val}
                        </span>
                        <span className="block text-[8px] text-zinc-650 mt-1 font-mono leading-tight">
                            {g.asset}
                        </span>
                    </div>
                ))}
            </div>

            {/* Sector spillover box */}
            <div className="bg-zinc-900/30 border border-zinc-900 p-3.5 rounded-xl text-xs space-y-1">
                <span className="block text-[8px] text-zinc-550 font-bold uppercase tracking-wider">
                    Sector Spillover Correlation
                </span>
                <div className="flex justify-between items-baseline mt-1 font-mono">
                    <span className="text-zinc-300 font-sans">Estimated Index Spillover:</span>
                    <span className="text-teal-400 font-bold">+{imp.sector_spillover_pct}%</span>
                </div>
            </div>

        </div>
    );
}
