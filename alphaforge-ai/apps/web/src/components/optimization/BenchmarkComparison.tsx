"use client";

import React from "react";
import { BarChart3, TrendingUp, Info } from "lucide-react";

interface BenchmarkComparisonProps {
    proposal: any;
}

export function BenchmarkComparison({ proposal }: BenchmarkComparisonProps) {
    // Baseline metrics from proposal details
    const expRet = proposal?.expected_return ?? 0.145;
    const expVol = proposal?.expected_volatility ?? 0.122;
    const sharpe = proposal?.sharpe_ratio ?? 1.18;
    const divScore = proposal?.diversification_score ?? 0.85;
    const trackingErr = proposal?.tracking_error ?? 0.045;

    // Reference Benchmark Stats (simulated)
    const benchmarks = [
        {
            name: "NIFTY 50 Index Reference",
            exp_return: 0.112,
            exp_volatility: 0.155,
            sharpe_ratio: 0.72,
            diversification: 0.42,
            tracking_error: 0.0
        },
        {
            name: "SENSEX Index Reference",
            exp_return: 0.108,
            exp_volatility: 0.148,
            sharpe_ratio: 0.68,
            diversification: 0.38,
            tracking_error: 0.005
        }
    ];

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-amber-500" />
                <span>Benchmark Performance Analytics</span>
            </h3>
            <p className="text-xs text-zinc-500 mt-1">
                Performance expectation profile compared against reference market indexes.
            </p>

            {/* Grid comparing parameters */}
            <div className="mt-6 space-y-4">
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs border-collapse">
                        <thead>
                            <tr className="border-b border-zinc-900 pb-2 text-[10px] uppercase font-bold text-zinc-500 tracking-wider">
                                <th className="py-2">Metric Profile</th>
                                <th className="py-2 text-right">Optimal Proposal</th>
                                <th className="py-2 text-right">NIFTY 50 Index</th>
                                <th className="py-2 text-right">SENSEX Index</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-zinc-900/50">
                            <tr className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">Expected Annual Returns</td>
                                <td className="py-3 text-right font-mono text-emerald-400">{(expRet * 100).toFixed(1)}%</td>
                                <td className="py-3 text-right font-mono">11.2%</td>
                                <td className="py-3 text-right font-mono">10.8%</td>
                            </tr>
                            <tr className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">Portfolio Volatility</td>
                                <td className="py-3 text-right font-mono text-cyan-400">{(expVol * 100).toFixed(1)}%</td>
                                <td className="py-3 text-right font-mono">15.5%</td>
                                <td className="py-3 text-right font-mono">14.8%</td>
                            </tr>
                            <tr className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">Risk-Adjusted Sharpe</td>
                                <td className="py-3 text-right font-mono text-pink-400">{sharpe.toFixed(2)}</td>
                                <td className="py-3 text-right font-mono">0.72</td>
                                <td className="py-3 text-right font-mono">0.68</td>
                            </tr>
                            <tr className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">Diversification Coefficient</td>
                                <td className="py-3 text-right font-mono text-zinc-200">{divScore.toFixed(2)}</td>
                                <td className="py-3 text-right font-mono">0.42</td>
                                <td className="py-3 text-right font-mono">0.38</td>
                            </tr>
                            <tr className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">Annualized Tracking Error</td>
                                <td className="py-3 text-right font-mono text-zinc-400">{(trackingErr * 100).toFixed(1)}%</td>
                                <td className="py-3 text-right font-mono">0.0%</td>
                                <td className="py-3 text-right font-mono">0.5%</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
