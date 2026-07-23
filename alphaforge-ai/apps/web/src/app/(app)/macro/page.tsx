"use client";

import React, { useState, useEffect } from "react";
import { EconomicCalendar } from "@/components/macro/EconomicCalendar";
import { CountryDashboard } from "@/components/macro/CountryDashboard";
import { ImpactExplorer } from "@/components/macro/ImpactExplorer";
import { MacroDashboard } from "@/components/macro/MacroDashboard";
import { Globe, RefreshCw, AlertCircle, FileText, CheckCircle2 } from "lucide-react";

export default function MacroIntelligencePage() {
    const [events, setEvents] = useState<any[]>([]);
    const [selectedEvent, setSelectedEvent] = useState<any | null>(null);
    const [aiExplanation, setAiExplanation] = useState<any | null>(null);

    const [loading, setLoading] = useState(false);
    const [aiLoading, setAiLoading] = useState(false);

    useEffect(() => {
        fetchCalendarData();
    }, []);

    const fetchCalendarData = async () => {
        setLoading(true);
        try {
            const res = await fetch("/api/macro/calendar");
            if (res.ok) {
                const data = await res.json();
                setEvents(data);
                if (data.length > 0 && !selectedEvent) {
                    setSelectedEvent(data[0]);
                }
            }
        } catch (e) {
            console.error("Failed to load economic schedule:", e);
        } finally {
            setLoading(false);
        }
    };

    const handleExplainEvent = async (evt: any) => {
        setAiLoading(true);
        try {
            const res = await fetch("/api/macro/ai/explain", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    event_type: evt.event_type,
                    actual_value: evt.actual_value ?? 3.0,
                    consensus_estimate: evt.consensus_estimate ?? 2.8
                })
            });
            if (res.ok) {
                const comment = await res.json();
                setAiExplanation(comment);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setAiLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">
            {/* Top Banner Header */}
            <div className="flex flex-col sm:flex-row justify-between items-start gap-4 border-b border-zinc-900 pb-6 mb-8">
                <div>
                    <span className="bg-teal-900/30 text-teal-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-teal-500/20">
                        Global Events & Macroeconomic Intelligence
                    </span>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Globe className="h-6 w-6 text-teal-400" />
                        <span>Economic Calendar & Impact Platform</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Collects, normalizes, and schedules central bank updates, surprise inflation numbers, and tracks volatility reactions across options or equities.
                    </p>
                </div>

                <button
                    onClick={fetchCalendarData}
                    disabled={loading}
                    className="h-8.5 px-3.5 bg-zinc-900 hover:bg-zinc-800 disabled:opacity-50 text-xs text-zinc-300 font-bold border border-zinc-800 rounded-xl flex items-center justify-center gap-1.5 transition-all"
                >
                    <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
                    <span>Refresh Timeline</span>
                </button>
            </div>

            {loading ? (
                <div className="flex flex-col items-center justify-center h-96 gap-3">
                    <div className="h-8 w-8 animate-spin rounded-full border-2 border-teal-500 border-t-transparent" />
                    <span className="text-zinc-500 text-xs font-mono">Fetching global registries...</span>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Calendar feed grid - 2 columns */}
                    <div className="lg:col-span-2 space-y-6">
                        <EconomicCalendar
                            events={events}
                            onSelectEvent={(evt) => {
                                setSelectedEvent(evt);
                                setAiExplanation(null);
                            }}
                        />

                        <CountryDashboard />
                    </div>

                    {/* Right column sidebar widgets: Explaining commentaries & market impacts */}
                    <div className="space-y-6">
                        <MacroDashboard
                            selectedEvent={selectedEvent}
                            onExplainEvent={handleExplainEvent}
                            aiExplanation={aiExplanation}
                        />

                        <ImpactExplorer
                            initialEvent={selectedEvent ? {
                                event_type: selectedEvent.event_type,
                                importance_level: selectedEvent.importance_level,
                                surprise_index: selectedEvent.surprise_index ?? 0.0
                            } : undefined}
                        />
                    </div>

                </div>
            )}
        </div>
    );
}
