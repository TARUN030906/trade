"use client";

import React, { useState, useEffect } from "react";
import { CompanyOverview } from "@/components/fundamental/CompanyOverview";
import { FinancialStatementViewer } from "@/components/fundamental/FinancialStatementViewer";
import { RatioDashboard } from "@/components/fundamental/RatioDashboard";
import { ValuationDashboard } from "@/components/fundamental/ValuationDashboard";
import { PeerComparison } from "@/components/fundamental/PeerComparison";
import { FundamentalScorecard } from "@/components/fundamental/FundamentalScorecard";
import { Search, Library, RefreshCw, Sparkles, Building2 } from "lucide-react";

export default function FundamentalPage() {
    const [symbol, setSymbol] = useState("TATAELXSI");
    const [searchVal, setSearchVal] = useState("TATAELXSI");
    const [snapshot, setSnapshot] = useState<any | null>(null);

    const [loading, setLoading] = useState(false);
    const [recalcLoading, setRecalcLoading] = useState(false);
    const [triggerLoading, setTriggerLoading] = useState(false);

    useEffect(() => {
        fetchSnapshot(symbol);
    }, [symbol]);

    const fetchSnapshot = async (ticker: string) => {
        setLoading(true);
        try {
            const res = await fetch(`/api/fundamental/snapshot/${ticker}`);
            if (res.ok) {
                const data = await res.json();
                setSnapshot(data);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    const handleSearchSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (searchVal.trim()) {
            setSymbol(searchVal.trim().toUpperCase());
        }
    };

    const handleRecalculateDCF = async (dcfParams: any) => {
        setRecalcLoading(true);
        try {
            const res = await fetch("/api/fundamental/valuation/dcf", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dcfParams)
            });
            if (res.ok) {
                const dcfData = await res.json();
                // Update snapshot valuation metrics
                setSnapshot((prev: any) => {
                    if (!prev) return null;
                    const currentPrice = prev.valuation_metrics?.current_price ?? 120.0;
                    const margin = (dcfData.intrinsic_price - currentPrice) / dcfData.intrinsic_price;
                    return {
                        ...prev,
                        valuation_metrics: {
                            ...prev.valuation_metrics,
                            ...dcfData,
                            margin_of_safety: margin,
                            undervalued: margin >= 0.20
                        }
                    };
                });
            }
        } catch (e) {
            console.error("Failed to recalculate DCF:", e);
        } finally {
            setRecalcLoading(false);
        }
    };

    // Re-calculate the whole snapshot via POST /snapshot
    const handleTriggerSnapshotUpdate = async () => {
        setTriggerLoading(true);
        try {
            const res = await fetch(`/api/fundamental/snapshot?symbol=${symbol}&stock_price=120`, {
                method: "POST"
            });
            if (res.ok) {
                const data = await res.json();
                setSnapshot(data);
            }
        } catch (e) {
            console.error("Failed to rebuild snapshot:", e);
        } finally {
            setTriggerLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-zinc-950 text-zinc-100 p-8">
            {/* Top Banner & Control search bar */}
            <div className="flex flex-col sm:flex-row justify-between items-start gap-4 border-b border-zinc-900 pb-6 mb-8">
                <div>
                    <span className="bg-emerald-900/30 text-emerald-400 text-[10px] font-black uppercase px-2.5 py-1 rounded-full border border-emerald-500/20">
                        Company Intelligence Platform
                    </span>
                    <h1 className="text-2xl font-bold tracking-tight text-white mt-2 flex items-center gap-2">
                        <Building2 className="h-6 w-6 text-emerald-400" />
                        <span>Fundamental & Financial Statements Workspace</span>
                    </h1>
                    <p className="text-zinc-500 text-xs mt-1">
                        Audits historical income sheets, computes WACC-discounted DCF values, tracks Piotroski safety ratings and peer percentiles.
                    </p>
                </div>

                {/* Search controls */}
                <div className="flex items-center gap-3 w-full sm:w-auto shrink-0 mt-3 sm:mt-0">
                    <form onSubmit={handleSearchSubmit} className="flex relative items-center w-full sm:w-64">
                        <input
                            type="text"
                            placeholder="Search ticker (e.g. INFY, TCS)"
                            value={searchVal}
                            onChange={(e) => setSearchVal(e.target.value)}
                            className="w-full bg-zinc-950 border border-zinc-850 hover:border-zinc-800 rounded-xl pl-9 pr-3.5 py-1.5 text-xs text-zinc-300 outline-none focus:border-emerald-500/50"
                        />
                        <Search className="h-3.5 w-3.5 text-zinc-650 absolute left-3.5" />
                    </form>

                    <button
                        onClick={handleTriggerSnapshotUpdate}
                        disabled={triggerLoading || loading}
                        className="h-8.5 px-3.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-zinc-950 text-xs font-bold rounded-xl flex items-center justify-center gap-1.5 transition-all"
                    >
                        <RefreshCw className={`h-3.5 w-3.5 ${triggerLoading ? "animate-spin" : ""}`} />
                        <span>Re-Audit Snapshot</span>
                    </button>
                </div>
            </div>

            {loading ? (
                <div className="flex flex-col items-center justify-center h-96 gap-3">
                    <div className="h-8 w-8 animate-spin rounded-full border-2 border-emerald-500 border-t-transparent" />
                    <span className="text-zinc-500 text-xs font-mono">Running ledger calculations...</span>
                </div>
            ) : (
                snapshot && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Left column: Overview, Statements */}
                        <div className="lg:col-span-2 space-y-6">
                            <CompanyOverview
                                profile={{
                                    symbol: snapshot.symbol,
                                    company_name: `${snapshot.symbol} Enterprises Ltd`,
                                    exchange: snapshot.exchange || "NSE",
                                    sector: snapshot.sector || "Technology",
                                    industry: snapshot.industry || "Custom Services",
                                    market_cap: 125000000000.0,
                                    isin: "INE123A01024",
                                    description: "Standard integrated balance sheet details for governance.",
                                    management: [
                                        { name: "S. Rajesh Kumar", designation: "CEO & MD" },
                                        { name: "Meera Swaminathan", designation: "CFO" }
                                    ],
                                    shareholding_pattern: { promoters: 54.2, fii: 18.5, dii: 12.3, public: 15.0 }
                                }}
                            />

                            <FinancialStatementViewer
                                statements={{
                                    income_statement: [
                                        { period: "FY2025", revenue: 50000.0, ebitda: 15000.0, ebit: 12000.0, interest_expense: 1500.0, tax_expense: 2500.0, net_income: 8000.0, eps: 8.0, shares_outstanding: 1000.0 },
                                        { period: "FY2024", revenue: 42000.0, ebitda: 12000.0, ebit: 9500.0, interest_expense: 1600.0, tax_expense: 1900.0, net_income: 6000.0, eps: 6.0, shares_outstanding: 1000.0 },
                                        { period: "FY2023", revenue: 35000.0, ebitda: 9800.0, ebit: 8000.0, interest_expense: 1800.0, tax_expense: 1500.0, net_income: 4700.0, eps: 4.7, shares_outstanding: 1000.0 }
                                    ],
                                    balance_sheet: [
                                        { period: "FY2025", total_assets: 85000.0, cash_and_equivalents: 12000.0, current_assets: 32000.0, inventory: 8000.0, receivables: 10000.0, total_liabilities: 45000.0, current_liabilities: 18000.0, total_debt: 25000.0, shareholders_equity: 40000.0, retained_earnings: 15000.0 },
                                        { period: "FY2024", total_assets: 75000.0, cash_and_equivalents: 9005.0, current_assets: 28000.0, inventory: 7000.0, receivables: 9000.0, total_liabilities: 41000.0, current_liabilities: 17000.0, total_debt: 24000.0, shareholders_equity: 34000.0, retained_earnings: 11000.0 },
                                        { period: "FY2023", total_assets: 65000.0, cash_and_equivalents: 7500.0, current_assets: 22000.0, inventory: 6000.0, receivables: 7500.0, total_liabilities: 37000.0, current_liabilities: 16000.0, total_debt: 22050.0, shareholders_equity: 28000.0, retained_earnings: 8000.0 }
                                    ],
                                    cash_flow: [
                                        { period: "FY2025", operating_cash_flow: 11000.0, capital_expenditures: -3500.0, dividend_paid: -2000.0, free_cash_flow: 7500.0 },
                                        { period: "FY2024", operating_cash_flow: 8900.0, capital_expenditures: -3000.0, dividend_paid: -1800.0, free_cash_flow: 5900.0 },
                                        { period: "FY2023", operating_cash_flow: 7000.0, capital_expenditures: -2500.0, dividend_paid: -1500.0, free_cash_flow: 4500.0 }
                                    ]
                                }}
                            />

                            <RatioDashboard
                                ratios={{
                                    eps: 8.0,
                                    book_value: 40.0,
                                    pe: snapshot.valuation_metrics?.pe ?? 15.0,
                                    forward_pe: (snapshot.valuation_metrics?.pe ?? 15.0) * 0.95,
                                    peg: (snapshot.valuation_metrics?.pe ?? 15.0) / 12.0,
                                    price_to_book: 3.0,
                                    price_to_sales: 2.4,
                                    ev_ebitda: 9.3,
                                    roe: snapshot.profitability_metrics?.roe ?? 0.20,
                                    roa: snapshot.profitability_metrics?.roa ?? 0.09,
                                    roce: snapshot.profitability_metrics?.roce ?? 0.18,
                                    debt_to_equity: 0.62,
                                    current_ratio: 1.77,
                                    quick_ratio: 1.33,
                                    interest_coverage: 8.0,
                                    operating_margin: 0.24,
                                    net_margin: 0.16,
                                    gross_margin: 0.30,
                                    fcf_yield: 0.06
                                }}
                            />
                        </div>

                        {/* Right column: Scores, DCF Valuation, Peer metrics */}
                        <div className="space-y-6">
                            <FundamentalScorecard
                                scores={{
                                    health_score: snapshot.fundamental_scores?.health_score ?? 80,
                                    valuation_score: snapshot.fundamental_scores?.valuation_score ?? 75,
                                    growth_score: snapshot.fundamental_scores?.growth_score ?? 80,
                                    quality_score: snapshot.fundamental_scores?.quality_score ?? 85,
                                    altman_z_score: snapshot.fundamental_scores?.altman_z_score ?? 3.42,
                                    piotroski_f_score: snapshot.fundamental_scores?.piotroski_f_score ?? 8,
                                    overall_rating: snapshot.fundamental_scores?.overall_rating ?? 4.2
                                }}
                            />

                            <ValuationDashboard
                                valuation={snapshot.valuation_metrics}
                                onRecalculateDCF={handleRecalculateDCF}
                                recalcLoading={recalcLoading}
                            />

                            <PeerComparison
                                comparison={snapshot.peer_comparison_summary}
                            />
                        </div>

                    </div>
                )
            )}
        </div>
    );
}
