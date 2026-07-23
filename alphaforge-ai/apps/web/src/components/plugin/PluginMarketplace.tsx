"use client";

import React, { useState } from "react";
import { Download, Sparkles, Star, Search, ShieldCheck, Zap } from "lucide-react";

interface PluginCatalogItem {
    plugin_id: string;
    name: string;
    description: string;
    author: string;
    rating: number;
    category: string;
    price: string;
    version: string;
    granted_capabilities: string[];
    active_permissions: Record<string, any>;
}

interface PluginMarketplaceProps {
    catalog: PluginCatalogItem[];
    onInstall: (plugin: PluginCatalogItem) => void;
    installedIds: string[];
}

export function PluginMarketplace({ catalog, onInstall, installedIds }: PluginMarketplaceProps) {
    const [filterCategory, setFilterCategory] = useState<string>("ALL");
    const [searchQuery, setSearchQuery] = useState<string>("");

    const categories = ["ALL", "Chart Indicator", "Market Data Connector", "Broker Connector", "AI Agent"];

    const filtered = catalog.filter((item) => {
        const matchesCat = filterCategory === "ALL" || item.category === filterCategory;
        const matchesSearch = item.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
            item.description.toLowerCase().includes(searchQuery.toLowerCase());
        return matchesCat && matchesSearch;
    });

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-5">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-3 flex justify-between items-center">
                <div>
                    <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                        <Sparkles className="h-4 w-4 text-teal-400" />
                        <span>Developer Extension Marketplace</span>
                    </h3>
                    <p className="text-[10px] text-zinc-550 mt-1">
                        Discover verified third-party chart overlays, transaction execution engines, and risk monitors.
                    </p>
                </div>
            </div>

            {/* Filters & Search */}
            <div className="flex flex-col md:flex-row gap-3">
                <div className="relative flex-1">
                    <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-zinc-500" />
                    <input
                        type="text"
                        className="w-full bg-zinc-900 border border-zinc-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-zinc-200 placeholder-zinc-600 outline-none focus:border-teal-500"
                        placeholder="Search verified extensions..."
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                    />
                </div>

                <div className="flex gap-1.5 overflow-x-auto pb-1">
                    {categories.map((cat) => (
                        <button
                            key={cat}
                            onClick={() => setFilterCategory(cat)}
                            className={`text-[9px] font-bold px-3 py-1.5 rounded-lg border font-mono transition-all whitespace-nowrap ${filterCategory === cat
                                    ? "bg-teal-500/10 border-teal-500/30 text-teal-400"
                                    : "bg-zinc-950/30 border-zinc-900 text-zinc-400 hover:text-zinc-300"
                                }`}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            </div>

            {/* List cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {filtered.map((item) => {
                    const isInstalled = installedIds.includes(item.plugin_id);

                    return (
                        <div
                            key={item.plugin_id}
                            className="bg-zinc-900/40 border border-zinc-900 rounded-xl p-4 flex flex-col justify-between hover:border-zinc-800 transition-all space-y-4"
                        >
                            <div className="space-y-2">
                                <div className="flex justify-between items-start gap-2">
                                    <div>
                                        <span className="text-[8px] font-bold text-zinc-550 uppercase tracking-widest font-mono">
                                            {item.category}
                                        </span>
                                        <h4 className="text-xs font-bold text-zinc-200 mt-0.5 leading-tight">{item.name}</h4>
                                    </div>
                                    <span className="text-[10px] font-bold text-teal-400 bg-teal-950/40 px-2 py-0.5 rounded border border-teal-505/20 shrink-0 font-mono">
                                        {item.price}
                                    </span>
                                </div>

                                <p className="text-[10px] text-zinc-450 leading-relaxed">{item.description}</p>

                                {/* Capabilities list badges */}
                                <div className="flex flex-wrap gap-1 mt-1">
                                    {item.granted_capabilities.map((cap) => (
                                        <span
                                            key={cap}
                                            className="text-[7.5px] font-black font-mono bg-zinc-950/70 text-zinc-400 border border-zinc-850 px-1.5 py-0.5 rounded tracking-wide uppercase"
                                        >
                                            {cap.replace(/_API/g, "")}
                                        </span>
                                    ))}
                                </div>
                            </div>

                            {/* Bot panel */}
                            <div className="flex justify-between items-center border-t border-zinc-900 pt-3">
                                <div className="flex items-center gap-2">
                                    <div className="flex items-center gap-0.5 text-amber-500 text-[10px] font-bold">
                                        <Star className="h-3 w-3 fill-amber-500" />
                                        <span>{item.rating}</span>
                                    </div>
                                    <span className="text-[9px] text-zinc-600 font-mono">by {item.author}</span>
                                </div>

                                <button
                                    onClick={() => onInstall(item)}
                                    disabled={isInstalled}
                                    className={`px-3 py-1 rounded-lg font-bold text-[9px] flex items-center gap-1 transition-all ${isInstalled
                                            ? "bg-zinc-905 border border-zinc-850 text-emerald-400 cursor-not-allowed"
                                            : "bg-teal-500 hover:bg-teal-650 text-zinc-950"
                                        }`}
                                >
                                    {isInstalled ? (
                                        <>
                                            <ShieldCheck className="h-3 w-3 text-emerald-400" />
                                            <span>Active</span>
                                        </>
                                    ) : (
                                        <>
                                            <Download className="h-3 w-3 text-zinc-950" />
                                            <span>Deploy</span>
                                        </>
                                    )}
                                </button>
                            </div>

                        </div>
                    );
                })}

                {filtered.length === 0 && (
                    <div className="col-span-2 text-center py-6 text-zinc-600 font-mono text-[10px]">
                        No marketplace plugins found matching query indicators.
                    </div>
                )}
            </div>

        </div>
    );
}
