"use client";

import React from "react";
import { Activity, AlertTriangle, TrendingUp, TrendingDown, Percent, Zap, ShieldCheck } from "lucide-react";
import { DerivativesSnapshot } from "../../types/derivatives";

export interface DerivativesAnalyticsDashboardProps {
    snapshot: DerivativesSnapshot;
}

export function DerivativesAnalyticsDashboard({ snapshot }: DerivativesAnalyticsDashboardProps) {
    const spot = snapshot.spot_price;
    const maxPain = snapshot.max_pain_strike;
    const pcr = snapshot.pcr_ratio;

    // Evaluate PCR sentiment
    let pcrStatus = "Neutral";
    let pcrColor = "text-yellow-400";
    if (pcr > 1.1) {
        pcrStatus = "Bullish (Put Heavy)";
        pcrColor = "text-emerald-400";
    } else if (pcr < 0.8) {
        pcrStatus = "Bearish (Call Heavy)";
        pcrColor = "text-rose-400";
    }

    const maxPainDiff = ((maxPain - spot) / spot) * 100;

    const formatNumber = (num: number, digits = 2) => {
        return num.toLocaleString(undefined, { minimumFractionDigits: digits, maximumFractionDigits: digits });
    };

    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">

            {/* Put/Call Ratio (PCR) Card */}
            <div className="bg-[#121215] border border-zinc-800 rounded-xl p-5 flex flex-col justify-between">
                <div className="flex justify-between items-start">
                    <div>
                        <span className="text-zinc-500 text-[10px] font-mono uppercase tracking-wider">Put/Call Ratio (PCR)</span>
                        <div className="text-2xl font-bold font-sans text-zinc-150 mt-1">{pcr.toFixed(2)}</div>
                    </div>
                    <div className="bg-indigo-950/40 p-2 rounded-lg border border-indigo-900/30 text-indigo-400">
                        <Activity className="h-4 w-4" />
                    </div>
                </div>
                <div className="mt-4 flex items-center space-x-1.5 text-xs">
                    {pcr > 1.1 ? (
                        <TrendingUp className="h-4 w-4 text-emerald-400" />
                    ) : pcr < 0.8 ? (
                        <TrendingDown className="h-4 w-4 text-rose-400" />
                    ) : (
                        <Percent className="h-4 w-4 text-yellow-400" />
                    )}
                    <span className="text-zinc-400">Market Bias:</span>
                    <span className={`font-bold ${pcrColor}`}>{pcrStatus}</span>
                </div>
            </div>

            {/* Max Pain Card */}
            <div className="bg-[#121215] border border-zinc-800 rounded-xl p-5 flex flex-col justify-between">
                <div className="flex justify-between items-start">
                    <div>
                        <span className="text-zinc-500 text-[10px] font-mono uppercase tracking-wider">Max Pain Price</span>
                        <div className="text-2xl font-bold font-sans text-zinc-150 mt-1">${formatNumber(maxPain, 0)}</div>
                    </div>
                    <div className="bg-rose-950/40 p-2 rounded-lg border border-rose-900/30 text-rose-400">
                        <Zap className="h-4 w-4" />
                    </div>
                </div>
                <div className="mt-4 text-xs text-zinc-400">
                    Distance from Spot:{" "}
                    <span className={`font-bold ${maxPainDiff >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                        {maxPainDiff >= 0 ? "+" : ""}
                        {maxPainDiff.toFixed(2)}%
                    </span>
                </div>
            </div>

            {/* Confidence & Flows Card */}
            <div className="bg-[#121215] border border-zinc-800 rounded-xl p-5 flex flex-col justify-between">
                <div className="flex justify-between items-start">
                    <div>
                        <span className="text-zinc-500 text-[10px] font-mono uppercase tracking-wider">System Confidence</span>
                        <div className="text-2xl font-bold font-sans text-zinc-150 mt-1">{(snapshot.confidence_score * 100).toFixed(0)}%</div>
                    </div>
                    <div className="bg-emerald-950/40 p-2 rounded-lg border border-emerald-900/30 text-emerald-400">
                        <ShieldCheck className="h-4 w-4" />
                    </div>
                </div>
                <div className="mt-4 flex justify-between items-center text-xs">
                    <div className="text-zinc-400">
                        Data Quality:{" "}
                        <span className="text-zinc-100 font-bold font-mono">{(snapshot.data_quality * 100).toFixed(0)}%</span>
                    </div>
                    <div className="text-zinc-400">
                        Coverage:{" "}
                        <span className="text-zinc-100 font-bold font-mono">{(snapshot.coverage * 100).toFixed(0)}%</span>
                    </div>
                </div>
            </div>

            {/* Row 2: Flow concentrations & alerts */}
            <div className="md:col-span-3 grid grid-cols-1 md:grid-cols-2 gap-6 mt-2">

                {/* Volume Concentrations Panel */}
                <div className="bg-[#121215] border border-zinc-800 rounded-xl p-5">
                    <h3 className="text-xs font-bold text-zinc-200 font-mono uppercase tracking-wider mb-4 border-b border-zinc-800 pb-2">
                        Option Volume Concentrations
                    </h3>
                    <div className="space-y-4">
                        <div>
                            <div className="flex justify-between text-xs text-zinc-400 mb-1">
                                <span>Top 3 Strike Concentration</span>
                                <span className="text-zinc-100 font-bold">{(snapshot.flow_summary.volume_concentration * 100).toFixed(1)}%</span>
                            </div>
                            <div className="w-full bg-zinc-900 h-1.5 rounded-full overflow-hidden">
                                <div
                                    className="bg-indigo-500 h-full"
                                    style={{ width: `${snapshot.flow_summary.volume_concentration * 100}%` }}
                                />
                            </div>
                        </div>
                        <div>
                            <div className="flex justify-between text-xs text-zinc-400 mb-1">
                                <span>Large Sweep Block Trades</span>
                                <span className="text-zinc-100 font-bold">
                                    {(snapshot.flow_summary.large_trade_volume).toLocaleString()} contracts
                                </span>
                            </div>
                            <p className="text-[10px] text-zinc-500 font-mono">
                                Accumulation of block trades exceeding 10,000 contracts per single execution.
                            </p>
                        </div>
                    </div>
                </div>

                {/* Unusual Flow Activity Alerts Panel */}
                <div className="bg-[#121215] border border-zinc-800 rounded-xl p-5">
                    <div className="flex justify-between items-center mb-4 border-b border-zinc-800 pb-2">
                        <h3 className="text-xs font-bold text-zinc-200 font-mono uppercase tracking-wider">
                            Unusual Option Flows
                        </h3>
                        {snapshot.flow_summary.unusual_activity_count > 0 && (
                            <span className="bg-rose-950/40 text-rose-450 border border-rose-900/30 text-[9px] px-1.5 py-0.5 rounded font-mono font-bold">
                                {snapshot.flow_summary.unusual_activity_count} ALERTS ACTIVE
                            </span>
                        )}
                    </div>
                    {snapshot.flow_summary.unusual_activity_count > 0 ? (
                        <div className="space-y-2">
                            <div className="flex items-start space-x-2 bg-rose-950/10 border border-rose-900/20 rounded-lg p-2.5">
                                <AlertTriangle className="h-4 w-4 text-rose-450 mt-0.5 shrink-0" />
                                <div>
                                    <h4 className="text-xs font-bold text-rose-200">Volume &gt; 2.0x Open Interest</h4>
                                    <p className="text-[10px] text-zinc-400 mt-0.5 leading-relaxed font-mono">
                                        Significant buying pressure detected in out-of-the-money strike options. Speculative options positioning expansion.
                                    </p>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="flex flex-col items-center justify-center py-6 text-zinc-500 text-xs">
                            <span>No unusual flow anomalies detected in the current session.</span>
                        </div>
                    )}
                </div>

            </div>

        </div>
    );
}
