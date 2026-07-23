"use client";

import React, { useState, useEffect } from "react";
import { Sliders, RefreshCw, BarChart, Percent, DollarSign } from "lucide-react";

interface ActionsDashboardProps {
    companyId: string;
}

export function ActionsDashboard({ companyId }: ActionsDashboardProps) {
    const [actions, setActions] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        fetchActions();
    }, [companyId]);

    const fetchActions = async () => {
        setLoading(true);
        try {
            const res = await fetch(`/api/corporate/actions?company_id=${companyId}`);
            if (res.ok) {
                const data = await res.json();
                setActions(data);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="rounded-2xl border border-zinc-900 bg-zinc-950/20 p-6 backdrop-blur-md">

            {/* Title */}
            <div className="border-b border-zinc-900 pb-4 mb-4">
                <h3 className="text-xs font-bold text-teal-400 uppercase tracking-widest flex items-center gap-1.5">
                    <Sliders className="h-4 w-4" />
                    <span>Capital Structure Adjustments & Actions</span>
                </h3>
                <p className="text-[10px] text-zinc-550 mt-1">
                    Historical records of dividends declared, stock splits multipliers, and capital buybacks.
                </p>
            </div>

            {loading ? (
                <div className="flex items-center justify-center h-32">
                    <span className="text-zinc-550 text-xs font-mono">Fetching actions list...</span>
                </div>
            ) : (
                <div className="space-y-3">
                    {actions.length === 0 ? (
                        <div className="text-center py-6 text-zinc-500 font-mono text-[10px]">
                            No corporate actions recorded for {companyId}.
                        </div>
                    ) : (
                        actions.map((act, idx) => {
                            const yieldPct = act.dividend_yield ? (act.dividend_yield * 100).toFixed(2) : null;

                            return (
                                <div key={idx} className="bg-zinc-950/50 border border-zinc-900/60 p-4 rounded-xl flex justify-between items-center">
                                    <div className="text-[11px] space-y-1">
                                        <span className="block text-zinc-200 font-bold uppercase tracking-wide">
                                            {act.event_subtype.replace(/_/g, " ")}
                                        </span>
                                        <span className="block text-[9px] text-zinc-550">
                                            Effective Date: {act.effective_date ? new Date(act.effective_date).toLocaleDateString() : "Pending"}
                                        </span>
                                    </div>

                                    <div className="text-right">
                                        <span className="block text-xs font-mono font-bold text-teal-400">
                                            {typeof act.declared_value === "number" ? `Rs. ${act.declared_value}` : act.declared_value}
                                        </span>
                                        {yieldPct && (
                                            <span className="block text-[9px] font-mono text-zinc-500 mt-0.5">
                                                Yield: {yieldPct}%
                                            </span>
                                        )}
                                    </div>
                                </div>
                            );
                        })
                    )}
                </div>
            )}
        </div>
    );
}
