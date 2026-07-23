"use client";

import React from "react";
import { AlertCircle, CheckCircle, ShieldAlert } from "lucide-react";

interface StressTestViewerProps {
    scenarioResults: any;
}

export function StressTestViewer({ scenarioResults }: StressTestViewerProps) {
    if (!scenarioResults || Object.keys(scenarioResults).length === 0) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-400 text-center text-xs">
                No active simulation shock results to render. Use the Shifter on the left or evaluate active portfolios.
            </div>
        );
    }

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <ShieldAlert className="h-4 w-4 text-emerald-400" />
                <span>Macro Stress Testing Evaluations</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Impact of historical simulated shocks on portfolio value and margin utilization
            </p>

            <div className="mt-6 overflow-x-auto">
                <table className="w-full border-collapse text-left text-xs">
                    <thead>
                        <tr className="border-b border-zinc-800 text-zinc-500 font-semibold uppercase tracking-wider">
                            <th className="py-3 px-4">Scenario Name</th>
                            <th className="py-3 px-4 text-right">PnL Shift Impact</th>
                            <th className="py-3 px-4 text-right">New Margin (Est)</th>
                            <th className="py-3 px-4 text-right">Leverage Constraint</th>
                            <th className="py-3 px-4 text-center">Breach Risk</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900">
                        {Object.entries(scenarioResults).map(([name, res]: [string, any]) => (
                            <tr key={name} className="hover:bg-zinc-900/20 transition-colors">
                                <td className="py-3.5 px-4 font-medium text-zinc-300">{name}</td>
                                <td
                                    className={`py-3.5 px-4 text-right font-medium ${res.pnl_impact >= 0 ? "text-emerald-400" : "text-rose-400"
                                        }`}
                                >
                                    {res.pnl_impact >= 0 ? "+" : ""}${res.pnl_impact.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                                </td>
                                <td className="py-3.5 px-4 text-right text-zinc-400">
                                    ${res.margin_impact.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                                </td>
                                <td className="py-3.5 px-4 text-right text-zinc-400">
                                    {res.leverage.toFixed(2)}x
                                </td>
                                <td className="py-3.5 px-4 text-center">
                                    {res.breached ? (
                                        <span className="inline-flex items-center gap-1 rounded bg-rose-500/10 px-2 py-0.5 text-[10px] font-semibold text-rose-400 border border-rose-500/20">
                                            <AlertCircle className="h-3 w-3" />
                                            CRITICAL
                                        </span>
                                    ) : (
                                        <span className="inline-flex items-center gap-1 rounded bg-emerald-500/10 px-2 py-0.5 text-[10px] font-semibold text-emerald-400 border border-emerald-500/20">
                                            <CheckCircle className="h-3 w-3" />
                                            STABLE
                                        </span>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
