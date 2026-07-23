"use client";

import React from "react";

export default function PortfolioPlugin() {
    return (
        <div className="flex-1 flex flex-col p-6 bg-slate-900/10 border border-white/5 rounded-2xl space-y-4">
            <div className="border-b border-white/5 pb-3">
                <h2 className="text-lg font-bold text-white uppercase tracking-wider">Trading Portfolio Overview</h2>
                <p className="text-xs text-slate-450">Active trading balances, open margins, and PnL metrics tracker.</p>
            </div>

            <div className="h-96 rounded-xl border border-dashed border-white/10 flex items-center justify-center bg-slate-950/40 relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/5 to-transparent pointer-events-none" />
                <div className="text-center space-y-2 z-10">
                    <p className="text-xs text-slate-400 font-mono">Portfolio Performance Analytics (Future Integration)</p>
                    <span className="text-[10px] bg-emerald-500/20 text-emerald-450 px-2 py-0.5 rounded border border-emerald-500/30">
                        Realtime Orderbook Enabled
                    </span>
                </div>
            </div>
        </div>
    );
}
