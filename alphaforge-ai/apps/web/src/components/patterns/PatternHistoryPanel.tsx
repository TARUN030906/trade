"use client";

import React, { useState, useEffect } from "react";
import { authClient } from "../../lib/auth-client";
import { DetectedPattern } from "../chart/PatternOverlay";
import {
    Flame,
    Search,
    SlidersHorizontal,
    CheckCircle2,
    XOctagon,
    AlertTriangle,
    TrendingUp,
    Percent
} from "lucide-react";

interface PatternHistoryPanelProps {
    symbol: string;
    timeframe: string;
}

export function PatternHistoryPanel({ symbol, timeframe }: PatternHistoryPanelProps) {
    const [patterns, setPatterns] = useState<DetectedPattern[]>([]);
    const [stats, setStats] = useState<any>(null);
    const [search, setSearch] = useState("");
    const [minConfidence, setMinConfidence] = useState(50);
    const [typeFilter, setTypeFilter] = useState("all"); // all, candlestick, chart, breakout, structure
    const [loading, setLoading] = useState(false);

    async function loadData() {
        setLoading(true);
        try {
            const [patRes, statsRes] = await Promise.all([
                authClient.get("/patterns/latest", { params: { symbol, timeframe } }),
                authClient.get("/patterns/stats")
            ]);
            setPatterns(patRes.data || []);
            setStats(statsRes.data || null);
        } catch (e) {
            console.error("Failed to load pattern records", e);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadData();
        // Auto-refresh stats every 10 seconds
        const interval = setInterval(loadData, 10000);
        return () => clearInterval(interval);
    }, [symbol, timeframe]);

    // Filtering logic
    const filteredPatterns = patterns.filter((pat) => {
        const matchesSearch = pat.pattern_name.toLowerCase().includes(search.toLowerCase());
        const matchesConfidence = pat.confidence_score * 100 >= minConfidence;
        const matchesType = typeFilter === "all" || pat.pattern_type === typeFilter;
        return matchesSearch && matchesConfidence && matchesType;
    });

    return (
        <div className="flex flex-col h-full bg-[#121214] border-l border-zinc-800 text-zinc-200 w-80">
            {/* Header & Overall Stats */}
            <div className="p-4 border-b border-zinc-800 bg-[#161619]">
                <h3 className="text-sm font-semibold tracking-wide text-zinc-100 flex items-center gap-2 uppercase">
                    <Flame className="w-4 h-4 text-emerald-400" />
                    Pattern Intelligence
                </h3>

                {stats && (
                    <div className="grid grid-cols-3 gap-2 mt-3 pt-3 border-t border-zinc-800/80 text-center">
                        <div className="bg-zinc-900/60 p-2 rounded">
                            <span className="text-[10px] text-zinc-400 block uppercase">Win Rate</span>
                            <span className="text-xs font-bold text-emerald-400 flex items-center justify-center gap-0.5 mt-0.5">
                                {Math.round(stats.win_rate * 100)}<Percent className="w-3 h-3" />
                            </span>
                        </div>
                        <div className="bg-zinc-900/60 p-2 rounded">
                            <span className="text-[10px] text-zinc-400 block uppercase">Total</span>
                            <span className="text-xs font-bold text-zinc-100 mt-0.5 block">
                                {stats.total_occurrences}
                            </span>
                        </div>
                        <div className="bg-zinc-900/60 p-2 rounded">
                            <span className="text-[10px] text-zinc-400 block uppercase">Avg Dur</span>
                            <span className="text-xs font-bold text-zinc-300 mt-0.5 block">
                                {stats.average_duration_candles}c
                            </span>
                        </div>
                    </div>
                )}
            </div>

            {/* Control panel filters */}
            <div className="p-3 border-b border-zinc-860 space-y-3 bg-[#131316]">
                {/* Search */}
                <div className="relative">
                    <Search className="absolute left-2 top-2.5 w-3.5 h-3.5 text-zinc-500" />
                    <input
                        type="text"
                        placeholder="Search pattern..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        className="w-full pl-8 pr-3 py-1.5 bg-zinc-900 text-xs border border-zinc-800 rounded focus:outline-none focus:border-zinc-700 placeholder-zinc-500"
                    />
                </div>

                {/* Filters */}
                <div className="flex gap-2">
                    <select
                        value={typeFilter}
                        onChange={(e) => setTypeFilter(e.target.value)}
                        className="flex-1 bg-zinc-900 text-[11px] border border-zinc-800 rounded px-2 py-1 focus:outline-none"
                    >
                        <option value="all">All Types</option>
                        <option value="candlestick">Candlesticks</option>
                        <option value="chart">Chart Patterns</option>
                        <option value="breakout">Breakouts</option>
                        <option value="structure">Structures</option>
                    </select>

                    <div className="flex items-center gap-1.5 bg-zinc-900 px-2 py-1 border border-zinc-800 rounded text-[11px]">
                        <SlidersHorizontal className="w-3.5 h-3.5 text-zinc-400" />
                        <input
                            type="range"
                            min="30"
                            max="90"
                            value={minConfidence}
                            onChange={(e) => setMinConfidence(Number(e.target.value))}
                            className="w-12 h-1 bg-zinc-700 rounded-lg appearance-none cursor-pointer"
                        />
                        <span className="text-[10px] text-zinc-400">{minConfidence}%</span>
                    </div>
                </div>
            </div>

            {/* Timeline List */}
            <div className="flex-1 overflow-y-auto p-3 space-y-3 select-none">
                {loading && patterns.length === 0 ? (
                    <div className="text-center py-6 text-zinc-500 text-xs">Scanning signals...</div>
                ) : filteredPatterns.length === 0 ? (
                    <div className="text-center py-6 text-zinc-550 text-xs">No matching patterns found</div>
                ) : (
                    filteredPatterns.map((pat) => {
                        const isBull = pat.pattern_name.toLowerCase().includes("bull") ||
                            pat.pattern_name.toLowerCase().includes("morning") ||
                            pat.pattern_name.toLowerCase().includes("hammer") ||
                            pat.pattern_name.toLowerCase().includes("bottom");

                        return (
                            <div
                                key={pat.id}
                                className="bg-zinc-900/40 hover:bg-zinc-900/80 border border-zinc-800/80 rounded p-3 transition-colors duration-150 relative overflow-hidden group"
                            >
                                {/* Lateral accent color bar */}
                                <div className={`absolute left-0 top-0 bottom-0 w-1 ${isBull ? 'bg-emerald-500' : 'bg-red-500'}`} />

                                <div className="flex justify-between items-start pl-1">
                                    <div>
                                        <h4 className="text-xs font-bold text-zinc-100">{pat.pattern_name}</h4>
                                        <span className="text-[9px] text-zinc-400 tracking-wide block uppercase mt-0.5">
                                            {pat.pattern_type} • Index {pat.start_index}-{pat.end_index}
                                        </span>
                                    </div>

                                    {/* Confidence gauge pill */}
                                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded leading-none ${isBull ? 'bg-emerald-950/80 text-emerald-400' : 'bg-red-950/80 text-red-400'
                                        }`}>
                                        {Math.round(pat.confidence_score * 100)}%
                                    </span>
                                </div>

                                {/* Score meters */}
                                <div className="grid grid-cols-2 gap-2 mt-3 pt-2 border-t border-zinc-800/50 text-[10px]">
                                    <div className="flex items-center justify-between">
                                        <span className="text-zinc-500">Quality:</span>
                                        <span className="font-semibold text-zinc-300">{Math.round(pat.quality_score * 100)}%</span>
                                    </div>
                                    <div className="flex items-center justify-between">
                                        <span className="text-zinc-500">Strength:</span>
                                        <span className="font-semibold text-zinc-300">{Math.round(pat.strength_score * 100)}%</span>
                                    </div>
                                </div>

                                {/* Risk notes / warning alerts */}
                                {pat.risk_notes && pat.risk_notes.length > 0 && (
                                    <div className="bg-amber-950/30 border border-amber-900/30 rounded p-1.5 mt-2.5 flex items-start gap-1 text-[9px] text-amber-300">
                                        <AlertTriangle className="w-3.5 h-3.5 shrink-0 text-amber-400" />
                                        <span>{pat.risk_notes[0]}</span>
                                    </div>
                                )}
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
}
