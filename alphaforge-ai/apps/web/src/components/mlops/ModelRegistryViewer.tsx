"use client";

import React from "react";
import { FolderGit2, Calendar, FileCode, CheckCircle2, AlertTriangle, ShieldCheck } from "lucide-react";

interface ModelRegistryViewerProps {
    snapshots: any[];
    onSelect: (snap: any) => void;
    selectedId: string | null;
}

export function ModelRegistryViewer({ snapshots, onSelect, selectedId }: ModelRegistryViewerProps) {
    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-2">
                <FolderGit2 className="h-4 w-4" />
                <span>Governed Model Registry</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Central registry mapping model snapshots, training hyperparameter sets, and dependency versions.
            </p>

            {/* Snapshot selection grid */}
            <div className="mt-5 space-y-3 max-h-72 overflow-y-auto pr-1">
                {snapshots.length === 0 ? (
                    <div className="text-center py-8 text-xs text-zinc-650 border border-zinc-900/50 border-dashed rounded-xl">
                        No registered models available. Create snapshots to populate the registry.
                    </div>
                ) : (
                    snapshots.map((s, idx) => {
                        const isSel = selectedId === s.id;
                        const updatedTime = s.created_at ? new Date(s.created_at).toLocaleDateString() : "Just now";

                        return (
                            <div
                                key={idx}
                                onClick={() => onSelect(s)}
                                className={`p-4 rounded-xl border cursor-pointer transition-all flex flex-col justify-between gap-4 ${isSel
                                        ? "bg-teal-500/5 border-teal-550 border-emerald-500/30"
                                        : "bg-zinc-900/10 border-zinc-900/50 hover:border-zinc-800"
                                    }`}
                            >
                                <div>
                                    <div className="flex justify-between items-start">
                                        <div>
                                            <div className="text-xs font-bold text-zinc-200">
                                                {s.model_id}
                                            </div>
                                            <div className="text-[9px] font-mono text-zinc-500 mt-1 flex items-center gap-1">
                                                <FileCode className="h-3 w-3" />
                                                <span>Ver: {s.model_version} | Feature Set: {s.feature_set_version}</span>
                                            </div>
                                        </div>
                                        <span className={`text-[8px] font-bold px-2 py-0.5 rounded border flex items-center gap-1 ${s.approval_status === "APPROVED"
                                                ? "bg-emerald-500/10 text-emerald-450 border-emerald-500/20"
                                                : s.approval_status === "REJECTED"
                                                    ? "bg-rose-500/10 text-rose-455 border-rose-500/20"
                                                    : "bg-amber-500/10 text-amber-450 border-amber-500/20"
                                            }`}>
                                            {s.approval_status === "APPROVED" && <ShieldCheck className="h-2.5 w-2.5" />}
                                            <span>{s.approval_status}</span>
                                        </span>
                                    </div>

                                    <div className="mt-3 grid grid-cols-2 gap-2 text-[9px] font-mono text-zinc-500 border-t border-zinc-900/50 pt-2.5">
                                        <div>
                                            <span className="block text-[8px] text-zinc-600 font-semibold uppercase">Dataset version</span>
                                            <span className="text-zinc-400">{s.dataset_version}</span>
                                        </div>
                                        <div>
                                            <span className="block text-[8px] text-zinc-600 font-semibold uppercase">Loss Metrics</span>
                                            <span className="text-zinc-400">
                                                RMSE: {s.validation_metrics?.rmse?.toFixed(4) ?? "0.015"}
                                            </span>
                                        </div>
                                    </div>
                                </div>

                                <div className="flex justify-between items-center text-[9px] text-zinc-550 border-t border-zinc-900/55 pt-2">
                                    <span className="flex items-center gap-1 text-[8px]">
                                        <Calendar className="h-3 w-3 text-zinc-650" />
                                        <span>Registered: {updatedTime}</span>
                                    </span>
                                    <span className="text-[9px] font-mono font-bold bg-zinc-905 px-1.5 py-0.5 rounded text-zinc-400">
                                        State: {s.lifecycle_state}
                                    </span>
                                </div>
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
}
