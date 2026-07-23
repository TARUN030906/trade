"use client";

import React, { useState } from "react";
import { Sparkles, MessageSquare, AlertCircle, TrendingUp, AlertTriangle, ShieldCheck } from "lucide-react";

interface SelectedEventDetail {
    event_id: string;
    event_type: string;
    country: string;
    scheduled_timestamp: string;
    previous_value: number | null;
    consensus_estimate: number | null;
    actual_value: number | null;
    importance_level: string;
    surprise_index: number | null;
}

interface MacroDashboardProps {
    selectedEvent: SelectedEventDetail | null;
    onExplainEvent: (evt: SelectedEventDetail) => void;
    aiExplanation?: {
        narrative_summary: string;
        risk_outlook: string;
        historical_analogy: string;
    } | null;
}

export function MacroDashboard({ selectedEvent, onExplainEvent, aiExplanation }: MacroDashboardProps) {
    const [loading, setLoading] = useState(false);

    // Live alert items list log
    const alertsLog = [
        { title: "Surprise Release", msg: "US CPI inflation came in higher than expected (+3.1% actual vs 3.0% consensus). High volatility expected in Bonds.", time: "10 mins ago", type: "surprise" },
        { title: "Revision Alert", msg: "EU PMI revised upwards from 48.5 to 49.2.", time: "15 mins ago", type: "revision" },
        { title: "Upcoming High-Impact", msg: "India GDP YoY publication scheduled in 2 hours.", time: "2 hours ago", type: "upcoming" }
    ];

    return (
        <div className="space-y-6">

            {/* Real-time Alerts Feed */}
            <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-5 backdrop-blur-md">
                <div className="flex items-center gap-2 border-b border-zinc-900 pb-3 mb-4">
                    <AlertCircle className="h-4.5 w-4.5 text-rose-500 animate-pulse" />
                    <h3 className="text-xs font-bold text-zinc-200 uppercase tracking-widest">
                        Economic Alerts Console
                    </h3>
                </div>

                <div className="space-y-3">
                    {alertsLog.map((alert, idx) => (
                        <div key={idx} className="bg-zinc-900/40 border border-zinc-900 p-3 rounded-lg flex items-start gap-3">
                            <span className={`text-[8px] font-black uppercase px-2 py-0.5 rounded border shrink-0 mt-0.5 ${alert.type === "surprise"
                                    ? "bg-rose-500/10 text-rose-400 border-rose-500/20"
                                    : alert.type === "revision"
                                        ? "bg-purple-500/10 text-purple-400 border-purple-500/20"
                                        : "bg-amber-500/10 text-amber-500 border-amber-500/20"
                                }`}>
                                {alert.type}
                            </span>
                            <div className="text-[11px] leading-relaxed">
                                <span className="block text-zinc-300 font-bold">{alert.title}</span>
                                <span className="block text-zinc-400 mt-0.5">{alert.msg}</span>
                                <span className="block text-[9px] text-zinc-600 font-mono mt-1">{alert.time}</span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Selected Event Details & AI Commentary */}
            <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-5 backdrop-blur-md">
                <h3 className="text-xs font-bold text-zinc-200 uppercase tracking-widest flex items-center gap-1.5 border-b border-zinc-900 pb-3 mb-4">
                    <Sparkles className="h-4.5 w-4.5 text-emerald-400" />
                    <span>Interactive AI Explorer</span>
                </h3>

                {selectedEvent ? (
                    <div className="space-y-4">
                        {/* Event Overview parameters */}
                        <div className="bg-zinc-900/20 border border-zinc-900/60 p-3.5 rounded-lg">
                            <span className="text-[9px] font-bold text-zinc-550 uppercase">Active Selection</span>
                            <div className="flex justify-between items-baseline mt-1">
                                <span className="text-xs font-bold text-zinc-200">{selectedEvent.country} {selectedEvent.event_type}</span>
                                <span className="text-[9px] font-mono text-zinc-500">Consensus: {selectedEvent.consensus_estimate ?? "--"}%</span>
                            </div>

                            {/* Explain Button */}
                            <button
                                onClick={() => onExplainEvent(selectedEvent)}
                                className="mt-3.5 w-full bg-emerald-500 hover:bg-emerald-600 text-zinc-950 font-bold py-1.5 rounded-lg text-[10px] flex items-center justify-center gap-1.5 transition-all"
                            >
                                <MessageSquare className="h-3 w-3" />
                                <span>Contextualise with AI Commentary</span>
                            </button>
                        </div>

                        {/* AI Explanation Content Box */}
                        {aiExplanation ? (
                            <div className="bg-zinc-900/40 border border-emerald-500/20 border-l-2 border-l-emerald-500/40 p-4 rounded-xl space-y-3">
                                <div>
                                    <span className="text-[9px] font-bold text-emerald-450 uppercase tracking-widest block">AI Narrative Summary</span>
                                    <p className="text-[11px] text-zinc-300 leading-relaxed mt-1">
                                        {aiExplanation.narrative_summary}
                                    </p>
                                </div>

                                <div className="grid grid-cols-2 gap-3 pt-2.5 border-t border-zinc-905 border-zinc-900/40">
                                    <div>
                                        <span className="text-[8px] text-zinc-550 font-bold uppercase tracking-wider block">Risk Outlook</span>
                                        <span className="text-[10px] font-mono text-emerald-450 font-bold mt-1 block">
                                            {aiExplanation.risk_outlook}
                                        </span>
                                    </div>

                                    <div>
                                        <span className="text-[8px] text-zinc-550 font-bold uppercase tracking-wider block">Historical Analog</span>
                                        <span className="text-[10px] text-zinc-400 mt-1 block leading-tight">
                                            {aiExplanation.historical_analogy}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        ) : (
                            <div className="py-6 text-center text-zinc-550 text-[10px] font-mono border border-dashed border-zinc-900 rounded-lg">
                                Click "Contextualise with AI Commentary" to fetch global implications.
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="py-12 text-center text-zinc-550 text-[10px] font-mono border border-dashed border-zinc-900 rounded-lg">
                        Please pick an economic event from the timeline table to inspect details.
                    </div>
                )}
            </div>

        </div>
    );
}
