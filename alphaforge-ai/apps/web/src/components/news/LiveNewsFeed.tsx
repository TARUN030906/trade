"use client";

import React, { useState, useEffect } from "react";
import { authClient } from "../../lib/auth-client";
import {
    Newspaper,
    Search,
    Filter,
    TrendingUp,
    TrendingDown,
    AlertTriangle,
    Clock,
    ExternalLink,
    ChevronRight,
    ChevronDown,
    Brain
} from "lucide-react";

interface Article {
    id: string;
    headline: string;
    body: string;
    publisher: string;
    source: string;
    publication_time: string;
    tags: string[];
}

interface Event {
    event_id: string;
    event_type: string;
    title: string;
    summary: string;
    status: string;
    linked_articles: Article[];
    related_instruments: string[];
    related_sectors: string[];
    sentiment_evolution: { time: string; sentiment: number }[];
    impact_assessment: {
        affected_symbols: string[];
        affected_sectors: string[];
        importance: string;
        urgency_level: string;
    };
    confidence: number;
}

export function LiveNewsFeed() {
    const [events, setEvents] = useState<Event[]>([]);
    const [search, setSearch] = useState("");
    const [filterType, setFilterType] = useState<string>("ALL");
    const [selectedEventId, setSelectedEventId] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);

    async function loadNews() {
        try {
            const res = await authClient.get("/news/events");
            setEvents(res.data);
        } catch (e) {
            console.error("Failed to load news events details", e);
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadNews();
        const interval = setInterval(loadNews, 8000);
        return () => clearInterval(interval);
    }, []);

    const filteredEvents = events.filter(evt => {
        const matchesSearch = evt.title.toLowerCase().includes(search.toLowerCase()) ||
            evt.summary.toLowerCase().includes(search.toLowerCase()) ||
            evt.related_instruments.some(s => s.toLowerCase().includes(search.toLowerCase()));

        const matchesType = filterType === "ALL" || evt.event_type === filterType;
        return matchesSearch && matchesType;
    });

    const selectedEvent = events.find(e => e.event_id === selectedEventId);

    if (loading && events.length === 0) {
        return (
            <div className="flex-1 flex items-center justify-center p-8 bg-[#09090b] text-zinc-400 text-xs">
                <Newspaper className="w-5 h-5 text-indigo-400 animate-pulse mr-2" />
                Ingesting & clustering news events...
            </div>
        );
    }

    return (
        <div className="flex-1 flex bg-[#09090b] text-zinc-300 font-sans overflow-hidden">

            {/* Left Pane: Filter, Search, and Event List */}
            <div className="w-1/2 flex flex-col border-r border-zinc-805 border-zinc-800/80">

                {/* Search & Header Tool */}
                <div className="p-4 border-b border-zinc-800 space-y-3">
                    <div className="flex items-center justify-between">
                        <h3 className="text-sm font-bold text-zinc-100 uppercase tracking-wider flex items-center gap-1.5">
                            <Newspaper className="w-4 h-4 text-indigo-400" />
                            Live News Stream
                        </h3>
                        <span className="text-[10px] bg-indigo-950/45 text-indigo-400 border border-indigo-900 px-2 py-0.5 rounded font-mono">
                            REAL-TIME CLUSTERING
                        </span>
                    </div>

                    <div className="flex gap-2">
                        <div className="relative flex-1">
                            <Search className="absolute left-2.5 top-2.5 w-3.5 h-3.5 text-zinc-500" />
                            <input
                                type="text"
                                placeholder="Search symbol, headline or sector..."
                                value={search}
                                onChange={e => setSearch(e.target.value)}
                                className="w-full bg-zinc-950 border border-zinc-800 rounded px-2.5 py-1.5 pl-8 text-xs text-zinc-200 focus:outline-none focus:border-indigo-500"
                            />
                        </div>

                        <select
                            value={filterType}
                            onChange={e => setFilterType(e.target.value)}
                            className="bg-zinc-950 border border-zinc-800 text-xs text-zinc-300 py-1.5 px-2 rounded focus:outline-none"
                        >
                            <option value="ALL">All Events</option>
                            <option value="EARNINGS">Earnings</option>
                            <option value="MACROECONOMIC">Macro</option>
                            <option value="REGULATORY_EVENTS">Regulatory</option>
                            <option value="MARKET_WIDE">Market-wide</option>
                        </select>
                    </div>
                </div>

                {/* Collapsed/Grouped Clustered News Cards */}
                <div className="flex-1 overflow-y-auto p-4 space-y-4">
                    {filteredEvents.length === 0 ? (
                        <p className="text-xs text-zinc-500 italic text-center py-8">No matching clustered events detected</p>
                    ) : filteredEvents.map(evt => {
                        const isSelected = selectedEventId === evt.event_id;
                        const currentSent = evt.sentiment_evolution[evt.sentiment_evolution.length - 1]?.sentiment || 0.0;

                        return (
                            <div
                                key={evt.event_id}
                                onClick={() => setSelectedEventId(evt.event_id)}
                                className={`bg-zinc-950 border rounded-lg p-4 cursor-pointer transition-all duration-200 ${isSelected ? 'border-indigo-500 bg-zinc-900/40' : 'border-zinc-800 hover:border-zinc-700'
                                    }`}
                            >
                                <div className="flex justify-between items-start gap-2">
                                    <span className="text-[10px] bg-zinc-900 border border-zinc-800 text-zinc-400 px-2 py-0.5 rounded uppercase font-medium">
                                        {evt.event_type}
                                    </span>

                                    <div className="flex items-center gap-1.5">
                                        <span className={`text-[10px] items-center flex gap-1 font-bold ${currentSent > 0 ? 'text-emerald-400' : (currentSent < 0 ? 'text-red-400' : 'text-zinc-500')
                                            }`}>
                                            {currentSent > 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                                            {currentSent > 0 ? '+' : ''}{currentSent.toFixed(2)}
                                        </span>
                                        <span className="text-zinc-650 text-[10px] text-zinc-500">•</span>
                                        <span className={`text-[10px] font-semibold ${evt.impact_assessment.importance === 'HIGH' ? 'text-amber-400' : (evt.impact_assessment.importance === 'CRITICAL' ? 'text-rose-500' : 'text-zinc-500')
                                            }`}>
                                            {evt.impact_assessment.importance} IMPACT
                                        </span>
                                    </div>
                                </div>

                                <h4 className="text-xs font-bold text-zinc-200 mt-2 hover:text-indigo-400 transition-colors">
                                    {evt.title}
                                </h4>

                                <p className="text-[11px] text-zinc-405 text-zinc-400 mt-1 line-clamp-2">
                                    {evt.summary}
                                </p>

                                <div className="flex justify-between items-center mt-3 pt-3 border-t border-zinc-900 text-[10px]">
                                    <div className="flex gap-1">
                                        {evt.related_instruments.map(sym => (
                                            <span key={sym} className="bg-zinc-900 text-zinc-300 border border-zinc-800/80 px-1.5 py-0.5 rounded font-mono font-medium">
                                                {sym}
                                            </span>
                                        ))}
                                    </div>
                                    <span className="text-zinc-500 flex items-center gap-1 font-medium">
                                        <Clock className="w-3 h-3" />
                                        {evt.linked_articles.length} publications
                                    </span>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Right Pane: Detailed Single Market Event View */}
            <div className="w-1/2 flex flex-col overflow-y-auto p-6 bg-zinc-950/20">
                {selectedEvent ? (
                    <div className="space-y-6">
                        <div>
                            <div className="flex items-center gap-2">
                                <span className="text-[10px] bg-indigo-950/50 border border-indigo-900 text-indigo-400 px-2 py-0.5 rounded font-bold uppercase tracking-wider">
                                    {selectedEvent.status}
                                </span>
                                <span className="text-xs text-zinc-500">Event confidence: {Math.round(selectedEvent.confidence * 100)}%</span>
                            </div>
                            <h2 className="text-base font-extrabold text-zinc-100 mt-3 leading-snug">
                                {selectedEvent.title}
                            </h2>
                            <p className="text-xs text-zinc-404 text-zinc-400 leading-relaxed mt-2.5 bg-zinc-950 border border-zinc-900 p-3 rounded">
                                {selectedEvent.summary}
                            </p>
                        </div>

                        {/* Impact Cards */}
                        <div className="grid grid-cols-2 gap-4">
                            <div className="bg-zinc-900/40 border border-zinc-900 p-3.5 rounded-lg">
                                <span className="text-[10px] text-zinc-500 block uppercase font-medium">Potential Symbols Mapped</span>
                                <div className="flex flex-wrap gap-1 mt-2">
                                    {selectedEvent.related_instruments.length === 0 ? (
                                        <span className="text-[10px] text-zinc-500 italic">None</span>
                                    ) : selectedEvent.related_instruments.map(sym => (
                                        <span key={sym} className="text-[10px] bg-zinc-900 text-zinc-200 border border-zinc-800 px-2 py-0.5 rounded font-mono font-semibold">
                                            {sym}
                                        </span>
                                    ))}
                                </div>
                            </div>

                            <div className="bg-zinc-900/40 border border-zinc-900 p-3.5 rounded-lg">
                                <span className="text-[10px] text-zinc-500 block uppercase font-medium">Asset Sectors Mapped</span>
                                <div className="flex flex-wrap gap-1 mt-2">
                                    {selectedEvent.related_sectors.length === 0 ? (
                                        <span className="text-[10px] text-zinc-500 italic">None</span>
                                    ) : selectedEvent.related_sectors.map(sec => (
                                        <span key={sec} className="text-[10px] bg-zinc-900 text-zinc-200 border border-zinc-800 px-2 py-0.5 rounded font-semibold">
                                            {sec}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>

                        {/* Linked Articles and Publications List */}
                        <div>
                            <h4 className="text-xs font-bold text-zinc-400 uppercase tracking-wider mb-3">
                                Linked Sources & Timeline ({selectedEvent.linked_articles.length})
                            </h4>
                            <div className="space-y-2.5">
                                {selectedEvent.linked_articles.map((art, idx) => (
                                    <div key={idx} className="bg-zinc-950 border border-zinc-900/60 p-3 rounded-lg flex items-start justify-between gap-4">
                                        <div>
                                            <div className="flex items-center gap-2">
                                                <span className="text-[10px] font-bold text-indigo-400">{art.publisher}</span>
                                                <span className="text-[10px] text-zinc-500">•</span>
                                                <span className="text-[10px] text-zinc-500">{new Date(art.publication_time).toLocaleTimeString()}</span>
                                            </div>
                                            <h5 className="text-[11px] font-bold text-zinc-300 mt-1">{art.headline}</h5>
                                            <p className="text-[10px] text-zinc-500 leading-relaxed mt-1">{art.body}</p>
                                        </div>

                                        <a
                                            href={art.source}
                                            target="_blank"
                                            rel="noreferrer"
                                            className="text-zinc-500 hover:text-zinc-300 shrink-0 mt-0.5"
                                        >
                                            <ExternalLink className="w-3.5 h-3.5" />
                                        </a>
                                    </div>
                                ))}
                            </div>
                        </div>

                    </div>
                ) : (
                    <div className="h-full flex flex-col items-center justify-center text-center text-xs text-zinc-500 border border-dashed border-zinc-909 border-zinc-900 rounded-lg p-6">
                        <Newspaper className="w-8 h-8 text-zinc-650 text-zinc-600 mb-2" />
                        Pick an event from the feed list to view detailed cluster timelines and entity mapping.
                    </div>
                )}
            </div>

        </div>
    );
}
