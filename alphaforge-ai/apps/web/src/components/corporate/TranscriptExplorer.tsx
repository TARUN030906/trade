"use client";

import React, { useState } from "react";
import { MessageSquare, Search, Award, Activity } from "lucide-react";

interface TranscriptExplorerProps {
    companyId: string;
}

export function TranscriptExplorer({ companyId }: TranscriptExplorerProps) {
    const [searchTerm, setSearchTerm] = useState("");

    const mockHighlights = [
        { section: "Opening Commentary", speaker: "CEO", text: "We achieved 24% cloud revenue expansion this quarter, ahead of survey ranges.", sentiment: "BULLISH" },
        { section: "Margin Q&A", speaker: "CFO", text: "Pricing pressure persists in localized sectors. However offshore balance mitigates this pressure.", sentiment: "NEUTRAL" },
        { section: "Forward Guidance", speaker: "CEO", text: "Entering Q4, we see substantial acceleration. Client spend continues on AI-led core platforms.", font: "bold", sentiment: "BULLISH" }
    ];

    const filteredHighlights = mockHighlights.filter(h =>
        h.text.toLowerCase().includes(searchTerm.toLowerCase()) ||
        h.speaker.toLowerCase().includes(searchTerm.toLowerCase())
    );

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-emerald-450 uppercase tracking-widest flex items-center gap-1.5">
                    <MessageSquare className="h-4 w-4" />
                    <span>Earnings Calls & Transcript Explorers</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Search management transcripts indices and extract sentiment details for {companyId}.
                </p>
            </div>

            {/* Search Input Bar */}
            <div className="relative mb-4">
                <span className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none">
                    <Search className="h-3.5 w-3.5 text-zinc-650" />
                </span>
                <input
                    type="text"
                    placeholder="Filter by keyword (e.g. cloud, margins, AI)..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="w-full bg-zinc-900 border border-zinc-800 rounded-lg pl-9 pr-3 py-1.5 text-xs text-zinc-300 placeholder-zinc-600 outline-none hover:border-zinc-750 focus:border-emerald-500 transition-all font-mono"
                />
            </div>

            {/* Highlights List */}
            <div className="space-y-3">
                {filteredHighlights.length === 0 ? (
                    <div className="text-center py-6 text-zinc-500 font-mono text-[10px]">
                        No matching transcript sections found.
                    </div>
                ) : (
                    filteredHighlights.map((h, idx) => (
                        <div key={idx} className="bg-zinc-900/30 border border-zinc-900/60 p-3.5 rounded-xl Space-y-1.5">
                            <div className="flex justify-between items-baseline text-[10px]">
                                <span className="font-bold text-zinc-400 font-mono">
                                    {h.speaker} ({h.section})
                                </span>
                                <span className={`text-[8px] font-black px-1.5 py-0.5 rounded border ${h.sentiment === "BULLISH"
                                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                                        : "bg-zinc-800 text-zinc-500 border-zinc-700/20"
                                    }`}>
                                    {h.sentiment}
                                </span>
                            </div>
                            <p className="text-[11px] text-zinc-300 leading-relaxed font-sans font-medium">
                                "{h.text}"
                            </p>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
