"use client";

import React from "react";
import { Grid, BarChart3, PieChart } from "lucide-react";

interface ExposureHeatmapProps {
    snapshot: any;
}

export function ExposureHeatmap({ snapshot }: ExposureHeatmapProps) {
    if (!snapshot) return null;

    const sectors = snapshot.sector_exposure ?? {};
    const instruments = snapshot.instrument_exposure ?? {};
    const allocation = snapshot.asset_allocation ?? {};

    return (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            {/* Sector Exposure list */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                    <BarChart3 className="h-4 w-4 text-emerald-400" />
                    <span>Sector Exposures</span>
                </h3>
                <p className="text-xs text-zinc-500 mt-1">Allocations normalized relative to total portfolio equity</p>

                <div className="mt-6 space-y-4">
                    {Object.entries(sectors).length === 0 ? (
                        <p className="text-xs text-zinc-500 italic">No sector data available</p>
                    ) : (
                        Object.entries(sectors).map(([sec, val]: [string, any]) => {
                            const pct = val * 100;
                            const absPct = Math.min(100, Math.abs(pct));
                            return (
                                <div key={sec} className="space-y-1">
                                    <div className="flex justify-between text-xs font-medium">
                                        <span className="text-zinc-300">{sec}</span>
                                        <span className={pct >= 0 ? "text-emerald-400" : "text-rose-400"}>
                                            {pct >= 0 ? "+" : ""}{pct.toFixed(1)}%
                                        </span>
                                    </div>
                                    <div className="h-2 w-full rounded-full bg-zinc-900/60 overflow-hidden border border-zinc-800/40">
                                        <div
                                            className={`h-full rounded-full transition-all duration-500 ${pct >= 0 ? "bg-emerald-500" : "bg-rose-500"
                                                }`}
                                            style={{ width: `${absPct}%` }}
                                        />
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>
            </div>

            {/* Asset Allocations and Positions Grid */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-950/20 p-6 backdrop-blur-md">
                <h3 className="text-sm font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-2">
                    <PieChart className="h-4 w-4 text-emerald-400" />
                    <span>Asset Class Weights</span>
                </h3>
                <p className="text-xs text-zinc-500 mt-1">Absolute exposure weights across currency, equity, and options</p>

                <div className="mt-6 space-y-4">
                    {Object.entries(allocation).length === 0 ? (
                        <p className="text-xs text-zinc-500 italic">No allocation data available</p>
                    ) : (
                        Object.entries(allocation).map(([cls, val]: [string, any]) => {
                            const pct = val * 100;
                            return (
                                <div key={cls} className="space-y-1">
                                    <div className="flex justify-between text-xs font-semibold">
                                        <span className="text-zinc-400">{cls}</span>
                                        <span className="text-zinc-200">{pct.toFixed(1)}%</span>
                                    </div>
                                    <div className="h-2 w-full rounded-full bg-zinc-900/60 overflow-hidden border border-zinc-800/40">
                                        <div
                                            className="h-full bg-zinc-400 rounded-full transition-all duration-500"
                                            style={{ width: `${Math.min(100, Math.abs(pct))}%` }}
                                        />
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>

                {/* Instrument Exposure */}
                <div className="mt-6 border-t border-zinc-800/60 pt-4">
                    <h4 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-2">Instrument Weights</h4>
                    <div className="flex flex-wrap gap-2">
                        {Object.entries(instruments).map(([sym, val]: [string, any]) => {
                            const pct = val * 100;
                            return (
                                <span
                                    key={sym}
                                    className={`rounded-md px-2 py-1 text-xs border font-medium transition-colors ${pct >= 0
                                            ? "bg-emerald-500/5 text-emerald-400 border-emerald-500/10"
                                            : "bg-rose-500/5 text-rose-400 border-rose-500/10"
                                        }`}
                                >
                                    {sym}: {pct >= 0 ? "+" : ""}{pct.toFixed(1)}%
                                </span>
                            );
                        })}
                    </div>
                </div>
            </div>
        </div>
    );
}
