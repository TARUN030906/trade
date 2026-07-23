"use client";

import React from "react";
import { ShieldCheck, Database, BarChart3, ShieldAlert, Cpu } from "lucide-react";

interface CapabilityViewerProps {
    grantedCapabilities: string[];
}

export function CapabilityViewer({ grantedCapabilities }: CapabilityViewerProps) {
    const capabilitiesCatalog = [
        { name: "MARKET_DATA_API", icon: Database, color: "text-blue-400", desc: "Read exchange tickers, quotes, orderbooks." },
        { name: "CHART_API", icon: BarChart3, color: "text-teal-400", desc: "Inject custom indicators, render drawing nodes." },
        { name: "PORTFOLIO_API", icon: Cpu, color: "text-purple-400", desc: "Query balances, read positions lists." },
        { name: "RISK_API", icon: ShieldAlert, color: "text-rose-400", desc: "Check portfolio margins, execution boundaries." },
        { name: "ALERT_API", icon: ShieldCheck, color: "text-emerald-400", desc: "Inject notifications alarms." }
    ];

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md space-y-4">

            {/* Title */}
            <div>
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                    <ShieldCheck className="h-4 w-4 text-teal-400" />
                    <span>Active Capability Assignment Registry</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Review core security allocations granted to active, signed plugins.
                </p>
            </div>

            <div className="space-y-3">
                {capabilitiesCatalog.map((cap) => {
                    const isGranted = grantedCapabilities.includes(cap.name);
                    const Icon = cap.icon;

                    return (
                        <div
                            key={cap.name}
                            className={`p-3 rounded-xl border flex justify-between items-center transition-all ${isGranted
                                    ? "bg-zinc-900 border-teal-500/20"
                                    : "bg-zinc-950/20 border-zinc-900 opacity-50"
                                }`}
                        >

                            <div className="flex items-center gap-3">
                                <div className={`p-2 rounded-lg bg-zinc-950 border border-zinc-900 ${cap.color}`}>
                                    <Icon className="h-4 w-4" />
                                </div>
                                <div>
                                    <span className="block text-[11px] font-bold text-zinc-200 font-mono">
                                        {cap.name}
                                    </span>
                                    <span className="block text-[9px] text-zinc-500 leading-tight">
                                        {cap.desc}
                                    </span>
                                </div>
                            </div>

                            <span className={`text-[8px] font-black px-1.5 py-0.5 rounded uppercase font-mono ${isGranted
                                    ? "bg-teal-500/10 text-teal-400 border border-teal-505/20"
                                    : "bg-zinc-900 text-zinc-650 border border-zinc-900"
                                }`}>
                                {isGranted ? "Granted" : "Blocked"}
                            </span>

                        </div>
                    );
                })}
            </div>

        </div>
    );
}
