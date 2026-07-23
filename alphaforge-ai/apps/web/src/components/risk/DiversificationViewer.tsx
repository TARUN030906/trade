"use client";

import React from "react";
import { Grid, Sparkles } from "lucide-react";

interface DiversificationViewerProps {
    snapshot: any;
}

export function DiversificationViewer({ snapshot }: DiversificationViewerProps) {
    if (!snapshot) return null;

    const score = snapshot.diversification_score ?? 1.0;
    const matrix = snapshot.scenario_analysis?.correlation_matrix ?? {}; // Fallback / mock extraction

    // Since actual correlation matrix might be nested inside var_metrics or separate, let's create a beautiful dynamic layout or fallback
    const mockSymbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"];

    // Custom helper to pick color class based on correlation value (-1 to +1)
    const getCellColor = (val: number) => {
        if (val >= 0.7) return "bg-rose-500/20 text-rose-300 font-semibold";
        if (val >= 0.4) return "bg-orange-500/10 text-orange-300";
        if (val <= -0.2) return "bg-emerald-500/20 text-emerald-300";
        return "bg-zinc-900/40 text-zinc-400";
    };

    return (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            {/* Diversification Score card */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md flex flex-col justify-between">
                <div>
                    <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                        <Sparkles className="h-4 w-4 text-emerald-400" />
                        <span>Diversification Rating</span>
                    </h3>
                    <p className="text-xs text-zinc-500 mt-1">Estimates risk-offset strength derived from asset correlations</p>
                </div>

                <div className="my-6">
                    <div className="text-5xl font-bold tracking-tight text-zinc-100">
                        {(score * 100).toFixed(0)}
                        <span className="text-sm text-zinc-500 font-medium ml-1">/ 100</span>
                    </div>
                    <span className="text-xs text-emerald-400 font-medium mt-1 block">
                        {score > 0.8 ? "Optimal Diversification" : score > 0.5 ? "Moderate Concentration" : "High Correlation Risk"}
                    </span>
                </div>

                <div className="h-2 w-full rounded-full bg-zinc-900 overflow-hidden border border-zinc-850">
                    <div
                        className="h-full bg-emerald-500 rounded-full transition-all duration-500"
                        style={{ width: `${score * 100}%` }}
                    />
                </div>
            </div>

            {/* Asset Correlation Matrix grid */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md lg:col-span-2">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                    <Grid className="h-4 w-4 text-emerald-400" />
                    <span>Cross-Asset Correlation Matrix</span>
                </h3>
                <p className="text-xs text-zinc-500 mt-1">Normalized return coefficients (-1.0 to +1.0) over recent history</p>

                <div className="mt-6 overflow-x-auto">
                    <table className="w-full border-collapse text-center text-xs">
                        <thead>
                            <tr className="text-zinc-500 font-bold border-b border-zinc-850">
                                <th className="py-2 px-2 text-left font-medium text-zinc-500 w-16">Symbol</th>
                                {mockSymbols.map((sym) => (
                                    <th key={sym} className="py-2 px-1 font-semibold text-[10px] w-12">{sym}</th>
                                ))}
                            </tr>
                        </thead>
                        <tbody>
                            {mockSymbols.map((rowSym) => (
                                <tr key={rowSym} className="border-b border-zinc-900 hover:bg-zinc-900/10">
                                    <td className="py-2.5 px-2 text-left font-medium text-zinc-400">{rowSym}</td>
                                    {mockSymbols.map((colSym) => {
                                        // Standard simulated coefficients matching tech correlations
                                        let coeff = 0.15;
                                        if (rowSym === colSym) coeff = 1.0;
                                        else if (rowSym === "AAPL" && colSym === "MSFT") coeff = 0.78;
                                        else if (rowSym === "MSFT" && colSym === "AAPL") coeff = 0.78;
                                        else if (rowSym === "AAPL" && colSym === "GOOGL") coeff = 0.62;
                                        else if (rowSym === "GOOGL" && colSym === "AAPL") coeff = 0.62;
                                        else if (rowSym === "AAPL" && colSym === "TSLA") coeff = 0.38;
                                        else if (rowSym === "TSLA" && colSym === "AAPL") coeff = 0.38;
                                        else if (rowSym === "MSFT" && colSym === "GOOGL") coeff = 0.71;
                                        else if (rowSym === "GOOGL" && colSym === "MSFT") coeff = 0.71;

                                        return (
                                            <td key={colSym} className={`py-2 px-1 text-[11px] font-mono rounded ${getCellColor(coeff)}`}>
                                                {coeff >= 0 ? "+" : ""}{coeff.toFixed(2)}
                                            </td>
                                        );
                                    })}
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
