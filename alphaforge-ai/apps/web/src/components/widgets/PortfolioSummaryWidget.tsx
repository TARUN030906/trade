'use client';
import React from 'react';
import { Briefcase, TrendingUp } from 'lucide-react';
import { useDashboardStore } from '../../store/dashboard-store';

const DEFAULT_HOLDINGS = [
    { symbol: 'RELIANCE', qty: 10, value: '₹28,545', pnl: '+₹1,234', pnlPct: '+4.5%', up: true },
    { symbol: 'TCS', qty: 5, value: '₹19,560', pnl: '+₹890', pnlPct: '+4.7%', up: true },
    { symbol: 'INFY', qty: 20, value: '₹31,346', pnl: '-₹312', pnlPct: '-1.0%', up: false },
];

export function PortfolioSummaryWidget() {
    const { data } = useDashboardStore();

    const rawVal = data?.portfolio_value ?? 79451;
    const rawPnl = data?.daily_pnl ?? 1812;
    const activeAlerts = data?.active_alerts ?? 3;

    const formattedVal = typeof rawVal === 'number' ? `₹${rawVal.toLocaleString()}` : rawVal;
    const formattedPnl = typeof rawPnl === 'number' ? `₹${rawPnl.toLocaleString()}` : rawPnl;
    const pnlPct = typeof rawVal === 'number' && typeof rawPnl === 'number' ? `+${((rawPnl / rawVal) * 100).toFixed(2)}%` : '+2.33%';

    return (
        <div className="space-y-3">
            <div className="grid grid-cols-2 gap-2">
                <div className="rounded-lg bg-emerald-500/10 p-2.5">
                    <p className="text-[10px] text-muted-foreground">Total Value</p>
                    <p className="text-sm font-bold text-foreground">{formattedVal}</p>
                    <p className="text-[10px] text-emerald-400">+{formattedPnl} today</p>
                </div>
                <div className="rounded-lg bg-secondary p-2.5">
                    <p className="text-[10px] text-muted-foreground">Day P&L</p>
                    <p className="text-sm font-bold text-emerald-400">+{formattedPnl}</p>
                    <p className="text-[10px] text-muted-foreground">{pnlPct}</p>
                </div>
            </div>
            <div className="space-y-1">
                {DEFAULT_HOLDINGS.map((h) => (
                    <div key={h.symbol} className="flex items-center justify-between gap-2 rounded px-1 py-1 hover:bg-accent/50">
                        <span className="text-xs font-semibold">{h.symbol}</span>
                        <span className="text-[11px] text-muted-foreground">×{h.qty}</span>
                        <span className="text-xs">{h.value}</span>
                        <span className={`text-[11px] font-medium ${h.up ? 'text-emerald-400' : 'text-rose-400'}`}>{h.pnlPct}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}
