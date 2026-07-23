"use client";

import React, { useState } from "react";
import {
    Building2,
    Tag,
    Calendar,
    HelpCircle,
    MapPin,
    Clock,
    AlertTriangle,
    FolderOpen,
    DollarSign
} from "lucide-react";

interface TimelineEvent {
    event_id: string;
    company_id: string;
    security_id: string;
    event_category: string;
    event_subtype: string;
    announcement_timestamp: string;
    effective_date: string | null;
    filing_id: string | null;
    event_status: string;
    raw_values: any;
    estimates: any;
    actuals: any;
    surprise_metrics: any;
    market_impact: any;
    ai_summary: string | null;
}

interface CorporateTimelineProps {
    events: TimelineEvent[];
    selectedEventId: string | null;
    onSelectEvent: (event: TimelineEvent) => void;
}

export function CorporateTimeline({ events, selectedEventId, onSelectEvent }: CorporateTimelineProps) {
    const [selectedCompany, setSelectedCompany] = useState<string>("All");
    const [selectedCategory, setSelectedCategory] = useState<string>("All");
    const [selectedStatus, setSelectedStatus] = useState<string>("All");

    const companies = ["All", "INFY", "RELIANCE", "TCS", "WIPRO", "HDFCBANK"];
    const categories = ["All", "EARNINGS", "CORPORATE_ACTION", "OWNERSHIP", "INSIDE_TRADE"];
    const statuses = ["All", "DECLARED", "COMPLETED", "REVISED"];

    const filteredEvents = events.filter((evt) => {
        const matchCompany = selectedCompany === "All" || evt.company_id === selectedCompany;
        const matchCategory = selectedCategory === "All" || evt.event_category === selectedCategory;
        const matchStatus = selectedStatus === "All" || evt.event_status === selectedStatus;
        return matchCompany && matchCategory && matchStatus;
    });

    const getCategoryStyles = (category: string) => {
        switch (category.toUpperCase()) {
            case "EARNINGS":
                return "bg-emerald-500/10 text-emerald-400 border-emerald-500/20";
            case "CORPORATE_ACTION":
                return "bg-teal-500/10 text-teal-400 border-teal-500/20";
            case "OWNERSHIP":
                return "bg-purple-500/10 text-purple-400 border-purple-500/20";
            default:
                return "bg-amber-500/10 text-amber-500 border-amber-500/20";
        }
    };

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Filters Head Section */}
            <div className="border-b border-zinc-900 pb-5 mb-5 space-y-4">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                    <div>
                        <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                            <Calendar className="h-4.5 w-4.5 text-teal-450" />
                            <span>Corporate Events & Timelines</span>
                        </h3>
                        <p className="text-[10px] text-zinc-500 mt-0.5">
                            Live trackers for corporate earnings publications, merger announcements, and promoter buybacks.
                        </p>
                    </div>
                </div>

                {/* Filters Select boxes */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1 flex items-center gap-1">
                            <Building2 className="h-3 w-3 text-zinc-500" /> Ticker
                        </span>
                        <select
                            value={selectedCompany}
                            onChange={(e) => setSelectedCompany(e.target.value)}
                            className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2 py-1 text-xs text-zinc-300 outline-none"
                        >
                            {companies.map(c => <option key={c} value={c}>{c}</option>)}
                        </select>
                    </div>

                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1 flex items-center gap-1">
                            <Tag className="h-3 w-3 text-zinc-500" /> Category
                        </span>
                        <select
                            value={selectedCategory}
                            onChange={(e) => setSelectedCategory(e.target.value)}
                            className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2 py-1 text-xs text-zinc-300 outline-none"
                        >
                            {categories.map(cat => <option key={cat} value={cat}>{cat}</option>)}
                        </select>
                    </div>

                    <div>
                        <span className="block text-[8px] text-zinc-550 font-bold uppercase mb-1 flex items-center gap-1">
                            <Clock className="h-3 w-3 text-zinc-500" /> Event Status
                        </span>
                        <select
                            value={selectedStatus}
                            onChange={(e) => setSelectedStatus(e.target.value)}
                            className="w-full bg-zinc-900 border border-zinc-800 rounded-lg px-2 py-1 text-xs text-zinc-300 outline-none"
                        >
                            {statuses.map(s => <option key={s} value={s}>{s}</option>)}
                        </select>
                    </div>
                </div>
            </div>

            {/* Grid Timeline List */}
            <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                    <thead>
                        <tr className="border-b border-zinc-900 text-zinc-550 font-bold uppercase text-[9px] tracking-wider pb-3">
                            <th className="pb-3 px-2">Ticker</th>
                            <th className="pb-3 px-2">Event Category</th>
                            <th className="pb-3 px-2">Subtype</th>
                            <th className="pb-3 px-2">Filing/ID</th>
                            <th className="pb-3 px-2 text-right">Details</th>
                            <th className="pb-3 px-2 text-center">Status</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900/50">
                        {filteredEvents.map((evt) => {
                            const active = selectedEventId === evt.event_id;
                            const date = new Date(evt.announcement_timestamp);

                            return (
                                <tr
                                    key={evt.event_id}
                                    onClick={() => onSelectEvent(evt)}
                                    className={`cursor-pointer hover:bg-zinc-900/20 transition-all ${active ? "bg-teal-900/10 border-l border-teal-500" : ""
                                        }`}
                                >
                                    <td className="py-3 px-2 font-mono font-bold text-zinc-200">
                                        {evt.company_id}
                                    </td>
                                    <td className="py-3 px-2">
                                        <span className={`text-[8px] font-black border px-2 py-0.5 rounded uppercase ${getCategoryStyles(evt.event_category)}`}>
                                            {evt.event_category}
                                        </span>
                                    </td>
                                    <td className="py-3 px-2 text-zinc-400">
                                        {evt.event_subtype.replace(/_/g, " ")}
                                    </td>
                                    <td className="py-3 px-2 font-mono text-zinc-500 text-[10px]">
                                        {evt.filing_id || "N/A"}
                                    </td>
                                    <td className="py-3 px-2 text-right font-mono text-zinc-300">
                                        {evt.event_category === "EARNINGS" ? (
                                            <span className="text-emerald-450 font-semibold">
                                                Spr: {evt.surprise_metrics?.eps_surprise_pct ?? "--"}%
                                            </span>
                                        ) : (
                                            <span className="text-zinc-500">
                                                {evt.event_subtype === "CASH_DIVIDEND" ? `DPS: ${evt.raw_values?.dividend_per_share ?? "--"}` : "Declared"}
                                            </span>
                                        )}
                                    </td>
                                    <td className="py-3 px-2 text-center">
                                        <span className={`text-[8px] font-mono px-1.5 py-0.5 rounded ${evt.event_status === "COMPLETED"
                                                ? "bg-zinc-800 text-zinc-400"
                                                : "bg-teal-950 text-teal-400"
                                            }`}>
                                            {evt.event_status}
                                        </span>
                                    </td>
                                </tr>
                            );
                        })}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
