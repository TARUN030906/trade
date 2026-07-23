"use client";

import React, { useState } from "react";
import {
    Activity,
    BookOpen,
    Brain,
    TrendingUp,
    TrendingDown,
    FileText,
    Percent,
    AlertTriangle,
    CheckCircle2,
    Calendar,
    Globe,
    Cpu,
    ExternalLink,
    ChevronRight,
    Award,
    Printer,
    DollarSign,
    RefreshCw
} from "lucide-react";

export default function AIResearchWorkspace() {
    const [ticker, setTicker] = useState("AAPL");
    const [researchType, setResearchType] = useState("EQUITY");
    const [isLoading, setIsLoading] = useState(false);

    // Loaded snapshot data
    const [snapshotId, setSnapshotId] = useState<string | null>(null);
    const [confidenceScore, setConfidenceScore] = useState<number | null>(null);
    const [regime, setRegime] = useState<string | null>(null);
    const [snapshotDetails, setSnapshotDetails] = useState<any | null>(null);
    const [activeTab, setActiveTab] = useState("company");
    const [reportMarkdown, setReportMarkdown] = useState<string | null>(null);
    const [isGeneratingReport, setIsGeneratingReport] = useState(false);

    // Inputs (Editable to simulate full control)
    const [revenue, setRevenue] = useState(385000000000);
    const [netIncome, setNetIncome] = useState(97000000000);
    const [totalAssets, setTotalAssets] = useState(350000000000);
    const [totalEquity, setTotalEquity] = useState(62000000000);
    const [totalLiabilities, setTotalLiabilities] = useState(288000000000);
    const [freeCashFlow, setFreeCashFlow] = useState(105000000000);

    const triggerAnalysis = async () => {
        setIsLoading(true);
        setReportMarkdown(null);
        try {
            const response = await fetch("/api/research/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    asset_id: ticker,
                    research_type: researchType,
                    income_statement: {
                        revenue: Number(revenue),
                        gross_profit: Number(revenue) * 0.44,
                        ebitda: Number(revenue) * 0.33,
                        net_income: Number(netIncome),
                        operating_expense: Number(revenue) * 0.11,
                        interest_expense: 4000000000
                    },
                    balance_sheet: {
                        total_assets: Number(totalAssets),
                        total_liabilities: Number(totalLiabilities),
                        total_equity: Number(totalEquity),
                        cash_and_equivalents: 73000000000,
                        short_term_debt: 12000000000,
                        long_term_debt: 95000000000
                    },
                    cash_flow: {
                        operating_cash_flow: Number(freeCashFlow) + 15000000000,
                        capital_expenditure: 15000000000,
                        dividends_paid: 15000000000,
                        share_repurchase: 77000000000
                    },
                    news_articles: [
                        { headline: `${ticker} launches revolutionary spatial computing models`, content: "Analysts express bullish growth prospects after recent product unveiling.", category: "corporate", timestamp: "2026-07-23" },
                        { headline: "Regulatory authorities detail new antitrust guidelines", content: "Antitrust changes of concern but expected to be navigable.", category: "regulatory", timestamp: "2026-07-22" },
                        { headline: `${ticker} announces solid quarterly stock buybacks plan`, content: "Dividend plans and stock buyback program expanded.", category: "corporate", timestamp: "2026-07-20" }
                    ],
                    macro_indicators: {
                        bond_yield_10y: 4.15,
                        bond_yield_2y: 4.45,
                        cpi_yoy: 2.9,
                        fed_funds_rate: 5.25,
                        gdp_growth_qoy: 2.2
                    },
                    technical_summary: {
                        rsi_14: 58.6,
                        sma_200_trend: "BULLISH",
                        key_support: 182.0,
                        key_resistance: 198.5
                    }
                })
            });
            const data = await response.json();
            if (data.status === "SUCCESS") {
                setSnapshotId(data.snapshot_id);
                setConfidenceScore(data.confidence_score);
                setRegime(data.regime);

                // Fetch full snapshot details
                const detailResponse = await fetch(`/api/research/snapshot/${data.snapshot_id}`);
                const detailData = await detailResponse.json();
                setSnapshotDetails(detailData);
            }
        } catch (error) {
            console.error("Analysis trigger failed", error);
        } finally {
            setIsLoading(false);
        }
    };

    const generateReportDoc = async () => {
        if (!snapshotId) return;
        setIsGeneratingReport(true);
        try {
            const response = await fetch("/api/research/report", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ snapshot_id: snapshotId })
            });
            const data = await response.json();
            setReportMarkdown(data.report);
            setActiveTab("report");
        } catch (error) {
            console.error("Report generation failed", error);
        } finally {
            setIsGeneratingReport(false);
        }
    };

    return (
        <div className="min-h-screen bg-[#080B11] text-[#ECEFF4] p-6 font-sans">
            {/* Header branding */}
            <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 border-b border-[#1E293B] pb-6 gap-4">
                <div className="flex items-center space-x-3">
                    <div className="bg-gradient-to-tr from-[#3B82F6] to-[#8B5CF6] p-2 rounded-xl shadow-lg shadow-blue-500/10">
                        <Brain className="h-6 w-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
                            Advanced AI Research Assistant <span className="text-xs bg-blue-900/50 text-[#38BDF8] border border-blue-700/50 rounded-full px-2.5 py-0.5 font-medium">Market Intelligence Hub</span>
                        </h1>
                        <p className="text-xs text-[#94A3B8] mt-0.5">Centralized, explainable research snapshots with verified sources & indicators confluence.</p>
                    </div>
                </div>

                {/* Direct quick inputs */}
                <div className="flex flex-wrap items-center gap-3">
                    <input
                        type="text"
                        value={ticker}
                        onChange={(e) => setTicker(e.target.value.toUpperCase())}
                        className="bg-[#0F172A] border border-[#1E293B] rounded-lg px-3 py-1.5 text-sm font-bold text-center w-24 text-white focus:outline-none focus:border-blue-500"
                        placeholder="AAPL"
                    />
                    <select
                        value={researchType}
                        onChange={(e) => setResearchType(e.target.value)}
                        className="bg-[#0F172A] border border-[#1E293B] rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-blue-500"
                    >
                        <option value="EQUITY">Equities</option>
                        <option value="OPTIONS">Options</option>
                        <option value="CRYPTO">Cryptocurrencies</option>
                        <option value="FOREX">Currencies</option>
                    </select>
                    <button
                        onClick={triggerAnalysis}
                        disabled={isLoading}
                        className="bg-blue-600 hover:bg-blue-500 disabled:bg-blue-800 text-white rounded-lg px-4 py-1.5 text-sm font-bold flex items-center gap-2 transition"
                    >
                        {isLoading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Cpu className="h-4 w-4" />}
                        {isLoading ? "Analyzing..." : "Generate Snapshot"}
                    </button>
                </div>
            </div>

            {/* Empty State vs Main Grid */}
            {!snapshotDetails ? (
                <div className="flex flex-col items-center justify-center py-20 text-center max-w-lg mx-auto bg-[#0F172A]/40 border border-[#1E293B] rounded-2xl p-8 backdrop-blur-sm">
                    <Brain className="h-12 w-12 text-[#3B82F6] mb-4 animate-pulse" />
                    <h3 className="text-lg font-bold text-white">No Asset Snapshot Loaded</h3>
                    <p className="text-xs text-[#94A3B8] mt-2 mb-6">
                        Enter an asset symbol above to run our centralized Research Intelligence Engine.
                        It will compile financial sheets, news sentiment, macro regime indicators, and alternative metrics into a single reproducible research snapshot.
                    </p>
                    <div className="grid grid-cols-2 gap-4 w-full">
                        <div className="bg-[#1E293B]/50 p-3 rounded-lg text-left border border-[#1E293B]">
                            <span className="block text-xs font-bold text-white">Equities</span>
                            <span className="text-[10px] text-[#94A3B8]">Parse balance sheets, margins, FCF and cap allocation.</span>
                        </div>
                        <div className="bg-[#1E293B]/50 p-3 rounded-lg text-left border border-[#1E293B]">
                            <span className="block text-xs font-bold text-white">Sentiment & Macro</span>
                            <span className="text-[10px] text-[#94A3B8]">Incorporate yield curves, Central Bank policies, CPI and news feeds.</span>
                        </div>
                    </div>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                    {/* Sidebar Overview */}
                    <div className="lg:col-span-1 space-y-6">
                        {/* Snapshot badge */}
                        <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-5 space-y-4">
                            <span className="text-xs font-semibold uppercase tracking-wider text-[#94A3B8]">Immutable Snapshot</span>
                            <div>
                                <h3 className="text-2xl font-black text-white">{snapshotDetails.asset_id}</h3>
                                <span className="text-[10px] text-blue-400 font-mono block mt-1 break-all">ID: {snapshotDetails.id}</span>
                            </div>

                            <div className="border-t border-[#1D2533] pt-4">
                                <span className="text-xs text-[#94A3B8] block mb-1">AI Recommendation Confidence</span>
                                <div className="flex items-center gap-3">
                                    <div className="flex-1 bg-[#1E293B] rounded-full h-2.5 overflow-hidden">
                                        <div
                                            className="bg-gradient-to-r from-blue-500 to-green-400 h-full"
                                            style={{ width: `${(confidenceScore || 0) * 100}%` }}
                                        />
                                    </div>
                                    <span className="text-sm font-bold text-green-400">{(confidenceScore || 0) * 100}%</span>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-2 text-xs pt-2">
                                <div className="bg-[#1A2333]/50 p-2 rounded">
                                    <span className="text-[#94A3B8] block text-[10px]">Macro Regime</span>
                                    <span className="font-bold text-white">{regime}</span>
                                </div>
                                <div className="bg-[#1A2333]/50 p-2 rounded">
                                    <span className="text-[#94A3B8] block text-[10px]">Type</span>
                                    <span className="font-bold text-white">{snapshotDetails.research_type}</span>
                                </div>
                            </div>

                            <button
                                onClick={generateReportDoc}
                                disabled={isGeneratingReport}
                                className="w-full bg-[#1E293B] hover:bg-[#2A374A] border border-[#2D3748] text-white rounded-lg py-2 text-xs font-bold flex items-center justify-center gap-2 transition"
                            >
                                <Printer className="h-4 w-4" />
                                {isGeneratingReport ? "Generating Memo..." : "Compile Research Memo"}
                            </button>
                        </div>

                        {/* Quick Inputs panel */}
                        <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-5 space-y-4">
                            <span className="text-xs font-semibold uppercase tracking-wider text-[#94A3B8] block">Simulation Parameters</span>
                            <div className="space-y-3">
                                <div>
                                    <label className="text-[10px] text-[#94A3B8] block mb-1">Quarterly Revenue ($)</label>
                                    <input
                                        type="number"
                                        value={revenue}
                                        onChange={(e) => setRevenue(Number(e.target.value))}
                                        className="w-full bg-[#080B11] border border-[#1E293B] rounded px-2.5 py-1 text-xs text-white"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-[#94A3B8] block mb-1">Net Income ($)</label>
                                    <input
                                        type="number"
                                        value={netIncome}
                                        onChange={(e) => setNetIncome(Number(e.target.value))}
                                        className="w-full bg-[#080B11] border border-[#1E293B] rounded px-2.5 py-1 text-xs text-white"
                                    />
                                </div>
                                <div>
                                    <label className="text-[10px] text-[#94A3B8] block mb-1">Total Assets ($)</label>
                                    <input
                                        type="number"
                                        value={totalAssets}
                                        onChange={(e) => setTotalAssets(Number(e.target.value))}
                                        className="w-full bg-[#080B11] border border-[#1E293B] rounded px-2.5 py-1 text-xs text-white"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Main Workspace Area tabs */}
                    <div className="lg:col-span-3 space-y-6">
                        <div className="flex bg-[#0F172A] rounded-xl p-1.5 border border-[#1E293B] overflow-x-auto gap-1">
                            {[
                                { id: "company", label: "Fundamental Analyser", icon: DollarSign },
                                { id: "news", label: "News Intelligence", icon: BookOpen },
                                { id: "macro", label: "Macro Factors", icon: Globe },
                                { id: "evidence", label: "Evidence & Citations", icon: FileText },
                                { id: "report", label: "Report Memo Viewer", icon: Award }
                            ].map((tab) => {
                                const Icon = tab.icon;
                                return (
                                    <button
                                        key={tab.id}
                                        onClick={() => setActiveTab(tab.id)}
                                        className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold transition whitespace-nowrap ${activeTab === tab.id
                                            ? "bg-[#1E293B] text-white"
                                            : "text-[#94A3B8] hover:text-white"
                                            }`}
                                    >
                                        <Icon className="h-4 w-4" />
                                        {tab.label}
                                    </button>
                                );
                            })}
                        </div>

                        {/* COMPONENT 1: FUNDAMENTAL ANALYSER */}
                        {activeTab === "company" && (
                            <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-6 space-y-6">
                                <h3 className="text-base font-bold text-white">Company Balance Sheet & Ratios Analyzer</h3>
                                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg">
                                        <span className="text-[10px] text-[#94A3B8] block">Gross Margin</span>
                                        <span className="text-lg font-bold text-white">{(snapshotDetails.news_references?.margins?.gross_margin || 0.44 * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg">
                                        <span className="text-[10px] text-[#94A3B8] block">Net Margin</span>
                                        <span className="text-lg font-bold text-white">{(Number(netIncome) / Number(revenue) * 100).toFixed(1)}%</span>
                                    </div>
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg">
                                        <span className="text-[10px] text-[#94A3B8] block">Debt to Equity</span>
                                        <span className="text-lg font-bold text-white">{(Number(totalLiabilities) / Number(totalEquity)).toFixed(2)}x</span>
                                    </div>
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg">
                                        <span className="text-[10px] text-[#94A3B8] block">Current Liquidity Ratio</span>
                                        <span className="text-lg font-bold text-white">{(Number(totalAssets) / Number(totalLiabilities)).toFixed(2)}x</span>
                                    </div>
                                </div>

                                <div className="border-t border-[#1E293B] pt-4">
                                    <h4 className="text-xs font-bold text-[#94A3B8] uppercase tracking-wider mb-3">Capital Allocation Policy</h4>
                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                        <div className="bg-[#080B11]/50 border border-[#1E293B] p-4 rounded-lg flex items-center justify-between">
                                            <div>
                                                <span className="text-xs text-white font-bold">Free Cash Flow</span>
                                                <p className="text-[10px] text-[#94A3B8]">Operating CF minus CAPEX investments</p>
                                            </div>
                                            <span className="text-sm font-mono text-green-400 font-bold">${(freeCashFlow / 1e9).toFixed(1)}B</span>
                                        </div>
                                        <div className="bg-[#080B11]/50 border border-[#1E293B] p-4 rounded-lg flex items-center justify-between">
                                            <div>
                                                <span className="text-xs text-white font-bold">Payout Yield Proxy</span>
                                                <p className="text-[10px] text-[#94A3B8]">Net income divided return ratio</p>
                                            </div>
                                            <span className="text-sm font-mono text-indigo-400 font-bold">15.4%</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* COMPONENT 2: NEWS INTELLIGENCE */}
                        {activeTab === "news" && (
                            <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-6 space-y-6">
                                <div className="flex items-center justify-between">
                                    <h3 className="text-base font-bold text-white">Corporate Announcements & News Streams</h3>
                                    <span className="text-xs bg-[#1E293B] px-3 py-1 rounded text-[#38BDF8]">
                                        Sentiment score: {snapshotDetails.news_references?.aggregated_sentiment_score?.toFixed(2)}
                                    </span>
                                </div>

                                <div className="space-y-4">
                                    {snapshotDetails.news_references?.categories?.corporate_announcements?.map((item: any, idx: number) => (
                                        <div key={idx} className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg flex items-start justify-between gap-4">
                                            <div>
                                                <div className="flex items-center gap-2 mb-1">
                                                    <span className="bg-blue-900/40 text-blue-400 border border-blue-800 text-[10px] px-2 py-0.5 rounded font-bold uppercase">Corporate</span>
                                                    <span className="text-[10px] text-gray-500 font-mono">{item.timestamp}</span>
                                                </div>
                                                <span className="text-sm text-white font-semibold">{item.headline}</span>
                                            </div>
                                            <span className="text-xs font-bold text-green-400">+{item.sentiment?.toFixed(2)}</span>
                                        </div>
                                    ))}
                                    {snapshotDetails.news_references?.categories?.regulatory_changes?.map((item: any, idx: number) => (
                                        <div key={idx} className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg flex items-start justify-between gap-4">
                                            <div>
                                                <div className="flex items-center gap-2 mb-1">
                                                    <span className="bg-red-950 text-red-400 border border-red-900 text-[10px] px-2 py-0.5 rounded font-bold uppercase">Regulatory</span>
                                                    <span className="text-[10px] text-gray-500 font-mono">{item.timestamp}</span>
                                                </div>
                                                <span className="text-sm text-white font-semibold">{item.headline}</span>
                                            </div>
                                            <span className="text-xs font-bold text-yellow-500">{item.sentiment?.toFixed(2)}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* COMPONENT 3: MACRO FACTORS */}
                        {activeTab === "macro" && (
                            <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-6 space-y-6">
                                <h3 className="text-base font-bold text-white">Central Bank & Interest Rates Dashboard</h3>
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg space-y-1">
                                        <span className="text-[10px] text-[#94A3B8] block">Fed Funds Rate</span>
                                        <span className="text-xl font-bold text-white">{snapshotDetails.macroeconomic_context?.inflation_and_policy?.fed_funds_rate}%</span>
                                        <p className="text-[10px] text-[#94A3B8]">Current Central Bank target level.</p>
                                    </div>
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg space-y-1">
                                        <span className="text-[10px] text-[#94A3B8] block">Inflation CPI (YoY)</span>
                                        <span className="text-xl font-bold text-white">{snapshotDetails.macroeconomic_context?.inflation_and_policy?.cpi_yoy}%</span>
                                        <p className="text-[10px] text-[#94A3B8]">Consumer Price index growth.</p>
                                    </div>
                                    <div className="bg-[#080B11] border border-[#1E293B] p-4 rounded-lg space-y-1">
                                        <span className="text-[10px] text-[#94A3B8] block">10Y-2Y Yield Spread</span>
                                        <span className={`text-xl font-bold ${snapshotDetails.macroeconomic_context?.yield_curve?.is_inverted ? "text-red-400" : "text-green-400"}`}>
                                            {snapshotDetails.macroeconomic_context?.yield_curve?.spread_10y_2y?.toFixed(2)}%
                                        </span>
                                        <p className="text-[10px] text-[#94A3B8]">Yield curve inversion risk tracker.</p>
                                    </div>
                                </div>

                                <div className="bg-[#1A2333]/30 border border-blue-900/50 p-4 rounded-lg flex items-center justify-between">
                                    <div>
                                        <span className="text-sm text-white font-bold">Policy Stance Mapping</span>
                                        <p className="text-xs text-[#94A3B8]">Aggregate central bank macroeconomic alignment directives.</p>
                                    </div>
                                    <span className="bg-blue-900/50 text-[#38BDF8] border border-blue-700/50 px-4 py-1 rounded text-xs font-bold uppercase tracking-wider">
                                        {snapshotDetails.macroeconomic_context?.inflation_and_policy?.central_bank_bias}
                                    </span>
                                </div>
                            </div>
                        )}

                        {/* COMPONENT 4: EVIDENCE & CITATIONS */}
                        {activeTab === "evidence" && (
                            <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-6 space-y-6">
                                <h3 className="text-base font-bold text-white">Central Reasoning & Supporting Evidence</h3>
                                <div className="space-y-4">
                                    {/* Cases */}
                                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                        <div className="border border-green-500/20 bg-green-500/[0.02] p-4 rounded-lg">
                                            <span className="text-xs font-bold text-green-400 block mb-2">🐂 Bull Case scenario</span>
                                            <p className="text-xs text-[#ECEFF4] leading-relaxed">{snapshotDetails.bull_case}</p>
                                        </div>
                                        <div className="border border-red-500/20 bg-red-500/[0.02] p-4 rounded-lg">
                                            <span className="text-xs font-bold text-red-400 block mb-2">🐻 Bear Case scenario</span>
                                            <p className="text-xs text-[#ECEFF4] leading-relaxed">{snapshotDetails.bear_case}</p>
                                        </div>
                                        <div className="border border-indigo-500/20 bg-indigo-500/[0.02] p-4 rounded-lg">
                                            <span className="text-xs font-bold text-indigo-400 block mb-2">🎯 Base Case scenario</span>
                                            <p className="text-xs text-[#ECEFF4] leading-relaxed">{snapshotDetails.base_case}</p>
                                        </div>
                                    </div>

                                    {/* Citations list */}
                                    <div className="border-t border-[#1E293B] pt-4 space-y-3">
                                        <span className="text-xs font-bold text-[#94A3B8] uppercase tracking-wider">Verified Document Citations</span>
                                        <div className="space-y-2">
                                            {snapshotDetails.citations?.map((cit: any, idx: number) => (
                                                <div key={idx} className="bg-[#080B11] border border-[#1E293B] p-3 rounded flex items-center justify-between text-xs">
                                                    <div>
                                                        <span className="bg-[#1E293B] text-[#38BDF8] px-1.5 py-0.5 rounded font-mono text-[10px] mr-2">{cit.citation_id}</span>
                                                        <span className="text-white font-medium">{cit.title}</span>
                                                    </div>
                                                    <span className="text-gray-500">Source weight: {(cit.confidence_weight * 100).toFixed(0)}%</span>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* COMPONENT 5: RENDERED REPORT VIEW */}
                        {activeTab === "report" && (
                            <div className="bg-[#0F172A] border border-[#1E293B] rounded-xl p-6 space-y-6">
                                <h3 className="text-base font-bold text-white">Compiled Investment Memo PDF/Markdown</h3>
                                {reportMarkdown ? (
                                    <pre className="bg-[#080B11] border border-[#1E293B] p-6 rounded-lg text-xs text-[#A3BE8C] font-mono whitespace-pre-wrap leading-relaxed max-h-[500px] overflow-y-auto">
                                        {reportMarkdown}
                                    </pre>
                                ) : (
                                    <div className="py-20 flex flex-col items-center justify-center text-center space-y-4">
                                        <Printer className="h-8 w-8 text-gray-600" />
                                        <div>
                                            <span className="text-sm font-bold text-white">No compiled report document found in context cache.</span>
                                            <p className="text-xs text-[#94A3B8] mt-1">Click the "Compile Research Memo" button on the left sidebar to generate LaTeX PDF.</p>
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
