"use client";

import React, { useState, useEffect } from "react";
import { CorporateTimeline } from "@/components/corporate/CorporateTimeline";
import { EarningsDashboard } from "@/components/corporate/EarningsDashboard";
import { ActionsDashboard } from "@/components/corporate/ActionsDashboard";
import { OwnershipViewer } from "@/components/corporate/OwnershipViewer";
import { ImpactViewer } from "@/components/corporate/ImpactViewer";
import { TranscriptExplorer } from "@/components/corporate/TranscriptExplorer";
import { Building2, RefreshCw, Sparkles, MessageSquare, ShieldAlert } from "lucide-react";

export default function CorporateWorkspacePage() {
    const [events, setEvents] = useState<any[]>([]);
    const [selectedEvent, setSelectedEvent] = useState<any | null>(null);
    const [tickerInput, setTickerInput] = useState<string>("INFY");
    const [activeTicker, setActiveTicker] = useState<string>("INFY");

    const [aiExplanation, setAiExplanation] = useState<any | null>(null);

    const [loading, setLoading] = useState(false);
    const [aiLoading, setAiLoading] = useState(false);

    useEffect(() => {
        fetchTimeline();
    }, [activeTicker]);

    const fetchTimeline = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/corporate/timeline?company_id=${activeTicker}`);
            if (res.ok) {
                const data = await res.json();
                setEvents(data);
                if (data.length > 0) {
                    setSelectedEvent(data[0]);
                } else {
                    setSelectedEvent(null);
                }
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const handleExplainEvent = async (evt: any) => {
        setAiLoading(true);
        try {
            const res = await fetch("/api/corporate/ai/summary", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    company_id: evt.company_id,
                    event_category: evt.event_category
                })
            });
            if (res.ok) {
                const data = await res.json();
                setAiExplanation(data);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setAiLoading(false);
        }
    };

    const handleSearchSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (tickerInput.trim()) {
            setActiveTicker(tickerInput.trim().toUpperCase());
            setAiExplanation(null);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">

            {/* Target Banner Header */}
            <div className="flex flex-col md:flex-row justify-between items-start gap-4 border-b border-zinc-900 pb-6 mb-8">
                <div>
                    <span className="bg-teal-900/30 text-teal-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-teal-500/20">
                        Corporate Actions, Earnings & Connected Event Graph
                    </span>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Building2 className="h-6 w-6 text-teal-405 text-teal-400" />
                        <span>Corporate Intelligence Platform</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Tracks key dividend declarations, stock splits, revenue surprises, promoter holdings shifts, and simulations of volatility shocks.
                    </p>
                </div>

                {/* Ticker Search Box form */}
                <form onSubmit={handleSearchSubmit} className="flex bg-zinc-900 border border-zinc-800 p-1.5 rounded-xl gap-2 shrink-0">
                    <input
                        type="text"
                        value={tickerInput}
                        onChange={(e) => setTickerInput(e.target.value)}
                        placeholder="Search Company Ticker..."
                        className="bg-transparent text-xs text-zinc-200 outline-none px-3 font-mono placeholder-zinc-650 w-36 uppercase"
                    />
                    <button
                        type="submit"
                        className="bg-teal-500 hover:bg-teal-600 font-bold px-3 py-1.5 rounded-lg text-[10px] text-zinc-950 transition-all"
                    >
                        Analyze
                    </button>
                </form>
            </div>

            {loading ? (
                <div className="flex flex-col items-center justify-center h-96 gap-3">
                    <div className="h-8 w-8 animate-spin rounded-full border-2 border-teal-505 border-t-transparent border-teal-500" />
                    <span className="text-zinc-550 text-xs font-mono">Loading company registers...</span>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Main sections grid - 2 columns */}
                    <div className="lg:col-span-2 space-y-6">

                        <CorporateTimeline
                            events={events}
                            selectedEventId={selectedEvent?.event_id || null}
                            onSelectEvent={(evt) => {
                                setSelectedEvent(evt);
                                setAiExplanation(null);
                            }}
                        />

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <EarningsDashboard companyId={activeTicker} />
                            <ActionsDashboard companyId={activeTicker} />
                        </div>

                        <OwnershipViewer companyId={activeTicker} />

                    </div>

                    {/* Right sidebar column section: AI summaries & volatility shocks */}
                    <div className="space-y-6">

                        {/* AI explanations panel card */}
                        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-5 backdrop-blur-md">
                            <div className="flex items-center gap-2 border-b border-zinc-900 pb-3 mb-4">
                                <Sparkles className="h-4.5 w-4.5 text-emerald-450" />
                                <h3 className="text-xs font-bold text-zinc-200 uppercase tracking-widest">
                                    Intelligence Commentary Hub
                                </h3>
                            </div>

                            {selectedEvent ? (
                                <div className="space-y-4">
                                    {/* Event Meta parameter */}
                                    <div className="bg-zinc-900/40 border border-zinc-900 p-3 rounded-lg flex justify-between items-baseline">
                                        <span className="text-[11px] font-bold text-zinc-300">
                                            {selectedEvent.company_id} {selectedEvent.event_category}
                                        </span>
                                        <span className="text-[9px] font-mono text-zinc-550">
                                            Status: {selectedEvent.event_status}
                                        </span>
                                    </div>

                                    <button
                                        onClick={() => handleExplainEvent(selectedEvent)}
                                        disabled={aiLoading}
                                        className="w-full bg-emerald-500 hover:bg-emerald-600 text-zinc-950 font-bold py-1.5 rounded-lg text-[10px] flex items-center justify-center gap-1.5 transition-all"
                                    >
                                        <MessageSquare className="h-3 w-3" />
                                        <span>Generate AI Sentiment & Risks</span>
                                    </button>

                                    {aiExplanation && (
                                        <div className="bg-zinc-900/50 border border-emerald-500/20 border-l-2 border-l-emerald-500/40 p-4 rounded-xl space-y-3">
                                            <div>
                                                <span className="text-[9px] font-bold text-emerald-450 uppercase tracking-widest block">AI Narrative Summary</span>
                                                <p className="text-[11px] text-zinc-300 leading-relaxed mt-1">
                                                    {aiExplanation.narrative}
                                                </p>
                                            </div>

                                            <div className="grid grid-cols-2 gap-3 pt-2.5 border-t border-zinc-900">
                                                <div>
                                                    <span className="text-[8px] text-zinc-550 font-bold uppercase tracking-wider block">Outlook Sentiment</span>
                                                    <span className="text-[10px] font-mono text-emerald-455 font-bold mt-1 block">
                                                        {aiExplanation.management_sentiment}
                                                    </span>
                                                </div>

                                                <div>
                                                    <span className="text-[8px] text-zinc-550 font-bold uppercase tracking-wider block">Corporate Risk Weight</span>
                                                    <span className="text-[10px] font-mono text-rose-455 font-bold mt-1 block">
                                                        {aiExplanation.corporate_risk_score} / 10
                                                    </span>
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <div className="py-8 text-center text-zinc-550 text-[10px] font-mono border border-dashed border-zinc-900 rounded-lg">
                                    Select an event in the timeline grid, then context query.
                                </div>
                            )}
                        </div>

                        <ImpactViewer
                            companyId={activeTicker}
                            impact={selectedEvent?.market_impact || null}
                        />

                        <TranscriptExplorer companyId={activeTicker} />

                    </div>
                </div>
            )}
        </div>
    );
}
