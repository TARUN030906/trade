"use client";

import React from "react";
import { Play, PlayCircle, ToggleLeft, ToggleRight, ShieldAlert, Cpu, HardDrive, RefreshCw } from "lucide-react";

interface PluginSnapshot {
    plugin_id: string;
    version: string;
    publisher_id: string;
    granted_capabilities: string[];
    active_permissions: Record<string, any>;
    runtime_state: string;
    resource_usage: { cpu_pct: number; memory_mb: number };
    api_call_metrics: { calls: number; errors: number };
    error_log_summary: string[];
    last_execution_timestamp?: string;
}

interface PluginManagerProps {
    snapshots: PluginSnapshot[];
    onToggle: (pluginId: string, active: boolean) => void;
    onSimulateRun: (pluginId: string, cap: string, action: string, mem: number) => void;
    loading: boolean;
}

export function PluginManager({ snapshots, onToggle, onSimulateRun, loading }: PluginManagerProps) {
    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-4">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-3 flex justify-between items-center">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest">
                        Core Extension Runtime Manager
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Audit CPU usage, memory bounds, API call rates, and inspect isolated stack errors.
                    </p>
                </div>
            </div>

            {/* Snapshot Items Grid */}
            <div className="space-y-4">
                {snapshots.length === 0 ? (
                    <div className="text-center py-6 text-zinc-600 font-mono text-[10px]">
                        No sandboxed plugins currently running on local thread registry.
                    </div>
                ) : (
                    snapshots.map((snap) => {
                        const isActive = snap.runtime_state === "ACTIVE";
                        const errorsCount = snap.api_call_metrics?.errors || 0;
                        const callsCount = snap.api_call_metrics?.calls || 0;

                        return (
                            <div
                                key={snap.plugin_id}
                                className="bg-zinc-900/30 border border-zinc-900 rounded-xl p-4 space-y-3"
                            >

                                {/* Header */}
                                <div className="flex justify-between items-start">
                                    <div>
                                        <div className="flex items-center gap-2">
                                            <span className="text-xs font-bold text-zinc-200">{snap.plugin_id}</span>
                                            <span className={`text-[7px] font-bold px-1 py-0.2 rounded border font-mono ${isActive ? "bg-emerald-500/10 text-emerald-450 border-emerald-505/20" : "bg-zinc-900 text-zinc-500 border-zinc-800"
                                                }`}>
                                                {snap.runtime_state}
                                            </span>
                                        </div>
                                        <span className="text-[9px] text-zinc-650 font-mono">Publisher ID: {snap.publisher_id}</span>
                                    </div>

                                    {/* Toggle button */}
                                    <button
                                        onClick={() => onToggle(snap.plugin_id, !isActive)}
                                        className="text-zinc-400 hover:text-zinc-200 transition-all"
                                    >
                                        {isActive ? (
                                            <ToggleRight className="h-6 w-6 text-teal-400" />
                                        ) : (
                                            <ToggleLeft className="h-6 w-6 text-zinc-700" />
                                        )}
                                    </button>
                                </div>

                                {/* Resource Metrics bars */}
                                <div className="grid grid-cols-2 gap-3 bg-zinc-950/60 p-2.5 rounded-lg border border-zinc-900 text-[10px] font-mono">

                                    <div className="space-y-1">
                                        <span className="text-[8px] text-zinc-600 font-bold uppercase tracking-wider flex items-center gap-1">
                                            <Cpu className="h-3 w-3 text-zinc-550" />
                                            <span>CPU USAGE</span>
                                        </span>
                                        <span className="block text-zinc-350">{snap.resource_usage?.cpu_pct ?? 0}%</span>
                                    </div>

                                    <div className="space-y-1">
                                        <span className="text-[8px] text-zinc-600 font-bold uppercase tracking-wider flex items-center gap-1">
                                            <HardDrive className="h-3 w-3 text-zinc-550" />
                                            <span>RAM ALLOCATION</span>
                                        </span>
                                        <span className="block text-zinc-355">{snap.resource_usage?.memory_mb ?? 0} MB</span>
                                    </div>

                                </div>

                                {/* API Request counts */}
                                <div className="flex justify-between items-center text-[9px] font-mono text-zinc-550 border-t border-zinc-900/60 pt-2">
                                    <span>API Calls: <strong className="text-zinc-400">{callsCount}</strong></span>
                                    <span>Safety Excs: <strong className={errorsCount > 0 ? "text-rose-500" : "text-zinc-600"}>{errorsCount}</strong></span>
                                </div>

                                {/* Simulated executes triggers */}
                                {isActive && (
                                    <div className="flex gap-2 border-t border-zinc-900/60 pt-2">
                                        <button
                                            onClick={() => onSimulateRun(snap.plugin_id, snap.granted_capabilities[0] || "MARKET_DATA_API", "query", 22.5)}
                                            className="flex-1 bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-[9px] font-mono text-zinc-300 py-1 rounded flex items-center justify-center gap-1"
                                        >
                                            <PlayCircle className="h-3 w-3 text-teal-400" />
                                            <span>Simulate Safe Step</span>
                                        </button>

                                        <button
                                            onClick={() => onSimulateRun(snap.plugin_id, "RISK_API", "modify", 80.0)}
                                            className="flex-1 bg-zinc-900 hover:bg-zinc-800 border border-zinc-850 text-[9px] font-mono text-rose-455 py-1 rounded flex items-center justify-center gap-1"
                                        >
                                            <ShieldAlert className="h-3 w-3 text-rose-500" />
                                            <span>Trigger Sandbox OOM</span>
                                        </button>
                                    </div>
                                )}

                                {/* Error Log summary check */}
                                {snap.error_log_summary && snap.error_log_summary.length > 0 && (
                                    <div className="bg-rose-955/10 border border-rose-500/15 p-2 rounded text-[8.5px] font-mono text-rose-455 space-y-0.5">
                                        <span className="font-bold flex items-center gap-1">
                                            <ShieldAlert className="h-3 w-3 text-rose-500" />
                                            <span>Sandbox Stack Logs:</span>
                                        </span>
                                        <ul className="list-disc pl-3">
                                            {snap.error_log_summary.slice(-2).map((err, i) => (
                                                <li key={i} className="truncate">{err}</li>
                                            ))}
                                        </ul>
                                    </div>
                                )}

                            </div>
                        );
                    })
                )}
            </div>

        </div>
    );
}
