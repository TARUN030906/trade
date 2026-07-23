"use client";

import React from "react";
import { Coins, LineChart, ShieldCheck, HeartPulse } from "lucide-react";

interface RatioDashboardProps {
    ratios: {
        eps: number;
        book_value: number;
        pe: number;
        forward_pe: number;
        peg: number;
        price_to_book: number;
        price_to_sales: number;
        ev_ebitda: number;
        roe: number;
        roa: number;
        roce: number;
        debt_to_equity: number;
        current_ratio: number;
        quick_ratio: number;
        interest_coverage: number;
        operating_margin: number;
        net_margin: number;
        gross_margin: number;
        fcf_yield: number;
    };
}

export function RatioDashboard({ ratios }: RatioDashboardProps) {
    if (!ratios) return null;

    const valuationRatios = [
        { name: "P/E Ratio", val: ratios.pe.toFixed(2), desc: "Price to Earnings" },
        { name: "Forward P/E", val: ratios.forward_pe.toFixed(2), desc: "Est. Forward Multiple" },
        { name: "PEG Ratio", val: ratios.peg.toFixed(2), desc: "PE / Growth Rate" },
        { name: "Price to Book (P/B)", val: ratios.price_to_book.toFixed(2), desc: "Equity Multiple" },
        { name: "Price to Sales (P/S)", val: ratios.price_to_sales.toFixed(2), desc: "Revenue Multiple" },
        { name: "EV / EBITDA", val: ratios.ev_ebitda.toFixed(2), desc: "Enterprise Value / EBITDA" }
    ];

    const returnsRatios = [
        { name: "Return on Equity (ROE)", val: `${(ratios.roe * 100).toFixed(1)}%`, desc: "Profit / Equity" },
        { name: "Return on Assets (ROA)", val: `${(ratios.roa * 100).toFixed(1)}%`, desc: "Profit / Assets" },
        { name: "ROCE", val: `${(ratios.roce * 100).toFixed(1)}%`, desc: "Return on Capital Employed" },
        { name: "FCF Yield", val: `${(ratios.fcf_yield * 100).toFixed(1)}%`, desc: "Free Cash Flow / Cap" }
    ];

    const leverageRatios = [
        { name: "Debt to Equity", val: ratios.debt_to_equity.toFixed(2), desc: "Total Debt / Equity" },
        { name: "Current Ratio", val: ratios.current_ratio.toFixed(2), desc: "Current Assets / Liab" },
        { name: "Quick Ratio", val: ratios.quick_ratio.toFixed(2), desc: "Liquid Assets / Liab" },
        { name: "Interest Coverage", val: ratios.interest_coverage.toFixed(1), desc: "EBIT / Finance Cost" }
    ];

    const marginRatios = [
        { name: "Gross Margin", val: `${(ratios.gross_margin * 100).toFixed(1)}%`, desc: "EBITDA Margin" },
        { name: "Operating Margin", val: `${(ratios.operating_margin * 100).toFixed(1)}%`, desc: "EBIT Margin" },
        { name: "Net Profit Margin", val: `${(ratios.net_margin * 100).toFixed(1)}%`, desc: "Profit Margin" }
    ];

    return (
        <div className="rounded-2xl border border-zinc-808 bg-zinc-950/20 p-6 backdrop-blur-md">
            <h3 className="text-xs font-bold text-cyan-405 text-emerald-450 uppercase tracking-widest flex items-center gap-2 mb-5">
                <Coins className="h-4 w-4 text-emerald-400" />
                <span>Financial Ratios Metrics</span>
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Valuation Section */}
                <div>
                    <h4 className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1 border-b border-zinc-909 pb-2 mb-3">
                        <LineChart className="h-3.5 w-3.5" />
                        <span>Valuation Multiples</span>
                    </h4>
                    <div className="space-y-2.5">
                        {valuationRatios.map((r, idx) => (
                            <div key={idx} className="flex justify-between items-center text-xs">
                                <div>
                                    <span className="block text-zinc-300 font-medium">{r.name}</span>
                                    <span className="text-[9px] text-zinc-550 font-sans">{r.desc}</span>
                                </div>
                                <span className="text-zinc-200 font-bold font-mono text-sm">{r.val}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Quality & Efficiency Returns Section */}
                <div>
                    <h4 className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1 border-b border-zinc-909 pb-2 mb-3">
                        <ShieldCheck className="h-3.5 w-3.5" />
                        <span>Returns & Quality</span>
                    </h4>
                    <div className="space-y-2.5">
                        {returnsRatios.map((r, idx) => (
                            <div key={idx} className="flex justify-between items-center text-xs">
                                <div>
                                    <span className="block text-zinc-300 font-medium">{r.name}</span>
                                    <span className="text-[9px] text-zinc-550 font-sans">{r.desc}</span>
                                </div>
                                <span className="text-emerald-400 font-bold font-mono text-sm">{r.val}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Leverage & Coverages Section */}
                <div>
                    <h4 className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1 border-b border-zinc-909 pb-2 mb-3">
                        <HeartPulse className="h-3.5 w-3.5" />
                        <span>Solvency & Coverages</span>
                    </h4>
                    <div className="space-y-2.5">
                        {leverageRatios.map((r, idx) => (
                            <div key={idx} className="flex justify-between items-center text-xs">
                                <div>
                                    <span className="block text-zinc-300 font-medium">{r.name}</span>
                                    <span className="text-[9px] text-zinc-550 font-sans">{r.desc}</span>
                                </div>
                                <span className="text-zinc-200 font-bold font-mono text-sm">{r.val}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Operating Profitability Section */}
                <div>
                    <h4 className="text-[10px] uppercase font-bold text-zinc-500 tracking-wider flex items-center gap-1 border-b border-zinc-909 pb-2 mb-3">
                        <Coins className="h-3.5 w-3.5" />
                        <span>Operating Margins</span>
                    </h4>
                    <div className="space-y-2.5">
                        {marginRatios.map((r, idx) => (
                            <div key={idx} className="flex justify-between items-center text-xs">
                                <div>
                                    <span className="block text-zinc-300 font-medium">{r.name}</span>
                                    <span className="text-[9px] text-zinc-550 font-sans">{r.desc}</span>
                                </div>
                                <span className="text-purple-400 font-bold font-mono text-sm">{r.val}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
