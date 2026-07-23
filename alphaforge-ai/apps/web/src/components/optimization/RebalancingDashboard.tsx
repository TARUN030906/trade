"use client";

import React from "react";
import { Hammer, CheckCircle, XCircle, ArrowRightLeft } from "lucide-react";

interface RebalancingDashboardProps {
    proposal: any;
    onApprove: (id: string) => void;
    onReject: (id: string) => void;
    isProcessing: boolean;
}

export function RebalancingDashboard({ proposal, onApprove, onReject, isProcessing }: RebalancingDashboardProps) {
    if (!proposal) {
        return (
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md text-zinc-400 text-center text-xs">
                No active optimization proposals compiled yet. Submit parameters to generate trades.
            </div>
        );
    }

    const trades = proposal.suggested_trades ?? [];
    const status = proposal.status ?? "pending";
    const propId = proposal.id;

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex justify-between items-center">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                    <ArrowRightLeft className="h-4 w-4 text-pink-400" />
                    <span>Execution Rebalancing Dashboard</span>
                </h3>
                <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded-full border ${status === "pending"
                        ? "bg-amber-500/5 text-amber-400 border-amber-500/10"
                        : status === "approved"
                            ? "bg-emerald-500/5 text-emerald-400 border-emerald-500/10"
                            : "bg-rose-500/5 text-rose-400 border-rose-500/10"
                    }`}>
                    Proposal: {status}
                </span>
            </div>
            <p className="text-xs text-zinc-500 mt-1">
                Trades to execute to align portfolio holdings with optimized model targets.
            </p>

            {/* Suggested Trades List */}
            <div className="mt-6 space-y-3">
                {trades.length === 0 ? (
                    <div className="rounded-xl border border-zinc-900 bg-zinc-900/10 p-4 text-center text-xs text-zinc-500">
                        Holdings are in alignment. No rebalancing trades needed.
                    </div>
                ) : (
                    <div className="overflow-x-auto">
                        <table className="w-full text-left text-xs border-collapse">
                            <thead>
                                <tr className="border-b border-zinc-900 pb-2 text-[10px] uppercase font-bold text-zinc-500 tracking-wider">
                                    <th className="py-2">Symbol</th>
                                    <th className="py-2">Side</th>
                                    <th className="py-2">Qty</th>
                                    <th className="py-2 text-right">Target Weight</th>
                                    <th className="py-2 text-right">Value Impact</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-zinc-900/50">
                                {trades.map((t: any, idx: number) => (
                                    <tr key={idx} className="hover:bg-zinc-900/10 text-zinc-300">
                                        <td className="py-3 font-semibold text-zinc-200">{t.symbol}</td>
                                        <td className="py-3">
                                            <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${t.side === "buy" ? "bg-emerald-500/10 text-emerald-400" : "bg-rose-500/10 text-rose-400"
                                                }`}>
                                                {t.side.toUpperCase()}
                                            </span>
                                        </td>
                                        <td className="py-3 font-mono">{t.qty.toLocaleString()}</td>
                                        <td className="py-3 text-right font-mono">{(t.target_weight * 100).toFixed(1)}%</td>
                                        <td className="py-3 text-right font-mono text-zinc-400">
                                            ${(t.estimated_value ?? 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>

            {status === "pending" && (
                <div className="mt-6 border-t border-zinc-900 pt-5 flex gap-4 h-11">
                    <button
                        onClick={() => onReject(propId)}
                        disabled={isProcessing}
                        className="w-1/2 flex items-center justify-center gap-2 rounded-xl border border-zinc-800 hover:bg-zinc-900 active:bg-zinc-950 text-rose-400 text-xs font-semibold disabled:opacity-50"
                    >
                        <XCircle className="h-4 w-4" />
                        <span>Reject Proposal</span>
                    </button>

                    <button
                        onClick={() => onApprove(propId)}
                        disabled={isProcessing}
                        className="w-1/2 flex items-center justify-center gap-2 rounded-xl bg-emerald-500 hover:bg-emerald-600 active:bg-emerald-700 text-zinc-950 text-xs font-bold disabled:opacity-50"
                    >
                        <CheckCircle className="h-4 w-4" />
                        <span>Approve & Rebalance</span>
                    </button>
                </div>
            )}
        </div>
    );
}
