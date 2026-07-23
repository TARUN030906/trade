"use client";

import React, { useEffect, useState } from "react";
import { X, Search, Check, Sliders, BarChart2 } from "lucide-react";
import { authClient } from "../../lib/auth-client";

interface IndicatorItem {
    id: string;
    name: string;
    category: string;
    params: Record<string, any>;
}

interface IndicatorRegistryModalProps {
    isOpen: boolean;
    onClose: () => void;
    activeOverlays: string[];
    onToggleOverlay: (overlayId: string) => void;
}

export default function IndicatorRegistryModal({
    isOpen,
    onClose,
    activeOverlays,
    onToggleOverlay,
}: IndicatorRegistryModalProps) {
    const [indicators, setIndicators] = useState<IndicatorItem[]>([]);
    const [searchTerm, setSearchTerm] = useState("");
    const [selectedCategory, setSelectedCategory] = useState<string>("all");

    useEffect(() => {
        if (!isOpen) return;
        async function loadRegistry() {
            try {
                const response = await authClient.get("/workspace/ta/registry");
                const list = Object.entries(response.data).map(([id, meta]: [string, any]) => ({
                    id,
                    name: meta.name,
                    category: meta.category,
                    params: meta.params,
                }));
                // Inject built-in client indicators
                const final = [
                    ...list,
                    { id: "options", name: "Option Walls (Call/Put Open Interest)", category: "volume", params: {} },
                    { id: "sr", name: "Support/Resistance Clusters", category: "supply_demand", params: {} },
                    { id: "ai", name: "AlphaForge AI Buy/Sell Insights", category: "ai", params: {} },
                ];
                setIndicators(final);
            } catch (err) {
                // Fallback options
                setIndicators([
                    { id: "sma_fast", name: "Fast Simple Moving Average (14)", category: "trend", params: {} },
                    { id: "sma_slow", name: "Slow Simple Moving Average (50)", category: "trend", params: {} },
                    { id: "ema20", name: "Exponential Moving Average (20)", category: "trend", params: {} },
                    { id: "options", name: "Option Walls (Call/Put Open Interest)", category: "volume", params: {} },
                    { id: "sr", name: "Support/Resistance Clusters", category: "supply_demand", params: {} },
                    { id: "ai", name: "AlphaForge AI Buy/Sell Insights", category: "ai", params: {} },
                ]);
            }
        }
        loadRegistry();
    }, [isOpen]);

    if (!isOpen) return null;

    const categories = ["all", "trend", "momentum", "volatility", "volume", "supply_demand", "ai"];

    const filtered = indicators.filter((ind) => {
        const matchesSearch = ind.name.toLowerCase().includes(searchTerm.toLowerCase());
        const matchesCategory = selectedCategory === "all" || ind.category === selectedCategory;
        return matchesSearch && matchesCategory;
    });

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
            <div className="w-full max-w-lg rounded-xl border border-slate-800 bg-slate-900 shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-150">

                {/* Header */}
                <div className="flex items-center justify-between border-b border-slate-850 px-5 py-4 bg-slate-950/20">
                    <div className="flex items-center gap-2">
                        <BarChart2 className="h-5 w-5 text-indigo-400" />
                        <h2 className="text-base font-semibold text-slate-100">Technical Indicators & Overlays</h2>
                    </div>
                    <button
                        onClick={onClose}
                        className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-white transition"
                    >
                        <X className="h-5 w-5" />
                    </button>
                </div>

                {/* Search */}
                <div className="p-4 border-b border-slate-850 bg-slate-950/10">
                    <div className="relative">
                        <Search className="absolute left-3 top-2.5 h-4.5 w-4.5 text-slate-500" />
                        <input
                            type="text"
                            placeholder="Search indicators (e.g. SMA, RSI, Cloud)..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="w-full rounded-lg border border-slate-850 bg-slate-950 text-slate-200 pl-10 pr-4 py-2 text-sm focus:border-indigo-500 focus:outline-none"
                        />
                    </div>

                    {/* Categories Tab Selectors */}
                    <div className="mt-3 flex flex-wrap gap-1.5">
                        {categories.map((cat) => (
                            <button
                                key={cat}
                                onClick={() => setSelectedCategory(cat)}
                                className={`rounded-md px-2.5 py-1 text-xs font-semibold uppercase tracking-wider transition ${selectedCategory === cat
                                        ? "bg-indigo-600 text-white"
                                        : "bg-slate-850 text-slate-400 hover:bg-slate-800"
                                    }`}
                            >
                                {cat}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Indicators List */}
                <div className="max-h-[300px] overflow-y-auto p-4 space-y-1.5">
                    {filtered.length === 0 ? (
                        <div className="text-center py-8 text-sm text-slate-500">
                            No matching indicators found. Try another search.
                        </div>
                    ) : (
                        filtered.map((ind) => {
                            const isActive = activeOverlays.includes(ind.id);
                            return (
                                <div
                                    key={ind.id}
                                    onClick={() => onToggleOverlay(ind.id)}
                                    className={`flex items-center justify-between rounded-lg px-4 py-3 cursor-pointer border border-transparent transition ${isActive
                                            ? "bg-indigo-950/20 border-indigo-500/35 hover:bg-indigo-950/30"
                                            : "bg-slate-950/20 hover:bg-slate-800/40 hover:border-slate-800"
                                        }`}
                                >
                                    <div>
                                        <div className="text-sm font-medium text-slate-100">{ind.name}</div>
                                        <div className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold">
                                            {ind.category}
                                        </div>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        {isActive ? (
                                            <div className="rounded-full bg-indigo-500 p-1 text-white">
                                                <Check className="h-3.5 w-3.5" />
                                            </div>
                                        ) : (
                                            <div className="rounded-full bg-slate-800 p-1 text-slate-550 border border-slate-700">
                                                <span className="block h-3.5 w-3.5" />
                                            </div>
                                        )}
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>

                {/* Footer */}
                <div className="border-t border-slate-850 px-5 py-3.5 bg-slate-950/25 flex items-center justify-between text-xs text-slate-400">
                    <span>Active Overlays: {activeOverlays.length} selected</span>
                    <button
                        onClick={onClose}
                        className="rounded-lg bg-slate-800 hover:bg-slate-700 px-4 py-2 font-semibold text-slate-200 transition"
                    >
                        Close
                    </button>
                </div>
            </div>
        </div>
    );
}
