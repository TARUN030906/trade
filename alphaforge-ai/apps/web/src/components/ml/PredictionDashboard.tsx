"use client";

import React from "react";
import { TrendingUp, TrendingDown, Target, ShieldAlert, Cpu } from "lucide-react";

interface PredictionDashboardProps {
    prediction: any;
    loading: boolean;
}

export function PredictionDashboard({ prediction, loading }: PredictionDashboardProps) {
    if (loading) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md h-48 flex items-center justify-center">
                <div className="flex flex-col items-center gap-3">
                    <div className="h-6 w-6 animate-spin rounded-full border-2 border-purple-500 border-t-transparent" />
                    <span className="text-xs text-zinc-500">Evaluating feature engineering & model outputs...</span>
                </div>
            </div>
        );
    }

    if (!prediction) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-400 text-center text-xs h-48 flex items-center justify-center">
                No predictions evaluated. Submit price vectors to trigger real-time ML inference.
            </div>
        );
    }

    const isUp = prediction.prediction_value > 0 || (prediction.probability && prediction.probability >= 0.5);
    const probPercentage = prediction.probability ? (prediction.probability * 100).toFixed(1) : null;
    const confPercentage = (prediction.confidence_score * 100).toFixed(1);
    const quality = (prediction.data_quality_score * 100).toFixed(0);

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md flex flex-col justify-between">
            <div>
                <div className="flex justify-between items-center">
                    <h3 className="text-xs font-bold text-purple-400 uppercase tracking-widest flex items-center gap-2">
                        <Cpu className="h-4 w-4" />
                        <span>Model Evaluator Live Snapshot</span>
                    </h3>
                    <span className="text-[10px] text-zinc-500 font-mono bg-zinc-900 border border-zinc-800 px-2 py-0.5 rounded">
                        ID: {prediction.id?.slice(0, 8)}
                    </span>
                </div>

                <div className="mt-6 flex items-start gap-4">
                    <div className={`p-4 rounded-xl border ${isUp
                            ? "bg-emerald-500/5 text-emerald-400 border-emerald-500/10"
                            : "bg-rose-500/5 text-rose-400 border-rose-500/10"
                        }`}>
                        {isUp ? <TrendingUp className="h-8 w-8 animate-bounce" /> : <TrendingDown className="h-8 w-8 animate-bounce" />}
                    </div>
                    <div>
                        <div className="text-[10px] text-zinc-500 uppercase font-semibold">Direction Target forecast</div>
                        <div className="text-xl font-black tracking-tight text-zinc-200 mt-1 flex items-center gap-1.5">
                            <span>{isUp ? "BULLISH (UPWARD)" : "BEARISH (DOWNWARD)"}</span>
                            <span className="text-xs font-normal text-zinc-400">({prediction.prediction_horizon})</span>
                        </div>
                        <p className="text-[11px] text-zinc-500 mt-1.5 font-mono">
                            Model: {prediction.model_id} ({prediction.model_version})
                        </p>
                    </div>
                </div>
            </div>

            <div className="mt-8 grid grid-cols-3 gap-2 border-t border-zinc-900 pt-5">
                <div>
                    <div className="text-[9px] text-zinc-500 uppercase font-semibold">Direction Probability</div>
                    <div className="text-sm font-bold text-zinc-300 font-mono mt-1">
                        {probPercentage ? `${probPercentage}%` : "Continuous Reg"}
                    </div>
                </div>
                <div>
                    <div className="text-[9px] text-zinc-500 uppercase font-semibold">Confidence Score</div>
                    <div className="text-sm font-bold text-purple-400 font-mono mt-1">
                        {confPercentage}%
                    </div>
                </div>
                <div>
                    <div className="text-[9px] text-zinc-500 uppercase font-semibold">Feature Set</div>
                    <div className="text-sm font-bold text-zinc-300 font-mono mt-1 text-right">
                        Ver {prediction.feature_set_version}
                    </div>
                </div>
            </div>
        </div>
    );
}
