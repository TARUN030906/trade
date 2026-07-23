'use client';

import React, { useState } from 'react';
import {
    TrendingUp,
    BarChart,
    GitBranch,
    Shield,
    Activity,
    Download,
    Percent,
    Calendar,
    Compass,
    ArrowUpRight,
    ArrowDownRight,
    Award,
    Zap,
    Grid
} from 'lucide-react';

interface SectorAttribution {
    sector: string;
    portfolioWeight: number;
    benchmarkWeight: number;
    allocationEffect: number;
    selectionEffect: number;
    interactionEffect: number;
    totalEffect: number;
}

interface FactorExposure {
    name: string;
    value: number;
    description: string;
}

export default function PerformanceDashboard() {
    const [activeTab, setActiveTab] = useState<'returns' | 'attribution' | 'factors' | 'execution'>('returns');
    const [selectedBenchmark, setSelectedBenchmark] = useState('NIFTY 50');

    // Sample data simulating PerformanceAnalyticsSnapshot
    const performanceSummary = {
        twr: 0.1852,
        mwr: 0.1741,
        annualizedReturn: 0.224,
        maximumDrawdown: 0.082,
        sharpe: 2.15,
        sortino: 2.45,
        calmar: 2.73,
        treynor: 0.165,
        informationRatio: 0.85,
        ulcerIndex: 3.42,
        alpha: 0.042,
        beta: 1.05
    };

    const attributions: SectorAttribution[] = [
        { sector: 'Technology', portfolioWeight: 0.35, benchmarkWeight: 0.25, allocationEffect: 0.012, selectionEffect: 0.018, interactionEffect: 0.005, totalEffect: 0.035 },
        { sector: 'Financials', portfolioWeight: 0.25, benchmarkWeight: 0.30, allocationEffect: -0.002, selectionEffect: 0.008, interactionEffect: -0.001, totalEffect: 0.005 },
        { sector: 'Healthcare', portfolioWeight: 0.15, benchmarkWeight: 0.12, allocationEffect: 0.003, selectionEffect: -0.004, interactionEffect: -0.001, totalEffect: -0.002 },
        { sector: 'Consumer Goods', portfolioWeight: 0.15, benchmarkWeight: 0.18, allocationEffect: 0.001, selectionEffect: 0.005, interactionEffect: -0.001, totalEffect: 0.005 },
        { sector: 'Energy', portfolioWeight: 0.10, benchmarkWeight: 0.15, allocationEffect: 0.004, selectionEffect: -0.006, interactionEffect: 0.001, totalEffect: -0.001 }
    ];

    const factors: FactorExposure[] = [
        { name: 'Market (Beta)', value: 1.05, description: 'Sensitivity to benchmark index returns.' },
        { name: 'Size (SMB)', value: 0.18, description: 'Tilt toward small cap growth securities.' },
        { name: 'Value (HML)', value: -0.32, description: 'Tilt vs cheap book/market value assets.' },
        { name: 'Momentum (UMD)', value: 0.45, description: 'Exposure to past winners performance trends.' },
        { name: 'Volatility (Low Vol)', value: -0.12, description: 'Tilt toward standard deviation defensive stocks.' },
        { name: 'Quality (QMJ)', value: 0.28, description: 'Tilt toward high ROE/low leverage models.' }
    ];

    const executionQuality = {
        slippageBps: 1.45,
        implementationShortfallUsd: 18500,
        averageLatencyMs: 142,
        marketImpactBps: 0.82,
        winRate: 0.58,
        profitFactor: 1.82,
        holdingPeriodHours: 42.5
    };

    const handleExportPDF = () => {
        alert("Exporting Institutional PDF Report...");
    };

    return (
        <div className="min-h-screen text-slate-100 p-6 space-y-6" style={{ background: 'linear-gradient(135deg, #0b111e 0%, #03060a 100%)' }}>

            {/* Top Banner */}
            <div className="flex flex-col md:flex-row md:items-center justify-between p-6 rounded-2xl border border-slate-800 bg-slate-900/40 backdrop-blur-md">
                <div>
                    <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-red-400 to-rose-350 bg-clip-text text-transparent">
                        Institutional Performance & Attribution
                    </h1>
                    <p className="text-slate-400 text-sm mt-1">
                        Analyze time-weighted returns, sector Brinson attributions, Fama-French multi-factors, and trade slippage analytics.
                    </p>
                </div>

                <div className="mt-4 md:mt-0 flex gap-2">
                    <select
                        value={selectedBenchmark}
                        onChange={e => setSelectedBenchmark(e.target.value)}
                        className="bg-slate-900 border border-slate-800 text-xs text-slate-200 px-3 py-2 rounded-xl focus:outline-none focus:border-red-500/50"
                    >
                        <option>NIFTY 50</option>
                        <option>NIFTY 500</option>
                        <option>BANK NIFTY</option>
                        <option>Blended Growth (60/40)</option>
                    </select>
                    <button
                        onClick={handleExportPDF}
                        className="bg-red-550 hover:bg-red-600 text-white px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5"
                    >
                        <Download className="h-4 w-4" /> Export Report
                    </button>
                </div>
            </div>

            {/* Tabs Menu */}
            <div className="flex flex-wrap gap-2 border-b border-slate-850 pb-px">
                <button
                    onClick={() => setActiveTab('returns')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'returns' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Performance Returns & Ratios
                </button>
                <button
                    onClick={() => setActiveTab('attribution')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'attribution' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Brinson Sector Attribution
                </button>
                <button
                    onClick={() => setActiveTab('factors')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'factors' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Factor Exposure Analysis
                </button>
                <button
                    onClick={() => setActiveTab('execution')}
                    className={`px-4 py-2.5 text-sm font-bold border-b-2 transition ${activeTab === 'execution' ? 'border-red-400 text-red-400' : 'border-transparent text-slate-450 hover:text-slate-200'}`}
                >
                    Execution Quality & Slippage
                </button>
            </div>

            {/* Content */}
            <div className="space-y-6">

                {/* Tab 1: Returns & Ratios */}
                {activeTab === 'returns' && (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">

                        {/* Cards */}
                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Time-Weighted Return</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{(performanceSummary.twr * 100).toFixed(2)}%</span>
                                <span className="text-emerald-450 text-xs flex items-center font-bold">
                                    <ArrowUpRight className="h-3 w-3" /> +1.2% vs Benchmark
                                </span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Money-Weighted Return</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{(performanceSummary.mwr * 100).toFixed(2)}%</span>
                                <span className="text-slate-450 text-xs">Adjusted for cash flows</span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Sharpe / Sortino</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{performanceSummary.sharpe}</span>
                                <span className="text-slate-450 text-xs">/ {performanceSummary.sortino} Sortino</span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Max Drawdown</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-red-400">{(performanceSummary.maximumDrawdown * 100).toFixed(2)}%</span>
                                <span className="text-slate-400 text-xs">UI: {performanceSummary.ulcerIndex}</span>
                            </div>
                        </div>

                        {/* Ratios Table */}
                        <div className="md:col-span-2 lg:col-span-4 bg-slate-950/30 border border-slate-850 rounded-2xl p-5 space-y-4">
                            <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider font-semibold">Downside & Risk-Adjusted Analytics</h3>

                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl text-center">
                                    <div className="text-xs text-slate-455">Calmar Ratio</div>
                                    <div className="text-lg font-bold text-slate-200 mt-1">{performanceSummary.calmar}</div>
                                </div>
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl text-center">
                                    <div className="text-xs text-slate-455">Treynor Ratio</div>
                                    <div className="text-lg font-bold text-slate-200 mt-1">{performanceSummary.treynor}</div>
                                </div>
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl text-center">
                                    <div className="text-xs text-slate-455">Information Ratio</div>
                                    <div className="text-lg font-bold text-slate-200 mt-1">{performanceSummary.informationRatio}</div>
                                </div>
                                <div className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl text-center">
                                    <div className="text-xs text-slate-455">Benchmark Beta</div>
                                    <div className="text-lg font-bold text-slate-200 mt-1">{performanceSummary.beta}</div>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 2: Brinson Attribution */}
                {activeTab === 'attribution' && (
                    <div className="border border-slate-850 bg-slate-950/40 rounded-2xl p-6 space-y-6">
                        <div>
                            <span className="text-xs text-red-400 font-extrabold uppercase">Brinson-Fachler Model</span>
                            <h2 className="text-xl font-bold mt-1">Sector Attribution Breakdowns</h2>
                            <p className="text-xs text-slate-455 mt-1 font-mono">
                                Active Return = Allocation Effect + Selection Effect + Interaction Effect.
                            </p>
                        </div>

                        <div className="overflow-x-auto">
                            <table className="w-full text-left text-xs font-mono">
                                <thead>
                                    <tr className="border-b border-slate-850 text-slate-500 uppercase">
                                        <th className="pb-3 font-semibold">Sector</th>
                                        <th className="pb-3 text-right">Portfolio Wt</th>
                                        <th className="pb-3 text-right">Benchmark Wt</th>
                                        <th className="pb-3 text-right text-purple-400">Allocation Effect</th>
                                        <th className="pb-3 text-right text-blue-400">Selection Effect</th>
                                        <th className="pb-3 text-right text-teal-400">Interaction Effect</th>
                                        <th className="pb-3 text-right font-bold text-slate-350">Total Effect</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-slate-900 text-slate-310">
                                    {attributions.map(a => (
                                        <tr key={a.sector} className="hover:bg-slate-900/20">
                                            <td className="py-3.5 font-bold text-slate-200">{a.sector}</td>
                                            <td className="py-3.5 text-right">{(a.portfolioWeight * 100).toFixed(0)}%</td>
                                            <td className="py-3.5 text-right">{(a.benchmarkWeight * 100).toFixed(0)}%</td>
                                            <td className={`py-3.5 text-right ${a.allocationEffect >= 0 ? 'text-emerald-450' : 'text-red-400'}`}>
                                                {(a.allocationEffect * 100).toFixed(2)}%
                                            </td>
                                            <td className={`py-3.5 text-right ${a.selectionEffect >= 0 ? 'text-emerald-450' : 'text-red-400'}`}>
                                                {(a.selectionEffect * 100).toFixed(2)}%
                                            </td>
                                            <td className={`py-3.5 text-right ${a.interactionEffect >= 0 ? 'text-emerald-450' : 'text-red-400'}`}>
                                                {(a.interactionEffect * 100).toFixed(2)}%
                                            </td>
                                            <td className={`py-3.5 text-right font-extrabold ${a.totalEffect >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                                                {(a.totalEffect * 100).toFixed(2)}%
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>

                        {/* Totals Summary */}
                        <div className="bg-slate-900/35 border border-slate-900 p-4 rounded-xl flex flex-wrap gap-6 justify-between items-center">
                            <span className="text-xs font-bold uppercase tracking-wider text-slate-400">Attribution Totals</span>
                            <div className="flex gap-6 text-xs font-mono">
                                <div>
                                    <span className="text-slate-500">Allocation Effect:</span>{' '}
                                    <span className="text-emerald-450 font-bold">+1.80%</span>
                                </div>
                                <div>
                                    <span className="text-slate-500">Selection Effect:</span>{' '}
                                    <span className="text-emerald-450 font-bold">+2.10%</span>
                                </div>
                                <div>
                                    <span className="text-slate-500">Interaction Effect:</span>{' '}
                                    <span className="text-emerald-450 font-bold">+0.30%</span>
                                </div>
                                <div className="border-l border-slate-800 pl-6">
                                    <span className="text-slate-400 font-bold">Total Active Return:</span>{' '}
                                    <span className="text-emerald-400 font-extrabold">+4.20%</span>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 3: Factor Exposure Dashboard */}
                {activeTab === 'factors' && (
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                        {/* Factor exposures table */}
                        <div className="lg:col-span-2 border border-slate-850 bg-slate-950/40 rounded-2xl p-5 space-y-4">
                            <h2 className="text-lg font-bold">Systemic Risk Factor Beta Dials</h2>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                                {factors.map(f => (
                                    <div key={f.name} className="bg-slate-900/30 border border-slate-900 p-4 rounded-xl space-y-1">
                                        <div className="flex justify-between items-center text-xs">
                                            <span className="font-bold text-slate-200">{f.name}</span>
                                            <span className={`font-mono text-sm font-extrabold ${f.value >= 0 ? 'text-red-400' : 'text-blue-400'}`}>
                                                {f.value >= 0 ? '+' : ''}{f.value.toFixed(2)}
                                            </span>
                                        </div>
                                        <p className="text-[10px] text-slate-455 font-mono leading-relaxed mt-2">{f.description}</p>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Regression parameters */}
                        <div className="border border-slate-850 bg-slate-950/40 rounded-2xl p-5 space-y-4">
                            <h2 className="text-xs uppercase font-extrabold tracking-wider text-red-500">Regression Metrics</h2>

                            <div className="space-y-3 font-mono text-xs">
                                <div className="flex justify-between border-b border-slate-900 pb-2">
                                    <span className="text-slate-500">Systemic R-Squared</span>
                                    <span className="text-slate-300">0.892</span>
                                </div>
                                <div className="flex justify-between border-b border-slate-900 pb-2">
                                    <span className="text-slate-500">Unsystemic Risk</span>
                                    <span className="text-slate-300">10.8%</span>
                                </div>
                                <div className="flex justify-between border-b border-slate-900 pb-2">
                                    <span className="text-slate-500">Jensen Alpha</span>
                                    <span className="text-emerald-450 font-bold">+4.2%</span>
                                </div>
                                <div className="flex justify-between pb-1">
                                    <span className="text-slate-500">Calculation Frequency</span>
                                    <span className="text-slate-400">Daily rolls</span>
                                </div>
                            </div>
                        </div>

                    </div>
                )}

                {/* Tab 4: Execution Quality */}
                {activeTab === 'execution' && (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Average Slippage</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{executionQuality.slippageBps} bps</span>
                                <span className="text-slate-450 text-xs">Arrival vs Execution</span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Implementation Shortfall</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">${executionQuality.implementationShortfallUsd.toLocaleString()}</span>
                                <span className="text-slate-450 text-xs">Total cost overhead</span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Average Latency</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{executionQuality.averageLatencyMs} ms</span>
                                <span className="text-slate-450 text-xs">Fill response time</span>
                            </div>
                        </div>

                        <div className="bg-slate-950/50 border border-slate-850 p-5 rounded-2xl flex flex-col justify-between">
                            <span className="text-xs text-slate-450 uppercase font-semibold">Win Rate / Profit Factor</span>
                            <div className="mt-4 flex items-baseline gap-2">
                                <span className="text-3xl font-extrabold text-slate-100">{(executionQuality.winRate * 100).toFixed(0)}%</span>
                                <span className="text-slate-400 text-xs">{executionQuality.profitFactor} profit factor</span>
                            </div>
                        </div>

                        {/* Hold times */}
                        <div className="md:col-span-2 lg:col-span-4 bg-slate-950/30 border border-slate-850 rounded-2xl p-5 text-xs font-mono">
                            <div className="flex justify-between items-center text-xs font-bold text-slate-440 uppercase tracking-wider mb-2">
                                <span>Hold Period Distribution</span>
                                <span>Avg: {executionQuality.holdingPeriodHours} Hrs</span>
                            </div>
                            <p className="text-slate-450 leading-relaxed max-w-xl">
                                Execution models analyze the average duration portfolios maintain open exposures to identify liquidity cost structures and timing impact.
                            </p>
                        </div>

                    </div>
                )}

            </div>

        </div>
    );
}
