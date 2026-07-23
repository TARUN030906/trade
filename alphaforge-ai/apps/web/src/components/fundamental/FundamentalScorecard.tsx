"use client";

import React from "react";
import { ShieldCheck, Heart, AlertTriangle, Sparkles, TrendingUp, CheckCircle, ShieldAlert } from "lucide-react";

interface FundamentalScorecardProps {
    scores: {
        health_score: number;
        valuation_score: number;
        growth_score: number;
        quality_score: number;
        altman_z_score: number;
        piotroski_f_score: number;
        overall_rating: number;
    };
}

export function FundamentalScorecard({ scores }: FundamentalScorecardProps) {
    const data = scores || {
        health_score: 78,
        valuation_score: 85,
        growth_score: 80,
        quality_score: 92,
        altman_z_score: 3.42,
        piotroski_f_score: 8,
        overall_rating: 4.2
    };

    const getZScoreZone = (z: number) => {
        if (z > 2.99) return { zone: "Safe Zone", color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20", icon: CheckCircle };
        if (z > 1.81) return { zone: "Grey Zone", color: "text-amber-500 bg-amber-500/10 border-amber-500/50", icon: AlertTriangle };
        return { zone: "Distress Zone", color: "text-rose-500 bg-rose-500/10 border-rose-500/50", icon: ShieldAlert };
    };

    const zDetails = getZScoreZone(data.altman_z_score);
    const ZIcon = zDetails.icon;

    const scoreDetails = [
        { title: "Financial Health", value: data.health_score, color: "text-emerald-400" },
        { title: "Valuation Score", value: data.valuation_score, color: "text-teal-400" },
        { title: "Growth Score", value: data.growth_score, color: "text-purple-400" },
        { title: "Quality Score", value: data.quality_score, color: "text-cyan-400" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex justify-between items-center sm:flex-row flex-col gap-4 border-b border-zinc-996 border-zinc-900 pb-4 mb-4">
                <div>
                    <h3 className="text-xs font-bold text-amber-550 text-amber-500 uppercase tracking-widest flex items-center gap-2">
                        <Sparkles className="h-4 w-4 text-amber-500 animate-pulse" />
                        <span>Fundamental Rating Scorecard</span>
                    </h3>
                    <p className="text-[10px] text-zinc-500 mt-1">
                        Aggregated valuation models, solvency risks, and efficiency matrices ratings.
                    </p>
                </div>

                {/* Overall star rating badge */}
                <div className="bg-zinc-900/50 border border-zinc-900 px-4 py-2.5 rounded-xl text-center shrink-0 flex items-center gap-2">
                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase">Overall Stars</span>
                        <span className="text-lg font-mono font-black text-amber-400 tracking-wider">
                            {data.overall_rating} / 5.0
                        </span>
                    </div>
                </div>
            </div>

            {/* Ranks grid */}
            <div className="grid grid-cols-2 gap-4">
                {scoreDetails.map((score, idx) => (
                    <div key={idx} className="bg-zinc-900/10 border border-zinc-900 p-3.5 rounded-xl">
                        <span className="text-[9px] uppercase font-bold text-zinc-505 tracking-wide block">
                            {score.title}
                        </span>
                        <div className="flex items-baseline gap-1.5 mt-2">
                            <span className={`text-base font-bold font-mono ${score.color}`}>
                                {score.value}
                            </span>
                            <span className="text-[9px] text-zinc-650">/ 100</span>
                        </div>
                    </div>
                ))}
            </div>

            {/* Altman Z & Piotroski Specific indicators */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4 pt-4 border-t border-zinc-900/50">
                {/* Altman Z-Score block */}
                <div className="bg-zinc-900/10 border border-zinc-900 p-4 rounded-xl flex items-center justify-between gap-4">
                    <div>
                        <span className="block text-[8px] text-zinc-500 font-bold uppercase">Altman Z-Score</span>
                        <span className="text-sm font-mono font-bold text-zinc-200 mt-1 block">
                            {data.altman_z_score.toFixed(3)}
                        </span>
                    </div>
                    <span className={`text-[8px] font-black uppercase px-2.5 py-1 rounded border flex items-center gap-1.5 ${zDetails.color}`}>
                        <ZIcon className="h-3 w-3 shrink-0" />
                        <span>{zDetails.zone}</span>
                    </span>
                </div>

                {/* Piotroski F-score block */}
                <div className="bg-zinc-900/10 border border-zinc-900 p-4 rounded-xl flex items-center justify-between gap-4">
                    <div>
                        <span className="block text-[8px] text-zinc-500 font-bold uppercase">Piotroski F-Score</span>
                        <span className="text-sm font-mono font-bold text-zinc-200 mt-1 block">
                            {data.piotroski_f_score} / 9
                        </span>
                    </div>
                    <span className={`text-[8px] font-black uppercase px-2.5 py-1 rounded border flex items-center gap-1.5 ${data.piotroski_f_score >= 7
                            ? "bg-emerald-500/10 text-emerald-450 border-emerald-500/20"
                            : data.piotroski_f_score >= 4
                                ? "bg-amber-500/10 text-amber-450 border-amber-500/50"
                                : "bg-rose-500/10 text-rose-455 border-rose-500/50"
                        }`}>
                        <ShieldCheck className="h-3 w-3 shrink-0" />
                        <span>
                            {data.piotroski_f_score >= 7 ? "STRONG Value" : data.piotroski_f_score >= 4 ? "MODERATE" : "WEAK Health"}
                        </span>
                    </span>
                </div>
            </div>
        </div>
    );
}
