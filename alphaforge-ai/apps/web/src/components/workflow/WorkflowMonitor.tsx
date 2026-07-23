"use client";

import React from "react";
import { Play, CheckCircle2, XCircle, AlertCircle, RefreshCw, Clock } from "lucide-react";

interface ExecutionSnapshot {
    workflow_id: string;
    execution_id: string;
    current_state: string;
    trigger_type: string;
    started_timestamp: string;
    completed_timestamp?: string;
    retry_count: number;
    failure_reason?: string;
    execution_metrics: { total_duration_ms: number; step_count: number };
    step_history?: any[];
}

interface WorkflowMonitorProps {
    executions: ExecutionSnapshot[];
    selectedExecutionId: string | null;
    onSelectExecution: (exec: ExecutionSnapshot) => void;
    onRefresh: () => void;
    loading: boolean;
}

export function WorkflowMonitor({
    executions,
    selectedExecutionId,
    onSelectExecution,
    onRefresh,
    loading
}: WorkflowMonitorProps) {
    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-4">

            {/* Title */}
            <div className="flex justify-between items-center border-b border-zinc-900 pb-3">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest">
                        Automation Execution Snapshot Registry
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Immutable tracking logs of schedules, webhook triggers, execution durations, and errors.
                    </p>
                </div>
                <button
                    onClick={onRefresh}
                    disabled={loading}
                    className="text-zinc-500 hover:text-zinc-300 transition-all p-1.5 rounded-lg border border-zinc-900 bg-zinc-950/40"
                >
                    <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
                </button>
            </div>

            {/* Snapshot Logs List */}
            <div className="space-y-2 max-h-[300px] overflow-y-auto pr-1">
                {executions.length === 0 ? (
                    <div className="text-center py-8 text-zinc-600 font-mono text-[10px]">
                        No workflow execution snapshots logged in registry.
                    </div>
                ) : (
                    executions.map((ex, idx) => {
                        const isSelected = selectedExecutionId === ex.execution_id;
                        const duration = ex.execution_metrics?.total_duration_ms ? (ex.execution_metrics.total_duration_ms / 1000).toFixed(2) : "0.00";

                        let StateIcon = Play;
                        let stateColor = "text-yellow-500 border-yellow-500/20 bg-yellow-500/10";
                        if (ex.current_state === "COMPLETED") {
                            StateIcon = CheckCircle2;
                            stateColor = "text-emerald-400 border-emerald-500/20 bg-emerald-500/10";
                        } else if (ex.current_state === "FAILED") {
                            StateIcon = XCircle;
                            stateColor = "text-rose-455 border-rose-505/20 bg-rose-500/10";
                        }

                        return (
                            <div
                                key={idx}
                                onClick={() => onSelectExecution(ex)}
                                className={`p-3 rounded-xl border transition-all cursor-pointer flex justify-between items-center ${isSelected
                                        ? "bg-zinc-900 border-teal-500/40"
                                        : "bg-zinc-950/40 border-zinc-900 hover:border-zinc-800"
                                    }`}
                            >
                                <div className="space-y-1 text-xs">
                                    <div className="flex items-center gap-2">
                                        <span className="font-bold text-zinc-100 font-mono scale-95">{ex.execution_id}</span>
                                        <span className={`text-[8px] font-black px-1.5 py-0.5 rounded border uppercase ${stateColor}`}>
                                            {ex.current_state}
                                        </span>
                                    </div>
                                    <div className="flex gap-3 text-[9px] text-zinc-550 font-mono">
                                        <span>Trigger: {ex.trigger_type}</span>
                                        <span>•</span>
                                        <span>{new Date(ex.started_timestamp).toLocaleTimeString()}</span>
                                    </div>
                                </div>

                                <div className="text-right text-[10px] font-mono space-y-0.5">
                                    <span className="block text-zinc-300 font-bold flex items-center gap-1 justify-end">
                                        <Clock className="h-3 w-3 text-zinc-550" />
                                        <span>{duration}s</span>
                                    </span>
                                    {ex.retry_count > 0 && (
                                        <span className="block text-[8px] text-amber-500">
                                            Retries: {ex.retry_count}
                                        </span>
                                    )}
                                </div>
                            </div>
                        );
                    })
                )}
            </div>

        </div>
    );
}
