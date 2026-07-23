"use client";

import React from "react";
import {
    TrendingUp, TrendingDown, DollarSign, Shield,
    BarChart2, Activity, PieChart, Info
} from "lucide-react";
import { PortfolioSnapshot } from "../../types/portfolio";

interface PortfolioDashboardProps {
    snapshot: PortfolioSnapshot;
}

export const PortfolioDashboard: React.FC<PortfolioDashboardProps> = ({ snapshot }) => {
    const equity = snapshot.cash_balance + snapshot.total_market_value;
    const isPnlPositive = snapshot.unrealized_pnl + snapshot.realized_pnl >= 0;
    const totalPnL = snapshot.unrealized_pnl + snapshot.realized_pnl;

    // Format helpers
    const formatUSD = (val: number) => {
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(val);
    };

    const formatPercent = (val: number) => {
        return `${(val * 100).toFixed(2)}%`;
    };

    return (
        <div className="space-y-6">
            {/* KPI Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                {/* Card 1: Net Asset Value */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-2xl relative overflow-hidden backdrop-blur-md">
                    <div className="absolute right-2 top-2 text-slate-800 opacity-20">
                        <DollarSign size={80} />
                    </div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Net Asset Value</p>
                    <h3 className="text-3xl font-extrabold text-white mt-2 font-mono">
                        {formatUSD(equity)}
                    </h3>
                    <div className="flex items-center gap-2 mt-4 text-xs font-medium text-slate-500">
                        <span className="text-slate-400">Cash:</span>
                        <span className="font-mono text-slate-200">{formatUSD(snapshot.cash_balance)}</span>
                    </div>
                </div>

                {/* Card 2: Total Return */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-2xl relative overflow-hidden backdrop-blur-md">
                    <div className="absolute right-2 top-2 text-slate-800 opacity-20">
                        {isPnlPositive ? <TrendingUp size={80} /> : <TrendingDown size={80} />}
                    </div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Total Return</p>
                    <h3 className={`text-3xl font-extrabold mt-2 font-mono ${isPnlPositive ? "text-emerald-400" : "text-rose-400"}`}>
                        {formatUSD(totalPnL)}
                    </h3>
                    <div className="flex items-center gap-2 mt-4 text-xs font-medium">
                        <span className={`flex items-center gap-0.5 ${isPnlPositive ? "text-emerald-500" : "text-rose-500"}`}>
                            {formatPercent(snapshot.total_return)}
                        </span>
                        <span className="text-slate-500">unrealized P&L:</span>
                        <span className="font-mono text-slate-300">{formatUSD(snapshot.unrealized_pnl)}</span>
                    </div>
                </div>

                {/* Card 3: Sharpe Ratio */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-2xl relative overflow-hidden backdrop-blur-md">
                    <div className="absolute right-2 top-2 text-slate-800 opacity-20">
                        <Activity size={80} />
                    </div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Sharpe Ratio</p>
                    <h3 className="text-3xl font-extrabold text-blue-400 mt-2 font-mono">
                        {snapshot.performance_summary.sharpe_ratio.toFixed(2)}
                    </h3>
                    <div className="flex items-center gap-2 mt-4 text-xs text-slate-500">
                        <span>Sortino:</span>
                        <span className="font-mono text-slate-300">{snapshot.performance_summary.sortino_ratio.toFixed(2)}</span>
                        <span className="mx-1">|</span>
                        <span>Win Rate:</span>
                        <span className="font-mono text-slate-300">{formatPercent(snapshot.performance_summary.win_rate)}</span>
                    </div>
                </div>

                {/* Card 4: Value at Risk (VaR 95%) */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-2xl relative overflow-hidden backdrop-blur-md">
                    <div className="absolute right-2 top-2 text-slate-800 opacity-20">
                        <Shield size={80} />
                    </div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Value at Risk (95%)</p>
                    <h3 className="text-3xl font-extrabold text-amber-500 mt-2 font-mono">
                        {formatUSD(snapshot.risk_summary.var_95)}
                    </h3>
                    <div className="flex items-center gap-2 mt-4 text-xs text-slate-500">
                        <span>Drawdown:</span>
                        <span className="font-mono text-red-400">{formatPercent(snapshot.performance_summary.max_drawdown)}</span>
                        <span className="mx-1">|</span>
                        <span>Beta:</span>
                        <span className="font-mono text-slate-300">{snapshot.risk_summary.beta.toFixed(2)}</span>
                    </div>
                </div>
            </div>

            {/* Allocations & Exposure Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Exposure summary panel */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl">
                    <div className="flex items-center justify-between pb-4 border-b border-slate-800 mb-6">
                        <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                            <BarChart2 size={16} className="text-indigo-400" /> Exposure Summary
                        </h4>
                        <span className="bg-slate-800 text-indigo-400 text-xs px-2 py-0.5 rounded-full font-semibold font-mono">
                            Leverage: {snapshot.exposure_summary.leverage.toFixed(2)}x
                        </span>
                    </div>

                    <div className="space-y-4">
                        <div>
                            <div className="flex justify-between text-xs text-slate-400 mb-1">
                                <span>Long Exposure</span>
                                <span className="font-mono text-emerald-400">{formatUSD(snapshot.exposure_summary.long_exposure)}</span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${Math.min(100, (snapshot.exposure_summary.long_exposure / (equity || 1)) * 100)}%` }}
                                />
                            </div>
                        </div>

                        <div>
                            <div className="flex justify-between text-xs text-slate-400 mb-1">
                                <span>Short Exposure</span>
                                <span className="font-mono text-rose-400">{formatUSD(snapshot.exposure_summary.short_exposure)}</span>
                            </div>
                            <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                                <div
                                    className="bg-rose-500 h-full rounded-full transition-all duration-500"
                                    style={{ width: `${Math.min(100, (snapshot.exposure_summary.short_exposure / (equity || 1)) * 100)}%` }}
                                />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4 mt-6 pt-4 border-t border-slate-850">
                            <div className="bg-slate-950 p-3 rounded-lg border border-slate-850">
                                <p className="text-xs text-slate-500 font-medium">Net Exposure</p>
                                <p className="text-lg font-bold font-mono text-slate-200 mt-1">
                                    {formatUSD(snapshot.exposure_summary.net_exposure)}
                                </p>
                            </div>
                            <div className="bg-slate-950 p-3 rounded-lg border border-slate-850">
                                <p className="text-xs text-slate-500 font-medium">Gross Exposure</p>
                                <p className="text-lg font-bold font-mono text-slate-200 mt-1">
                                    {formatUSD(snapshot.exposure_summary.gross_exposure)}
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Asset allocations summary */}
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-2xl">
                    <div className="flex items-center justify-between pb-4 border-b border-slate-800 mb-6">
                        <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-200 flex items-center gap-2">
                            <PieChart size={16} className="text-teal-400" /> Sector Concentrations
                        </h4>
                        <span className="text-slate-500 text-xs flex items-center gap-1">
                            <Info size={12} /> Allocations per value
                        </span>
                    </div>

                    <div className="space-y-3 max-h-[220px] overflow-y-auto pr-2">
                        {Object.keys(snapshot.risk_summary.sector_concentrations).length === 0 ? (
                            <p className="text-xs text-slate-500 italic text-center py-8">No assets held currently</p>
                        ) : (
                            Object.entries(snapshot.risk_summary.sector_concentrations).map(([sector, pct]) => (
                                <div key={sector}>
                                    <div className="flex justify-between text-xs mb-1">
                                        <span className="text-slate-300 font-medium">{sector}</span>
                                        <span className="font-mono text-slate-400">{formatPercent(pct)}</span>
                                    </div>
                                    <div className="w-full bg-slate-800 h-1.5 rounded-full">
                                        <div
                                            className="bg-indigo-400 h-full rounded-full transition-all duration-300"
                                            style={{ width: `${pct * 100}%` }}
                                        />
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};
