"use client";

import React, { useState } from "react";
import { BacktestResult, MonteCarloResult, OptimizationResult, StrategyDefinition, BacktestConfig } from "../../types/strategy";

interface BacktestDashboardProps {
    strategy: StrategyDefinition;
}

export const BacktestDashboard: React.FC<BacktestDashboardProps> = ({ strategy }) => {
    const [startDate, setStartDate] = useState("2026-01-01");
    const [endDate, setEndDate] = useState("2026-06-30");
    const [initialCapital, setInitialCapital] = useState(100000);
    const [slippageBps, setSlippageBps] = useState(2.0);
    const [commissionBps, setCommissionBps] = useState(5.0);

    const [isLoading, setIsLoading] = useState(false);
    const [backtestResult, setBacktestResult] = useState<BacktestResult | null>(null);
    const [mcResult, setMcResult] = useState<MonteCarloResult | null>(null);
    const [optResult, setOptResult] = useState<OptimizationResult | null>(null);

    const getBacktestConfig = (): BacktestConfig => ({
        start_date: startDate,
        end_date: endDate,
        initial_capital: initialCapital,
        slippage_bps: slippageBps,
        commission_bps: commissionBps,
        latency_ms: 10.0,
        spread_bps: 1.0,
        match_partial: true
    });

    const handleRunBacktest = async () => {
        setIsLoading(true);
        setBacktestResult(null);
        setMcResult(null);
        setOptResult(null);
        try {
            const res = await fetch(`http://localhost:8000/strategy/${strategy.id}/backtest`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(getBacktestConfig())
            });
            if (res.ok) {
                const data = await res.json();
                setBacktestResult(data);
            } else {
                console.error("Backtest failed");
            }
        } catch (err) {
            console.error(err);
        } finally {
            setIsLoading(false);
        }
    };

    const handleRunMonteCarlo = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`http://localhost:8000/strategy/${strategy.id}/monte-carlo`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    mc_config: { iterations: 100, sequence_len: 50 },
                    backtest_config: getBacktestConfig()
                })
            });
            if (res.ok) {
                const data = await res.json();
                setMcResult(data);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setIsLoading(false);
        }
    };

    const handleRunOptimizer = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`http://localhost:8000/strategy/${strategy.id}/optimize`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    opt_config: {
                        parameter_ranges: {
                            ema_fast_period: [10, 12, 14],
                            ema_slow_period: [24, 26, 28]
                        },
                        method: "GRID"
                    },
                    backtest_config: getBacktestConfig()
                })
            });
            if (res.ok) {
                const data = await res.json();
                setOptResult(data);
            }
        } catch (err) {
            console.error(err);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            {/* Parameter Control Panel */}
            <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                <h2 className="text-lg font-bold text-white mb-4">Backtest Simulator Settings</h2>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Start Date</label>
                        <input
                            type="date"
                            value={startDate}
                            onChange={(e) => setStartDate(e.target.value)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white"
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">End Date</label>
                        <input
                            type="date"
                            value={endDate}
                            onChange={(e) => setEndDate(e.target.value)}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white"
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Initial Balance ($)</label>
                        <input
                            type="number"
                            value={initialCapital}
                            onChange={(e) => setInitialCapital(Number(e.target.value))}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white"
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Slippage (BPS)</label>
                        <input
                            type="number"
                            step="0.5"
                            value={slippageBps}
                            onChange={(e) => setSlippageBps(Number(e.target.value))}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white"
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-semibold text-slate-400 uppercase mb-1">Commissions (BPS)</label>
                        <input
                            type="number"
                            step="0.5"
                            value={commissionBps}
                            onChange={(e) => setCommissionBps(Number(e.target.value))}
                            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-white"
                        />
                    </div>
                </div>

                <div className="flex flex-wrap gap-3 mt-5">
                    <button
                        onClick={handleRunBacktest}
                        disabled={isLoading}
                        className="bg-violet-650 hover:bg-violet-700 text-white font-bold py-2 px-4 rounded-lg text-xs transition duration-150 disabled:opacity-50"
                    >
                        {isLoading ? "Running Simulation..." : "🚀 Run Replay Backtest"}
                    </button>

                    {backtestResult && (
                        <>
                            <button
                                onClick={handleRunMonteCarlo}
                                disabled={isLoading}
                                className="bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-bold py-2 px-4 rounded-lg text-xs transition duration-150"
                            >
                                📊 Run Monte Carlo Analysis
                            </button>

                            <button
                                onClick={handleRunOptimizer}
                                disabled={isLoading}
                                className="bg-indigo-650 hover:bg-indigo-700 text-white font-bold py-2 px-4 rounded-lg text-xs transition duration-150"
                            >
                                ⚙️ Optimize Parameters
                            </button>
                        </>
                    )}
                </div>
            </section>

            {/* Metrics Row */}
            {backtestResult && (
                <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Total Trades</span>
                        <span className="block text-2xl font-bold text-white mt-1">{backtestResult.total_trades}</span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Win Rate</span>
                        <span className="block text-2xl font-bold text-emerald-450 mt-1">{(backtestResult.win_rate * 100).toFixed(1)}%</span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Net Profit</span>
                        <span className={`block text-2xl font-bold mt-1 ${backtestResult.net_profit >= 0 ? "text-emerald-450" : "text-rose-500"}`}>
                            ${backtestResult.net_profit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                        </span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Max Drawdown</span>
                        <span className="block text-2xl font-bold text-rose-500 mt-1">{(backtestResult.max_drawdown * 100).toFixed(2)}%</span>
                    </div>

                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Sharpe Ratio</span>
                        <span className="block text-xl font-bold text-violet-400 mt-1">{backtestResult.sharpe_ratio.toFixed(2)}</span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Sortino Ratio</span>
                        <span className="block text-xl font-bold text-violet-400 mt-1">{backtestResult.sortino_ratio.toFixed(2)}</span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Calmar Ratio</span>
                        <span className="block text-xl font-bold text-violet-400 mt-1">{backtestResult.calmar_ratio.toFixed(2)}</span>
                    </div>
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
                        <span className="block text-[10px] uppercase font-semibold text-slate-400">Ulcer Index</span>
                        <span className="block text-xl font-bold text-white mt-1">{backtestResult.ulcer_index.toFixed(2)}</span>
                    </div>
                </section>
            )}

            {/* Optimization Results */}
            {optResult && (
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-3">Grid Search Parameter Sweep Logs</h2>
                    <div className="overflow-x-auto">
                        <table className="w-full text-xs text-left text-slate-400 border-collapse">
                            <thead>
                                <tr className="border-b border-slate-800 text-slate-300">
                                    <th className="py-2.5 px-3">Fast Period</th>
                                    <th className="py-2.5 px-3">Slow Period</th>
                                    <th className="py-2.5 px-3">Total Trades</th>
                                    <th className="py-2.5 px-3">Win Rate</th>
                                    <th className="py-2.5 px-3 text-right">Net Profit</th>
                                    <th className="py-2.5 px-3">Max DD</th>
                                    <th className="py-2.5 px-3">Sharpe</th>
                                </tr>
                            </thead>
                            <tbody>
                                {optResult.runs.map((row, idx) => (
                                    <tr key={idx} className="border-b border-slate-850 hover:bg-slate-950/40">
                                        <td className="py-2 px-3 text-white">{row.parameters.ema_fast_period || 12}</td>
                                        <td className="py-2 px-3 text-white">{row.parameters.ema_slow_period || 26}</td>
                                        <td className="py-2 px-3">{row.metrics.total_trades}</td>
                                        <td className="py-2 px-3">{(row.metrics.win_rate * 100).toFixed(1)}%</td>
                                        <td className={`py-2 px-3 text-right font-semibold ${row.metrics.net_profit >= 0 ? "text-emerald-450" : "text-rose-500"}`}>
                                            ${row.metrics.net_profit.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                                        </td>
                                        <td className="py-2 px-3 text-rose-500">{(row.metrics.max_drawdown * 100).toFixed(1)}%</td>
                                        <td className="py-2 px-3 text-violet-400 font-bold">{row.metrics.sharpe_ratio.toFixed(2)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </section>
            )}

            {/* Monte Carlo Results */}
            {mcResult && (
                <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5">
                        <h3 className="text-sm font-bold text-white mb-3">Monte Carlo Probability Bounds</h3>
                        <div className="space-y-4 text-xs">
                            <div className="flex justify-between items-center bg-slate-950/50 p-2.5 rounded-lg border border-slate-855">
                                <span className="text-slate-400 font-semibold">P10 (Conservative / Downside)</span>
                                <div className="text-right">
                                    <span className="block text-white font-bold">Return: {(mcResult.return_p10 * 100).toFixed(1)}%</span>
                                    <span className="block text-rose-500 text-[10px]">Drawdown: {(mcResult.drawdown_p10 * 100).toFixed(1)}%</span>
                                </div>
                            </div>
                            <div className="flex justify-between items-center bg-slate-950/50 p-2.5 rounded-lg border border-slate-855">
                                <span className="text-slate-400 font-semibold">P50 (Median expectation)</span>
                                <div className="text-right">
                                    <span className="block text-emerald-400 font-bold">Return: {(mcResult.return_p50 * 100).toFixed(1)}%</span>
                                    <span className="block text-rose-500 text-[10px]">Drawdown: {(mcResult.drawdown_p50 * 100).toFixed(1)}%</span>
                                </div>
                            </div>
                            <div className="flex justify-between items-center bg-slate-950/50 p-2.5 rounded-lg border border-slate-855">
                                <span className="text-slate-400 font-semibold">P90 (Optimistic / Upside)</span>
                                <div className="text-right">
                                    <span className="block text-emerald-450 font-bold">Return: {(mcResult.return_p90 * 100).toFixed(1)}%</span>
                                    <span className="block text-rose-500 text-[10px]">Drawdown: {(mcResult.drawdown_p90 * 100).toFixed(1)}%</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5">
                        <h3 className="text-sm font-bold text-white mb-3">Confidence Bands Visualizer</h3>
                        <div className="space-y-2 mt-4">
                            {mcResult.confidence_bands.map((band, idx) => {
                                const lastVal = band.path[band.path.length - 1];
                                return (
                                    <div key={idx} className="bg-slate-950/50 border border-slate-850 p-2.5 rounded-lg flex items-center justify-between text-xs">
                                        <span className="text-slate-400">{band.label}</span>
                                        <span className="font-bold text-violet-400">${lastVal.toLocaleString(undefined, { maximumFractionDigits: 0 })}</span>
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                </section>
            )}

            {/* Trades Log Auditing */}
            {backtestResult && (
                <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 backdrop-blur-md">
                    <h2 className="text-lg font-bold text-white mb-3">Simulated Order Executions Log</h2>
                    <div className="overflow-x-auto h-64 overflow-y-auto">
                        <table className="w-full text-xs text-left text-slate-400 border-collapse">
                            <thead>
                                <tr className="border-b border-slate-800 text-slate-300">
                                    <th className="py-2 px-3">Trade ID</th>
                                    <th className="py-2 px-3">Symbol</th>
                                    <th className="py-2 px-3">Size</th>
                                    <th className="py-2 px-3">Entry Time</th>
                                    <th className="py-2 px-3">Exit Time</th>
                                    <th className="py-2 px-3 text-right">PnL ($)</th>
                                    <th className="py-2 px-3">Reason</th>
                                </tr>
                            </thead>
                            <tbody>
                                {backtestResult.trades.map((trade) => (
                                    <tr key={trade.trade_id} className="border-b border-slate-850 hover:bg-slate-950/40">
                                        <td className="py-2 px-3 font-mono text-violet-400">{trade.trade_id}</td>
                                        <td className="py-2 px-3 text-white font-semibold">{trade.symbol}</td>
                                        <td className="py-2 px-3">{trade.qty}</td>
                                        <td className="py-2 px-3 text-slate-500">{trade.entry_time}</td>
                                        <td className="py-2 px-3 text-slate-500">{trade.exit_time}</td>
                                        <td className={`py-2 px-3 text-right font-bold ${trade.pnl >= 0 ? "text-emerald-450" : "text-rose-500"}`}>
                                            {trade.pnl >= 0 ? "+" : ""}${trade.pnl.toFixed(2)}
                                        </td>
                                        <td className="py-2 px-3">
                                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${trade.exit_reason === "TAKE_PROFIT" ? "bg-emerald-950 text-emerald-400 border border-emerald-800" :
                                                    trade.exit_reason === "STOP_LOSS" ? "bg-rose-950 text-rose-450 border border-rose-800" :
                                                        "bg-slate-950 text-slate-400 border border-slate-800"
                                                }`}>
                                                {trade.exit_reason}
                                            </span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </section>
            )}
        </div>
    );
};
