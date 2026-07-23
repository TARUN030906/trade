"use client";

import React, { useState } from "react";
import { Sliders, Activity, Hammer, HelpCircle } from "lucide-react";

interface PortfolioOptimizerProps {
    onOptimize: (config: any) => void;
    isOptimizing: boolean;
}

export function PortfolioOptimizer({ onOptimize, isOptimizing }: PortfolioOptimizerProps) {
    const [objective, setObjective] = useState("Maximum Sharpe Ratio");
    const [model, setModel] = useState("MVO");

    const [minW, setMinW] = useState(0.0);
    const [maxW, setMaxW] = useState(0.40);
    const [leverage, setLeverage] = useState(1.0);
    const [turnover, setTurnover] = useState(0.30);

    const [winRate, setWinRate] = useState(0.55);
    const [winLoss, setWinLoss] = useState(1.5);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onOptimize({
            objective_function: objective,
            optimization_model: model,
            min_weight: minW,
            max_weight: maxW,
            leverage_limit: leverage,
            max_turnover: turnover,
            win_rate: winRate,
            win_loss_ratio: winLoss
        });
    };

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <Sliders className="h-4 w-4 text-purple-400" />
                <span>Optimization Constraints & Models</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Configure objective functions, position bounds and Kelly sizing inputs.
            </p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-5">
                {/* Model Selection */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider">Objective Function</label>
                        <select
                            value={objective}
                            onChange={(e) => {
                                setObjective(e.target.value);
                                if (e.target.value === "Risk Parity") setModel("Risk Parity");
                                else if (e.target.value === "Minimum Variance") setModel("Min Variance");
                                else if (e.target.value === "Equal Weight") setModel("Equal Weight");
                                else setModel("MVO");
                            }}
                            className="mt-1.5 w-full rounded-xl border border-zinc-805 bg-zinc-900 px-3 py-2 text-xs text-zinc-300 focus:border-purple-500 focus:outline-none"
                        >
                            <option value="Maximum Sharpe Ratio">Maximum Sharpe Ratio</option>
                            <option value="Minimum Variance">Minimum Variance</option>
                            <option value="Risk Parity">Risk Parity</option>
                            <option value="Maximum Diversification">Maximum Diversification</option>
                            <option value="Equal Weight">Equal Weight</option>
                        </select>
                    </div>

                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider">Optimization Model</label>
                        <select
                            value={model}
                            onChange={(e) => setModel(e.target.value)}
                            className="mt-1.5 w-full rounded-xl border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-400 focus:border-purple-500 focus:outline-none"
                            disabled
                        >
                            <option value="MVO">Modern Portfolio / MVO</option>
                            <option value="Min Variance">Minimum Variance Solver</option>
                            <option value="Risk Parity">Risk Parity Solver</option>
                            <option value="Equal Weight">Equal Weight Loader</option>
                        </select>
                    </div>
                </div>

                {/* Weights Constraints */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Min Asset Alloc</span>
                            <span className="text-zinc-300">{(minW * 100).toFixed(0)}%</span>
                        </label>
                        <input
                            type="range"
                            min="0"
                            max="0.2"
                            step="0.01"
                            value={minW}
                            onChange={(e) => setMinW(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>

                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Max Asset Alloc</span>
                            <span className="text-zinc-300">{(maxW * 100).toFixed(0)}%</span>
                        </label>
                        <input
                            type="range"
                            min="0.1"
                            max="1.0"
                            step="0.05"
                            value={maxW}
                            onChange={(e) => setMaxW(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>
                </div>

                {/* Leverage / Turnover */}
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Max Leverage</span>
                            <span className="text-zinc-300">{leverage}x</span>
                        </label>
                        <input
                            type="range"
                            min="1.0"
                            max="3.0"
                            step="0.1"
                            value={leverage}
                            onChange={(e) => setLeverage(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>

                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Turnover Limit</span>
                            <span className="text-zinc-300">{(turnover * 100).toFixed(0)}%</span>
                        </label>
                        <input
                            type="range"
                            min="0.1"
                            max="1.0"
                            step="0.05"
                            value={turnover}
                            onChange={(e) => setTurnover(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>
                </div>

                <div className="border-t border-zinc-900 pt-4 grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Target Win Rate</span>
                            <span className="text-zinc-300">{(winRate * 100).toFixed(0)}%</span>
                        </label>
                        <input
                            type="range"
                            min="0.30"
                            max="0.80"
                            step="0.01"
                            value={winRate}
                            onChange={(e) => setWinRate(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>

                    <div>
                        <label className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex justify-between">
                            <span>Win/Loss Ratio</span>
                            <span className="text-zinc-300">{winLoss.toFixed(1)}</span>
                        </label>
                        <input
                            type="range"
                            min="0.5"
                            max="3.0"
                            step="0.1"
                            value={winLoss}
                            onChange={(e) => setWinLoss(parseFloat(e.target.value))}
                            className="mt-2 w-full accent-purple-500 bg-zinc-800 rounded-lg h-1"
                        />
                    </div>
                </div>

                <button
                    type="submit"
                    disabled={isOptimizing}
                    className="w-full mt-4 flex items-center justify-center gap-2 rounded-xl bg-purple-500 hover:bg-purple-600 active:bg-purple-700 text-zinc-950 font-bold px-4 py-3 text-xs transition-all disabled:opacity-50"
                >
                    <Activity className={`h-4 w-4 ${isOptimizing ? "animate-spin" : ""}`} />
                    <span>{isOptimizing ? "Running Optimization Solvers..." : "Compile Allocation Proposal"}</span>
                </button>
            </form>
        </div>
    );
}
