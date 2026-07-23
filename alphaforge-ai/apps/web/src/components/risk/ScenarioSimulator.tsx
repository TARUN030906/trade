"use client";

import React, { useState } from "react";
import { Play, Activity, Settings, HelpCircle } from "lucide-react";

interface ScenarioSimulatorProps {
    onSimulate: (customFactor: number) => void;
    isRunning: boolean;
}

export function ScenarioSimulator({ onSimulate, isRunning }: ScenarioSimulatorProps) {
    const [customShift, setCustomShift] = useState<number>(-10); // Default -10% market shift

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <Activity className="h-4 w-4 text-emerald-400" />
                <span>Scenario Shifter Simulator</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Simulate custom portfolio shocks by shifting equity values.
            </p>

            <div className="mt-6 space-y-6">
                {/* Slider control */}
                <div className="space-y-2">
                    <div className="flex justify-between text-xs">
                        <span className="text-zinc-400">Equity Value Shift</span>
                        <span className={`font-semibold ${customShift < 0 ? "text-rose-400" : "text-emerald-400"}`}>
                            {customShift > 0 ? "+" : ""}{customShift}%
                        </span>
                    </div>
                    <input
                        type="range"
                        min="-50"
                        max="30"
                        step="1"
                        value={customShift}
                        onChange={(e) => setCustomShift(parseInt(e.target.value))}
                        className="h-1.5 w-full cursor-pointer appearance-none rounded-lg bg-zinc-800 accent-emerald-500"
                    />
                    <div className="flex justify-between text-[10px] text-zinc-600">
                        <span>-50% (Extreme Crash)</span>
                        <span>0%</span>
                        <span>+30% (Bull Surge)</span>
                    </div>
                </div>

                {/* Shock Actions */}
                <div className="flex gap-4">
                    <button
                        onClick={() => onSimulate(customShift / 100)}
                        disabled={isRunning}
                        className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-emerald-500 hover:bg-emerald-600 active:bg-emerald-700 text-zinc-950 px-4 py-3 text-xs font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Play className="h-3.5 w-3.5 fill-current" />
                        <span>{isRunning ? "Simulating..." : "Apply Scenario Factor"}</span>
                    </button>
                </div>

                {/* Informational Cards */}
                <div className="rounded-xl bg-zinc-900/30 border border-zinc-800/40 p-4">
                    <span className="text-xs font-semibold text-zinc-400 flex items-center gap-1.5 mb-2">
                        <HelpCircle className="h-3.5 w-3.5" />
                        Macro Shifters Guidance
                    </span>
                    <p className="text-xs text-zinc-500 leading-relaxed">
                        Shifts apply instantly to all active positions. The engine evaluates revised leverage and alerts Downstream OMS boundaries of potential risk threshold breaches.
                    </p>
                </div>
            </div>
        </div>
    );
}
