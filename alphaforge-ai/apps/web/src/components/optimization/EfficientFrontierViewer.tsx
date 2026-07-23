"use client";

import React from "react";
import { AreaChart } from "lucide-react";

interface EfficientFrontierProps {
    expectedReturn?: number;
    expectedVolatility?: number;
}

export function EfficientFrontierViewer({ expectedReturn, expectedVolatility }: EfficientFrontierProps) {
    // Optimal points mocks
    const current_vol = 0.18;
    const current_ret = 0.08;

    const optimized_vol = expectedVolatility ?? 0.12;
    const optimized_ret = expectedReturn ?? 0.145;

    const min_var_vol = 0.09;
    const min_var_ret = 0.075;

    // Render SVG Dimensions
    const width = 450;
    const height = 220;

    // Scale functions (Vol: 0.05 to 0.25 -> X: 40 to 410, Ret: 0.04 to 0.20 -> Y: 180 to 20)
    const getX = (vol: number) => 40 + ((vol - 0.05) / 0.20) * 370;
    const getY = (ret: number) => 180 - ((ret - 0.04) / 0.16) * 160;

    // Generate SVG curve points path
    const vols = [0.08, 0.09, 0.11, 0.14, 0.18, 0.23];
    const rets = [0.065, 0.088, 0.125, 0.155, 0.18, 0.20];
    const pathD = vols.reduce(
        (acc, vol, idx) => `${acc} ${idx === 0 ? "M" : "L"} ${getX(vol)} ${getY(rets[idx])}`,
        ""
    );

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <AreaChart className="h-4 w-4 text-emerald-400" />
                <span>Efficient Frontier Simulation</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Visual representation of returns against volatility bounds.
            </p>

            {/* SVG Canvas Scatter Plot */}
            <div className="mt-6 flex justify-center bg-zinc-900/10 border border-zinc-900 rounded-xl p-4">
                <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} className="overflow-visible">
                    {/* Grid lines */}
                    <line x1="40" y1="180" x2="410" y2="180" stroke="#27272a" strokeWidth="1" />
                    <line x1="40" y1="20" x2="40" y2="180" stroke="#27272a" strokeWidth="1" />

                    <line x1="40" y1="100" x2="410" y2="100" stroke="#27272a" strokeWidth="1" strokeDasharray="3" />
                    <line x1="225" y1="20" x2="225" y2="180" stroke="#27272a" strokeWidth="1" strokeDasharray="3" />

                    {/* Labels */}
                    <text x="410" y="195" fill="#71717a" fontSize="9" textAnchor="end">Volatility (σ)</text>
                    <text x="35" y="25" fill="#71717a" fontSize="9" textAnchor="end" transform="rotate(-90 35 25)">Exp Return (R)</text>

                    {/* Tick values */}
                    <text x="40" y="193" fill="#52525b" fontSize="8" textAnchor="middle">5%</text>
                    <text x="225" y="193" fill="#52525b" fontSize="8" textAnchor="middle">15%</text>
                    <text x="410" y="193" fill="#52525b" fontSize="8" textAnchor="middle">25%</text>

                    <text x="30" y="180" fill="#52525b" fontSize="8" textAnchor="end">4%</text>
                    <text x="30" y="100" fill="#52525b" fontSize="8" textAnchor="end">12%</text>
                    <text x="30" y="20" fill="#52525b" fontSize="8" textAnchor="end">20%</text>

                    {/* Efficient Frontier Curve */}
                    <path d={pathD} fill="none" stroke="#a21caf" strokeWidth="2.5" />

                    {/* Capital Allocation Line (CAL) */}
                    {/* CAL starts at Risk Free Rate (4%) and passes through Optimal Sharpe */}
                    <line
                        x1={getX(0.0)}
                        y1={getY(0.04)}
                        x2={getX(0.24)}
                        y2={getY(0.04 + (0.24 / optimized_vol) * (optimized_ret - 0.04))}
                        stroke="#10b981"
                        strokeWidth="1.5"
                        strokeDasharray="4"
                    />

                    {/* Dot 1: Current Portfolio */}
                    <circle cx={getX(current_vol)} cy={getY(current_ret)} r="5" fill="#71717a" stroke="#09090b" strokeWidth="1.5" />
                    <text x={getX(current_vol) + 8} y={getY(current_ret) + 3} fill="#a1a1aa" fontSize="8" fontWeight="bold">Current</text>

                    {/* Dot 2: Optimized Sharpe Portfolio */}
                    <circle cx={getX(optimized_vol)} cy={getY(optimized_ret)} r="6.5" fill="#ec4899" stroke="#09090b" strokeWidth="1.5" className="animate-pulse" />
                    <text x={getX(optimized_vol) + 9} y={getY(optimized_ret) - 2} fill="#f472b6" fontSize="8" fontWeight="bold">Optimal Sharpe</text>

                    {/* Dot 3: Min Volatility Portfolio */}
                    <circle cx={getX(min_var_vol)} cy={getY(min_var_ret)} r="5" fill="#06b6d4" stroke="#09090b" strokeWidth="1.5" />
                    <text x={getX(min_var_vol) - 8} y={getY(min_var_ret) - 8} fill="#22d3ee" fontSize="8" fontWeight="bold">Min Var</text>
                </svg>
            </div>

            <div className="mt-4 grid grid-cols-3 gap-2 text-center text-[10px] text-zinc-500">
                <div>
                    <span>Min Vol:</span>
                    <span className="block font-semibold text-cyan-400">9.0%</span>
                </div>
                <div>
                    <span>Max Sharpe Vol:</span>
                    <span className="block font-semibold text-pink-400">{(optimized_vol * 100).toFixed(1)}%</span>
                </div>
                <div>
                    <span>Est Max Sharpe Ret:</span>
                    <span className="block font-semibold text-emerald-400">{(optimized_ret * 100).toFixed(1)}%</span>
                </div>
            </div>
        </div>
    );
}
