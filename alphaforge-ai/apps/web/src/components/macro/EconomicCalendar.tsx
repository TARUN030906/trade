"use client";

import React, { useState } from "react";
import {
    Calendar,
    Filter,
    AlertTriangle,
    MapPin,
    TrendingUp,
    Sliders,
    Clock,
    ChevronRight,
    Activity,
    UserCheck
} from "lucide-react";

interface CalendarEvent {
    event_id: string;
    event_type: string;
    country: string;
    region: string;
    scheduled_timestamp: string;
    release_timestamp: string | null;
    previous_value: number | null;
    consensus_estimate: number | null;
    actual_value: number | null;
    surprise_index: number | null;
    importance_level: string;
    affected_asset_classes: string[];
    market_impact: {
        volatility_score?: number;
        forex_pips?: number;
        equity_shock_pct?: number;
    };
}

interface EconomicCalendarProps {
    events: CalendarEvent[];
    onSelectEvent: (event: CalendarEvent) => void;
}

export function EconomicCalendar({ events, onSelectEvent }: EconomicCalendarProps) {
    const [selectedCountry, setSelectedCountry] = useState<string>("All");
    const [selectedImportance, setSelectedImportance] = useState<string>("All");
    const [selectedCategory, setSelectedCategory] = useState<string>("All");
    const [viewType, setViewType] = useState<"DAILY" | "WEEKLY" | "MONTHLY">("WEEKLY");

    const countries = ["All", "United States", "India", "European Union", "United Kingdom", "Japan", "China", "Australia"];
    const importances = ["All", "HIGH", "MEDIUM", "LOW"];
    const categories = ["All", "GDP", "CPI", "Inflation", "PMI", "UNEMPLOYMENT", "Retail Sales"];

    const filteredEvents = events.filter(evt => {
        const matchCountry = selectedCountry === "All" || evt.country === selectedCountry;
        const matchImportance = selectedImportance === "All" || evt.importance_level === selectedImportance;
        const matchCategory = selectedCategory === "All" || evt.event_type.toUpperCase().includes(selectedCategory.toUpperCase());
        return matchCountry && matchImportance && matchCategory;
    });

    const getImportanceStyles = (lvl: string) => {
        switch (lvl.toUpperCase()) {
            case "HIGH":
                return "bg-rose-500/10 text-rose-400 border-rose-550/20";
            case "MEDIUM":
                return "bg-amber-500/10 text-amber-400 border-amber-550/20";
            default:
                return "bg-zinc-800 text-zinc-400 border-zinc-700/20";
        }
    };

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Header controls & Filters */}
            <div className="flex flex-col gap-4 border-b border-zinc-900 pb-5 mb-5">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                    <div>
                        <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                            <Calendar className="h-4.5 w-4.5 text-emerald-400" />
                            <span>Economic Calendar Feed</span>
                        </h3>
                        <p className="text-[10px] text-zinc-500 mt-0.5">
                            Timezone-aware macro scheduled releases, surveys, and live surprises index.
                        </p>
                    </div>

                    {/* Daily/Weekly/Monthly Switcher */}
                    <div className="flex bg-zinc-900/50 p-1 rounded-xl border border-zinc-800">
                        {["DAILY", "WEEKLY", "MONTHLY"].map((v) => (
                            <button
                                key={v}
                                onClick={() => setViewType(v as any)}
                                className={`px-3 py-1 text-[9px] font-black rounded-lg transition-all ${viewType === v ? "bg-emerald-500 text-zinc-950" : "text-zinc-400 hover:text-zinc-200"
                                    }`}
                            >
                                {v}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Triple Filters Row */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-3 border-t border-zinc-900/40">
                    {/* Country */}
                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1.5 flex items-center gap-1">
                            <MapPin className="h-3 w-3 text-zinc-500" /> Country Filters
                        </span>
                        <select
                            value={selectedCountry}
                            onChange={(e) => setSelectedCountry(e.target.value)}
                            className="w-full bg-zinc-900/50 border border-zinc-805 hover:border-zinc-800 rounded-lg px-2.5 py-1 text-[10px] text-zinc-300 outline-none"
                        >
                            {countries.map(c => <option key={c} value={c}>{c}</option>)}
                        </select>
                    </div>

                    {/* Importance */}
                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1.5 flex items-center gap-1">
                            <AlertTriangle className="h-3 w-3 text-zinc-500" /> Risk Importance
                        </span>
                        <select
                            value={selectedImportance}
                            onChange={(e) => setSelectedImportance(e.target.value)}
                            className="w-full bg-zinc-900/50 border border-zinc-805 hover:border-zinc-800 rounded-lg px-2.5 py-1 text-[10px] text-zinc-300 outline-none"
                        >
                            {importances.map(i => <option key={i} value={i}>{i}</option>)}
                        </select>
                    </div>

                    {/* Category */}
                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1.5 flex items-center gap-1">
                            <Sliders className="h-3 w-3 text-zinc-500" /> Category Filters
                        </span>
                        <select
                            value={selectedCategory}
                            onChange={(e) => setSelectedCategory(e.target.value)}
                            className="w-full bg-zinc-900/50 border border-zinc-805 hover:border-zinc-800 rounded-lg px-2.5 py-1 text-[10px] text-zinc-300 outline-none"
                        >
                            {categories.map(cat => <option key={cat} value={cat}>{cat}</option>)}
                        </select>
                    </div>
                </div>
            </div>

            {/* Events Table / Timeline List */}
            <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                    <thead>
                        <tr className="border-b border-zinc-900 text-zinc-500 font-bold uppercase text-[9px] tracking-wider">
                            <th className="pb-3 text-center w-12">Time</th>
                            <th className="pb-3 px-3">Country</th>
                            <th className="pb-3 px-3">Indicator Event</th>
                            <th className="pb-3 text-center">Importance</th>
                            <th className="pb-3 text-right">Actual</th>
                            <th className="pb-3 text-right">Consensus</th>
                            <th className="pb-3 text-right">Prior</th>
                            <th className="pb-3 text-right">Surprise</th>
                            <th className="pb-3 text-center w-10">Select</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900/50">
                        {filteredEvents.length === 0 ? (
                            <tr>
                                <td colSpan={9} className="py-8 text-center text-zinc-550 text-[10px] font-mono">
                                    No upcoming macroeconomic events found matching criteria.
                                </td>
                            </tr>
                        ) : (
                            filteredEvents.map((evt) => {
                                const date = new Date(evt.scheduled_timestamp);
                                const timeString = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                                const surprise = evt.surprise_index;
                                const surpriseColor = surprise && surprise > 0
                                    ? "text-emerald-450 font-bold"
                                    : surprise && surprise < 0
                                        ? "text-rose-455 font-bold"
                                        : "text-zinc-400";

                                return (
                                    <tr key={evt.event_id} className="hover:bg-zinc-900/30 group transition-all">
                                        <td className="py-3.5 text-center font-mono text-[10px] text-zinc-400">
                                            {timeString}
                                        </td>
                                        <td className="py-3.5 px-3 font-semibold text-zinc-300">
                                            {evt.country}
                                        </td>
                                        <td className="py-3.5 px-3">
                                            <span className="block text-zinc-200 group-hover:text-emerald-450 transition-colors">
                                                {evt.event_type}
                                            </span>
                                            <span className="block text-[9px] text-zinc-650 mt-0.5">
                                                {evt.region || "Global"}
                                            </span>
                                        </td>
                                        <td className="py-3.5 text-center">
                                            <span className={`text-[8px] font-black uppercase px-2 py-0.5 rounded border ${getImportanceStyles(evt.importance_level)}`}>
                                                {evt.importance_level}
                                            </span>
                                        </td>
                                        <td className="py-3.5 text-right font-mono text-zinc-200 text-[11px] font-semibold">
                                            {evt.actual_value !== null ? `${evt.actual_value}%` : "--"}
                                        </td>
                                        <td className="py-3.5 text-right font-mono text-[11px] text-zinc-450">
                                            {evt.consensus_estimate !== null ? `${evt.consensus_estimate}%` : "--"}
                                        </td>
                                        <td className="py-3.5 text-right font-mono text-[11px] text-zinc-500">
                                            {evt.previous_value !== null ? `${evt.previous_value}%` : "--"}
                                        </td>
                                        <td className={`py-3.5 text-right font-mono text-[11px] ${surpriseColor}`}>
                                            {surprise !== null ? (surprise > 0 ? `+${surprise.toFixed(2)}` : surprise.toFixed(2)) : "--"}
                                        </td>
                                        <td className="py-3.5 text-center">
                                            <button
                                                onClick={() => onSelectEvent(evt)}
                                                className="p-1 rounded bg-zinc-900 group-hover:bg-zinc-800 text-zinc-500 group-hover:text-zinc-300 transition-all"
                                            >
                                                <ChevronRight className="h-3.5 w-3.5" />
                                            </button>
                                        </td>
                                    </tr>
                                );
                            })
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
