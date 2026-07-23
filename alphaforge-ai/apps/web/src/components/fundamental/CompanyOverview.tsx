"use client";

import React from "react";
import { Building2, Landmark, Users2, Info } from "lucide-react";

interface CompanyOverviewProps {
    profile: {
        symbol: string;
        company_name: string;
        exchange: string;
        sector: string;
        industry: string;
        market_cap: number;
        isin: string;
        description: string;
        management: Array<{ name: string; designation: string }>;
        shareholding_pattern: Record<string, number>;
    };
}

export function CompanyOverview({ profile }: CompanyOverviewProps) {
    if (!profile) return null;

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="flex sm:flex-row flex-col justify-between items-start gap-4">
                <div>
                    <span className="bg-emerald-500/10 text-emerald-450 border border-emerald-500/20 text-[9px] font-black uppercase px-2.5 py-0.5 rounded-full font-mono">
                        {profile.exchange} : {profile.symbol}
                    </span>
                    <h2 className="text-xl font-bold text-white mt-1.5 flex items-center gap-2">
                        <Building2 className="h-5 w-5 text-emerald-400" />
                        <span>{profile.company_name}</span>
                    </h2>
                    <div className="text-[10px] text-zinc-550 mt-1 font-mono">
                        ISIN: {profile.isin} | Sector: {profile.sector} | Industry: {profile.industry}
                    </div>
                </div>

                <div className="bg-zinc-900/40 border border-zinc-900 rounded-xl px-4 py-2.5 text-right shrink-0">
                    <span className="block text-[8px] text-zinc-550 font-bold uppercase">Market Capitalization</span>
                    <span className="text-zinc-200 text-sm font-semibold font-mono">
                        ₹{(profile.market_cap / 10000000).toFixed(1)} Cr
                    </span>
                </div>
            </div>

            <p className="mt-4 text-xs text-zinc-400 leading-relaxed font-sans border-t border-zinc-900/50 pt-2.5">
                {profile.description}
            </p>

            {/* Management Profile Lists & Shareholding Patterns info in grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-5 pt-4 border-t border-zinc-900/50">
                <div>
                    <h4 className="text-[9px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1">
                        <Users2 className="h-3.5 w-3.5" />
                        <span>Key Executive Officers</span>
                    </h4>
                    <div className="mt-2.5 space-y-2">
                        {profile.management.map((m, idx) => (
                            <div key={idx} className="flex justify-between items-center text-[10px] bg-zinc-900/20 px-3 py-1.5 rounded-lg border border-zinc-900/40">
                                <span className="font-medium text-zinc-300">{m.name}</span>
                                <span className="text-zinc-500 font-mono italic">{m.designation}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Shareholding pie charts mock details */}
                <div>
                    <h4 className="text-[9px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1">
                        <Landmark className="h-3.5 w-3.5" />
                        <span>Shareholders Distribution</span>
                    </h4>
                    <div className="grid grid-cols-2 gap-2.5 mt-2.5 text-[10px] font-mono">
                        {Object.entries(profile.shareholding_pattern).map(([holder, pct]) => (
                            <div key={holder} className="bg-zinc-950 px-3 py-1.5 rounded-lg border border-zinc-900 flex justify-between">
                                <span className="capitalize text-zinc-500">{holder}</span>
                                <span className="font-bold text-zinc-300">{pct}%</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
