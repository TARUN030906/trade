"use client";

import React, { useState, useEffect } from "react";
import { TrendingUp, Award, DollarSign, PieChart, Activity } from "lucide-react";

interface EarningsDashboardProps {
    companyId: string;
}

export function EarningsDashboard({ companyId }: EarningsDashboardProps) {
    const [data, setData] = useState<{
        company_id: string;
        beat_rate: number;
        history: any[];
    } | null>(null);

    const [loading, setLoading] = useState(false);

    useEffect(() => {
        fetchEarnings();
    }, [companyId]);

    const fetchEarnings = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/corporate/earnings?company_id=${companyId}`);
            if (res.ok) {
                const result = await res.json();
                setData(result);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    if (loading || !data) {
        return (
            <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md flex items-center justify-center h-48">
                <span className="text-zinc-550 text-xs font-mono">Fetching earnings estimates...</span>
            </div>
        );
    }

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Head */}
            <div className="flex justify-between items-center border-b border-zinc-900 pb-4 mb-4">
                <div>
                    <h3 className="text-xs font-bold text-emerald-405 uppercase tracking-widest flex items-center gap-1.5 text-emerald-450">
                        <Award className="h-4 w-4" />
                        <span>Earnings Analytics & Surprise Ratings</span>
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Analyzing EPS, Revenue indicators, and surprise magnitudes for ticker <span className="font-mono text-zinc-350">{companyId}</span>.
                    </p>
                </div>

                {/* Global Beat rate percentage gauge */}
                <div className="bg-emerald-500/10 text-emerald-400 border border-emerald-505/20 px-3 py-1.5 rounded-xl text-center shrink-0">
                    <span className="block text-[8px] uppercase font-bold text-zinc-400">Historical Beat Rate</span>
                    <span className="block text-sm font-black font-mono mt-0.5">{(data.beat_rate * 100).toFixed(0)}%</span>
                </div>
            </div>

            {/* Grid of quarters surprise detail list */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {data.history.map((h, idx) => {
                    const epsSurprise = h.eps_surprise_pct ?? 0.0;
                    const revSurprise = h.revenue_surprise_pct ?? 0.0;

                    return (
                        <div key={idx} className="bg-zinc-900/30 border border-zinc-900 bg-zinc-950/50 p-4 rounded-xl space-y-3">
                            <div className="flex justify-between items-center text-xs">
                                <span className="font-bold text-zinc-200">{h.quarter || `Period #${idx + 1}`}</span>
                                <span className={`text-[8.5px] font-mono px-1 rounded ${epsSurprise > 0 ? "bg-emerald-500/10 text-emerald-400" : "bg-rose-500/10 text-rose-455"
                                    }`}>
                                    {epsSurprise > 0 ? "BEAT" : "MISS"}
                                </span>
                            </div>

                            <div className="space-y-2 text-[11px] font-mono">
                                {/* EPS Surprise */}
                                <div className="flex justify-between">
                                    <span className="text-zinc-550 font-sans">EPS Surprise:</span>
                                    <span className={epsSurprise > 0 ? "text-emerald-450" : "text-rose-455"}>
                                        {epsSurprise > 0 ? `+${epsSurprise}%` : `${epsSurprise}%`}
                                    </span>
                                </div>

                                {/* Rev surprise */}
                                <div className="flex justify-between">
                                    <span className="text-zinc-550 font-sans">Revenue Surprise:</span>
                                    <span className={revSurprise > 0 ? "text-emerald-450" : "text-rose-455"}>
                                        {revSurprise > 0 ? `+${revSurprise}%` : `${revSurprise}%`}
                                    </span>
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
