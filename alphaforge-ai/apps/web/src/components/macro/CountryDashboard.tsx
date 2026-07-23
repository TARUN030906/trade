"use client";

import React from "react";
import { Flag, Activity, Percent, Ban, CheckCircle } from "lucide-react";

interface CountryIndicators {
    country: string;
    code: string;
    gdp_growth: number;
    inflation_rate: number;
    interest_rate: number;
    unemployment: number;
    last_release: string;
}

interface CountryDashboardProps {
    countryData?: CountryIndicators[];
}

export function CountryDashboard({ countryData }: CountryDashboardProps) {
    const data = countryData || [
        { country: "United States", code: "US", gdp_growth: 2.1, inflation_rate: 3.1, interest_rate: 5.25, unemployment: 3.9, last_release: "Yesterday" },
        { country: "India", code: "IN", gdp_growth: 7.2, inflation_rate: 4.8, interest_rate: 6.50, unemployment: 6.8, last_release: "Today" },
        { country: "European Union", code: "EU", gdp_growth: 0.8, inflation_rate: 2.4, interest_rate: 4.00, unemployment: 6.5, last_release: "2 days ago" },
        { country: "United Kingdom", code: "GB", gdp_growth: 0.4, inflation_rate: 2.8, interest_rate: 5.00, unemployment: 4.2, last_release: "3 days ago" },
        { country: "Japan", code: "JP", gdp_growth: 1.2, inflation_rate: 1.8, interest_rate: 0.25, unemployment: 2.5, last_release: "Yesterday" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">
            <div className="border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-emerald-450 uppercase tracking-widest flex items-center gap-1.5">
                    <Activity className="h-4 w-4 text-emerald-400" />
                    <span>Macroeconomic Country Matrix</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Benchmarking global indicators across G7 and emerging currency jurisdictions.
                </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {data.map((c, idx) => (
                    <div key={idx} className="bg-zinc-905/30 border border-zinc-900 bg-zinc-950/50 p-4 rounded-xl">
                        <div className="flex justify-between items-center mb-3">
                            <span className="text-xs font-bold text-zinc-200 flex items-center gap-1.5">
                                <span className="text-[10px] font-mono text-zinc-500 bg-zinc-900 px-1.5 py-0.5 rounded border border-zinc-800">
                                    {c.code}
                                </span>
                                {c.country}
                            </span>
                            <span className="text-[8px] text-zinc-650 font-mono">
                                Updated {c.last_release}
                            </span>
                        </div>

                        <div className="grid grid-cols-2 gap-2 text-xs">
                            <div className="bg-zinc-900/20 border border-zinc-900/50 p-2 rounded-lg">
                                <span className="block text-[8px] text-zinc-550 font-bold uppercase">GDP Growth</span>
                                <span className="text-zinc-200 font-mono font-bold mt-1 block">
                                    {c.gdp_growth > 0 ? `+${c.gdp_growth}` : c.gdp_growth}%
                                </span>
                            </div>

                            <div className="bg-zinc-900/20 border border-zinc-900/50 p-2 rounded-lg">
                                <span className="block text-[8px] text-zinc-550 font-bold uppercase">Inflation</span>
                                <span className="text-zinc-200 font-mono font-bold mt-1 block">
                                    {c.inflation_rate}%
                                </span>
                            </div>

                            <div className="bg-zinc-900/20 border border-zinc-900/50 p-2 rounded-lg">
                                <span className="block text-[8px] text-zinc-550 font-bold uppercase">Base Rate</span>
                                <span className="text-zinc-300 font-mono font-emerald font-bold mt-1 block">
                                    {c.interest_rate.toFixed(2)}%
                                </span>
                            </div>

                            <div className="bg-zinc-900/20 border border-zinc-900/50 p-2 rounded-lg">
                                <span className="block text-[8px] text-zinc-550 font-bold uppercase">Unemployment</span>
                                <span className="text-zinc-400 font-mono font-bold mt-1 block">
                                    {c.unemployment}%
                                </span>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
