"use client";

import React from "react";
import { Sparkles, BarChart3, HelpCircle } from "lucide-react";

interface ExplainabilityViewerProps {
    prediction: any;
}

export function ExplainabilityViewer({ prediction }: ExplainabilityViewerProps) {
    if (!prediction) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-500 text-center text-xs flex items-center justify-center h-48">
                Run prediction to calculate SHAP local explanations.
            </div>
        );
    }

    // Load contributing features list
    // Schema: top_contributing_features is a list of {feature: str, importance: float, influence: "positive"/"negative"}
    const features = prediction.top_contributing_features ?? [];

    // Find max value to calibrate horizontal bar percentages
    const maxVal = features.reduce((acc: number, f: any) => Math.max(acc, f.importance), 0.01);

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex justify-between items-center">
                <h3 className="text-xs font-bold text-purple-400 uppercase tracking-widest flex items-center gap-2">
                    <Sparkles className="h-4 w-4" />
                    <span>Local Explainability (SHAP Weights)</span>
                </h3>
                <span className="text-[9px] uppercase font-bold px-2 py-0.5 rounded-full bg-zinc-900 text-zinc-400 border border-zinc-800 flex items-center gap-1">
                    Quality: {(prediction.data_quality_score * 100).toFixed(0)}%
                </span>
            </div>
            <p className="text-[10px] text-zinc-500 mt-1">
                Local feature impact metrics shifting target prediction value boundary.
            </p>

            {/* Horizontal Bar list */}
            <div className="mt-6 space-y-4">
                {features.length === 0 ? (
                    <div className="text-center py-4 text-xs text-zinc-600">
                        No explainability SHAP data returned from inference evaluation.
                    </div>
                ) : (
                    features.map((f: any, idx: number) => {
                        const pct = Math.min((f.importance / maxVal) * 100, 100);

                        // Check drift direction (positive impact/negative impact)
                        const isPos = f.influence === "positive" || f.influence === undefined;

                        return (
                            <div key={idx} className="space-y-1">
                                <div className="flex justify-between text-[11px] font-mono text-zinc-400">
                                    <span className="font-semibold text-zinc-300">{f.feature}</span>
                                    <span className={isPos ? "text-emerald-400" : "text-rose-400"}>
                                        {isPos ? "+" : "-"}{f.importance.toFixed(4)}
                                    </span>
                                </div>
                                <div className="h-2 w-full bg-zinc-900 rounded-full overflow-hidden">
                                    <div
                                        style={{ width: `${pct}%` }}
                                        className={`h-full rounded-full ${isPos ? "bg-emerald-500/70" : "bg-rose-500/70"}`}
                                    />
                                </div>
                            </div>
                        );
                    })
                )}
            </div>

            <div className="mt-5 border-t border-zinc-900 pt-4 flex gap-4 text-[9px] text-zinc-500 font-mono">
                <div className="flex items-center gap-1.5">
                    <span className="h-2 w-2 rounded-full bg-emerald-500/70" />
                    <span>Positive Shift (Bullish target push)</span>
                </div>
                <div className="flex items-center gap-1.5">
                    <span className="h-2 w-2 rounded-full bg-rose-500/70" />
                    <span>Negative Shift (Bearish target push)</span>
                </div>
            </div>
        </div>
    );
}
