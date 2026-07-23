"use client";

import React, { useState, useEffect } from "react";
import { UserCheck, ShieldCheck, ArrowUpRight, ArrowDownRight, Users } from "lucide-react";

interface OwnershipViewerProps {
    companyId: string;
}

export function OwnershipViewer({ companyId }: OwnershipViewerProps) {
    const [data, setData] = useState<{
        company_id: string;
        ownership: Record<string, number>;
        quarterly_drift: Record<string, number>;
    } | null>(null);

    const [loading, setLoading] = useState(false);

    useEffect(() => {
        fetchOwnership();
    }, [companyId]);

    const fetchOwnership = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/corporate/ownership?company_id=${companyId}`);
            if (res.ok) {
                const result = await res.json();
                setData(result);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    if (loading || !data) {
        return (
            <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 flex items-center justify-center h-48">
                <span className="text-zinc-550 text-xs font-mono">Fetching ownership holdings...</span>
            </div>
        );
    }

    const holdings = [
        { label: "Promoters", key: "promoters", color: "bg-teal-500", rawVal: data.ownership?.promoters ?? 56.42, driftVal: data.quarterly_drift?.promoters_change ?? 0.15 },
        { label: "Institutional", key: "institutional", color: "bg-purple-500", rawVal: data.ownership?.institutional ?? 22.45, driftVal: data.quarterly_drift?.institutional_change ?? -0.42 },
        { label: "Foreign FII/FPI", key: "foreign", color: "bg-emerald-500", rawVal: data.ownership?.foreign ?? 12.10, driftVal: data.quarterly_drift?.foreign_change ?? 0.85 },
        { label: "Mutual Funds", key: "mutual_funds", color: "bg-rose-500", rawVal: data.ownership?.mutual_funds ?? 6.80, driftVal: data.quarterly_drift?.mutual_funds_change ?? 1.20 },
        { label: "Retail Investors", key: "retail", color: "bg-amber-500", rawVal: data.ownership?.retail ?? 9.03, driftVal: data.quarterly_drift?.retail_change ?? -0.58 }
    ];

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Head */}
            <div className="border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                    <Users className="h-4 w-4" />
                    <span>Shareholder Ownership Structure</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Quarterly shareholding patterns tracking promoters, DII, FII, and retail drift patterns.
                </p>
            </div>

            {/* Shareholdings List with Drift Indicators */}
            <div className="space-y-4">
                {holdings.map((h, idx) => {
                    const driftIsPositive = h.driftVal > 0;
                    return (
                        <div key={idx} className="space-y-1.5">
                            <div className="flex justify-between items-baseline text-xs">
                                {/* Visual indicator bar with text label */}
                                <div className="flex items-center gap-2">
                                    <span className={`h-2.5 w-2.5 rounded-full shrink-0 ${h.color}`} />
                                    <span className="text-zinc-300 font-bold text-[11px]">{h.label}</span>
                                </div>

                                {/* Values & drift */}
                                <div className="flex items-center gap-3">
                                    <span className="font-mono text-zinc-100 font-bold">{h.rawVal.toFixed(2)}%</span>
                                    <span className={`inline-flex items-center font-mono text-[9px] ${driftIsPositive ? "text-emerald-450" : h.driftVal < 0 ? "text-rose-455" : "text-zinc-650"
                                        }`}>
                                        {driftIsPositive ? "+" : ""}{h.driftVal.toFixed(2)}%
                                        {driftIsPositive ? <ArrowUpRight className="h-3 w-3 ml-0.5" /> : h.driftVal < 0 ? <ArrowDownRight className="h-3 w-3 ml-0.5" /> : null}
                                    </span>
                                </div>
                            </div>

                            {/* Progress bar */}
                            <div className="w-full h-1 bg-zinc-900/60 rounded-full overflow-hidden">
                                <div
                                    className={`h-full ${h.color} transition-all duration-500`}
                                    style={{ width: `${Math.min(100, Math.max(0, h.rawVal))}%` }}
                                />
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
