"use client";

import React, { useState } from "react";
import { ArrowUpRight, ArrowDownRight, Clock, ShieldCheck } from "lucide-react";

export interface TradeRecordProps {
    id: string;
    order_id: string;
    symbol: string;
    asset_type: string;
    side: "BUY" | "SELL";
    quantity: number;
    price: number;
    execution_time: string;
    commission: number;
    slippage: number;
}

interface TradeHistoryProps {
    trades: TradeRecordProps[];
}

export const TradeHistory: React.FC<TradeHistoryProps> = ({ trades }) => {
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 8;

    const sortedTrades = [...trades].sort(
        (a, b) => new Date(b.execution_time).getTime() - new Date(a.execution_time).getTime()
    );

    const totalPages = Math.ceil(sortedTrades.length / itemsPerPage);
    const indexLast = currentPage * itemsPerPage;
    const indexFirst = indexLast - itemsPerPage;
    const currentTradesList = sortedTrades.slice(indexFirst, indexLast);

    const formatUSD = (val: number) => {
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(val);
    };

    const getSideStyles = (side: "BUY" | "SELL") => {
        return side === "BUY"
            ? { text: "text-emerald-400", bg: "bg-emerald-950/40 border-emerald-900/50", icon: <ArrowUpRight size={14} className="text-emerald-400" /> }
            : { text: "text-rose-400", bg: "bg-rose-950/40 border-rose-900/50", icon: <ArrowDownRight size={14} className="text-rose-400" /> };
    };

    const formatTime = (timeStr: string) => {
        try {
            const d = new Date(timeStr);
            return d.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) +
                " " + d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
        } catch {
            return timeStr;
        }
    };

    return (
        <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-2xl">
            <div className="px-6 py-4 border-b border-slate-800 bg-slate-900/50 flex justify-between items-center">
                <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                    Execution Ledger History ({trades.length})
                </h4>
                <span className="text-xs text-slate-500 flex items-center gap-1">
                    <ShieldCheck size={12} className="text-emerald-400" /> Simulation engine
                </span>
            </div>

            <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="border-b border-slate-800 text-xs font-semibold uppercase text-slate-400 tracking-wider bg-slate-950/40">
                            <th className="px-6 py-3.5">Transaction ID</th>
                            <th className="px-6 py-3.5">Execution Details</th>
                            <th className="px-6 py-3.5">Asset</th>
                            <th className="px-6 py-3.5 text-right">Quantity</th>
                            <th className="px-6 py-3.5 text-right">Filled Price</th>
                            <th className="px-6 py-3.5 text-right">Commissions</th>
                            <th className="px-6 py-3.5 text-right">Slippage</th>
                            <th className="px-6 py-3.5 text-right">Timestamp</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-850 text-sm text-slate-300">
                        {currentTradesList.length === 0 ? (
                            <tr>
                                <td colSpan={8} className="px-6 py-8 text-center text-xs text-slate-500 italic">
                                    No transaction executions logs found. Place simulated orders above.
                                </td>
                            </tr>
                        ) : (
                            currentTradesList.map((t) => {
                                const styles = getSideStyles(t.side);
                                return (
                                    <tr key={t.id} className="hover:bg-slate-850/30 transition-colors">
                                        <td className="px-6 py-4 text-xs font-mono text-slate-500 truncate max-w-[120px]">{t.id}</td>
                                        <td className="px-6 py-4">
                                            <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-xxs font-bold uppercase ${styles.bg} ${styles.text}`}>
                                                {styles.icon} {t.side} {t.symbol}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 text-xs text-slate-400">{t.asset_type}</td>
                                        <td className="px-6 py-4 text-right font-mono font-medium">{t.quantity.toLocaleString(undefined, { maximumFractionDigits: 4 })}</td>
                                        <td className="px-6 py-4 text-right font-mono font-medium text-slate-200">{formatUSD(t.price)}</td>
                                        <td className="px-6 py-4 text-right font-mono text-slate-400">{formatUSD(t.commission)}</td>
                                        <td className="px-6 py-4 text-right font-mono text-slate-550">{formatUSD(t.slippage)}</td>
                                        <td className="px-6 py-4 text-right">
                                            <div className="flex items-center justify-end gap-1.5 text-xs text-slate-400 font-medium">
                                                <Clock size={12} className="text-slate-500" />
                                                <span>{formatTime(t.execution_time)}</span>
                                            </div>
                                        </td>
                                    </tr>
                                );
                            })
                        )}
                    </tbody>
                </table>
            </div>

            {/* Pagination Controls */}
            {totalPages > 1 && (
                <div className="px-6 py-4 border-t border-slate-850 flex justify-between items-center bg-slate-950/20">
                    <span className="text-xs text-slate-500">
                        Showing {indexFirst + 1}-{Math.min(indexLast, sortedTrades.length)} of {sortedTrades.length} records
                    </span>
                    <div className="flex gap-2">
                        <button
                            onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                            disabled={currentPage === 1}
                            className="bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:hover:bg-slate-800 text-slate-350 text-xs px-3 py-1 rounded transition-colors"
                        >
                            Previous
                        </button>
                        <button
                            onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                            disabled={currentPage === totalPages}
                            className="bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:hover:bg-slate-800 text-slate-355 text-xs px-3 py-1 rounded transition-colors"
                        >
                            Next
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
};
