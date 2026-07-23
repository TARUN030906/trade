"use client";

import React from "react";

export default function OptionChainPlugin() {
    return (
        <div className="flex-1 flex flex-col p-6 bg-slate-900/10 border border-white/5 rounded-2xl space-y-4">
            <div className="border-b border-white/5 pb-3">
                <h2 className="text-lg font-bold text-white uppercase tracking-wider">Option Chain Viewer</h2>
                <p className="text-xs text-slate-450">Derivatives contracts grid showing calls/puts tables, open interest and implied volatility.</p>
            </div>

            <div className="h-96 rounded-xl border border-dashed border-white/10 flex items-center justify-center bg-slate-950/40 relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-tr from-cyan-500/5 to-transparent pointer-events-none" />
                <div className="text-center space-y-2 z-10">
                    <p className="text-xs text-slate-400 font-mono">Options Chains & Greeks (Future Integration)</p>
                    <span className="text-[10px] bg-cyan-500/20 text-cyan-455 px-2 py-0.5 rounded border border-cyan-500/30">
                        Black-Scholes Calculator Loaded
                    </span>
                </div>
            </div>
        </div>
    );
}
