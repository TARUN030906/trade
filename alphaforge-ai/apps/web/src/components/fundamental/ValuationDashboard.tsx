"use client";

import React, { useState } from "react";
import { Sliders, Sparkles, AlertCircle, TrendingUp, Landmark } from "lucide-react";

interface ValuationDashboardProps {
    valuation: {
        projections: number[];
        terminal_value: number;
        terminal_value_pv: number;
        enterprise_value: number;
        equity_value: number;
        intrinsic_price: number;
        current_price: number;
        margin_of_safety: number;
        undervalued: boolean;
    };
    onRecalculateDCF: (params: any) => void;
    recalcLoading: boolean;
}

export function ValuationDashboard({ valuation, onRecalculateDCF, recalcLoading }: ValuationDashboardProps) {
    const [fcf, setFcf] = useState(750); // In Cr (7500.0 expected in backend calculation)
    const [growth, setGrowth] = useState(0.08);
    const [discount, setDiscount] = useState(0.10);
    const [terminal, setTerminal] = useState(0.03);
    const [shares, setShares] = useState(100); // 1000 in backend
    const [debt, setDebt] = useState(2500); // 25000 in backend
    const [cash, setCash] = useState(1200); // 12000 in backend

    const netDebt = debt - cash;

    const handleUpdate = () => {
        onRecalculateDCF({
            free_cash_flow: fcf * 10,
            growth_rate: growth,
            discount_rate: discount,
            terminal_growth: terminal,
            shares_outstanding: shares * 10,
            net_debt: netDebt * 10
        });
    };

    const currentVal = valuation || {
        projections: [810, 874, 944.8, 1020, 1102],
        terminal_value: 16500,
        terminal_value_pv: 10245,
        enterprise_value: 13800,
        equity_value: 12500,
        intrinsic_price: 125.0,
        current_price: 120.0,
        margin_of_safety: 0.04,
        undervalued: false
    };

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-teal-400 shortcut uppercase tracking-widest flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-teal-400" />
                <span>Discounted Cash Flow (DCF) Calculator</span>
            </h3>
            <p className="text-[10px] text-zinc-500 mt-1">
                Model intrinsic market value by discounting future projected Free Cash Flows to Present Value (PV).
            </p>

            {/* Intrinsic box summary info */}
            <div className="grid grid-cols-2 gap-4 mt-5 bg-zinc-900/10 border border-zinc-905 p-4 rounded-xl">
                <div>
                    <span className="block text-[8px] text-zinc-550 font-bold uppercase">DCF Intrinsic Price</span>
                    <span className="text-xl font-bold font-mono text-white mt-1 block">
                        ₹{currentVal.intrinsic_price.toFixed(2)}
                    </span>
                </div>

                <div>
                    <span className="block text-[8px] text-zinc-550 font-bold uppercase">Margin of Safety</span>
                    <span className={`text-xl font-bold font-mono mt-1 block ${currentVal.margin_of_safety >= 0.20 ? "text-emerald-400" : "text-amber-500"
                        }`}>
                        {(currentVal.margin_of_safety * 100).toFixed(1)}%
                    </span>
                </div>

                <div className="col-span-2 border-t border-zinc-900/50 pt-2.5 flex justify-between items-center text-[10px]">
                    <span className="text-zinc-500">Current Market Price: ₹{currentVal.current_price}</span>
                    <span className={`font-black uppercase px-2 py-0.5 rounded border text-[8px] ${currentVal.undervalued
                            ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                            : "bg-amber-500/10 text-amber-400 border-amber-500/20"
                        }`}>
                        {currentVal.undervalued ? "UNDERVALUED (BUY)" : "FAIR VALUE"}
                    </span>
                </div>
            </div>

            {/* DCF interactive Sliders */}
            <div className="mt-6 space-y-4">
                <h4 className="text-[9px] uppercase font-bold text-zinc-450 tracking-wider">Adjustment Parameters</h4>

                <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] text-zinc-400 font-mono">
                        <span>Base year FCF (₹ in Cr)</span>
                        <span className="font-bold text-teal-400">{fcf} Cr</span>
                    </div>
                    <input
                        type="range"
                        min="100"
                        max="2500"
                        step="10"
                        value={fcf}
                        onChange={(e) => setFcf(Number(e.target.value))}
                        className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-teal-500"
                    />
                </div>

                <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] text-zinc-400 font-mono">
                        <span>Projection Growth rate (5 Yr)</span>
                        <span className="font-bold text-teal-400">{(growth * 100).toFixed(0)}%</span>
                    </div>
                    <input
                        type="range"
                        min="0.01"
                        max="0.25"
                        step="0.01"
                        value={growth}
                        onChange={(e) => setGrowth(Number(e.target.value))}
                        className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-teal-500"
                    />
                </div>

                <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] text-zinc-400 font-mono">
                        <span>Discount rate (WACC)</span>
                        <span className="font-bold text-teal-400">{(discount * 100).toFixed(0)}%</span>
                    </div>
                    <input
                        type="range"
                        min="0.06"
                        max="0.18"
                        step="0.01"
                        value={discount}
                        onChange={(e) => setDiscount(Number(e.target.value))}
                        className="w-full h-1 bg-zinc-800 rounded-lg appearance-none cursor-pointer accent-teal-500"
                    />
                </div>

                <button
                    onClick={handleUpdate}
                    disabled={recalcLoading}
                    className="w-full h-8.5 bg-teal-500 hover:bg-teal-650 disabled:opacity-50 text-zinc-950 text-xs font-bold rounded-xl flex items-center justify-center gap-1.5 transition-all mt-2"
                >
                    {recalcLoading ? (
                        <div className="h-4 w-4 animate-spin rounded-full border-2 border-zinc-950 border-t-transparent" />
                    ) : (
                        <Sliders className="h-3.5 w-3.5" />
                    )}
                    <span>Recalculate Intrinsic Price</span>
                </button>
            </div>

            {/* Projections logs */}
            <h4 className="text-[9px] uppercase font-bold text-zinc-500 tracking-wider mt-5 border-t border-zinc-900/50 pt-4">Projected Cash flows list</h4>
            <div className="mt-2.5 grid grid-cols-5 gap-2 text-center text-[10px] font-mono">
                {currentVal.projections.map((p, idx) => (
                    <div key={idx} className="bg-zinc-900/20 border border-zinc-900 p-2 rounded-lg">
                        <div className="text-[8px] text-zinc-600">Yr {idx + 1}</div>
                        <div className="text-zinc-300 font-bold mt-1">₹{p.toFixed(0)}</div>
                    </div>
                ))}
            </div>
        </div>
    );
}
