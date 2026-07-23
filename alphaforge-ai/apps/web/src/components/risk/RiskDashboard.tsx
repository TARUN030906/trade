"use client";

import React from "react";
import { ShieldAlert, AlertTriangle, ShieldCheck, TrendingDown, DollarSign } from "lucide-react";

interface RiskDashboardProps {
    snapshot: any;
}

export function RiskDashboard({ snapshot }: RiskDashboardProps) {
    if (!snapshot) {
        return (
            <div className="rounded-xl border border-zinc-800 bg-zinc-950/50 p-6 text-center text-zinc-400 backdrop-blur-md">
                No risk assessments completed for this portfolio workspace yet. Click "Run Evaluation" to calculate risk metrics.
            </div>
        );
    }

    const score = snapshot.overall_risk_score ?? 0;
    const violations = snapshot.policy_violations ?? [];
    const mitigations = snapshot.mitigation_recommendations ?? [];
    const varMetrics = snapshot.var_metrics ?? {};

    // Status mapping
    let statusText = "Low Risk";
    let statusColor = "text-emerald-400 bg-emerald-500/10 border-emerald-500/20";
    if (score > 65) {
        statusText = "Critical Risk Violation";
        statusColor = "text-rose-400 bg-rose-500/10 border-rose-500/20";
    } else if (score > 35) {
        statusText = "Moderate Warning";
        statusColor = "text-amber-400 bg-amber-500/10 border-amber-500/20";
    }

    return (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-4">
            {/* 1. Overall Score Meter */}
            <div className={`rounded-2xl border p-6 backdrop-blur-md ${statusColor}`}>
                <div className="flex items-center justify-between">
                    <h3 className="font-medium text-sm uppercase tracking-wider opacity-80">Portfolio Risk Score</h3>
                    {score > 65 ? (
                        <ShieldAlert className="h-5 w-5" />
                    ) : score > 35 ? (
                        <AlertTriangle className="h-5 w-5" />
                    ) : (
                        <ShieldCheck className="h-5 w-5" />
                    )}
                </div>
                <div className="mt-4 flex items-baseline gap-2">
                    <span className="text-6xl font-bold tracking-tight">{score.toFixed(0)}</span>
                    <span className="text-sm opacity-60">/ 100</span>
                </div>
                <p className="mt-2 text-sm font-semibold">{statusText}</p>
                <div className="mt-4 h-2 w-full rounded-full bg-zinc-800">
                    <div
                        className={`h-full rounded-full transition-all duration-500 ${score > 65 ? "bg-rose-500" : score > 35 ? "bg-amber-500" : "bg-emerald-500"
                            }`}
                        style={{ width: `${score}%` }}
                    />
                </div>
            </div>

            {/* 2. Exposure Stats */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md lg:col-span-2">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider">Gross & Net Exposures</h3>
                <div className="mt-4 grid grid-cols-2 gap-4">
                    <div className="rounded-xl bg-zinc-900/30 p-4 border border-zinc-800/40">
                        <p className="text-xs text-zinc-500">Gross Exposure</p>
                        <p className="mt-1 text-2xl font-semibold text-zinc-100">
                            ${(snapshot.gross_exposure ?? 0).toLocaleString()}
                        </p>
                    </div>
                    <div className="rounded-xl bg-zinc-900/30 p-4 border border-zinc-800/40">
                        <p className="text-xs text-zinc-500">Net Exposure</p>
                        <p className="mt-1 text-2xl font-semibold text-zinc-100">
                            ${(snapshot.net_exposure ?? 0).toLocaleString()}
                        </p>
                    </div>
                </div>

                {/* VaR Benchmarks */}
                <div className="mt-6 border-t border-zinc-800/60 pt-4 grid grid-cols-3 gap-2">
                    <div>
                        <span className="block text-[11px] text-zinc-500">Historical VaR (95%)</span>
                        <span className="text-sm font-medium text-zinc-300">
                            ${(varMetrics.var_historical_95 ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                        </span>
                    </div>
                    <div>
                        <span className="block text-[11px] text-zinc-500">Parametric VaR (95%)</span>
                        <span className="text-sm font-medium text-zinc-300">
                            ${(varMetrics.var_parametric_95 ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                        </span>
                    </div>
                    <div>
                        <span className="block text-[11px] text-zinc-500">Monte Carlo VaR (95%)</span>
                        <span className="text-sm font-medium text-zinc-300">
                            ${(varMetrics.var_monte_carlo_95 ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                        </span>
                    </div>
                </div>
            </div>

            {/* 3. Actionable Mitigations */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                    <span>Mitigation Strategy</span>
                </h3>
                <div className="mt-4 space-y-3">
                    {mitigations.map((item: string, idx: number) => (
                        <div key={idx} className="flex gap-2 rounded-lg bg-zinc-900/30 p-3 border border-zinc-800/60 text-xs text-zinc-300">
                            <span className="text-amber-500 font-bold">•</span>
                            <span>{item}</span>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
