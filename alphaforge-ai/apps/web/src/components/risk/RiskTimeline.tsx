"use client";

import React from "react";
import { Clock, ShieldAlert, ShieldCheck } from "lucide-react";

interface RiskTimelineProps {
    timeline: any[];
}

export function RiskTimeline({ timeline }: RiskTimelineProps) {
    if (!timeline || timeline.length === 0) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-400 text-center text-xs">
                No evaluation logs recorded in this session timeline yet.
            </div>
        );
    }

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <Clock className="h-4 w-4 text-emerald-400" />
                <span>Governance Audit Timeline</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Audit log of all processed portfolio evaluations and limit breaches
            </p>

            <div className="mt-6 relative pl-4 border-l border-zinc-800 space-y-6">
                {timeline.map((item, idx) => {
                    const score = item.overall_risk_score ?? 0;
                    const violationsCount = item.policy_violations?.length ?? 0;
                    const dateStr = new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });

                    return (
                        <div key={item.id ?? idx} className="relative">
                            {/* Timeline marker node dot */}
                            <div
                                className={`absolute -left-[21px] top-1.5 h-3.5 w-3.5 rounded-full border-2 border-zinc-950 transition-all ${violationsCount > 0 ? "bg-rose-500 animate-pulse" : "bg-emerald-500"
                                    }`}
                            />

                            <div className="space-y-1">
                                <div className="flex justify-between items-center text-xs">
                                    <span className="font-semibold text-zinc-300">
                                        Portfolio Evaluated
                                    </span>
                                    <span className="text-[10px] text-zinc-500">{dateStr}</span>
                                </div>
                                <div className="rounded-lg bg-zinc-900/35 border border-zinc-850 p-3 text-xs text-zinc-400 flex flex-wrap gap-x-4 gap-y-1">
                                    <div>
                                        Risk Score:{" "}
                                        <span className={`font-semibold ${score > 65 ? "text-rose-400" : score > 35 ? "text-amber-400" : "text-emerald-400"}`}>
                                            {score.toFixed(0)}
                                        </span>
                                    </div>
                                    <div>
                                        Gross Exposure:{" "}
                                        <span className="font-semibold text-zinc-300">
                                            ${(item.gross_exposure ?? 0).toLocaleString()}
                                        </span>
                                    </div>
                                    <div>
                                        Violations:{" "}
                                        <span className={`font-semibold ${violationsCount > 0 ? "text-rose-400" : "text-zinc-500"}`}>
                                            {violationsCount}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
