"use client";

import React from "react";
import { PositionState, ClosedHolding } from "../../types/portfolio";

interface PositionsTableProps {
    positions: Record<string, PositionState>;
    closedHoldings: Record<string, ClosedHolding>;
}

export const PositionsTable: React.FC<PositionsTableProps> = ({ positions, closedHoldings }) => {
    const openPositionsList = Object.values(positions);
    const closedHoldingsList = Object.values(closedHoldings);

    const formatUSD = (val: number) => {
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(val);
    };

    const getSideColor = (side: string) => {
        return side === "LONG"
            ? "text-emerald-400 bg-emerald-950/50 border-emerald-900"
            : "text-rose-400 bg-rose-950/50 border-rose-900";
    };

    const getPnLColor = (val: number) => {
        if (val > 0) return "text-emerald-400 font-semibold";
        if (val < 0) return "text-rose-400 font-semibold";
        return "text-slate-400";
    };

    return (
        <div className="space-y-8">
            {/* Active Positions */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-2xl">
                <div className="px-6 py-4 border-b border-slate-800 bg-slate-900/50">
                    <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                        Open Positions ({openPositionsList.length})
                    </h4>
                </div>
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="border-b border-slate-800 text-xs font-semibold uppercase text-slate-400 tracking-wider bg-slate-950/40">
                                <th className="px-6 py-3.5">Symbol</th>
                                <th className="px-6 py-3.5">Asset Class</th>
                                <th className="px-6 py-3.5">Side</th>
                                <th className="px-6 py-3.5 text-right">Quantity</th>
                                <th className="px-6 py-3.5 text-right">Avg Entry</th>
                                <th className="px-6 py-3.5 text-right">Market Price</th>
                                <th className="px-6 py-3.5 text-right">Exposure</th>
                                <th className="px-6 py-3.5 text-right">Unrealized P&L</th>
                                <th className="px-6 py-3.5 text-right">Total P&L</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-850 text-sm text-slate-300">
                            {openPositionsList.length === 0 ? (
                                <tr>
                                    <td colSpan={9} className="px-6 py-8 text-center text-xs text-slate-500 italic">
                                        No active positions currently open. Place a paper trade to start.
                                    </td>
                                </tr>
                            ) : (
                                openPositionsList.map((pos) => {
                                    const totalPosPnL = pos.unrealized_pnl + pos.realized_pnl;
                                    return (
                                        <tr key={pos.symbol} className="hover:bg-slate-850/30 transition-colors">
                                            <td className="px-6 py-4 font-semibold text-white">{pos.symbol}</td>
                                            <td className="px-6 py-4 text-xs font-medium text-slate-400">{pos.asset_type}</td>
                                            <td className="px-6 py-4">
                                                <span className={`px-2 py-0.5 rounded text-xxs font-bold border ${getSideColor(pos.side)}`}>
                                                    {pos.side}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 text-right font-mono">{pos.quantity.toLocaleString(undefined, { maximumFractionDigits: 4 })}</td>
                                            <td className="px-6 py-4 text-right font-mono">{formatUSD(pos.average_price)}</td>
                                            <td className="px-6 py-4 text-right font-mono">{formatUSD(pos.market_price)}</td>
                                            <td className="px-6 py-4 text-right font-mono text-slate-200">{formatUSD(pos.exposure)}</td>
                                            <td className={`px-6 py-4 text-right font-mono ${getPnLColor(pos.unrealized_pnl)}`}>
                                                {formatUSD(pos.unrealized_pnl)}
                                            </td>
                                            <td className={`px-6 py-4 text-right font-mono ${getPnLColor(totalPosPnL)}`}>
                                                {formatUSD(totalPosPnL)}
                                            </td>
                                        </tr>
                                    )
                                })
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Closed Holdings summary */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-2xl">
                <div className="px-6 py-4 border-b border-slate-800 bg-slate-900/50">
                    <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                        Realized Trades & Closed Holdings ({closedHoldingsList.length})
                    </h4>
                </div>
                <div className="overflow-x-auto font-sans">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="border-b border-slate-800 text-xs font-semibold uppercase text-slate-400 tracking-wider bg-slate-950/40">
                                <th className="px-6 py-3.5">Symbol</th>
                                <th className="px-6 py-3.5">Asset Class</th>
                                <th className="px-6 py-3.5 text-right font-semibold">Total Trades Executed</th>
                                <th className="px-6 py-3.5 text-right">Realized Cash Gains</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-850 text-sm text-slate-350">
                            {closedHoldingsList.length === 0 ? (
                                <tr>
                                    <td colSpan={4} className="px-6 py-6 text-center text-xs text-slate-500 italic">
                                        No closed holding history found.
                                    </td>
                                </tr>
                            ) : (
                                closedHoldingsList.map((ch) => (
                                    <tr key={ch.symbol} className="hover:bg-slate-850/30 transition-colors">
                                        <td className="px-6 py-4 font-semibold text-white">{ch.symbol}</td>
                                        <td className="px-6 py-4 text-xs font-medium text-slate-400">{ch.asset_type}</td>
                                        <td className="px-6 py-4 text-right font-mono text-slate-300">{ch.total_trades}</td>
                                        <td className={`px-6 py-4 text-right font-mono ${getPnLColor(ch.realized_pnl)}`}>
                                            {formatUSD(ch.realized_pnl)}
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};
