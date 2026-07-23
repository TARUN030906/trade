"use client";

import React from "react";
import { CheckCircle2, ChevronRight, BarChart } from "lucide-react";

export function ModelComparison() {
    const models = [
        {
            name: "XGBoost Directional Classifier",
            version: "v2.1",
            auc: 0.74,
            accuracy: "71.2%",
            f1: 0.69,
            latency: "4.2ms",
            status: "Production Ready"
        },
        {
            name: "Random Forest Ensemble",
            version: "v1.8",
            auc: 0.71,
            accuracy: "68.5%",
            f1: 0.65,
            latency: "12.8ms",
            status: "Active"
        },
        {
            name: "Multi-Layer Perceptron (Neural Net)",
            version: "v1.0",
            auc: 0.68,
            accuracy: "64.1%",
            f1: 0.60,
            latency: "8.5ms",
            status: "Testing"
        },
        {
            name: "Ridge Regressor (Baseline)",
            version: "v1.1",
            auc: 0.61,
            accuracy: "59.2%",
            f1: 0.54,
            latency: "0.2ms",
            status: "Deprecated"
        }
    ];

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-amber-500 uppercase tracking-widest flex items-center gap-2">
                <BarChart className="h-4 w-4" />
                <span>Compare Active ML Models / Validation Outputs</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                F1 scaling, ROC-AUC, and inference latencies compiled on validation splits.
            </p>

            <div className="mt-6 overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                    <thead>
                        <tr className="border-b border-zinc-900 pb-2 text-[10px] uppercase font-bold text-zinc-500 tracking-wider">
                            <th className="py-2">Model Target</th>
                            <th className="py-2 text-center">F1 Score</th>
                            <th className="py-2 text-center">ROC-AUC</th>
                            <th className="py-2 text-center">Latency</th>
                            <th className="py-2 text-right">Status</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900/50">
                        {models.map((m, idx) => (
                            <tr key={idx} className="hover:bg-zinc-900/10 text-zinc-300">
                                <td className="py-3 font-semibold text-zinc-200">
                                    <div className="flex items-center gap-2">
                                        <span className={`h-1.5 w-1.5 rounded-full ${m.status === "Production Ready"
                                                ? "bg-purple-500 animate-pulse"
                                                : m.status === "Active"
                                                    ? "bg-emerald-500"
                                                    : m.status === "Testing"
                                                        ? "bg-amber-500"
                                                        : "bg-zinc-600"
                                            }`} />
                                        <div>
                                            <span>{m.name}</span>
                                            <span className="text-[9px] text-zinc-500 font-mono ml-2">({m.version})</span>
                                        </div>
                                    </div>
                                </td>
                                <td className="py-3 text-center font-mono text-zinc-300">{m.f1.toFixed(2)}</td>
                                <td className="py-3 text-center font-mono text-zinc-300">{m.auc.toFixed(2)}</td>
                                <td className="py-3 text-center font-mono text-zinc-400">{m.latency}</td>
                                <td className="py-3 text-right">
                                    <span className={`text-[9px] font-bold px-2 py-0.5 rounded-full border ${m.status === "Production Ready"
                                            ? "bg-purple-500/10 text-purple-400 border-purple-500/20"
                                            : m.status === "Active"
                                                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                                                : m.status === "Testing"
                                                    ? "bg-amber-500/10 text-amber-400 border-amber-500/20"
                                                    : "bg-zinc-900 text-zinc-500 border-zinc-800"
                                        }`}>
                                        {m.status}
                                    </span>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
