'use client';

import React from 'react';
import { GitCompare, TrendingUp, DollarSign, Activity } from 'lucide-react';

interface MetricSnapshot {
    sessionId: string;
    sessionName: string;
    virtualTime: string;
    portfolioValue: number;
    totalPnL: number;
    tradeCount: number;
    activeSignalsCount: number;
}

interface BranchComparisonProps {
    snapshots: MetricSnapshot[];
}

export function BranchComparison({ snapshots }: BranchComparisonProps) {
    if (snapshots.length === 0) {
        return (
            <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl text-center">
                <GitCompare className="w-8 h-8 text-slate-650 mx-auto mb-2.5 animate-pulse" />
                <div className="text-xs font-semibold text-slate-400">Replay Branch Comparison</div>
                <p className="text-[10px] text-slate-500 max-w-xs mx-auto mt-1">
                    Select or start branching simulation runs to compare metrics across alternative trading paths.
                </p>
            </div>
        );
    }

    return (
        <div className="p-6 bg-slate-900/60 border border-slate-800/80 rounded-2xl backdrop-blur-xl space-y-4">
            <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                <GitCompare className="w-4 h-4 text-indigo-400" />
                Simulation Branch Comparison
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 lg:grid-cols-3">
                {snapshots.map((snap) => {
                    const isPositive = snap.totalPnL >= 0;

                    return (
                        <div
                            key={snap.sessionId}
                            className="p-4 bg-slate-950/40 border border-slate-800/80 rounded-xl space-y-3 relative overflow-hidden"
                        >
                            <div className="border-b border-slate-800/60 pb-2 flex justify-between items-center">
                                <div className="space-y-0.5">
                                    <div className="text-xs font-bold text-slate-250 truncate max-w-[125px]">{snap.sessionName}</div>
                                    <div className="text-[9px] font-mono text-slate-500">
                                        Time: {new Date(snap.virtualTime).toLocaleTimeString()}
                                    </div>
                                </div>
                                <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${isPositive ? 'bg-emerald-500/10 text-emerald-400' : 'bg-rose-500/10 text-rose-455'
                                    }`}>
                                    {isPositive ? '+' : ''}${snap.totalPnL.toFixed(2)}
                                </span>
                            </div>

                            <div className="grid grid-cols-2 gap-3 text-slate-350">
                                <div className="space-y-0.5">
                                    <div className="text-[9px] text-slate-500 flex items-center gap-0.5 uppercase tracking-wider font-semibold">
                                        <DollarSign className="w-3 h-3" />
                                        Portfolio Value
                                    </div>
                                    <div className="text-xs font-extrabold font-mono">${snap.portfolioValue.toLocaleString()}</div>
                                </div>
                                <div className="space-y-0.5">
                                    <div className="text-[9px] text-slate-500 flex items-center gap-0.5 uppercase tracking-wider font-semibold">
                                        <Activity className="w-3 h-3" />
                                        Trades Run
                                    </div>
                                    <div className="text-xs font-extrabold font-mono">{snap.tradeCount} trades</div>
                                </div>
                                <div className="space-y-0.5 col-span-2">
                                    <div className="text-[9px] text-slate-500 flex items-center gap-0.5 uppercase tracking-wider font-semibold">
                                        <TrendingUp className="w-3 h-3" />
                                        Active Signals
                                    </div>
                                    <div className="text-xs font-extrabold font-mono text-slate-400">{snap.activeSignalsCount} triggers</div>
                                </div>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
