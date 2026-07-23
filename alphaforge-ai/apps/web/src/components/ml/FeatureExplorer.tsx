"use client";

import React, { useState } from "react";
import { Search, Database, Tag, Code } from "lucide-react";

interface FeatureExplorerProps {
    features: any[];
    onRefresh: () => void;
}

export function FeatureExplorer({ features, onRefresh }: FeatureExplorerProps) {
    const [search, setSearch] = useState("");

    const filtered = features.filter(f =>
        f.name.toLowerCase().includes(search.toLowerCase()) ||
        f.category.toLowerCase().includes(search.toLowerCase()) ||
        f.symbol.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex justify-between items-center sm:flex-row flex-col gap-4">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-2">
                        <Database className="h-4 w-4" />
                        <span>Feature Store Registry Explorer</span>
                    </h3>
                    <p className="text-[10px] text-zinc-500 mt-1">
                        Registered offline and online features cataloging technical returns, sentiment, volatility and macro metrics.
                    </p>
                </div>
                <button
                    onClick={onRefresh}
                    className="text-[10px] font-bold border border-zinc-800 hover:bg-zinc-900 active:bg-zinc-950 text-zinc-400 rounded-lg px-2.5 py-1"
                >
                    Scan Metadata Store
                </button>
            </div>

            {/* Search Input */}
            <div className="mt-5 relative">
                <span className="absolute inset-y-0 left-0 pl-3 flex items-center text-zinc-500 pointer-events-none">
                    <Search className="h-4 w-4" />
                </span>
                <input
                    type="text"
                    placeholder="Filter features catalog by category, symbol or formula name..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="w-full bg-zinc-905 border border-zinc-850 bg-zinc-950/60 rounded-xl py-2 pl-9 pr-4 text-xs text-zinc-300 placeholder-zinc-600 focus:outline-none focus:border-teal-500/50"
                />
            </div>

            {/* Features catalog list */}
            <div className="mt-5 max-h-56 overflow-y-auto space-y-2 pr-1">
                {filtered.length === 0 ? (
                    <div className="text-center py-6 text-xs text-zinc-650 border border-zinc-900/50 border-dashed rounded-xl">
                        No matching registered features found.
                    </div>
                ) : (
                    filtered.map((f, idx) => (
                        <div key={idx} className="flex justify-between items-center bg-zinc-900/10 border border-zinc-900/50 hover:border-zinc-800 px-4 py-3 rounded-xl hover:bg-zinc-900/20 transition-all">
                            <div className="flex items-center gap-3">
                                <span className="h-1.5 w-1.5 rounded-full bg-teal-400" />
                                <div>
                                    <div className="text-xs font-bold text-zinc-300 flex items-center gap-1.5">
                                        <span>{f.name}</span>
                                        <span className="text-[9px] font-normal text-zinc-500 bg-zinc-900 px-1 rounded">
                                            v{f.feature_version}
                                        </span>
                                    </div>
                                    <div className="text-[10px] text-zinc-500 mt-0.5 font-mono flex items-center gap-1.5">
                                        <Code className="h-3 w-3 text-zinc-650" />
                                        <span>Formula: {f.formula_definition || "Linear Direct mapping"}</span>
                                    </div>
                                </div>
                            </div>

                            <div className="flex gap-2 items-center">
                                <span className="text-[9px] uppercase font-bold px-2 py-0.5 rounded-full bg-zinc-900 text-zinc-400 border border-zinc-800 flex items-center gap-1.5">
                                    <Tag className="h-2.5 w-2.5 text-zinc-600" />
                                    <span>{f.category}</span>
                                </span>
                                <span className="text-[9px] font-mono font-bold text-teal-400 bg-teal-500/5 border border-teal-500/10 px-1.5 py-0.5 rounded">
                                    {f.symbol}
                                </span>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
