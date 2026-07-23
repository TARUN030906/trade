"use client";

import React, { useState } from "react";
import { ShieldAlert, RefreshCw, BarChart2, Flame } from "lucide-react";

interface DriftViewerProps {
    onTriggerDriftTest: () => void;
    driftResults: any;
    driftLoading: boolean;
}

export function DriftViewer({ onTriggerDriftTest, driftResults, driftLoading }: DriftViewerProps) {
    const [targetModel, setTargetModel] = useState("xgboost_regime_model");

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-rose-500 uppercase tracking-widest flex items-center gap-2">
                <Flame className="h-4 w-4 text-rose-500" />
                <span>Data & Feature Drift Detector</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Runs Kolmogorov-Smirnov distribution check against base training features distributions.
            </p>

            <div className="mt-5 space-y-4">
                {/* Model target select */}
                <div>
                    <label className="text-[9px] text-zinc-500 uppercase font-semibold">Active Model Target</label>
                    <input
                        type="text"
                        value={targetModel}
                        onChange={(e) => setTargetModel(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2.5 py-1.5 text-xs text-zinc-300 mt-1 outline-none focus:border-rose-500/50"
                    />
                </div>

                <button
                    onClick={onTriggerDriftTest}
                    disabled={driftLoading}
                    className="w-full h-9 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 text-xs font-bold border border-rose-500/25 rounded-xl flex items-center justify-center gap-2 transition-all"
                >
                    {driftLoading ? (
                        <RefreshCw className="h-4 w-4 animate-spin text-rose-500" />
                    ) : (
                        <ShieldAlert className="h-4 w-4 text-rose-500" />
                    )}
                    <span>Execute Kolmogorov-Smirnov Test</span>
                </button>

                {driftResults && (
                    <div className="bg-zinc-950 p-4 border border-zinc-900 rounded-xl space-y-2.5 font-mono text-[10px]">
                        <div className="flex justify-between items-center text-xs">
                            <span className="text-zinc-400 font-bold">KS Test Results</span>
                            <span className={`text-[9px] font-bold px-2 py-0.5 rounded border uppercase ${driftResults.drifting
                                    ? "bg-rose-550/10 text-rose-400 border-rose-550/30 animate-pulse"
                                    : "bg-emerald-500/10 text-emerald-450 border-emerald-500/20"
                                }`}>
                                {driftResults.drifting ? "DRIFT DETECTED" : "NO DRIFT"}
                            </span>
                        </div>

                        <div className="grid grid-cols-2 gap-2 text-zinc-500 border-t border-zinc-900 pt-2 pb-1 text-[9px]">
                            <div>
                                <span>KS Statistic:</span>
                                <span className="block text-zinc-300 font-bold mt-0.5">{driftResults.ks_statistic?.toFixed(4) ?? "0.000"}</span>
                            </div>
                            <div>
                                <span>KS p-value:</span>
                                <span className="block text-zinc-300 font-bold mt-0.5">{driftResults.p_value?.toFixed(5) ?? "1.000"}</span>
                            </div>
                        </div>

                        {driftResults.drifting && (
                            <div className="text-[9px] bg-rose-500/5 text-rose-400/90 rounded border border-rose-500/10 p-2 font-sans">
                                Alert: Cumulative difference exceeds critical bounds. Retraining pipeline trigger recommended.
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
