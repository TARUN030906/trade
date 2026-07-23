"use client";

import React from "react";
import { CheckCircle2, XCircle, Clock, AlertTriangle, UserCheck } from "lucide-react";

interface ExecutionStep {
    step_name: string;
    action: string;
    status: string;
    duration_ms: number;
    error?: string;
    outputs?: Record<string, any>;
}

interface ExecutionTimelineProps {
    executionId: string | null;
    stepHistory: ExecutionStep[];
    failureReason: string | null;
}

export function ExecutionTimeline({ executionId, stepHistory, failureReason }: ExecutionTimelineProps) {
    if (!executionId) {
        return (
            <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 flex items-center justify-center h-48">
                <span className="text-zinc-550 text-xs font-mono">Select an execution snapshot to trace timeline step history.</span>
            </div>
        );
    }

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-4">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-3">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest">
                    Linear Step Duration Execution Timeline
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Detailed metrics showing action execution and processing metrics for {executionId}.
                </p>
            </div>

            {/* Failure banner check */}
            {failureReason && (
                <div className="bg-rose-500/10 border border-rose-500/20 p-3 rounded-lg text-[10px] text-rose-455 font-mono flex items-start gap-2">
                    <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                    <div>
                        <span className="font-bold">Execution Error Signal:</span>
                        <p className="mt-1 leading-relaxed">{failureReason}</p>
                    </div>
                </div>
            )}

            {/* Timeline entries list */}
            <div className="relative pl-6 space-y-5 border-l border-zinc-900/80 ml-2">
                {stepHistory.map((step, idx) => {
                    const isDone = step.status === "COMPLETED" || step.status === "SUCCESS";
                    const isFailed = step.status === "FAILED";

                    let colorCircle = "bg-zinc-900 border-zinc-800 text-zinc-650";
                    let Icon = Clock;

                    if (isDone) {
                        colorCircle = "bg-emerald-500/10 border-emerald-500/30 text-emerald-400";
                        Icon = CheckCircle2;
                    } else if (isFailed) {
                        colorCircle = "bg-rose-500/10 border-rose-500/30 text-rose-400";
                        Icon = XCircle;
                    }

                    return (
                        <div key={idx} className="relative group">

                            {/* Bullet circle */}
                            <div className={`absolute -left-[31px] top-0.5 p-1 rounded-full border ${colorCircle}`}>
                                <Icon className="h-3 w-3" />
                            </div>

                            {/* Step info block */}
                            <div className="bg-zinc-900/30 border border-zinc-900/60 p-3.5 rounded-xl hover:border-zinc-850 transition-all space-y-1.5">
                                <div className="flex justify-between items-baseline">
                                    <span className="text-[11px] font-bold text-zinc-200">
                                        {step.step_name}
                                    </span>
                                    <span className="text-[9px] font-mono text-zinc-550 flex items-center gap-1">
                                        <Clock className="h-3 w-3" />
                                        <span>{step.duration_ms.toFixed(1)} ms</span>
                                    </span>
                                </div>

                                <div className="flex justify-between items-center text-[9px] font-mono">
                                    <span className="text-teal-400 font-bold uppercase tracking-wider">{step.action}</span>
                                    <span className={`px-1.5 py-0.5 rounded border leading-none font-bold text-[8px] ${isDone ? "bg-emerald-500/10 text-emerald-450 border-emerald-505/20" : "bg-rose-500/10 text-rose-455 border-rose-505/20"
                                        }`}>
                                        {step.status}
                                    </span>
                                </div>

                                {step.outputs && Object.keys(step.outputs).length > 0 && (
                                    <div className="bg-zinc-950/70 border border-zinc-900 rounded p-2 text-[9px] text-zinc-400 font-mono mt-2 overflow-x-auto">
                                        <span className="block text-[8px] text-zinc-600 font-bold uppercase mb-1">State Variable Mutation:</span>
                                        <pre>{JSON.stringify(step.outputs, null, 2)}</pre>
                                    </div>
                                )}
                            </div>

                        </div>
                    );
                })}
            </div>

        </div>
    );
}
