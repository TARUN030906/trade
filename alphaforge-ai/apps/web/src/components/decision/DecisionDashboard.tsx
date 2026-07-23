"use client";

import React, { useState, useEffect } from "react";
import { authClient } from "../../lib/auth-client";
import {
    ShieldAlert,
    Brain,
    HelpCircle,
    TrendingUp,
    AlertCircle,
    Layers,
    Clock,
    ExternalLink,
    Target
} from "lucide-react";

interface DecisionDashboardProps {
    symbol: string;
    timeframe: string;
}

export function DecisionDashboard({ symbol, timeframe }: DecisionDashboardProps) {
    const [decision, setDecision] = useState<any>(null);
    const [evaluation, setEvaluation] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    async function loadData() {
        try {
            const [decRes, evalRes] = await Promise.all([
                authClient.get("/decision/latest", { params: { symbol, timeframe } }),
                authClient.get("/decision/evaluation")
            ]);
            setDecision(decRes.data);
            setEvaluation(evalRes.data);
        } catch (e) {
            console.error("Failed to load decision intelligence details", e);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 5000);
        return () => clearInterval(interval);
    }, [symbol, timeframe]);

    if (loading && !decision) {
        return (
            <div className="flex-1 flex items-center justify-center p-8 bg-[#09090b] text-zinc-400 text-xs">
                <Brain className="w-5 h-5 text-indigo-400 animate-pulse mr-2" />
                Aggregating intelligence evidence...
            </div>
        );
    }

    if (!decision) {
        return (
            <div className="flex-1 p-8 bg-[#09090b] text-zinc-500 text-center text-xs">
                No active decision reports generated. Start market replay or TA feeds to trigger evidence ingestion.
            </div>
        );
    }

    const confPercent = Math.round((decision.confidence?.overall_confidence || 0) * 100);
    const hasConflict = decision.conflicts?.contradicting_evidence?.length > 0;

    return (
        <div className="flex-1 flex flex-col bg-[#09090b] overflow-y-auto p-6 space-y-6 text-zinc-300">

            {/* Top Title Bar */}
            <div className="flex justify-between items-center border-b border-zinc-800 pb-4">
                <div>
                    <h2 className="text-lg font-bold text-zinc-100 flex items-center gap-2">
                        <Brain className="w-5 h-5 text-indigo-400" />
                        Evidence Intelligence Gateway
                    </h2>
                    <p className="text-xs text-zinc-400 mt-1">
                        Standardized multi-sensor decision scoring for <span className="text-indigo-400 font-semibold">{symbol} ({timeframe})</span>
                    </p>
                </div>

                {evaluation && (
                    <div className="flex gap-4 text-right">
                        <div className="bg-zinc-900 border border-zinc-800/80 px-3 py-1.5 rounded">
                            <span className="text-[10px] text-zinc-500 block uppercase font-medium">Decisions Logged</span>
                            <span className="text-sm font-bold text-zinc-200">{evaluation.total_decisions}</span>
                        </div>
                        <div className="bg-zinc-900 border border-zinc-800/80 px-3 py-1.5 rounded">
                            <span className="text-[10px] text-zinc-500 block uppercase font-medium">Consistency Index</span>
                            <span className="text-sm font-bold text-emerald-400">{evaluation.consistent_decisions_pct}%</span>
                        </div>
                        <div className="bg-zinc-900 border border-zinc-800/80 px-3 py-1.5 rounded">
                            <span className="text-[10px] text-zinc-500 block uppercase font-medium">Model Accuracy</span>
                            <span className="text-sm font-bold text-indigo-455 text-indigo-400">{evaluation.outcome_accuracy_pct}%</span>
                        </div>
                    </div>
                )}
            </div>

            {/* Main Grid Layout */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Left Dial: Confidence Gauge */}
                <div className="bg-zinc-950/80 border border-zinc-800 rounded-lg p-5 flex flex-col items-center justify-between text-center min-h-[300px]">
                    <div>
                        <span className="text-xs text-zinc-400 uppercase tracking-wide font-medium">Overall Confidence</span>
                        <h3 className="text-[11px] text-zinc-500 mt-1">Weighted validation strength indices</h3>
                    </div>

                    {/* Graphical Dial Ring */}
                    <div className="relative w-40 h-40 flex items-center justify-center mt-4">
                        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="#1f2937" strokeWidth="8" fill="transparent" />
                            <circle
                                cx="50"
                                cy="50"
                                r="40"
                                stroke="url(#indigoGrad)"
                                strokeWidth="8"
                                fill="transparent"
                                strokeDasharray="251.2"
                                strokeDashoffset={251.2 - (251.2 * confPercent) / 100}
                                strokeLinecap="round"
                                className="transition-all duration-500"
                            />
                            <defs>
                                <linearGradient id="indigoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                                    <stop offset="0%" stopColor="#818cf8" />
                                    <stop offset="100%" stopColor="#4f46e5" />
                                </linearGradient>
                            </defs>
                        </svg>
                        <div className="absolute flex flex-col items-center">
                            <span className="text-3xl font-extrabold text-zinc-100">{confPercent}%</span>
                            <span className="text-[10px] text-emerald-400 font-semibold tracking-wider uppercase mt-1">Stable Stance</span>
                        </div>
                    </div>

                    <div className="w-full grid grid-cols-2 gap-2 mt-4 pt-4 border-t border-zinc-900 text-xs">
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Agreement</span>
                            <span className="font-semibold text-zinc-200">{Math.round((decision.confidence?.agreement_score || 0) * 100)}%</span>
                        </div>
                        <div className="flex justify-between">
                            <span className="text-zinc-500">Completeness</span>
                            <span className="font-semibold text-zinc-200">{Math.round((decision.confidence?.data_completeness || 0) * 100)}%</span>
                        </div>
                    </div>
                </div>

                {/* Middle: Reasoning and Explainability Panel */}
                <div className="lg:col-span-2 bg-zinc-950/80 border border-zinc-800 rounded-lg p-5 flex flex-col justify-between">
                    <div className="space-y-4">
                        <div>
                            <span className="text-xs text-zinc-400 uppercase tracking-wide font-medium">Explainability Log</span>
                            <p className="text-sm font-semibold text-zinc-100 mt-2 italic leading-relaxed">
                                "{decision.explainability?.confidence_reason}"
                            </p>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                            <div className="space-y-2">
                                <span className="text-[11px] text-zinc-400 font-semibold block uppercase">Contributing Sensors</span>
                                <div className="flex flex-wrap gap-1.5">
                                    {decision.supporting_factors?.map((f: string) => (
                                        <span key={f} className="text-[10px] bg-indigo-950/40 border border-indigo-900/60 text-indigo-300 rounded px-2 py-0.5 font-medium">
                                            {f}
                                        </span>
                                    ))}
                                </div>
                            </div>
                            <div className="space-y-2">
                                <span className="text-[11px] text-zinc-400 font-semibold block uppercase">Disagreeing Sensors</span>
                                <div className="flex flex-wrap gap-1.5">
                                    {decision.conflicting_factors?.length === 0 ? (
                                        <span className="text-[10px] text-zinc-500 italic">None</span>
                                    ) : decision.conflicting_factors?.map((f: string) => (
                                        <span key={f} className="text-[10px] bg-red-950/40 border border-red-900/60 text-red-300 rounded px-2 py-0.5 font-medium">
                                            {f}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="mt-4 pt-4 border-t border-zinc-900 text-[11px] text-zinc-550 flex items-center gap-1">
                        <HelpCircle className="w-3.5 h-3.5" />
                        <span>Updates run incrementally when fresh OHLC or TA indicators arrive.</span>
                    </div>
                </div>
            </div>

            {/* Conflicts & Target pivots */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

                {/* Conflict Resolution Widget */}
                <div className="bg-zinc-950/80 border border-zinc-800 rounded-lg p-5">
                    <h4 className="text-xs font-bold text-zinc-400 uppercase tracking-wide flex items-center gap-1.5 border-b border-zinc-900 pb-2.5">
                        <ShieldAlert className="w-4 h-4 text-amber-500" />
                        Conflict Resolution Engine
                    </h4>

                    <p className="text-xs text-zinc-300 mt-3 leading-relaxed">
                        {decision.conflicts?.conflict_summary}
                    </p>

                    {hasConflict && (
                        <div className="bg-amber-950/20 border border-amber-900/30 rounded p-3 mt-4 text-xs text-amber-300 flex items-start gap-2">
                            <AlertCircle className="w-4 h-4 shrink-0 text-amber-500" />
                            <div>
                                <span className="font-semibold block">Opposing Directions Detected</span>
                                <span className="text-[10px] text-zinc-400 block mt-0.5">
                                    Technicals and news sentiment/moments show divergence. Weight factor: options walls.
                                </span>
                            </div>
                        </div>
                    )}
                </div>

                {/* Target Levels & Constraints */}
                <div className="bg-zinc-950/80 border border-zinc-800 rounded-lg p-5">
                    <h4 className="text-xs font-bold text-zinc-400 uppercase tracking-wide flex items-center gap-1.5 border-b border-zinc-900 pb-2.5">
                        <Target className="w-4 h-4 text-indigo-400" />
                        Active S/R Pivot Boundaries
                    </h4>

                    <div className="grid grid-cols-2 gap-4 mt-4">
                        <div className="bg-green-950/15 border border-green-900/20 rounded p-3 text-center">
                            <span className="text-[10px] text-zinc-500 block uppercase">Support pivot (S1)</span>
                            <span className="text-base font-bold text-green-400 mt-1 block">
                                ${decision.key_levels?.S1?.toLocaleString(undefined, { minimumFractionDigits: 2 }) || "0.00"}
                            </span>
                        </div>
                        <div className="bg-red-950/15 border border-red-900/20 rounded p-3 text-center">
                            <span className="text-[10px] text-zinc-500 block uppercase">Resistance pivot (R1)</span>
                            <span className="text-base font-bold text-red-500 mt-1 block">
                                ${decision.key_levels?.R1?.toLocaleString(undefined, { minimumFractionDigits: 2 }) || "0.00"}
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Bottom Timeline */}
            <div className="bg-zinc-950/80 border border-zinc-800 rounded-lg p-5">
                <h4 className="text-xs font-bold text-zinc-400 uppercase tracking-wide flex items-center gap-1.5 border-b border-zinc-900 pb-2.5">
                    <Clock className="w-4 h-4 text-zinc-400" />
                    Evidence Ingestion Timeline
                </h4>

                <div className="mt-4 space-y-3">
                    {decision.evidence_timeline?.length === 0 ? (
                        <p className="text-xs text-zinc-500 italic text-center py-4">No recent evidence signals ingested</p>
                    ) : (
                        decision.evidence_timeline.map((ev: any, idx: number) => (
                            <div key={idx} className="flex justify-between items-center bg-zinc-900/40 border border-zinc-900 p-2.5 rounded text-xs">
                                <div className="flex items-center gap-2">
                                    <span className="text-[10px] text-zinc-500 tracking-wider font-mono">
                                        {ev.time ? new Date(ev.time).toLocaleTimeString() : "--:--"}
                                    </span>
                                    <span className="bg-zinc-800 text-[10px] font-semibold text-zinc-300 px-1.5 py-0.5 rounded uppercase">
                                        {ev.source}
                                    </span>
                                    <span className="text-zinc-300 font-medium">{ev.type}</span>
                                </div>

                                <span className={`text-[10px] font-bold uppercase ${ev.direction === "BULLISH" ? 'text-emerald-400' : (ev.direction === "BEARISH" ? 'text-red-400' : 'text-zinc-400')
                                    }`}>
                                    {ev.direction}
                                </span>
                            </div>
                        ))
                    )}
                </div>
            </div>

        </div>
    );
}
