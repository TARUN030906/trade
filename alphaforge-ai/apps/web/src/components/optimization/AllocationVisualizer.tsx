"use client";

import React from "react";
import { PieChart, List } from "lucide-react";

interface AllocationVisualizerProps {
    currentAllocation: Record<string, number> | null;
    recommendedAllocation: Record<string, number> | null;
}

export function AllocationVisualizer({ currentAllocation, recommendedAllocation }: AllocationVisualizerProps) {
    const current = currentAllocation || { AAPL: 0.30, MSFT: 0.15, TSLA: 0.10, Cash: 0.45 };
    const recommended = recommendedAllocation || { AAPL: 0.25, MSFT: 0.35, TSLA: 0.20, Cash: 0.20 };

    const allSymbols = Array.from(new Set([...Object.keys(current), ...Object.keys(recommended)]));

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <PieChart className="h-4 w-4 text-sky-400" />
                <span>Allocation Allocation Visualizer</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Current portfolio distribution weights compared with optimized recommendation targets.
            </p>

            <div className="mt-6 space-y-5">
                {allSymbols.map((symbol) => {
                    const w_curr = current[symbol] ?? 0.0;
                    const w_targ = recommended[symbol] ?? 0.0;
                    const change = w_targ - w_curr;

                    return (
                        <div key={symbol} className="space-y-1.5">
                            <div className="flex justify-between items-center text-xs">
                                <span className="font-semibold text-zinc-300">{symbol}</span>
                                <span className={`text-[10px] font-medium px-1.5 py-0.5 rounded ${change > 0.01 ? "bg-emerald-500/10 text-emerald-400" : change < -0.01 ? "bg-rose-500/10 text-rose-400" : "bg-zinc-800 text-zinc-400"
                                    }`}>
                                    {change > 0 ? "+" : ""}{(change * 100).toFixed(1)}% limit delta
                                </span>
                            </div>

                            <div className="grid grid-cols-2 gap-4 items-center">
                                {/* Current Allocation Bar */}
                                <div className="relative">
                                    <div className="flex justify-between text-[10px] text-zinc-500 mb-0.5">
                                        <span>Current</span>
                                        <span>{(w_curr * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="h-2 w-full bg-zinc-900 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-zinc-600 transition-all duration-700"
                                            style={{ width: `${w_curr * 100}%` }}
                                        />
                                    </div>
                                </div>

                                {/* Target Allocation Bar */}
                                <div className="relative">
                                    <div className="flex justify-between text-[10px] text-zinc-500 mb-0.5">
                                        <span>Optimized Target</span>
                                        <span>{(w_targ * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="h-2 w-full bg-zinc-900 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-sky-500 transition-all duration-700"
                                            style={{ width: `${w_targ * 100}%` }}
                                        />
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
