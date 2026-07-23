"use client";

import React from "react";

export default function NewsPlugin() {
    return (
        <div className="flex-1 flex flex-col p-6 bg-slate-900/10 border border-white/5 rounded-2xl space-y-4">
            <div className="border-b border-white/5 pb-3">
                <h2 className="text-lg font-bold text-white uppercase tracking-wider">Market News Desk</h2>
                <p className="text-xs text-slate-450">Financial news wire, earnings reports, and macroeconomic indicators feed.</p>
            </div>

            <div className="h-96 rounded-xl border border-dashed border-white/10 flex items-center justify-center bg-slate-950/40 relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-tr from-amber-500/5 to-transparent pointer-events-none" />
                <div className="text-center space-y-2 z-10">
                    <p className="text-xs text-slate-400 font-mono">Financial News Wire & Feed (Future Integration)</p>
                    <span className="text-[10px] bg-amber-500/20 text-amber-500 px-2 py-0.5 rounded border border-amber-500/30">
                        SEC Filings Indexer
                    </span>
                </div>
            </div>
        </div>
    );
}
