"use client";

import React, { useState } from "react";
import { Play, Settings2, ShieldCheck, ListTodo, Layers, RefreshCw } from "lucide-react";

interface PipelineManagerProps {
    onTriggerRetrain: () => void;
    retrainLoading: boolean;
    retrainSuccess: boolean;
}

export function PipelineManager({ onTriggerRetrain, retrainLoading, retrainSuccess }: PipelineManagerProps) {
    const [schedule, setSchedule] = useState("Daily");
    const [pipelineMode, setPipelineMode] = useState("Walk-Forward Retrain");

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-amber-500 uppercase tracking-widest flex items-center gap-2">
                <Layers className="h-4 w-4" />
                <span>Training Pipeline Manager</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Configure automated models retraining pipelines, update walk-forward windows, and verify training schedules.
            </p>

            <div className="mt-5 space-y-4">
                {/* Retraining parameters config */}
                <div>
                    <label className="text-[9px] text-zinc-500 uppercase font-semibold"> Retraining Schedule</label>
                    <select
                        value={schedule}
                        onChange={(e) => setSchedule(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-2 text-xs text-zinc-300 focus:outline-none focus:border-amber-500/50 mt-1.5 font-mono"
                    >
                        <option value="Daily">Daily Retrain (At 00:00 UTC)</option>
                        <option value="Weekly">Weekly Retrain (Every Sunday)</option>
                        <option value="Manual">Manual trigger Only</option>
                    </select>
                </div>

                <div>
                    <label className="text-[9px] text-zinc-500 uppercase font-semibold"> retraining algorithm mode</label>
                    <select
                        value={pipelineMode}
                        onChange={(e) => setPipelineMode(e.target.value)}
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-2 text-xs text-zinc-300 focus:outline-none focus:border-amber-500/50 mt-1.5 font-mono"
                    >
                        <option value="Walk-Forward Retrain">Walk-Forward Training (Rolling Window)</option>
                        <option value="Incremental Fit">Incremental Fit (Online Retrain)</option>
                        <option value="Full Batch Fit">Full Batch Cold restart</option>
                    </select>
                </div>

                <button
                    onClick={onTriggerRetrain}
                    disabled={retrainLoading}
                    className="w-full h-9 bg-zinc-900 hover:bg-zinc-800 disabled:opacity-50 text-zinc-200 text-xs font-bold border border-zinc-700/50 rounded-xl flex items-center justify-center gap-2 transition-all"
                >
                    {retrainLoading ? (
                        <>
                            <RefreshCw className="h-4 w-4 animate-spin text-amber-500" />
                            <span>Training Model Iterations...</span>
                        </>
                    ) : (
                        <>
                            <Settings2 className="h-4 w-4 text-amber-500" />
                            <span>Trigger Manual Retraining</span>
                        </>
                    )}
                </button>

                {retrainSuccess && !retrainLoading && (
                    <div className="bg-emerald-500/5 border border-emerald-500/10 px-3.5 py-3 rounded-lg text-[10px] font-mono text-emerald-400 flex items-start gap-2">
                        <ShieldCheck className="h-4 w-4 text-emerald-400 shrink-0" />
                        <div>
                            <div className="font-bold">Pipelines run succeeded</div>
                            <div className="text-[9px] text-zinc-500 mt-0.5">Model fitted and generated test validation logs. Registered version in dev state.</div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
