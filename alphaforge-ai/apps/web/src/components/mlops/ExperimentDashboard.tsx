"use client";

import React, { useState } from "react";
import { Sparkles, Brain, Cpu, Play, CheckCircle } from "lucide-react";

interface ExperimentDashboardProps {
    onRunHPO: (modelName: string) => void;
    hpoResults: any;
    hpoLoading: boolean;
}

export function ExperimentDashboard({ onRunHPO, hpoResults, hpoLoading }: ExperimentDashboardProps) {
    const [modelName, setModelName] = useState("xgboost_regime_model");
    const [trials, setTrials] = useState(5);

    const mockExperiments = [
        { id: "exp_nifty_v1", created: "2 hrs ago", dataset: "ds_nifty_2026", metrics: { loss: 0.0125, auc: 0.725 }, status: "Success" },
        { id: "exp_sensex_v4", created: "4 hrs ago", dataset: "ds_sensex_2026", metrics: { loss: 0.0184, auc: 0.692 }, status: "Success" },
        { id: "exp_forex_v2", created: "1 day ago", dataset: "ds_forex_2026", metrics: { loss: 0.0241, auc: 0.584 }, status: "Failed" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-805 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex justify-between items-center sm:flex-row flex-col gap-4">
                <div>
                    <h3 className="text-xs font-bold text-amber-500 uppercase tracking-widest flex items-center gap-2">
                        <Brain className="h-4 w-4" />
                        <span>Experiment Tracking & Auto-HPO</span>
                    </h3>
                    <p className="text-[10px] text-zinc-500 mt-1">
                        Logs runs, datasets, and executes Optuna hyperparameter optimization campaigns.
                    </p>
                </div>
            </div>

            {/* Trigger Optuna HPO Panel */}
            <div className="mt-5 bg-zinc-900/10 border border-zinc-900 border-dashed p-4 rounded-xl space-y-4">
                <h4 className="text-xs font-bold text-zinc-300">Run Hyperparameter Tune (Optuna)</h4>

                <div className="grid grid-cols-2 gap-3">
                    <div>
                        <label className="text-[9px] text-zinc-500 uppercase font-semibold">Tuning Model Name</label>
                        <input
                            type="text"
                            value={modelName}
                            onChange={(e) => setModelName(e.target.value)}
                            className="w-full bg-zinc-950 border border-zinc-850 rounded-lg px-2.5 py-1.5 text-xs text-zinc-300 mt-1 outline-none focus:border-amber-500/50"
                        />
                    </div>
                    <div>
                        <label className="text-[9px] text-zinc-500 uppercase font-semibold">Max trials</label>
                        <select
                            value={trials}
                            onChange={(e) => setTrials(Number(e.target.value))}
                            className="w-full bg-zinc-950 border border-zinc-850 rounded-lg px-2.5 py-1.5 text-xs text-zinc-350 mt-1 outline-none focus:border-amber-500/50"
                        >
                            <option value={5}>5 Trials</option>
                            <option value={10}>10 Trials</option>
                            <option value={20}>20 Trials</option>
                        </select>
                    </div>
                </div>

                <button
                    onClick={() => onRunHPO(modelName)}
                    disabled={hpoLoading}
                    className="w-full h-8 bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-zinc-950 text-xs font-bold rounded-lg flex items-center justify-center gap-1.5 transition-all"
                >
                    {hpoLoading ? (
                        <div className="h-4 w-4 animate-spin rounded-full border-2 border-zinc-950 border-t-transparent" />
                    ) : (
                        <Play className="h-3.5 w-3.5 fill-current" />
                    )}
                    <span>Execute Optuna HPO Study</span>
                </button>

                {/* Render HPO outcomes */}
                {hpoResults && (
                    <div className="mt-3 bg-zinc-950/80 border border-zinc-850 px-3 py-2.5 rounded-lg text-[10px] font-mono space-y-1">
                        <div className="text-zinc-400 font-bold flex items-center gap-1">
                            <CheckCircle className="h-3 w-3 text-emerald-400" />
                            <span>Study complete! Lib: {hpoResults.optimizer_lib}</span>
                        </div>
                        <div className="text-zinc-500 mt-1">Best Loss: {hpoResults.best_value?.toFixed(5)}</div>
                        <div className="text-zinc-300 mt-1">
                            Best params: {JSON.stringify(hpoResults.best_params)}
                        </div>
                    </div>
                )}
            </div>

            {/* Experiments history tables */}
            <h4 className="text-[10px] uppercase font-bold text-zinc-500 mt-6 tracking-wide">Historical Run Logs</h4>
            <div className="mt-3 space-y-2 max-h-48 overflow-y-auto pr-1">
                {mockExperiments.map((exp, idx) => (
                    <div key={idx} className="flex justify-between items-center bg-zinc-900/10 border border-zinc-900 hover:border-zinc-800 p-3 rounded-xl transition-all">
                        <div>
                            <div className="text-xs font-bold text-zinc-300">{exp.id}</div>
                            <div className="text-[9px] text-zinc-500 mt-0.5 font-mono">Dataset Ref: {exp.dataset} | {exp.created}</div>
                        </div>
                        <div className="text-right">
                            <div className="text-[10px] text-zinc-400 font-mono">Loss: {exp.metrics.loss} | AUC: {exp.metrics.auc}</div>
                            <span className={`text-[8px] font-black uppercase px-2 py-0.5 rounded ${exp.status === "Success" ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                                }`}>
                                {exp.status}
                            </span>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
